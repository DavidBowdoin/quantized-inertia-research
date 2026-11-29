#!/usr/bin/env python3
"""A16: Outer-halo and Milky Way globular clusters as a test of Quantized Inertia.

Editorial analysis for the quantized-inertia-research archive.
Tests Mike McCulloch's authoritative QI formulas first:
  1. McCulloch (2017 dwarfs, Ap&SS 362, 57, Eq. 11) outer-edge circular-speed proxy
     applied to velocity dispersions, sigma_pred = (2 G M c^2 / Theta)^1/4, and
     McCulloch (2026-08-10 video, ByGvZscAGJ8) informal claim that globular clusters
     exhibit the same low-acceleration velocity plateau as galaxies without dark matter.
  2. Editorial spherical Jeans + exact Milgrom (1994) deep-limit virial completion of
     McCulloch (2017 SPARC, Eq. 8), g(r) = g_N(r) * sqrt(1 + a_Q / g_N(r)), evaluated
     across isotropic, Osipkov-Merritt radially anisotropic, and maximally radial
     Global Density Slope-Anisotropy Inequality (GDSAI) profiles, strictly using
     non-circular photometric stellar-population masses M_bar = Upsilon_V * L_V (plus
     direct HST star-count bounds for Pal 14, Pal 4, and NGC 2419).
  3. Editorial SPARC-calibrated QI (Theta_A1b = 1.37e27 m), Newtonian baryons-only,
     isolated MOND simple, MOND with Milky Way external field effect (EFE), and
     candidate A15 unified acceleration / bound-system rules.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import urllib.request
from pathlib import Path

import numpy as np
from scipy import integrate, interpolate, optimize, stats

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data"
RESULTS_DIR = HERE / "results"

# CODATA / IAU constants (matching 00-overview/equations.md and A1/A8/A11/A12)
C_LIGHT = 299_792_458.0            # m s^-1
G_NEWTON = 6.67430e-11             # m^3 kg^-1 s^-2
M_SUN = 1.98847e30                 # kg
PC_M = 3.0856775814913673e16       # m
KPC_M = 1.0e3 * PC_M               # m
ARCSEC_RAD = math.pi / (180.0 * 3600.0)

THETA_2017 = 8.8e26                # m (McCulloch 2017+ comoving diameter)
THETA_EARLY = 2.6e26               # m (McCulloch 2007-2016 2c/H scale, sensitivity)
THETA_A1B = 1.37e27                # m (A1b SPARC per-galaxy calibrated scale, editorial)

A_Q_2017 = 2.0 * C_LIGHT**2 / THETA_2017    # 2.042625e-10 m s^-2
A_Q_EARLY = 2.0 * C_LIGHT**2 / THETA_EARLY  # 6.913501e-10 m s^-2
A_Q_A1B = 2.0 * C_LIGHT**2 / THETA_A1B      # 1.312051e-10 m s^-2
A0_MOND = 1.20e-10                          # m s^-2 (canonical MOND scale)
PLUMMER_AP_OVER_RHM = math.sqrt(2.0 ** (2.0 / 3.0) - 1.0)  # 0.76642073: M(<r_hm) = 0.5 * M

BAUMGARDT_BASE = "https://people.smp.uq.edu.au/HolgerBaumgardt/globular/"
UA = {"User-Agent": "Mozilla/5.0 (compatible; quantized-inertia-research/1.0)"}

# Scarpa et al. (2007, The Messenger 128, 41) 6 globular clusters cited by McCulloch (2026-08-10)
SCARPA_2007_CLUSTERS = [
    "NGC_5139",  # omega Centauri
    "NGC_7078",  # M15
    "NGC_6171",  # M107
    "NGC_7099",  # M30
    "NGC_6341",  # M92
    "NGC_288",   # low-concentration comparison cluster in Scarpa 2007
]

# Ibata et al. (2011, ApJ 738, 186) Table 2 surface-brightness profile of NGC 2419
# Columns: (r_mean_arcsec, mu_V_uncorr, err_mu_V) with d = 87.5 kpc, E(B-V) = 0.08
NGC2419_IBATA_SBP = [
    (3.202, 19.652, 0.097),
    (7.735, 19.857, 0.062),
    (12.572, 20.019, 0.053),
    (17.495, 20.233, 0.048),
    (24.822, 20.740, 0.036),
    (34.924, 21.176, 0.044),
    (50.962, 22.159, 0.040),
    (71.989, 23.090, 0.036),
    (89.259, 23.740, 0.038),
    (113.743, 24.475, 0.038),
    (152.306, 25.365, 0.039),
    (212.092, 26.660, 0.057),
    (304.503, 27.879, 0.069),
    (402.642, 29.250, 0.123),
    (528.313, 30.991, 0.292),
]

# Ibata et al. (2011, ApJ 738, 186) Table 3 binned velocity dispersions of NGC 2419
# Sample A (157 clean members): (N, R_arcmin, sigma_kms, err_up, err_dn)
NGC2419_IBATA_SAMPLE_A = [
    (26, 0.343, 6.573, 1.413, 0.575),
    (26, 0.912, 3.816, 1.032, 0.467),
    (26, 1.340, 2.645, 0.826, 0.378),
    (26, 1.978, 2.662, 0.731, 0.454),
    (26, 2.613, 0.997, 0.576, 0.549),
    (27, 5.068, 0.756, 0.436, 0.318),
]
# Sample A+B (166 members including 9 metal-poor velocity-wing stars)
NGC2419_IBATA_SAMPLE_AB = [
    (27, 0.352, 7.061, 1.420, 0.698),
    (27, 0.920, 3.778, 1.002, 0.443),
    (27, 1.355, 3.896, 1.079, 0.504),
    (27, 2.011, 3.109, 0.779, 0.486),
    (27, 2.625, 1.994, 0.664, 0.651),
    (31, 5.226, 1.295, 0.683, 0.381),
]


# ---------------------------------------------------------------------------
# 1. Acceleration laws and Milky Way external field profile
# ---------------------------------------------------------------------------

def mw_external_acceleration(r_gc_kpc: float | np.ndarray) -> np.ndarray:
    """Realistic Milky Way gravitational acceleration g_ext(R_GC) in m s^-2.

    Anchored to:
      - Gaia EDR3 Solar System acceleration a_e = 2.32e-10 m s^-2 at R_0 = 8.178 kpc
        (effective v_eff = sqrt(a_e * R_0) = 242.0 km s^-1, including disc vertical/baryon
        enhancement in the midplane; Gaia Collaboration et al. 2021; Park et al. 2026)
      - Dehnen & Binney (1998) / McMillan (2017) / Ibata et al. (2011) outer halo rotation
        speed declining to ~187 km s^-1 at 95 kpc (giving g_ext(94.8 kpc) = 1.20e-11 m s^-2
        = 0.10 a_0, matching Ibata et al. 2011 p. 18).
    """
    r = np.asarray(r_gc_kpc, dtype=float)
    r_safe = np.maximum(r, 0.2)
    v_kms = np.where(
        r_safe <= 8.178,
        242.0 * (r_safe / 8.178) ** 0.04,
        242.0 * (1.0 + (r_safe - 8.178) / 35.0) ** (-0.197),
    )
    return (v_kms * 1.0e3) ** 2 / (r_safe * KPC_M)


def accel_boost_law(
    g_n: np.ndarray | float,
    law: str,
    g_ext: float = 0.0,
    e_bind_norm: float = -1.0,
) -> np.ndarray:
    """Return total inward acceleration g_tot(g_N) in m s^-2 for spherical Jeans / orbit balance.

    Models:
      - 'newton': g_tot = g_N
      - 'qi_eq8_2017': McCulloch (2017 Eq. 8), g_N * sqrt(1 + a_Q / g_N), Theta = 8.8e26 m
      - 'qi_eq8_early': same with pre-2017 Theta = 2.6e26 m (sensitivity)
      - 'qi_eq8_a1b': editorial SPARC-calibrated Theta = 1.37e27 m
      - 'qi_exact_eq6': editorial exact solution of 2017 Eq. 6 (MOND simple at a_Q_2017)
      - 'qi_additive_2010': McCulloch (2010 Eq. 4 / 2025 Eq. 6), g_N + a_Q_2017
      - 'mond_iso': isolated MOND simple, 0.5*g_N + sqrt(0.25*g_N^2 + g_N*a0)
      - 'mond_efe': analytic QUMOND/AQUAL-like EFE simple interpolation with g_ext
      - 'qi_efe_r1': editorial formalisation of McCulloch's global/per-interaction Galactic
        acceleration rule (R1/R5): total acceleration entering m_i is |a_int| + g_ext + a_Q
        in Eq. 6 -> g_tot = g_N / (1 - a_Q / (g_N + g_ext + a_Q)) = g_N * (1 + a_Q / (g_N + g_ext))
      - 'qi_highg_gate2': editorial smooth quadratic high-g_N suppression (Gine-Luciano-like
        or Solar-System-safe gate where residual delta_g ~ a_Q^2 / g_N at g_N >> a_Q, while
        recovering sqrt(g_N * a_Q) at g_N << a_Q): g_tot = (g_N^4 + (g_N * a_Q)^2)^(1/4)
      - 'qi_unbound_only': McCulloch (2007/2008) strict bound-orbit exemption (E < 0 -> g_N)
    """
    gn = np.asarray(g_n, dtype=float)
    gn_pos = np.maximum(gn, 1.0e-30)

    if law == "newton":
        return gn.copy()
    if law == "qi_unbound_only":
        return gn.copy() if e_bind_norm < 0.0 else gn * np.sqrt(1.0 + A_Q_2017 / gn_pos)
    if law == "qi_eq8_2017":
        return gn * np.sqrt(1.0 + A_Q_2017 / gn_pos)
    if law == "qi_eq8_early":
        return gn * np.sqrt(1.0 + A_Q_EARLY / gn_pos)
    if law == "qi_eq8_a1b":
        return gn * np.sqrt(1.0 + A_Q_A1B / gn_pos)
    if law == "qi_exact_eq6":
        return 0.5 * gn + np.sqrt(0.25 * gn**2 + gn_pos * A_Q_2017)
    if law == "qi_additive_2010":
        return gn + A_Q_2017
    if law == "mond_iso":
        return 0.5 * gn + np.sqrt(0.25 * gn**2 + gn_pos * A0_MOND)
    if law == "mond_efe":
        # Standard 1D QUMOND/simple EFE interpolation (Famaey & McGaugh 2012; Chae et al. 2020)
        # Evaluates simple nu at sqrt((g_N/a0)^2 + (g_ext_N/a0)^2) where mu(e)*e = e_N -> e = g_ext/a0
        e = g_ext / A0_MOND
        e_n = e**2 / (1.0 + e) if e > 0.0 else 0.0
        y = np.sqrt((gn_pos / A0_MOND) ** 2 + e_n**2)
        nu = 0.5 + np.sqrt(0.25 + 1.0 / np.maximum(y, 1.0e-30))
        return gn * nu
    if law == "qi_efe_r1":
        # Exact solution of McCulloch's kinematical Eq. 6 with combined acceleration |a_tot| = a_int + g_ext:
        # m_i * a_int = m * g_N  with  m_i/m = 1 - a_Q / (a_int + g_ext + a_Q)
        # -> a_int^2 + (g_ext - g_N)*a_int - g_N*(g_ext + a_Q) = 0
        # Rationalised positive root: a_int = g_N + 2*g_N*a_Q / (g_N + g_ext + sqrt((g_N + g_ext)^2 + 4*g_N*a_Q)).
        denom = gn_pos + g_ext + np.sqrt((gn_pos + g_ext) ** 2 + 4.0 * gn_pos * A_Q_2017)
        return gn_pos + (2.0 * gn_pos * A_Q_2017) / np.maximum(denom, 1.0e-35)
    if law == "qi_highg_gate2":
        # Smooth fourth-root interpolation (MOND n=2 'standard'-like at a_Q_2017):
        # g_tot -> g_N + 0.5 * a_Q^2 / g_N at high g_N (suppressing high-g_N offset),
        # while g_tot -> sqrt(g_N * a_Q) in the deep low-acceleration limit!
        return (gn_pos**4 + (gn_pos * A_Q_2017) ** 2) ** 0.25
    raise ValueError(f"Unknown acceleration law: {law}")


def mcculloch_2017_dwarf_vcirc_kms(mass_msun: float | np.ndarray, a_scale: float = A_Q_2017) -> np.ndarray:
    """Authoritative McCulloch (2017 dwarfs, Eq. 11) outer-edge speed (G M a_scale)^(1/4) in km s^-1."""
    m_kg = np.asarray(mass_msun, dtype=float) * M_SUN
    return ((G_NEWTON * np.maximum(m_kg, 0.0) * a_scale) ** 0.25) / 1.0e3


def milgrom_1994_deep_virial_sigma_kms(mass_msun: float | np.ndarray, a_scale: float = A_Q_2017) -> np.ndarray:
    """Exact spherical virial global 1D LOS dispersion in the deep g = sqrt(g_N * a_scale) limit:
    sigma_los,vir = (sqrt(2) / 3) * (G M a_scale)^(1/4)  (Milgrom 1994, ApJ 429, 540).
    """
    return (math.sqrt(2.0) / 3.0) * mcculloch_2017_dwarf_vcirc_kms(mass_msun, a_scale=a_scale)


# ---------------------------------------------------------------------------
# 2. Spherical Plummer & King-Michie density profiles + Spherical Jeans solver
# ---------------------------------------------------------------------------

def plummer_Enclosed_and_density(r_m: np.ndarray, mass_kg: float, r_hm_m: float) -> tuple[np.ndarray, np.ndarray]:
    """Return 3D mass density rho(r) and enclosed mass M(r) for a Plummer sphere
    matched to 3D half-mass radius r_hm = a_P / sqrt(2^(2/3) - 1) -> a_P = 0.766421 * r_hm.
    """
    a_p = r_hm_m * PLUMMER_AP_OVER_RHM
    u2 = (r_m / a_p) ** 2
    rho = (3.0 * mass_kg / (4.0 * math.pi * a_p**3)) * (1.0 + u2) ** (-2.5)
    m_enc = mass_kg * (r_m**3) / ((r_m**2 + a_p**2) ** 1.5)
    return rho, m_enc


def _tapered_plummer_matched_rhm(
    r_pc: np.ndarray,
    mass_kg: float,
    rhm_pc: float,
    rt_pc: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Return tidally tapered Plummer density rho(r) [kg m^-3] and M(<r) [kg] solving for scale a_p
    so the tapered profile preserves exact 3D half-mass radius M(<rhm_pc) = 0.5 * mass_kg.
    """
    rt = max(rt_pc, 2.5 * rhm_pc)
    taper = np.exp(-((r_pc / rt) ** 4))

    def half_diff(ln_ap: float) -> float:
        ap = math.exp(ln_ap)
        prof = ((1.0 + (r_pc / ap) ** 2) ** (-2.5)) * taper
        mc = integrate.cumulative_trapezoid(4.0 * math.pi * r_pc**2 * prof, r_pc, initial=0.0)
        return float(np.interp(0.5 * mc[-1], mc, r_pc)) - rhm_pc

    ap_guess = rhm_pc * PLUMMER_AP_OVER_RHM
    lo, hi = math.log(0.2 * ap_guess), math.log(4.0 * ap_guess)
    if half_diff(lo) * half_diff(hi) < 0.0:
        ap = math.exp(optimize.brentq(half_diff, lo, hi, xtol=1.0e-4))
    else:
        ap = ap_guess

    prof = ((1.0 + (r_pc / ap) ** 2) ** (-2.5)) * taper
    r_m = r_pc * PC_M
    m_raw = integrate.cumulative_trapezoid(4.0 * math.pi * r_m**2 * prof, r_m, initial=0.0)
    sc = mass_kg / max(float(m_raw[-1]), 1.0e-30)
    return prof * sc, m_raw * sc


def king_twoscale_enclosed_and_density(
    r_pc: np.ndarray,
    mass_kg: float,
    rc_pc: float,
    rhm_pc: float,
    rt_pc: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Return 3D mass density rho(r) [kg m^-3] and enclosed mass M(r) [kg] matching BOTH
    a cluster's observed core radius rc_pc AND its 3D half-mass radius rhm_pc (plus tidal
    truncation at rt_pc).

    Why this matters: concentrated Milky Way globular clusters (e.g. 47 Tuc, M15, NGC 6171)
    have r_hm / r_c = 6-60, whereas a single-scale Plummer sphere fixes r_hm / r_c = 2.03,
    artificially flattening the core and underpredicting inner Newtonian dispersions.
    """
    rc = max(rc_pc, 0.03)
    rt = max(rt_pc, 2.5 * rhm_pc)
    if rhm_pc / rc <= 2.15:
        if rt_pc > 1.5 * rhm_pc and rt_pc < 25.0 * rhm_pc:
            return _tapered_plummer_matched_rhm(r_pc, mass_kg, rhm_pc, rt)
        return plummer_Enclosed_and_density(r_pc * PC_M, mass_kg, rhm_pc * PC_M)

    def half_r_diff(ln_rs: float) -> float:
        rs = math.exp(ln_rs)
        prof = ((1.0 + (r_pc / rc) ** 2) ** (-1.0)) * ((1.0 + (r_pc / rs) ** 2) ** (-0.85)) * np.exp(-((r_pc / rt) ** 4))
        m_c = integrate.cumulative_trapezoid(4.0 * math.pi * r_pc**2 * prof, r_pc, initial=0.0)
        return float(np.interp(0.5 * m_c[-1], m_c, r_pc)) - rhm_pc

    lo, hi = math.log(0.2 * rc), math.log(25.0 * rhm_pc)
    if half_r_diff(lo) * half_r_diff(hi) < 0.0:
        rs = math.exp(optimize.brentq(half_r_diff, lo, hi, xtol=1.0e-3))
    else:
        rs = rhm_pc

    prof = ((1.0 + (r_pc / rc) ** 2) ** (-1.0)) * ((1.0 + (r_pc / rs) ** 2) ** (-0.85)) * np.exp(-((r_pc / rt) ** 4))
    r_m = r_pc * PC_M
    m_raw = integrate.cumulative_trapezoid(4.0 * math.pi * r_m**2 * prof, r_m, initial=0.0)
    scale = mass_kg / max(float(m_raw[-1]), 1.0e-30)
    return prof * scale, m_raw * scale


def solve_spherical_jeans_profile(
    r_grid_pc: np.ndarray,
    nu_3d: np.ndarray,
    m_enc_kg: np.ndarray,
    R_eval_pc: np.ndarray,
    law: str,
    g_ext: float = 0.0,
    anisotropy: str = "isotropic",
    r_aniso_pc: float | None = None,
) -> np.ndarray:
    """Solve the spherical Jeans equation and Abel-project onto 1D line-of-sight dispersion sigma_los(R) [km/s].

    Spherical Jeans equation:
      d(nu * sigma_r^2)/dr + (2 * beta(r) / r) * (nu * sigma_r^2) = -nu(r) * g_tot(r)
    Solved exactly via integrating factor J(r) = exp(int 2*beta(r')/r' dr'):
      sigma_r^2(r) = (1 / (nu(r) * J(r))) * int_r^{r_max} nu(s) * J(s) * g_tot(s) ds.

    Anisotropy modes:
      - 'isotropic': beta(r) = 0 -> J(r) = 1
      - 'osipkov_merritt': beta(r) = r^2 / (r^2 + r_a^2) -> J(r) = 1 + (r / r_a)^2
      - 'gdsai_max_radial': beta(r) = clip(-0.5 * d ln nu / d ln r, 0.0, 0.98), respecting
        Ciotti & Morganti (2010) / Ibata et al. (2011 Eq. 10) Global Density Slope-Anisotropy Inequality.
    """
    r_m = r_grid_pc * PC_M
    g_n = G_NEWTON * m_enc_kg / np.maximum(r_m**2, 1.0)
    g_tot = accel_boost_law(g_n, law=law, g_ext=g_ext)

    if anisotropy == "isotropic":
        beta = np.zeros_like(r_grid_pc)
        j_fac = np.ones_like(r_grid_pc)
    elif anisotropy == "osipkov_merritt":
        if not r_aniso_pc or r_aniso_pc <= 0.0:
            raise ValueError("r_aniso_pc must be positive for osipkov_merritt")
        beta = (r_grid_pc**2) / (r_grid_pc**2 + r_aniso_pc**2)
        j_fac = 1.0 + (r_grid_pc / r_aniso_pc) ** 2
    elif anisotropy == "gdsai_max_radial":
        ln_r = np.log(r_grid_pc)
        ln_nu = np.log(np.maximum(nu_3d, 1.0e-300))
        dlnnu_dlnr = np.gradient(ln_nu, ln_r)
        beta = np.clip(-0.5 * dlnnu_dlnr, 0.0, 0.98)
        integ = integrate.cumulative_trapezoid(2.0 * beta / r_grid_pc, r_grid_pc, initial=0.0)
        j_fac = np.exp(np.clip(integ, -50.0, 50.0))
    else:
        raise ValueError(f"Unknown anisotropy: {anisotropy}")

    integrand = nu_3d * j_fac * g_tot
    # Tail integral from r to r_max via reverse cumulative trapezoid
    rev_int = integrate.cumulative_trapezoid(integrand[::-1], r_m[::-1], initial=0.0)[::-1]
    tail_int = -rev_int  # positive since dr_m[::-1] is negative
    denom = np.maximum(nu_3d * j_fac, 1.0e-300)
    sigma_r2 = np.maximum(tail_int / denom, 0.0)  # m^2 s^-2

    # Abel projection onto projected radii R_eval_pc:
    # Sigma(R) * sigma_los^2(R) = 2 * int_R^{r_max} (1 - beta(r) * R^2 / r^2) * nu(r) * sigma_r^2(r) * r / sqrt(r^2 - R^2) dr
    # Singularity at r = R is handled analytically by changing variable u = sqrt(r^2 - R^2), du = r dr / sqrt(r^2 - R^2)!
    nu_interp = interpolate.interp1d(r_grid_pc, nu_3d, kind="linear", bounds_error=False, fill_value=0.0)
    nusig_interp = interpolate.interp1d(r_grid_pc, nu_3d * sigma_r2, kind="linear", bounds_error=False, fill_value=0.0)
    beta_interp = interpolate.interp1d(r_grid_pc, beta, kind="linear", bounds_error=False, fill_value=beta[-1])

    r_max_pc = float(r_grid_pc[-1])
    sigma_los_kms = np.zeros(len(R_eval_pc), dtype=float)
    u_nodes = np.geomspace(1.0e-4, 1.0, 220)
    u_nodes = np.concatenate(([0.0], u_nodes))

    for idx, R_pc in enumerate(R_eval_pc):
        if R_pc >= 0.995 * r_max_pc:
            sigma_los_kms[idx] = 0.0
            continue
        u_max = math.sqrt(max(r_max_pc**2 - R_pc**2, 0.0))
        u = u_max * u_nodes
        r_eval = np.sqrt(R_pc**2 + u**2)
        nu_u = nu_interp(r_eval)
        nusig_u = nusig_interp(r_eval)
        beta_u = beta_interp(r_eval)
        proj_fac = 1.0 - beta_u * (R_pc**2) / np.maximum(r_eval**2, 1.0e-30)

        surf_dens = 2.0 * np.trapezoid(nu_u, u)
        if surf_dens <= 0.0:
            sigma_los_kms[idx] = 0.0
        else:
            num = 2.0 * np.trapezoid(proj_fac * nusig_u, u)
            sigma_los_kms[idx] = math.sqrt(max(num / surf_dens, 0.0)) / 1.0e3

    return sigma_los_kms


def global_aperture_sigma_kms(
    mass_msun: float,
    r_hm_pc: float,
    r_tidal_pc: float,
    law: str,
    g_ext: float = 0.0,
    r_ap_max_pc: float | None = None,
    anisotropy: str = "isotropic",
) -> dict[str, float]:
    """Compute global luminosity-weighted and aperture-weighted 1D LOS dispersion for a Plummer/truncated sphere."""
    r_max = max(r_tidal_pc * 1.5, 12.0 * r_hm_pc)
    r_grid = np.geomspace(max(0.01, 1.0e-3 * r_hm_pc), r_max, 380)
    if r_tidal_pc < 25.0 * r_hm_pc:
        rho, m_enc = _tapered_plummer_matched_rhm(r_grid, mass_msun * M_SUN, r_hm_pc, r_tidal_pc)
    else:
        rho, m_enc = plummer_Enclosed_and_density(r_grid * PC_M, mass_msun * M_SUN, r_hm_pc * PC_M)

    R_eval = np.geomspace(max(0.02, 2.0e-3 * r_hm_pc), 0.96 * min(r_tidal_pc * 1.25, r_max), 100)
    sig_R = solve_spherical_jeans_profile(
        r_grid_pc=r_grid,
        nu_3d=rho / M_SUN,
        m_enc_kg=m_enc,
        R_eval_pc=R_eval,
        law=law,
        g_ext=g_ext,
        anisotropy=anisotropy,
    )
    # Exact Abel-projected surface density weights 2*pi*R*Sigma(R) [Msun pc^-1]
    rho_msun_pc3 = rho * (PC_M**3 / M_SUN)
    rho_interp = interpolate.interp1d(r_grid, rho_msun_pc3, kind="linear", bounds_error=False, fill_value=0.0)
    u_nodes = np.concatenate(([0.0], np.geomspace(1.0e-4, 1.0, 180)))
    surf_dens = np.zeros_like(R_eval)
    for k, Rp in enumerate(R_eval):
        umax = math.sqrt(max(r_grid[-1] ** 2 - Rp**2, 0.0))
        u = umax * u_nodes
        surf_dens[k] = 2.0 * np.trapezoid(rho_interp(np.sqrt(Rp**2 + u**2)), u)
    surf_w = 2.0 * math.pi * R_eval * surf_dens

    w_tot = np.trapezoid(surf_w, R_eval)
    sig_global = math.sqrt(np.trapezoid(surf_w * sig_R**2, R_eval) / max(w_tot, 1.0e-30))
    sig_rh = float(np.interp(r_hm_pc * PLUMMER_AP_OVER_RHM, R_eval, sig_R))

    if r_ap_max_pc is not None:
        mask = R_eval <= r_ap_max_pc
        if np.count_nonzero(mask) >= 3:
            w_ap = np.trapezoid(surf_w[mask], R_eval[mask])
            sig_ap = math.sqrt(np.trapezoid(surf_w[mask] * sig_R[mask] ** 2, R_eval[mask]) / max(w_ap, 1.0e-30))
        else:
            sig_ap = float(sig_R[0])
    else:
        sig_ap = sig_global

    return {"sigma_global_kms": sig_global, "sigma_ap_kms": sig_ap, "sigma_at_rh_kms": sig_rh}


# ---------------------------------------------------------------------------
# 3. Data loaders (with automatic download if missing) & SHA-256 verification
# ---------------------------------------------------------------------------

def ensure_baumgardt_files() -> dict[str, str]:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    needed = ["combined_table.txt", "veldis.html", "rv.dat"]
    hashes: dict[str, str] = {}
    for fname in needed:
        fpath = DATA_DIR / fname
        if not fpath.exists() or fpath.stat().st_size < 1000:
            req = urllib.request.Request(BAUMGARDT_BASE + fname, headers=UA)
            with urllib.request.urlopen(req, timeout=45) as resp:
                fpath.write_bytes(resp.read())
        hashes[fname] = hashlib.sha256(fpath.read_bytes()).hexdigest()
    return hashes


_CLUSTER_ALIASES = {
    "2MS-GC02": "2MASS-GC02",
    "Pat_126": "Patchick_126",
    "Sgr_2": "Sagittarius_II",
}


def norm_cluster_name(name: str) -> str:
    s = re.sub(r"[\s_]+", "_", name.strip())
    return _CLUSTER_ALIASES.get(s, s)


def load_baumgardt_catalogue() -> dict[str, dict]:
    """Parse Baumgardt v4 combined_table.txt, recovering non-circular extinction-corrected L_V."""
    lines = (DATA_DIR / "combined_table.txt").read_text(encoding="utf-8", errors="replace").splitlines()
    clusters: dict[str, dict] = {}
    for ln in lines:
        if not ln.strip() or ln.lstrip().startswith("#"):
            continue
        p = ln.split()
        if len(p) < 32:
            continue
        cid = norm_cluster_name(p[0])
        r_sun = float(p[3])
        r_gc = float(p[5])
        n_rv = int(p[7])
        n_pm = int(p[8])
        mass_dyn = float(p[9])
        dm_dyn = float(p[10])
        v_mag = float(p[11])
        ml_v_dyn = float(p[13])
        rc_pc = float(p[15])
        rhl_pc = float(p[16])
        rhm_pc = float(p[17])
        rt_pc = float(p[18])
        sig0 = float(p[30])
        # Non-circular photometric V-band luminosity L_V [L_sun]:
        # Baumgardt defines column 14 as M_dyn / L_V (using literature E(B-V) and V_tot),
        # so Mass_dyn / (M/L_V)_dyn recovers exact extinction-corrected L_V independent of dynamics!
        if ml_v_dyn > 0.0 and mass_dyn > 0.0:
            l_v = mass_dyn / ml_v_dyn
        else:
            l_v = 10.0 ** (0.4 * (4.83 - (v_mag - 5.0 * math.log10(r_sun * 1.0e3) + 5.0)))
        clusters[cid] = {
            "id": cid,
            "r_sun_kpc": r_sun,
            "r_gc_kpc": r_gc,
            "n_rv": n_rv,
            "n_pm": n_pm,
            "mass_dyn_msun": mass_dyn,
            "err_mass_dyn_msun": dm_dyn,
            "v_mag": v_mag,
            "ml_v_dyn": ml_v_dyn,
            "l_v_lsun": l_v,
            "rc_pc": rc_pc,
            "rhl_pc": rhl_pc,
            "rhm_pc": rhm_pc,
            "rt_pc": rt_pc,
            "sig0_kms": sig0,
            "g_ext_ms2": float(mw_external_acceleration(r_gc)),
        }
    return clusters


def load_baumgardt_profiles(clusters: dict[str, dict]) -> dict[str, list[dict]]:
    """Parse all 2,095 radial velocity & PM dispersion bins from veldis.html (with N_star)
    and cross-check row count against rv.dat.
    """
    html = (DATA_DIR / "veldis.html").read_text(encoding="utf-8", errors="replace")
    row_re = re.compile(
        r"(?:<tr>\s*)+<td[^>]*>(?:<b>)?([^<]*)(?:</b>)?</td>\s*"
        r"<td[^>]*>\s*([0-9.]+)\s*</td>\s*"
        r"<td[^>]*>\s*([0-9]*)\s*</td>\s*"
        r"<td[^>]*>\s*([0-9.]+)\s*</td>\s*"
        r"<td[^>]*>\s*([0-9.]+)\s*</td>\s*"
        r"<td[^>]*>\s*([0-9.]+)\s*</td>\s*"
        r"<td[^>]*>\s*([A-Za-z0-9_+.-]+)\s*</td>",
        re.S,
    )
    profiles: dict[str, list[dict]] = {}
    current_cid: str | None = None
    n_parsed = 0
    for m in row_re.finditer(html):
        raw_name = m.group(1).replace("&nbsp;", "").strip()
        if raw_name:
            current_cid = norm_cluster_name(raw_name)
        if not current_cid:
            continue
        r_arcsec = float(m.group(2))
        n_star = int(m.group(3)) if m.group(3) else 0
        sigma = float(m.group(4))
        err_up = float(m.group(5))
        err_dn = float(m.group(6))
        obs_type = m.group(7).strip()
        cinfo = clusters.get(current_cid)
        r_pc = r_arcsec * ARCSEC_RAD * (cinfo["r_sun_kpc"] * 1.0e3) if cinfo else float("nan")
        profiles.setdefault(current_cid, []).append({
            "r_arcsec": r_arcsec,
            "r_pc": r_pc,
            "n_star": n_star,
            "sigma_kms": sigma,
            "err_up_kms": err_up,
            "err_dn_kms": err_dn,
            "err_sym_kms": 0.5 * (err_up + err_dn),
            "type": obs_type,
        })
        n_parsed += 1

    rv_lines = [ln for ln in (DATA_DIR / "rv.dat").read_text().splitlines() if ln.strip()]
    assert n_parsed == len(rv_lines), f"Row mismatch: veldis.html={n_parsed} vs rv.dat={len(rv_lines)}"
    return profiles


# ---------------------------------------------------------------------------
# 4. Finite-sample Monte Carlo dispersion test (Gentile et al. 2010 / Frank et al. 2012)
# ---------------------------------------------------------------------------

def finite_sample_mc_tail(
    sigma_true_kms: float,
    sigma_obs_kms: float,
    n_stars: int,
    vel_err_kms: float = 0.28,
    n_draws: int = 20_000,
    seed: int = 20261129,
) -> dict[str, float]:
    """Simulate n_stars stars drawn from N(0, sigma_true^2 + vel_err^2) and recover intrinsic
    dispersion via noise-subtracted sample-variance estimator, returning P(sigma_mock <= sigma_obs)
    and 16-84% mock interval (testing finite-N downward sampling tails directly on sigma_los,
    with higher power against variance inflation than Gentile et al. 2010's shifted-mean KS statistic).
    """
    rng = np.random.default_rng(seed)
    tot_sd = math.sqrt(sigma_true_kms**2 + vel_err_kms**2)
    v = rng.normal(0.0, tot_sd, size=(n_draws, n_stars))
    # Sample variance around sample mean, minus measurement error variance (clipped at 0)
    s2 = np.var(v, axis=1, ddof=1) - vel_err_kms**2
    sig_hat = np.sqrt(np.maximum(s2, 0.0))
    p_le = float(np.mean(sig_hat <= sigma_obs_kms))
    q16, q50, q84 = np.percentile(sig_hat, [16.0, 50.0, 84.0])
    return {
        "sigma_true_kms": sigma_true_kms,
        "mock_median_kms": float(q50),
        "mock_p16_kms": float(q16),
        "mock_p84_kms": float(q84),
        "p_mock_le_obs": p_le,
    }


# ---------------------------------------------------------------------------
# 5. NGC 2419 full surface-brightness deprojection & Jeans profile fit
# ---------------------------------------------------------------------------

def build_ngc2419_deprojected_profile() -> dict:
    """Fit a smooth multi-component analytical surface-brightness profile (King-like core + outer halo)
    to Ibata et al. (2011) Table 2 (d = 87.5 kpc, E(B-V) = 0.08, A_V = 0.248, M_V,sun = 4.83)
    and Abel-invert to 3D luminosity density j_V(r) [L_sun pc^-3] and enclosed L_V(r).
    """
    d_pc = 87_500.0
    pc_per_arcsec = d_pc * ARCSEC_RAD  # 0.424212 pc / arcsec (25.453 pc / arcmin)
    a_v = 3.1 * 0.08                   # 0.248 mag

    R_arcsec = np.array([row[0] for row in NGC2419_IBATA_SBP], dtype=float)
    mu_v = np.array([row[1] for row in NGC2419_IBATA_SBP], dtype=float)
    err_mu = np.array([row[2] for row in NGC2419_IBATA_SBP], dtype=float)
    R_pc = R_arcsec * pc_per_arcsec

    # Convert surface brightness mu_V [mag arcsec^-2] to I_V [L_sun pc^-2]:
    # A 1 pc^2 patch at d = 10 pc subtends (206264.806 / 10)^2 arcsec^2, so m_V(1 L_sun/pc^2)
    # = M_V,sun + 2.5 * log10(206264.806^2 / 100) = 4.83 + 21.5721 = 26.4021 mag arcsec^-2.
    mu_sun_v = 4.83 + 21.5721
    I_obs = 10.0 ** (-0.4 * (mu_v - a_v - mu_sun_v))
    frac_err = 0.4 * math.log(10.0) * err_mu

    # Double softened power-law / King-Plummer 3D density sum (exact analytic projection & M(r)):
    # j_3d(r) = sum_{k=1}^2 j_k * (1 + (r / a_k)^2)^(-gamma_k / 2) * exp(-(r / r_t)^4)
    # Fit in log I_V(R) across all 15 annuli!
    r_grid = np.geomspace(0.05, 360.0, 420)
    u_nodes = np.concatenate(([0.0], np.geomspace(1.0e-4, 1.0, 200)))

    def project_3d_to_2d(params: np.ndarray, R_eval: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        ln_j1, ln_a1, g1, ln_j2, ln_a2, g2, ln_rt = params
        j1, a1 = math.exp(ln_j1), math.exp(ln_a1)
        j2, a2 = math.exp(ln_j2), math.exp(ln_a2)
        rt = math.exp(ln_rt)
        j_r = (
            j1 * (1.0 + (r_grid / a1) ** 2) ** (-0.5 * g1)
            + j2 * (1.0 + (r_grid / a2) ** 2) ** (-0.5 * g2)
        ) * np.exp(-((r_grid / rt) ** 4))
        j_interp = interpolate.interp1d(r_grid, j_r, kind="linear", bounds_error=False, fill_value=0.0)
        I_mod = np.zeros_like(R_eval)
        for i, Rp in enumerate(R_eval):
            umax = math.sqrt(max(r_grid[-1] ** 2 - Rp**2, 0.0))
            u = umax * u_nodes
            I_mod[i] = 2.0 * np.trapezoid(j_interp(np.sqrt(Rp**2 + u**2)), u)
        l_enc = integrate.cumulative_trapezoid(4.0 * math.pi * r_grid**2 * j_r, r_grid, initial=0.0)
        return I_mod, j_r, l_enc

    def resid(params: np.ndarray) -> np.ndarray:
        I_mod, _, _ = project_3d_to_2d(params, R_pc)
        return (np.log(np.maximum(I_mod, 1.0e-30)) - np.log(I_obs)) / frac_err

    p0 = np.array([math.log(35.0), math.log(10.5), 4.2, math.log(1.5), math.log(28.0), 5.6, math.log(250.0)])
    bounds = (
        [math.log(0.1), math.log(2.0), 2.5, math.log(1.0e-3), math.log(8.0), 3.2, math.log(228.0)],
        [math.log(500.0), math.log(30.0), 8.0, math.log(100.0), math.log(120.0), 9.0, math.log(400.0)],
    )
    opt = optimize.least_squares(resid, p0, bounds=bounds, max_nfev=3000)
    I_fit, j_3d, l_enc = project_3d_to_2d(opt.x, R_pc)
    # Normalise total L_V exactly to Ibata et al. (2011) Table 1: M_#17 / (M/L)_#17 = 9.12e5 / 1.903 = 4.792e5 L_sun
    l_tot_raw = float(l_enc[-1])
    l_target = 9.12e5 / 1.903
    norm = l_target / l_tot_raw
    j_3d *= norm
    l_enc *= norm
    I_fit *= norm

    rms_mag = float(np.sqrt(np.mean((2.5 * np.log10(I_obs / I_fit)) ** 2)))
    r_half_3d = float(np.interp(0.5 * l_target, l_enc, r_grid))
    return {
        "d_kpc": 87.5,
        "r_gc_kpc": 95.93,
        "g_ext_ms2": float(mw_external_acceleration(95.93)),
        "l_tot_raw_lsun": l_tot_raw,
        "l_tot_lsun": l_target,
        "sbp_rms_mag": rms_mag,
        "r_half_3d_pc": r_half_3d,
        "r_grid_pc": r_grid,
        "j_3d_lsun_pc3": j_3d,
        "l_enc_lsun": l_enc,
        "R_sbp_pc": R_pc,
        "I_obs": I_obs,
        "I_fit": I_fit,
    }


def evaluate_ngc2419_models(deproj: dict) -> dict:
    """Evaluate Newtonian, Authoritative QI, Calibrated QI, MOND (iso & EFE), and A15 candidate
    laws on NGC 2419 across Sample A (6 bins), Sample A+B (6 bins), and Baumgardt v4 (3 bins),
    both at Ibata's stellar-population M/L_V = 1.903 and profiling M/L_V over [1.6, 3.0] and [0.1, 3.5].
    """
    pc_per_arcmin = 87_500.0 * (math.pi / (180.0 * 60.0))  # 25.4527 pc/arcmin
    R_A_pc = np.array([b[1] * pc_per_arcmin for b in NGC2419_IBATA_SAMPLE_A])
    sig_A = np.array([b[2] for b in NGC2419_IBATA_SAMPLE_A])
    eu_A = np.array([b[3] for b in NGC2419_IBATA_SAMPLE_A])
    ed_A = np.array([b[4] for b in NGC2419_IBATA_SAMPLE_A])

    R_AB_pc = np.array([b[1] * pc_per_arcmin for b in NGC2419_IBATA_SAMPLE_AB])
    sig_AB = np.array([b[2] for b in NGC2419_IBATA_SAMPLE_AB])
    eu_AB = np.array([b[3] for b in NGC2419_IBATA_SAMPLE_AB])
    ed_AB = np.array([b[4] for b in NGC2419_IBATA_SAMPLE_AB])

    def asym_chi2(pred: np.ndarray, obs: np.ndarray, err_up: np.ndarray, err_dn: np.ndarray) -> float:
        err = np.where(pred >= obs, err_up, err_dn)
        return float(np.sum(((pred - obs) / err) ** 2))

    r_grid = deproj["r_grid_pc"]
    j_3d = deproj["j_3d_lsun_pc3"]
    l_enc = deproj["l_enc_lsun"]
    g_ext = deproj["g_ext_ms2"]
    r_a_ibata = 1.5 * 11.70  # 17.55 pc (Ibata Model #17 r_a = 1.5 r_c)

    R_curve_pc = np.geomspace(2.0, 220.0, 80)
    models = [
        ("newton", "osipkov_merritt", "Newtonian (Ibata #17 OM anisotropy)"),
        ("newton", "gdsai_max_radial", "Newtonian (GDSAI radial profile)"),
        ("newton", "isotropic", "Newtonian (isotropic)"),
        ("qi_eq8_2017", "isotropic", "QI Eq. 8 (Theta_0=8.8e26, isotropic)"),
        ("qi_eq8_2017", "osipkov_merritt", "QI Eq. 8 (Theta_0=8.8e26, Ibata OM anisotropy)"),
        ("qi_eq8_2017", "gdsai_max_radial", "QI Eq. 8 (Theta_0=8.8e26, GDSAI radial profile)"),
        ("qi_eq8_early", "osipkov_merritt", "QI Eq. 8 (early Theta=2.6e26, OM)"),
        ("qi_eq8_a1b", "osipkov_merritt", "Editorial calibrated QI (Theta_A1b, OM)"),
        ("qi_eq8_a1b", "gdsai_max_radial", "Editorial calibrated QI (Theta_A1b, GDSAI radial profile)"),
        ("mond_iso", "osipkov_merritt", "Isolated MOND simple (OM)"),
        ("mond_efe", "osipkov_merritt", "MOND + MW EFE (g_ext=0.10 a_0, OM)"),
        ("mond_efe", "gdsai_max_radial", "MOND + MW EFE (GDSAI radial profile)"),
        ("qi_efe_r1", "osipkov_merritt", "Editorial QI + Galactic R1/R5 cap (OM)"),
        ("qi_highg_gate2", "osipkov_merritt", "Editorial QI smooth high-g_N gate (OM)"),
    ]

    ml_fid = 1.903
    out_rows = {}
    curves = {"R_curve_pc": R_curve_pc.tolist()}
    ml_grid = np.linspace(0.10, 3.20, 63)

    for law, aniso, label in models:
        key = f"{law}__{aniso}"
        m_enc_fid = l_enc * ml_fid * M_SUN
        pred_A = solve_spherical_jeans_profile(
            r_grid, j_3d, m_enc_fid, R_A_pc, law=law, g_ext=g_ext, anisotropy=aniso, r_aniso_pc=r_a_ibata
        )
        pred_AB = solve_spherical_jeans_profile(
            r_grid, j_3d, m_enc_fid, R_AB_pc, law=law, g_ext=g_ext, anisotropy=aniso, r_aniso_pc=r_a_ibata
        )
        curve = solve_spherical_jeans_profile(
            r_grid, j_3d, m_enc_fid, R_curve_pc, law=law, g_ext=g_ext, anisotropy=aniso, r_aniso_pc=r_a_ibata
        )
        curves[key] = [round(float(x), 4) for x in curve]

        # Profile M/L_V over stellar-population range [1.6, 3.0] and unconstrained [0.1, 3.2]
        chi2_grid_A = []
        chi2_grid_AB = []
        for ml in ml_grid:
            pA = solve_spherical_jeans_profile(
                r_grid, j_3d, l_enc * ml * M_SUN, R_A_pc, law=law, g_ext=g_ext, anisotropy=aniso, r_aniso_pc=r_a_ibata
            )
            pAB = solve_spherical_jeans_profile(
                r_grid, j_3d, l_enc * ml * M_SUN, R_AB_pc, law=law, g_ext=g_ext, anisotropy=aniso, r_aniso_pc=r_a_ibata
            )
            chi2_grid_A.append(asym_chi2(pA, sig_A, eu_A, ed_A))
            chi2_grid_AB.append(asym_chi2(pAB, sig_AB, eu_AB, ed_AB))
        chi2_arr_A = np.array(chi2_grid_A)
        chi2_arr_AB = np.array(chi2_grid_AB)
        ssp_mask = (ml_grid >= 1.60) & (ml_grid <= 3.00)
        idx_ssp_A = int(np.argmin(chi2_arr_A[ssp_mask]))
        idx_free_A = int(np.argmin(chi2_arr_A))
        idx_ssp_AB = int(np.argmin(chi2_arr_AB[ssp_mask]))

        out_rows[key] = {
            "label": label,
            "law": law,
            "anisotropy": aniso,
            "pred_sampleA_fid_kms": [round(float(x), 3) for x in pred_A],
            "pred_outer_bin6_kms": round(float(pred_A[-1]), 3),
            "ratio_outer_bin6_vs_A": round(float(pred_A[-1] / sig_A[-1]), 2),
            "ratio_outer_bin6_vs_AB": round(float(pred_AB[-1] / sig_AB[-1]), 2),
            "chi2_fid_A": round(asym_chi2(pred_A, sig_A, eu_A, ed_A), 2),
            "chi2_fid_AB": round(asym_chi2(pred_AB, sig_AB, eu_AB, ed_AB), 2),
            "best_ssp_ml_A": round(float(ml_grid[ssp_mask][idx_ssp_A]), 2),
            "chi2_ssp_A": round(float(chi2_arr_A[ssp_mask][idx_ssp_A]), 2),
            "best_ssp_ml_AB": round(float(ml_grid[ssp_mask][idx_ssp_AB]), 2),
            "chi2_ssp_AB": round(float(chi2_arr_AB[ssp_mask][idx_ssp_AB]), 2),
            "best_free_ml_A": round(float(ml_grid[idx_free_A]), 2),
            "chi2_free_A": round(float(chi2_arr_A[idx_free_A]), 2),
        }

    # Also compute McCulloch (2017 dwarfs Eq. 11) circular-speed proxy & exact virial floor
    m_fid = deproj["l_tot_lsun"] * ml_fid
    mc17_vcirc = float(mcculloch_2017_dwarf_vcirc_kms(m_fid, A_Q_2017))
    vir_deep = float(milgrom_1994_deep_virial_sigma_kms(m_fid, A_Q_2017))

    return {
        "R_sampleA_pc": [round(float(x), 2) for x in R_A_pc],
        "obs_sampleA_kms": [round(float(x), 3) for x in sig_A],
        "err_up_A_kms": [round(float(x), 3) for x in eu_A],
        "err_dn_A_kms": [round(float(x), 3) for x in ed_A],
        "R_sampleAB_pc": [round(float(x), 2) for x in R_AB_pc],
        "obs_sampleAB_kms": [round(float(x), 3) for x in sig_AB],
        "mc17_vcirc_proxy_kms": round(mc17_vcirc, 3),
        "deep_qi_virial_sigma_kms": round(vir_deep, 3),
        "models": out_rows,
        "curves": curves,
    }


# ---------------------------------------------------------------------------
# 6. Benchmark diffuse outer-halo clusters (Pal 14, Pal 4, Pal 3, Crater, Eridanus, AM 1)
# ---------------------------------------------------------------------------

def evaluate_outer_halo_benchmarks(clusters: dict[str, dict], profiles: dict[str, list[dict]]) -> dict:
    """Detailed analysis of Palomar 14, Palomar 4, and the full R_GC > 50 kpc outer-halo sample."""
    # 1. Palomar 14 across all published mass & dispersion combinations
    c_p14 = clusters["Pal_14"]
    p14_masses = [
        ("jordi09_kroupa", 12_040.0, "Jordi+2009 HST Kroupa IMF (12,040 Msun)"),
        ("baumgardt_ssp18", c_p14["l_v_lsun"] * 1.80, f"Baumgardt L_V * 1.8 ({c_p14['l_v_lsun']*1.80:,.0f} Msun)"),
        ("jordi09_declining", 5_860.0, "Jordi+2009 depleted alpha=-1.0 IMF (5,860 Msun)"),
        ("jordi09_strict_2xhl", 4_400.0, "Jordi+2009 2 * M_obs(<r_hl) lower limit (4,400 Msun)"),
    ]
    p14_obs = [
        ("jordi09_clean16", 0.38, 0.12, 0.12, 16, 0.25, "Jordi+2009 clean 16 stars (0.38 +/- 0.12 km/s)"),
        ("jordi09_all17", 0.64, 0.15, 0.15, 17, 0.25, "Jordi+2009 all 17 stars incl. Star 15 (0.64 +/- 0.15 km/s)"),
        ("baumgardt_rv16", 0.71, 0.18, 0.14, 16, 0.25, "Baumgardt v4 16-star re-reduction (0.71 +0.18/-0.14 km/s)"),
    ]
    p14_results = []
    # 2.5 arcmin aperture at d = 73.58 kpc is 53.5 pc
    for m_key, m_msun, m_label in p14_masses:
        row = {
            "mass_key": m_key,
            "mass_msun": round(m_msun, 1),
            "mass_label": m_label,
            "g_int_rh_ms2": float(G_NEWTON * 0.5 * m_msun * M_SUN / (c_p14["rhm_pc"] * PC_M) ** 2),
            "g_ext_ms2": c_p14["g_ext_ms2"],
            "mc17_vcirc_2017_kms": round(float(mcculloch_2017_dwarf_vcirc_kms(m_msun, A_Q_2017)), 3),
            "mc17_vcirc_early_kms": round(float(mcculloch_2017_dwarf_vcirc_kms(m_msun, A_Q_EARLY)), 3),
            "virial_deep_qi_kms": round(float(milgrom_1994_deep_virial_sigma_kms(m_msun, A_Q_2017)), 3),
        }
        for law in ("newton", "qi_eq8_2017", "qi_eq8_a1b", "mond_iso", "mond_efe", "qi_efe_r1", "qi_highg_gate2"):
            ap = global_aperture_sigma_kms(
                mass_msun=m_msun,
                r_hm_pc=c_p14["rhm_pc"],
                r_tidal_pc=max(c_p14["rt_pc"], 140.0),  # Jordi+2009 / Sollima+2011 Jacobi radius ~ 140 pc
                law=law,
                g_ext=c_p14["g_ext_ms2"],
                r_ap_max_pc=53.5,
            )
            row[f"{law}_ap_kms"] = round(ap["sigma_ap_kms"], 3)
            row[f"{law}_glob_kms"] = round(ap["sigma_global_kms"], 3)
        row["mc_tails"] = {}
        for o_key, s_obs, _, _, n_st, verr, _ in p14_obs:
            row["mc_tails"][o_key] = {
                law: finite_sample_mc_tail(row[f"{law}_ap_kms"], s_obs, n_st, vel_err_kms=verr)
                for law in ("newton", "qi_eq8_2017", "qi_eq8_a1b", "mond_efe")
            }
        p14_results.append(row)

    # 2. Palomar 4 across Frank et al. (2012) mass bounds & Baumgardt v4
    c_p4 = clusters["Pal_4"]
    p4_masses = [
        ("frank12_kroupa_wd", 29_800.0, "Frank+2012 HST + WD mass (29,800 +/- 800 Msun)"),
        ("baumgardt_ssp18", c_p4["l_v_lsun"] * 1.80, f"Baumgardt L_V * 1.8 ({c_p4['l_v_lsun']*1.80:,.0f} Msun)"),
        ("frank12_declining", 20_100.0, "Frank+2012 depleted alpha=-1.0 mass (20,100 +/- 600 Msun)"),
        ("frank12_strict_gt055", 15_100.0, "Frank+2012 strict >0.55 Msun observed floor (15,100 Msun)"),
    ]
    p4_obs = [
        ("frank12_clean23", 0.87, 0.18, 0.18, 23, 0.35, "Frank+2012 clean 23 stars (0.87 +/- 0.18 km/s)"),
        ("frank12_all24", 1.15, 0.20, 0.20, 24, 0.35, "Frank+2012 all 24 stars incl. Star 12 (1.15 +/- 0.20 km/s)"),
        ("baumgardt_rv23", 0.88, 0.20, 0.17, 23, 0.35, "Baumgardt v4 23-star dispersion (0.88 +0.20/-0.17 km/s)"),
    ]
    p4_results = []
    # 100 arcsec aperture at d = 102.8 kpc is 49.8 pc
    for m_key, m_msun, m_label in p4_masses:
        row = {
            "mass_key": m_key,
            "mass_msun": round(m_msun, 1),
            "mass_label": m_label,
            "g_int_rh_ms2": float(G_NEWTON * 0.5 * m_msun * M_SUN / (c_p4["rhm_pc"] * PC_M) ** 2),
            "g_ext_ms2": c_p4["g_ext_ms2"],
            "mc17_vcirc_2017_kms": round(float(mcculloch_2017_dwarf_vcirc_kms(m_msun, A_Q_2017)), 3),
            "virial_deep_qi_kms": round(float(milgrom_1994_deep_virial_sigma_kms(m_msun, A_Q_2017)), 3),
        }
        for law in ("newton", "qi_eq8_2017", "qi_eq8_a1b", "mond_iso", "mond_efe", "qi_efe_r1", "qi_highg_gate2"):
            ap = global_aperture_sigma_kms(
                mass_msun=m_msun,
                r_hm_pc=c_p4["rhm_pc"],
                r_tidal_pc=c_p4["rt_pc"],
                law=law,
                g_ext=c_p4["g_ext_ms2"],
                r_ap_max_pc=49.8,
            )
            row[f"{law}_ap_kms"] = round(ap["sigma_ap_kms"], 3)
            row[f"{law}_glob_kms"] = round(ap["sigma_global_kms"], 3)
        row["mc_tails"] = {}
        for o_key, s_obs, _, _, n_st, verr, _ in p4_obs:
            row["mc_tails"][o_key] = {
                law: finite_sample_mc_tail(row[f"{law}_ap_kms"], s_obs, n_st, vel_err_kms=verr)
                for law in ("newton", "qi_eq8_2017", "qi_eq8_a1b", "mond_efe")
            }
        p4_results.append(row)

    # 3. Complete outer-halo R_GC > 50 kpc cluster table from Baumgardt v4
    outer_rows = []
    for cid, c in sorted(clusters.items(), key=lambda kv: -kv[1]["r_gc_kpc"]):
        if c["r_gc_kpc"] < 50.0:
            continue
        m_ssp = c["l_v_lsun"] * 1.80
        prof = profiles.get(cid, [])
        if prof:
            # Outer-most or single measured bin
            b_out = prof[-1]
            obs_sig = b_out["sigma_kms"]
            obs_eu, obs_ed = b_out["err_up_kms"], b_out["err_dn_kms"]
            r_obs_pc = b_out["r_pc"]
            n_st = b_out["n_star"]
            obs_src = f"rv.dat ({n_st} stars, R={r_obs_pc:.1f} pc)"
        else:
            obs_sig = c["sig0_kms"]
            obs_eu = obs_ed = max(0.25, 0.25 * obs_sig)
            r_obs_pc = c["rc_pc"]
            n_st = c["n_rv"]
            obs_src = f"combined_table sig0 (N_RV={n_st})"

        r_grid = np.geomspace(0.02, max(c["rt_pc"] * 1.3, 8.0 * c["rhm_pc"]), 340)
        rho, m_enc = king_twoscale_enclosed_and_density(r_grid, m_ssp * M_SUN, c["rc_pc"], c["rhm_pc"], c["rt_pc"])
        preds = {}
        for law in ("newton", "qi_eq8_2017", "qi_eq8_a1b", "mond_iso", "mond_efe", "qi_efe_r1", "qi_highg_gate2"):
            s_eval = solve_spherical_jeans_profile(
                r_grid, rho / M_SUN, m_enc, np.array([max(r_obs_pc, 0.2)]), law=law, g_ext=c["g_ext_ms2"]
            )[0]
            preds[law] = round(float(s_eval), 3)
        outer_rows.append({
            "id": cid,
            "r_gc_kpc": c["r_gc_kpc"],
            "l_v_lsun": round(c["l_v_lsun"], 1),
            "m_ssp18_msun": round(m_ssp, 1),
            "rhm_pc": c["rhm_pc"],
            "g_int_rh_over_aQ": round(
                (G_NEWTON * 0.5 * m_ssp * M_SUN / (c["rhm_pc"] * PC_M) ** 2) / A_Q_2017, 3
            ),
            "g_ext_over_aQ": round(c["g_ext_ms2"] / A_Q_2017, 3),
            "obs_sigma_kms": obs_sig,
            "obs_err_up_kms": obs_eu,
            "obs_err_dn_kms": obs_ed,
            "n_stars": n_st,
            "obs_source": obs_src,
            "mc17_vcirc_kms": round(float(mcculloch_2017_dwarf_vcirc_kms(m_ssp, A_Q_2017)), 3),
            "preds_jeans_kms": preds,
        })

    return {"palomar_14": p14_results, "palomar_4": p4_results, "outer_halo_gt50kpc": outer_rows}


# ---------------------------------------------------------------------------
# 7. Audit of Scarpa et al. (2007) 6 clusters & full 155-cluster Baumgardt population
# ---------------------------------------------------------------------------

def evaluate_population_and_scarpa(
    clusters: dict[str, dict],
    profiles: dict[str, list[dict]],
    upsilon_v: float = 1.80,
) -> dict:
    """Evaluate spherical Jeans predictions at every radial bin across all 155 Baumgardt clusters
    with measured dispersion profiles, using strictly photometric M_bar = upsilon_v * L_V.
    """
    laws = ["newton", "qi_eq8_2017", "qi_eq8_a1b", "mond_iso", "mond_efe", "qi_efe_r1", "qi_highg_gate2"]
    bin_records = []
    scarpa_summary = {}

    for cid, bins in sorted(profiles.items()):
        c = clusters.get(cid)
        if not c or c["l_v_lsun"] <= 0.0 or c["rhm_pc"] <= 0.0:
            continue
        m_bar = upsilon_v * c["l_v_lsun"]
        r_max = max(c["rt_pc"] * 1.5, max(b["r_pc"] for b in bins) * 2.0, 8.0 * c["rhm_pc"])
        r_grid = np.geomspace(max(0.008, min(0.15 * c["rc_pc"], 1.0e-3 * c["rhm_pc"])), r_max, 360)
        rho, m_enc = king_twoscale_enclosed_and_density(r_grid, m_bar * M_SUN, c["rc_pc"], c["rhm_pc"], c["rt_pc"])
        # Tracer 3D light profile uses 3D half-light radius ~ 1.33 * r_hl (accounting for mass segregation where r_hl < r_hm)
        rho_light, _ = king_twoscale_enclosed_and_density(
            r_grid, m_bar * M_SUN, c["rc_pc"], max(1.33 * c["rhl_pc"], 1.05 * c["rc_pc"]), c["rt_pc"]
        )

        R_pts = np.array([max(b["r_pc"], 0.02) for b in bins], dtype=float)
        # Local 3D/projected Newtonian acceleration proxy at R_pts from M(<r) at deprojected r = 1.30 * R
        r_3d_approx = 1.30 * R_pts
        m_at_r = np.interp(r_3d_approx, r_grid, m_enc)
        g_n_pts = G_NEWTON * m_at_r / (r_3d_approx * PC_M) ** 2
        # Peak Newtonian acceleration radius r_peak_pc (excluding inner harmonic core r < r_peak where g_N(r) -> 0 at r -> 0!)
        g_grid = G_NEWTON * m_enc / np.maximum((r_grid * PC_M) ** 2, 1.0)
        idx_peak = int(np.argmax(g_grid))
        g_peak = float(g_grid[idx_peak])
        r_peak_pc = float(r_grid[idx_peak])

        preds_by_law = {
            law: solve_spherical_jeans_profile(r_grid, rho_light / M_SUN, m_enc, R_pts, law=law, g_ext=c["g_ext_ms2"])
            for law in laws
        }
        mc17_vc = float(mcculloch_2017_dwarf_vcirc_kms(m_bar, A_Q_2017))

        for i, b in enumerate(bins):
            beyond_core_peak = bool(g_peak < A_Q_2017 or r_3d_approx[i] >= r_peak_pc)
            rec = {
                "cid": cid,
                "r_gc_kpc": c["r_gc_kpc"],
                "r_pc": float(R_pts[i]),
                "r_over_rhm": float(R_pts[i] / c["rhm_pc"]),
                "r_over_rt": float(R_pts[i] / max(c["rt_pc"], 1.0e-3)),
                "n_star": b["n_star"],
                "type": b["type"],
                "g_n_ms2": float(g_n_pts[i]),
                "beyond_core_peak": beyond_core_peak,
                "is_outer_low_gn": bool(g_n_pts[i] < A_Q_2017 and beyond_core_peak),
                "g_ext_ms2": c["g_ext_ms2"],
                "sigma_obs": b["sigma_kms"],
                "err_up": b["err_up_kms"],
                "err_dn": b["err_dn_kms"],
                "mc17_vcirc_kms": mc17_vc,
            }
            for law in laws:
                rec[f"pred_{law}"] = float(preds_by_law[law][i])
            bin_records.append(rec)

        if cid in SCARPA_2007_CLUSTERS:
            # Summarise outer low-acceleration bins outside the harmonic core (or outermost 3 bins if compact)
            low_idx = [i for i in range(len(bins)) if g_n_pts[i] < A_Q_2017 and (g_peak < A_Q_2017 or r_3d_approx[i] >= r_peak_pc)]
            use_idx = low_idx if low_idx else list(range(max(0, len(bins) - 3), len(bins)))
            obs_med = float(np.median([bins[i]["sigma_kms"] for i in use_idx]))
            scarpa_summary[cid] = {
                "r_gc_kpc": c["r_gc_kpc"],
                "g_ext_over_aQ": round(c["g_ext_ms2"] / A_Q_2017, 2),
                "m_bar_msun": round(m_bar, 0),
                "n_total_bins": len(bins),
                "n_low_gn_bins": len(low_idx),
                "outer_r_range_pc": [round(float(R_pts[use_idx[0]]), 2), round(float(R_pts[use_idx[-1]]), 2)],
                "outer_r_over_rt_max": round(float(R_pts[use_idx[-1]] / c["rt_pc"]), 3),
                "obs_outer_median_kms": round(obs_med, 3),
                "mc17_vcirc_kms": round(mc17_vc, 3),
                "pred_outer_median_kms": {
                    law: round(float(np.median([preds_by_law[law][i] for i in use_idx])), 3)
                    for law in laws
                },
            }

    # Summarise log10(sigma_obs / sigma_pred) and reduced chi^2 (with 0.06 dex structural/M-L floor) across regimes!
    def slice_stats(recs: list[dict]) -> dict:
        if not recs:
            return {"n_bins": 0, "n_clusters": 0}
        cids = sorted({r["cid"] for r in recs})
        obs = np.array([r["sigma_obs"] for r in recs])
        eu = np.array([r["err_up"] for r in recs])
        ed = np.array([r["err_dn"] for r in recs])
        out = {"n_bins": len(recs), "n_clusters": len(cids)}
        for law in laws:
            pred = np.array([max(r[f"pred_{law}"], 1.0e-4) for r in recs])
            log_res = np.log10(np.maximum(obs, 1.0e-4) / pred)  # negative = model overpredicts!
            err_dir = np.where(pred >= obs, eu, ed)
            # Include 15% velocity (~0.065 dex, ~30% mass/Plummer-shape) systematic floor in quadrature
            sig_tot = np.sqrt(err_dir**2 + (0.15 * pred) ** 2)
            chi2_sys = float(np.sum(((pred - obs) / np.maximum(sig_tot, 0.05)) ** 2))
            # Cluster-level median residual to prevent rich clusters with 50 bins dominating sparse ones
            cl_meds = [
                float(np.median([math.log10(max(r["sigma_obs"], 1e-4) / max(r[f"pred_{law}"], 1e-4))
                                 for r in recs if r["cid"] == c0]))
                for c0 in cids
            ]
            out[law] = {
                "median_log10_obs_over_pred": round(float(np.median(log_res)), 4),
                "cluster_median_log10_obs_over_pred": round(float(np.median(cl_meds)), 4),
                "iqr_log10": [round(float(np.percentile(log_res, 25)), 4), round(float(np.percentile(log_res, 75)), 4)],
                "chi2_with_15pct_sys": round(chi2_sys, 1),
                "chi2_per_bin": round(chi2_sys / len(recs), 3),
                "frac_overpredicted_gt_2sigma": round(
                    float(np.mean((pred - obs) / np.maximum(sig_tot, 0.05) > 2.0)), 4
                ),
            }
        return out

    slices = {
        "all_bins": slice_stats(bin_records),
        "all_bins_rv_only": slice_stats([r for r in bin_records if r["type"] == "RV"]),
        "low_gn_all": slice_stats([r for r in bin_records if r["is_outer_low_gn"]]),
        "low_gn_bound_interior_le_0p5rt": slice_stats(
            [r for r in bin_records if r["is_outer_low_gn"] and r["r_over_rt"] <= 0.5]
        ),
        "low_gn_bound_interior_rv_only": slice_stats(
            [
                r for r in bin_records
                if r["is_outer_low_gn"] and r["r_over_rt"] <= 0.5 and r["type"] == "RV" and r["cid"] != "NGC_2419"
            ]
        ),
        "low_gn_near_jacobi_gt_0p5rt": slice_stats(
            [r for r in bin_records if r["is_outer_low_gn"] and r["r_over_rt"] > 0.5]
        ),
        "outer_halo_rgc_gt_25kpc_low_gn": slice_stats(
            [r for r in bin_records if r["r_gc_kpc"] > 25.0 and r["is_outer_low_gn"]]
        ),
        "outer_halo_rgc_gt_50kpc_all": slice_stats(
            [r for r in bin_records if r["r_gc_kpc"] > 50.0]
        ),
        "inner_halo_rgc_lt_15kpc_low_gn_le_0p5rt": slice_stats(
            [r for r in bin_records if r["r_gc_kpc"] < 15.0 and r["is_outer_low_gn"] and r["r_over_rt"] <= 0.5]
        ),
    }

    # Binned GC acceleration plane (log10 g_N from -12.0 to -7.5, outside rising harmonic cores) for plotting
    edges = np.linspace(-11.8, -7.6, 15)
    binned_plane = []
    for k in range(len(edges) - 1):
        lo, hi = float(edges[k]), float(edges[k + 1])
        sub = [
            r for r in bin_records
            if lo <= math.log10(max(r["g_n_ms2"], 1.0e-30)) < hi and r["r_over_rt"] <= 0.5 and r["beyond_core_peak"]
        ]
        if len(sub) < 4:
            continue
        ratios_obs_newt = [r["sigma_obs"] / max(r["pred_newton"], 1.0e-3) for r in sub]
        ratios_qi_newt = [r["pred_qi_eq8_2017"] / max(r["pred_newton"], 1.0e-3) for r in sub]
        ratios_efe_newt = [r["pred_mond_efe"] / max(r["pred_newton"], 1.0e-3) for r in sub]
        ratios_r1_newt = [r["pred_qi_efe_r1"] / max(r["pred_newton"], 1.0e-3) for r in sub]
        binned_plane.append({
            "log10_gn_mid": round(0.5 * (lo + hi), 3),
            "n_bins": len(sub),
            "obs_over_newton_med": round(float(np.median(ratios_obs_newt)), 3),
            "obs_over_newton_p16": round(float(np.percentile(ratios_obs_newt, 16)), 3),
            "obs_over_newton_p84": round(float(np.percentile(ratios_obs_newt, 84)), 3),
            "qi_eq8_over_newton_med": round(float(np.median(ratios_qi_newt)), 3),
            "mond_efe_over_newton_med": round(float(np.median(ratios_efe_newt)), 3),
            "qi_r1_over_newton_med": round(float(np.median(ratios_r1_newt)), 3),
        })

    return {
        "upsilon_v_msun_lsun": upsilon_v,
        "n_clusters_evaluated": len({r["cid"] for r in bin_records}),
        "n_bins_evaluated": len(bin_records),
        "scarpa_2007_audit": scarpa_summary,
        "regime_slices": slices,
        "binned_gc_acceleration_plane": binned_plane,
    }


# ---------------------------------------------------------------------------
# 8. SVG Figure Generation (pure stdlib XML/SVG, publication-clean)
# ---------------------------------------------------------------------------

def _svg_escape(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def write_fig1_ngc2419_and_benchmarks(ngc2419: dict, bench: dict, out_path: Path) -> None:
    """Two-panel SVG: (a) NGC 2419 radial velocity dispersion profile vs Jeans models;
    (b) Outer-halo R_GC > 50 kpc clusters (observed vs Newtonian, MOND+EFE, QI Jeans, McCulloch 2017 proxy).
    """
    W, H = 960, 440
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        'font-family="Helvetica, Arial, sans-serif" font-size="11">',
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
    ]

    # Panel A: NGC 2419 radial profile (log10 R_pc in [0.5, 2.35], sigma in [0, 13.5])
    x0, y0, pw, ph = 62, 42, 395, 330
    lines.append(f'<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="#fafafa" stroke="#cccccc"/>')
    lines.append(f'<text x="{x0}" y="25" font-size="13" font-weight="bold" fill="#111">(a) NGC 2419 radial dispersion profile (R_GC = 96 kpc, g_ext = 0.06 a_Q)</text>')

    lx_min, lx_max = 0.5, 2.35
    sy_min, sy_max = 0.0, 13.5

    def px_a(r_pc: float) -> float:
        return x0 + (math.log10(r_pc) - lx_min) / (lx_max - lx_min) * pw

    def py_a(sig: float) -> float:
        return y0 + ph - (sig - sy_min) / (sy_max - sy_min) * ph

    for r_tick in (5, 10, 20, 50, 100, 200):
        tx = px_a(r_tick)
        lines.append(f'<line x1="{tx:.1f}" y1="{y0}" x2="{tx:.1f}" y2="{y0+ph}" stroke="#eeeeee"/>')
        lines.append(f'<text x="{tx:.1f}" y="{y0+ph+16}" text-anchor="middle" fill="#444">{r_tick}</text>')
    for s_tick in (0, 2, 4, 6, 8, 10, 12):
        ty = py_a(s_tick)
        lines.append(f'<line x1="{x0}" y1="{ty:.1f}" x2="{x0+pw}" y2="{ty:.1f}" stroke="#eeeeee"/>')
        lines.append(f'<text x="{x0-8}" y="{ty+4:.1f}" text-anchor="end" fill="#444">{s_tick}</text>')

    lines.append(f'<text x="{x0+pw/2:.1f}" y="{y0+ph+36}" text-anchor="middle" font-size="12" fill="#222">Projected radius R (pc)</text>')
    lines.append(f'<text x="18" y="{y0+ph/2:.1f}" text-anchor="middle" font-size="12" fill="#222" transform="rotate(-90 18 {y0+ph/2:.1f})">LOS dispersion σ_los (km s⁻¹)</text>')

    # McCulloch 2017 v_circ proxy horizontal dashed line (12.54 km/s)
    ymc = py_a(ngc2419["mc17_vcirc_proxy_kms"])
    lines.append(f'<line x1="{x0}" y1="{ymc:.1f}" x2="{x0+pw}" y2="{ymc:.1f}" stroke="#8b0000" stroke-width="1.5" stroke-dasharray="3,3"/>')
    lines.append(f'<text x="{x0+8}" y="{ymc-5:.1f}" font-size="10" fill="#8b0000">McCulloch 2017 outer-edge proxy (2GMc²/Θ₀)^¼ = {ngc2419["mc17_vcirc_proxy_kms"]:.1f} km/s</text>')

    R_c = ngc2419["curves"]["R_curve_pc"]
    curve_specs = [
        ("qi_eq8_2017__isotropic", "#d62728", "2.2", "none", "QI Eq. 8 Jeans (isotropic)"),
        ("qi_eq8_2017__osipkov_merritt", "#d62728", "2.0", "6,3", "QI Eq. 8 Jeans (Ibata OM)"),
        ("qi_eq8_2017__gdsai_max_radial", "#ff7f0e", "1.8", "2,2", "QI Eq. 8 (GDSAI radial)"),
        ("mond_efe__osipkov_merritt", "#9467bd", "1.8", "5,3", "MOND + EFE (OM)"),
        ("newton__osipkov_merritt", "#1f77b4", "2.3", "none", "Newtonian (Ibata #17 OM)"),
    ]
    for ckey, col, sw, dash, _ in curve_specs:
        vals = ngc2419["curves"][ckey]
        pts = " ".join(f"{px_a(r):.1f},{py_a(min(v, sy_max)):.1f}" for r, v in zip(R_c, vals) if 3.2 <= r <= 215.0)
        da = "" if dash == "none" else f' stroke-dasharray="{dash}"'
        lines.append(f'<polyline fill="none" stroke="{col}" stroke-width="{sw}"{da} points="{pts}"/>')

    # Plot Ibata Sample A+B (grey open squares) and Sample A (black filled circles)
    for r, s in zip(ngc2419["R_sampleAB_pc"], ngc2419["obs_sampleAB_kms"]):
        cx, cy = px_a(r), py_a(s)
        lines.append(f'<rect x="{cx-3.2:.1f}" y="{cy-3.2:.1f}" width="6.4" height="6.4" fill="none" stroke="#777" stroke-width="1.2"/>')
    for r, s, eu, ed in zip(ngc2419["R_sampleA_pc"], ngc2419["obs_sampleA_kms"], ngc2419["err_up_A_kms"], ngc2419["err_dn_A_kms"]):
        cx, cy = px_a(r), py_a(s)
        lines.append(f'<line x1="{cx:.1f}" y1="{py_a(s+eu):.1f}" x2="{cx:.1f}" y2="{py_a(max(0.0, s-ed)):.1f}" stroke="#111" stroke-width="1.4"/>')
        lines.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.6" fill="#111"/>')

    # Legend inside Panel A
    leg_x, leg_y = x0 + 168, y0 + 28
    lines.append(f'<rect x="{leg_x-6}" y="{leg_y-12}" width="220" height="106" fill="#ffffff" fill-opacity="0.9" stroke="#dddddd"/>')
    for idx, (_, col, sw, dash, lbl) in enumerate(curve_specs):
        ly = leg_y + idx * 16
        da = "" if dash == "none" else f' stroke-dasharray="{dash}"'
        lines.append(f'<line x1="{leg_x}" y1="{ly}" x2="{leg_x+22}" y2="{ly}" stroke="{col}" stroke-width="{sw}"{da}/>')
        lines.append(f'<text x="{leg_x+28}" y="{ly+3.5}" font-size="10" fill="#222">{_svg_escape(lbl)}</text>')
    ly_obs = leg_y + len(curve_specs) * 16
    lines.append(f'<circle cx="{leg_x+11}" cy="{ly_obs}" r="3.4" fill="#111"/>')
    lines.append(f'<text x="{leg_x+28}" y="{ly_obs+3.5}" font-size="10" fill="#222">Ibata+2011 Sample A (□ A+B)</text>')

    # Panel B: Outer-halo R_GC > 50 kpc clusters (bar/dot comparison on log or linear sigma)
    bx0, by0, bpw, bph = 525, 42, 405, 330
    lines.append(f'<rect x="{bx0}" y="{by0}" width="{bpw}" height="{bph}" fill="#fafafa" stroke="#cccccc"/>')
    lines.append(f'<text x="{bx0}" y="25" font-size="13" font-weight="bold" fill="#111">(b) Remote outer-halo GCs (R_GC &gt; 50 kpc: g_int, g_ext ≪ a_Q)</text>')

    # Select sparse outer-halo GCs (excluding massive NGC 2419 already in Panel A so y-axis [0, 5.8] resolves sub-km/s!)
    oh = [r for r in bench["outer_halo_gt50kpc"] if r["id"] != "NGC_2419"]
    ymax_b = 5.8

    def py_b(sig: float) -> float:
        return by0 + bph - (min(sig, ymax_b) / ymax_b) * bph

    for s_tick in (0, 1, 2, 3, 4, 5):
        ty = py_b(s_tick)
        lines.append(f'<line x1="{bx0}" y1="{ty:.1f}" x2="{bx0+bpw}" y2="{ty:.1f}" stroke="#eeeeee"/>')
        lines.append(f'<text x="{bx0-8}" y="{ty+4:.1f}" text-anchor="end" fill="#444">{s_tick}</text>')
    lines.append(f'<text x="{bx0-34}" y="{by0+bph/2:.1f}" text-anchor="middle" font-size="12" fill="#222" transform="rotate(-90 {bx0-34} {by0+bph/2:.1f})">Velocity dispersion σ_los (km s⁻¹)</text>')

    step = bpw / max(len(oh), 1)
    for idx, r in enumerate(oh):
        cx = bx0 + (idx + 0.5) * step
        lbl = r["id"].replace("_", " ")
        lines.append(f'<text x="{cx:.1f}" y="{by0+bph+16}" text-anchor="middle" font-size="10.5" fill="#222">{lbl}</text>')
        lines.append(f'<text x="{cx:.1f}" y="{by0+bph+29}" text-anchor="middle" font-size="9" fill="#666">{r["r_gc_kpc"]:.0f} kpc</text>')

        # Observed error bar + black circle (plus Jordi 2009 0.38 for Pal 14!)
        so, eu, ed = r["obs_sigma_kms"], r["obs_err_up_kms"], r["obs_err_dn_kms"]
        lines.append(f'<line x1="{cx-6:.1f}" y1="{py_b(so+eu):.1f}" x2="{cx-6:.1f}" y2="{py_b(max(0.0, so-ed)):.1f}" stroke="#111" stroke-width="1.5"/>')
        lines.append(f'<circle cx="{cx-6:.1f}" cy="{py_b(so):.1f}" r="4.0" fill="#111"/>')
        if r["id"] == "Pal_14":
            # Also mark Jordi+2009 clean 16-star 0.38 +/- 0.12 km/s
            lines.append(f'<line x1="{cx-13:.1f}" y1="{py_b(0.50):.1f}" x2="{cx-13:.1f}" y2="{py_b(0.26):.1f}" stroke="#444" stroke-width="1.3"/>')
            lines.append(f'<circle cx="{cx-13:.1f}" cy="{py_b(0.38):.1f}" r="3.5" fill="#fff" stroke="#111" stroke-width="1.4"/>')

        # Newtonian (blue square), MOND+EFE (purple triangle), QI Eq. 8 Jeans (red diamond), McCulloch 2017 v_circ (dark-red cross)
        pn = r["preds_jeans_kms"]["newton"]
        pm = r["preds_jeans_kms"]["mond_efe"]
        pq = r["preds_jeans_kms"]["qi_eq8_2017"]
        pvc = r["mc17_vcirc_kms"]

        lines.append(f'<rect x="{cx+1:.1f}" y="{py_b(pn)-3.2:.1f}" width="6.4" height="6.4" fill="#1f77b4"/>')
        lines.append(f'<polygon points="{cx+4.2:.1f},{py_b(pm)-4.2:.1f} {cx+0.4:.1f},{py_b(pm)+3.2:.1f} {cx+8.0:.1f},{py_b(pm)+3.2:.1f}" fill="#9467bd"/>')
        lines.append(f'<polygon points="{cx+4.2:.1f},{py_b(pq)-4.5:.1f} {cx+8.7:.1f},{py_b(pq):.1f} {cx+4.2:.1f},{py_b(pq)+4.5:.1f} {cx-0.3:.1f},{py_b(pq):.1f}" fill="#d62728"/>')
        yc = py_b(pvc)
        lines.append(f'<line x1="{cx+1:.1f}" y1="{yc-3.5:.1f}" x2="{cx+8:.1f}" y2="{yc+3.5:.1f}" stroke="#8b0000" stroke-width="1.6"/>')
        lines.append(f'<line x1="{cx+1:.1f}" y1="{yc+3.5:.1f}" x2="{cx+8:.1f}" y2="{yc-3.5:.1f}" stroke="#8b0000" stroke-width="1.6"/>')

    # Legend inside Panel B
    blx, bly = bx0 + 12, by0 + 18
    lines.append(f'<rect x="{blx-5}" y="{bly-11}" width="250" height="92" fill="#ffffff" fill-opacity="0.92" stroke="#dddddd"/>')
    b_items = [
        ("circle", "#111", "Observed σ_los (○ Pal 14 Jordi+09 0.38)"),
        ("rect", "#1f77b4", "Newtonian Jeans (Υ_V = 1.8 M☉/L☉)"),
        ("tri", "#9467bd", "MOND + MW EFE Jeans"),
        ("dia", "#d62728", "QI Eq. 8 spherical Jeans (no EFE)"),
        ("cross", "#8b0000", "McCulloch 2017 (2GMc²/Θ₀)^¼ proxy"),
    ]
    for i, (shp, col, txt) in enumerate(b_items):
        iy = bly + i * 16.5
        ix = blx + 7
        if shp == "circle":
            lines.append(f'<circle cx="{ix}" cy="{iy}" r="3.6" fill="{col}"/>')
        elif shp == "rect":
            lines.append(f'<rect x="{ix-3.2}" y="{iy-3.2}" width="6.4" height="6.4" fill="{col}"/>')
        elif shp == "tri":
            lines.append(f'<polygon points="{ix},{iy-4} {ix-3.8},{iy+3} {ix+3.8},{iy+3}" fill="{col}"/>')
        elif shp == "dia":
            lines.append(f'<polygon points="{ix},{iy-4.2} {ix+4.2},{iy} {ix},{iy+4.2} {ix-4.2},{iy}" fill="{col}"/>')
        else:
            lines.append(f'<line x1="{ix-3.5}" y1="{iy-3.5}" x2="{ix+3.5}" y2="{iy+3.5}" stroke="{col}" stroke-width="1.6"/>')
            lines.append(f'<line x1="{ix-3.5}" y1="{iy+3.5}" x2="{ix+3.5}" y2="{iy-3.5}" stroke="{col}" stroke-width="1.6"/>')
        lines.append(f'<text x="{blx+20}" y="{iy+3.5}" font-size="10" fill="#222">{_svg_escape(txt)}</text>')

    lines.append("</svg>")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_fig2_baumgardt_gc_rar(pop: dict, out_path: Path) -> None:
    """SVG of dispersion boost sigma / sigma_Newton vs internal acceleration log10(g_N)
    across the 155-cluster Baumgardt database (bound interiors r <= 0.5 r_t), comparing
    observed medians/16-84% against Newton, MOND+EFE, QI Eq. 8, and editorial QI+Galactic R1 cap.
    """
    W, H = 760, 420
    x0, y0, pw, ph = 72, 44, 650, 320
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        'font-family="Helvetica, Arial, sans-serif" font-size="11">',
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
        f'<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="#fafafa" stroke="#cccccc"/>',
        f'<text x="{x0}" y="26" font-size="13.5" font-weight="bold" fill="#111">'
        'Milky Way Globular Cluster Velocity-Dispersion Boost vs. Internal Acceleration (155 GCs, r ≤ 0.5 r_t)</text>',
    ]

    xmin, xmax = -11.8, -7.6
    ymin, ymax = 0.5, 3.6

    def px(lgn: float) -> float:
        return x0 + (lgn - xmin) / (xmax - xmin) * pw

    def py(rat: float) -> float:
        return y0 + ph - (min(max(rat, ymin), ymax) - ymin) / (ymax - ymin) * ph

    for xt in (-11.5, -11.0, -10.5, -10.0, -9.5, -9.0, -8.5, -8.0):
        tx = px(xt)
        lines.append(f'<line x1="{tx:.1f}" y1="{y0}" x2="{tx:.1f}" y2="{y0+ph}" stroke="#eeeeee"/>')
        lines.append(f'<text x="{tx:.1f}" y="{y0+ph+17}" text-anchor="middle" fill="#444">{xt:.1f}</text>')
    for yt in (0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5):
        ty = py(yt)
        lines.append(f'<line x1="{x0}" y1="{ty:.1f}" x2="{x0+pw}" y2="{ty:.1f}" stroke="#eeeeee"/>')
        lines.append(f'<text x="{x0-8}" y="{ty+4:.1f}" text-anchor="end" fill="#444">{yt:.1f}</text>')

    # Mark a_Q = 2.043e-10 m/s^2 (log10 = -9.690)
    xaq = px(math.log10(A_Q_2017))
    lines.append(f'<line x1="{xaq:.1f}" y1="{y0}" x2="{xaq:.1f}" y2="{y0+ph}" stroke="#d62728" stroke-dasharray="4,4" stroke-width="1.2"/>')
    lines.append(f'<text x="{xaq+5:.1f}" y="{y0+16}" font-size="10" fill="#d62728">a_Q = 2c²/Θ₀</text>')

    # Newtonian = 1.0 baseline
    lines.append(f'<line x1="{x0}" y1="{py(1.0):.1f}" x2="{x0+pw}" y2="{py(1.0):.1f}" stroke="#1f77b4" stroke-width="2.0"/>')

    bp = pop["binned_gc_acceleration_plane"]
    # Shaded 16-84% band of observed sigma / sigma_Newton
    upper = [f"{px(b['log10_gn_mid']):.1f},{py(b['obs_over_newton_p84']):.1f}" for b in bp]
    lower = [f"{px(b['log10_gn_mid']):.1f},{py(b['obs_over_newton_p16']):.1f}" for b in reversed(bp)]
    lines.append(f'<polygon points="{" ".join(upper + lower)}" fill="#111111" fill-opacity="0.12"/>')

    # Model median curves across bins
    for key, col, dash in (
        ("qi_eq8_over_newton_med", "#d62728", "none"),
        ("mond_efe_over_newton_med", "#9467bd", "6,3"),
        ("qi_r1_over_newton_med", "#ff7f0e", "3,3"),
    ):
        pts = " ".join(f"{px(b['log10_gn_mid']):.1f},{py(b[key]):.1f}" for b in bp)
        da = "" if dash == "none" else f' stroke-dasharray="{dash}"'
        lines.append(f'<polyline fill="none" stroke="{col}" stroke-width="2.3"{da} points="{pts}"/>')

    for b in bp:
        cx, cy = px(b["log10_gn_mid"]), py(b["obs_over_newton_med"])
        lines.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.0" fill="#111"/>')

    lines.append(f'<text x="{x0+pw/2:.1f}" y="{y0+ph+38}" text-anchor="middle" font-size="12" fill="#222">Internal Newtonian acceleration log₁₀(g_N / m s⁻²)   [photometric Υ_V = 1.8 M☉/L☉]</text>')
    lines.append(f'<text x="22" y="{y0+ph/2:.1f}" text-anchor="middle" font-size="12" fill="#222" transform="rotate(-90 22 {y0+ph/2:.1f})">Dispersion ratio σ_los / σ_Newton,Jeans</text>')

    lx, ly = x0 + 355, y0 + 20
    lines.append(f'<rect x="{lx-8}" y="{ly-12}" width="282" height="96" fill="#ffffff" fill-opacity="0.93" stroke="#dddddd"/>')
    items = [
        ("#111", "circle", "Observed Baumgardt v4 median (grey: 16–84%)"),
        ("#1f77b4", "solid", "Newtonian stellar-only baseline (ratio = 1)"),
        ("#d62728", "solid", "Published QI Eq. 8 Jeans (no EFE)"),
        ("#ff7f0e", "3,3", "Editorial QI + Galactic R1/R5 cap"),
        ("#9467bd", "6,3", "MOND + Milky Way EFE Jeans"),
    ]
    for i, (col, st, txt) in enumerate(items):
        iy = ly + i * 17
        if st == "circle":
            lines.append(f'<circle cx="{lx+11}" cy="{iy}" r="4.0" fill="{col}"/>')
        else:
            da = "" if st == "solid" else f' stroke-dasharray="{st}"'
            lines.append(f'<line x1="{lx}" y1="{iy}" x2="{lx+22}" y2="{iy}" stroke="{col}" stroke-width="2.2"{da}/>')
        lines.append(f'<text x="{lx+30}" y="{iy+3.5}" font-size="10.5" fill="#222">{_svg_escape(txt)}</text>')

    lines.append("</svg>")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_fig3_scarpa_audit(pop: dict, out_path: Path) -> None:
    """SVG auditing the 6 Scarpa et al. (2007) globular clusters cited by McCulloch (2026-08-10)."""
    W, H = 760, 390
    x0, y0, pw, ph = 72, 44, 650, 290
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        'font-family="Helvetica, Arial, sans-serif" font-size="11">',
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
        f'<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="#fafafa" stroke="#cccccc"/>',
        f'<text x="{x0}" y="26" font-size="13.5" font-weight="bold" fill="#111">'
        'Audit of Scarpa et al. (2007) Six Globular Clusters (Editorial Match to 10 Aug 2026 Video)</text>',
    ]

    sc = pop["scarpa_2007_audit"]
    order = [c for c in SCARPA_2007_CLUSTERS if c in sc]
    ymax = 3.2

    def py(rat: float) -> float:
        return y0 + ph - (min(max(rat, 0.0), ymax) / ymax) * ph

    for yt in (0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0):
        ty = py(yt)
        lines.append(f'<line x1="{x0}" y1="{ty:.1f}" x2="{x0+pw}" y2="{ty:.1f}" stroke="#eeeeee"/>')
        lines.append(f'<text x="{x0-8}" y="{ty+4:.1f}" text-anchor="end" fill="#444">{yt:.1f}</text>')

    lines.append(f'<line x1="{x0}" y1="{py(1.0):.1f}" x2="{x0+pw}" y2="{py(1.0):.1f}" stroke="#111" stroke-dasharray="4,3" stroke-width="1.3"/>')
    lines.append(f'<text x="22" y="{y0+ph/2:.1f}" text-anchor="middle" font-size="12" fill="#222" transform="rotate(-90 22 {y0+ph/2:.1f})">Outer-bin ratio σ_model / σ_obs (Baumgardt v4)</text>')

    step = pw / len(order)
    bar_specs = [
        ("newton", "#1f77b4", "Newtonian Jeans"),
        ("mond_efe", "#9467bd", "MOND + MW EFE"),
        ("qi_efe_r1", "#ff7f0e", "Editorial QI + Galactic R1"),
        ("qi_eq8_2017", "#d62728", "Published QI Eq. 8 (no EFE)"),
    ]
    bw = 16.0
    for idx, cid in enumerate(order):
        cx = x0 + (idx + 0.5) * step
        s = sc[cid]
        obs_v = s["obs_outer_median_kms"]
        lbl = cid.replace("_", " ")
        lines.append(f'<text x="{cx:.1f}" y="{y0+ph+18}" text-anchor="middle" font-size="11" font-weight="bold" fill="#222">{lbl}</text>')
        lines.append(f'<text x="{cx:.1f}" y="{y0+ph+32}" text-anchor="middle" font-size="9.5" fill="#555">g_ext = {s["g_ext_over_aQ"]:.1f} a_Q</text>')
        lines.append(f'<text x="{cx:.1f}" y="{y0+ph+45}" text-anchor="middle" font-size="9.5" fill="#555">σ_obs = {obs_v:.2f} km/s</text>')

        for j, (lkey, col, _) in enumerate(bar_specs):
            rat = s["pred_outer_median_kms"][lkey] / max(obs_v, 1.0e-3)
            bx = cx + (j - 2.0) * (bw + 2.0)
            by = py(rat)
            bh = (y0 + ph) - by
            lines.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{col}" fill-opacity="0.88"/>')

    lx, ly = x0 + 16, y0 + 16
    lines.append(f'<rect x="{lx-6}" y="{ly-10}" width="245" height="76" fill="#ffffff" fill-opacity="0.93" stroke="#dddddd"/>')
    for j, (_, col, lbl) in enumerate(bar_specs):
        iy = ly + j * 16.5
        lines.append(f'<rect x="{lx}" y="{iy-5}" width="14" height="10" fill="{col}"/>')
        lines.append(f'<text x="{lx+20}" y="{iy+3.5}" font-size="10.5" fill="#222">{_svg_escape(lbl)}</text>')

    lines.append("</svg>")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# 9. Summary Markdown & Main Entrypoint
# ---------------------------------------------------------------------------

def write_summary_md(res: dict, out_path: Path) -> None:
    ngc = res["ngc2419"]
    p14 = res["outer_halo_benchmarks"]["palomar_14"]
    p4 = res["outer_halo_benchmarks"]["palomar_4"]
    pop = res["population_upsilon_1p8"]

    md = [
        "# A16 Generated Summary: Globular Clusters in Quantized Inertia",
        "",
        "## 1. Palomar 14 (`R_GC = 68.6 kpc`, `g_ext = 0.09 a_Q`)",
        "",
        "| Mass benchmark | `M (Msun)` | McCulloch 2017 `v_circ` | Deep-QI virial | QI Eq. 8 Jeans (`<2.5'`) | Calib. QI (`A1b`) | MOND+EFE | Newton Jeans | `P(mock <= 0.38)` QI |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in p14:
        p_qi = r["mc_tails"]["jordi09_clean16"]["qi_eq8_2017"]["p_mock_le_obs"]
        md.append(
            f"| {r['mass_label']} | {r['mass_msun']:,.0f} | {r['mc17_vcirc_2017_kms']:.2f} | "
            f"{r['virial_deep_qi_kms']:.2f} | **{r['qi_eq8_2017_ap_kms']:.2f}** | "
            f"{r['qi_eq8_a1b_ap_kms']:.2f} | {r['mond_efe_ap_kms']:.2f} | {r['newton_ap_kms']:.2f} | {p_qi:.4f} |"
        )

    md += [
        "",
        "## 2. Palomar 4 (`R_GC = 104.1 kpc`, `g_ext = 0.05 a_Q`)",
        "",
        "| Mass benchmark | `M (Msun)` | McCulloch 2017 `v_circ` | Deep-QI virial | QI Eq. 8 Jeans (`<100''`) | Calib. QI (`A1b`) | MOND+EFE | Newton Jeans | `P(mock <= 0.87)` QI |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in p4:
        p_qi = r["mc_tails"]["frank12_clean23"]["qi_eq8_2017"]["p_mock_le_obs"]
        md.append(
            f"| {r['mass_label']} | {r['mass_msun']:,.0f} | {r['mc17_vcirc_2017_kms']:.2f} | "
            f"{r['virial_deep_qi_kms']:.2f} | **{r['qi_eq8_2017_ap_kms']:.2f}** | "
            f"{r['qi_eq8_a1b_ap_kms']:.2f} | {r['mond_efe_ap_kms']:.2f} | {r['newton_ap_kms']:.2f} | {p_qi:.4f} |"
        )

    md += [
        "",
        "## 3. NGC 2419 Radial Profile (`R_GC = 95.9 kpc`, `157` Sample A / `166` Sample A+B stars)",
        "",
        "| Model | Outer bin 6 (`129 pc`, obs `0.76 +0.44/-0.32`) | `chi^2` fid (`M/L=1.90`) A / A+B | Best SSP `M/L in [1.6,3.0]` (`chi^2` A) | Best free `M/L` (`chi^2` A) |",
        "|---|---:|---:|---:|---:|",
    ]
    for m in ngc["models"].values():
        md.append(
            f"| {m['label']} | {m['pred_outer_bin6_kms']:.2f} ({m['ratio_outer_bin6_vs_A']:.2f}x) | "
            f"{m['chi2_fid_A']:.1f} / {m['chi2_fid_AB']:.1f} | "
            f"{m['best_ssp_ml_A']:.2f} ({m['chi2_ssp_A']:.1f}) | "
            f"{m['best_free_ml_A']:.2f} ({m['chi2_free_A']:.1f}) |"
        )

    md += [
        "",
        "## 4. Baumgardt v4 Population Slices (`155` clusters, `2,095` radial bins, photometric `Upsilon_V = 1.8`)",
        "",
        "| Slice | Bins (GCs) | Newton `med log(obs/pred)` (`chi^2/N`) | Published QI Eq. 8 | Calib. QI (`A1b`) | MOND+EFE | Editorial QI+Gal R1 |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for skey, s in pop["regime_slices"].items():
        if s["n_bins"] == 0:
            continue
        md.append(
            f"| `{skey}` | {s['n_bins']} ({s['n_clusters']}) | "
            f"{s['newton']['median_log10_obs_over_pred']:+.3f} ({s['newton']['chi2_per_bin']:.2f}) | "
            f"**{s['qi_eq8_2017']['median_log10_obs_over_pred']:+.3f}** ({s['qi_eq8_2017']['chi2_per_bin']:.2f}) | "
            f"{s['qi_eq8_a1b']['median_log10_obs_over_pred']:+.3f} ({s['qi_eq8_a1b']['chi2_per_bin']:.2f}) | "
            f"{s['mond_efe']['median_log10_obs_over_pred']:+.3f} ({s['mond_efe']['chi2_per_bin']:.2f}) | "
            f"{s['qi_efe_r1']['median_log10_obs_over_pred']:+.3f} ({s['qi_efe_r1']['chi2_per_bin']:.2f}) |"
        )

    out_path.write_text("\n".join(md) + "\n", encoding="utf-8")


def run_all() -> dict:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    hashes = ensure_baumgardt_files()
    clusters = load_baumgardt_catalogue()
    profiles = load_baumgardt_profiles(clusters)

    ngc_deproj = build_ngc2419_deprojected_profile()
    ngc_res = evaluate_ngc2419_models(ngc_deproj)
    bench_res = evaluate_outer_halo_benchmarks(clusters, profiles)
    pop_1p8 = evaluate_population_and_scarpa(clusters, profiles, upsilon_v=1.80)

    # Sensitivity across photometric M/L_V priors (1.0 conservative floor, 1.5, 1.95 McCulloch K0, 2.2)
    upsilon_sensitivity = {}
    for ups in (1.00, 1.50, 1.80, 1.95, 2.20):
        sub_p = evaluate_population_and_scarpa(clusters, profiles, upsilon_v=ups)
        upsilon_sensitivity[f"{ups:.2f}"] = {
            "low_gn_bound_interior_le_0p5rt": sub_p["regime_slices"]["low_gn_bound_interior_le_0p5rt"],
            "outer_halo_rgc_gt_50kpc_all": sub_p["regime_slices"]["outer_halo_rgc_gt_50kpc_all"],
        }

    results = {
        "analysis_id": "A16",
        "constants": {
            "theta_2017_m": THETA_2017,
            "a_Q_2017_ms2": A_Q_2017,
            "theta_early_m": THETA_EARLY,
            "a_Q_early_ms2": A_Q_EARLY,
            "theta_a1b_m": THETA_A1B,
            "a_Q_a1b_ms2": A_Q_A1B,
            "a0_mond_ms2": A0_MOND,
        },
        "data_sha256": hashes,
        "catalogue_counts": {
            "combined_table_clusters": len(clusters),
            "veldis_profile_clusters": len(profiles),
            "veldis_profile_bins": sum(len(v) for v in profiles.values()),
        },
        "ngc2419_deprojection": {
            k: (v if abs(v) < 1.0e-4 else round(v, 4)) if isinstance(v, float) else v
            for k, v in ngc_deproj.items()
            if not isinstance(v, np.ndarray)
        },
        "ngc2419": ngc_res,
        "outer_halo_benchmarks": bench_res,
        "population_upsilon_1p8": pop_1p8,
        "upsilon_v_sensitivity": upsilon_sensitivity,
    }

    (RESULTS_DIR / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    write_summary_md(results, RESULTS_DIR / "summary.md")
    write_fig1_ngc2419_and_benchmarks(ngc_res, bench_res, RESULTS_DIR / "fig-1-ngc2419-and-outer-halo-benchmarks.svg")
    write_fig2_baumgardt_gc_rar(pop_1p8, RESULTS_DIR / "fig-2-baumgardt-gc-acceleration-plane.svg")
    write_fig3_scarpa_audit(pop_1p8, RESULTS_DIR / "fig-3-scarpa-2007-six-clusters-audit.svg")
    return results


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.parse_args()
    res = run_all()
    print(
        f"A16 complete: {res['catalogue_counts']['veldis_profile_clusters']} clusters, "
        f"{res['catalogue_counts']['veldis_profile_bins']} radial bins evaluated."
    )


if __name__ == "__main__":
    main()
