#!/usr/bin/env python3
"""A15: Unifying Quantized Inertia's Acceleration Rule & Bound-System Criterion.

Evaluates McCulloch's stated acceleration-input prescriptions and nine candidate unified
formulations (C1-C9) across four clean, non-overlapping hard observational constraints (E1-E4):
  E1. Solar System planetary ephemerides & Lunar Laser Ranging (Iorio 2011; Folkner 2010)
  E2. SPARC galaxy rotation curves (2,693 points across 147 galaxies, exact RAR data from A1)
  E3. Gaia DR3 Solar-neighbourhood wide binaries (acceleration ratio gamma = g_tot/g_N vs A8 [-10.5, -10.0) bin)
  E4. Outer-halo Milky Way globular clusters Pal 14 & Pal 4 (imported from A16)

Plus four dedicated diagnostic audits reported without double-counting or circularity:
  - Cassini DE440 quadrupole Q_2 (Park et al. 2026: modified gravity vs uniform-fall modified inertia)
  - Pioneer 10/11 at 40 AU (McCulloch 2007 vs Turyshev et al. 2012 thermal recoil)
  - Proxima Centauri circular prediction (McCulloch 2024: 0.483 km/s vs Kervella et al. 2017: 0.273 +/- 0.049 km/s)
  - 42 Trapezium JuMBO pairs incl. illustrative Orion Nebula Cluster external field (Pearson+2023 vs McCulloch 2025)

Usage:
    .venv/bin/python -I 09-analysis/a15-solar-system-bound-criterion/bound_criterion_qi.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import tarfile
from pathlib import Path

import numpy as np
from scipy import optimize

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data"
RESULTS_DIR = HERE / "results"
REPO_ROOT = HERE.parent.parent

# Physical & QI constants (SI)
C_LIGHT = 299_792_458.0
G_NEWTON = 6.67430e-11
K_BOLTZ = 1.380649e-23
M_PROTON = 1.67262192369e-27
M_SUN = 1.98847e30
GM_SUN = 1.32712440018e20  # IAU exact heliocentric gravitational constant [m^3 s^-2]
AU_M = 1.495978707e11
PC_M = 3.085677581491367e16
KPC_M = 1.0e3 * PC_M
ARCSEC_RAD = math.pi / (180.0 * 3600.0)
JULIAN_CENTURY_S = 36525.0 * 86400.0

THETA_2017 = 8.8e26
A_Q_2017 = 2.0 * C_LIGHT**2 / THETA_2017       # 2.04262437e-10 m s^-2
THETA_EARLY = 2.6e26
A_Q_EARLY = 2.0 * C_LIGHT**2 / THETA_EARLY     # 6.91349787e-10 m s^-2
A0_MOND = 1.20e-10
G_EXT_SUN = 2.32e-10                           # Gaia EDR3 Solar System Galactic acceleration [m s^-2]


# ---------------------------------------------------------------------------
# 1. Nine Candidate Unified Acceleration / Bound-System Laws (C1 - C9)
# ---------------------------------------------------------------------------

CANDIDATE_LAWS = [
    ("C1_qi_eq8_local", "C1: Authoritative QI Eq. 8 (local g_N, no gate)", "authoritative"),
    ("C2_qi_add_local", "C2: Authoritative Additive QI (g_N + a_Q, no gate)", "authoritative"),
    ("C3_unbound_only", "C3: 2008 Unbound-Only Exemption (E < 0 -> Newton, editorial step)", "editorial-2008"),
    ("C4_step_gate_aQ", "C4: Editorial Step Gate (Newton for g_N >= a_Q)", "editorial"),
    ("C5_smooth_n2_gate", "C5: Editorial Smooth n=2 High-g_N Gate", "editorial"),
    ("C6_exp_rar_gate", "C6: Editorial Exponential High-g_N Gate (RAR-form at a_Q)", "editorial"),
    ("C7_galactic_r1_nogate", "C7: Combined Galactic Cap (a + g_ext, no high-g_N gate)", "editorial-combined"),
    ("C8_hybrid_n2_efe", "C8: Editorial Hybrid (n=2 High-g_N Gate + Galactic EFE Cap)", "editorial"),
    ("C9_nonlocal_ecc_n2", "C9: Editorial Non-Local Eccentricity + n=2 Gate", "editorial"),
]


def n_family_delta(g_n: np.ndarray | float, n_exp: float, a_scale: float = A_Q_2017) -> np.ndarray:
    """Exact excess inward acceleration Delta a_r = g_tot - g_N for the smooth n-family
    g_tot = g_N * (1 + (a_scale / g_N)^n)^(1 / (2n)), avoiding float64 cancellation at g_N >> a_scale.
    """
    gn = np.asarray(g_n, dtype=float)
    gn_pos = np.maximum(gn, 1.0e-35)
    rn = (a_scale / gn_pos) ** n_exp
    return np.where(
        rn < 1.0e-6,
        gn_pos * (rn / (2.0 * n_exp) + (1.0 - 2.0 * n_exp) * (rn**2) / (8.0 * n_exp**2)),
        gn_pos * (((1.0 + rn) ** (1.0 / (2.0 * n_exp))) - 1.0),
    )


def n_family_boost(g_n: np.ndarray | float, n_exp: float, a_scale: float = A_Q_2017) -> np.ndarray:
    gn = np.asarray(g_n, dtype=float)
    return np.maximum(gn, 1.0e-35) + n_family_delta(gn, n_exp=n_exp, a_scale=a_scale)


def _ext_newtonian_from_kin_n2(g_ext_kin: float) -> float:
    """Invert (g_ext_N^4 + (g_ext_N * a_Q)^2)^(1/4) = g_ext_kin exactly via quadratic in g_ext_N^2:
    u^2 + a_Q^2 * u - g_ext_kin^4 = 0  ->  u = 2 * g_ext_kin^4 / (a_Q^2 + sqrt(a_Q^4 + 4 * g_ext_kin^4)).
    """
    if g_ext_kin <= 0.0:
        return 0.0
    g4 = g_ext_kin**4
    u = (2.0 * g4) / (A_Q_2017**2 + math.sqrt(A_Q_2017**4 + 4.0 * g4))
    return math.sqrt(max(u, 0.0))


def evaluate_candidate_delta(
    cid: str,
    g_n: np.ndarray | float,
    g_ext: float = 0.0,
    is_bound: bool = True,
    ecc: float = 0.0,
) -> np.ndarray:
    """Return exact excess inward acceleration Delta a_r = g_tot - g_N [m s^-2] without float64 cancellation."""
    gn = np.asarray(g_n, dtype=float)
    gn_pos = np.maximum(gn, 1.0e-35)

    if cid == "C1_qi_eq8_local":
        return n_family_delta(gn_pos, n_exp=1.0, a_scale=A_Q_2017)
    if cid == "C2_qi_add_local":
        return np.full_like(gn_pos, A_Q_2017, dtype=float)
    if cid == "C3_unbound_only":
        return np.zeros_like(gn_pos, dtype=float) if is_bound else np.full_like(gn_pos, A_Q_2017, dtype=float)
    if cid == "C4_step_gate_aQ":
        return np.where(gn_pos >= A_Q_2017, 0.0, np.sqrt(gn_pos * A_Q_2017) - gn_pos)
    if cid == "C5_smooth_n2_gate":
        return n_family_delta(gn_pos, n_exp=2.0, a_scale=A_Q_2017)
    if cid == "C6_exp_rar_gate":
        x = np.sqrt(gn_pos / A_Q_2017)
        x_safe = np.clip(x, 1.0e-30, 300.0)
        return np.where(x > 300.0, 0.0, gn_pos / np.expm1(x_safe))
    if cid == "C7_galactic_r1_nogate":
        denom = gn_pos + g_ext + np.sqrt((gn_pos + g_ext) ** 2 + 4.0 * gn_pos * A_Q_2017)
        return (2.0 * gn_pos * A_Q_2017) / np.maximum(denom, 1.0e-35)
    if cid == "C8_hybrid_n2_efe":
        g_ext_n = _ext_newtonian_from_kin_n2(g_ext)
        inv_y2 = (A_Q_2017**2) / (gn_pos**2 + g_ext_n**2)
        return np.where(
            inv_y2 < 1.0e-6,
            gn_pos * (0.25 * inv_y2 - 0.09375 * (inv_y2**2)),
            gn_pos * (((1.0 + inv_y2) ** 0.25) - 1.0),
        )
    if cid == "C9_nonlocal_ecc_n2":
        eff_fac = max(0.0, 1.0 - ecc**2)
        rn = eff_fac * (A_Q_2017 / gn_pos) ** 2
        return np.where(
            rn < 1.0e-6,
            gn_pos * (0.25 * rn - 0.09375 * (rn**2)),
            gn_pos * (((1.0 + rn) ** 0.25) - 1.0),
        )
    raise ValueError(f"Unknown candidate law: {cid}")


def evaluate_candidate_law(
    cid: str,
    g_n: np.ndarray | float,
    g_ext: float = 0.0,
    is_bound: bool = True,
    ecc: float = 0.0,
) -> np.ndarray:
    """Return total dynamical acceleration g_tot = g_N + Delta a_r [m s^-2]."""
    gn = np.asarray(g_n, dtype=float)
    return np.maximum(gn, 1.0e-35) + evaluate_candidate_delta(cid, gn, g_ext=g_ext, is_bound=is_bound, ecc=ecc)


# ---------------------------------------------------------------------------
# 2. Editorial Symmetry & Consistency Audit of Stated Acceleration Prescriptions
# ---------------------------------------------------------------------------

def audit_acceleration_prescriptions() -> dict:
    """Editorial symmetry and mathematical checks on acceleration-input prescriptions stated across
    McCulloch's papers and 2026 videos (see 00-overview/qi-as-presented-2026.md §3 and Q8):
      1. Per-component floor (20261112 / 20261118 dark-comets videos): 3D rotational non-invariance
         if evaluated along Cartesian axes on a circular orbit.
      2. Pairwise interaction inertia (2019 ML19; 2024 p. L68; 20261120 video):
         - Symmetric mutual acceleration G(M_1+M_2)/r^2 (McCulloch 2024's "mutual acceleration in that
           interaction") scales both bodies equally and CONSERVES total linear momentum.
         - Asymmetric per-body G*M_other/r^2 (editorial extension of ML19's equal-mass GM/r^2 to M_1 != M_2)
           gives unequal forces M_1*a_1 != M_2*a_2 and an apsidal CoM drift per orbit.
         - Under McCulloch's 2c^2/Theta minimum-acceleration floor (ruling out negative inertial mass),
           unscreened pairwise interactions with distant stars (e.g. alpha Cen AB at 1.34 pc) would pull
           at sqrt(g_N * a_Q) unless pairwise horizons are restricted.
      3. Dropping the modulus |a| (20260826 video: m_i/m = 1 - a_Q/a): spatial reflection non-invariance.
      4. Microscopic thermal jitter note: McCulloch (2010, p. 3) left the planetary exemption open and
         McCulloch (2017, p. 4) stated atomic thermal accelerations inside stars cancel out; editorially,
         internal thermal accelerations exceed 10^15 m s^-2 in both planetary rock and stellar plasma.
    """
    # 1. Per-component evaluation on a circular orbit of radius r, total centripetal acceleration a0 = 10 a_Q
    # using positive-mass 1D Eq. 6 completion |a_k| = 0.5*|g_k| + sqrt(0.25*|g_k|^2 + |g_k|*a_Q):
    a0_test = 10.0 * A_Q_2017
    phi_grid = np.linspace(0.05, 0.5 * math.pi - 0.05, 200)
    gx = a0_test * np.cos(phi_grid)
    gy = a0_test * np.sin(phi_grid)
    ax = 0.5 * gx + np.sqrt(0.25 * gx**2 + gx * A_Q_2017)
    ay = 0.5 * gy + np.sqrt(0.25 * gy**2 + gy * A_Q_2017)
    a_rad_proj = ax * np.cos(phi_grid) + ay * np.sin(phi_grid)
    a_trans_spurious = -ax * np.sin(phi_grid) + ay * np.cos(phi_grid)
    comp_anisotropy_frac = float((np.max(a_rad_proj) - np.min(a_rad_proj)) / a0_test)
    comp_max_transverse_over_aQ = float(np.max(np.abs(a_trans_spurious)) / A_Q_2017)

    # 2. Pairwise interaction audit: symmetric mutual acceleration vs editorial per-body asymmetric extension
    m_ab_kg = 2.0429 * M_SUN
    m_prox_kg = 0.1221 * M_SUN
    d_acen = 1.34 * PC_M
    g_sun_acen = G_NEWTON * m_ab_kg / (d_acen**2)
    a_sun_acen_eq8_floor = float(n_family_boost(g_sun_acen, 1.0, A_Q_2017))
    dr_sat = 9.537 * AU_M
    tidal_acen_newton = 2.0 * G_NEWTON * m_ab_kg * dr_sat / (d_acen**3)
    tidal_acen_pairwise_eq8 = math.sqrt(G_NEWTON * m_ab_kg * A_Q_2017) * dr_sat / (d_acen**2)

    r_prox = 12_947.0 * AU_M
    g_mut = G_NEWTON * (m_ab_kg + m_prox_kg) / (r_prox**2)
    fac_sym = float(n_family_boost(g_mut, 1.0, A_Q_2017) / g_mut)
    # Symmetric mutual acceleration scales both bodies by fac_sym -> exact momentum conservation!
    a_com_symmetric_mutual = abs(
        m_ab_kg * (fac_sym * G_NEWTON * m_prox_kg / r_prox**2)
        - m_prox_kg * (fac_sym * G_NEWTON * m_ab_kg / r_prox**2)
    ) / (m_ab_kg + m_prox_kg)

    # Editorial asymmetric per-body reconstruction (applying ML19's single-mass GM_other/r^2 to M_1 != M_2):
    g1 = G_NEWTON * m_prox_kg / (r_prox**2)
    g2 = G_NEWTON * m_ab_kg / (r_prox**2)
    a1_asym = float(n_family_boost(g1, 1.0, A_Q_2017))
    a2_asym = float(n_family_boost(g2, 1.0, A_Q_2017))
    a_com_asym = abs(m_ab_kg * a1_asym - m_prox_kg * a2_asym) / (m_ab_kg + m_prox_kg)

    ecc_prox = 0.50
    a_prox_m = 8_700.0 * AU_M
    p_orb_s = 2.0 * math.pi * math.sqrt((a_prox_m**3) / (G_NEWTON * (m_ab_kg + m_prox_kg)))
    f_grid = np.linspace(0.0, 2.0 * math.pi, 1000)
    r_f = (a_prox_m * (1.0 - ecc_prox**2)) / (1.0 + ecc_prox * np.cos(f_grid))
    dt_weight = r_f**2
    g1_f = G_NEWTON * m_prox_kg / (r_f**2)
    g2_f = G_NEWTON * m_ab_kg / (r_f**2)
    acom_mag_f = (m_prox_kg * n_family_boost(g2_f, 1.0, A_Q_2017) - m_ab_kg * n_family_boost(g1_f, 1.0, A_Q_2017)) / (
        m_ab_kg + m_prox_kg
    )
    acom_secular_apsidal = float(
        abs(np.trapezoid(acom_mag_f * np.cos(f_grid) * dt_weight, f_grid)) / np.trapezoid(dt_weight, f_grid)
    )
    dv_com_per_orbit_ms = acom_secular_apsidal * p_orb_s

    # 3. Dropping modulus |a| (20260826 video: m_i/m = 1 - a_Q / a)
    mi_pos = 1.0 - 0.1
    mi_neg = 1.0 - (-0.1)

    # 4. Editorial thermal jitter scale comparison (Earth mantle vs solar interior)
    a_th_earth_atom = K_BOLTZ * 2000.0 / (28.0 * M_PROTON * 2.5e-10)
    a_th_star_bulk_ion = K_BOLTZ * 4.0e6 / (M_PROTON * 1.06e-10)

    return {
        "per_component_floor_2026": {
            "test_circular_accel_over_aQ": 10.0,
            "radial_accel_anisotropy_fraction": round(comp_anisotropy_frac, 5),
            "spurious_transverse_accel_over_aQ": round(comp_max_transverse_over_aQ, 4),
            "editorial_note": (
                "Evaluating the QI floor independently on Cartesian components (20261112/20261118 dark-comets "
                "videos) breaks 3D rotational invariance on circular orbits."
            ),
        },
        "pairwise_interaction_2019_2024_2026": {
            "alpha_cen_on_sun_g_newton_ms2": g_sun_acen,
            "alpha_cen_on_sun_eq8_boosted_ms2": a_sun_acen_eq8_floor,
            "saturn_tidal_from_alpha_cen_newton_ms2": tidal_acen_newton,
            "saturn_tidal_from_alpha_cen_pairwise_eq8_ms2": tidal_acen_pairwise_eq8,
            "symmetric_mutual_accel_a_com_ms2": a_com_symmetric_mutual,
            "editorial_asymmetric_per_body_a_com_ms2": a_com_asym,
            "editorial_asymmetric_single_orbit_apsidal_dv_ms": round(dv_com_per_orbit_ms, 2),
        },
        "signed_no_modulus_2026": {
            "mi_over_m_at_plus_10aQ": mi_pos,
            "mi_over_m_at_minus_10aQ": mi_neg,
            "editorial_note": "Dropping |a| (20260826 video) changes inertial mass under spatial reflection x -> -x.",
        },
        "microscopic_jitter_scale_note": {
            "earth_mantle_2000K_atom_accel_ms2": a_th_earth_atom,
            "stellar_interior_4MK_ion_accel_ms2": a_th_star_bulk_ion,
        },
    }


# ---------------------------------------------------------------------------
# 3. Solar System Ephemerides, Gauss Perihelion Precession & Cassini Q_2 Audit
# ---------------------------------------------------------------------------

# Planetary orbital elements (J2000 semi-major axis AU, eccentricity) and published radial anomaly bounds
# strictly from Iorio (2011, JCAP 05, 019, §3.1-3.2 & Table 2) and Folkner (2010, cited in Iorio 2011 pp. 15, 18).
SOLAR_SYSTEM_BODIES = [
    # (name, a_AU, ecc, bound_delta_ar_ms2, bound_precession_arcsec_cy, bound_source)
    ("Mercury", 0.387098, 0.205630, 1.0e-13, 0.0020, "Iorio 2011 §3.1 radar (Table 2 perihelion: 2e-13)"),
    ("Venus", 0.723332, 0.006772, 2.0e-13, 0.0040, "Iorio 2011 §3.1 radar/Magellan (Table 2: 3e-13)"),
    ("Earth", 1.000000, 0.016709, 7.0e-16, 0.000019, "Iorio 2011 Table 2 (INPOP08 perihelion)"),
    ("Mars", 1.523679, 0.093401, 8.0e-14, 0.0002, "Folkner 2010 global DE fit (Iorio Table 2: 7e-15; §3.1: 1e-15)"),
    ("Jupiter", 5.204400, 0.048900, 2.0e-12, 0.0400, "Iorio 2011 Table 2 (INPOP08/EPM2008 perihelion)"),
    ("Saturn", 9.537070, 0.054151, 1.0e-14, 0.0020, "Folkner 2010 / Iorio 2011 §3.1 Cassini (Table 2: 3e-14)"),
    ("Uranus", 19.18916, 0.047168, 4.0e-11, 3.9000, "Iorio 2011 Table 2 (§3.2)"),
    ("Neptune", 30.06992, 0.008586, 4.0e-11, 5.4000, "Iorio 2011 Table 2 (§3.2)"),
    ("Pluto", 39.48212, 0.248828, 3.0e-11, 4.5000, "Iorio 2011 Table 2 (§3.2)"),
]


def gauss_secular_precession_arcsec_cy(
    a_au: float,
    ecc: float,
    cid: str,
    g_ext: float = G_EXT_SUN,
) -> float:
    """Compute exact secular perihelion precession Delta varpi_dot [arcsec / Julian century]
    from Gauss's planetary equation integrated over one full Keplerian orbit f in [0, 2*pi],
    matching Iorio (2011) Eq. 30 (-A * sqrt(1 - e^2) / (n * a)) for constant inward extra-acceleration.
    """
    a_m = a_au * AU_M
    n_mean = math.sqrt(GM_SUN / (a_m**3))
    f = np.linspace(0.0, 2.0 * math.pi, 1200)
    r_m = a_m * (1.0 - ecc**2) / (1.0 + ecc * np.cos(f))
    g_n = GM_SUN / (r_m**2)
    delta_inward = evaluate_candidate_delta(cid, g_n, g_ext=g_ext, is_bound=True, ecc=ecc)

    integrand = delta_inward * np.cos(f) / ((1.0 + ecc * np.cos(f)) ** 2)
    dvarpi_per_orbit_rad = ((1.0 - ecc**2) ** 2 / (n_mean**2 * a_m * ecc)) * float(np.trapezoid(integrand, f))
    orbits_per_cy = (n_mean * JULIAN_CENTURY_S) / (2.0 * math.pi)
    rad_per_cy = dvarpi_per_orbit_rad * orbits_per_cy
    return rad_per_cy / ARCSEC_RAD


def evaluate_solar_system_and_pioneer() -> dict:
    """Evaluate all 9 candidate laws across Solar System planets, Earth-Moon LLR (Iorio 2011 §3.1:
    5e-16 m/s^2), Pioneer 10/11 (40 AU), and report Park et al. (2026)'s directional quadrupole Q_2 separately.
    """
    planet_table = {}
    for cid, clabel, _ in CANDIDATE_LAWS:
        rows = []
        passes_inner_mid = True
        for bname, a_au, ecc, bound_ar, bound_prec, bsrc in SOLAR_SYSTEM_BODIES:
            r_m = a_au * AU_M
            g_n = GM_SUN / (r_m**2)
            delta_ar = float(evaluate_candidate_delta(cid, g_n, g_ext=G_EXT_SUN, is_bound=True, ecc=ecc))
            prec_arcsec_cy = gauss_secular_precession_arcsec_cy(a_au, ecc, cid, g_ext=G_EXT_SUN)
            ratio_ar = abs(delta_ar) / bound_ar
            if bname in ("Mercury", "Earth", "Mars", "Saturn") and ratio_ar > 1.0:
                passes_inner_mid = False
            rows.append({
                "body": bname,
                "a_au": a_au,
                "ecc": ecc,
                "g_n_ms2": g_n,
                "delta_ar_ms2": delta_ar,
                "bound_ar_ms2": bound_ar,
                "excess_ratio_ar": ratio_ar,
                "precession_arcsec_cy": prec_arcsec_cy,
                "bound_precession_arcsec_cy": bound_prec,
                "bound_source": bsrc,
            })

        # Earth-Moon LLR check (r = 3.844e8 m, M_EM = 6.0458e24 kg; Iorio 2011 §3.1 bound <= 5.0e-16 m/s^2)
        r_moon = 3.844e8
        g_moon = G_NEWTON * 6.0458e24 / (r_moon**2)
        d_moon = float(evaluate_candidate_delta(cid, g_moon, g_ext=G_EXT_SUN, is_bound=True, ecc=0.0549))

        # Pioneer 10/11 at 40 AU (unbound hyperbolic trajectory E > 0 after Jupiter flyby)
        g_pio40 = GM_SUN / ((40.0 * AU_M) ** 2)
        d_pio40 = float(evaluate_candidate_delta(cid, g_pio40, g_ext=G_EXT_SUN, is_bound=False, ecc=0.0))

        planet_table[cid] = {
            "label": clabel,
            "passes_inner_middle_ephemerides": passes_inner_mid and (abs(d_moon) <= 5.0e-16),
            "saturn_delta_ar_ms2": rows[5]["delta_ar_ms2"],
            "saturn_excess_vs_1e14": abs(rows[5]["delta_ar_ms2"]) / 1.0e-14,
            "saturn_excess_vs_3e14": abs(rows[5]["delta_ar_ms2"]) / 3.0e-14,
            "saturn_precession_arcsec_cy": rows[5]["precession_arcsec_cy"],
            "mars_delta_ar_ms2": rows[3]["delta_ar_ms2"],
            "mars_excess_vs_folkner_8e14": abs(rows[3]["delta_ar_ms2"]) / 8.0e-14,
            "mars_excess_vs_iorio_table2_7e15": abs(rows[3]["delta_ar_ms2"]) / 7.0e-15,
            "earth_delta_ar_ms2": rows[2]["delta_ar_ms2"],
            "llr_delta_ar_ms2": d_moon,
            "pioneer_40au_delta_ar_ms2": d_pio40,
            "planets": rows,
        }

    # Critical interpolation exponent n_min in n_family_boost at Saturn against published radial bounds:
    g_sat = GM_SUN / ((9.537070 * AU_M) ** 2)
    n_min_saturn_3e14 = float(optimize.brentq(lambda n: float(n_family_delta(g_sat, n, A_Q_2017)) - 3.0e-14, 1.05, 4.0))
    n_min_saturn_1e14 = float(optimize.brentq(lambda n: float(n_family_delta(g_sat, n, A_Q_2017)) - 1.0e-14, 1.05, 4.0))

    # Separate diagnostic note on Park et al. (2026) Cassini DE440 quadrupole Q_2 (NOT mixed with radial monopole bounds):
    cassini_q2 = {
        "de440_measured_q2_s2": 1.6e-27,
        "de440_sigma_q2_s2": 1.8e-27,
        "de440_95pct_abs_bound_s2": 5.2e-27,
        "qi_modified_inertia_uniform_gext_q2_s2": 0.0,
        "mond_qumond_published_range_q2_s2": [21.0e-27, 41.0e-27],
        "n_min_smooth_gate_saturn_iorio_3e14": round(n_min_saturn_3e14, 4),
        "n_min_smooth_gate_saturn_folkner_1e14": round(n_min_saturn_1e14, 4),
        "note": (
            "Park et al. (2026) bound a direction-dependent Galactic quadrupole (propto r), excluding "
            "AQUAL/QUMOND modified gravity while uniform-fall modified inertia gives Q_2 = 0; radial "
            "monopole offsets are bounded separately by Iorio (2011) and Folkner (2010)."
        ),
    }

    return {"candidates": planet_table, "cassini_q2_diagnostic": cassini_q2}


# ---------------------------------------------------------------------------
# 4. Proxima Centauri Non-Circular Audit (McCulloch 2024 vs Kervella et al. 2017)
# ---------------------------------------------------------------------------

def evaluate_proxima_centauri() -> dict:
    """Non-circular audit of Proxima Centauri's 3D relative speed v_obs = 0.273 +/- 0.049 km/s
    at current 3D separation d = 12,947 AU (Kervella et al. 2017, A&A 598, L7, Table 1):
      - Tests McCulloch (2024)'s own circular prediction (0.483 km/s at 15 kau, +4.28 sigma vs Kervella)
        and each candidate's circular orbital speed at d = 12,947 AU.
      - Solves self-consistently for the apastron eccentricity e_ap needed under each force law if
        r_apo = d = 12,947 AU to match v_obs = 0.273 km/s (without reusing Newtonian (a, e)).
    """
    m_ab = 2.0429 * M_SUN
    m_prox = 0.1221 * M_SUN
    m_tot = m_ab + m_prox
    gm_tot = G_NEWTON * m_tot

    d_now_au = 12_947.0
    r_now = d_now_au * AU_M
    v_obs_kms = 0.273
    v_obs_err_kms = 0.049
    v_esc_newton_kms = math.sqrt(2.0 * gm_tot / r_now) / 1.0e3
    v_esc_err_kms = 0.011  # Kervella et al. (2017, p. 3): v_max = 545 +/- 11 m s^-1
    z_bound_vs_escape = (v_obs_kms - v_esc_newton_kms) / math.hypot(v_obs_err_kms, v_esc_err_kms)
    g_n_now = gm_tot / (r_now**2)

    # McCulloch (2024, p. L68) exact published circular formula: M_AB = 2.00 Msun -> (2*G*M*c^2/Theta_0)^(1/4)
    v_mc24_deep_kms = ((2.0 * G_NEWTON * (2.00 * M_SUN) * C_LIGHT**2 / THETA_2017) ** 0.25) / 1.0e3
    z_mc24_vs_kervella = (v_mc24_deep_kms - v_obs_kms) / v_obs_err_kms

    def speed_at_apastron(cid: str, ecc_ap: float) -> float:
        if ecc_ap <= 1.0e-6:
            g_c = float(evaluate_candidate_law(cid, g_n_now, g_ext=G_EXT_SUN, is_bound=True, ecc=0.0))
            return math.sqrt(g_c * r_now) / 1.0e3
        r_peri = r_now * (1.0 - ecc_ap) / (1.0 + ecc_ap)
        s_grid = np.geomspace(r_peri, r_now, 900)
        g_grid = evaluate_candidate_law(cid, gm_tot / (s_grid**2), g_ext=G_EXT_SUN, is_bound=True, ecc=ecc_ap)
        dphi = float(np.trapezoid(g_grid, s_grid))
        l2 = 2.0 * dphi / (1.0 / (r_peri**2) - 1.0 / (r_now**2))
        return math.sqrt(max(l2 / (r_now**2), 0.0)) / 1.0e3

    by_candidate = {}
    for cid, _, _ in CANDIDATE_LAWS:
        g_circ_now = float(evaluate_candidate_law(cid, g_n_now, g_ext=G_EXT_SUN, is_bound=True, ecc=0.0))
        v_circ_kms = math.sqrt(g_circ_now * r_now) / 1.0e3
        z_circ = (v_circ_kms - v_obs_kms) / v_obs_err_kms

        # Solve for self-consistent apastron eccentricity e_ap where v_apo(e_ap) = v_obs_kms
        v_hi = speed_at_apastron(cid, 0.001)
        v_lo = speed_at_apastron(cid, 0.96)
        if v_lo <= v_obs_kms <= v_hi:
            e_ap = float(optimize.brentq(lambda e: speed_at_apastron(cid, e) - v_obs_kms, 0.001, 0.96))
        else:
            e_ap = float("nan")

        by_candidate[cid] = {
            "v_circ_12p95kau_kms": round(v_circ_kms, 4),
            "z_circ_vs_kervella": round(z_circ, 2),
            "self_consistent_apastron_ecc_for_0p273kms": round(e_ap, 3) if math.isfinite(e_ap) else None,
        }

    return {
        "kervella_2017_observed": {
            "d_3d_au": d_now_au,
            "v_obs_3d_kms": v_obs_kms,
            "v_obs_err_kms": v_obs_err_kms,
            "v_newton_escape_kms": round(v_esc_newton_kms, 4),
            "z_obs_below_newton_escape": round(z_bound_vs_escape, 2),
            "kervella_newtonian_fitted_a_au": 8_700.0,
            "kervella_newtonian_fitted_ecc": 0.50,
            "mcculloch_2024_deep_eq6_15kau_kms": round(v_mc24_deep_kms, 4),
            "z_mcculloch_2024_circ_vs_kervella": round(z_mc24_vs_kervella, 2),
            "mcculloch_2024_cited_anosova_v_kms": 0.53,
            "mcculloch_2024_cited_anosova_err_kms": 0.14,
        },
        "candidates": by_candidate,
    }


# ---------------------------------------------------------------------------
# 5. 42 Trapezium JuMBO Pairs Audit (Pearson & McCaughrean 2023 vs McCulloch 2025)
# ---------------------------------------------------------------------------

def load_pearson_2023_jumbos() -> tuple[list[dict], str]:
    """Extract all 42 JuMBO pairs directly from Pearson & McCaughrean (2023, arXiv:2310.01231)
    source tarball `sn-article.tex` (`CC-BY-SA-4.0`) and compute internal accelerations alongside an
    illustrative model-dependent Orion Nebula Cluster Plummer-core external field (1,800 Msun, r_0 = 0.30 pc).
    """
    tar_path = DATA_DIR / "pearson2023_2310.01231.tar.gz"
    sha = hashlib.sha256(tar_path.read_bytes()).hexdigest()
    with tarfile.open(tar_path, "r:gz") as tf:
        tex = tf.extractfile("sn-article.tex").read().decode("utf-8", errors="replace")

    ra0, dec0, d_onc_pc = 83.8186, -5.3897, 390.0

    jumbos = []
    for ln in tex.splitlines():
        s = ln.strip()
        if not s.startswith("JuMBO "):
            continue
        parts = [p.strip() for p in s.replace("\\\\", "").split("&")]
        name = parts[0]
        ra, dec = float(parts[1]), float(parts[2])
        m1_msun, m2_msun = float(parts[3]), float(parts[5])
        sep_au = float(parts[7])
        m_avg_msun = 0.5 * (m1_msun + m2_msun)
        r_m = sep_au * AU_M

        a_single = G_NEWTON * (m_avg_msun * M_SUN) / (r_m**2)
        a_rel = G_NEWTON * ((m1_msun + m2_msun) * M_SUN) / (r_m**2)

        v_newt_eq8 = math.sqrt(G_NEWTON * (m_avg_msun * M_SUN) / r_m)
        v_qi_eq9 = math.sqrt(G_NEWTON * (m_avg_msun * M_SUN) / r_m + A_Q_2017 * r_m)
        dv_mc25_ms = v_qi_eq9 - v_newt_eq8

        v_rel_newt = math.sqrt(a_rel * r_m)
        v_rel_c1 = math.sqrt(float(evaluate_candidate_law("C1_qi_eq8_local", a_rel)) * r_m)

        # Illustrative model-dependent ONC Plummer core (Hillenbrand & Hartmann 1998: M_core ~ 1,800 Msun, r_0 = 0.30 pc)
        ang_rad = math.hypot((ra - ra0) * math.cos(math.radians(dec0)), dec - dec0) * (math.pi / 180.0)
        R_onc_pc = ang_rad * d_onc_pc
        r3_onc_pc = max((4.0 / math.pi) * R_onc_pc, 0.05)
        m_enc_onc = 1800.0 * (r3_onc_pc**3) / ((r3_onc_pc**2 + 0.30**2) ** 1.5)
        g_ext_onc = G_NEWTON * (m_enc_onc * M_SUN) / ((r3_onc_pc * PC_M) ** 2)
        g_ext_tot = g_ext_onc + G_EXT_SUN

        v_rel_c7_efe = math.sqrt(float(evaluate_candidate_law("C7_galactic_r1_nogate", a_rel, g_ext=g_ext_tot)) * r_m)
        v_rel_c8_hyb = math.sqrt(float(evaluate_candidate_law("C8_hybrid_n2_efe", a_rel, g_ext=g_ext_tot)) * r_m)

        jumbos.append({
            "name": name,
            "m1_msun": m1_msun,
            "m2_msun": m2_msun,
            "sep_proj_au": sep_au,
            "a_single_gm_r2_ms2": a_single,
            "a_rel_2gm_r2_ms2": a_rel,
            "mc25_eq9_speed_boost_ms": round(dv_mc25_ms, 3),
            "consistent_c1_rel_boost_ms": round(v_rel_c1 - v_rel_newt, 3),
            "R_onc_proj_pc": round(R_onc_pc, 3),
            "g_ext_onc_model_ms2": g_ext_onc,
            "g_ext_tot_model_over_aQ": round(g_ext_tot / A_Q_2017, 3),
            "efe_c7_rel_boost_ms": round(v_rel_c7_efe - v_rel_newt, 3),
            "hybrid_c8_rel_boost_ms": round(v_rel_c8_hyb - v_rel_newt, 3),
        })

    return jumbos, sha


def evaluate_jumbos_summary(jumbos: list[dict]) -> dict:
    n_below_rel = sum(1 for j in jumbos if j["a_rel_2gm_r2_ms2"] < A_Q_2017)
    n_below_rel_1p5x = sum(1 for j in jumbos if 1.5 * j["a_rel_2gm_r2_ms2"] < A_Q_2017)
    n_below_single = sum(1 for j in jumbos if j["a_single_gm_r2_ms2"] < A_Q_2017)
    n_below_single_deproj = sum(1 for j in jumbos if j["a_single_gm_r2_ms2"] * ((math.pi / 4.0) ** 2) < A_Q_2017)

    by_candidate = {}
    j1 = next(j for j in jumbos if j["name"] == "JuMBO 1")
    for cid, _, _ in CANDIDATE_LAWS:
        boosts = []
        for j in jumbos:
            r_m = j["sep_proj_au"] * AU_M
            a_rel = j["a_rel_2gm_r2_ms2"]
            g_ext_tot = j["g_ext_onc_model_ms2"] + G_EXT_SUN
            g_pred = float(evaluate_candidate_law(cid, a_rel, g_ext=g_ext_tot, is_bound=True, ecc=0.5))
            v_n = math.sqrt(a_rel * r_m)
            v_p = math.sqrt(g_pred * r_m)
            boosts.append(v_p - v_n)
        by_candidate[cid] = {
            "max_rel_speed_boost_ms": round(max(boosts), 2),
            "median_wide_gt300au_boost_ms": round(
                float(np.median([b for b, j in zip(boosts, jumbos) if j["sep_proj_au"] >= 300.0])), 2
            ),
            "reproduces_mc25_gt25ms_signal": max(boosts) >= 25.0,
        }

    return {
        "n_pairs": len(jumbos),
        "n_below_aQ_fig1a_2GM_r2": n_below_rel,
        "names_below_aQ_even_with_plus50pct_bar": [
            j["name"] for j in jumbos if 1.5 * j["a_rel_2gm_r2_ms2"] < A_Q_2017
        ],
        "n_below_aQ_even_with_plus50pct_bar": n_below_rel_1p5x,
        "n_below_aQ_eq5_single_GM_r2": n_below_single,
        "n_below_aQ_single_GM_r2_deprojected": n_below_single_deproj,
        "jumbo1_mc25_eq9_boost_ms": j1["mc25_eq9_speed_boost_ms"],
        "onc_model_note": "Model-dependent illustrative 1,800 Msun, r_0 = 0.30 pc Plummer core + statistical (4/pi) deprojection.",
        "onc_g_ext_model_over_aQ_min_med_max": [
            round(min(j["g_ext_onc_model_ms2"] / A_Q_2017 for j in jumbos), 3),
            round(float(np.median([j["g_ext_onc_model_ms2"] / A_Q_2017 for j in jumbos])), 3),
            round(max(j["g_ext_onc_model_ms2"] / A_Q_2017 for j in jumbos), 3),
        ],
        "candidates": by_candidate,
        "pairs": jumbos,
    }


# ---------------------------------------------------------------------------
# 6. Cross-Regime Evaluation on SPARC (A1), Gaia DR3 Wide Binaries (A8) & GCs (A16)
# ---------------------------------------------------------------------------

def evaluate_sparc_and_wide_binaries_and_gcs() -> dict:
    """Evaluate all 9 candidate laws directly on:
      - SPARC `RAR.mrt` (2,693 points across 147 galaxies, fixed fiducial Upsilon_* = 0.5/0.7 as in A1)
      - Gaia DR3 wide binaries directly against A8's `primary_rv_banik` deep bin `[-10.5, -10.0)`
        (N = 507 real pairs, s_med = 10.60 kau, g_N,med = 6.28e-11 m/s^2), comparing acceleration ratio
        gamma = g_tot / g_N directly against A8's E2_trunc_sqrt2 acceleration ratio (read from A8's results.json;
        1.068, 68% CI 0.997-1.140, at the time of writing).
      - Outer-halo globular clusters Pal 14 & Pal 4 (using exact A16 parameters & full-tail Plummer virial integral)
    """
    # 1. SPARC RAR.mrt (2,693 points)
    rar_path = REPO_ROOT / "09-analysis" / "a1-sparc-rar-refit" / "data" / "RAR.mrt"
    gbar_list, gobs_list = [], []
    for ln in rar_path.read_text(encoding="utf-8", errors="replace").splitlines():
        p = ln.split()
        if len(p) == 4:
            try:
                vals = [float(x) for x in p]
            except ValueError:
                continue
            if -14.0 < vals[0] < -7.0 and -14.0 < vals[2] < -7.0:
                gbar_list.append(vals[0])
                gobs_list.append(vals[2])

    a1_res = json.loads((REPO_ROOT / "09-analysis" / "a1-sparc-rar-refit" / "results" / "results.json").read_text())
    lg_bar_arr = np.array(gbar_list, dtype=float)
    lg_obs_arr = np.array(gobs_list, dtype=float)
    gbar_sparc = 10.0**lg_bar_arr
    g_ext_sparc = 0.015 * A_Q_2017

    sparc_scores = {}
    for cid, _, _ in CANDIDATE_LAWS:
        g_pred = evaluate_candidate_law(cid, gbar_sparc, g_ext=g_ext_sparc, is_bound=True, ecc=0.08)
        rms_dex = float(np.sqrt(np.mean((lg_obs_arr - np.log10(g_pred)) ** 2)))
        bias_dex = float(np.mean(lg_obs_arr - np.log10(g_pred)))
        sparc_scores[cid] = {
            "n_points": int(len(gbar_sparc)),
            "rms_dex": round(rms_dex, 4),
            "mean_resid_obs_minus_pred_dex": round(bias_dex, 4),
            "passes_sparc_rar": rms_dex <= 0.215,
        }

    # 2. Gaia DR3 Wide Binaries: load A8's exact [-10.5, -10.0) acceleration bin on primary_rv_banik
    # and compare acceleration ratio gamma = g_tot / g_N against A8's acceleration ratio gamma = G_eff / G_N!
    a8_res = json.loads((REPO_ROOT / "09-analysis" / "a8-gaia-dr4-wide-binaries" / "results" / "results.json").read_text())
    a8_bins = a8_res["cuts"]["primary_rv_banik"]["binned_acceleration"]
    deep_bin = next(b for b in a8_bins if b["log_gN_lo"] == -10.5 and b["log_gN_hi"] == -10.0)
    ud_bin = next((b for b in a8_bins if b["log_gN_hi"] == -10.5), None)
    g_wb_a8_med = 10.0 ** float(deep_bin["log_gN_med"])
    a8_gamma_obs = float(deep_bin["E2_trunc_sqrt2"]["gamma"])
    a8_gamma_hi = float(deep_bin["E2_trunc_sqrt2"]["hi"])
    a8_sigma_hi = max(a8_gamma_hi - a8_gamma_obs, 1.0e-6)
    a8_e2w_obs = float(deep_bin["E2_wide_trunc_2p2"]["gamma"])
    a8_e2w_sigma_hi = max(float(deep_bin["E2_wide_trunc_2p2"]["hi"]) - a8_e2w_obs, 1.0e-6)

    wb_scores = {}
    for cid, _, _ in CANDIDATE_LAWS:
        g_p_ecc = float(evaluate_candidate_law(cid, g_wb_a8_med, g_ext=G_EXT_SUN, is_bound=True, ecc=0.65))
        gamma_accel = g_p_ecc / g_wb_a8_med
        z_a8_e2 = (gamma_accel - a8_gamma_obs) / a8_sigma_hi
        z_a8_e2w = (gamma_accel - a8_e2w_obs) / a8_e2w_sigma_hi
        wb_scores[cid] = {
            "a8_bin_log_gN": [-10.5, -10.0],
            "a8_bin_n_pairs": int(deep_bin["n"]),
            "a8_bin_g_N_med_ms2": g_wb_a8_med,
            "a8_bin_obs_gamma_E2": round(a8_gamma_obs, 4),
            "a8_bin_obs_gamma_hi68": round(a8_gamma_hi, 4),
            "gamma_accel_g_over_gN": round(gamma_accel, 4),
            "gamma_v_sqrt": round(math.sqrt(gamma_accel), 4),
            "z_vs_a8_E2_stat": round(z_a8_e2, 2),
            "z_vs_a8_E2w_stat": round(z_a8_e2w, 2),
            "passes_gaia_dr3_a8_1sigma": z_a8_e2 <= 1.0,
            "within_gaia_dr3_a8_2sigma": z_a8_e2 <= 2.0,
        }

    # 3. Outer-Halo Milky Way Globular Clusters from A16 (`results.json` + exact Plummer spherical virial integral):
    a16_res = json.loads((REPO_ROOT / "09-analysis" / "a16-globular-clusters" / "results" / "results.json").read_text())
    p14_a16 = a16_res["outer_halo_benchmarks"]["palomar_14"][0]
    p4_a16 = a16_res["outer_halo_benchmarks"]["palomar_4"][0]
    g_ext_p14 = float(p14_a16["g_ext_ms2"])
    g_ext_p4 = float(p4_a16["g_ext_ms2"])
    plummer_ap_over_rhm = math.sqrt(2.0 ** (2.0 / 3.0) - 1.0)

    gc_scores = {}
    for cid, _, _ in CANDIDATE_LAWS:
        def plummer_virial_sig(m_msun: float, rhm_pc: float, g_ext_val: float, ecc_val: float) -> float:
            ap = (rhm_pc * PC_M) * plummer_ap_over_rhm
            r = np.geomspace(0.01 * PC_M, max(2500.0, 65.0 * rhm_pc) * PC_M, 700)
            m_tot_kg = m_msun * M_SUN
            rho = (3.0 * m_tot_kg / (4.0 * math.pi * ap**3)) * (1.0 + (r / ap) ** 2) ** (-2.5)
            m_enc = m_tot_kg * (r**3) / ((r**2 + ap**2) ** 1.5)
            gn_r = G_NEWTON * m_enc / (r**2)
            gtot_r = evaluate_candidate_law(cid, gn_r, g_ext=g_ext_val, is_bound=True, ecc=ecc_val)
            w_vir = float(np.trapezoid(4.0 * math.pi * (r**3) * rho * gtot_r, r))
            return math.sqrt(max(w_vir / (3.0 * m_tot_kg), 0.0)) / 1.0e3

        sig_p14 = plummer_virial_sig(12_040.0, 37.72, g_ext_p14, ecc_val=math.sqrt(0.5))
        sig_p4 = plummer_virial_sig(29_800.0, 21.12, g_ext_p4, ecc_val=math.sqrt(0.5))
        passes_outer_gc = (sig_p14 <= 1.07) and (sig_p4 <= 1.35)
        gc_scores[cid] = {
            "pal14_virial_sigma_kms": round(sig_p14, 3),
            "pal14_obs_clean_baumgardt_kms": [0.38, 0.71],
            "pal4_virial_sigma_kms": round(sig_p4, 3),
            "pal4_obs_clean_all24_kms": [0.87, 1.15],
            "passes_outer_halo_gcs": passes_outer_gc,
        }

    return {
        "sparc_a1": sparc_scores,
        "wide_binaries_a8": wb_scores,
        "outer_halo_gcs_a16": gc_scores,
        "a1_reference_eq8_rms": round(float(a1_res["fits"]["qi_late"]["rms"]), 4),
        "a8_deep_bin_reference": {
            "log_gN_range": [-10.5, -10.0],
            "n_pairs": int(deep_bin["n"]),
            "s_med_kau": round(float(deep_bin["s_med_kau"]), 2),
            "gamma_E2": round(a8_gamma_obs, 4),
            "gamma_E2_lo68": round(float(deep_bin["E2_trunc_sqrt2"]["lo"]), 4),
            "gamma_E2_hi68": round(a8_gamma_hi, 4),
            "ultradeep_bin_gamma_E2": round(float(ud_bin["E2_trunc_sqrt2"]["gamma"]), 4) if ud_bin else None,
            "ultradeep_bin_n_pairs": int(ud_bin["n"]) if ud_bin else None,
        },
    }


# ---------------------------------------------------------------------------
# 7. Clean 9 x 4 Hard-Constraint Unification Matrix (+ 3 Unscored Diagnostics)
# ---------------------------------------------------------------------------

def build_unification_matrix(
    ss: dict,
    prox: dict,
    jumbos: dict,
    ext_regimes: dict,
) -> list[dict]:
    """Assemble the 9-candidate x 4-hard-constraint pass/fail matrix (zero duplicate or circular columns)
    plus 3 descriptive diagnostic columns (Pioneer 40 AU, Proxima circular, Trapezium JuMBOs).
    """
    matrix = []
    for cid, clabel, tier in CANDIDATE_LAWS:
        s_row = ss["candidates"][cid]
        p_row = prox["candidates"][cid]
        j_row = jumbos["candidates"][cid]
        sp_row = ext_regimes["sparc_a1"][cid]
        wb_row = ext_regimes["wide_binaries_a8"][cid]
        gc_row = ext_regimes["outer_halo_gcs_a16"][cid]

        # Four clean, independent hard constraints:
        e1 = "PASS" if s_row["passes_inner_middle_ephemerides"] else "FAIL"
        e2 = "PASS" if sp_row["passes_sparc_rar"] else "FAIL"
        if wb_row["passes_gaia_dr3_a8_1sigma"]:
            e3 = "PASS"
        elif wb_row["within_gaia_dr3_a8_2sigma"]:
            e3 = "MARGINAL"
        else:
            e3 = "FAIL"
        e4 = "PASS" if gc_row["passes_outer_halo_gcs"] else "FAIL"

        hard_passes = sum(1 for x in (e1, e2, e3, e4) if x == "PASS")
        non_excluded = sum(1 for x in (e1, e2, e3, e4) if x in ("PASS", "MARGINAL"))

        # Unscored diagnostics:
        pio = s_row["pioneer_40au_delta_ar_ms2"]
        d1_pio = "QI-CLAIM (~2e-10)" if pio >= 0.8e-10 else "NULL (thermal)"
        d2_prox_circ = f"{p_row['v_circ_12p95kau_kms']:.3f} ({p_row['z_circ_vs_kervella']:+.2f}σ)"
        d3_jumbos = "QI-SIGNAL" if j_row["reproduces_mc25_gt25ms_signal"] else "QUENCHED"

        matrix.append({
            "id": cid,
            "label": clabel,
            "tier": tier,
            "E1_solar_system": e1,
            "E2_sparc_galaxies": e2,
            "E3_gaia_wide_binaries": e3,
            "E4_outer_globular_clusters": e4,
            "hard_constraints_passed_of_4": hard_passes,
            "non_excluded_of_4": non_excluded,
            "D1_pioneer_40au": d1_pio,
            "D2_proxima_circular": d2_prox_circ,
            "D3_trapezium_jumbos": d3_jumbos,
            "metrics": {
                "saturn_delta_ar_ms2": s_row["saturn_delta_ar_ms2"],
                "sparc_rms_dex": sp_row["rms_dex"],
                "wb_gamma_accel": wb_row["gamma_accel_g_over_gN"],
                "wb_a8_obs_e2": wb_row["a8_bin_obs_gamma_E2"],
                "wb_z_vs_a8_e2": wb_row["z_vs_a8_E2_stat"],
                "wb_z_vs_a8_e2w": wb_row["z_vs_a8_E2w_stat"],
                "proxima_v_circ_kms": p_row["v_circ_12p95kau_kms"],
                "proxima_z_circ": p_row["z_circ_vs_kervella"],
                "jumbo_max_boost_ms": j_row["max_rel_speed_boost_ms"],
                "pal14_sigma_kms": gc_row["pal14_virial_sigma_kms"],
                "pal4_sigma_kms": gc_row["pal4_virial_sigma_kms"],
            },
        })
    return matrix


# ---------------------------------------------------------------------------
# 8. Publication-Clean SVG Figures & Markdown Summary
# ---------------------------------------------------------------------------

def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def write_fig1_solar_system_gap(ss: dict, out_path: Path) -> None:
    """SVG Fig 1: Log-log plot of extra inward radial acceleration |Delta a_r(r)| from 0.0026 AU (Moon)
    to 10,000 AU vs Iorio (2011) & Folkner (2010) planetary ephemeris upper bounds and candidate QI laws.
    """
    W, H = 880, 440
    x0, y0, pw, ph = 85, 45, 560, 330

    def tx(log_au: float) -> float:
        return x0 + (log_au - (-3.0)) / (4.2 - (-3.0)) * pw

    def ty(log_a: float) -> float:
        return y0 + ph - (log_a - (-19.0)) / ((-8.5) - (-19.0)) * ph

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        'font-family="Helvetica, Arial, sans-serif" font-size="11">',
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
        f'<text x="{x0}" y="26" font-size="13" font-weight="bold" fill="#111">'
        'Solar System Radial Ephemeris Bounds (Iorio 2011; Folkner 2010) vs. Candidate QI Rules</text>',
        f'<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="#fafafa" stroke="#bbb"/>',
    ]

    for lx in range(-3, 5):
        px = tx(float(lx))
        svg.append(f'<line x1="{px:.1f}" y1="{y0}" x2="{px:.1f}" y2="{y0+ph}" stroke="#eee"/>')
        svg.append(f'<text x="{px:.1f}" y="{y0+ph+16}" text-anchor="middle" fill="#444">10^{lx}</text>')
    for ly in range(-18, -8, 2):
        py = ty(float(ly))
        svg.append(f'<line x1="{x0}" y1="{py:.1f}" x2="{x0+pw}" y2="{py:.1f}" stroke="#eee"/>')
        svg.append(f'<text x="{x0-8}" y="{py+4:.1f}" text-anchor="end" fill="#444">10^{ly}</text>')

    svg.append(f'<text x="{x0+pw/2}" y="{H-12}" text-anchor="middle" font-size="12" fill="#222">'
               'Orbital distance r (AU; Moon LLR plotted at Earth-Moon 0.00257 AU)</text>')
    svg.append(f'<text x="20" y="{y0+ph/2}" text-anchor="middle" font-size="12" fill="#222" '
               f'transform="rotate(-90 20 {y0+ph/2})">Extra inward acceleration |Delta a_r| (m s^-2)</text>')

    r_au = np.geomspace(1.2e-3, 1.5e4, 300)
    gn = GM_SUN / ((r_au * AU_M) ** 2)

    curve_specs = [
        ("C2_qi_add_local", "#b91c1c", "5,3", "C2: Additive QI (g_N + a_Q = 2.04e-10)"),
        ("C1_qi_eq8_local", "#dc2626", "", "C1: Published QI Eq. 8 (-> 0.5 a_Q = 1.02e-10)"),
        ("C4_step_gate_aQ", "#d97706", "3,3", "C4: Sharp step gate at g_N = a_Q (~5,400 AU)"),
        ("C5_smooth_n2_gate", "#16a34a", "", "C5 / C8: Smooth n=2 gate (Delta a_r ~ a_Q^2 / 4g_N)"),
        ("C6_exp_rar_gate", "#2563eb", "6,3", "C6: Exponential RAR-form gate"),
    ]
    for cid, col, dash, _ in curve_specs:
        da = np.abs(evaluate_candidate_delta(cid, gn, g_ext=G_EXT_SUN, is_bound=True))
        pts = []
        for rv, dv in zip(r_au, da):
            la = math.log10(max(float(dv), 1.0e-22))
            if -19.0 <= la <= -8.5:
                pts.append(f"{tx(math.log10(float(rv))):.1f},{ty(la):.1f}")
        if len(pts) >= 2:
            d_attr = f' stroke-dasharray="{dash}"' if dash else ""
            svg.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-width="2.1"{d_attr}/>')

    for row in ss["candidates"]["C1_qi_eq8_local"]["planets"]:
        if row["body"] in ("Venus", "Jupiter"):
            continue
        px = tx(math.log10(row["a_au"]))
        py = ty(math.log10(row["bound_ar_ms2"]))
        svg.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.3" fill="#111"/>')
        svg.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px:.1f}" y2="{py+14:.1f}" stroke="#111" stroke-width="1.5"/>')
        svg.append(f'<polygon points="{px-3.5:.1f},{py+11:.1f} {px+3.5:.1f},{py+11:.1f} {px:.1f},{py+17:.1f}" fill="#111"/>')
        svg.append(f'<text x="{px+5:.1f}" y="{py-5:.1f}" font-size="9.5" font-weight="bold" fill="#111">{row["body"]}</text>')

    r_moon_au = 3.844e8 / AU_M
    px_m = tx(math.log10(r_moon_au))
    py_m = ty(math.log10(5.0e-16))
    svg.append(f'<circle cx="{px_m:.1f}" cy="{py_m:.1f}" r="4.3" fill="#111"/>')
    svg.append(f'<line x1="{px_m:.1f}" y1="{py_m:.1f}" x2="{px_m:.1f}" y2="{py_m+14:.1f}" stroke="#111" stroke-width="1.5"/>')
    svg.append(f'<polygon points="{px_m-3.5:.1f},{py_m+11:.1f} {px_m+3.5:.1f},{py_m+11:.1f} {px_m:.1f},{py_m+17:.1f}" fill="#111"/>')
    svg.append(f'<text x="{px_m+6:.1f}" y="{py_m-4:.1f}" font-size="9.5" font-weight="bold" fill="#111">Moon LLR</text>')

    lx0, ly0 = x0 + pw + 14, y0 + 10
    svg.append(f'<rect x="{lx0}" y="{ly0}" width="210" height="190" fill="#fff" stroke="#ddd" rx="4"/>')
    for k, (_, col, dash, lbl) in enumerate(curve_specs):
        yy = ly0 + 22 + k * 28
        d_attr = f' stroke-dasharray="{dash}"' if dash else ""
        svg.append(f'<line x1="{lx0+8}" y1="{yy}" x2="{lx0+30}" y2="{yy}" stroke="{col}" stroke-width="2.2"{d_attr}/>')
        svg.append(f'<text x="{lx0+36}" y="{yy+4}" font-size="9.2" fill="#222">{_esc(lbl)}</text>')
    svg.append(f'<circle cx="{lx0+19}" cy="{ly0+168}" r="4" fill="#111"/>')
    svg.append(f'<text x="{lx0+36}" y="{ly0+172}" font-size="9.2" fill="#222">Iorio/Folkner upper bound</text>')

    svg.append("</svg>")
    out_path.write_text("\n".join(svg) + "\n", encoding="utf-8")


def write_fig2_proxima_and_jumbos(prox: dict, jumbos: dict, out_path: Path) -> None:
    """SVG Fig 2: Left panel: Proxima Centauri circular-orbit predictions vs Kervella+2017 (0.273 +/- 0.049 km/s).
    Right panel: 42 Trapezium JuMBO pairs speed boost (isolated QI vs model-dependent ONC external field).
    """
    W, H = 940, 420
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        'font-family="Helvetica, Arial, sans-serif" font-size="11">',
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
    ]

    x1, y1, pw1, ph1 = 175, 48, 275, 315
    svg.append(f'<text x="25" y="26" font-size="13" font-weight="bold" fill="#111">'
               '(a) Proxima Circular Predictions vs. Kervella+2017</text>')
    svg.append(f'<rect x="{x1}" y="{y1}" width="{pw1}" height="{ph1}" fill="#fafafa" stroke="#bbb"/>')

    def tx1(v_kms: float) -> float:
        return x1 + (v_kms / 0.85) * pw1

    v_obs, v_err = 0.273, 0.049
    svg.append(
        f'<rect x="{tx1(v_obs-v_err):.1f}" y="{y1}" width="{tx1(v_obs+v_err)-tx1(v_obs-v_err):.1f}" '
        f'height="{ph1}" fill="#dcfce7"/>'
    )
    svg.append(f'<line x1="{tx1(v_obs):.1f}" y1="{y1}" x2="{tx1(v_obs):.1f}" y2="{y1+ph1}" stroke="#15803d" stroke-width="2"/>')
    v_esc = prox["kervella_2017_observed"]["v_newton_escape_kms"]
    svg.append(f'<line x1="{tx1(v_esc):.1f}" y1="{y1}" x2="{tx1(v_esc):.1f}" y2="{y1+ph1}" stroke="#991b1b" stroke-dasharray="4,3"/>')
    svg.append(f'<text x="{tx1(v_esc)-4:.1f}" y="{y1+14}" text-anchor="end" font-size="9" fill="#991b1b">Newton v_esc</text>')

    for xv in (0.0, 0.2, 0.4, 0.6, 0.8):
        px = tx1(xv)
        svg.append(f'<text x="{px:.1f}" y="{y1+ph1+16}" text-anchor="middle" fill="#444">{xv:.1f}</text>')
    svg.append(f'<text x="{x1+pw1/2}" y="{H-14}" text-anchor="middle" font-size="11.5" fill="#222">'
               '3D relative speed v (km s^-1)</text>')

    prox_items = [
        ("Kervella+17 obs", v_obs, "#15803d"),
        ("Anosova+94 (cited)", 0.530, "#64748b"),
        ("McCulloch 24 (circ)", prox["kervella_2024_check"] if "kervella_2024_check" in prox else prox["kervella_2017_observed"]["mcculloch_2024_deep_eq6_15kau_kms"], "#b91c1c"),
        ("C2 Additive (circ)", prox["candidates"]["C2_qi_add_local"]["v_circ_12p95kau_kms"], "#991b1b"),
        ("C1 QI Eq. 8 (circ)", prox["candidates"]["C1_qi_eq8_local"]["v_circ_12p95kau_kms"], "#dc2626"),
        ("C7 Gal cap (circ)", prox["candidates"]["C7_galactic_r1_nogate"]["v_circ_12p95kau_kms"], "#2563eb"),
        ("C8 Hybrid (circ)", prox["candidates"]["C8_hybrid_n2_efe"]["v_circ_12p95kau_kms"], "#0284c7"),
        ("Newton (circ)", prox["candidates"]["C3_unbound_only"]["v_circ_12p95kau_kms"], "#334155"),
    ]
    for idx, (lbl, val, col) in enumerate(prox_items):
        yy = y1 + 24 + idx * 36
        svg.append(f'<text x="{x1-7}" y="{yy+4}" text-anchor="end" font-size="10" fill="#222">{_esc(lbl)}</text>')
        svg.append(f'<circle cx="{tx1(val):.1f}" cy="{yy}" r="5" fill="{col}"/>')
        svg.append(f'<text x="{tx1(val)+8:.1f}" y="{yy+4}" font-size="9.5" fill="{col}">{val:.3f}</text>')

    x2, y2, pw2, ph2 = 530, 48, 380, 315
    svg.append(f'<text x="{x2}" y="26" font-size="13" font-weight="bold" fill="#111">'
               '(b) 42 Trapezium JuMBOs: Isolated QI vs. Model ONC Field</text>')
    svg.append(f'<rect x="{x2}" y="{y2}" width="{pw2}" height="{ph2}" fill="#fafafa" stroke="#bbb"/>')

    def tx2(sep: float) -> float:
        return x2 + (sep / 410.0) * pw2

    def ty2(dv: float) -> float:
        return y2 + ph2 - (dv / 72.0) * ph2

    for sx in (0, 100, 200, 300, 400):
        px = tx2(float(sx))
        svg.append(f'<line x1="{px:.1f}" y1="{y2}" x2="{px:.1f}" y2="{y2+ph2}" stroke="#eee"/>')
        svg.append(f'<text x="{px:.1f}" y="{y2+ph2+16}" text-anchor="middle" fill="#444">{sx}</text>')
    for dy in (0, 20, 40, 60):
        py = ty2(float(dy))
        svg.append(f'<line x1="{x2}" y1="{py:.1f}" x2="{x2+pw2}" y2="{py:.1f}" stroke="#eee"/>')
        svg.append(f'<text x="{x2-8}" y="{py+4:.1f}" text-anchor="end" fill="#444">{dy}</text>')

    svg.append(f'<text x="{x2+pw2/2}" y="{H-14}" text-anchor="middle" font-size="11.5" fill="#222">'
               'Projected separation (AU)</text>')
    svg.append(f'<text x="{x2-38}" y="{y2+ph2/2}" text-anchor="middle" font-size="11.5" fill="#222" '
               f'transform="rotate(-90 {x2-38} {y2+ph2/2})">Predicted QI speed boost (m s^-1)</text>')

    for j in jumbos["pairs"]:
        px = tx2(j["sep_proj_au"])
        svg.append(f'<circle cx="{px:.1f}" cy="{ty2(j["mc25_eq9_speed_boost_ms"]):.1f}" r="3.6" fill="#dc2626" opacity="0.85"/>')
        svg.append(f'<circle cx="{px:.1f}" cy="{ty2(j["consistent_c1_rel_boost_ms"]):.1f}" r="3.3" fill="#d97706" opacity="0.85"/>')
        svg.append(f'<circle cx="{px:.1f}" cy="{ty2(j["efe_c7_rel_boost_ms"]):.1f}" r="3.3" fill="#2563eb" opacity="0.85"/>')
        svg.append(f'<circle cx="{px:.1f}" cy="{ty2(j["hybrid_c8_rel_boost_ms"]):.1f}" r="3.3" fill="#15803d" opacity="0.9"/>')

    svg.append(f'<rect x="{x2+10}" y="{y2+10}" width="256" height="82" fill="#fff" stroke="#ddd" rx="4"/>')
    leg2 = [
        ("#dc2626", "McCulloch (2025) Eq. 9 additive (no EFE)"),
        ("#d97706", "C1: QI Eq. 8 relative 2-body (no EFE)"),
        ("#2563eb", "C7: QI + model ONC core (g_ext ~ 3 a_Q)"),
        ("#15803d", "C8: Hybrid n=2 + model ONC core (<=1.8 m/s)"),
    ]
    for k, (col, lbl) in enumerate(leg2):
        yy = y2 + 25 + k * 18
        svg.append(f'<circle cx="{x2+20}" cy="{yy-3}" r="3.8" fill="{col}"/>')
        svg.append(f'<text x="{x2+30}" y="{yy}" font-size="9.2" fill="#222">{_esc(lbl)}</text>')

    svg.append("</svg>")
    out_path.write_text("\n".join(svg) + "\n", encoding="utf-8")


def write_fig3_unification_matrix(matrix: list[dict], out_path: Path) -> None:
    """SVG Fig 3: Clean 9 x 4 Hard-Constraint Unification Matrix (+ Score /4)."""
    W, H = 880, 430
    x0, y0 = 365, 82
    cw, ch = 96, 34
    short_labels = {
        "C1_qi_eq8_local": "C1: Authoritative QI Eq. 8 (local g_N, no gate)",
        "C2_qi_add_local": "C2: Authoritative Additive QI (g_N + a_Q, no gate)",
        "C3_unbound_only": "C3: 2008 Unbound-Only (E < 0 -> Newton, editorial)",
        "C4_step_gate_aQ": "C4: Editorial Step Gate (Newton for g_N >= a_Q)",
        "C5_smooth_n2_gate": "C5: Editorial Smooth n=2 High-g_N Gate",
        "C6_exp_rar_gate": "C6: Editorial Exponential RAR-Form High-g_N Gate",
        "C7_galactic_r1_nogate": "C7: Combined Galactic Cap |a|+|a'| (no gate)",
        "C8_hybrid_n2_efe": "C8: Editorial Hybrid (n=2 Gate + Galactic EFE)",
        "C9_nonlocal_ecc_n2": "C9: Editorial Non-Local (1 - e^2) + n=2 Gate",
    }

    cols = [
        ("E1: Planets", "E1_solar_system"),
        ("E2: SPARC", "E2_sparc_galaxies"),
        ("E3: Gaia WBs", "E3_gaia_wide_binaries"),
        ("E4: Outer GCs", "E4_outer_globular_clusters"),
        ("Score (/4)", "hard_constraints_passed_of_4"),
    ]

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        'font-family="Helvetica, Arial, sans-serif" font-size="11">',
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
        '<text x="20" y="28" font-size="13.5" font-weight="bold" fill="#111">'
        'A15 Unification Matrix: Nine Candidate QI Formulations Across Four Hard Constraints</text>',
        '<text x="20" y="46" font-size="10.5" fill="#555">'
        'No single formulation passes all four independent constraints (E1 Planets, E2 SPARC, E3 Gaia DR3 WBs, E4 Outer GCs).</text>',
    ]

    for j, (ctitle, _) in enumerate(cols):
        cx = x0 + j * cw + cw / 2
        svg.append(f'<text x="{cx:.1f}" y="{y0-10}" text-anchor="middle" font-size="10.5" font-weight="bold" fill="#222">{_esc(ctitle)}</text>')

    for i, row in enumerate(matrix):
        ry = y0 + i * ch
        rlbl = short_labels.get(row["id"], row["label"])
        svg.append(f'<text x="{x0-12}" y="{ry+21}" text-anchor="end" font-size="10" font-weight="bold" fill="#222">'
                   f'{_esc(rlbl)}</text>')
        for j, (_, ckey) in enumerate(cols):
            val = row[ckey]
            cx = x0 + j * cw
            if ckey == "hard_constraints_passed_of_4":
                ne = row["non_excluded_of_4"]
                short = f"{val}/4" if ne == val else f"{val}/4*"
                bg, fg = "#f8fafc", "#0f172a"
            elif str(val) == "PASS":
                bg, fg, short = "#dcfce7", "#166534", "PASS"
            elif str(val) == "MARGINAL":
                bg, fg, short = "#fef3c7", "#92400e", "MARG.*"
            else:
                bg, fg, short = "#fee2e2", "#991b1b", "FAIL"
            svg.append(f'<rect x="{cx+2}" y="{ry+2}" width="{cw-4}" height="{ch-4}" fill="{bg}" stroke="#cbd5e1" rx="4"/>')
            svg.append(f'<text x="{cx+cw/2:.1f}" y="{ry+21}" text-anchor="middle" font-size="9.5" font-weight="bold" fill="{fg}">{short}</text>')

    c8m = next(r for r in matrix if r["id"] == "C8_hybrid_n2_efe")["metrics"]
    svg.append(
        f'<text x="20" y="{H-14}" font-size="9.5" fill="#555">'
        f'*MARG.* on C8: gamma = g_tot/g_N = {c8m["wb_gamma_accel"]:.2f} sits {c8m["wb_z_vs_a8_e2"]:.2f} sigma above '
        f'A8 Gaia DR3 [-10.5,-10.0) E2 = {c8m["wb_a8_obs_e2"]:.3f} (E2w {c8m["wb_z_vs_a8_e2w"]:.2f} sigma; fails E4).</text>'
    )
    svg.append("</svg>")
    out_path.write_text("\n".join(svg) + "\n", encoding="utf-8")


def write_summary_md(res: dict, out_path: Path) -> None:
    md = [
        "# A15 Generated Summary: Unifying QI's Acceleration Rule & Bound-System Criterion",
        "",
        "## 1. Master 9 x 4 Hard-Constraint Unification Matrix (+ Unscored Diagnostics)",
        "",
        "| Candidate | E1 Planets | E2 SPARC (`RMS`) | E3 Gaia WBs (`gamma = g/g_N`) | E4 Outer GCs (`Pal14/4`) | Hard Pass (/4) | Pioneer 40 AU | Proxima circ (`z`) | JuMBOs (`dv_max`) |",
        "|---|---|---:|---:|---:|---:|---|---:|---:|",
    ]
    for r in res["unification_matrix"]:
        m = r["metrics"]
        sc_str = (
            f"{r['hard_constraints_passed_of_4']}/4"
            if r["non_excluded_of_4"] == r["hard_constraints_passed_of_4"]
            else f"{r['hard_constraints_passed_of_4']}/4 (+1 marg.)"
        )
        md.append(
            f"| {r['label']} | **{r['E1_solar_system']}** (`{m['saturn_delta_ar_ms2']:.1e}`) | "
            f"**{r['E2_sparc_galaxies']}** (`{m['sparc_rms_dex']:.3f}`) | "
            f"**{r['E3_gaia_wide_binaries']}** (`{m['wb_gamma_accel']:.2f}`) | "
            f"**{r['E4_outer_globular_clusters']}** (`{m['pal14_sigma_kms']:.2f}/{m['pal4_sigma_kms']:.2f}`) | "
            f"**{sc_str}** | "
            f"{r['D1_pioneer_40au']} | {r['D2_proxima_circular']} | {r['D3_trapezium_jumbos']} (`{m['jumbo_max_boost_ms']:.1f}`) |"
        )

    md.extend([
        "",
        "## 2. Solar System Ephemeris & Precession Audit (`C1` Published Eq. 8 vs `C5` Smooth `n = 2` Gate)",
        "",
        "| Body | `a (AU)` | `g_N (m/s^2)` | Iorio/Folkner bound `|Delta a_r|` | `C1` Eq. 8 `Delta a_r` (excess) | `C1` Precession (`''/cy`) | `C5` `n=2` `Delta a_r` |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ])
    c1_pl = res["solar_system"]["candidates"]["C1_qi_eq8_local"]["planets"]
    c5_pl = res["solar_system"]["candidates"]["C5_smooth_n2_gate"]["planets"]
    for r1, r5 in zip(c1_pl, c5_pl):
        md.append(
            f"| {r1['body']} | {r1['a_au']:.3f} | {r1['g_n_ms2']:.2e} | {r1['bound_ar_ms2']:.1e} | "
            f"**{r1['delta_ar_ms2']:.2e}** (`{r1['excess_ratio_ar']:.0f}x`) | {r1['precession_arcsec_cy']:+.4f} | "
            f"{r5['delta_ar_ms2']:.2e} |"
        )

    out_path.write_text("\n".join(md) + "\n", encoding="utf-8")


def run_all(write_outputs: bool = True) -> dict:
    rules_audit = audit_acceleration_prescriptions()
    ss_res = evaluate_solar_system_and_pioneer()
    prox_res = evaluate_proxima_centauri()
    jumbo_list, pearson_sha = load_pearson_2023_jumbos()
    jumbo_res = evaluate_jumbos_summary(jumbo_list)
    ext_res = evaluate_sparc_and_wide_binaries_and_gcs()
    matrix = build_unification_matrix(ss_res, prox_res, jumbo_res, ext_res)

    results = {
        "analysis_id": "A15",
        "constants": {
            "theta_2017_m": THETA_2017,
            "a_Q_2017_ms2": A_Q_2017,
            "g_ext_sun_ms2": G_EXT_SUN,
        },
        "data_sha256": {
            "pearson2023_2310.01231.tar.gz": pearson_sha,
        },
        "acceleration_prescriptions_audit": rules_audit,
        "solar_system": ss_res,
        "proxima_centauri": prox_res,
        "trapezium_jumbos": jumbo_res,
        "cross_regimes": ext_res,
        "unification_matrix": matrix,
    }

    if write_outputs:
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        (RESULTS_DIR / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        write_summary_md(results, RESULTS_DIR / "summary.md")
        write_fig1_solar_system_gap(ss_res, RESULTS_DIR / "fig-1-solar-system-ephemeris-gap.svg")
        write_fig2_proxima_and_jumbos(prox_res, jumbo_res, RESULTS_DIR / "fig-2-proxima-and-jumbos-audit.svg")
        write_fig3_unification_matrix(matrix, RESULTS_DIR / "fig-3-unification-truth-matrix.svg")
    return results


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.parse_args()
    res = run_all()
    best = max(r["hard_constraints_passed_of_4"] for r in res["unification_matrix"])
    print(f"A15 complete: 9 candidates x 4 hard constraints evaluated; max hard constraints passed = {best}/4.")


if __name__ == "__main__":
    main()
