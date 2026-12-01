#!/usr/bin/env python3
"""A8: Gaia DR3 wide binaries binned by internal acceleration, and frozen Gaia DR4 pipeline.

Tests Mike McCulloch's published Quantized Inertia (QI) wide-binary and mutual-acceleration
equations (McCulloch 2017, Ap&SS 362, 149; McCulloch & Lucio 2019, Ap&SS 364, 121;
McCulloch 2024, MNRASL 532, L67; McCulloch 2025, Astronomy 5, 1) against Newtonian gravity,
MOND with the Galactic external field effect (EFE), clearly labelled editorial completions
(SPARC-calibrated Theta and Galactic-cap / hybrid EFE rules from A15), exact 3D non-Keplerian
QI orbit integration, and Chae-vs-Banik estimator/eccentricity forensics across 0.2-50 kau.

Run from repo root:
    .venv/bin/python -I 09-analysis/a8-gaia-dr4-wide-binaries/wide_binaries_qi.py
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import math
import re
import urllib.request
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar

HERE = Path(__file__).resolve().parent
ANALYSIS_ROOT = HERE.parent
DATA_DIR = HERE / "data"
OUT_DIR = HERE / "results"          # DR3 baseline outputs (cited by README.md)
DR4_OUT_DIR = OUT_DIR / "dr4"      # default for --dr4-csv runs, so the DR3 baseline is never overwritten
DR3_FLAT_OUT_DIR = OUT_DIR / "dr3_flat_ceiling"  # default for self-built DR3 pairs (--dr4-csv ... --release dr3)

# Physical constants (CODATA / IAU nominal)
C_LIGHT = 299_792_458.0
G_SI = 6.67430e-11
M_SUN = 1.98847e30
AU_M = 1.495978707e11
PC_M = 3.0856775814913673e16
KAPPA = 4.740470446e-3  # km/s per (pc * mas/yr)

# QI and MOND acceleration scales
THETA_PUBLISHED = 8.8e26  # McCulloch 2017 onward comoving horizon diameter (m)
THETA_EARLY = 2.6e26      # McCulloch 2007-2016 Hubble diameter (m)
AQ_PUBLISHED = 2.0 * C_LIGHT * C_LIGHT / THETA_PUBLISHED  # 2.0426254e-10 m/s^2
AQ_EARLY = 2.0 * C_LIGHT * C_LIGHT / THETA_EARLY          # 6.9135014e-10 m/s^2
A0_MOND = 1.2e-10         # Standard MOND scale (m/s^2)
GE_SOLAR_A0 = 1.80        # Solar-neighbourhood Galactic external field in units of a0
BASELINE_YR_DR3 = 2.83       # Gaia DR3 astrometric time baseline (34 months; value used since the first A8 run)
BASELINE_YR_DR4 = 66.0 / 12.0  # Gaia DR4 astrometric time baseline (66 months)

# Primary public Gaia DR3 dataset: Chae (2024) real 81,880-pair MS-MS sample with RUWE (CC-BY 4.0)
DR3_SOURCE = {
    "filename": "gaia_dr3_MSMS_d200pc_ruwe.csv",
    "url": "https://zenodo.org/api/records/10986733/files/gaia_dr3_MSMS_d200pc_ruwe.csv/content",
    "doi": "10.5281/zenodo.10986733",
    "sha256": "f8de60c31865beddcf6b3be0f5d1a3a8d8b705f1a3df9318bce21d7e46dcb4f7",
    "md5": "1b6c5063163a4e6c07043d13aeb70f55",
    "n_rows": 81880,
    "provenance_note": (
        "Observed Gaia DR3 MS-MS wide-binary sample within 200 pc from El-Badry, Rix & Heintz (2021) "
        "with Gaia DR3 RUWE values (Chae 2024, Zenodo 10986733; s in [0.05, 49.94] kau). Distinct from "
        "Newton_dr3_MSMS_d200pc_5.csv (Zenodo 10652994, SHA-256 4ed46795...e05cd), which Boufourou's "
        "8 Sep 2026 correction identified as having been mistakenly analysed as real sky data in arXiv:2608.24556v1."
    ),
}

# Chae (2023) Table 1 polynomial coefficients: log10(M / Msun) = sum_{i=0}^{10} a_i * (M_G - A_G)^i
POLY_MV = np.array([
    5.2951695081428651e-01, -1.5827136745981818e-01, 8.4871478522417707e-03,
    7.8449380571379954e-04, -5.2267549153639953e-05, -1.6957228195696253e-05,
    1.6858627515537989e-06, -6.8083605428022648e-08, 1.4781005839376326e-09,
    7.7057036188153745e-11, -4.4776519490406922e-12,
])
POLY_MJ = np.array([
    4.5004396006609515e-01, -7.5227632902604175e-02, -1.6733691959840702e-02,
    3.2486543639338823e-03, 9.7481038895336188e-06, -3.7585795718404064e-05,
    2.1882376017987368e-06, -2.6298611913795649e-08, 1.3151945936755533e-09,
    -9.3661053655257917e-11, 4.9792442749063264e-13,
])

# Hernandez et al. (2019, IJMPD 28, 1950101, arXiv:1810.08696v3 Table 1 & Fig. 5) 5-bin Gaia DR2 benchmark
HERNANDEZ_2019_BINS = [
    {"bin": 1, "log_r_lo": -2.5, "log_r_hi": -1.8, "r_med_pc": 0.0094, "n_v3": 21, "n_v1": 21, "rms_ra_kms": 0.525, "rms_dec_kms": 0.315},
    {"bin": 2, "log_r_lo": -1.8, "log_r_hi": -1.1, "r_med_pc": 0.0315, "n_v3": 23, "n_v1": 24, "rms_ra_kms": 0.221, "rms_dec_kms": 0.398},
    {"bin": 3, "log_r_lo": -1.1, "log_r_hi": -0.4, "r_med_pc": 0.1750, "n_v3": 17, "n_v1": 17, "rms_ra_kms": 0.478, "rms_dec_kms": 0.705},
    {"bin": 4, "log_r_lo": -0.4, "log_r_hi":  0.3, "r_med_pc": 0.9795, "n_v3":  8, "n_v1":  8, "rms_ra_kms": 1.136, "rms_dec_kms": 0.746},
    {"bin": 5, "log_r_lo":  0.3, "log_r_hi":  1.0, "r_med_pc": 2.8708, "n_v3": 12, "n_v1": 13, "rms_ra_kms": 0.843, "rms_dec_kms": 0.987},
]

# Internal Newtonian acceleration bins log10(g_N / m s^-2) across the clean [0.2, 30.0) kau range
GN_BINS = [
    (-8.0, -7.0, "High-g_N calibration"),
    (-8.8, -8.0, "Upper transition"),
    (-9.4, -8.8, "Onset (g_N ~ 1-4 a_0)"),
    (-10.0, -9.4, "Moderate low-g_N"),
    (-10.5, -10.0, "Deep regime (0.25-0.8 a_0)"),
    (-11.6, -10.5, "Ultra-deep (< 0.25 a_0)"),
]


# ============================================================================
# 1. Exact Gravity & Quantized Inertia Equations (Three-Tier Separated)
# ============================================================================

def load_sparc_scales() -> tuple[float | None, float | None]:
    """Load frozen SPARC-calibrated a_Q scales from A1 and A1b (if present)."""
    a1 = a1b = None
    try:
        a1 = float(json.loads((ANALYSIS_ROOT / "a1-sparc-rar-refit/results/results.json").read_text())["fits"]["qi_free"]["a"])
    except (OSError, KeyError, ValueError):
        pass
    try:
        a1b = float(json.loads((ANALYSIS_ROOT / "a1b-sparc-per-galaxy/results/results.json").read_text())["fits"]["qi"]["a"])
    except (OSError, KeyError, ValueError):
        pass
    return a1, a1b


def ml19_newton_dv(d_m: np.ndarray | float, m_star_kg: float = 1.0e30) -> np.ndarray | float:
    """McCulloch & Lucio (2019) Eq. 5: equal-mass circular 3D relative speed (m/s)."""
    return np.sqrt(2.0 * G_SI * m_star_kg / d_m)


def ml19_mond_efe_dv(
    d_m: np.ndarray | float,
    m_star_kg: float = 1.0e30,
    a0: float = A0_MOND,
    ag: float = 1.0e-10,
) -> np.ndarray | float:
    """McCulloch & Lucio (2019) Eq. 9: equal-mass circular MOND+EFE relative speed (m/s)."""
    gmd = G_SI * m_star_kg / d_m
    b = ag * d_m - gmd
    num = 4.0 * G_SI * m_star_kg * (ag + a0)
    dv2 = np.where(
        b >= 0.0,
        num / (b + np.sqrt(b * b + num)),
        -b + np.sqrt(b * b + num),
    )
    return np.sqrt(dv2)


def ml19_qi_dv(
    d_m: np.ndarray | float,
    m_star_kg: float = 1.0e30,
    theta_m: float = THETA_PUBLISHED,
) -> np.ndarray | float:
    """McCulloch & Lucio (2019) Eq. 13: authoritative equal-mass circular QI relative speed (m/s)."""
    gmd = G_SI * m_star_kg / d_m
    return np.sqrt(gmd + np.sqrt(gmd * gmd + 8.0 * G_SI * m_star_kg * C_LIGHT * C_LIGHT / theta_m))


def proxima_predictions(
    m_ab_msun: float = 2.00,
    r_au: float = 15000.0,
    theta_m: float = THETA_PUBLISHED,
) -> dict[str, float]:
    """Reproduce McCulloch (2024, MNRASL 532, L67) Eqs. 4-6 on Proxima Centauri, plus Kervella 2017 check."""
    gm = G_SI * m_ab_msun * M_SUN
    r_m = r_au * AU_M
    v_newt_circ = math.sqrt(gm / r_m) * 1e-3
    v_qi_deep = (2.0 * gm * C_LIGHT * C_LIGHT / theta_m) ** 0.25 * 1e-3
    gn = gm / (r_m * r_m)
    aq = 2.0 * C_LIGHT * C_LIGHT / theta_m
    gam_full = 0.5 * (1.0 + math.sqrt(1.0 + 4.0 * aq / gn))
    v_qi_full = v_newt_circ * math.sqrt(gam_full)
    v_mond_no_efe = (gm * A0_MOND) ** 0.25 * 1e-3
    r_kerv_m = 13000.0 * AU_M
    v_esc_newt_15kau = math.sqrt(2.0 * gm / r_m) * 1e-3
    v_esc_newt_13kau = math.sqrt(2.0 * gm / r_kerv_m) * 1e-3
    return {
        "v_newton_circ_kms": v_newt_circ,
        "v_mond_no_efe_beech_kms": v_mond_no_efe,
        "v_qi_deep_eq6_kms": v_qi_deep,
        "v_qi_full_transition_kms": v_qi_full,
        "v_obs_cited_kms": 0.53,
        "v_obs_err_kms": 0.14,
        "v_newton_escape_15kau_kms": v_esc_newt_15kau,
        "v_newton_escape_13kau_kervella_kms": v_esc_newt_13kau,
    }


def _ext_newtonian_from_kin_n2(g_ext_kin: np.ndarray | float, aq: float = AQ_PUBLISHED) -> np.ndarray:
    """Invert (g_ext_N^4 + (g_ext_N * a_Q)^2)^(1/4) = g_ext_kin (matching A15 C8)."""
    gk = np.asarray(g_ext_kin, dtype=float)
    g4 = gk ** 4
    u = (2.0 * g4) / (aq * aq + np.sqrt(aq ** 4 + 4.0 * g4))
    return np.sqrt(np.maximum(u, 0.0))


def gamma_boost(
    model: str,
    r3d_m: np.ndarray,
    m1_msun: np.ndarray,
    m2_msun: np.ndarray,
    aq_override: float | None = None,
    g_ext_ms2: np.ndarray | float | None = None,
) -> np.ndarray:
    """Effective gravity/inertia boost gamma = a_rel / g_N at 3D separation r3d_m.

    Authoritative QI models (McCulloch sole/co-authored wide-binary equations, no EFE):
      - 'qi_ml19_perstar': McCulloch & Lucio (2019, Eqs. 10-12) per-star barycentric rule (Theta_0 = 8.8e26 m)
      - 'qi_ml19_equal': McCulloch & Lucio (2019, Eq. 13) equal-mass M = M_tot/2 rule
      - 'qi_mc25_additive': McCulloch (2025, Eqs. 6 & 9) additive floor a = g_N + 2c^2/Theta_0

    Editorial QI completions & Galactic-acceleration variants:
      - 'qi_eq8_mutual': McCulloch (2017, Eq. 8) formula applied symmetrically to mutual binary g_N (cf. McCulloch 2024; A15)
      - 'qi_rel_simple': Relative-coordinate simple-mu completion (conserves CoM for M1 != M2)
      - 'qi_calibrated_a1b': SPARC A1b-calibrated scale (Theta ≈ 1.37e27 m) with ML19 per-star rule
      - 'qi_calibrated_a1': SPARC A1-calibrated scale (Theta ≈ 1.23e27 m) with ML19 per-star rule
      - 'qi_eq8_a1b': SPARC A1b-calibrated scale with symmetric mutual Eq. 8 rule
      - 'qi_c7_gal_cap': Combined Galactic acceleration in Eq. 6 (McCulloch 2010/2012 surrounding-matter rule; A15 C7)
      - 'qi_c8_hybrid_efe': Smooth n=2 high-g_N gate + Galactic EFE cap (A15 C8)
      - 'qi_early_theta': Sensitivity check with older Theta = 2.6e26 m (2007-2016)
    """
    mtot = m1_msun + m2_msun
    gn = np.maximum(G_SI * M_SUN * mtot / (r3d_m * r3d_m), 1e-35)
    if model == "newton":
        return np.ones_like(gn)
    if model == "mond_efe":
        ge_a0 = GE_SOLAR_A0 if g_ext_ms2 is None else (np.asarray(g_ext_ms2) / A0_MOND)
        y = np.hypot(gn / A0_MOND, ge_a0)
        return 0.5 + np.sqrt(0.25 + 1.0 / y)

    aq = AQ_PUBLISHED if aq_override is None else aq_override
    if model == "qi_early_theta":
        aq = AQ_EARLY

    if model in ("qi_ml19_perstar", "qi_calibrated_a1b", "qi_calibrated_a1", "qi_early_theta"):
        gn1 = np.maximum((m2_msun / mtot) * gn, 1e-35)
        gn2 = np.maximum((m1_msun / mtot) * gn, 1e-35)
        a1 = 0.5 * gn1 * (1.0 + np.sqrt(1.0 + 4.0 * aq / gn1))
        a2 = 0.5 * gn2 * (1.0 + np.sqrt(1.0 + 4.0 * aq / gn2))
        return (a1 + a2) / gn
    if model == "qi_ml19_equal":
        return 0.5 * (1.0 + np.sqrt(1.0 + 8.0 * aq / gn))
    if model in ("qi_eq8_mutual", "qi_eq8_a1b"):
        return np.sqrt(1.0 + aq / gn)
    if model == "qi_rel_simple":
        return 0.5 * (1.0 + np.sqrt(1.0 + 4.0 * aq / gn))
    if model == "qi_mc25_additive":
        return 1.0 + aq / gn
    if model == "qi_c7_gal_cap":
        ge = (GE_SOLAR_A0 * A0_MOND) if g_ext_ms2 is None else np.asarray(g_ext_ms2, dtype=float)
        denom = gn + ge + np.sqrt((gn + ge) ** 2 + 4.0 * gn * aq)
        return 1.0 + (2.0 * aq) / np.maximum(denom, 1e-35)
    if model == "qi_c8_hybrid_efe":
        ge = (GE_SOLAR_A0 * A0_MOND) if g_ext_ms2 is None else np.asarray(g_ext_ms2, dtype=float)
        ge_n = _ext_newtonian_from_kin_n2(ge, aq=aq)
        inv_y2 = (aq * aq) / (gn * gn + ge_n * ge_n)
        return (1.0 + inv_y2) ** 0.25
    raise ValueError(f"Unknown model: {model}")


# ============================================================================
# 2. Data Ingestion, Extinction, Perspective Correction & Sky Angle psi
# ============================================================================

def sha256_file(path: Path) -> str:
    """Compute a file's SHA-256 hex digest without loading the whole file into memory."""
    with path.open("rb") as fh:
        return hashlib.file_digest(fh, "sha256").hexdigest()


def ensure_dr3_catalog(path: Path | None = None) -> Path:
    """Verify (or download) Chae's Gaia DR3 81,880-pair wide-binary CSV."""
    target = path or (DATA_DIR / DR3_SOURCE["filename"])
    if not target.exists():
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(DR3_SOURCE["url"], headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as resp:
            target.write_bytes(resp.read())
    if path is None:
        digest = sha256_file(target)
        if digest != DR3_SOURCE["sha256"]:
            raise RuntimeError(f"SHA-256 mismatch for {target}: got {digest}, expected {DR3_SOURCE['sha256']}")
    return target


def poly_eval(coeffs: np.ndarray, x: np.ndarray) -> np.ndarray:
    """Evaluate polynomial sum_i coeffs[i] * x^i via Horner's rule."""
    out = np.zeros_like(x, dtype=float)
    for c in coeffs[::-1]:
        out = out * x + c
    return out


def spherical_perspective_correction(
    ra1_deg: np.ndarray,
    dec1_deg: np.ndarray,
    ra2_deg: np.ndarray,
    dec2_deg: np.ndarray,
    mu1ra: np.ndarray,
    mu1dec: np.ndarray,
    mu2ra: np.ndarray,
    mu2dec: np.ndarray,
    dm_pc: np.ndarray,
    vr_sys_kms: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Exact 3D unit-vector spherical perspective correction at common pair distance dm_pc."""
    ra1, dec1 = np.deg2rad(ra1_deg), np.deg2rad(dec1_deg)
    ra2, dec2 = np.deg2rad(ra2_deg), np.deg2rad(dec2_deg)

    r1 = np.stack([np.cos(dec1) * np.cos(ra1), np.cos(dec1) * np.sin(ra1), np.sin(dec1)], axis=-1)
    r2 = np.stack([np.cos(dec2) * np.cos(ra2), np.cos(dec2) * np.sin(ra2), np.sin(dec2)], axis=-1)
    rm = r1 + r2
    rm /= np.maximum(np.linalg.norm(rm, axis=-1, keepdims=True), 1e-15)

    ea1 = np.stack([-np.sin(ra1), np.cos(ra1), np.zeros_like(ra1)], axis=-1)
    ed1 = np.stack([-np.sin(dec1) * np.cos(ra1), -np.sin(dec1) * np.sin(ra1), np.cos(dec1)], axis=-1)
    ea2 = np.stack([-np.sin(ra2), np.cos(ra2), np.zeros_like(ra2)], axis=-1)
    ed2 = np.stack([-np.sin(dec2) * np.cos(ra2), -np.sin(dec2) * np.sin(ra2), np.cos(dec2)], axis=-1)

    v_scale = KAPPA * dm_pc
    v_obs_sum = v_scale[:, None] * (
        mu1ra[:, None] * ea1 + mu1dec[:, None] * ed1 + mu2ra[:, None] * ea2 + mu2dec[:, None] * ed2
    )
    v_sys = vr_sys_kms[:, None] * rm + 0.5 * v_obs_sum
    for _ in range(4):
        vr1_p = np.sum(v_sys * r1, axis=-1, keepdims=True)
        vr2_p = np.sum(v_sys * r2, axis=-1, keepdims=True)
        v_full_sum = v_obs_sum + vr1_p * r1 + vr2_p * r2
        v_perp_m = 0.5 * v_full_sum - np.sum(0.5 * v_full_sum * rm, axis=-1, keepdims=True) * rm
        v_sys = vr_sys_kms[:, None] * rm + v_perp_m

    dmua_persp = np.sum(v_sys * (ea1 - ea2), axis=-1) / v_scale
    dmud_persp = np.sum(v_sys * (ed1 - ed2), axis=-1) / v_scale
    return (mu1ra - mu2ra) - dmua_persp, (mu1dec - mu2dec) - dmud_persp


def galactocentric_environment(ra_deg: np.ndarray, dec_deg: np.ndarray, d_pc: np.ndarray) -> dict[str, np.ndarray]:
    """Compute Galactocentric cylindrical (R_GC, z_GC), sky angle to GC, and local external field g_ext."""
    r_gal = np.array([
        [-0.0548755604162154, -0.8734370902348850, -0.4838350155487132],
        [+0.4941094278755837, -0.4448296299600112, +0.7469822444972189],
        [-0.8676661490190047, -0.1980763734312015, +0.4559837761750669],
    ])
    ra, dec = np.deg2rad(ra_deg), np.deg2rad(dec_deg)
    u_icrs = np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], axis=-1)
    u_gal = u_icrs @ r_gal.T
    cos_theta_gc = u_gal[:, 0]

    r_sun_pc = 8178.0
    z_sun_pc = 20.8
    x_gc = r_sun_pc - d_pc * u_gal[:, 0]
    y_gc = d_pc * u_gal[:, 1]
    z_gc = z_sun_pc + d_pc * u_gal[:, 2]
    r_cyl_pc = np.hypot(x_gc, y_gc)

    vc_ms = 232.8e3
    g_rad = (vc_ms * vc_ms) / (r_cyl_pc * PC_M)
    sigma_eff = 68.0 * M_SUN / (PC_M * PC_M)
    g_vert = 2.0 * math.pi * G_SI * sigma_eff * (np.abs(z_gc) / np.hypot(z_gc, 180.0))
    g_ext = np.hypot(g_rad, g_vert)
    return {
        "R_gc_kpc": r_cyl_pc * 1e-3,
        "z_gc_pc": z_gc,
        "cos_theta_gc": cos_theta_gc,
        "g_ext_ms2": g_ext,
        "g_ext_over_a0": g_ext / A0_MOND,
    }


def load_catalog(csv_path: Path, is_dr4: bool = False, release: str = "dr4") -> dict[str, np.ndarray]:
    """Load wide-binary CSV (Gaia DR3 Zenodo format or Gaia DR4 query export) and compute observables."""
    with csv_path.open(newline="") as f:
        reader = csv.reader(f)
        hdr = [h.strip() for h in next(reader)]
        idx_map = {name: i for i, name in enumerate(hdr)}

        def col_idx(*candidates: str, optional: bool = False) -> int | None:
            for c in candidates:
                if c in idx_map:
                    return idx_map[c]
            if optional:
                return None
            raise KeyError(f"Missing required column (tried {candidates}) in {csv_path}")

        num_cols = {
            "R_chance": col_idx("R_chance", "r_chance_align"),
            "s_kau": col_idx("s[kau]", "s_kau", "sep_kau"),
            "d1": col_idx("d1[pc]", "d1_pc"),
            "d1_err": col_idx("d1_err[pc]", "d1_err_pc"),
            "d2": col_idx("d2[pc]", "d2_pc"),
            "d2_err": col_idx("d2_err[pc]", "d2_err_pc"),
            "MagG1": col_idx("MagG1", "abs_g1"),
            "MagG2": col_idx("MagG2", "abs_g2"),
            "ag1": col_idx("A_G1[mag]", "ag1", "ag_gspphot1", optional=True),
            "ag2": col_idx("A_G2[mag]", "ag2", "ag_gspphot2", optional=True),
            "M1": col_idx("M1[Msun]", "m1_msun", optional=True),
            "M2": col_idx("M2[Msun]", "m2_msun", optional=True),
            "mu1ra": col_idx("mu1ra[mas/yr]", "pmra1"),
            "mu1ra_err": col_idx("mu1ra_err[mas/yr]", "pmra1_error"),
            "mu1dec": col_idx("mu1dec[mas/yr]", "pmdec1"),
            "mu1dec_err": col_idx("mu1dec_err[mas/yr]", "pmdec1_error"),
            "mu2ra": col_idx("mu2ra[mas/yr]", "pmra2"),
            "mu2ra_err": col_idx("mu2ra_err[mas/yr]", "pmra2_error"),
            "mu2dec": col_idx("mu2dec[mas/yr]", "pmdec2"),
            "mu2dec_err": col_idx("mu2dec_err[mas/yr]", "pmdec2_error"),
            "RV1": col_idx("RV1[km/s]", "radial_velocity1"),
            "RV1_err": col_idx("RV1_err[km/s]", "radial_velocity1_error"),
            "RV2": col_idx("RV2[km/s]", "radial_velocity2"),
            "RV2_err": col_idx("RV2_err[km/s]", "radial_velocity2_error"),
            "ruwe1": col_idx("ruwe1"),
            "ruwe2": col_idx("ruwe2"),
            "bp_rp1": col_idx("bp_rp1"),
            "bp_rp2": col_idx("bp_rp2"),
            "RA1": col_idx("RA1[deg]", "ra1"),
            "DEC1": col_idx("DEC1[deg]", "dec1"),
            "RA2": col_idx("RA2[deg]", "ra2"),
            "DEC2": col_idx("DEC2[deg]", "dec2"),
            "e_csv": col_idx("e", optional=True),
            "e0_csv": col_idx("e0", optional=True),
            "e1_csv": col_idx("e1", optional=True),
            "ipd1": col_idx("ipd_frac_multi_peak1", optional=True),
            "ipd2": col_idx("ipd_frac_multi_peak2", optional=True),
            "nss1": col_idx("nss_flag1", "non_single_star1", optional=True),
            "nss2": col_idx("nss_flag2", "non_single_star2", optional=True),
        }
        raw_rows = list(reader)

    n = len(raw_rows)
    C: dict[str, np.ndarray] = {}
    for k, ci in num_cols.items():
        if ci is None:
            fill = np.nan if k in ("e_csv", "e0_csv", "e1_csv") else 0.0
            C[k] = np.full(n, fill, dtype=float)
        else:
            C[k] = np.array([float(r[ci]) if r[ci] not in ("", "nan", "NaN", "NULL", "None") else np.nan for r in raw_rows], dtype=float)

    if is_dr4:
        # Every DR4 pair must carry a computed R_chance and its provenance (written by dr4_pairs.py). A value
        # check alone cannot work: a genuine R can be exactly 0 when no shifted-control pairs lie nearby.
        src_ci = idx_map.get("R_chance_source")
        if src_ci is None:
            raise ValueError(
                f"{csv_path} has no R_chance_source column. Build the DR4 pair file with dr4_pairs.py, which "
                "computes El-Badry et al. (2021) shifted-catalogue R_chance for every pair, before --dr4-csv."
            )
        n_unsourced = sum(1 for r in raw_rows if not r[src_ci].strip())
        n_bad_r = int(np.sum(~np.isfinite(C["R_chance"])))
        if n_unsourced or n_bad_r:
            raise ValueError(
                f"{csv_path}: {n_unsourced} rows lack R_chance_source and {n_bad_r} rows have a missing or "
                "non-finite R_chance. Every DR4 pair needs a computed R_chance (dr4_pairs.py)."
            )

    # Dereddened G-band absolute magnitudes (matching Chae 2023/2024 M1[Msun] to machine precision < 6e-15 Msun)
    ag1 = np.nan_to_num(C["ag1"], nan=0.0)
    ag2 = np.nan_to_num(C["ag2"], nan=0.0)
    C["MagG1_0"] = C["MagG1"] - ag1
    C["MagG2_0"] = C["MagG2"] - ag2

    C["M1_mv"] = 10.0 ** poly_eval(POLY_MV, C["MagG1_0"])
    C["M2_mv"] = 10.0 ** poly_eval(POLY_MV, C["MagG2_0"])
    C["M1_mj"] = 10.0 ** poly_eval(POLY_MJ, C["MagG1_0"])
    C["M2_mj"] = 10.0 ** poly_eval(POLY_MJ, C["MagG2_0"])
    if num_cols["M1"] is None or np.all(C["M1"] == 0):
        C["M1"] = C["M1_mv"]
        C["M2"] = C["M2_mv"]

    w_d1 = 1.0 / np.maximum(C["d1_err"], 1e-6) ** 2
    w_d2 = 1.0 / np.maximum(C["d2_err"], 1e-6) ** 2
    dm = (w_d1 * C["d1"] + w_d2 * C["d2"]) / (w_d1 + w_d2)
    C["dm"] = dm

    has_rv1 = np.isfinite(C["RV1"]) & (C["RV1"] > -999.0) & np.isfinite(C["RV1_err"]) & (C["RV1_err"] > 0)
    has_rv2 = np.isfinite(C["RV2"]) & (C["RV2"] > -999.0) & np.isfinite(C["RV2_err"]) & (C["RV2_err"] > 0)
    C["has_rv1"] = has_rv1
    C["has_rv2"] = has_rv2
    C["has_any_rv"] = has_rv1 | has_rv2
    C["has_both_rv"] = has_rv1 & has_rv2

    w_rv1 = np.where(has_rv1, 1.0 / np.maximum(C["RV1_err"], 0.1) ** 2, 0.0)
    w_rv2 = np.where(has_rv2, 1.0 / np.maximum(C["RV2_err"], 0.1) ** 2, 0.0)
    vr_sys = np.where((w_rv1 + w_rv2) > 0, (w_rv1 * np.nan_to_num(C["RV1"]) + w_rv2 * np.nan_to_num(C["RV2"])) / np.maximum(w_rv1 + w_rv2, 1e-30), 0.0)
    C["vr_sys"] = vr_sys

    dmua, dmud = spherical_perspective_correction(
        C["RA1"], C["DEC1"], C["RA2"], C["DEC2"],
        C["mu1ra"], C["mu1dec"], C["mu2ra"], C["mu2dec"],
        dm, vr_sys,
    )
    dmu = np.hypot(dmua, dmud)
    vp = KAPPA * dm * dmu
    vp_raw = KAPPA * dm * np.hypot(C["mu1ra"] - C["mu2ra"], C["mu1dec"] - C["mu2dec"])

    # Folded sky angle psi in [0, 90] deg between projected separation vector and relative velocity vector
    ra1_r, dec1_r = np.deg2rad(C["RA1"]), np.deg2rad(C["DEC1"])
    ra2_r, dec2_r = np.deg2rad(C["RA2"]), np.deg2rad(C["DEC2"])
    dra_cosd = ((ra1_r - ra2_r + math.pi) % (2.0 * math.pi) - math.pi) * np.cos(0.5 * (dec1_r + dec2_r))
    ddec_r = dec1_r - dec2_r
    cos_psi = np.abs(dra_cosd * dmua + ddec_r * dmud) / (np.maximum(np.hypot(dra_cosd, ddec_r), 1e-15) * np.maximum(dmu, 1e-15))
    C["psi_deg"] = np.rad2deg(np.arccos(np.clip(cos_psi, 0.0, 1.0)))

    mtot = C["M1"] + C["M2"]
    s_m = C["s_kau"] * 1e3 * AU_M
    vc = 1e-3 * np.sqrt(G_SI * M_SUN * mtot / s_m)
    gn = G_SI * M_SUN * mtot / (s_m * s_m)

    sig_mua = np.hypot(C["mu1ra_err"], C["mu2ra_err"])
    sig_mud = np.hypot(C["mu1dec_err"], C["mu2dec_err"])
    sig_vp = KAPPA * dm * np.sqrt((sig_mua * dmua) ** 2 + (sig_mud * dmud) ** 2) / np.maximum(dmu, 1e-12)
    sig_vp_iso = KAPPA * dm * np.sqrt(0.5 * (sig_mua ** 2 + sig_mud ** 2))
    sig_vt = sig_vp_iso / vc

    C["vp"] = vp
    C["vp_raw"] = vp_raw
    C["vc"] = vc
    C["vt"] = vp / vc
    C["vt_raw"] = vp_raw / vc
    C["gN"] = gn
    C["log_gN"] = np.log10(gn)
    C["sig_mua"] = sig_mua
    C["sig_mud"] = sig_mud
    C["sig_vp"] = sig_vp
    C["sig_vp_iso"] = sig_vp_iso
    C["sig_vt"] = sig_vt
    C["mtot"] = mtot
    C["s_m"] = s_m

    a_cmd, b_cmd = 4.0 - 3.6 * 17.0 / 11.5 + 0.1, 3.6 / 11.5
    cmd_ok = (
        (C["MagG1_0"] > 4.0) & (C["MagG1_0"] < 14.0) &
        (C["MagG2_0"] > 4.0) & (C["MagG2_0"] < 14.0) &
        (C["bp_rp1"] - 0.5 * ag1 > a_cmd + b_cmd * C["MagG1_0"]) &
        (C["bp_rp2"] - 0.5 * ag2 > a_cmd + b_cmd * C["MagG2_0"])
    )
    dd = np.abs(C["d1"] - C["d2"])
    dd_max = np.sqrt((3.0 * C["d1_err"]) ** 2 + (3.0 * C["d2_err"]) ** 2 + (6.0 * C["s_kau"] * 1e3 / 206265.0) ** 2)
    derr_ok = np.maximum(C["d1_err"] / C["d1"], C["d2_err"] / C["d2"]) < 0.01

    drv_orb = 0.9419 * 1.3 * np.sqrt(mtot / C["s_kau"]) * 2.0
    drv_max = np.sqrt((3.0 * np.nan_to_num(C["RV1_err"])) ** 2 + (3.0 * np.nan_to_num(C["RV2_err"])) ** 2 + drv_orb ** 2)
    rv_consistent = (~C["has_both_rv"]) | (np.abs(C["RV1"] - C["RV2"]) < drv_max)

    dr4_single_ok = (C["ipd1"] <= 2.0) & (C["ipd2"] <= 2.0) & (C["nss1"] == 0) & (C["nss2"] == 0)
    ruwe_max = np.maximum(C["ruwe1"], C["ruwe2"])

    base_clean = cmd_ok & (C["R_chance"] < 0.01) & (ruwe_max < 1.2) & (dd < dd_max) & derr_ok & rv_consistent & dr4_single_ok
    C["base_clean"] = base_clean
    C["cuts"] = {
        "primary_rv_banik": base_clean & C["has_any_rv"] & (sig_vt < 0.10),
        "banik_all": base_clean & (sig_vt < 0.10),
        "chae_vp50": base_clean & C["has_any_rv"] & (sig_vp_iso < 0.05),
        "chae_vp50_norv": base_clean & (sig_vp_iso < 0.05),
        "strict_130pc": base_clean & C["has_any_rv"] & (dm < 130.0) & (sig_vt < 0.10),
    }

    C["env"] = galactocentric_environment(C["RA1"], C["DEC1"], dm)
    C["is_dr4"] = np.array([1 if is_dr4 else 0])
    # Astrometric baseline used by the unresolved-triple model (RUWE wobble and proper-motion time-averaging)
    # is_dr4 marks a self-built pair file from dr4_pairs.py (flat 5 km/s ceiling, R_chance provenance required);
    # release says which Gaia data release it was built from, which sets the astrometric baseline.
    C["baseline_yr"] = (BASELINE_YR_DR4 if release == "dr4" else BASELINE_YR_DR3) if is_dr4 else BASELINE_YR_DR3
    return C


# ============================================================================
# 3. Vectorized Forward 3D Population + RUWE-Conditioned Triple Simulator
# ============================================================================

def draw_eccentricities(
    rng: np.random.Generator,
    s_kau: np.ndarray,
    e_mode: str,
    C: dict[str, np.ndarray] | None = None,
    ii: np.ndarray | None = None,
) -> np.ndarray:
    """Sample orbital eccentricities under Hwang(s), thermal, superthermal, or Chae CSV per-pair priors."""
    n = len(s_kau)
    if e_mode in ("thermal", "opik_thermal"):
        return np.clip(np.sqrt(rng.random(n)), 0.001, 0.995)
    if e_mode == "superthermal":
        return np.clip(rng.power(2.3, size=n), 0.001, 0.995)
    if e_mode == "hwang_sep":
        x = np.log10(np.maximum(s_kau * 1e3, 10.0))
        gam_plus_1 = np.clip(1.0 - 5.12340377 + 4.61235048 * x - 1.09835007 * x * x + 0.08748435 * x ** 3, 0.2, 2.5)
        u = np.maximum(rng.random(n), 1e-12)
        return np.clip(u ** (1.0 / gam_plus_1), 0.001, 0.995)
    if e_mode == "csv_individual":
        if C is None or ii is None or not np.all(np.isfinite(C["e_csv"][ii])):
            raise ValueError(
                "e_mode='csv_individual' needs per-pair eccentricities (columns e, e0, e1) for every selected "
                "pair; this catalogue lacks them. Use 'hwang_sep' or skip the CSV-eccentricity comparison."
            )
        em = np.clip(C["e_csv"][ii], 0.002, 0.998)
        e0 = np.where(np.isfinite(C["e0_csv"][ii]), C["e0_csv"][ii], np.maximum(em - 0.15, 0.01))
        e1 = np.where(np.isfinite(C["e1_csv"][ii]), C["e1_csv"][ii], np.minimum(em + 0.15, 0.995))
        # Chae (2023, p. 11): asymmetric Gaussian with full 1-sigma widths (e_m - e_l) and (e_u - e_m) truncated on (0.001, 0.999)
        sig_lo = np.maximum(em - e0, 0.01)
        sig_hi = np.maximum(e1 - em, 0.01)
        out = np.empty(n, dtype=float)
        todo = np.arange(n)
        while len(todo) > 0:
            u = rng.random(len(todo))
            z = np.abs(rng.standard_normal(len(todo)))
            cand = np.where(u < 0.5, em[todo] - z * sig_lo[todo], em[todo] + z * sig_hi[todo])
            ok = (cand > 0.001) & (cand < 0.999)
            out[todo[ok]] = cand[ok]
            todo = todo[~ok]
        return out
    raise ValueError(f"Unknown eccentricity prior: {e_mode}")


def kepler_3d_projection(
    rng: np.random.Generator,
    e: np.ndarray,
    beta_a: float = 1.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Draw random orbital phase & 3D orientation conditioned on observed projected separation s."""
    n = len(e)
    if abs(beta_a - 1.0) > 1e-6:
        if beta_a < 1.0:
            raise ValueError(f"Per-element rejection sampler requires beta_a >= 1.0, got {beta_a}")
        s_out = np.empty(n, dtype=float)
        r_out = np.empty(n, dtype=float)
        v_out = np.empty(n, dtype=float)
        todo = np.arange(n)
        while len(todo) > 0:
            s_a, r_s, vt = kepler_3d_projection(rng, e[todo], beta_a=1.0)
            acc = rng.random(len(todo)) < (0.5 * s_a) ** (beta_a - 1.0)
            s_out[todo[acc]] = s_a[acc]
            r_out[todo[acc]] = r_s[acc]
            v_out[todo[acc]] = vt[acc]
            todo = todo[~acc]
        return s_out, r_out, v_out

    m_anom = rng.uniform(0.0, 2.0 * math.pi, n)
    ecc_anom = m_anom + e * np.sin(m_anom)
    for _ in range(8):
        ecc_anom -= (ecc_anom - e * np.sin(ecc_anom) - m_anom) / (1.0 - e * np.cos(ecc_anom))

    cos_e, sin_e = np.cos(ecc_anom), np.sin(ecc_anom)
    r_over_a = 1.0 - e * cos_e
    rt = np.sqrt(1.0 - e * e)
    rx, ry = cos_e - e, rt * sin_e
    vx, vy = -sin_e / r_over_a, rt * cos_e / r_over_a

    omega = rng.uniform(0.0, 2.0 * math.pi, n)
    cos_i = rng.uniform(-1.0, 1.0, n)
    cw, sw = np.cos(omega), np.sin(omega)

    x_sky = rx * cw - ry * sw
    y_sky = (rx * sw + ry * cw) * cos_i
    vx_sky = vx * cw - vy * sw
    vy_sky = (vx * sw + vy * cw) * cos_i

    s_over_a = np.maximum(np.hypot(x_sky, y_sky), 1e-6)
    vp_over_va = np.hypot(vx_sky, vy_sky)
    vt_clean = vp_over_va * np.sqrt(s_over_a)
    r_over_s = r_over_a / s_over_a
    return s_over_a, r_over_s, vt_clean


def simulate_inner_triple_kick(
    rng: np.random.Generator,
    MagG_dered: np.ndarray,
    d_pc: np.ndarray,
    s_outer_kau: np.ndarray,
    baseline_yr: float = BASELINE_YR_DR3,
    theta_res_arcsec: float = 1.0,
    return_n_rejected: bool = False,
) -> tuple[np.ndarray, np.ndarray, np.ndarray] | tuple[np.ndarray, np.ndarray, np.ndarray, int]:
    """Rejection-sampled unresolved inner-binary mass splitting & photocenter kick conditioned on RUWE < 1.2.

    Uses dereddened absolute magnitude MagG_0 = MagG - A_G so m_true > m_cat always holds, rejects
    systems of any inner period whose astrometric wobble exceeds the RUWE < 1.2 threshold (wobble_mas >= 0.75),
    and applies sinc time-averaging to the linear proper-motion drift for P_in < baseline_yr.
    """
    n = len(MagG_dered)
    m_out = np.empty(n, dtype=float)
    vx_out = np.empty(n, dtype=float)
    vy_out = np.empty(n, dtype=float)
    n_rejected = 0
    todo = np.arange(n)
    while len(todo) > 0:
        k = len(todo)
        del_m = 1.0 + 11.0 * rng.power(0.35, size=k)
        fl1 = 1.0 / (1.0 + 10.0 ** (-0.4 * del_m))
        mg1 = -2.5 * np.log10(fl1) + MagG_dered[todo]
        mg2 = -2.5 * np.log10(np.maximum(1.0 - fl1, 1e-12)) + MagG_dered[todo]
        m1 = 10.0 ** poly_eval(POLY_MV, np.clip(mg1, 3.0, 16.5))
        m2 = 10.0 ** poly_eval(POLY_MV, np.clip(mg2, 3.0, 16.5))
        m_true = m1 + m2

        a_max_au = np.maximum(np.minimum(theta_res_arcsec * d_pc[todo], 0.3 * s_outer_kau[todo] * 1e3), 0.02)
        a_in_au = 10.0 ** rng.uniform(math.log10(0.01), np.log10(a_max_au))
        e_in = np.clip(rng.power(1.2, size=k), 0.001, 0.95)
        _, _, vt_in = kepler_3d_projection(rng, e_in)

        alp = 3.5
        r_cl = (m1 * m2 * np.abs(m1 ** (alp - 1.0) - m2 ** (alp - 1.0))) / (m_true * (m1 ** alp + m2 ** alp))
        p_in_yr = np.sqrt((a_in_au ** 3) / np.maximum(m_true, 0.08))
        alpha_pb_mas = 1e3 * r_cl * a_in_au / d_pc[todo]
        phase_frac = np.minimum(baseline_yr / p_in_yr, 1.0)
        wobble_mas = alpha_pb_mas * np.sin(0.5 * math.pi * phase_frac) ** 2

        ruwe_pass = wobble_mas < 0.75
        ratio = baseline_yr / np.maximum(p_in_yr, 1e-6)
        avg_fac = np.where(ratio > 1.0, np.abs(np.sin(math.pi * ratio)) / (math.pi * ratio), 1.0)
        v_rel_in_kms = 1e-3 * np.sqrt(G_SI * M_SUN * m_true / (a_in_au * AU_M)) * vt_in
        v_kick = r_cl * v_rel_in_kms * avg_fac
        phi_k = rng.uniform(0.0, 2.0 * math.pi, k)

        m_out[todo[ruwe_pass]] = m_true[ruwe_pass]
        vx_out[todo[ruwe_pass]] = (v_kick * np.cos(phi_k))[ruwe_pass]
        vy_out[todo[ruwe_pass]] = (v_kick * np.sin(phi_k))[ruwe_pass]
        todo = todo[~ruwe_pass]
        n_rejected += len(todo)
    if return_n_rejected:
        return m_out, vx_out, vy_out, n_rejected
    return m_out, vx_out, vy_out


def elbadry_vp_ceiling(
    s_kau: np.ndarray,
    vx_obs: np.ndarray,
    vy_obs: np.ndarray,
    sig_vx: np.ndarray,
    sig_vy: np.ndarray,
) -> np.ndarray:
    """Upstream El-Badry, Rix & Heintz (2021) proper-motion cut in velocity units (km/s).

    Their Eq. 3, dmu <= dmu_orbit + 2 sigma_dmu, with dmu_orbit from Eqs. 6-7 (2.1 km/s (s / 1000 au)^-1/2,
    a 5 Msun circular orbit) and sigma_dmu from Eq. 5: the per-axis errors projected onto the observed
    difference vector, sigma = sqrt(sig_x^2 vx^2 + sig_y^2 vy^2) / |v|.
    """
    v = np.maximum(np.hypot(vx_obs, vy_obs), 1e-12)
    sig_proj = np.sqrt((sig_vx * vx_obs) ** 2 + (sig_vy * vy_obs) ** 2) / v
    return 2.1 * (s_kau ** -0.5) + 2.0 * sig_proj


def simulate_ensemble(
    C: dict[str, np.ndarray],
    idx: np.ndarray,
    rng: np.random.Generator,
    model: str = "newton",
    e_mode: str = "hwang_sep",
    n_rep: int = 25,
    aq_override: float | None = None,
    apply_elbadry_cut: bool = True,
    baseline_yr: float | None = None,
    pm_err_scale: float = 1.0,
) -> dict[str, np.ndarray | float | int]:
    """Generate pure-binary and RUWE-surviving triple vtilde templates, preserving survival counts.

    baseline_yr defaults to the catalogue's own astrometric baseline (C["baseline_yr"]: 34 months for DR3, 66 for DR4).
    """
    if baseline_yr is None:
        baseline_yr = float(C.get("baseline_yr", BASELINE_YR_DR3))
    ii = np.repeat(idx, n_rep)
    n = len(ii)
    s_kau = C["s_kau"][ii]
    s_m = C["s_m"][ii]
    dm = C["dm"][ii]
    m1_cat = C["M1"][ii]
    m2_cat = C["M2"][ii]
    vc_cat = C["vc"][ii]
    mg1_0 = C.get("MagG1_0", C["MagG1"])[ii]
    mg2_0 = C.get("MagG2_0", C["MagG2"])[ii]
    g_ext = C["env"]["g_ext_ms2"][ii] if "env" in C and "g_ext_ms2" in C["env"] else None

    e = draw_eccentricities(rng, s_kau, e_mode, C=C, ii=ii)
    beta_a = 1.0 if e_mode == "opik_thermal" else 1.6
    _, r_over_s, vt_unit = kepler_3d_projection(rng, e, beta_a=beta_a)
    r3d_m = s_m * r_over_s

    gam_bin = gamma_boost(model, r3d_m, m1_cat, m2_cat, aq_override=aq_override, g_ext_ms2=g_ext)
    vp_bin_clean = vc_cat * vt_unit * np.sqrt(gam_bin)
    ang = rng.uniform(0.0, 2.0 * math.pi, n)
    vx_bin = vp_bin_clean * np.cos(ang)
    vy_bin = vp_bin_clean * np.sin(ang)

    sig_vx = KAPPA * dm * C["sig_mua"][ii] * pm_err_scale
    sig_vy = KAPPA * dm * C["sig_mud"][ii] * pm_err_scale
    nx = rng.standard_normal(n) * sig_vx
    ny = rng.standard_normal(n) * sig_vy

    vp_bin_obs = np.hypot(vx_bin + nx, vy_bin + ny)
    vt_bin_obs = vp_bin_obs / vc_cat

    u_opt = rng.random(n)
    has_a = (u_opt < 0.40) | (u_opt >= 0.70)
    has_b = u_opt >= 0.40

    m1_tr, vkx_a, vky_a = simulate_inner_triple_kick(rng, mg1_0, dm, s_kau, baseline_yr=baseline_yr)
    m2_tr, vkx_b, vky_b = simulate_inner_triple_kick(rng, mg2_0, dm, s_kau, baseline_yr=baseline_yr)
    m1_eff = np.where(has_a, m1_tr, m1_cat)
    m2_eff = np.where(has_b, m2_tr, m2_cat)
    vkx = np.where(has_a, vkx_a, 0.0) - np.where(has_b, vkx_b, 0.0)
    vky = np.where(has_a, vky_a, 0.0) - np.where(has_b, vky_b, 0.0)

    gam_tr = gamma_boost(model, r3d_m, m1_eff, m2_eff, aq_override=aq_override, g_ext_ms2=g_ext)
    mass_boost = np.sqrt((m1_eff + m2_eff) / (m1_cat + m2_cat))
    vp_tr_outer = vc_cat * mass_boost * vt_unit * np.sqrt(gam_tr)
    vx_tr = vp_tr_outer * np.cos(ang) + vkx
    vy_tr = vp_tr_outer * np.sin(ang) + vky
    vp_tr_obs = np.hypot(vx_tr + nx, vy_tr + ny)
    vt_tr_obs = vp_tr_obs / vc_cat

    is_dr4 = bool(C.get("is_dr4", np.array([0]))[0])
    if is_dr4:
        ceil_bin = ceil_tr = np.full(n, 5.0)
    else:
        ceil_bin = elbadry_vp_ceiling(s_kau, vx_bin + nx, vy_bin + ny, sig_vx, sig_vy)
        ceil_tr = elbadry_vp_ceiling(s_kau, vx_tr + nx, vy_tr + ny, sig_vx, sig_vy)
    if apply_elbadry_cut:
        ok_bin = vp_bin_obs <= ceil_bin
        ok_tr = vp_tr_obs <= ceil_tr
    else:
        ok_bin = np.ones(n, dtype=bool)
        ok_tr = np.ones(n, dtype=bool)

    return {
        "n_total": int(n),
        "vt_bin": vt_bin_obs[ok_bin],
        "vt_tr": vt_tr_obs[ok_tr],
        "surv_bin": float(np.mean(ok_bin)),
        "surv_tr": float(np.mean(ok_tr)),
    }


def mix_samples(ens: dict, f_multi: float, rng: np.random.Generator) -> np.ndarray:
    """Combine surviving pure-binary and triple draws in proportion to (1 - f) and f."""
    vb, vt = ens["vt_bin"], ens["vt_tr"]
    f = float(np.clip(f_multi, 0.0, 0.95))
    # len(vb) and len(vt) already carry the upstream El-Badry survival fractions relative to n_total:
    nb = min(int(round((1.0 - f) * len(vb))), len(vb))
    nt = min(int(round(f * len(vt))), len(vt))
    if nt == 0:
        return vb
    if nb == 0:
        return vt
    ib = rng.choice(len(vb), size=nb, replace=False) if nb < len(vb) else np.arange(len(vb))
    it = rng.choice(len(vt), size=nt, replace=False) if nt < len(vt) else np.arange(len(vt))
    return np.concatenate([vb[ib], vt[it]])


# ============================================================================
# 4. Estimators E1, E2, E2-wide & Survival-Weighted E3 Likelihood
# ============================================================================

HIST_EDGES = np.linspace(0.0, 2.5, 26)  # 25 bins of width 0.10 in vtilde


def hist_probs_raw(vt_arr: np.ndarray, n_total: int, edges: np.ndarray = HIST_EDGES) -> np.ndarray:
    """Unnormalized histogram probability vector per pre-cut system (preserving survival weight)."""
    sub = vt_arr[(vt_arr >= edges[0]) & (vt_arr < edges[-1])]
    if len(sub) == 0 or n_total <= 0:
        return np.zeros(len(edges) - 1, dtype=float)
    h, _ = np.histogram(sub, bins=edges)
    return h.astype(float) / float(n_total)


def mixture_hist_probs(ens: dict, f: float, edges: np.ndarray = HIST_EDGES, eps: float = 1e-6) -> np.ndarray:
    """Normalized histogram PDF of survival-weighted mixture (1 - f)*bin + f*triple on [0, 2.5]."""
    n_tot = int(ens.get("n_total", max(len(ens["vt_bin"]), 1)))
    pb = hist_probs_raw(ens["vt_bin"], n_tot, edges=edges)
    pt = hist_probs_raw(ens["vt_tr"], n_tot, edges=edges)
    p = (1.0 - f) * pb + f * pt
    s = float(np.sum(p))
    if s <= 0.0:
        p = np.full(len(edges) - 1, 1.0 / (len(edges) - 1))
    else:
        p = p / s
    p = np.maximum(p, eps)
    return p / np.sum(p)


def fit_fmulti_validation(
    vt_data: np.ndarray,
    ens_newton_val: dict,
) -> dict[str, float]:
    """Calibrate multiplicity fraction f_multi on the Newtonian validation zone s in [0.2, 2.0) kau."""
    h_obs, _ = np.histogram(vt_data[(vt_data >= HIST_EDGES[0]) & (vt_data < HIST_EDGES[-1])], bins=HIST_EDGES)
    n_obs = int(np.sum(h_obs))

    def nll(f: float) -> float:
        p = mixture_hist_probs(ens_newton_val, f)
        return -float(np.sum(h_obs * np.log(np.maximum(p, 1e-12))))

    res = minimize_scalar(nll, bounds=(0.0, 0.85), method="bounded")
    f_best = float(res.x)

    med_obs_tr = float(np.median(vt_data[vt_data < math.sqrt(2.0)]))
    med_obs_full = float(np.median(vt_data))
    rng = np.random.default_rng(20261128)
    vt_sim = mix_samples(ens_newton_val, f_best, rng)
    med_sim_tr = float(np.median(vt_sim[vt_sim < math.sqrt(2.0)]))
    med_sim_full = float(np.median(vt_sim))
    rel_err_tr = (med_sim_tr - med_obs_tr) / med_obs_tr

    return {
        "f_multi_best": f_best,
        "n_val_in_hist": n_obs,
        "med_obs_trunc_sqrt2": med_obs_tr,
        "med_sim_trunc_sqrt2": med_sim_tr,
        "rel_offset_trunc_sqrt2": rel_err_tr,
        "gate_d1_pass_lt_2pct": abs(rel_err_tr) < 0.02,
        "med_obs_full": med_obs_full,
        "med_sim_full": med_sim_full,
    }


def e3_log_likelihood(
    vt_data: np.ndarray,
    ens: dict,
    f_fixed: float,
) -> dict[str, float]:
    """Compute survival-weighted E3 multinomial/Poisson log-likelihood at fixed and profiled f_multi."""
    h_obs, _ = np.histogram(vt_data[(vt_data >= HIST_EDGES[0]) & (vt_data < HIST_EDGES[-1])], bins=HIST_EDGES)

    def nll(f: float) -> float:
        p = mixture_hist_probs(ens, f)
        return -float(np.sum(h_obs * np.log(np.maximum(p, 1e-12))))

    nll_fixed = nll(f_fixed)
    prof = minimize_scalar(nll, bounds=(0.0, 0.85), method="bounded")
    return {
        "nll_fixed_f": float(nll_fixed),
        "nll_profiled_f": float(prof.fun),
        "f_profiled": float(prof.x),
        "n_in_hist": int(np.sum(h_obs)),
    }


def estimate_gamma_from_template(
    vt_data: np.ndarray,
    f_multi: float,
    C: dict[str, np.ndarray],
    idx: np.ndarray,
    rng: np.random.Generator,
    trunc: float | None = math.sqrt(2.0),
    n_boot: int = 200,
    e_mode: str = "hwang_sep",
    baseline_yr: float | None = None,
    pm_err_scale: float = 1.0,
) -> dict[str, float]:
    """Invert observed median(vtilde) into effective constant gamma = G_eff/G_N via zone-matched noisy template."""
    if baseline_yr is None:
        baseline_yr = float(C.get("baseline_yr", BASELINE_YR_DR3))
    if len(vt_data) == 0:
        return {"gamma": float("nan"), "lo": float("nan"), "hi": float("nan"), "med_obs": float("nan")}

    def trunc_med(arr: np.ndarray) -> float:
        sub = arr if trunc is None else arr[arr < trunc]
        return float(np.median(sub)) if len(sub) > 0 else float("nan")

    med_obs = trunc_med(vt_data)
    n = len(vt_data)
    b_meds = np.empty(n_boot, dtype=float)
    for b in range(n_boot):
        draw = vt_data[rng.integers(0, n, size=n)]
        b_meds[b] = trunc_med(draw)
    med_lo, med_hi = np.nanpercentile(b_meds, [16.0, 84.0])

    n_rep = max(20, min(60, 25000 // max(len(idx), 1)))
    ii = np.repeat(idx, n_rep)
    m = len(ii)
    e = draw_eccentricities(rng, C["s_kau"][ii], "thermal" if e_mode == "opik_thermal" else e_mode, C=C, ii=ii)
    beta_a = 1.0 if e_mode == "opik_thermal" else 1.6
    _, _, vt_unit = kepler_3d_projection(rng, e, beta_a=beta_a)
    vc_cat = C["vc"][ii]
    dm = C["dm"][ii]
    mg1_0 = C.get("MagG1_0", C["MagG1"])[ii]
    mg2_0 = C.get("MagG2_0", C["MagG2"])[ii]
    ang = rng.uniform(0.0, 2.0 * math.pi, m)
    nx = rng.standard_normal(m) * (KAPPA * dm * C["sig_mua"][ii] * pm_err_scale)
    ny = rng.standard_normal(m) * (KAPPA * dm * C["sig_mud"][ii] * pm_err_scale)

    is_tr = rng.random(m) < f_multi
    u_opt = rng.random(m)
    has_a = is_tr & ((u_opt < 0.40) | (u_opt >= 0.70))
    has_b = is_tr & (u_opt >= 0.40)
    m1_tr, vkx_a, vky_a = simulate_inner_triple_kick(rng, mg1_0, dm, C["s_kau"][ii], baseline_yr=baseline_yr)
    m2_tr, vkx_b, vky_b = simulate_inner_triple_kick(rng, mg2_0, dm, C["s_kau"][ii], baseline_yr=baseline_yr)
    m1_eff = np.where(has_a, m1_tr, C["M1"][ii])
    m2_eff = np.where(has_b, m2_tr, C["M2"][ii])
    mass_boost = np.sqrt((m1_eff + m2_eff) / (C["M1"][ii] + C["M2"][ii]))
    vkx = np.where(has_a, vkx_a, 0.0) - np.where(has_b, vkx_b, 0.0)
    vky = np.where(has_a, vky_a, 0.0) - np.where(has_b, vky_b, 0.0)
    is_dr4 = bool(C.get("is_dr4", np.array([0]))[0])
    sig_vx = KAPPA * dm * C["sig_mua"][ii] * pm_err_scale
    sig_vy = KAPPA * dm * C["sig_mud"][ii] * pm_err_scale
    s_tpl = C["s_kau"][ii]

    gam_grid = np.concatenate([np.linspace(0.65, 2.0, 55), np.linspace(2.1, 10.0, 32)])
    med_grid = np.empty_like(gam_grid)
    for gi, gval in enumerate(gam_grid):
        vp_o = vc_cat * mass_boost * vt_unit * math.sqrt(gval)
        vxo = vp_o * np.cos(ang) + vkx + nx
        vyo = vp_o * np.sin(ang) + vky + ny
        vpo = np.hypot(vxo, vyo)
        vp_ceil = np.full(m, 5.0) if is_dr4 else elbadry_vp_ceiling(s_tpl, vxo, vyo, sig_vx, sig_vy)
        vto = (vpo / vc_cat)[vpo <= vp_ceil]
        med_grid[gi] = trunc_med(vto)

    med_mono = np.maximum.accumulate(med_grid)
    gam_hat = float(np.interp(med_obs, med_mono, gam_grid))
    gam_lo = float(np.interp(med_lo, med_mono, gam_grid))
    gam_hi = float(np.interp(med_hi, med_mono, gam_grid))
    return {"gamma": gam_hat, "lo": gam_lo, "hi": gam_hi, "med_obs": med_obs}


# ============================================================================
# 5. Exact Non-Keplerian 3D QI Orbit Integrator & Chae Methodology Forensics
# ============================================================================

def _phi_rel_simple(r_m: np.ndarray, gm: np.ndarray, aq: float) -> np.ndarray:
    rq = np.sqrt(np.maximum(gm, 1e-30) / aq)
    w = 2.0 * r_m / rq
    return -0.5 * gm / r_m + (gm / rq) * (-np.sqrt(1.0 + w * w) / w + np.arcsinh(w))


def _phi_eq8(r_m: np.ndarray, gm: np.ndarray, aq: float) -> np.ndarray:
    rq = np.sqrt(np.maximum(gm, 1e-30) / aq)
    u = r_m / rq
    return (gm / rq) * (-np.sqrt(1.0 + u * u) / u + np.arcsinh(u))


def exact_central_potential(
    model: str,
    r_m: np.ndarray,
    m1_msun: np.ndarray,
    m2_msun: np.ndarray,
    a1b_aq: float | None = None,
) -> np.ndarray:
    """Exact analytical effective potential Phi(r) whose derivative dPhi/dr equals gamma(r) G M_tot / r^2."""
    gm1 = G_SI * M_SUN * m1_msun
    gm2 = G_SI * M_SUN * m2_msun
    gmt = gm1 + gm2
    aq = AQ_PUBLISHED
    a1b = a1b_aq or AQ_PUBLISHED
    if model == "newton":
        return -gmt / r_m
    if model == "qi_ml19_perstar":
        return _phi_rel_simple(r_m, gm2, aq) + _phi_rel_simple(r_m, gm1, aq)
    if model == "qi_calibrated_a1b":
        return _phi_rel_simple(r_m, gm2, a1b) + _phi_rel_simple(r_m, gm1, a1b)
    if model == "qi_rel_simple":
        return _phi_rel_simple(r_m, gmt, aq)
    if model == "qi_eq8_mutual":
        return _phi_eq8(r_m, gmt, aq)
    if model == "qi_eq8_a1b":
        return _phi_eq8(r_m, gmt, a1b)
    raise ValueError(f"Unsupported exact potential model: {model}")


def run_exact_nonkeplerian_orbit_check(
    C: dict[str, np.ndarray],
    a1b_aq: float | None,
    seed: int = 20261129,
    n_sys: int = 45000,
) -> dict:
    """Integrate exact 3D non-Keplerian orbits in QI's central potential across a dN/da ~ a^{-1.6} universe.

    Tests whether eccentric apocenter loitering in QI's logarithmic-like potential lowers predicted
    vtilde relative to A8's Kepler-scaling approximation, and checks the sky velocity-position angle psi.
    """
    rng = np.random.default_rng(seed)
    mask = C["cuts"]["primary_rv_banik"]
    deep_idx = np.where(mask & (C["s_kau"] >= 2.0) & (C["s_kau"] < 30.0) & (C["log_gN"] < -10.0))[0]
    obs_vt = C["vt"][deep_idx]
    obs_psi = C["psi_deg"][deep_idx]

    out_models = {}
    ng = 96
    th = (np.arange(ng) + 0.5) * (math.pi / ng)
    cos_th = np.cos(th)[None, :]
    sin_th = np.sin(th)[None, :]
    dth = math.pi / ng

    for mk in ("newton", "qi_eq8_a1b", "qi_eq8_mutual", "qi_rel_simple", "qi_calibrated_a1b", "qi_ml19_perstar"):
        pick = rng.choice(deep_idx, size=n_sys, replace=True)
        m1, m2 = C["M1"][pick], C["M2"][pick]
        mtot = m1 + m2
        dm = C["dm"][pick]
        sig_vx = KAPPA * dm * C["sig_mua"][pick]
        sig_vy = KAPPA * dm * C["sig_mud"][pick]

        a_lo, a_hi, beta_a = 2.0, 180.0, 1.6
        p = 1.0 - beta_a
        a_kau = (a_lo ** p + rng.random(n_sys) * (a_hi ** p - a_lo ** p)) ** (1.0 / p)
        a_m = a_kau * 1e3 * AU_M
        e = draw_eccentricities(rng, a_kau, "hwang_sep")
        rmin = a_m * (1.0 - e)
        rmax = a_m * (1.0 + e)

        phi_min = exact_central_potential(mk, rmin, m1, m2, a1b_aq=a1b_aq)
        phi_max = exact_central_potential(mk, rmax, m1, m2, a1b_aq=a1b_aq)
        inv_diff = 1.0 / (rmin * rmin) - 1.0 / (rmax * rmax)
        L2 = np.maximum(2.0 * (phi_max - phi_min) / np.maximum(inv_diff, 1e-60), 0.0)
        L = np.sqrt(L2)
        E = 0.5 * L2 / (rmax * rmax) + phi_max

        r_g = a_m[:, None] * (1.0 - e[:, None] * cos_th)
        phi_g = exact_central_potential(mk, r_g, m1[:, None], m2[:, None], a1b_aq=a1b_aq)
        vr_g = np.sqrt(np.maximum(2.0 * (E[:, None] - phi_g) - L2[:, None] / (r_g * r_g), 1e-20))
        dt_dth = (a_m[:, None] * e[:, None] * sin_th) / vr_g
        dphi_dth = (L[:, None] / (r_g * r_g)) * dt_dth

        t_cum = np.cumsum(dt_dth * dth, axis=1)
        phi_cum = np.cumsum(dphi_dth * dth, axis=1)
        t_draw = rng.random(n_sys) * t_cum[:, -1]
        idx_c = np.clip(np.sum(t_cum < t_draw[:, None], axis=1), 0, ng - 1)
        rows_ar = np.arange(n_sys)

        r_d = r_g[rows_ar, idx_c]
        sgn = rng.choice([-1.0, 1.0], size=n_sys)
        vr_d = vr_g[rows_ar, idx_c] * sgn
        vt_d = L / r_d
        phi_d = phi_cum[rows_ar, idx_c] * sgn

        rx, ry = r_d * np.cos(phi_d), r_d * np.sin(phi_d)
        vx = vr_d * np.cos(phi_d) - vt_d * np.sin(phi_d)
        vy = vr_d * np.sin(phi_d) + vt_d * np.cos(phi_d)

        om = rng.uniform(0.0, 2.0 * math.pi, n_sys)
        ci = rng.uniform(-1.0, 1.0, n_sys)
        cw, sw = np.cos(om), np.sin(om)
        xs = rx * cw - ry * sw
        ys = (rx * sw + ry * cw) * ci
        vxs = (vx * cw - vy * sw) * 1e-3 + rng.standard_normal(n_sys) * sig_vx
        vys = ((vx * sw + vy * cw) * ci) * 1e-3 + rng.standard_normal(n_sys) * sig_vy

        s_m = np.maximum(np.hypot(xs, ys), 1e6)
        s_kau = s_m / (1e3 * AU_M)
        gn = G_SI * M_SUN * mtot / (s_m * s_m)
        vc = 1e-3 * np.sqrt(G_SI * M_SUN * mtot / s_m)
        vp_obs = np.hypot(vxs, vys)
        vt_obs = vp_obs / vc
        cos_p = np.abs(xs * vxs + ys * vys) / (s_m * np.maximum(vp_obs, 1e-12))
        psi_d = np.rad2deg(np.arccos(np.clip(cos_p, 0.0, 1.0)))

        if bool(C.get("is_dr4", np.array([0]))[0]):
            vp_ceil = np.full(n_sys, 5.0)  # same flat ceiling as the DR4 query and simulate_ensemble in DR4 mode
        else:
            vp_ceil = elbadry_vp_ceiling(s_kau, vxs, vys, sig_vx, sig_vy)
        sel = (s_kau >= 2.0) & (s_kau < 30.0) & (np.log10(gn) < -10.0)
        sel_eb = sel & (vp_obs <= vp_ceil)

        aq_ov = a1b_aq if "a1b" in mk else None
        ens_kep = simulate_ensemble(C, deep_idx, rng, model=mk, e_mode="hwang_sep", n_rep=25, aq_override=aq_ov)
        out_models[mk] = {
            "exact_3d_pure_med_vt": round(float(np.median(vt_obs[sel_eb])), 4),
            "kepler_scaled_pure_med_vt": round(float(np.median(ens_kep["vt_bin"])), 4),
            "exact_elbadry_survival": round(float(np.sum(sel_eb) / max(np.sum(sel), 1)), 4),
            "exact_3d_med_psi_deg": round(float(np.median(psi_d[sel_eb])), 2),
        }

    return {
        "n_obs_deep_2_30kau": int(len(deep_idx)),
        "obs_med_vt_full": round(float(np.median(obs_vt)), 4),
        "obs_med_vt_trunc_sqrt2": round(float(np.median(obs_vt[obs_vt < math.sqrt(2.0)])), 4),
        "obs_med_psi_deg": round(float(np.median(obs_psi)), 2),
        "models_pure_binary": out_models,
    }


def run_chae_methodology_forensics(C: dict[str, np.ndarray], seed: int = 20261130) -> list[dict]:
    """Compare estimator/prior sensitivity on chae_vp50_norv (0.2-30 kau), self-calibrating f_multi per prior."""
    rng = np.random.default_rng(seed)
    mask_c = C["cuts"]["chae_vp50_norv"] & (C["s_kau"] >= 0.2) & (C["s_kau"] < 30.0)
    val_c = np.where(mask_c & (C["s_kau"] < 2.0))[0]
    if len(val_c) == 0:
        return []
    # Chae's per-pair eccentricities exist only in the Zenodo DR3 catalogue; a DR4 export has none.
    has_csv_e = bool(np.any(mask_c) and np.all(np.isfinite(C["e_csv"][mask_c])))
    ens_v_hw = simulate_ensemble(C, val_c, rng, model="newton", e_mode="hwang_sep", n_rep=12)
    f_hw = fit_fmulti_validation(C["vt"][val_c], ens_v_hw)["f_multi_best"]
    f_csve = f_csve_raw = None
    if has_csv_e:
        ens_v_csve = simulate_ensemble(C, val_c, rng, model="newton", e_mode="csv_individual", n_rep=12)
        f_csve = fit_fmulti_validation(C["vt"][val_c], ens_v_csve)["f_multi_best"]
        f_csve_raw = fit_fmulti_validation(C["vt_raw"][val_c], ens_v_csve)["f_multi_best"]

    rows_out = []
    for lo, hi, label in GN_BINS:
        ic = np.where(mask_c & (C["log_gN"] >= lo) & (C["log_gN"] < hi))[0]
        if len(ic) < 10:
            continue
        g_e2_hw = estimate_gamma_from_template(C["vt"][ic], f_hw, C, ic, rng, trunc=math.sqrt(2.0), n_boot=40, e_mode="hwang_sep")["gamma"]
        g_e1_hw = estimate_gamma_from_template(C["vt"][ic], f_hw, C, ic, rng, trunc=None, n_boot=40, e_mode="hwang_sep")["gamma"]
        g_e1_csve = g_e1_raw_csve = None
        if has_csv_e:
            g_e1_csve = estimate_gamma_from_template(C["vt"][ic], f_csve, C, ic, rng, trunc=None, n_boot=40, e_mode="csv_individual")["gamma"]
            g_e1_raw_csve = estimate_gamma_from_template(C["vt_raw"][ic], f_csve_raw, C, ic, rng, trunc=None, n_boot=40, e_mode="csv_individual")["gamma"]
        rows_out.append({
            "log_gN_lo": lo,
            "log_gN_hi": hi,
            "label": label,
            "n_chae_norv": int(len(ic)),
            "f_multi_hwang": round(f_hw, 4),
            "csv_e_available": has_csv_e,
            "f_multi_csv_e": None if f_csve is None else round(f_csve, 4),
            "gamma_E2_hwang_persp": round(g_e2_hw, 4),
            "gamma_E1_hwang_persp": round(g_e1_hw, 4),
            "gamma_E1_csv_e_persp": None if g_e1_csve is None else round(g_e1_csve, 4),
            "gamma_E1_csv_e_raw_nopersp": None if g_e1_raw_csve is None else round(g_e1_raw_csve, 4),
        })
    return rows_out


# ============================================================================
# 6. Full Gaia DR3 Pipeline, Environmental Split & Synthetic DR4 Forecast
# ============================================================================

MODEL_KEYS = [
    "newton",
    "mond_efe",
    "qi_ml19_perstar",
    "qi_ml19_equal",
    "qi_eq8_mutual",
    "qi_mc25_additive",
    "qi_rel_simple",
    "qi_calibrated_a1b",
    "qi_calibrated_a1",
    "qi_eq8_a1b",
    "qi_c7_gal_cap",
    "qi_c8_hybrid_efe",
]

MODEL_LABELS = {
    "newton": "Newtonian gravity (γ = 1)",
    "mond_efe": "MOND + Galactic EFE (g_e = 1.8 a₀, plateau γ ≈ 1.38)",
    "qi_ml19_perstar": "QI authoritative: McCulloch & Lucio 2019 per-star (Θ = 8.8×10²⁶ m)",
    "qi_ml19_equal": "QI authoritative: McCulloch & Lucio 2019 Eq. 13 equal-mass",
    "qi_eq8_mutual": "QI editorial: McCulloch 2017 Eq. 8 applied to mutual binary g_N",
    "qi_mc25_additive": "QI authoritative: McCulloch 2025 additive law (a = g_N + 2c²/Θ)",
    "qi_rel_simple": "QI editorial: relative-coordinate simple-μ (Θ = 8.8×10²⁶ m)",
    "qi_calibrated_a1b": "QI editorial: SPARC A1b-calibrated per-star (Θ ≈ 1.37×10²⁷ m)",
    "qi_calibrated_a1": "QI editorial: SPARC A1-calibrated per-star (Θ ≈ 1.23×10²⁷ m)",
    "qi_eq8_a1b": "QI editorial: SPARC A1b-calibrated mutual Eq. 8 (Θ ≈ 1.37×10²⁷ m)",
    "qi_c7_gal_cap": "QI editorial: combined Galactic cap a + g_ext (A15 C7, no high-g_N gate)",
    "qi_c8_hybrid_efe": "QI editorial: n = 2 high-g_N gate + Galactic EFE cap (A15 C8)",
}


def run_cut_analysis(
    C: dict[str, np.ndarray],
    cut_name: str,
    a1_scale: float | None,
    a1b_scale: float | None,
    seed: int = 20261128,
    detailed: bool = True,
    n_rep_models: int | None = None,
) -> dict:
    """Run validation calibration, 2-30 kau & 30-50 kau zones, and binned acceleration QI test."""
    rng = np.random.default_rng(seed)
    mask = C["cuts"][cut_name]
    val_idx = np.where(mask & (C["s_kau"] >= 0.2) & (C["s_kau"] < 2.0))[0]
    test_idx = np.where(mask & (C["s_kau"] >= 2.0) & (C["s_kau"] < 30.0))[0]
    wide3050_idx = np.where(mask & (C["s_kau"] >= 30.0) & (C["s_kau"] < 50.0))[0]

    ens_val = simulate_ensemble(C, val_idx, rng, model="newton", e_mode="hwang_sep", n_rep=12)
    cal = fit_fmulti_validation(C["vt"][val_idx], ens_val)
    f_cal = cal["f_multi_best"]

    aq_map = {
        "qi_calibrated_a1": a1_scale or AQ_PUBLISHED,
        "qi_calibrated_a1b": a1b_scale or AQ_PUBLISHED,
        "qi_eq8_a1b": a1b_scale or AQ_PUBLISHED,
    }

    vt_test = C["vt"][test_idx]
    e2_test = estimate_gamma_from_template(vt_test, f_cal, C, test_idx, rng, trunc=math.sqrt(2.0))
    e2w_test = estimate_gamma_from_template(vt_test, f_cal, C, test_idx, rng, trunc=2.2)
    e1_test = estimate_gamma_from_template(vt_test, f_cal, C, test_idx, rng, trunc=None)

    e_band = {}
    for emode in ("hwang_sep", "thermal", "superthermal"):
        ens_e = simulate_ensemble(C, test_idx, rng, model="newton", e_mode=emode, n_rep=15)
        v_sim_n = mix_samples(ens_e, f_cal, rng)
        med_n = float(np.median(v_sim_n[v_sim_n < math.sqrt(2.0)]))
        med_d = float(np.median(vt_test[vt_test < math.sqrt(2.0)]))
        e_band[emode] = round((med_d / med_n) ** 2, 4)

    models_test = {}
    for mk in MODEL_KEYS:
        ens_m = simulate_ensemble(
            C, test_idx, rng, model=mk, e_mode="hwang_sep", n_rep=n_rep_models or (18 if detailed else 10),
            aq_override=aq_map.get(mk),
        )
        ll = e3_log_likelihood(vt_test, ens_m, f_cal)
        v_mix = mix_samples(ens_m, f_cal, rng)
        ll["pred_med_trunc_sqrt2"] = float(np.median(v_mix[v_mix < math.sqrt(2.0)]))
        ll["pred_med_trunc_2p2"] = float(np.median(v_mix[v_mix < 2.2]))
        ll["pred_med_full"] = float(np.median(v_mix))
        ll["elbadry_survival_bin"] = ens_m["surv_bin"]
        models_test[mk] = ll

    ref_nll_f = models_test["newton"]["nll_fixed_f"]
    ref_nll_p = models_test["newton"]["nll_profiled_f"]
    for mk in MODEL_KEYS:
        models_test[mk]["dnll_vs_newton_fixed_f"] = models_test[mk]["nll_fixed_f"] - ref_nll_f
        models_test[mk]["dnll_vs_newton_profiled_f"] = models_test[mk]["nll_profiled_f"] - ref_nll_p

    vt_3050 = C["vt"][wide3050_idx]
    wide_30_50_summary = {
        "n_pairs": int(len(wide3050_idx)),
        "med_vt_full": float(np.median(vt_3050)) if len(vt_3050) > 0 else float("nan"),
        "med_vt_trunc_sqrt2": float(np.median(vt_3050[vt_3050 < math.sqrt(2.0)])) if len(vt_3050) > 0 else float("nan"),
        "log_gN_med": float(np.median(C["log_gN"][wide3050_idx])) if len(wide3050_idx) > 0 else float("nan"),
    }

    out = {
        "cut_name": cut_name,
        "n_val": int(len(val_idx)),
        "n_test": int(len(test_idx)),
        "n_30_50_kau": int(len(wide3050_idx)),
        "wide_30_50_kau_summary": wide_30_50_summary,
        "validation_calibration": cal,
        "test_zone_estimators": {
            "E2_trunc_sqrt2": e2_test,
            "E2_wide_trunc_2p2": e2w_test,
            "E1_full_median": e1_test,
            "E2_eccentricity_band_approx": e_band,
        },
        "test_zone_models": models_test,
    }

    if not detailed:
        return out

    # Step 3: Binned by internal Newtonian acceleration g_N across the clean [0.2, 30.0) kau range
    binned = []
    all_sel = mask & (C["s_kau"] >= 0.2) & (C["s_kau"] < 30.0)
    # Also compute a separate sensitivity check on the ultra-deep bin when 30-50 kau pairs are included:
    ud_50_idx = np.where(mask & (C["s_kau"] >= 0.2) & (C["s_kau"] < 50.0) & (C["log_gN"] >= -11.8) & (C["log_gN"] < -10.5))[0]
    if len(ud_50_idx) >= 10:
        ud_50_e2 = estimate_gamma_from_template(C["vt"][ud_50_idx], f_cal, C, ud_50_idx, rng, trunc=math.sqrt(2.0), n_boot=150)
        out["wide_30_50_kau_summary"]["ultra_deep_incl_30_50_n"] = int(len(ud_50_idx))
        out["wide_30_50_kau_summary"]["ultra_deep_incl_30_50_E2"] = ud_50_e2
    bin_model_keys = (
        "newton", "mond_efe", "qi_ml19_perstar", "qi_eq8_mutual", "qi_rel_simple",
        "qi_calibrated_a1b", "qi_eq8_a1b", "qi_c7_gal_cap", "qi_c8_hybrid_efe", "qi_mc25_additive",
    )
    for lo, hi, label in GN_BINS:
        b_idx = np.where(all_sel & (C["log_gN"] >= lo) & (C["log_gN"] < hi))[0]
        if len(b_idx) < 10:
            continue
        v_obs = C["vt"][b_idx]
        gn_med = float(np.median(C["gN"][b_idx]))
        log_gn_med = float(math.log10(gn_med))
        s_med = float(np.median(C["s_kau"][b_idx]))
        m_med = float(np.median(C["mtot"][b_idx]))
        gext_med = float(np.median(C["env"]["g_ext_ms2"][b_idx]))

        e2_b = estimate_gamma_from_template(v_obs, f_cal, C, b_idx, rng, trunc=math.sqrt(2.0), n_boot=200)
        e2w_b = estimate_gamma_from_template(v_obs, f_cal, C, b_idx, rng, trunc=2.2, n_boot=150)
        e1_b = estimate_gamma_from_template(v_obs, f_cal, C, b_idx, rng, trunc=None, n_boot=150)

        e2_th = estimate_gamma_from_template(v_obs, f_cal, C, b_idx, rng, trunc=math.sqrt(2.0), n_boot=40, e_mode="opik_thermal")
        e2_st = estimate_gamma_from_template(v_obs, f_cal, C, b_idx, rng, trunc=math.sqrt(2.0), n_boot=40, e_mode="superthermal")
        g_th, g_st = e2_th["gamma"], e2_st["gamma"]

        r_med_m = s_med * 1e3 * AU_M
        m1_med = np.array([0.55 * m_med])
        m2_med = np.array([0.45 * m_med])
        r_arr = np.array([r_med_m])

        bin_models = {}
        n_rep_bin = max(25, min(80, 15000 // len(b_idx)))
        for mk in bin_model_keys:
            ens_bm = simulate_ensemble(C, b_idx, rng, model=mk, e_mode="hwang_sep", n_rep=n_rep_bin, aq_override=aq_map.get(mk))
            ll_bm = e3_log_likelihood(v_obs, ens_bm, f_cal)
            vmx = mix_samples(ens_bm, f_cal, rng)
            gam_th = float(gamma_boost(mk, r_arr, m1_med, m2_med, aq_override=aq_map.get(mk), g_ext_ms2=gext_med)[0])
            bin_models[mk] = {
                "gamma_3d_at_med": gam_th,
                "pred_med_trunc_sqrt2": float(np.median(vmx[vmx < math.sqrt(2.0)])),
                "pred_med_trunc_2p2": float(np.median(vmx[vmx < 2.2])),
                "elbadry_survival": ens_bm["surv_bin"],
                "nll_fixed_f": ll_bm["nll_fixed_f"],
                "nll_profiled_f": ll_bm["nll_profiled_f"],
            }
        nll0 = bin_models["newton"]["nll_fixed_f"]
        for mk in bin_models:
            bin_models[mk]["dnll_vs_newton"] = bin_models[mk]["nll_fixed_f"] - nll0

        binned.append({
            "log_gN_lo": lo,
            "log_gN_hi": hi,
            "label": label,
            "n": int(len(b_idx)),
            "log_gN_med": log_gn_med,
            "s_med_kau": s_med,
            "mtot_med_msun": m_med,
            "E2_trunc_sqrt2": e2_b,
            "E2_sys_band": [round(min(e2_b["gamma"], g_th, g_st), 4), round(max(e2_b["gamma"], g_th, g_st), 4)],
            "E2_wide_trunc_2p2": e2w_b,
            "E1_full_median": e1_b,
            "models": bin_models,
        })
    out["binned_acceleration"] = binned

    # Step 4: Direct low-g_N vtilde peak-shift distribution (g_N < 10^-10.0 m/s^2 across [0.2, 30) kau)
    low_idx = np.where(all_sel & (C["log_gN"] < -10.0))[0]
    v_low = C["vt"][low_idx]
    h_obs_low, _ = np.histogram(v_low[(v_low >= 0.0) & (v_low < 2.5)], bins=HIST_EDGES)
    low_hist = {
        "n_pairs": int(len(low_idx)),
        "obs_median_all": float(np.median(v_low)),
        "obs_median_trunc_sqrt2": float(np.median(v_low[v_low < math.sqrt(2.0)])),
        "edges": HIST_EDGES.tolist(),
        "obs_counts": h_obs_low.tolist(),
        "obs_density": (h_obs_low / max(len(low_idx) * 0.10, 1e-9)).tolist(),
        "models": {},
    }
    low_models = (
        "newton", "mond_efe", "qi_c8_hybrid_efe", "qi_c7_gal_cap",
        "qi_eq8_a1b", "qi_eq8_mutual", "qi_calibrated_a1b", "qi_ml19_perstar", "qi_mc25_additive",
    )
    for mk in low_models:
        ens_l = simulate_ensemble(C, low_idx, rng, model=mk, e_mode="hwang_sep", n_rep=55, aq_override=aq_map.get(mk))
        vmx = mix_samples(ens_l, f_cal, rng)
        p_l = mixture_hist_probs(ens_l, f_cal)
        ll_l = e3_log_likelihood(v_low, ens_l, f_cal)
        low_hist["models"][mk] = {
            "density": (p_l / 0.10).tolist(),
            "peak_bin_center": float(0.5 * (HIST_EDGES[int(np.argmax(p_l))] + HIST_EDGES[int(np.argmax(p_l)) + 1])),
            "median_all_surviving": float(np.median(vmx)),
            "median_trunc_sqrt2": float(np.median(vmx[vmx < math.sqrt(2.0)])),
            "elbadry_survival_bin": ens_l["surv_bin"],
            "nll_fixed_f": ll_l["nll_fixed_f"],
            "nll_profiled_f": ll_l["nll_profiled_f"],
        }
    nll_low_0 = low_hist["models"]["newton"]["nll_fixed_f"]
    for mk in low_hist["models"]:
        low_hist["models"][mk]["dnll_vs_newton"] = low_hist["models"][mk]["nll_fixed_f"] - nll_low_0
    out["low_gN_vtilde_distribution"] = low_hist

    # Step 5: Environmental / Galactic External-Field Split (log_gN < -9.5)
    env_idx = np.where(all_sel & (C["log_gN"] < -9.5))[0]
    z_abs = np.abs(C["env"]["z_gc_pc"][env_idx])
    z_med = float(np.median(z_abs))
    cos_gc = np.abs(C["env"]["cos_theta_gc"][env_idx])
    c_med = float(np.median(cos_gc))

    env_splits = {}
    for sname, sub_mask in [
        ("low_abs_z_gc", z_abs < z_med),
        ("high_abs_z_gc", z_abs >= z_med),
        ("perp_to_gc_axis", cos_gc < c_med),
        ("aligned_with_gc_axis", cos_gc >= c_med),
    ]:
        s_idx = env_idx[sub_mask]
        e2_s = estimate_gamma_from_template(C["vt"][s_idx], f_cal, C, s_idx, rng, trunc=math.sqrt(2.0), n_boot=150)
        env_splits[sname] = {
            "n": int(len(s_idx)),
            "g_ext_over_a0_med": float(np.median(C["env"]["g_ext_over_a0"][s_idx])),
            "abs_z_pc_med": float(np.median(np.abs(C["env"]["z_gc_pc"][s_idx]))),
            "E2_gamma": e2_s["gamma"],
            "E2_lo": e2_s["lo"],
            "E2_hi": e2_s["hi"],
        }
    out["environmental_split"] = env_splits
    return out


def run_dr4_injection_forecast(
    C: dict[str, np.ndarray],
    a1b_scale: float | None,
    seed: int = 20261202,
    native_f_multi: float | None = None,
    include_binned: bool = True,
) -> dict:
    """Synthetic injection-recovery for Gaia DR4 (66-month baseline, flat 5 km/s ceiling).

    Two modes:
      - DR3 catalogue loaded (default): a *forecast* that rescales DR3 proper-motion errors to DR4's 66-month
        baseline (x (34/66)^1.5), triples the sample, and assumes a residual f_multi of 0.07.
      - DR4 catalogue loaded (C["is_dr4"] == 1): an injection-recovery check *on the loaded DR4 sample* at its
        native errors, native size and its own calibrated f_multi (native_f_multi). Nothing is rescaled, since the
        errors are already DR4's.
    """
    rng = np.random.default_rng(seed)
    native = bool(C.get("is_dr4", np.array([0]))[0])
    baseline_native = float(C.get("baseline_yr", BASELINE_YR_DR4))
    C = {**C, "is_dr4": np.array([1]), "baseline_yr": baseline_native if native else BASELINE_YR_DR4}
    mask = C["cuts"]["primary_rv_banik"]
    deep_idx = np.where(mask & (C["s_kau"] >= 2.0) & (C["s_kau"] < 30.0) & (C["log_gN"] < -10.0))[0]

    if native:
        if native_f_multi is None:
            raise ValueError("native DR4 injection-recovery needs the calibrated f_multi of the loaded sample")
        pm_scale_dr4 = 1.0
        f_true_dr4 = float(native_f_multi)
        n_mult_dr4 = 1
    else:
        pm_scale_dr4 = (34.0 / 66.0) ** 1.5
        f_true_dr4 = 0.07
        n_mult_dr4 = 3

    truths = [
        ("newton", None),
        ("qi_c8_hybrid_efe", None),
        ("mond_efe", None),
        ("qi_eq8_mutual", None),
        ("qi_ml19_perstar", None),
        ("qi_calibrated_a1b", a1b_scale or AQ_PUBLISHED),
    ]
    recovery = {}
    for mk, aq_ov in truths:
        ens_mock_deep = simulate_ensemble(
            C, np.repeat(deep_idx, n_mult_dr4), rng, model=mk, n_rep=1,
            aq_override=aq_ov, pm_err_scale=pm_scale_dr4,
        )
        vt_mock = mix_samples(ens_mock_deep, f_true_dr4, rng)
        e2_rec = estimate_gamma_from_template(
            vt_mock, f_true_dr4, C, deep_idx, rng, trunc=math.sqrt(2.0), n_boot=120,
            pm_err_scale=pm_scale_dr4,
        )
        e2w_rec = estimate_gamma_from_template(
            vt_mock, f_true_dr4, C, deep_idx, rng, trunc=2.2, n_boot=120,
            pm_err_scale=pm_scale_dr4,
        )
        nlls = {}
        for cand, cand_aq in truths:
            ens_c = simulate_ensemble(
                C, deep_idx, rng, model=cand, n_rep=40, aq_override=cand_aq,
                pm_err_scale=pm_scale_dr4,
            )
            nlls[cand] = e3_log_likelihood(vt_mock, ens_c, f_true_dr4)["nll_fixed_f"]
        best_cand = min(nlls, key=nlls.get)
        recovery[mk] = {
            "n_mock_deep": int(len(vt_mock)),
            "E2_recovered_gamma": e2_rec["gamma"],
            "E2_stat_1sigma": round(0.5 * (e2_rec["hi"] - e2_rec["lo"]), 4),
            "E2_wide_recovered_gamma": e2w_rec["gamma"],
            "E2_wide_stat_1sigma": round(0.5 * (e2w_rec["hi"] - e2w_rec["lo"]), 4),
            "E3_best_model": best_cand,
            "E3_dnll_vs_true": {k: round(v - nlls[mk], 2) for k, v in nlls.items()},
        }

    dr4_bins = []
    all_sel = mask & (C["s_kau"] >= 0.2) & (C["s_kau"] < 30.0)
    for lo, hi, label in (GN_BINS if include_binned else []):
        b_idx = np.where(all_sel & (C["log_gN"] >= lo) & (C["log_gN"] < hi))[0]
        if len(b_idx) < 10:
            continue
        b_rep = np.repeat(b_idx, n_mult_dr4)
        row_b = {"log_gN_med": float(np.median(C["log_gN"][b_idx])), "n_dr4_est": int(len(b_rep)), "label": label}
        for mk, aq_ov in [("newton", None), ("mond_efe", None), ("qi_eq8_mutual", None), ("qi_ml19_perstar", None)]:
            ens_b = simulate_ensemble(
                C, b_rep, rng, model=mk, n_rep=1, aq_override=aq_ov,
                pm_err_scale=pm_scale_dr4,
            )
            v_m = mix_samples(ens_b, f_true_dr4, rng)
            rec = estimate_gamma_from_template(
                v_m, f_true_dr4, C, b_idx, rng, trunc=2.2, n_boot=100,
                pm_err_scale=pm_scale_dr4,
            )
            row_b[mk] = {"gamma": rec["gamma"], "lo": rec["lo"], "hi": rec["hi"]}
        dr4_bins.append(row_b)

    return {
        "mode": "native_dr4_injection_recovery" if native else "dr3_based_dr4_forecast",
        "dr4_release_date": "2026-12-02",
        "baseline_months": int(round(12 * C["baseline_yr"])),
        "pm_error_factor_vs_dr3": round(pm_scale_dr4, 4) if not native else None,
        "pm_error_factor_vs_loaded_catalogue": round(pm_scale_dr4, 4),
        "sample_multiplier_assumed": n_mult_dr4,
        "residual_f_multi_assumed": f_true_dr4,
        "deep_zone_injection_recovery": recovery,
        "dr4_binned_forecast": dr4_bins,
    }


def _spread(values: list[float]) -> dict[str, float]:
    a = np.asarray(values, dtype=float)
    return {"mean": round(float(np.mean(a)), 3), "sd": round(float(np.std(a, ddof=1)), 3) if len(a) > 1 else 0.0,
            "min": round(float(np.min(a)), 3), "max": round(float(np.max(a)), 3), "n_seeds": int(len(a))}


def run_seed_spread(
    C: dict[str, np.ndarray],
    a1_scale: float | None,
    a1b_scale: float | None,
    f_cal: float,
    n_seeds: int = 8,
    base_seed: int = 31_000,
) -> dict:
    """Monte Carlo seed-to-seed spread of the headline numbers (primary_rv_banik).

    The bootstrap intervals elsewhere resample only the observed (or mock) pairs; they leave out the randomness
    of the forward-model templates and of the mock generation. Rerunning with independent seeds measures it:
      (a) 2-30 kau test zone: full calibration + E2 + Delta(-ln L) per model (run_cut_analysis, detailed=False, with
          the main primary_rv_banik row's template size n_rep = 18);
      (b) Delta(-ln L) vs Newton in each g_N bin and in the g_N < 1e-10 low zone, templates redrawn per seed at the
          main run's calibrated f_multi;
      (c) the DR4 injection-recovery deep zone (same mode as the main run), redrawn per seed.
    """
    seeds = [base_seed + 7919 * k for k in range(n_seeds)]
    aq_map = {
        "qi_calibrated_a1": a1_scale or AQ_PUBLISHED,
        "qi_calibrated_a1b": a1b_scale or AQ_PUBLISHED,
        "qi_eq8_a1b": a1b_scale or AQ_PUBLISHED,
    }
    # (a) test zone
    tz_models = ("mond_efe", "qi_c8_hybrid_efe", "qi_eq8_a1b", "qi_eq8_mutual", "qi_ml19_perstar", "qi_mc25_additive")
    tz = {mk: [] for mk in tz_models}
    e2 = []
    for sd in seeds:
        out = run_cut_analysis(C, "primary_rv_banik", a1_scale, a1b_scale, seed=sd, detailed=False, n_rep_models=18)
        e2.append(out["test_zone_estimators"]["E2_trunc_sqrt2"]["gamma"])
        for mk in tz_models:
            tz[mk].append(out["test_zone_models"][mk]["dnll_vs_newton_fixed_f"])
    # (b) per-bin and low-zone Delta(-ln L)
    mask = C["cuts"]["primary_rv_banik"]
    all_sel = mask & (C["s_kau"] >= 0.2) & (C["s_kau"] < 30.0)
    zones = [(f"[{lo:.1f}, {hi:.1f})", np.where(all_sel & (C["log_gN"] >= lo) & (C["log_gN"] < hi))[0], None)
             for lo, hi, _ in GN_BINS]
    zones.append(("g_N < 1e-10", np.where(all_sel & (C["log_gN"] < -10.0))[0], 55))
    zone_models = ("mond_efe", "qi_c8_hybrid_efe", "qi_eq8_mutual", "qi_ml19_perstar")
    per_zone = {}
    for name, idx, n_rep_fixed in zones:
        if len(idx) < 10:
            continue
        v_obs = C["vt"][idx]
        n_rep = n_rep_fixed or max(25, min(80, 15000 // len(idx)))
        vals = {mk: [] for mk in zone_models}
        for sd in seeds:
            rng = np.random.default_rng(sd)
            nll0 = e3_log_likelihood(v_obs, simulate_ensemble(C, idx, rng, model="newton", n_rep=n_rep), f_cal)["nll_fixed_f"]
            for mk in zone_models:
                ens = simulate_ensemble(C, idx, rng, model=mk, n_rep=n_rep, aq_override=aq_map.get(mk))
                vals[mk].append(e3_log_likelihood(v_obs, ens, f_cal)["nll_fixed_f"] - nll0)
        per_zone[name] = {"n": int(len(idx)), **{mk: _spread(v) for mk, v in vals.items()}}
    # (c) DR4 injection-recovery
    rec = {}
    for sd in seeds:
        fc = run_dr4_injection_forecast(C, a1b_scale, seed=sd, native_f_multi=f_cal, include_binned=False)
        for mk, r in fc["deep_zone_injection_recovery"].items():
            d = rec.setdefault(mk, {"E2": [], "E2w": [], "E3_hit": 0})
            d["E2"].append(r["E2_recovered_gamma"])
            d["E2w"].append(r["E2_wide_recovered_gamma"])
            d["E3_hit"] += int(r["E3_best_model"] == mk)
    return {
        "n_seeds": n_seeds,
        "seeds": seeds,
        "test_zone_2_30kau": {"E2_gamma": _spread(e2), "dnll_vs_newton_fixed_f": {mk: _spread(v) for mk, v in tz.items()}},
        "dnll_by_zone": per_zone,
        "dr4_injection_recovery": {mk: {"E2": _spread(d["E2"]), "E2w": _spread(d["E2w"]), "E3_identified_of_seeds": d["E3_hit"]}
                                   for mk, d in rec.items()},
    }


# ============================================================================
# 7. Frozen Gaia DR4 ADQL Query & SVG / Markdown Output Generators
# ============================================================================

def single_star_adql(release: str = "dr4") -> str:
    """Single-star export for dr4_pairs.py, against gaiadr4.gaia_source (default) or gaiadr3.gaia_source."""
    if release not in ("dr3", "dr4"):
        raise ValueError(f"unknown release {release}")
    note = ("-- [UNVERIFIED] assumes DR3-style names in gaiadr4.gaia_source (non_single_star, ipd_frac_multi_peak, ag_gspphot);\n"
            "-- verify against the live DR4 schema released 2026-12-02 before running.\n") if release == "dr4" else (
            "-- Gaia DR3 version: builds a DR3 pair sample without El-Badry et al. (2021)'s Newtonian velocity cut, to test\n"
            "-- whether that cut in the Zenodo 10986733 catalogue hid fast pairs. Column names are those of gaiadr3.gaia_source.\n")
    months = "66" if release == "dr4" else "34"
    where = "the ESA Gaia archive" if release == "dr4" else "a Gaia TAP service (ESA, or the ARI Heidelberg mirror)"
    return f"""-- A8 Gaia {release.upper()} single-star export. Run on {where}, then build pairs + R_chance locally:
--   .venv/bin/python -I 09-analysis/a8-gaia-dr4-wide-binaries/dr4_pairs.py --stars <this export> --out <pairs.csv>
{note}--
-- Per-star cuts of A8's former self-join query; its pair cuts (projected s < 50 kau, distance consistency, and a
-- QI-safe flat < 5.0 km/s relative transverse velocity ceiling in place of El-Badry et al. 2021's Newtonian
-- bound-orbit ceiling) are applied in dr4_pairs.py, which also computes El-Badry-style R_chance from shifted
-- control catalogues. A single-table query avoids an all-sky self-join, which risks the archive's job limits.
SELECT
    source_id, ra, dec, b,
    parallax, parallax_error,
    pmra, pmra_error, pmdec, pmdec_error,
    phot_g_mean_mag, bp_rp, ruwe,
    radial_velocity, radial_velocity_error,
    ag_gspphot, ipd_frac_multi_peak, non_single_star
FROM gaia{release}.gaia_source
WHERE parallax > 3.333            -- d < 300 pc
  AND parallax_over_error > 100.0 -- < 1% parallax uncertainty
  AND ABS(b) > 15.0               -- avoid crowded Galactic plane
  AND phot_g_mean_mag < 18.0
  AND ruwe < 1.25;                -- {months}-month single-star astrometric quality
"""


DR4_SINGLE_STAR_ADQL = single_star_adql("dr4")

PALETTE = {
    "surface": "#fcfcfb", "ink": "#0b0b0b", "ink2": "#52514e", "grid": "#e4e3df", "pt": "#8f8d86",
    "s1": "#2a78d6", "s2": "#eb6834", "s3": "#1baf7a", "s4": "#eda100",
    "s5": "#e87ba4", "s6": "#008300", "s7": "#6250d6",
}
_SLOT_BY_COLOR = {v: k for k, v in PALETTE.items()}
_TAG_RE = re.compile(r"<(svg|rect|line|path|circle|polygon|text)\b([^>]*?)(/?)>")
_ATTR_RE = re.compile(r'([a-zA-Z_:][-a-zA-Z0-9_:.]*)="([^"]*)"')

STYLE = """<style>
text { font-family: -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif; fill: #52514e; font-size: 12px; }
.t { fill: #0b0b0b; font-size: 14px; font-weight: 600; }
.sub { fill: #52514e; font-size: 11px; }
.ax { stroke: #52514e; stroke-width: 1; }
.gr { stroke: #e4e3df; stroke-width: 1; }
.ln { fill: none; stroke-width: 2.2; stroke-linejoin: round; }
@media (prefers-color-scheme: dark) {
  text, .sub { fill: #c3c2b7; }
  .t { fill: #f0efec; }
  .ax { stroke: #c3c2b7; }
  .gr { stroke: #33322f; }
  .f-surface { fill: #1a1a19; } .k-surface { stroke: #1a1a19; }
  .f-ink { fill: #f0efec; } .k-ink { stroke: #f0efec; }
  .f-ink2 { fill: #c3c2b7; } .k-ink2 { stroke: #c3c2b7; }
  .f-grid { fill: #33322f; } .k-grid { stroke: #33322f; }
  .f-pt { fill: #77756f; } .k-pt { stroke: #77756f; }
  .f-s1 { fill: #3987e5; } .k-s1 { stroke: #3987e5; }
  .f-s2 { fill: #d95926; } .k-s2 { stroke: #d95926; }
  .f-s3 { fill: #199e70; } .k-s3 { stroke: #199e70; }
  .f-s4 { fill: #c98500; } .k-s4 { stroke: #c98500; }
  .f-s5 { fill: #d55181; } .k-s5 { stroke: #d55181; }
  .f-s6 { fill: #008300; } .k-s6 { stroke: #008300; }
  .f-s7 { fill: #9085e9; } .k-s7 { stroke: #9085e9; }
}
</style>"""


def selection_label(res: dict) -> str:
    """Name of the upstream velocity selection the templates reproduce for the loaded release."""
    flat = res.get("inputs", {}).get("flat_ceiling", release_label(res) == "Gaia DR4")
    return "flat 5 km/s" if flat else "El-Badry"


def release_label(res: dict) -> str:
    """Human-readable Gaia data-release label for figure titles and summary headings."""
    return str(res.get("inputs", {}).get("release", "Gaia DR3"))


def normalize_svg(svg_text: str) -> str:
    def fix_tag(m: re.Match[str]) -> str:
        tag, attr_s, slash = m.group(1), m.group(2), m.group(3)
        attrs = dict(_ATTR_RE.findall(attr_s))
        cls = attrs.get("class", "").split()
        for prop, pref in (("fill", "f-"), ("stroke", "k-")):
            if prop in attrs and attrs[prop] in _SLOT_BY_COLOR:
                slot = _SLOT_BY_COLOR[attrs[prop]]
                attrs[prop] = PALETTE[slot]
                if pref + slot not in cls:
                    cls.append(pref + slot)
        if tag == "svg" and "font-family" not in attrs:
            attrs["font-family"] = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
            attrs["font-size"] = "12"
        elif tag == "path" and "ln" in cls and "fill" not in attrs:
            attrs["fill"] = "none"
        elif tag == "line" and "gr" in cls and "stroke" not in attrs:
            attrs["stroke"] = PALETTE["grid"]
        elif tag == "line" and "ax" in cls and "stroke" not in attrs:
            attrs["stroke"] = PALETTE["ink2"]
        elif tag == "text" and "fill" not in attrs:
            attrs["fill"] = PALETTE["ink"] if "t" in cls else PALETTE["ink2"]
        if cls:
            attrs["class"] = " ".join(cls)
        body = " ".join(f'{k}="{v}"' for k, v in attrs.items())
        return f"<{tag}" + (f" {body}" if body else "") + f"{slash}>"

    return _TAG_RE.sub(fix_tag, svg_text)


def write_fig1_gamma_vs_gn(res: dict, a1b_aq: float | None, path: Path) -> None:
    """SVG Fig 1: Effective gravity boost gamma(g_N) across internal-acceleration bins (Gaia DR3 or DR4)."""
    P = PALETTE
    rel = release_label(res)
    w, h, ml, mr, mt, mb = 780, 520, 68, 24, 52, 54
    xr, yr = (-7.0, -11.4), (0.6, 3.8)
    X = lambda v: ml + (v - xr[0]) / (xr[1] - xr[0]) * (w - mr - ml)
    Y = lambda v: h - mb - (min(max(v, yr[0]), yr[1]) - yr[0]) / (yr[1] - yr[0]) * (h - mb - mt)

    el = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">',
        f"<title>{rel} wide-binary effective gravity boost vs internal Newtonian acceleration</title>",
        STYLE,
        f'<rect width="{w}" height="{h}" fill="{P["surface"]}"/>',
        f'<text class="t" x="{ml}" y="24">{rel} wide binaries (0.2–30 kau): boost γ = G_eff / G_N vs internal acceleration</text>',
        f'<text class="sub" x="{ml}" y="41">High-acceleration calibration on left → deep low-acceleration regime on right (no-EFE QI vs EFE-capped models)</text>',
        f'<text x="{(ml + w - mr) / 2}" y="{h - 12}" text-anchor="middle">log₁₀(g_N / m s⁻²)   [internal Newtonian acceleration]</text>',
        f'<text transform="translate(18,{(mt + h - mb) / 2}) rotate(-90)" text-anchor="middle">effective boost γ = G_eff / G_N</text>',
    ]
    for xv in (-7.5, -8.0, -8.5, -9.0, -9.5, -10.0, -10.5, -11.0):
        el.append(f'<line class="gr" x1="{X(xv):.1f}" x2="{X(xv):.1f}" y1="{mt}" y2="{h - mb}"/>'
                  f'<text x="{X(xv):.1f}" y="{h - mb + 17}" text-anchor="middle">{xv:g}</text>')
    for yv in (1.0, 1.5, 2.0, 2.5, 3.0, 3.5):
        el.append(f'<line class="gr" x1="{ml}" x2="{w - mr}" y1="{Y(yv):.1f}" y2="{Y(yv):.1f}"/>'
                  f'<text x="{ml - 7}" y="{Y(yv) + 4:.1f}" text-anchor="end">{yv:.1f}</text>')

    x_aq = math.log10(AQ_PUBLISHED)
    el.append(f'<line x1="{X(x_aq):.1f}" x2="{X(x_aq):.1f}" y1="{mt}" y2="{h - mb}" stroke="{P["pt"]}" stroke-dasharray="3 3"/>'
              f'<text class="sub" x="{X(x_aq) + 4:.1f}" y="{mt + 14}">2c²/Θ₀</text>')

    lg_grid = np.linspace(xr[0], xr[1], 140)
    gn_grid = 10.0 ** lg_grid
    r_grid = np.sqrt(G_SI * M_SUN * 1.0 / gn_grid)
    m1_g = np.full_like(r_grid, 0.60)
    m2_g = np.full_like(r_grid, 0.40)

    def add_curve(ys: np.ndarray, col: str, dash: str | None, tip: str) -> None:
        pts = [(X(lx), Y(yv)) for lx, yv in zip(lg_grid, ys) if yv <= yr[1] + 0.15]
        d = " ".join(f"{'M' if i == 0 else 'L'}{px:.1f},{py:.1f}" for i, (px, py) in enumerate(pts))
        da = f' stroke-dasharray="{dash}"' if dash else ""
        el.append(f'<path class="ln" d="{d}" stroke="{col}"{da}><title>{html.escape(tip, quote=False)}</title></path>')

    add_curve(np.ones_like(lg_grid), P["ink2"], "2 3", "Newtonian gravity (γ = 1)")
    add_curve(gamma_boost("qi_c8_hybrid_efe", r_grid, m1_g, m2_g), P["s6"], "4 2", "Editorial QI: C8 hybrid (n=2 gate + Galactic EFE)")
    add_curve(gamma_boost("mond_efe", r_grid, m1_g, m2_g), P["s3"], "7 4", "MOND + Galactic EFE (g_e = 1.8 a₀)")
    add_curve(gamma_boost("qi_eq8_mutual", r_grid, m1_g, m2_g), P["s5"], "8 3", "Editorial QI: McCulloch 2017 Eq. 8 applied to mutual binary g_N")
    add_curve(gamma_boost("qi_ml19_perstar", r_grid, m1_g, m2_g), P["s2"], None, "Authoritative QI: McCulloch & Lucio 2019 per-star")
    if a1b_aq:
        add_curve(gamma_boost("qi_eq8_a1b", r_grid, m1_g, m2_g, aq_override=a1b_aq), P["s7"], "5 3", "Editorial QI: SPARC A1b-calibrated mutual Eq. 8")

    bins_prim = res["cuts"]["primary_rv_banik"]["binned_acceleration"]
    bins_chae = res["chae_methodology_forensics"]

    for b in bins_prim:
        xv = b["log_gN_med"]
        s_lo, s_hi = b["E2_sys_band"]
        el.append(f'<rect x="{X(xv) - 6:.1f}" y="{Y(s_hi):.1f}" width="12" height="{max(Y(s_lo) - Y(s_hi), 2.0):.1f}" fill="{P["s1"]}" opacity="0.22"/>')

    chae_by_bin = {(b["log_gN_lo"], b["log_gN_hi"]): b for b in bins_chae}
    for b_p in bins_prim:
        b_c = chae_by_bin.get((b_p["log_gN_lo"], b_p["log_gN_hi"]))
        if b_c is None:
            continue
        xv = b_p["log_gN_med"] + 0.05
        gv = b_c["gamma_E1_csv_e_persp"]
        if gv is None:  # no per-pair eccentricities in this catalogue (e.g. Gaia DR4 export)
            continue
        el.append(
            f'<polygon points="{X(xv):.1f},{Y(gv)-4.5:.1f} {X(xv)+4.5:.1f},{Y(gv):.1f} {X(xv):.1f},{Y(gv)+4.5:.1f} {X(xv)-4.5:.1f},{Y(gv):.1f}" '
            f'fill="{P["surface"]}" stroke="{P["s4"]}" stroke-width="1.8"><title>Chae-style CSV individual e + E1 (persp-corrected, n={b_c["n_chae_norv"]}): γ={gv:.3f}</title></polygon>'
        )

    for b in bins_prim:
        xv = b["log_gN_med"]
        e2 = b["E2_trunc_sqrt2"]
        el.append(
            f'<line x1="{X(xv):.1f}" x2="{X(xv):.1f}" y1="{Y(e2["lo"]):.1f}" y2="{Y(e2["hi"]):.1f}" stroke="{P["s1"]}" stroke-width="2.2"/>'
            f'<circle cx="{X(xv):.1f}" cy="{Y(e2["gamma"]):.1f}" r="4.8" fill="{P["s1"]}" stroke="{P["surface"]}" stroke-width="1.6">'
            f'<title>{html.escape(b["label"], quote=False)} (n={b["n"]}): E2 γ={e2["gamma"]:.3f} [{e2["lo"]:.3f}, {e2["hi"]:.3f}]</title></circle>'
        )

    legend = [
        ("QI auth.: ML19 per-star (no EFE)", P["s2"], None, "line"),
        ("QI edit.: 2017 Eq. 8 mutual g_N (no EFE)", P["s5"], "8 3", "line"),
        ("QI edit.: SPARC A1b mutual Eq. 8 (no EFE)", P["s7"], "5 3", "line"),
        ("MOND + Galactic EFE (g_e = 1.8 a₀)", P["s3"], "7 4", "line"),
        ("QI edit.: C8 n=2 + Galactic EFE cap", P["s6"], "4 2", "line"),
        ("Newtonian gravity (γ = 1)", P["ink2"], "2 3", "line"),
        (f"{rel} E2 (ṽ < √2, primary + f(e) band)", P["s1"], None, "dot"),
        (f"{rel} Chae CSV-e E1 (self-cal, persp)", P["s4"], None, "dia"),
    ]
    if not any(b.get("gamma_E1_csv_e_persp") is not None for b in bins_chae):
        legend = [row for row in legend if row[3] != "dia"]
    el.append(f'<rect x="{ml + 10}" y="{mt + 6}" width="328" height="{12 + 18 * len(legend)}" fill="{P["surface"]}" opacity="0.90" stroke="{P["grid"]}"/>')
    for i, (lab, col, da, kind) in enumerate(legend):
        ly = mt + 20 + 18 * i
        if kind == "line":
            dd = f' stroke-dasharray="{da}"' if da else ""
            el.append(f'<line x1="{ml + 18}" x2="{ml + 44}" y1="{ly}" y2="{ly}" stroke="{col}" stroke-width="2.2"{dd}/>')
        elif kind == "dot":
            el.append(f'<rect x="{ml + 23}" y="{ly - 5}" width="16" height="10" fill="{col}" opacity="0.22"/>'
                      f'<circle cx="{ml + 31}" cy="{ly}" r="4.2" fill="{col}"/>')
        else:
            el.append(f'<polygon points="{ml+31},{ly-4.5} {ml+35.5},{ly} {ml+31},{ly+4.5} {ml+26.5},{ly}" fill="{P["surface"]}" stroke="{col}" stroke-width="1.8"/>')
        el.append(f'<text x="{ml + 52}" y="{ly + 4}">{html.escape(lab, quote=False)}</text>')

    path.write_text(normalize_svg("\n".join(el + ["</svg>"]) + "\n"))


def write_fig2_vtilde_hist(res: dict, path: Path) -> None:
    """SVG Fig 2: Observed vs predicted vtilde distribution at g_N < 10^-10 m/s^2."""
    P = PALETTE
    rel = release_label(res)
    dist = res["cuts"]["primary_rv_banik"]["low_gN_vtilde_distribution"]
    edges = np.array(dist["edges"])
    centers = 0.5 * (edges[:-1] + edges[1:])
    obs_d = np.array(dist["obs_density"])
    n_pairs = dist["n_pairs"]
    obs_err = np.sqrt(np.maximum(np.array(dist["obs_counts"]), 1.0)) / (n_pairs * 0.10)

    w, h, ml, mr, mt, mb = 780, 480, 66, 24, 52, 52
    xr, yr = (0.0, 2.5), (0.0, max(float(obs_d.max() * 1.25), 1.35))
    X = lambda v: ml + (v - xr[0]) / (xr[1] - xr[0]) * (w - mr - ml)
    Y = lambda v: h - mb - (min(max(v, yr[0]), yr[1]) - yr[0]) / (yr[1] - yr[0]) * (h - mb - mt)

    el = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">',
        "<title>Normalized velocity distribution in the low-acceleration regime (g_N below 10^-10 m/s^2)</title>",
        STYLE,
        f'<rect width="{w}" height="{h}" fill="{P["surface"]}"/>',
        f'<text class="t" x="{ml}" y="24">Direct ṽ peak-shift test at low internal acceleration (g_N &lt; 10⁻¹⁰ m s⁻², N = {n_pairs})</text>',
        f'<text class="sub" x="{ml}" y="41">Forward 3D models include RUWE-conditioned triples and identical upstream {selection_label(res)} Δv selection</text>',
        f'<text x="{(ml + w - mr) / 2}" y="{h - 12}" text-anchor="middle">scaled projected velocity ṽ = Δv_⊥ / √(G M_tot / s)</text>',
        f'<text transform="translate(18,{(mt + h - mb) / 2}) rotate(-90)" text-anchor="middle">probability density</text>',
    ]
    for xv in (0.0, 0.5, 1.0, 1.5, 2.0, 2.5):
        el.append(f'<line class="gr" x1="{X(xv):.1f}" x2="{X(xv):.1f}" y1="{mt}" y2="{h - mb}"/>'
                  f'<text x="{X(xv):.1f}" y="{h - mb + 17}" text-anchor="middle">{xv:.1f}</text>')
    for yv in (0.0, 0.3, 0.6, 0.9, 1.2):
        if yv <= yr[1]:
            el.append(f'<line class="gr" x1="{ml}" x2="{w - mr}" y1="{Y(yv):.1f}" y2="{Y(yv):.1f}"/>'
                      f'<text x="{ml - 7}" y="{Y(yv) + 4:.1f}" text-anchor="end">{yv:.1f}</text>')

    x_rt2 = math.sqrt(2.0)
    el.append(f'<line x1="{X(x_rt2):.1f}" x2="{X(x_rt2):.1f}" y1="{mt}" y2="{h - mb}" stroke="{P["pt"]}" stroke-dasharray="3 3"/>'
              f'<text class="sub" x="{X(x_rt2) + 4:.1f}" y="{mt + 14}">ṽ = √2 (Newtonian bound ceiling)</text>')

    for xl, xr_b, dval, derr, c in zip(edges[:-1], edges[1:], obs_d, obs_err, centers):
        bx, bw = X(xl) + 1.0, max(X(xr_b) - X(xl) - 2.0, 2.0)
        el.append(f'<rect x="{bx:.1f}" y="{Y(dval):.1f}" width="{bw:.1f}" height="{max(Y(0) - Y(dval), 0.0):.1f}" fill="{P["s1"]}" opacity="0.20"/>')
        cx = X(c)
        el.append(f'<line x1="{cx:.1f}" x2="{cx:.1f}" y1="{Y(max(dval - derr, 0)):.1f}" y2="{Y(dval + derr):.1f}" stroke="{P["ink"]}" stroke-width="1.5"/>'
                  f'<circle cx="{cx:.1f}" cy="{Y(dval):.1f}" r="3.2" fill="{P["ink"]}"/>')

    curves = [
        ("newton", "Newton + calibrated triples", P["ink2"], "2 3"),
        ("qi_c8_hybrid_efe", "QI edit. C8 (n=2 + Galactic EFE)", P["s6"], "4 2"),
        ("mond_efe", "MOND + Galactic EFE", P["s3"], "7 4"),
        ("qi_eq8_a1b", "QI edit. SPARC A1b mutual Eq. 8", P["s7"], "5 3"),
        ("qi_eq8_mutual", "QI edit. 2017 Eq. 8 mutual g_N", P["s5"], "8 3"),
        ("qi_ml19_perstar", "QI auth. ML19 per-star", P["s2"], None),
    ]
    for mk, lab, col, da in curves:
        dens = dist["models"][mk]["density"]
        dnll = dist["models"][mk]["dnll_vs_newton"]
        d = " ".join(f"{'M' if i == 0 else 'L'}{X(c):.1f},{Y(v):.1f}" for i, (c, v) in enumerate(zip(centers, dens)))
        dd = f' stroke-dasharray="{da}"' if da else ""
        el.append(f'<path class="ln" d="{d}" stroke="{col}"{dd}><title>{html.escape(lab, quote=False)} (Δ(-ln L) vs Newton = {dnll:+.1f})</title></path>')

    lx = w - mr - 312
    el.append(f'<rect x="{lx}" y="{mt + 22}" width="304" height="{26 + 18 * len(curves)}" fill="{P["surface"]}" opacity="0.90" stroke="{P["grid"]}"/>')
    el.append(f'<circle cx="{lx + 20}" cy="{mt + 38}" r="3.5" fill="{P["ink"]}"/><text x="{lx + 36}" y="{mt + 42}">{rel} observed (med ṽ = {dist["obs_median_all"]:.3f})</text>')
    for i, (mk, lab, col, da) in enumerate(curves):
        ly = mt + 57 + 18 * i
        dd = f' stroke-dasharray="{da}"' if da else ""
        dnll = dist["models"][mk]["dnll_vs_newton"]
        el.append(f'<line x1="{lx + 10}" x2="{lx + 30}" y1="{ly}" y2="{ly}" stroke="{col}" stroke-width="2.2"{dd}/>'
                  f'<text x="{lx + 36}" y="{ly + 4}">{html.escape(lab, quote=False)} (Δ = {dnll:+.0f})</text>')

    path.write_text(normalize_svg("\n".join(el + ["</svg>"]) + "\n"))


def write_fig3_ml19_and_dr4(res: dict, path: Path) -> None:
    """SVG Fig 3: Left = McCulloch & Lucio (2019) DR2 reproduction & 1D projection check; Right = Gaia DR4 forecast
    (DR3 catalogue) or injection-recovery on the loaded DR4 sample (DR4 catalogue)."""
    P = PALETTE
    w, h = 820, 440
    native = res["dr4_forecast"].get("mode") == "native_dr4_injection_recovery"
    panel_b = (f"(b) Injection–recovery on the loaded {release_label(res).split(' (')[0]} sample (native errors)" if native
               else "(b) Gaia DR4 (66-mo, 2 Dec 2026) power forecast")
    svg_title = ("Gaia DR4 injection-recovery on the loaded sample" if native
                 else "Gaia DR4 66-month forecast")
    y_lab_b = "recovered γ (mock on DR4 sample)" if native else "recovered γ (DR4 mock)"
    el = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">',
        f"<title>Left: McCulloch &amp; Lucio (2019) Gaia DR2 reproduction; Right: {svg_title}</title>",
        STYLE,
        f'<rect width="{w}" height="{h}" fill="{P["surface"]}"/>',
    ]

    ml1, mr1, mt, mb = 58, 430, 52, 52
    xr1, yr1 = (-2.4, 0.7), (0.0, 1.35)
    X1 = lambda v: ml1 + (v - xr1[0]) / (xr1[1] - xr1[0]) * (w - mr1 - ml1)
    Y1 = lambda v: h - mb - (min(max(v, yr1[0]), yr1[1]) - yr1[0]) / (yr1[1] - yr1[0]) * (h - mb - mt)

    el += [
        f'<text class="t" x="{ml1}" y="24">(a) McCulloch &amp; Lucio (2019) DR2 check</text>',
        f'<text class="sub" x="{ml1}" y="40">3D circular Eq. 13 vs 1D RMS projection (÷√3)</text>',
        f'<text x="{(ml1 + w - mr1) / 2}" y="{h - 12}" text-anchor="middle">log₁₀(separation Δr / pc)</text>',
        f'<text transform="translate(16,{(mt + h - mb) / 2}) rotate(-90)" text-anchor="middle">velocity (km s⁻¹)</text>',
    ]
    for xv in (-2.0, -1.0, 0.0):
        el.append(f'<line class="gr" x1="{X1(xv):.1f}" x2="{X1(xv):.1f}" y1="{mt}" y2="{h - mb}"/>'
                  f'<text x="{X1(xv):.1f}" y="{h - mb + 17}" text-anchor="middle">{xv:g}</text>')
    for yv in (0.0, 0.4, 0.8, 1.2):
        el.append(f'<line class="gr" x1="{ml1}" x2="{w - mr1}" y1="{Y1(yv):.1f}" y2="{Y1(yv):.1f}"/>'
                  f'<text x="{ml1 - 6}" y="{Y1(yv) + 4:.1f}" text-anchor="end">{yv:.1f}</text>')

    lr = np.linspace(xr1[0], xr1[1], 100)
    d_m = (10.0 ** lr) * PC_M
    vn_3d = ml19_newton_dv(d_m) * 1e-3
    vm_3d = ml19_mond_efe_dv(d_m) * 1e-3
    vq_3d = ml19_qi_dv(d_m) * 1e-3
    vq_1d = vq_3d / math.sqrt(3.0)

    for ys, col, da in [(vn_3d, P["ink2"], "2 3"), (vm_3d, P["s3"], "7 4"), (vq_3d, P["s2"], None), (vq_1d, P["s7"], "5 3")]:
        pts = [(X1(lx), Y1(yv)) for lx, yv in zip(lr, ys) if yv <= yr1[1]]
        d = " ".join(f"{'M' if i == 0 else 'L'}{px:.1f},{py:.1f}" for i, (px, py) in enumerate(pts))
        dd = f' stroke-dasharray="{da}"' if da else ""
        el.append(f'<path class="ln" d="{d}" stroke="{col}"{dd}/>')

    for b in HERNANDEZ_2019_BINS:
        lx = math.log10(b["r_med_pc"])
        el.append(f'<circle cx="{X1(lx):.1f}" cy="{Y1(b["rms_ra_kms"]):.1f}" r="4.0" fill="{P["s1"]}"/>'
                  f'<polygon points="{X1(lx):.1f},{Y1(b["rms_dec_kms"])-4.2:.1f} {X1(lx)+4.2:.1f},{Y1(b["rms_dec_kms"])+3.5:.1f} {X1(lx)-4.2:.1f},{Y1(b["rms_dec_kms"])+3.5:.1f}" fill="{P["s4"]}"/>')

    for i, (lab, col, da) in enumerate([
        ("ML19 QI 3D circular (Eq. 13)", P["s2"], None),
        ("Editorial: QI 1D RMS (Eq. 13 ÷ √3)", P["s7"], "5 3"),
        ("ML19 MOND+EFE (Eq. 9) / Newton", P["s3"], "7 4"),
    ]):
        ly = mt + 15 + 17 * i
        dd = f' stroke-dasharray="{da}"' if da else ""
        el.append(f'<line x1="{ml1 + 8}" x2="{ml1 + 28}" y1="{ly}" y2="{ly}" stroke="{col}" stroke-width="2"{dd}/>'
                  f'<text class="sub" x="{ml1 + 33}" y="{ly + 4}">{lab}</text>')

    ml2, mr2 = 468, 22
    xr2, yr2 = (-7.0, -11.4), (0.7, 3.6)
    X2 = lambda v: ml2 + (v - xr2[0]) / (xr2[1] - xr2[0]) * (w - mr2 - ml2)
    Y2 = lambda v: h - mb - (min(max(v, yr2[0]), yr2[1]) - yr2[0]) / (yr2[1] - yr2[0]) * (h - mb - mt)

    el += [
        f'<text class="t" x="{ml2}" y="24">{panel_b}</text>',
        f'<text class="sub" x="{ml2}" y="40">Recovered γ_E2w when Newton, MOND+EFE, Eq. 8, or ML19 is injected</text>',
        f'<text x="{(ml2 + w - mr2) / 2}" y="{h - 12}" text-anchor="middle">log₁₀(g_N / m s⁻²)</text>',
        f'<text transform="translate(432,{(mt + h - mb) / 2}) rotate(-90)" text-anchor="middle">{y_lab_b}</text>',
    ]
    for xv in (-7.5, -8.5, -9.5, -10.5):
        el.append(f'<line class="gr" x1="{X2(xv):.1f}" x2="{X2(xv):.1f}" y1="{mt}" y2="{h - mb}"/>'
                  f'<text x="{X2(xv):.1f}" y="{h - mb + 17}" text-anchor="middle">{xv:g}</text>')
    for yv in (1.0, 1.5, 2.0, 2.5, 3.0, 3.5):
        el.append(f'<line class="gr" x1="{ml2}" x2="{w - mr2}" y1="{Y2(yv):.1f}" y2="{Y2(yv):.1f}"/>'
                  f'<text x="{ml2 - 6}" y="{Y2(yv) + 4:.1f}" text-anchor="end">{yv:.1f}</text>')

    dr4_bins = res["dr4_forecast"]["dr4_binned_forecast"]
    for mk, col, lab in [
        ("qi_ml19_perstar", P["s2"], "Injected QI auth. (ML19)"),
        ("qi_eq8_mutual", P["s5"], "Injected QI edit. (Eq. 8 mutual)"),
        ("mond_efe", P["s3"], "Injected MOND+EFE"),
        ("newton", P["ink2"], "Injected Newton"),
    ]:
        xs = [b["log_gN_med"] for b in dr4_bins]
        ys = [b[mk]["gamma"] for b in dr4_bins]
        d = " ".join(f"{'M' if i == 0 else 'L'}{X2(xv):.1f},{Y2(yv):.1f}" for i, (xv, yv) in enumerate(zip(xs, ys)))
        el.append(f'<path class="ln" d="{d}" stroke="{col}"/>')
        for b in dr4_bins:
            xv = b["log_gN_med"]
            g, lo, hi = b[mk]["gamma"], b[mk]["lo"], b[mk]["hi"]
            el.append(f'<line x1="{X2(xv):.1f}" x2="{X2(xv):.1f}" y1="{Y2(lo):.1f}" y2="{Y2(hi):.1f}" stroke="{col}" stroke-width="2.2"/>'
                      f'<circle cx="{X2(xv):.1f}" cy="{Y2(g):.1f}" r="3.8" fill="{col}"/>')

    for i, (lab, col) in enumerate([
        ("Injected QI auth. (ML19)", P["s2"]),
        ("Injected QI edit. (Eq. 8 mutual)", P["s5"]),
        ("Injected MOND+EFE", P["s3"]),
        ("Injected Newton", P["ink2"]),
    ]):
        ly = mt + 14 + 16 * i
        el.append(f'<circle cx="{ml2 + 16}" cy="{ly}" r="3.6" fill="{col}"/><text class="sub" x="{ml2 + 26}" y="{ly + 4}">{lab}</text>')

    path.write_text(normalize_svg("\n".join(el + ["</svg>"]) + "\n"))


def build_summary_markdown(res: dict) -> str:
    """Render reproducible summary.md from computed results dict."""
    p = res["cuts"]["primary_rv_banik"]
    cal = p["validation_calibration"]
    src = res.get("inputs", {}).get("source", {})
    L = [
        "# A8 results (generated by wide_binaries_qi.py; do not edit)",
        "",
        f"Data release: **{release_label(res)}** · input `{src.get('filename', 'unknown')}` "
        f"(`{src.get('n_rows', '?')}` rows, SHA-256 `{str(src.get('sha256', ''))[:12]}…`).",
        "",
        "Editorial analysis. Tests Mike McCulloch's published wide-binary equations first "
        "(`McCulloch & Lucio 2019`, `McCulloch 2024`, `McCulloch 2025`), separating editorial "
        "completions (`McCulloch 2017 Eq. 8` applied symmetrically to mutual binary `g_N`, SPARC-calibrated `Θ`, "
        "and Galactic-cap / hybrid EFE rules from `A15`). Likelihood differences "
        "`Δ(−ln L)` and bootstrap intervals are conditional on the modelled eccentricity distribution, RUWE-conditioned "
        "hierarchical-triple model, dereddened photometric mass-luminosity relation, and quality cuts; they are not "
        "calibrated exclusion significances.",
        "",
        "## 1. Part A: McCulloch & Lucio (2019) and Proxima Centauri (2024) checks",
        "",
        f"- **ML19 asymptotic 3D circular speed** (`M = 10³⁰ kg`, `Θ₀ = 8.8×10²⁶ m`): "
        f"`{res['part_a_ml19']['qi_asymptotic_3d_kms']:.3f} km/s` (editorial 1D isotropic RMS check `÷ √3`: "
        f"`{res['part_a_ml19']['qi_asymptotic_1d_rms_kms']:.3f} km/s`; upper `2M` 1D RMS: "
        f"`{res['part_a_ml19']['qi_2M_asymptotic_1d_rms_kms']:.3f} km/s`).",
        f"- **Proxima Centauri (McCulloch 2024, `M_AB = 2.00 M☉`, `r = 15,000 AU`)**: "
        f"Newton circular `{res['part_a_proxima']['v_newton_circ_kms']:.3f} km/s`, "
        f"QI deep-limit Eq. 6 `{res['part_a_proxima']['v_qi_deep_eq6_kms']:.3f} km/s` "
        f"(editorial full-transition completion `{res['part_a_proxima']['v_qi_full_transition_kms']:.3f} km/s`), "
        f"Newtonian parabolic escape speed `{res['part_a_proxima']['v_newton_escape_15kau_kms']:.3f} km/s` "
        f"(`{res['part_a_proxima']['v_newton_escape_13kau_kervella_kms']:.3f} km/s` at Kervella et al. 2017's `13.0 kau`).",
        "",
        f"## 2. {release_label(res)} Validation Gate, `30–50 kau` Tail & Sample-Cut Sensitivity (`2–30 kau` test zone)",
        "",
        "| Sample variant | N_val (`0.2–2`) | N_test (`2–30`) | N (`30–50`) | `f_multi` | Gate D1 | E2 `γ` (`ṽ < √2`) | E1 `γ` (full) | `Δ(−ln L)` MOND+EFE | `Δ(−ln L)` QI C8 | `Δ(−ln L)` QI Eq.8 | `Δ(−ln L)` QI ML19 |",
        "|---|---:|---:|---:|---:|---:|---|---|---:|---:|---:|---:|",
    ]
    for cname in ("primary_rv_banik", "banik_all", "chae_vp50", "chae_vp50_norv", "strict_130pc"):
        c = res["cuts"][cname]
        vc = c["validation_calibration"]
        te = c["test_zone_estimators"]
        tm = c["test_zone_models"]
        e2, e1 = te["E2_trunc_sqrt2"], te["E1_full_median"]
        L.append(
            f"| `{cname}` | {c['n_val']} | {c['n_test']} | {c['n_30_50_kau']} | {vc['f_multi_best']:.3f} | {vc['rel_offset_trunc_sqrt2']*100:+.2f}% | "
            f"{e2['gamma']:.3f} ({e2['lo']:.3f}–{e2['hi']:.3f}) | {e1['gamma']:.3f} ({e1['lo']:.3f}–{e1['hi']:.3f}) | "
            f"{tm['mond_efe']['dnll_vs_newton_fixed_f']:+.1f} | {tm['qi_c8_hybrid_efe']['dnll_vs_newton_fixed_f']:+.1f} | "
            f"{tm['qi_eq8_mutual']['dnll_vs_newton_fixed_f']:+.1f} | {tm['qi_ml19_perstar']['dnll_vs_newton_fixed_f']:+.1f} |"
        )

    ud50 = p["wide_30_50_kau_summary"].get("ultra_deep_incl_30_50_E2")
    ud50_str = (
        f"; ultra-deep `[-11.8, -10.5)` E2 `γ` if `30–50 kau` pairs are included (`N = {p['wide_30_50_kau_summary']['ultra_deep_incl_30_50_n']}`, "
        f"constant `f_multi`, higher chance-alignment sensitivity): `{ud50['gamma']:.3f} ({ud50['lo']:.3f}–{ud50['hi']:.3f})`"
        if ud50 else ""
    )
    L += [
        "",
        "## 3. Primary Binned Internal-Acceleration Test (`primary_rv_banik`, `0.2–30 kau`)",
        "",
        f"Validation zone (`0.2–2.0 kau`, `N = {p['n_val']}`): calibrated `f_multi = {cal['f_multi_best']:.3f}`, "
        f"observed truncated median `{cal['med_obs_trunc_sqrt2']:.4f}` vs template `{cal['med_sim_trunc_sqrt2']:.4f}` "
        f"(`{cal['rel_offset_trunc_sqrt2']*100:+.2f}%`, Gate D1 `< 2%` pass: `{cal['gate_d1_pass_lt_2pct']}`). "
        f"Separate `30–50 kau` sensitivity check (`N = {p['n_30_50_kau']}`, `log₁₀ g_N` med `{p['wide_30_50_kau_summary']['log_gN_med']:.2f}`): "
        f"observed `ṽ` median `{p['wide_30_50_kau_summary']['med_vt_full']:.3f}` (`< √2`: `{p['wide_30_50_kau_summary']['med_vt_trunc_sqrt2']:.3f}`){ud50_str}.",
        "",
        "| Bin (`log₁₀ g_N`) | N | `s̃` (kau) | E2 `γ` (`ṽ < √2`) | `f(e)` band | Pred MOND+EFE | Pred QI edit. C8 | Pred QI edit. Eq.8 | Pred QI auth. ML19 | `Δ(−ln L)` MOND+EFE | `Δ(−ln L)` QI C8 | `Δ(−ln L)` QI Eq.8 | `Δ(−ln L)` QI ML19 |",
        "|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for b in p["binned_acceleration"]:
        e2 = b["E2_trunc_sqrt2"]
        bm = b["models"]
        L.append(
            f"| `[{b['log_gN_lo']:.1f}, {b['log_gN_hi']:.1f})` | {b['n']} | {b['s_med_kau']:.2f} | "
            f"{e2['gamma']:.3f} ({e2['lo']:.3f}–{e2['hi']:.3f}) | {b['E2_sys_band'][0]:.2f}–{b['E2_sys_band'][1]:.2f} | "
            f"{bm['mond_efe']['gamma_3d_at_med']:.2f} | {bm['qi_c8_hybrid_efe']['gamma_3d_at_med']:.2f} | "
            f"{bm['qi_eq8_mutual']['gamma_3d_at_med']:.2f} | {bm['qi_ml19_perstar']['gamma_3d_at_med']:.2f} | "
            f"{bm['mond_efe']['dnll_vs_newton']:+.1f} | {bm['qi_c8_hybrid_efe']['dnll_vs_newton']:+.1f} | "
            f"{bm['qi_eq8_mutual']['dnll_vs_newton']:+.1f} | {bm['qi_ml19_perstar']['dnll_vs_newton']:+.1f} |"
        )

    low = p["low_gN_vtilde_distribution"]
    L += [
        "",
        f"## 4. Direct Low-Acceleration `ṽ` Distribution Check (`g_N < 10⁻¹⁰ m s⁻²`, `N = {low['n_pairs']}`, "
        f"obs median `{low['obs_median_all']:.3f}` full / `{low['obs_median_trunc_sqrt2']:.3f}` `< √2`)",
        "",
        f"| Model | Upstream {selection_label(res)} survival | Predicted median `ṽ` (full / `< √2`) | `Δ(−ln L)` vs Newton (`f_multi` fixed) | `Δ(−ln L)` vs Newton (`f_multi` profiled) |",
        "|---|---:|---|---:|---:|",
    ]
    nll_p0 = low["models"]["newton"]["nll_profiled_f"]
    for mk in ("newton", "qi_c8_hybrid_efe", "mond_efe", "qi_c7_gal_cap", "qi_eq8_a1b", "qi_eq8_mutual", "qi_calibrated_a1b", "qi_ml19_perstar", "qi_mc25_additive"):
        md = low["models"][mk]
        L.append(
            f"| {MODEL_LABELS[mk]} | {md['elbadry_survival_bin']*100:.1f}% | "
            f"{md['median_all_surviving']:.3f} / {md['median_trunc_sqrt2']:.3f} | "
            f"{md['dnll_vs_newton']:+.1f} | {md['nll_profiled_f'] - nll_p0:+.1f} |"
        )

    cf_rows = res["chae_methodology_forensics"]
    cf0 = cf_rows[0] if cf_rows else {"f_multi_hwang": float("nan"), "f_multi_csv_e": None}
    fmt3 = lambda v: "n/a" if v is None else f"{v:.3f}"
    L += [
        "",
        f"## 5. Estimator & Eccentricity-Prior Sensitivity (`chae_vp50_norv`, `0.2–30 kau`; self-calibrated `f_multi`: Hwang `{cf0['f_multi_hwang']:.3f}`, Chae CSV `e` `{fmt3(cf0['f_multi_csv_e'])}`)",
        "",
    ]
    if cf0["f_multi_csv_e"] is None:
        L += ["Chae CSV-eccentricity columns: n/a (this catalogue has no per-pair `e`, `e0`, `e1`).", ""]
    L += [
        "| Bin (`log₁₀ g_N`) | N | `γ` E2 (Hwang `f(e)`, persp) | `γ` E1 (Hwang `f(e)`, persp) | `γ` E1 (Chae CSV `e`, self-cal, persp) | `γ` E1 (Chae CSV `e`, self-cal, raw no-persp) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for r in res["chae_methodology_forensics"]:
        L.append(
            f"| `[{r['log_gN_lo']:.1f}, {r['log_gN_hi']:.1f})` | {r['n_chae_norv']} | "
            f"{r['gamma_E2_hwang_persp']:.3f} | {r['gamma_E1_hwang_persp']:.3f} | "
            f"{fmt3(r['gamma_E1_csv_e_persp'])} | {fmt3(r['gamma_E1_csv_e_raw_nopersp'])} |"
        )

    ex = res["exact_nonkeplerian_orbit_check"]
    L += [
        "",
        f"## 6. Exact 3D Non-Keplerian QI Orbit Check (`g_N < 10⁻¹⁰ m s⁻²`, `2–30 kau`, `N = {ex['n_obs_deep_2_30kau']}`, "
        f"obs med `ṽ = {ex['obs_med_vt_full']:.3f}`, obs med `ψ = {ex['obs_med_psi_deg']:.1f}°`)",
        "",
        f"| Pure-binary model | Exact 3D orbit med `ṽ` | Kepler-scaled med `ṽ` | Exact {selection_label(res)} survival | Exact 3D med `ψ` (deg) |",
        "|---|---:|---:|---:|---:|",
    ]
    for mk, ev in ex["models_pure_binary"].items():
        L.append(
            f"| {MODEL_LABELS[mk]} | {ev['exact_3d_pure_med_vt']:.3f} | {ev['kepler_scaled_pure_med_vt']:.3f} | "
            f"{ev['exact_elbadry_survival']*100:.1f}% | {ev['exact_3d_med_psi_deg']:.1f}° |"
        )

    L += [
        "",
        "## 7. Galactic Environment / External-Field Orientation Split (`log₁₀ g_N < −9.5`)",
        "",
        "| Subsample | N | Median `|z_GC|` (pc) | Median `g_ext / a₀` | E2 `γ` (`16–84%`) |",
        "|---|---:|---:|---:|---|",
    ]
    for sname, sv in p["environmental_split"].items():
        L.append(
            f"| `{sname}` | {sv['n']} | {sv['abs_z_pc_med']:.1f} | {sv['g_ext_over_a0_med']:.2f} | "
            f"{sv['E2_gamma']:.3f} ({sv['E2_lo']:.3f}–{sv['E2_hi']:.3f}) |"
        )

    f4 = res["dr4_forecast"]
    if f4.get("mode") == "native_dr4_injection_recovery":
        h8 = (f"## 8. Injection–Recovery on the Loaded {release_label(res).split(' (')[0]} Sample (native {f4['baseline_months']}-month errors, "
              f"calibrated `f_multi = {f4['residual_f_multi_assumed']:.3f}`, `g_N < 10⁻¹⁰ m s⁻²`)")
    else:
        h8 = "## 8. Gaia DR4 (`2 Dec 2026`, 66-month) Synthetic Injection–Recovery (`g_N < 10⁻¹⁰ m s⁻²`)"
    L += [
        "",
        h8,
        "",
        "| Injected truth | Mock `N_deep` | Recovered `γ` (`E2`, `ṽ < √2`) | Recovered `γ` (`E2w`, `ṽ < 2.2`) | E3 best-fit model |",
        "|---|---:|---|---|---|",
    ]
    for mk, rv in f4["deep_zone_injection_recovery"].items():
        L.append(
            f"| {MODEL_LABELS[mk]} | {rv['n_mock_deep']} | "
            f"{rv['E2_recovered_gamma']:.3f} ± {rv['E2_stat_1sigma']:.3f} | "
            f"{rv['E2_wide_recovered_gamma']:.3f} ± {rv['E2_wide_stat_1sigma']:.3f} | `{rv['E3_best_model']}` |"
        )

    sp = res.get("monte_carlo_seed_spread")
    if sp:
        n = sp["n_seeds"]
        fmt = lambda d: f"{d['mean']:+.1f} ± {d['sd']:.1f} ({d['min']:+.1f} to {d['max']:+.1f})"
        L += [
            "",
            "± values above are bootstrap intervals over the (mock) pairs of one seed. Seed-to-seed spread of the same "
            f"mock recovery over {n} independent seeds (mean ± sd, range; E3 = seeds identifying the injected law; the "
            "recovery is given the injected f_multi, so this is statistical spread only):",
            "",
            "| Injected truth | `E2` seeds | `E2w` seeds | E3 |",
            "|---|---|---|---:|",
        ]
        for mk, d in sp["dr4_injection_recovery"].items():
            L.append(
                f"| {MODEL_LABELS[mk]} | {d['E2']['mean']:.3f} ± {d['E2']['sd']:.3f} ({d['E2']['min']:.3f}–{d['E2']['max']:.3f}) | "
                f"{d['E2w']['mean']:.3f} ± {d['E2w']['sd']:.3f} ({d['E2w']['min']:.3f}–{d['E2w']['max']:.3f}) | {d['E3_identified_of_seeds']}/{n} |"
            )
        tz = sp["test_zone_2_30kau"]
        L += [
            "",
            f"## 9. Monte Carlo Seed Spread (`primary_rv_banik`, {n} independent seeds)",
            "",
            "The tables above use one seed each. Rerunning the forward-model templates (and, for the test zone, the "
            "`f_multi` calibration) with independent seeds at the main run's template sizes shows how much of each "
            "`Δ(−ln L)` is Monte Carlo noise. Differences comparable to the sd here should not be read as preferences.",
            "",
            f"Test zone `2–30 kau`: E2 `γ` {tz['E2_gamma']['mean']:.3f} ± {tz['E2_gamma']['sd']:.3f} "
            f"({tz['E2_gamma']['min']:.3f}–{tz['E2_gamma']['max']:.3f}).",
            "",
            "| Model | `Δ(−ln L)` vs Newton, `2–30 kau` (mean ± sd, range) |",
            "|---|---|",
        ]
        for mk, d in tz["dnll_vs_newton_fixed_f"].items():
            L.append(f"| {MODEL_LABELS[mk]} | {fmt(d)} |")
        L += [
            "",
            "| Zone (`log₁₀ g_N`) | N | MOND+EFE | QI edit. C8 | QI edit. Eq. 8 | QI auth. ML19 |",
            "|---|---:|---|---|---|---|",
        ]
        for zname, z in sp["dnll_by_zone"].items():
            L.append(
                f"| `{zname}` | {z['n']} | {fmt(z['mond_efe'])} | {fmt(z['qi_c8_hybrid_efe'])} | "
                f"{fmt(z['qi_eq8_mutual'])} | {fmt(z['qi_ml19_perstar'])} |"
            )
    return "\n".join(L) + "\n"


def write_binned_csv(binned: list[dict], path: Path) -> None:
    """Write machine-readable CSV of binned internal-acceleration results."""
    fields = [
        "log_gN_lo", "log_gN_hi", "log_gN_med", "n", "s_med_kau", "mtot_med_msun",
        "E2_gamma", "E2_lo", "E2_hi", "E2_sys_lo", "E2_sys_hi",
        "E2w_gamma", "E2w_lo", "E2w_hi", "E1_gamma", "E1_lo", "E1_hi",
        "pred_gamma_mond_efe", "pred_gamma_qi_c8", "pred_gamma_qi_c7",
        "pred_gamma_qi_eq8", "pred_gamma_qi_eq8_a1b", "pred_gamma_qi_ml19", "pred_gamma_qi_a1b",
        "dnll_mond_efe", "dnll_qi_c8", "dnll_qi_c7", "dnll_qi_eq8", "dnll_qi_eq8_a1b",
        "dnll_qi_ml19", "dnll_qi_a1b", "dnll_qi_mc25_add",
    ]
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for b in binned:
            bm = b["models"]
            w.writerow({
                "log_gN_lo": b["log_gN_lo"],
                "log_gN_hi": b["log_gN_hi"],
                "log_gN_med": round(b["log_gN_med"], 4),
                "n": b["n"],
                "s_med_kau": round(b["s_med_kau"], 3),
                "mtot_med_msun": round(b["mtot_med_msun"], 3),
                "E2_gamma": round(b["E2_trunc_sqrt2"]["gamma"], 4),
                "E2_lo": round(b["E2_trunc_sqrt2"]["lo"], 4),
                "E2_hi": round(b["E2_trunc_sqrt2"]["hi"], 4),
                "E2_sys_lo": b["E2_sys_band"][0],
                "E2_sys_hi": b["E2_sys_band"][1],
                "E2w_gamma": round(b["E2_wide_trunc_2p2"]["gamma"], 4),
                "E2w_lo": round(b["E2_wide_trunc_2p2"]["lo"], 4),
                "E2w_hi": round(b["E2_wide_trunc_2p2"]["hi"], 4),
                "E1_gamma": round(b["E1_full_median"]["gamma"], 4),
                "E1_lo": round(b["E1_full_median"]["lo"], 4),
                "E1_hi": round(b["E1_full_median"]["hi"], 4),
                "pred_gamma_mond_efe": round(bm["mond_efe"]["gamma_3d_at_med"], 4),
                "pred_gamma_qi_c8": round(bm["qi_c8_hybrid_efe"]["gamma_3d_at_med"], 4),
                "pred_gamma_qi_c7": round(bm["qi_c7_gal_cap"]["gamma_3d_at_med"], 4),
                "pred_gamma_qi_eq8": round(bm["qi_eq8_mutual"]["gamma_3d_at_med"], 4),
                "pred_gamma_qi_eq8_a1b": round(bm["qi_eq8_a1b"]["gamma_3d_at_med"], 4),
                "pred_gamma_qi_ml19": round(bm["qi_ml19_perstar"]["gamma_3d_at_med"], 4),
                "pred_gamma_qi_a1b": round(bm["qi_calibrated_a1b"]["gamma_3d_at_med"], 4),
                "dnll_mond_efe": round(bm["mond_efe"]["dnll_vs_newton"], 2),
                "dnll_qi_c8": round(bm["qi_c8_hybrid_efe"]["dnll_vs_newton"], 2),
                "dnll_qi_c7": round(bm["qi_c7_gal_cap"]["dnll_vs_newton"], 2),
                "dnll_qi_eq8": round(bm["qi_eq8_mutual"]["dnll_vs_newton"], 2),
                "dnll_qi_eq8_a1b": round(bm["qi_eq8_a1b"]["dnll_vs_newton"], 2),
                "dnll_qi_ml19": round(bm["qi_ml19_perstar"]["dnll_vs_newton"], 2),
                "dnll_qi_a1b": round(bm["qi_calibrated_a1b"]["dnll_vs_newton"], 2),
                "dnll_qi_mc25_add": round(bm["qi_mc25_additive"]["dnll_vs_newton"], 2),
            })


def resolve_out_dir(dr4_csv: Path | None, out_dir: Path | None, release: str = "dr4") -> Path:
    """Explicit --out-dir wins; otherwise DR4 runs go to results/dr4/ and DR3 runs to results/."""
    if out_dir is not None:
        return out_dir
    if dr4_csv is None:
        return OUT_DIR
    return DR4_OUT_DIR if release == "dr4" else DR3_FLAT_OUT_DIR


def main() -> None:
    ap = argparse.ArgumentParser(description="A8 Gaia DR3/DR4 wide-binary Quantized Inertia analysis")
    ap.add_argument("--dr4-csv", "--pairs-csv", dest="dr4_csv", type=Path, default=None,
                    help="Self-built pair file from dr4_pairs.py (Gaia DR4 by default; see --release)")
    ap.add_argument("--release", choices=("dr4", "dr3"), default="dr4",
                    help="Gaia release the --dr4-csv/--pairs-csv file was built from (dr3: DR3 pairs without the El-Badry cut)")
    ap.add_argument("--seed", type=int, default=20261128)
    ap.add_argument("--spread-seeds", type=int, default=8,
                    help="Independent seeds for the Monte Carlo seed-spread section (0 or 1 skips it; ~10 s per seed on Gaia DR3, "
                         "longer on a larger catalogue)")
    ap.add_argument(
        "--out-dir", type=Path, default=None,
        help=("Output directory (default: this script's results/ for Gaia DR3, results/dr4/ with --dr4-csv; "
              "a relative path is taken from the current working directory). DR4 runs may not target results/ itself."),
    )
    args = ap.parse_args()

    is_dr4 = args.dr4_csv is not None
    out_dir = resolve_out_dir(args.dr4_csv, args.out_dir, args.release)
    if is_dr4 and out_dir.resolve() == OUT_DIR.resolve():
        ap.error(f"--out-dir {out_dir} is the committed Gaia DR3 baseline directory; choose another directory for this run")
    out_dir.mkdir(parents=True, exist_ok=True)
    a1_aq, a1b_aq = load_sparc_scales()

    d_20kau_m = 20000.0 * AU_M
    qi_asym_3d = float(ml19_qi_dv(1e20, m_star_kg=1.0e30) * 1e-3)
    qi_2m_asym_3d = float(ml19_qi_dv(1e20, m_star_kg=2.0e30) * 1e-3)
    part_a_ml19 = {
        "m_star_kg": 1.0e30,
        "theta_m": THETA_PUBLISHED,
        "at_20kau_3d_kms": {
            "newton": float(ml19_newton_dv(d_20kau_m) * 1e-3),
            "mond_ml19_eq9": float(ml19_mond_efe_dv(d_20kau_m) * 1e-3),
            "qi_ml19_eq13": float(ml19_qi_dv(d_20kau_m) * 1e-3),
        },
        "qi_asymptotic_3d_kms": qi_asym_3d,
        "qi_asymptotic_1d_rms_kms": qi_asym_3d / math.sqrt(3.0),
        "qi_2M_asymptotic_1d_rms_kms": qi_2m_asym_3d / math.sqrt(3.0),
        "hernandez_2019_bins": HERNANDEZ_2019_BINS,
    }
    part_a_prox = proxima_predictions()

    if is_dr4:
        cat_path = args.dr4_csv
        C = load_catalog(cat_path, is_dr4=True, release=args.release)
        # Record basename + SHA-256 only: results/dr4/ is tracked, so never publish a local absolute path.
        src_meta = {
            "mode": f"self_built_pairs_{args.release}",
            "filename": cat_path.name,
            "sha256": sha256_file(cat_path),
            "n_rows": int(len(C["s_kau"])),
        }
    else:
        cat_path = ensure_dr3_catalog()
        C = load_catalog(cat_path, is_dr4=False)
        src_meta = DR3_SOURCE

    cuts_out = {}
    for i, cname in enumerate(("primary_rv_banik", "banik_all", "chae_vp50", "chae_vp50_norv", "strict_130pc")):
        cuts_out[cname] = run_cut_analysis(
            C, cname, a1_aq, a1b_aq, seed=args.seed + 100 * i,
            detailed=(cname in ("primary_rv_banik", "chae_vp50")),
        )

    # Dereddened MJ-based vs MV-based mass-polynomial sensitivity check on primary cut
    C_mj = dict(C)
    C_mj["M1"], C_mj["M2"] = C["M1_mj"], C["M2_mj"]
    C_mj["mtot"] = C_mj["M1"] + C_mj["M2"]
    C_mj["vc"] = 1e-3 * np.sqrt(G_SI * M_SUN * C_mj["mtot"] / C["s_m"])
    C_mj["vt"] = C["vp"] / C_mj["vc"]
    C_mj["gN"] = G_SI * M_SUN * C_mj["mtot"] / (C["s_m"] ** 2)
    C_mj["log_gN"] = np.log10(C_mj["gN"])
    mj_sens = run_cut_analysis(C_mj, "primary_rv_banik", a1_aq, a1b_aq, seed=args.seed + 999, detailed=False)

    chae_forensics = run_chae_methodology_forensics(C, seed=args.seed + 1111)
    exact_orbit_check = run_exact_nonkeplerian_orbit_check(C, a1b_aq, seed=args.seed + 2222)
    dr4_forecast = run_dr4_injection_forecast(
        C, a1b_aq, seed=20261202,
        native_f_multi=cuts_out["primary_rv_banik"]["validation_calibration"]["f_multi_best"],
    )
    seed_spread = None
    if args.spread_seeds > 1:
        seed_spread = run_seed_spread(
            C, a1_aq, a1b_aq, cuts_out["primary_rv_banik"]["validation_calibration"]["f_multi_best"],
            n_seeds=args.spread_seeds,
        )

    res = {
        "inputs": {
            "release": ("Gaia DR4" if args.release == "dr4" else "Gaia DR3 (self-built pairs, flat 5 km/s ceiling)") if is_dr4 else "Gaia DR3",
            "flat_ceiling": is_dr4,
            "source": src_meta,
            "constants": {
                "c_ms": C_LIGHT,
                "G_si": G_SI,
                "theta_published_m": THETA_PUBLISHED,
                "a_Q_published_ms2": AQ_PUBLISHED,
                "a_Q_a1_sparc_ms2": a1_aq,
                "a_Q_a1b_sparc_ms2": a1b_aq,
                "a0_mond_ms2": A0_MOND,
                "g_ext_solar_over_a0": GE_SOLAR_A0,
            },
        },
        "part_a_ml19": part_a_ml19,
        "part_a_proxima": part_a_prox,
        "cuts": cuts_out,
        "mass_relation_sensitivity_mj": mj_sens,
        "chae_methodology_forensics": chae_forensics,
        "exact_nonkeplerian_orbit_check": exact_orbit_check,
        "dr4_forecast": dr4_forecast,
        "monte_carlo_seed_spread": seed_spread,
    }

    (out_dir / "results.json").write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n")
    (out_dir / f"gaia_{args.release if is_dr4 else 'dr4'}_single_stars.adql").write_text(single_star_adql(args.release if is_dr4 else "dr4"))
    write_binned_csv(cuts_out["primary_rv_banik"]["binned_acceleration"], out_dir / "binned_acceleration.csv")
    write_fig1_gamma_vs_gn(res, a1b_aq, out_dir / "fig-1-gamma-vs-acceleration.svg")
    write_fig2_vtilde_hist(res, out_dir / "fig-2-low-gn-vtilde-distributions.svg")
    write_fig3_ml19_and_dr4(res, out_dir / "fig-3-ml19-and-dr4-forecast.svg")
    md = build_summary_markdown(res)
    (out_dir / "summary.md").write_text(md)
    print(md)
    print(f"\nWrote outputs to {out_dir}")


if __name__ == "__main__":
    main()
