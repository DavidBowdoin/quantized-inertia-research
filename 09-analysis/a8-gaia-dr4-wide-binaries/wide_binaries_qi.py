#!/usr/bin/env python3
"""A8: Gaia DR3 wide binaries binned by internal acceleration, and frozen Gaia DR4 pipeline.

Tests Mike McCulloch's published Quantized Inertia (QI) wide-binary equations
(McCulloch & Lucio 2019, Ap&SS 364, 121; McCulloch 2024, MNRASL 532, L67;
McCulloch 2025, MNRAS 538, 1692) against Newtonian gravity, MOND with the
Galactic external field effect (EFE), and clearly labelled editorial variants.

Run from repo root:
    .venv/bin/python -I 09-analysis/a8-gaia-dr4-wide-binaries/wide_binaries_qi.py
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import urllib.request
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar

HERE = Path(__file__).resolve().parent
ANALYSIS_ROOT = HERE.parent
DATA_DIR = HERE / "data"
OUT_DIR = HERE / "results"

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
        "with Gaia DR3 RUWE values (Chae 2024, Zenodo 10986733). Distinct from Newton_dr3_MSMS_d200pc_5.csv "
        "(Zenodo 10652994, SHA-256 4ed46795...e05cd), which Boufourou's 8 Sep 2026 correction identified as "
        "having been mistakenly analysed as real sky data in arXiv:2608.24556v1."
    ),
}

# Chae (2023) Table 1 polynomial coefficients: log10(M / Msun) = sum_{i=0}^{10} a_i * M_G^i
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
# Inverse polynomial: M_G = sum_{i=0}^{10} b_i * (log10(M / Msun))^i (Chae 2023 MagG_M_polyfit_V_Ic.dat)
POLY_INV_MV = np.array([
    4.8326014788505347e+00, -1.3006719347456318e+01, 3.8069755836718855e+00,
    1.4261956882329343e+01, -9.3511134416218056e+00, -1.8436824076856226e+01,
    1.0707218730788490e+01, 1.3797100960962503e+01, -6.9664975133604123e+00,
    -4.8960908866447355e+00, 2.5919158951284169e+00,
])

# Hernandez et al. (2019, IJMPD 28, 1950101, arXiv:1810.08696v3 Table 1 & Fig. 5) 5-bin Gaia DR2 benchmark
# Verified directly from the 80/81 perspective-corrected Table 1 pairs on log10(dR/pc) edges [-2.5,-1.8,-1.1,-0.4,0.3,1.0]
HERNANDEZ_2019_BINS = [
    {"bin": 1, "log_r_lo": -2.5, "log_r_hi": -1.8, "r_med_pc": 0.0094, "n_v3": 21, "n_v1": 21, "rms_ra_kms": 0.525, "rms_dec_kms": 0.315},
    {"bin": 2, "log_r_lo": -1.8, "log_r_hi": -1.1, "r_med_pc": 0.0315, "n_v3": 23, "n_v1": 24, "rms_ra_kms": 0.221, "rms_dec_kms": 0.398},
    {"bin": 3, "log_r_lo": -1.1, "log_r_hi": -0.4, "r_med_pc": 0.1750, "n_v3": 17, "n_v1": 17, "rms_ra_kms": 0.478, "rms_dec_kms": 0.705},
    {"bin": 4, "log_r_lo": -0.4, "log_r_hi":  0.3, "r_med_pc": 0.9795, "n_v3":  8, "n_v1":  8, "rms_ra_kms": 1.136, "rms_dec_kms": 0.746},
    {"bin": 5, "log_r_lo":  0.3, "log_r_hi":  1.0, "r_med_pc": 2.8708, "n_v3": 12, "n_v1": 13, "rms_ra_kms": 0.843, "rms_dec_kms": 0.987},
]

# Internal Newtonian acceleration bins log10(g_N / m s^-2) across [0.2, 30] kau
GN_BIN_EDGES = [-7.0, -8.0, -8.8, -9.4, -10.0, -10.5, -11.6]  # descending order handled below
GN_BINS = [
    (-8.0, -7.0, "High-g_N calibration"),
    (-8.8, -8.0, "Upper transition"),
    (-9.4, -8.8, "Onset (g_N ~ 1-4 a_0)"),
    (-10.0, -9.4, "Moderate low-g_N"),
    (-10.5, -10.0, "Deep regime (0.25-0.8 a_0)"),
    (-11.6, -10.5, "Ultra-deep (< 0.25 a_0)"),
]


# ============================================================================
# 1. Exact Gravity & Quantized Inertia Equations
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
    """McCulloch & Lucio (2019) Eq. 9: equal-mass circular MOND+EFE relative speed (m/s).

    Uses rationalized quadratic root to avoid floating-point cancellation when ag*d >> GM/d.
    """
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
    # Full per-star / test-particle transition formula (McCulloch 2012 / 2019 limit M2 << M1)
    gn = gm / (r_m * r_m)
    aq = 2.0 * C_LIGHT * C_LIGHT / theta_m
    gam_full = 0.5 * (1.0 + math.sqrt(1.0 + 4.0 * aq / gn))
    v_qi_full = v_newt_circ * math.sqrt(gam_full)
    v_mond_no_efe = (gm * A0_MOND) ** 0.25 * 1e-3
    # Kervella et al. (2017, A&A 598, L7): r_3d ≈ 13.0 kau, e ≈ 0.50 -> Newtonian escape speed sqrt(2 GM / r)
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


def gamma_boost(
    model: str,
    r3d_m: np.ndarray,
    m1_msun: np.ndarray,
    m2_msun: np.ndarray,
    aq_override: float | None = None,
) -> np.ndarray:
    """Effective gravity/inertia boost gamma = a_rel / g_N at 3D separation r3d_m.

    Models:
      - 'newton': gamma = 1
      - 'mond_efe': QUMOND/AQUAL Solar-neighbourhood EFE boost (g_e = 1.8 a0 -> plateau ~1.38)
      - 'qi_ml19_perstar': Authoritative McCulloch & Lucio (2019, Eqs. 10-12) per-star barycentric rule
                           (exact match to ML19 Eq. 13 for M1=M2 and Proxima 2024 Eq. 5 for M2<<M1)
      - 'qi_ml19_equal': Authoritative McCulloch & Lucio (2019, Eq. 13) equal-mass M = M_tot/2 rule
      - 'qi_mc25_additive': Authoritative McCulloch (2025, Eqs. 6 & 9) additive floor a = g_N + 2c^2/Theta
      - 'qi_rel_simple': Editorial relative-coordinate simple-mu completion (conserves CoM for M1 != M2)
      - 'qi_calibrated_a1b': Editorial SPARC-calibrated scale (A1b Theta ≈ 1.37e27 m) with per-star rule
      - 'qi_calibrated_a1': Editorial SPARC-calibrated scale (A1 Theta ≈ 1.23e27 m) with per-star rule
      - 'qi_early_theta': Sensitivity check with older Theta = 2.6e26 m (2007-2016)
    """
    mtot = m1_msun + m2_msun
    gn = G_SI * M_SUN * mtot / (r3d_m * r3d_m)
    if model == "newton":
        return np.ones_like(gn)
    if model == "mond_efe":
        y = np.hypot(gn / A0_MOND, GE_SOLAR_A0)
        return 0.5 + np.sqrt(0.25 + 1.0 / y)

    aq = AQ_PUBLISHED if aq_override is None else aq_override
    if model == "qi_early_theta":
        aq = AQ_EARLY

    if model in ("qi_ml19_perstar", "qi_calibrated_a1b", "qi_calibrated_a1", "qi_early_theta"):
        # Star 1 accelerates toward CoM under M2; star 2 under M1; a_rel = a1 + a2
        gn1 = np.maximum((m2_msun / mtot) * gn, 1e-30)
        gn2 = np.maximum((m1_msun / mtot) * gn, 1e-30)
        a1 = 0.5 * gn1 * (1.0 + np.sqrt(1.0 + 4.0 * aq / gn1))
        a2 = 0.5 * gn2 * (1.0 + np.sqrt(1.0 + 4.0 * aq / gn2))
        return (a1 + a2) / gn
    if model == "qi_ml19_equal":
        return 0.5 * (1.0 + np.sqrt(1.0 + 8.0 * aq / gn))
    if model == "qi_rel_simple":
        return 0.5 * (1.0 + np.sqrt(1.0 + 4.0 * aq / gn))
    if model == "qi_mc25_additive":
        return 1.0 + aq / gn
    raise ValueError(f"Unknown model: {model}")


# ============================================================================
# 2. Data Ingestion, Perspective Correction & Galactocentric Coordinates
# ============================================================================

def ensure_dr3_catalog(path: Path | None = None) -> Path:
    """Verify (or download) Chae's Gaia DR3 81,880-pair wide-binary CSV."""
    target = path or (DATA_DIR / DR3_SOURCE["filename"])
    if not target.exists():
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(DR3_SOURCE["url"], headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as resp:
            target.write_bytes(resp.read())
    if path is None:
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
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
    """Exact 3D unit-vector spherical perspective correction at common pair distance dm_pc.

    Removes apparent proper-motion differences induced by converging meridians and radial motion
    along separated lines of sight without injecting individual-parallax differences.
    """
    ra1, dec1 = np.deg2rad(ra1_deg), np.deg2rad(dec1_deg)
    ra2, dec2 = np.deg2rad(ra2_deg), np.deg2rad(dec2_deg)

    r1 = np.stack([np.cos(dec1) * np.cos(ra1), np.cos(dec1) * np.sin(ra1), np.sin(dec1)], axis=-1)
    r2 = np.stack([np.cos(dec2) * np.cos(ra2), np.cos(dec2) * np.sin(ra2), np.sin(dec2)], axis=-1)
    rm = r1 + r2
    rm /= np.maximum(np.linalg.norm(rm, axis=-1, keepdims=True), 1e-15)

    zhat = np.array([0.0, 0.0, 1.0])
    eam = np.cross(zhat, rm)
    eam_norm = np.linalg.norm(eam, axis=-1, keepdims=True)
    eam = np.where(eam_norm > 1e-12, eam / np.maximum(eam_norm, 1e-12), np.array([1.0, 0.0, 0.0]))
    edm = np.cross(rm, eam)

    ea1 = np.stack([-np.sin(ra1), np.cos(ra1), np.zeros_like(ra1)], axis=-1)
    ed1 = np.stack([-np.sin(dec1) * np.cos(ra1), -np.sin(dec1) * np.sin(ra1), np.cos(dec1)], axis=-1)
    ea2 = np.stack([-np.sin(ra2), np.cos(ra2), np.zeros_like(ra2)], axis=-1)
    ed2 = np.stack([-np.sin(dec2) * np.cos(ra2), -np.sin(dec2) * np.sin(ra2), np.cos(dec2)], axis=-1)

    v_scale = KAPPA * dm_pc
    # Reconstruct exact 3D systemic velocity vector from observed (vr_sys, mu1, mu2) via 3 fixed-point updates
    # on the spherical tangent triad (converges to machine precision < 1e-14 even for degree-scale separations)
    v_obs_sum = v_scale[:, None] * (
        mu1ra[:, None] * ea1 + mu1dec[:, None] * ed1 + mu2ra[:, None] * ea2 + mu2dec[:, None] * ed2
    )
    v_sys = vr_sys_kms[:, None] * rm + 0.5 * v_obs_sum
    for _ in range(4):
        # Enforce V_sys . rm = vr_sys and (I - r1 r1^T + I - r2 r2^T) V_sys = v_obs_sum + (V_sys.r1 r1 + V_sys.r2 r2 - 2 vr_sys rm)
        vr1_p = np.sum(v_sys * r1, axis=-1, keepdims=True)
        vr2_p = np.sum(v_sys * r2, axis=-1, keepdims=True)
        v_full_sum = v_obs_sum + vr1_p * r1 + vr2_p * r2
        v_perp_m = 0.5 * v_full_sum - np.sum(0.5 * v_full_sum * rm, axis=-1, keepdims=True) * rm
        v_sys = vr_sys_kms[:, None] * rm + v_perp_m

    dmua_persp = np.sum(v_sys * (ea1 - ea2), axis=-1) / v_scale
    dmud_persp = np.sum(v_sys * (ed1 - ed2), axis=-1) / v_scale
    return (mu1ra - mu2ra) - dmua_persp, (mu1dec - mu2dec) - dmud_persp


def galactocentric_environment(ra_deg: np.ndarray, dec_deg: np.ndarray, d_pc: np.ndarray) -> dict[str, np.ndarray]:
    """Compute Galactocentric cylindrical (R_GC, z_GC), sky angle to GC, and local external field g_ext/a0."""
    # ICRS to Galactic rotation matrix (IAU / Hipparcos standard)
    r_gal = np.array([
        [-0.0548755604162154, -0.8734370902348850, -0.4838350155487132],
        [+0.4941094278755837, -0.4448296299600112, +0.7469822444972189],
        [-0.8676661490190047, -0.1980763734312015, +0.4559837761750669],
    ])
    ra, dec = np.deg2rad(ra_deg), np.deg2rad(dec_deg)
    u_icrs = np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], axis=-1)
    u_gal = u_icrs @ r_gal.T  # u_gal[:,0] points toward Galactic Centre (l=0, b=0)
    cos_theta_gc = u_gal[:, 0]

    r_sun_pc = 8178.0  # GRAVITY Collaboration (2019)
    z_sun_pc = 20.8    # Bennett & Bovy (2019)
    x_gc = r_sun_pc - d_pc * u_gal[:, 0]
    y_gc = d_pc * u_gal[:, 1]
    z_gc = z_sun_pc + d_pc * u_gal[:, 2]
    r_cyl_pc = np.hypot(x_gc, y_gc)

    # Local external acceleration g_ext: radial V_c^2 / R_GC + vertical Kuijken-Gilmore disk restoration
    vc_ms = 232.8e3
    g_rad = (vc_ms * vc_ms) / (r_cyl_pc * PC_M)
    # Approximate vertical field near z <= 220 pc: g_z ~ 2*pi*G*Sigma_eff * (|z| / sqrt(z^2 + h_z^2))
    sigma_eff = 68.0 * M_SUN / (PC_M * PC_M)  # ~68 Msun/pc^2 total disk+halo vertical surface term
    g_vert = 2.0 * math.pi * G_SI * sigma_eff * (np.abs(z_gc) / np.hypot(z_gc, 180.0))
    g_ext = np.hypot(g_rad, g_vert)
    return {
        "R_gc_kpc": r_cyl_pc * 1e-3,
        "z_gc_pc": z_gc,
        "cos_theta_gc": cos_theta_gc,
        "g_ext_over_a0": g_ext / A0_MOND,
    }


def load_catalog(csv_path: Path, is_dr4: bool = False) -> dict[str, np.ndarray]:
    """Load wide-binary CSV (Gaia DR3 Zenodo format or Gaia DR4 query export) and compute observables."""
    with csv_path.open(newline="") as f:
        reader = csv.reader(f)
        hdr = [h.strip() for h in next(reader)]
        # Map flexible DR3 / DR4 column names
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
            C[k] = np.zeros(n, dtype=float)
        else:
            C[k] = np.array([float(r[ci]) if r[ci] not in ("", "nan", "NaN", "NULL", "None") else np.nan for r in raw_rows], dtype=float)

    if is_dr4 and np.all(np.nan_to_num(C["R_chance"], nan=0.0) == 0.0):
        raise ValueError(
            "Refusing to run DR4 mode with placeholder all-zero R_chance values. "
            "Populate empirical phase-space chance-alignment probabilities R_chance (El-Badry+21 §2.2 "
            "or a shifted-RA control query) before running --dr4-csv."
        )

    # Compute polynomial masses if missing (e.g., direct Gaia DR4 ADQL export) and MJ sensitivity masses
    C["M1_mv"] = 10.0 ** poly_eval(POLY_MV, C["MagG1"])
    C["M2_mv"] = 10.0 ** poly_eval(POLY_MV, C["MagG2"])
    C["M1_mj"] = 10.0 ** poly_eval(POLY_MJ, C["MagG1"])
    C["M2_mj"] = 10.0 ** poly_eval(POLY_MJ, C["MagG2"])
    if num_cols["M1"] is None or np.all(C["M1"] == 0):
        C["M1"] = C["M1_mv"]
        C["M2"] = C["M2_mv"]

    # Common inverse-variance weighted distance d_M
    w_d1 = 1.0 / np.maximum(C["d1_err"], 1e-6) ** 2
    w_d2 = 1.0 / np.maximum(C["d2_err"], 1e-6) ** 2
    dm = (w_d1 * C["d1"] + w_d2 * C["d2"]) / (w_d1 + w_d2)
    C["dm"] = dm

    # Mask missing RV sentinels (-10000, -20000, or NaN)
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
    vp = KAPPA * dm * dmu  # km/s
    vp_raw = KAPPA * dm * np.hypot(C["mu1ra"] - C["mu2ra"], C["mu1dec"] - C["mu2dec"])

    mtot = C["M1"] + C["M2"]
    s_m = C["s_kau"] * 1e3 * AU_M
    vc = 1e-3 * np.sqrt(G_SI * M_SUN * mtot / s_m)  # km/s
    gn = G_SI * M_SUN * mtot / (s_m * s_m)          # m/s^2

    sig_mua = np.hypot(C["mu1ra_err"], C["mu2ra_err"])
    sig_mud = np.hypot(C["mu1dec_err"], C["mu2dec_err"])
    sig_vp = KAPPA * dm * np.sqrt((sig_mua * dmua) ** 2 + (sig_mud * dmud) ** 2) / np.maximum(dmu, 1e-12)
    # Direction-independent 1D noise scale for Rice-bias diagnostic & selection cuts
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

    # Selection flags
    a_cmd, b_cmd = 4.0 - 3.6 * 17.0 / 11.5 + 0.1, 3.6 / 11.5
    cmd_ok = (
        (C["MagG1"] > 4.0) & (C["MagG1"] < 14.0) &
        (C["MagG2"] > 4.0) & (C["MagG2"] < 14.0) &
        (C["bp_rp1"] > a_cmd + b_cmd * C["MagG1"]) &
        (C["bp_rp2"] > a_cmd + b_cmd * C["MagG2"])
    )
    dd = np.abs(C["d1"] - C["d2"])
    dd_max = np.sqrt((3.0 * C["d1_err"]) ** 2 + (3.0 * C["d2_err"]) ** 2 + (6.0 * C["s_kau"] * 1e3 / 206265.0) ** 2)
    derr_ok = np.maximum(C["d1_err"] / C["d1"], C["d2_err"] / C["d2"]) < 0.01

    # Radial-velocity consistency when both stars have measured RVs (allowing generous 2x boost margin so QI isn't cut!)
    drv_orb = 0.9419 * 1.3 * np.sqrt(mtot / C["s_kau"]) * 2.0
    drv_max = np.sqrt((3.0 * np.nan_to_num(C["RV1_err"])) ** 2 + (3.0 * np.nan_to_num(C["RV2_err"])) ** 2 + drv_orb ** 2)
    rv_consistent = (~C["has_both_rv"]) | (np.abs(C["RV1"] - C["RV2"]) < drv_max)

    # Optional DR4 NSS / multi-peak vetting
    dr4_single_ok = (C["ipd1"] <= 2.0) & (C["ipd2"] <= 2.0) & (C["nss1"] == 0) & (C["nss2"] == 0)
    ruwe_max = np.maximum(C["ruwe1"], C["ruwe2"])

    base_clean = cmd_ok & (C["R_chance"] < 0.01) & (ruwe_max < 1.2) & (dd < dd_max) & derr_ok & rv_consistent & dr4_single_ok
    C["base_clean"] = base_clean
    C["cuts"] = {
        "primary_rv_banik": base_clean & C["has_any_rv"] & (sig_vt < 0.10),
        "banik_all": base_clean & (sig_vt < 0.10),
        "chae_vp50": base_clean & C["has_any_rv"] & (sig_vp_iso < 0.05),
        "strict_130pc": base_clean & C["has_any_rv"] & (dm < 130.0) & (sig_vt < 0.10),
    }

    C["env"] = galactocentric_environment(C["RA1"], C["DEC1"], dm)
    C["is_dr4"] = np.array([1 if is_dr4 else 0])
    return C


# ============================================================================
# 3. Vectorized Forward 3D Population + Hierarchical-Triple Simulator
# ============================================================================

def draw_eccentricities(rng: np.random.Generator, s_kau: np.ndarray, e_mode: str) -> np.ndarray:
    """Sample orbital eccentricities under Hwang(s), thermal (2e), or superthermal (2.3 e^1.3) priors."""
    n = len(s_kau)
    if e_mode in ("thermal", "opik_thermal"):
        return np.clip(np.sqrt(rng.random(n)), 0.001, 0.995)
    if e_mode == "superthermal":
        return np.clip(rng.power(2.3, size=n), 0.001, 0.995)
    if e_mode == "hwang_sep":
        # Hwang et al. (2022) Fig. 7 cubic polynomial fit (Chae 2023/2024 Eq. 6): p(e) = (gamma_e + 1) e^{gamma_e}
        x = np.log10(np.maximum(s_kau * 1e3, 10.0))
        gam_plus_1 = np.clip(1.0 - 5.12340377 + 4.61235048 * x - 1.09835007 * x * x + 0.08748435 * x ** 3, 0.2, 2.5)
        u = np.maximum(rng.random(n), 1e-12)
        return np.clip(u ** (1.0 / gam_plus_1), 0.001, 0.995)
    raise ValueError(f"Unknown eccentricity prior: {e_mode}")


def kepler_3d_projection(
    rng: np.random.Generator,
    e: np.ndarray,
    beta_a: float = 1.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Draw random orbital phase & 3D orientation conditioned on observed projected separation s.

    Under an intrinsic semi-major axis distribution dN/da ~ a^{-beta_a} (beta_a = 1.0 is Öpik's law;
    beta_a = 1.6 is the El-Badry & Rix 2018 Solar-neighbourhood wide-binary power law), conditioning
    on observed projected separation s weights orbital configurations by Jacobian * prior ~ (s/a)^{beta_a - 1}.
    Uses exact per-element rejection sampling ((s/a / 2)^{beta_a - 1} <= 1 since s/a < 2) so each pair i
    strictly retains its own separation-dependent eccentricity e[i].
    """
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
    for _ in range(6):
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
    MagG: np.ndarray,
    d_pc: np.ndarray,
    s_outer_kau: np.ndarray,
    baseline_yr: float = 2.83,
    theta_res_arcsec: float = 0.5,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Vectorized unresolved inner-binary mass splitting and photocenter sky velocity kick (km/s).

    Adapts Chae (2023/2024) §3.2 & Pittordis et al. (2025): splits total G-band flux into two stars via
    del_m = 1.0 + 11.0 * U^{1/0.35} (matching the main-sequence CMD overluminosity cut), draws log-uniform
    inner semi-major axis in [0.01 AU, min(theta_res * d_pc, 0.3 * s_outer)], and suppresses photocenter
    motion when inner period P_in < baseline_yr (time-averaged out over Gaia baseline) or when astrometric
    wobble exceeds the RUWE threshold.
    """
    n = len(MagG)
    # Companions surviving the main-sequence CMD cut (bp_rp > a_cmd + b_cmd*MagG) cannot brighten the primary
    # by ~0.75 mag at constant colour (equal-mass twins are rejected by CMD/lobster cuts); surviving companions
    # have delta_m >= 1.0 mag (brightening <= 0.36 mag)
    del_m = 1.0 + 11.0 * rng.power(0.35, size=n)
    fl1 = 1.0 / (1.0 + 10.0 ** (-0.4 * del_m))
    mg1 = -2.5 * np.log10(fl1) + MagG
    mg2 = -2.5 * np.log10(np.maximum(1.0 - fl1, 1e-12)) + MagG
    m1 = 10.0 ** poly_eval(POLY_MV, np.clip(mg1, 3.0, 16.5))
    m2 = 10.0 ** poly_eval(POLY_MV, np.clip(mg2, 3.0, 16.5))
    m_true = m1 + m2

    a_max_au = np.maximum(np.minimum(theta_res_arcsec * d_pc, 0.3 * s_outer_kau * 1e3), 0.02)
    log_a = rng.uniform(math.log10(0.01), np.log10(a_max_au))
    a_in_au = 10.0 ** log_a

    e_in = np.clip(rng.power(1.2, size=n), 0.001, 0.95)
    _, _, vt_in = kepler_3d_projection(rng, e_in)
    # Photocenter-barycenter fractional lever arm r_CL (luminosity L ~ M^3.5)
    alp = 3.5
    r_cl = (m1 * m2 * np.abs(m1 ** (alp - 1.0) - m2 ** (alp - 1.0))) / ((m_true) * (m1 ** alp + m2 ** alp))

    p_in_yr = np.sqrt((a_in_au ** 3) / np.maximum(m_true, 0.08))
    # Smooth time-averaging & RUWE survival filter (Chae 2023 P_in < 3 yr cutoff + RUWE wobble cap)
    # Photocenter angular semi-amplitude alpha_pb = r_cl * a_in_au / d_pc (in arcsec -> *1000 in mas)
    alpha_pb_mas = 1e3 * r_cl * a_in_au / d_pc
    # Systems with P_in ~ baseline_yr and alpha_pb > ~0.6 mas induce RUWE > 1.2 and are rejected by RUWE<1.2!
    phase_frac = np.minimum(baseline_yr / p_in_yr, 1.0)
    wobble_mas = alpha_pb_mas * np.sin(0.5 * math.pi * phase_frac) ** 2
    survives_ruwe = (p_in_yr >= baseline_yr) & (wobble_mas < 0.75)

    v_rel_in_kms = 1e-3 * np.sqrt(G_SI * M_SUN * m_true / (a_in_au * AU_M)) * vt_in
    v_kick = np.where(survives_ruwe, r_cl * v_rel_in_kms, 0.0)
    phi_k = rng.uniform(0.0, 2.0 * math.pi, n)
    return m_true, v_kick * np.cos(phi_k), v_kick * np.sin(phi_k), survives_ruwe


def simulate_ensemble(
    C: dict[str, np.ndarray],
    idx: np.ndarray,
    rng: np.random.Generator,
    model: str = "newton",
    e_mode: str = "hwang_sep",
    n_rep: int = 25,
    aq_override: float | None = None,
    apply_elbadry_cut: bool = True,
    baseline_yr: float = 2.83,
    pm_err_scale: float = 1.0,
) -> dict[str, np.ndarray]:
    """Generate separate pure-binary and unresolved-triple vtilde templates for pair indices `idx`.

    Returns both pure-binary and triple-perturbed vtilde arrays (plus upstream El-Badry survival masks)
    so any f_multi mixture can be evaluated instantaneously without re-simulating orbits.
    """
    ii = np.repeat(idx, n_rep)
    n = len(ii)
    s_kau = C["s_kau"][ii]
    s_m = C["s_m"][ii]
    dm = C["dm"][ii]
    m1_cat = C["M1"][ii]
    m2_cat = C["M2"][ii]
    vc_cat = C["vc"][ii]  # Observable denominator always uses single-star photometric M1_cat + M2_cat!

    e = draw_eccentricities(rng, s_kau, e_mode)
    beta_a = 1.0 if e_mode == "opik_thermal" else 1.6
    _, r_over_s, vt_unit = kepler_3d_projection(rng, e, beta_a=beta_a)
    r3d_m = s_m * r_over_s

    # 1. Pure binary branch
    gam_bin = gamma_boost(model, r3d_m, m1_cat, m2_cat, aq_override=aq_override)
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

    # 2. Hierarchical triple / quadruple branch (40% A-only, 30% B-only, 30% both: Chae 2023 §3.2)
    u_opt = rng.random(n)
    has_a = (u_opt < 0.40) | (u_opt >= 0.70)
    has_b = u_opt >= 0.40

    m1_tr, vkx_a, vky_a, _ = simulate_inner_triple_kick(rng, C["MagG1"][ii], dm, s_kau, baseline_yr=baseline_yr)
    m2_tr, vkx_b, vky_b, _ = simulate_inner_triple_kick(rng, C["MagG2"][ii], dm, s_kau, baseline_yr=baseline_yr)
    m1_eff = np.where(has_a, m1_tr, m1_cat)
    m2_eff = np.where(has_b, m2_tr, m2_cat)
    vkx = np.where(has_a, vkx_a, 0.0) - np.where(has_b, vkx_b, 0.0)
    vky = np.where(has_a, vky_a, 0.0) - np.where(has_b, vky_b, 0.0)

    gam_tr = gamma_boost(model, r3d_m, m1_eff, m2_eff, aq_override=aq_override)
    mass_boost = np.sqrt((m1_eff + m2_eff) / (m1_cat + m2_cat))
    vp_tr_outer = vc_cat * mass_boost * vt_unit * np.sqrt(gam_tr)
    vx_tr = vp_tr_outer * np.cos(ang) + vkx
    vy_tr = vp_tr_outer * np.sin(ang) + vky
    vp_tr_obs = np.hypot(vx_tr + nx, vy_tr + ny)
    vt_tr_obs = vp_tr_obs / vc_cat

    # Upstream bound-orbit selection ceiling: El-Badry et al. (2021, Eq. 2) dv <= 2.1*(s_kau)^(-0.5) + 3*sig_vp
    # for DR3, or flat 5.0 km/s ceiling when running on a widened-cone DR4 export (is_dr4=True)
    sig_vp_obs = np.hypot(sig_vx, sig_vy) / math.sqrt(2.0)
    is_dr4 = bool(C.get("is_dr4", np.array([0]))[0])
    vp_ceil = np.full(n, 5.0) if is_dr4 else (2.1 * (s_kau ** -0.5) + 3.0 * sig_vp_obs)
    if apply_elbadry_cut:
        ok_bin = vp_bin_obs <= vp_ceil
        ok_tr = vp_tr_obs <= vp_ceil
    else:
        ok_bin = np.ones(n, dtype=bool)
        ok_tr = np.ones(n, dtype=bool)

    return {
        "vt_bin": vt_bin_obs[ok_bin],
        "vt_tr": vt_tr_obs[ok_tr],
        "surv_bin": float(np.mean(ok_bin)),
        "surv_tr": float(np.mean(ok_tr)),
    }


def mix_samples(ens: dict[str, np.ndarray], f_multi: float, rng: np.random.Generator) -> np.ndarray:
    """Combine pure-binary and triple draws according to multiplicity fraction f_multi."""
    vb, vt = ens["vt_bin"], ens["vt_tr"]
    f = float(np.clip(f_multi, 0.0, 0.95))
    nb = int(round((1.0 - f) * len(vb)))
    nt = int(round(f * len(vt)))
    if nt == 0:
        return vb
    if nb == 0:
        return vt
    ib = rng.choice(len(vb), size=nb, replace=False) if nb < len(vb) else np.arange(len(vb))
    it = rng.choice(len(vt), size=nt, replace=False) if nt < len(vt) else np.arange(len(vt))
    return np.concatenate([vb[ib], vt[it]])


# ============================================================================
# 4. Estimators E1, E2, E2-wide & E3 (Mixture Poisson Likelihood)
# ============================================================================

HIST_EDGES = np.linspace(0.0, 2.5, 26)  # 25 bins of width 0.10 in vtilde


def hist_probs(vt_arr: np.ndarray, edges: np.ndarray = HIST_EDGES, eps: float = 1e-6) -> np.ndarray:
    """Normalized histogram probability vector over [0, 2.5] with floor eps."""
    sub = vt_arr[(vt_arr >= edges[0]) & (vt_arr < edges[-1])]
    if len(sub) == 0:
        p = np.full(len(edges) - 1, 1.0 / (len(edges) - 1))
        return p
    h, _ = np.histogram(sub, bins=edges)
    p = h.astype(float) / max(len(sub), 1)
    p = np.maximum(p, eps)
    return p / np.sum(p)


def fit_fmulti_validation(
    vt_data: np.ndarray,
    ens_newton_val: dict[str, np.ndarray],
) -> dict[str, float]:
    """Calibrate multiplicity fraction f_multi on the Newtonian validation zone s in [0.2, 2.0) kau."""
    h_obs, _ = np.histogram(vt_data[(vt_data >= HIST_EDGES[0]) & (vt_data < HIST_EDGES[-1])], bins=HIST_EDGES)
    n_obs = int(np.sum(h_obs))
    p_bin = hist_probs(ens_newton_val["vt_bin"])
    p_tr = hist_probs(ens_newton_val["vt_tr"])

    def nll(f: float) -> float:
        p = (1.0 - f) * p_bin + f * p_tr
        p /= np.sum(p)
        return -float(np.sum(h_obs * np.log(np.maximum(p, 1e-12))))

    res = minimize_scalar(nll, bounds=(0.0, 0.85), method="bounded")
    f_best = float(res.x)

    # Check pre-registration Gate D1: does Newton + calibrated f_multi reproduce truncated median to < 2%?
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
    ens: dict[str, np.ndarray],
    f_fixed: float,
) -> dict[str, float]:
    """Compute E3 multinomial/Poisson log-likelihood both at validation-calibrated f_multi and profiled f_multi."""
    h_obs, _ = np.histogram(vt_data[(vt_data >= HIST_EDGES[0]) & (vt_data < HIST_EDGES[-1])], bins=HIST_EDGES)
    p_bin = hist_probs(ens["vt_bin"])
    p_tr = hist_probs(ens["vt_tr"])

    def nll(f: float) -> float:
        p = (1.0 - f) * p_bin + f * p_tr
        p /= np.sum(p)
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
    ens_newton: dict[str, np.ndarray],
    f_multi: float,
    C: dict[str, np.ndarray],
    idx: np.ndarray,
    rng: np.random.Generator,
    trunc: float | None = math.sqrt(2.0),
    n_boot: int = 200,
    e_mode: str = "hwang_sep",
    baseline_yr: float = 2.83,
    pm_err_scale: float = 1.0,
) -> dict[str, float]:
    """Invert observed median(vtilde) into effective constant gamma = G_eff/G_N via zone-matched noisy template.

    Accounts for Rice 2D noise bias and fixed ceiling truncation (`trunc = sqrt(2)`, `2.2`, or `None` for E1)
    by stepping gamma on a fine grid on the exact same simulated orbital draws.
    """
    if len(vt_data) == 0:
        return {"gamma": float("nan"), "lo": float("nan"), "hi": float("nan"), "med_obs": float("nan")}

    def trunc_med(arr: np.ndarray) -> float:
        sub = arr if trunc is None else arr[arr < trunc]
        return float(np.median(sub)) if len(sub) > 0 else float("nan")

    med_obs = trunc_med(vt_data)
    # Bootstrap 16/84% percentiles of observed median
    n = len(vt_data)
    b_meds = np.empty(n_boot, dtype=float)
    for b in range(n_boot):
        draw = vt_data[rng.integers(0, n, size=n)]
        b_meds[b] = trunc_med(draw)
    med_lo, med_hi = np.nanpercentile(b_meds, [16.0, 84.0])

    # Build monotonic calibration curve med_template(gamma) on gamma in [0.65, 10.0]
    n_rep = max(20, min(60, 25000 // max(len(idx), 1)))
    ii = np.repeat(idx, n_rep)
    m = len(ii)
    e = draw_eccentricities(rng, C["s_kau"][ii], "thermal" if e_mode == "opik_thermal" else e_mode)
    beta_a = 1.0 if e_mode == "opik_thermal" else 1.6
    _, _, vt_unit = kepler_3d_projection(rng, e, beta_a=beta_a)
    vc_cat = C["vc"][ii]
    dm = C["dm"][ii]
    ang = rng.uniform(0.0, 2.0 * math.pi, m)
    nx = rng.standard_normal(m) * (KAPPA * dm * C["sig_mua"][ii] * pm_err_scale)
    ny = rng.standard_normal(m) * (KAPPA * dm * C["sig_mud"][ii] * pm_err_scale)

    # Include calibrated f_multi inner kicks
    is_tr = rng.random(m) < f_multi
    u_opt = rng.random(m)
    has_a = is_tr & ((u_opt < 0.40) | (u_opt >= 0.70))
    has_b = is_tr & (u_opt >= 0.40)
    m1_tr, vkx_a, vky_a, _ = simulate_inner_triple_kick(rng, C["MagG1"][ii], dm, C["s_kau"][ii], baseline_yr=baseline_yr)
    m2_tr, vkx_b, vky_b, _ = simulate_inner_triple_kick(rng, C["MagG2"][ii], dm, C["s_kau"][ii], baseline_yr=baseline_yr)
    m1_eff = np.where(has_a, m1_tr, C["M1"][ii])
    m2_eff = np.where(has_b, m2_tr, C["M2"][ii])
    mass_boost = np.sqrt((m1_eff + m2_eff) / (C["M1"][ii] + C["M2"][ii]))
    vkx = np.where(has_a, vkx_a, 0.0) - np.where(has_b, vkx_b, 0.0)
    vky = np.where(has_a, vky_a, 0.0) - np.where(has_b, vky_b, 0.0)
    is_dr4 = bool(C.get("is_dr4", np.array([0]))[0])
    vp_ceil = np.full(m, 5.0) if is_dr4 else (2.1 * (C["s_kau"][ii] ** -0.5) + 3.0 * C["sig_vp_iso"][ii] * pm_err_scale)

    gam_grid = np.concatenate([np.linspace(0.65, 2.0, 55), np.linspace(2.1, 10.0, 32)])
    med_grid = np.empty_like(gam_grid)
    for gi, gval in enumerate(gam_grid):
        vp_o = vc_cat * mass_boost * vt_unit * math.sqrt(gval)
        vpo = np.hypot(vp_o * np.cos(ang) + vkx + nx, vp_o * np.sin(ang) + vky + ny)
        vto = (vpo / vc_cat)[vpo <= vp_ceil]
        med_grid[gi] = trunc_med(vto)

    med_mono = np.maximum.accumulate(med_grid)
    gam_hat = float(np.interp(med_obs, med_mono, gam_grid))
    gam_lo = float(np.interp(med_lo, med_mono, gam_grid))
    gam_hi = float(np.interp(med_hi, med_mono, gam_grid))
    return {"gamma": gam_hat, "lo": gam_lo, "hi": gam_hi, "med_obs": med_obs}


# ============================================================================
# 5. Full Gaia DR3 Pipeline, Environmental Split & Synthetic DR4 Forecast
# ============================================================================

MODEL_KEYS = [
    "newton",
    "mond_efe",
    "qi_ml19_perstar",
    "qi_ml19_equal",
    "qi_rel_simple",
    "qi_calibrated_a1b",
    "qi_calibrated_a1",
    "qi_mc25_additive",
]

MODEL_LABELS = {
    "newton": "Newtonian gravity (γ = 1)",
    "mond_efe": "MOND + Galactic EFE (g_e = 1.8 a₀, plateau γ ≈ 1.38)",
    "qi_ml19_perstar": "QI authoritative: McCulloch & Lucio 2019 per-star (Θ = 8.8×10²⁶ m)",
    "qi_ml19_equal": "QI authoritative: McCulloch & Lucio 2019 Eq. 13 equal-mass",
    "qi_rel_simple": "QI editorial: relative-coordinate simple-μ (Θ = 8.8×10²⁶ m)",
    "qi_calibrated_a1b": "QI editorial: SPARC A1b-calibrated Θ ≈ 1.37×10²⁷ m",
    "qi_calibrated_a1": "QI editorial: SPARC A1-calibrated Θ ≈ 1.23×10²⁷ m",
    "qi_mc25_additive": "QI authoritative: McCulloch 2025 additive law (a = g_N + 2c²/Θ)",
}


def run_cut_analysis(
    C: dict[str, np.ndarray],
    cut_name: str,
    a1_scale: float | None,
    a1b_scale: float | None,
    seed: int = 20261128,
    detailed: bool = True,
) -> dict:
    """Run validation calibration, global test zone, and binned internal-acceleration QI test."""
    rng = np.random.default_rng(seed)
    mask = C["cuts"][cut_name]
    val_idx = np.where(mask & (C["s_kau"] >= 0.2) & (C["s_kau"] < 2.0))[0]
    test_idx = np.where(mask & (C["s_kau"] >= 2.0) & (C["s_kau"] < 30.0))[0]

    # Step 1: Calibrate f_multi on validation zone [0.2, 2.0) kau
    ens_val = simulate_ensemble(C, val_idx, rng, model="newton", e_mode="hwang_sep", n_rep=12)
    cal = fit_fmulti_validation(C["vt"][val_idx], ens_val)
    f_cal = cal["f_multi_best"]

    aq_map = {
        "qi_calibrated_a1": a1_scale or AQ_PUBLISHED,
        "qi_calibrated_a1b": a1b_scale or AQ_PUBLISHED,
    }

    # Step 2: Global test zone [2.0, 30.0) kau model comparison (E1, E2, E2-wide, E3)
    vt_test = C["vt"][test_idx]
    e2_test = estimate_gamma_from_template(vt_test, ens_val, f_cal, C, test_idx, rng, trunc=math.sqrt(2.0))
    e2w_test = estimate_gamma_from_template(vt_test, ens_val, f_cal, C, test_idx, rng, trunc=2.2)
    e1_test = estimate_gamma_from_template(vt_test, ens_val, f_cal, C, test_idx, rng, trunc=None)

    # Eccentricity-prior systematic band on test zone for E2
    e_band = {}
    for emode in ("hwang_sep", "thermal", "superthermal"):
        ens_e = simulate_ensemble(C, test_idx, rng, model="newton", e_mode=emode, n_rep=15)
        v_sim_n = mix_samples(ens_e, f_cal, rng)
        med_n = float(np.median(v_sim_n[v_sim_n < math.sqrt(2.0)]))
        med_d = float(np.median(vt_test[vt_test < math.sqrt(2.0)]))
        # First-order ratio squared check alongside full inversion
        e_band[emode] = round((med_d / med_n) ** 2, 4)

    models_test = {}
    for mk in MODEL_KEYS:
        ens_m = simulate_ensemble(
            C, test_idx, rng, model=mk, e_mode="hwang_sep", n_rep=18 if detailed else 10,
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

    out = {
        "cut_name": cut_name,
        "n_val": int(len(val_idx)),
        "n_test": int(len(test_idx)),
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

    # Step 3: Binned by internal Newtonian acceleration g_N across [0.2, 30.0) kau
    binned = []
    all_sel = mask & (C["s_kau"] >= 0.2) & (C["s_kau"] < 30.0)
    for lo, hi, label in GN_BINS:
        b_idx = np.where(all_sel & (C["log_gN"] >= lo) & (C["log_gN"] < hi))[0]
        if len(b_idx) < 10:
            continue
        v_obs = C["vt"][b_idx]
        gn_med = float(np.median(C["gN"][b_idx]))
        log_gn_med = float(math.log10(gn_med))
        s_med = float(np.median(C["s_kau"][b_idx]))
        m_med = float(np.median(C["mtot"][b_idx]))

        e2_b = estimate_gamma_from_template(v_obs, ens_val, f_cal, C, b_idx, rng, trunc=math.sqrt(2.0), n_boot=200)
        e2w_b = estimate_gamma_from_template(v_obs, ens_val, f_cal, C, b_idx, rng, trunc=2.2, n_boot=150)
        e1_b = estimate_gamma_from_template(v_obs, ens_val, f_cal, C, b_idx, rng, trunc=None, n_boot=150)

        # Eccentricity & separation-prior systematic bracket per bin (thermal+Öpik, Hwang+a^-1.6, superthermal+a^-1.6)
        e2_th = estimate_gamma_from_template(v_obs, ens_val, f_cal, C, b_idx, rng, trunc=math.sqrt(2.0), n_boot=40, e_mode="opik_thermal")
        e2_st = estimate_gamma_from_template(v_obs, ens_val, f_cal, C, b_idx, rng, trunc=math.sqrt(2.0), n_boot=40, e_mode="superthermal")
        g_th, g_st = e2_th["gamma"], e2_st["gamma"]

        # Theoretical & forward-template predictions in this bin
        r_med_m = s_med * 1e3 * AU_M
        m1_med = np.array([0.55 * m_med])
        m2_med = np.array([0.45 * m_med])
        r_arr = np.array([r_med_m])

        bin_models = {}
        n_rep_bin = max(25, min(80, 15000 // len(b_idx)))
        for mk in ("newton", "mond_efe", "qi_ml19_perstar", "qi_rel_simple", "qi_calibrated_a1b", "qi_mc25_additive"):
            ens_bm = simulate_ensemble(C, b_idx, rng, model=mk, e_mode="hwang_sep", n_rep=n_rep_bin, aq_override=aq_map.get(mk))
            ll_bm = e3_log_likelihood(v_obs, ens_bm, f_cal)
            vmx = mix_samples(ens_bm, f_cal, rng)
            gam_th = float(gamma_boost(mk, r_arr, m1_med, m2_med, aq_override=aq_map.get(mk))[0])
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

    # Step 4: Direct low-g_N vtilde peak-shift distribution (g_N < 10^-10.0 m/s^2, testing Banik et al. 2024 PS19 argument)
    low_idx = np.where(all_sel & (C["log_gN"] < -10.0))[0]
    v_low = C["vt"][low_idx]
    h_obs_low, _ = np.histogram(v_low[(v_low >= 0.0) & (v_low < 2.5)], bins=HIST_EDGES)
    low_hist = {
        "n_pairs": int(len(low_idx)),
        "edges": HIST_EDGES.tolist(),
        "obs_counts": h_obs_low.tolist(),
        "obs_density": (h_obs_low / max(len(low_idx) * 0.10, 1e-9)).tolist(),
        "models": {},
    }
    for mk in ("newton", "mond_efe", "qi_ml19_perstar", "qi_calibrated_a1b", "qi_mc25_additive"):
        ens_l = simulate_ensemble(C, low_idx, rng, model=mk, e_mode="hwang_sep", n_rep=60, aq_override=aq_map.get(mk))
        vmx = mix_samples(ens_l, f_cal, rng)
        p_l = hist_probs(vmx)
        ll_l = e3_log_likelihood(v_low, ens_l, f_cal)
        low_hist["models"][mk] = {
            "density": (p_l / 0.10).tolist(),
            "peak_bin_center": float(0.5 * (HIST_EDGES[int(np.argmax(p_l))] + HIST_EDGES[int(np.argmax(p_l)) + 1])),
            "median_all_surviving": float(np.median(vmx)),
            "elbadry_survival_bin": ens_l["surv_bin"],
            "nll_fixed_f": ll_l["nll_fixed_f"],
            "nll_profiled_f": ll_l["nll_profiled_f"],
        }
    nll_low_0 = low_hist["models"]["newton"]["nll_fixed_f"]
    for mk in low_hist["models"]:
        low_hist["models"][mk]["dnll_vs_newton"] = low_hist["models"][mk]["nll_fixed_f"] - nll_low_0
    out["low_gN_vtilde_distribution"] = low_hist

    # Step 5: Environmental / Galactic External-Field Split (A4 / A8 check on low-g_N pairs: log_gN < -9.5)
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
        e2_s = estimate_gamma_from_template(C["vt"][s_idx], ens_val, f_cal, C, s_idx, rng, trunc=math.sqrt(2.0), n_boot=150)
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
) -> dict:
    """Synthetic injection-recovery & Gaia DR4 (66-month, 2 Dec 2026) power forecast.

    Verifies that our pipeline cleanly recovers Newton, MOND+EFE, and rising QI when injected,
    and forecasts Gaia DR4 per-bin statistical errors (pm_err * (34/66)^1.5 = 0.369, 3.5x clean sample,
    66-month baseline + NSS astrometric vetting reducing residual f_multi from ~0.18 to ~0.07).
    """
    rng = np.random.default_rng(seed)
    C = {**C, "is_dr4": np.array([1])}  # Match frozen DR4 query's < 5.0 km/s velocity ceiling
    mask = C["cuts"]["primary_rv_banik"]
    test_idx = np.where(mask & (C["s_kau"] >= 2.0) & (C["s_kau"] < 30.0))[0]
    deep_idx = np.where(mask & (C["s_kau"] >= 2.0) & (C["s_kau"] < 30.0) & (C["log_gN"] < -10.0))[0]
    val_idx = np.where(mask & (C["s_kau"] >= 0.2) & (C["s_kau"] < 2.0))[0]

    pm_scale_dr4 = (34.0 / 66.0) ** 1.5  # 0.3694 (t^{-3/2} proper-motion scaling from 34 to 66 months)
    f_true_dr4 = 0.07
    n_mult_dr4 = 3  # Conservative 3x clean sample expansion (d < 300 pc, G < 18, improved sigma_vtilde)

    ens_val_dr4 = simulate_ensemble(C, val_idx, rng, model="newton", n_rep=6, baseline_yr=5.5, pm_err_scale=pm_scale_dr4)

    truths = [
        ("newton", None),
        ("mond_efe", None),
        ("qi_ml19_perstar", None),
        ("qi_calibrated_a1b", a1b_scale or AQ_PUBLISHED),
    ]
    recovery = {}
    for mk, aq_ov in truths:
        # Synthesize one DR4-sized mock realization (3x deep sample)
        ens_mock_deep = simulate_ensemble(
            C, np.repeat(deep_idx, n_mult_dr4), rng, model=mk, n_rep=1,
            aq_override=aq_ov, baseline_yr=5.5, pm_err_scale=pm_scale_dr4,
        )
        vt_mock = mix_samples(ens_mock_deep, f_true_dr4, rng)
        # Recover effective gamma with E2_trunc_sqrt2 and E2_wide_trunc_2p2 using matched DR4 noise/baseline templates
        e2_rec = estimate_gamma_from_template(
            vt_mock, ens_val_dr4, f_true_dr4, C, deep_idx, rng, trunc=math.sqrt(2.0), n_boot=120,
            baseline_yr=5.5, pm_err_scale=pm_scale_dr4,
        )
        e2w_rec = estimate_gamma_from_template(
            vt_mock, ens_val_dr4, f_true_dr4, C, deep_idx, rng, trunc=2.2, n_boot=120,
            baseline_yr=5.5, pm_err_scale=pm_scale_dr4,
        )
        # Also evaluate E3 delta-NLL between hypotheses on this synthetic DR4 deep sample
        nlls = {}
        for cand, cand_aq in truths:
            ens_c = simulate_ensemble(
                C, deep_idx, rng, model=cand, n_rep=40, aq_override=cand_aq,
                baseline_yr=5.5, pm_err_scale=pm_scale_dr4,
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

    # Per-bin DR4 precision curve under Newton, MOND+EFE, and QI ML19 truths
    dr4_bins = []
    all_sel = mask & (C["s_kau"] >= 0.2) & (C["s_kau"] < 30.0)
    for lo, hi, label in GN_BINS:
        b_idx = np.where(all_sel & (C["log_gN"] >= lo) & (C["log_gN"] < hi))[0]
        if len(b_idx) < 10:
            continue
        b_rep = np.repeat(b_idx, n_mult_dr4)
        row_b = {"log_gN_med": float(np.median(C["log_gN"][b_idx])), "n_dr4_est": int(len(b_rep)), "label": label}
        for mk, aq_ov in [("newton", None), ("mond_efe", None), ("qi_ml19_perstar", None)]:
            ens_b = simulate_ensemble(
                C, b_rep, rng, model=mk, n_rep=1, aq_override=aq_ov,
                baseline_yr=5.5, pm_err_scale=pm_scale_dr4,
            )
            v_m = mix_samples(ens_b, f_true_dr4, rng)
            rec = estimate_gamma_from_template(
                v_m, ens_val_dr4, f_true_dr4, C, b_idx, rng, trunc=2.2, n_boot=100,
                baseline_yr=5.5, pm_err_scale=pm_scale_dr4,
            )
            row_b[mk] = {"gamma": rec["gamma"], "lo": rec["lo"], "hi": rec["hi"]}
        dr4_bins.append(row_b)

    return {
        "dr4_release_date": "2026-12-02",
        "baseline_months": 66,
        "pm_error_factor_vs_dr3": round(pm_scale_dr4, 4),
        "sample_multiplier_assumed": n_mult_dr4,
        "residual_f_multi_assumed": f_true_dr4,
        "deep_zone_injection_recovery": recovery,
        "dr4_binned_forecast": dr4_bins,
    }


# ============================================================================
# 6. Frozen Gaia DR4 ADQL Query & SVG / Markdown Output Generators
# ============================================================================

DR4_ADQL_QUERY = """-- Frozen Gaia DR4 ADQL Query for A8: Quantized Inertia Wide-Binary Internal-Acceleration Test
-- Target release: ESA Gaia DR4 (2026-12-02, 66-month baseline + NSS & epoch-astrometry flags)
-- UNVERIFIED PRE-RELEASE SCHEMA NOTE: Table/column names (gaiadr4.gaia_source, non_single_star,
-- ipd_frac_multi_peak) assume DR3-like naming and must be verified against the live DR4 schema on 2026-12-02.
--
-- CRITICAL QI-SPECIFIC DESIGN RULE:
-- Standard El-Badry (2021) wide-binary queries impose a Newtonian bound-velocity ceiling
-- Delta_v_perp <= 2.1 km/s * (s / kau)^(-1/2) + 3*sigma. Because Quantized Inertia has NO
-- external field effect, true QI binaries at s = 10-30 kau (g_N < 10^-10.3 m/s^2) have
-- gamma_QI ~ 2.5-10 (velocities 1.6-3.2x Newtonian!). A strict Newtonian ceiling clips the
-- upper tail of a QI signal. Below we use a flat < 5.0 km/s relative transverse velocity ceiling
-- (well above both Newtonian escape and no-EFE QI's ~0.5-1.5 km/s asymptotic regime), require
-- empirical post-download R_chance < 0.01 (wide_binaries_qi.py --dr4-csv refuses to run if
-- R_chance is left at the 0.0 placeholder), and apply the identical 5.0 km/s ceiling to the
-- forward 3D templates in --dr4-csv mode.

SELECT
    s1.source_id AS source_id1,
    s2.source_id AS source_id2,
    0.0 AS R_chance, -- placeholder: MUST compute empirical R_chance post-download before --dr4-csv!
    (DISTANCE(POINT('ICRS', s1.ra, s1.dec), POINT('ICRS', s2.ra, s2.dec)) * 3600.0)
        * (1000.0 / (0.5 * (s1.parallax + s2.parallax))) / 1000.0 AS s_kau,
    1000.0 / s1.parallax AS d1_pc,
    (1000.0 * s1.parallax_error) / (s1.parallax * s1.parallax) AS d1_err_pc,
    1000.0 / s2.parallax AS d2_pc,
    (1000.0 * s2.parallax_error) / (s2.parallax * s2.parallax) AS d2_err_pc,
    s1.phot_g_mean_mag + 5.0 * LOG10(s1.parallax / 100.0) AS abs_g1,
    s2.phot_g_mean_mag + 5.0 * LOG10(s2.parallax / 100.0) AS abs_g2,
    s1.pmra AS pmra1, s1.pmra_error AS pmra1_error,
    s1.pmdec AS pmdec1, s1.pmdec_error AS pmdec1_error,
    s2.pmra AS pmra2, s2.pmra_error AS pmra2_error,
    s2.pmdec AS pmdec2, s2.pmdec_error AS pmdec2_error,
    COALESCE(s1.radial_velocity, -10000.0) AS radial_velocity1,
    COALESCE(s1.radial_velocity_error, 99.0) AS radial_velocity1_error,
    COALESCE(s2.radial_velocity, -20000.0) AS radial_velocity2,
    COALESCE(s2.radial_velocity_error, 99.0) AS radial_velocity2_error,
    s1.ruwe AS ruwe1, s2.ruwe AS ruwe2,
    s1.bp_rp AS bp_rp1, s2.bp_rp AS bp_rp2,
    s1.ra AS ra1, s1.dec AS dec1,
    s2.ra AS ra2, s2.dec AS dec2,
    COALESCE(s1.ipd_frac_multi_peak, 0) AS ipd_frac_multi_peak1,
    COALESCE(s2.ipd_frac_multi_peak, 0) AS ipd_frac_multi_peak2,
    COALESCE(s1.non_single_star, 0) AS non_single_star1,
    COALESCE(s2.non_single_star, 0) AS non_single_star2
FROM gaiadr4.gaia_source AS s1
JOIN gaiadr4.gaia_source AS s2
    ON 1 = CONTAINS(
        POINT('ICRS', s1.ra, s1.dec),
        CIRCLE('ICRS', s2.ra, s2.dec, (50000.0 * s1.parallax / 1000.0) / 3600.0)
    )
WHERE s1.source_id < s2.source_id
  AND s1.parallax > 3.333            -- d < 300 pc
  AND s2.parallax > 3.333
  AND s1.parallax_over_error > 100.0 -- < 1% parallax uncertainty
  AND s2.parallax_over_error > 100.0
  AND ABS(s1.b) > 15.0               -- avoid crowded Galactic plane
  AND s1.phot_g_mean_mag < 18.0
  AND s2.phot_g_mean_mag < 18.0
  AND s1.ruwe < 1.25                 -- 66-month single-star astrometric quality
  AND s2.ruwe < 1.25
  AND ABS(1000.0 / s1.parallax - 1000.0 / s2.parallax)
      < 3.0 * SQRT(POWER(1000.0 * s1.parallax_error / (s1.parallax * s1.parallax), 2)
                 + POWER(1000.0 * s2.parallax_error / (s2.parallax * s2.parallax), 2)
                 + 0.04)
  -- QI-safe flat relative transverse velocity ceiling (< 5.0 km/s)
  AND 4.74047e-3 * (1000.0 / s1.parallax)
      * SQRT(POWER(s1.pmra - s2.pmra, 2) + POWER(s1.pmdec - s2.pmdec, 2)) < 5.0;
"""

STYLE = """<style>
svg { --surface:#fcfcfb; --ink:#0b0b0b; --ink2:#52514e; --grid:#e4e3df; --pt:#8f8d86;
      --s1:#2a78d6; --s2:#eb6834; --s3:#1baf7a; --s4:#eda100; --s5:#e87ba4; --s6:#008300; --s7:#6250d6; }
@media (prefers-color-scheme: dark) {
  svg { --surface:#1a1a19; --ink:#f0efec; --ink2:#c3c2b7; --grid:#33322f; --pt:#77756f;
        --s1:#3987e5; --s2:#d95926; --s3:#199e70; --s4:#c98500; --s5:#d55181; --s6:#008300; --s7:#9085e9; } }
text { font-family: -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif; fill: var(--ink2); font-size: 12px; }
.t { fill: var(--ink); font-size: 14px; font-weight: 600; }
.sub { fill: var(--ink2); font-size: 11px; }
.ax { stroke: var(--ink2); stroke-width: 1; }
.gr { stroke: var(--grid); stroke-width: 1; }
.ln { fill: none; stroke-width: 2.2; stroke-linejoin: round; }
</style>"""


def write_fig1_gamma_vs_gn(res: dict, a1b_aq: float | None, path: Path) -> None:
    """SVG Fig 1: Effective gravity boost gamma(g_N) across internal-acceleration bins on Gaia DR3."""
    w, h, ml, mr, mt, mb = 780, 510, 68, 24, 52, 54
    xr, yr = (-7.0, -11.4), (0.6, 3.8)  # x decreases left->right (high g_N on left, deep low-g_N on right!)
    X = lambda v: ml + (v - xr[0]) / (xr[1] - xr[0]) * (w - mr - ml)
    Y = lambda v: h - mb - (min(max(v, yr[0]), yr[1]) - yr[0]) / (yr[1] - yr[0]) * (h - mb - mt)

    el = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">',
        "<title>Gaia DR3 wide-binary effective gravity boost vs internal Newtonian acceleration</title>",
        STYLE,
        f'<rect width="{w}" height="{h}" fill="var(--surface)"/>',
        f'<text class="t" x="{ml}" y="24">Gaia DR3 wide binaries: effective boost γ = G_eff / G_N vs internal acceleration</text>',
        f'<text class="sub" x="{ml}" y="41">High-acceleration calibration on left → deep low-acceleration regime on right (where QI rises without an EFE)</text>',
        f'<text x="{(ml + w - mr) / 2}" y="{h - 12}" text-anchor="middle">log₁₀(g_N / m s⁻²)   [internal Newtonian acceleration]</text>',
        f'<text transform="translate(18,{(mt + h - mb) / 2}) rotate(-90)" text-anchor="middle">effective boost γ = G_eff / G_N</text>',
    ]
    for xv in (-7.5, -8.0, -8.5, -9.0, -9.5, -10.0, -10.5, -11.0):
        el.append(f'<line class="gr" x1="{X(xv):.1f}" x2="{X(xv):.1f}" y1="{mt}" y2="{h - mb}"/>'
                  f'<text x="{X(xv):.1f}" y="{h - mb + 17}" text-anchor="middle">{xv:g}</text>')
    for yv in (1.0, 1.5, 2.0, 2.5, 3.0, 3.5):
        el.append(f'<line class="gr" x1="{ml}" x2="{w - mr}" y1="{Y(yv):.1f}" y2="{Y(yv):.1f}"/>'
                  f'<text x="{ml - 7}" y="{Y(yv) + 4:.1f}" text-anchor="end">{yv:.1f}</text>')

    # Vertical marker at MOND a0 = 1.2e-10 (-9.92) and QI a_Q = 2.04e-10 (-9.69)
    x_aq = math.log10(AQ_PUBLISHED)
    el.append(f'<line x1="{X(x_aq):.1f}" x2="{X(x_aq):.1f}" y1="{mt}" y2="{h - mb}" stroke="var(--pt)" stroke-dasharray="3 3"/>'
              f'<text class="sub" x="{X(x_aq) + 4:.1f}" y="{mt + 14}">2c²/Θ₀</text>')

    # Smooth theoretical curves evaluated for typical unequal binary (0.60 + 0.40 Msun)
    lg_grid = np.linspace(xr[0], xr[1], 140)
    gn_grid = 10.0 ** lg_grid
    r_grid = np.sqrt(G_SI * M_SUN * 1.0 / gn_grid)
    m1_g = np.full_like(r_grid, 0.60)
    m2_g = np.full_like(r_grid, 0.40)

    def add_curve(ys: np.ndarray, col: str, dash: str | None, tip: str) -> None:
        pts = [(X(lx), Y(yv)) for lx, yv in zip(lg_grid, ys) if yv <= yr[1] + 0.15]
        d = " ".join(f"{'M' if i == 0 else 'L'}{px:.1f},{py:.1f}" for i, (px, py) in enumerate(pts))
        da = f' stroke-dasharray="{dash}"' if dash else ""
        el.append(f'<path class="ln" d="{d}" stroke="{col}"{da}><title>{tip}</title></path>')

    add_curve(np.ones_like(lg_grid), "var(--ink2)", "2 3", "Newtonian gravity (γ = 1)")
    add_curve(gamma_boost("mond_efe", r_grid, m1_g, m2_g), "var(--s3)", "7 4", "MOND + Galactic EFE (g_e = 1.8 a₀)")
    add_curve(gamma_boost("qi_ml19_perstar", r_grid, m1_g, m2_g), "var(--s2)", None, "Authoritative QI: McCulloch & Lucio 2019 (Θ₀ = 8.8×10²⁶ m)")
    if a1b_aq:
        add_curve(gamma_boost("qi_calibrated_a1b", r_grid, m1_g, m2_g, aq_override=a1b_aq), "var(--s7)", "5 3", "Editorial QI: SPARC A1b-calibrated Θ ≈ 1.37×10²⁷ m")

    # Plot binned Gaia DR3 points: Primary E2 (circles + eccentricity band) and Chae-cut E1 (open diamonds)
    bins_prim = res["cuts"]["primary_rv_banik"]["binned_acceleration"]
    bins_chae = res["cuts"]["chae_vp50"]["binned_acceleration"]

    for b in bins_prim:
        xv = b["log_gN_med"]
        s_lo, s_hi = b["E2_sys_band"]
        el.append(f'<rect x="{X(xv) - 6:.1f}" y="{Y(s_hi):.1f}" width="12" height="{max(Y(s_lo) - Y(s_hi), 2.0):.1f}" fill="var(--s1)" opacity="0.22"/>')

    for b in bins_chae:
        xv = b["log_gN_med"] + 0.045
        e1 = b["E1_full_median"]
        el.append(
            f'<line x1="{X(xv):.1f}" x2="{X(xv):.1f}" y1="{Y(e1["lo"]):.1f}" y2="{Y(e1["hi"]):.1f}" stroke="var(--s4)" stroke-width="1.6"/>'
            f'<polygon points="{X(xv):.1f},{Y(e1["gamma"])-4.5:.1f} {X(xv)+4.5:.1f},{Y(e1["gamma"]):.1f} {X(xv):.1f},{Y(e1["gamma"])+4.5:.1f} {X(xv)-4.5:.1f},{Y(e1["gamma"]):.1f}" '
            f'fill="var(--surface)" stroke="var(--s4)" stroke-width="1.8"><title>Chae-like σ_vp&lt;50 m/s + E1 full median (n={b["n"]}): γ={e1["gamma"]:.3f}</title></polygon>'
        )

    for b in bins_prim:
        xv = b["log_gN_med"]
        e2 = b["E2_trunc_sqrt2"]
        el.append(
            f'<line x1="{X(xv):.1f}" x2="{X(xv):.1f}" y1="{Y(e2["lo"]):.1f}" y2="{Y(e2["hi"]):.1f}" stroke="var(--s1)" stroke-width="2.2"/>'
            f'<circle cx="{X(xv):.1f}" cy="{Y(e2["gamma"]):.1f}" r="4.8" fill="var(--s1)" stroke="var(--surface)" stroke-width="1.6">'
            f'<title>{b["label"]} (n={b["n"]}): E2 γ={e2["gamma"]:.3f} [{e2["lo"]:.3f}, {e2["hi"]:.3f}]</title></circle>'
        )

    legend = [
        ("QI published: McCulloch & Lucio 2019 (no EFE)", "var(--s2)", None, "line"),
        ("QI editorial: SPARC A1b-calibrated Θ", "var(--s7)", "5 3", "line"),
        ("MOND + Galactic EFE (g_e = 1.8 a₀)", "var(--s3)", "7 4", "line"),
        ("Newtonian gravity (γ = 1)", "var(--ink2)", "2 3", "line"),
        ("Gaia DR3 E2 (ṽ < √2, primary + f(e) band)", "var(--s1)", None, "dot"),
        ("Gaia DR3 E1 full median (Chae σ_vp < 50 m/s)", "var(--s4)", None, "dia"),
    ]
    el.append(f'<rect x="{ml + 10}" y="{mt + 8}" width="315" height="{14 + 19 * len(legend)}" fill="var(--surface)" opacity="0.88" stroke="var(--grid)"/>')
    for i, (lab, col, da, kind) in enumerate(legend):
        ly = mt + 23 + 19 * i
        if kind == "line":
            dd = f' stroke-dasharray="{da}"' if da else ""
            el.append(f'<line x1="{ml + 18}" x2="{ml + 44}" y1="{ly}" y2="{ly}" stroke="{col}" stroke-width="2.2"{dd}/>')
        elif kind == "dot":
            el.append(f'<rect x="{ml + 23}" y="{ly - 5}" width="16" height="10" fill="{col}" opacity="0.22"/>'
                      f'<circle cx="{ml + 31}" cy="{ly}" r="4.2" fill="{col}"/>')
        else:
            el.append(f'<polygon points="{ml+31},{ly-4.5} {ml+35.5},{ly} {ml+31},{ly+4.5} {ml+26.5},{ly}" fill="var(--surface)" stroke="{col}" stroke-width="1.8"/>')
        el.append(f'<text x="{ml + 52}" y="{ly + 4}">{lab}</text>')

    path.write_text("\n".join(el + ["</svg>"]) + "\n")


def write_fig2_vtilde_hist(res: dict, path: Path) -> None:
    """SVG Fig 2: Observed vs predicted vtilde distribution at g_N < 10^-10 m/s^2 (direct peak-shift test)."""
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
        f'<rect width="{w}" height="{h}" fill="var(--surface)"/>',
        f'<text class="t" x="{ml}" y="24">Direct ṽ peak-shift test at low internal acceleration (g_N &lt; 10⁻¹⁰ m s⁻², N = {n_pairs})</text>',
        f'<text class="sub" x="{ml}" y="41">Forward 3D models include calibrated hierarchical triples and identical upstream El-Badry Δv selection</text>',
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
    el.append(f'<line x1="{X(x_rt2):.1f}" x2="{X(x_rt2):.1f}" y1="{mt}" y2="{h - mb}" stroke="var(--pt)" stroke-dasharray="3 3"/>'
              f'<text class="sub" x="{X(x_rt2) + 4:.1f}" y="{mt + 14}">ṽ = √2 (Newtonian bound ceiling)</text>')

    # Observed histogram bars + Poisson error bars
    for i, (xl, xr_b, dval, derr) in enumerate(zip(edges[:-1], edges[1:], obs_d, obs_err)):
        bx, bw = X(xl) + 1.0, max(X(xr_b) - X(xl) - 2.0, 2.0)
        el.append(f'<rect x="{bx:.1f}" y="{Y(dval):.1f}" width="{bw:.1f}" height="{max(Y(0) - Y(dval), 0.0):.1f}" fill="var(--s1)" opacity="0.20"/>')
        cx = X(centers[i])
        el.append(f'<line x1="{cx:.1f}" x2="{cx:.1f}" y1="{Y(max(dval - derr, 0)):.1f}" y2="{Y(dval + derr):.1f}" stroke="var(--ink)" stroke-width="1.5"/>'
                  f'<circle cx="{cx:.1f}" cy="{Y(dval):.1f}" r="3.2" fill="var(--ink)"/>')

    curves = [
        ("newton", "Newton + calibrated triples", "var(--ink2)", "2 3"),
        ("mond_efe", "MOND + Galactic EFE", "var(--s3)", "7 4"),
        ("qi_ml19_perstar", "QI published (McCulloch & Lucio 2019)", "var(--s2)", None),
        ("qi_calibrated_a1b", "QI SPARC A1b-calibrated Θ", "var(--s7)", "5 3"),
    ]
    for mk, lab, col, da in curves:
        dens = dist["models"][mk]["density"]
        dnll = dist["models"][mk]["dnll_vs_newton"]
        d = " ".join(f"{'M' if i == 0 else 'L'}{X(c):.1f},{Y(v):.1f}" for i, (c, v) in enumerate(zip(centers, dens)))
        dd = f' stroke-dasharray="{da}"' if da else ""
        el.append(f'<path class="ln" d="{d}" stroke="{col}"{dd}><title>{lab} (Δ(-ln L) vs Newton = {dnll:+.1f})</title></path>')

    lx = w - mr - 300
    el.append(f'<rect x="{lx}" y="{mt + 24}" width="292" height="114" fill="var(--surface)" opacity="0.90" stroke="var(--grid)"/>')
    el.append(f'<circle cx="{lx + 20}" cy="{mt + 40}" r="3.5" fill="var(--ink)"/><text x="{lx + 36}" y="{mt + 44}">Gaia DR3 observed (g_N &lt; 10⁻¹⁰ m s⁻²)</text>')
    for i, (mk, lab, col, da) in enumerate(curves):
        ly = mt + 60 + 19 * i
        dd = f' stroke-dasharray="{da}"' if da else ""
        dnll = dist["models"][mk]["dnll_vs_newton"]
        el.append(f'<line x1="{lx + 10}" x2="{lx + 30}" y1="{ly}" y2="{ly}" stroke="{col}" stroke-width="2.2"{dd}/>'
                  f'<text x="{lx + 36}" y="{ly + 4}">{lab} (Δ = {dnll:+.0f})</text>')

    path.write_text("\n".join(el + ["</svg>"]) + "\n")


def write_fig3_ml19_and_dr4(res: dict, path: Path) -> None:
    """SVG Fig 3: Left = McCulloch & Lucio (2019) DR2 reproduction & 1D projection check; Right = Gaia DR4 forecast."""
    w, h = 820, 440
    el = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">',
        "<title>Left: McCulloch &amp; Lucio (2019) Gaia DR2 reproduction; Right: Gaia DR4 66-month forecast</title>",
        STYLE,
        f'<rect width="{w}" height="{h}" fill="var(--surface)"/>',
    ]

    # --- Left Panel: McCulloch & Lucio (2019) Fig. 1 reproduction ---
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

    for ys, col, da in [(vn_3d, "var(--ink2)", "2 3"), (vm_3d, "var(--s3)", "7 4"), (vq_3d, "var(--s2)", None), (vq_1d, "var(--s7)", "5 3")]:
        pts = [(X1(lx), Y1(yv)) for lx, yv in zip(lr, ys) if yv <= yr1[1]]
        d = " ".join(f"{'M' if i == 0 else 'L'}{px:.1f},{py:.1f}" for i, (px, py) in enumerate(pts))
        dd = f' stroke-dasharray="{da}"' if da else ""
        el.append(f'<path class="ln" d="{d}" stroke="{col}"{dd}/>')

    for b in HERNANDEZ_2019_BINS:
        lx = math.log10(b["r_med_pc"])
        el.append(f'<circle cx="{X1(lx):.1f}" cy="{Y1(b["rms_ra_kms"]):.1f}" r="4.0" fill="var(--s1)"/>'
                  f'<polygon points="{X1(lx):.1f},{Y1(b["rms_dec_kms"])-4.2:.1f} {X1(lx)+4.2:.1f},{Y1(b["rms_dec_kms"])+3.5:.1f} {X1(lx)-4.2:.1f},{Y1(b["rms_dec_kms"])+3.5:.1f}" fill="var(--s4)"/>')

    for i, (lab, col, da) in enumerate([
        ("ML19 QI 3D circular (Eq. 13)", "var(--s2)", None),
        ("Editorial: QI 1D RMS (Eq. 13 ÷ √3)", "var(--s7)", "5 3"),
        ("ML19 MOND+EFE (Eq. 9) / Newton", "var(--s3)", "7 4"),
    ]):
        ly = mt + 15 + 17 * i
        dd = f' stroke-dasharray="{da}"' if da else ""
        el.append(f'<line x1="{ml1 + 8}" x2="{ml1 + 28}" y1="{ly}" y2="{ly}" stroke="{col}" stroke-width="2"{dd}/>'
                  f'<text class="sub" x="{ml1 + 33}" y="{ly + 4}">{lab}</text>')

    # --- Right Panel: Gaia DR4 (2 Dec 2026) Injection-Recovery Forecast ---
    ml2, mr2 = 468, 22
    xr2, yr2 = (-7.0, -11.4), (0.7, 3.6)
    X2 = lambda v: ml2 + (v - xr2[0]) / (xr2[1] - xr2[0]) * (w - mr2 - ml2)
    Y2 = lambda v: h - mb - (min(max(v, yr2[0]), yr2[1]) - yr2[0]) / (yr2[1] - yr2[0]) * (h - mb - mt)

    el += [
        f'<text class="t" x="{ml2}" y="24">(b) Gaia DR4 (66-mo, 2 Dec 2026) power forecast</text>',
        f'<text class="sub" x="{ml2}" y="40">Recovered γ_E2w when Newton, MOND+EFE, or QI is injected</text>',
        f'<text x="{(ml2 + w - mr2) / 2}" y="{h - 12}" text-anchor="middle">log₁₀(g_N / m s⁻²)</text>',
        f'<text transform="translate(432,{(mt + h - mb) / 2}) rotate(-90)" text-anchor="middle">recovered γ (DR4 mock)</text>',
    ]
    for xv in (-7.5, -8.5, -9.5, -10.5):
        el.append(f'<line class="gr" x1="{X2(xv):.1f}" x2="{X2(xv):.1f}" y1="{mt}" y2="{h - mb}"/>'
                  f'<text x="{X2(xv):.1f}" y="{h - mb + 17}" text-anchor="middle">{xv:g}</text>')
    for yv in (1.0, 1.5, 2.0, 2.5, 3.0, 3.5):
        el.append(f'<line class="gr" x1="{ml2}" x2="{w - mr2}" y1="{Y2(yv):.1f}" y2="{Y2(yv):.1f}"/>'
                  f'<text x="{ml2 - 6}" y="{Y2(yv) + 4:.1f}" text-anchor="end">{yv:.1f}</text>')

    dr4_bins = res["dr4_forecast"]["dr4_binned_forecast"]
    for mk, col, lab in [
        ("qi_ml19_perstar", "var(--s2)", "Injected QI (ML19)"),
        ("mond_efe", "var(--s3)", "Injected MOND+EFE"),
        ("newton", "var(--ink2)", "Injected Newton"),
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

    for i, (lab, col) in enumerate([("Injected QI (ML19)", "var(--s2)"), ("Injected MOND+EFE", "var(--s3)"), ("Injected Newton", "var(--ink2)")]):
        ly = mt + 15 + 17 * i
        el.append(f'<circle cx="{ml2 + 16}" cy="{ly}" r="3.8" fill="{col}"/><text class="sub" x="{ml2 + 26}" y="{ly + 4}">{lab}</text>')

    path.write_text("\n".join(el + ["</svg>"]) + "\n")


def build_summary_markdown(res: dict) -> str:
    """Render reproducible summary.md from computed results dict."""
    p = res["cuts"]["primary_rv_banik"]
    cal = p["validation_calibration"]
    L = [
        "# A8 results (generated by wide_binaries_qi.py; do not edit)",
        "",
        "Editorial analysis. Tests Mike McCulloch's published wide-binary equations first "
        "(`McCulloch & Lucio 2019`, `McCulloch 2024`, `McCulloch 2025`), separating editorial completions "
        "and SPARC-calibrated `Θ` variants. Likelihood differences `Δ(−ln L)` and bootstrap intervals are "
        "conditional on the modelled eccentricity distribution, single-family hierarchical-triple model, "
        "photometric mass-luminosity relation, and quality cuts; they are not calibrated exclusion significances.",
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
        "## 2. Gaia DR3 Validation Gate & Sample-Cut Sensitivity (`2–30 kau` test zone)",
        "",
        "| Sample variant | N_val (`0.2–2 kau`) | N_test (`2–30 kau`) | Calibrated `f_multi` | Gate D1 offset | E2 `γ` (`ṽ < √2`) | E2w `γ` (`ṽ < 2.2`) | E1 `γ` (full med) | `Δ(−ln L)` MOND+EFE | `Δ(−ln L)` QI (ML19) | `Δ(−ln L)` QI (A1b) |",
        "|---|---:|---:|---:|---:|---|---|---|---|---:|---:|",
    ]
    for cname in ("primary_rv_banik", "banik_all", "chae_vp50", "strict_130pc"):
        c = res["cuts"][cname]
        vc = c["validation_calibration"]
        te = c["test_zone_estimators"]
        tm = c["test_zone_models"]
        e2, e2w, e1 = te["E2_trunc_sqrt2"], te["E2_wide_trunc_2p2"], te["E1_full_median"]
        L.append(
            f"| `{cname}` | {c['n_val']} | {c['n_test']} | {vc['f_multi_best']:.3f} | {vc['rel_offset_trunc_sqrt2']*100:+.2f}% | "
            f"{e2['gamma']:.3f} ({e2['lo']:.3f}–{e2['hi']:.3f}) | {e2w['gamma']:.3f} ({e2w['lo']:.3f}–{e2w['hi']:.3f}) | "
            f"{e1['gamma']:.3f} ({e1['lo']:.3f}–{e1['hi']:.3f}) | "
            f"{tm['mond_efe']['dnll_vs_newton_fixed_f']:+.1f} | {tm['qi_ml19_perstar']['dnll_vs_newton_fixed_f']:+.1f} | "
            f"{tm['qi_calibrated_a1b']['dnll_vs_newton_fixed_f']:+.1f} |"
        )

    L += [
        "",
        "## 3. Primary Binned Internal-Acceleration Test (`primary_rv_banik`)",
        "",
        f"Validation zone (`0.2–2.0 kau`, `N = {p['n_val']}`): calibrated `f_multi = {cal['f_multi_best']:.3f}`, "
        f"observed truncated median `{cal['med_obs_trunc_sqrt2']:.4f}` vs template `{cal['med_sim_trunc_sqrt2']:.4f}` "
        f"(`{cal['rel_offset_trunc_sqrt2']*100:+.2f}%`, Gate D1 `< 2%` pass: `{cal['gate_d1_pass_lt_2pct']}`).",
        "",
        "| Bin (`log₁₀ g_N`) | N | `s̃` (kau) | E2 `γ` (`ṽ < √2`) | `f(e)` band | E2w `γ` (`ṽ < 2.2`) | E1 `γ` (full) | Pred `γ` MOND+EFE | Pred `γ` QI (ML19) | `Δ(−ln L)` MOND+EFE | `Δ(−ln L)` QI (ML19) | `Δ(−ln L)` QI (A1b) |",
        "|---|---:|---:|---|---|---|---|---:|---:|---:|---:|---:|",
    ]
    for b in p["binned_acceleration"]:
        e2, e2w, e1 = b["E2_trunc_sqrt2"], b["E2_wide_trunc_2p2"], b["E1_full_median"]
        bm = b["models"]
        L.append(
            f"| `[{b['log_gN_lo']:.1f}, {b['log_gN_hi']:.1f})` | {b['n']} | {b['s_med_kau']:.2f} | "
            f"{e2['gamma']:.3f} ({e2['lo']:.3f}–{e2['hi']:.3f}) | {b['E2_sys_band'][0]:.2f}–{b['E2_sys_band'][1]:.2f} | "
            f"{e2w['gamma']:.3f} ({e2w['lo']:.3f}–{e2w['hi']:.3f}) | {e1['gamma']:.3f} ({e1['lo']:.3f}–{e1['hi']:.3f}) | "
            f"{bm['mond_efe']['gamma_3d_at_med']:.2f} | {bm['qi_ml19_perstar']['gamma_3d_at_med']:.2f} | "
            f"{bm['mond_efe']['dnll_vs_newton']:+.1f} | {bm['qi_ml19_perstar']['dnll_vs_newton']:+.1f} | "
            f"{bm['qi_calibrated_a1b']['dnll_vs_newton']:+.1f} |"
        )

    low = p["low_gN_vtilde_distribution"]
    L += [
        "",
        f"## 4. Direct Low-Acceleration `ṽ` Distribution Check (`g_N < 10⁻¹⁰ m s⁻²`, `N = {low['n_pairs']}`)",
        "",
        "| Model | Upstream El-Badry survival | Predicted median `ṽ` | `Δ(−ln L)` vs Newton (`f_multi` fixed) | `Δ(−ln L)` vs Newton (`f_multi` profiled) |",
        "|---|---:|---:|---:|---:|",
    ]
    nll_p0 = low["models"]["newton"]["nll_profiled_f"]
    for mk in ("newton", "mond_efe", "qi_ml19_perstar", "qi_calibrated_a1b", "qi_mc25_additive"):
        md = low["models"][mk]
        L.append(
            f"| {MODEL_LABELS[mk]} | {md['elbadry_survival_bin']*100:.1f}% | {md['median_all_surviving']:.3f} | "
            f"{md['dnll_vs_newton']:+.1f} | {md['nll_profiled_f'] - nll_p0:+.1f} |"
        )

    L += [
        "",
        "## 5. Galactic Environment / External-Field Orientation Split (`log₁₀ g_N < −9.5`)",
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
    L += [
        "",
        "## 6. Gaia DR4 (`2 Dec 2026`, 66-month) Synthetic Injection–Recovery (`g_N < 10⁻¹⁰ m s⁻²`)",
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
    return "\n".join(L) + "\n"


def write_binned_csv(binned: list[dict], path: Path) -> None:
    """Write machine-readable CSV of binned internal-acceleration results."""
    fields = [
        "log_gN_lo", "log_gN_hi", "log_gN_med", "n", "s_med_kau", "mtot_med_msun",
        "E2_gamma", "E2_lo", "E2_hi", "E2_sys_lo", "E2_sys_hi",
        "E2w_gamma", "E2w_lo", "E2w_hi", "E1_gamma", "E1_lo", "E1_hi",
        "pred_gamma_mond_efe", "pred_gamma_qi_ml19", "pred_gamma_qi_a1b",
        "dnll_mond_efe", "dnll_qi_ml19", "dnll_qi_a1b", "dnll_qi_mc25_add",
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
                "pred_gamma_qi_ml19": round(bm["qi_ml19_perstar"]["gamma_3d_at_med"], 4),
                "pred_gamma_qi_a1b": round(bm["qi_calibrated_a1b"]["gamma_3d_at_med"], 4),
                "dnll_mond_efe": round(bm["mond_efe"]["dnll_vs_newton"], 2),
                "dnll_qi_ml19": round(bm["qi_ml19_perstar"]["dnll_vs_newton"], 2),
                "dnll_qi_a1b": round(bm["qi_calibrated_a1b"]["dnll_vs_newton"], 2),
                "dnll_qi_mc25_add": round(bm["qi_mc25_additive"]["dnll_vs_newton"], 2),
            })


def main() -> None:
    ap = argparse.ArgumentParser(description="A8 Gaia DR3/DR4 wide-binary Quantized Inertia analysis")
    ap.add_argument("--dr4-csv", type=Path, default=None, help="Optional Gaia DR4 CSV path (for 2 Dec 2026 execution)")
    ap.add_argument("--seed", type=int, default=20261128)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    a1_aq, a1b_aq = load_sparc_scales()

    # Part A: Exact analytical checks on McCulloch & Lucio (2019) & McCulloch (2024)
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

    # Part B: Real Gaia DR3 (or user-supplied Gaia DR4) catalog analysis
    if args.dr4_csv is not None:
        cat_path = args.dr4_csv
        C = load_catalog(cat_path, is_dr4=True)
        src_meta = {"mode": "gaia_dr4_custom", "path": str(cat_path), "n_rows": int(len(C["s_kau"]))}
    else:
        cat_path = ensure_dr3_catalog()
        C = load_catalog(cat_path, is_dr4=False)
        src_meta = DR3_SOURCE

    cuts_out = {}
    for i, cname in enumerate(("primary_rv_banik", "banik_all", "chae_vp50", "strict_130pc")):
        cuts_out[cname] = run_cut_analysis(
            C, cname, a1_aq, a1b_aq, seed=args.seed + 100 * i,
            detailed=(cname in ("primary_rv_banik", "chae_vp50")),
        )

    # Mass-polynomial sensitivity check (MJ-based vs MV-based polynomial on primary cut)
    C_mj = dict(C)
    C_mj["M1"], C_mj["M2"] = C["M1_mj"], C["M2_mj"]
    C_mj["mtot"] = C_mj["M1"] + C_mj["M2"]
    C_mj["vc"] = 1e-3 * np.sqrt(G_SI * M_SUN * C_mj["mtot"] / C["s_m"])
    C_mj["vt"] = C["vp"] / C_mj["vc"]
    C_mj["gN"] = G_SI * M_SUN * C_mj["mtot"] / (C["s_m"] ** 2)
    C_mj["log_gN"] = np.log10(C_mj["gN"])
    mj_sens = run_cut_analysis(C_mj, "primary_rv_banik", a1_aq, a1b_aq, seed=args.seed + 999, detailed=False)

    # Part C: Synthetic DR4 injection-recovery & forecast
    dr4_forecast = run_dr4_injection_forecast(C, a1b_aq, seed=20261202)

    res = {
        "inputs": {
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
        "dr4_forecast": dr4_forecast,
    }

    (OUT_DIR / "results.json").write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n")
    (OUT_DIR / "gaia_dr4_wide_binaries.adql").write_text(DR4_ADQL_QUERY)
    write_binned_csv(cuts_out["primary_rv_banik"]["binned_acceleration"], OUT_DIR / "binned_acceleration.csv")
    write_fig1_gamma_vs_gn(res, a1b_aq, OUT_DIR / "fig-1-gamma-vs-acceleration.svg")
    write_fig2_vtilde_hist(res, OUT_DIR / "fig-2-low-gn-vtilde-distributions.svg")
    write_fig3_ml19_and_dr4(res, OUT_DIR / "fig-3-ml19-and-dr4-forecast.svg")
    md = build_summary_markdown(res)
    (OUT_DIR / "summary.md").write_text(md)
    print(md)


if __name__ == "__main__":
    main()
