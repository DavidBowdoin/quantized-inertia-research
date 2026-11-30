#!/usr/bin/env python3
"""A12: External Field Effect (EFE) discriminator in SPARC rotation curves — QI vs MOND vs ΛCDM.

Needs numpy + scipy (see ../requirements.txt). Run from the repository root:

    .venv/bin/python -I 09-analysis/a12-sparc-efe/test_efe_sparc.py
    .venv/bin/python -I 09-analysis/a12-sparc-efe/efe_sparc.py

Tests Mike McCulloch's published no-EFE galaxy equation first (McCulloch 2017 Eq. 8 with
Theta_0 = 8.8e26 m; no external field effect as stated in McCulloch 2017 dwarfs p. 3,
McCulloch & Lucio 2019 pp. 5–6, and McCulloch 2024 p. L68), before comparing editorial
SPARC-calibrated Theta variants, isolated MOND simple, MOND with AQUAL/1D EFE, and the
opposite-sign environmental trend predicted in ΛCDM mocks (Paranjape & Sheth 2022).

Reuses the SPARC loader and SVG Plot helper of ../a1-sparc-rar-refit/rar_refit.py and
the per-galaxy nuisance-parameter model of ../a1b-sparc-per-galaxy/fit_galaxies.py.
Fetches Chae et al. (2021, arXiv:2109.04745, CC BY 4.0) and Chae et al. (2020/2021 Erratum,
arXiv:2009.11525) e-print tables into git-ignored data/ if not already cached.
"""
import argparse
import gzip
import hashlib
import io
import json
import math
import multiprocessing as mp
import re
import sys
import tarfile
import urllib.request
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.stats import kendalltau, pearsonr, spearmanr

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "a1-sparc-rar-refit"))
sys.path.insert(0, str(HERE.parent / "a1b-sparc-per-galaxy"))
import rar_refit as A1  # noqa: E402
import fit_galaxies as A1b  # noqa: E402

DATA = HERE / "data"
OUT = HERE / "results"
C = A1.C
KPC = A1.KPC
A0_CANON = 1.2e-10
AQ_LATE = A1.theta_to_a(A1.THETA_LATE)   # 2c^2 / 8.8e26 = 2.042625e-10 m s^-2
AQ_EARLY = A1.theta_to_a(A1.THETA_EARLY)

ARXIV_SOURCES = {
    "RCLSSr1.tex": ("https://arxiv.org/e-print/2109.04745", "RCLSSr1.tex"),
    "ms_r2.tex": ("https://arxiv.org/e-print/2009.11525", "ms_r2.tex"),
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fetch_efe_tables() -> dict:
    """Ensure Chae et al. (2021) and Chae et al. (2020 Erratum) LaTeX tables exist in git-ignored data/."""
    DATA.mkdir(exist_ok=True)
    sums = {}
    req_headers = {"User-Agent": "quantized-inertia-research/1.0 (reproducible analysis)"}
    for local_name, (url, member_name) in ARXIV_SOURCES.items():
        dest = DATA / local_name
        if not dest.exists():
            req = urllib.request.Request(url, headers=req_headers)
            with urllib.request.urlopen(req, timeout=60) as resp:
                raw = resp.read()
            try:
                with tarfile.open(fileobj=io.BytesIO(raw), mode="r:*") as tf:
                    found = False
                    for m in tf.getmembers():
                        if m.isfile() and Path(m.name).name == member_name:
                            dest.write_bytes(tf.extractfile(m).read())
                            found = True
                            break
                    if not found:
                        raise RuntimeError(f"{member_name} not found in {url}")
            except tarfile.ReadError:
                dest.write_bytes(gzip.decompress(raw))
        sums[local_name] = sha256_file(dest)
    return sums


# ---------------------------------------------------------------------------
# Parse Chae et al. (2021) & Chae et al. (2020 Erratum) environmental tables
# ---------------------------------------------------------------------------

def parse_chae2021_tables(tex_path: Path) -> tuple[dict, dict]:
    """Return (env_sdss, rc_fit_2021) from Chae et al. (2021) RCLSSr1.tex Appendix B."""
    txt = tex_path.read_text(encoding="utf-8", errors="replace")
    env_pat = re.compile(
        r"^\s*([A-Za-z0-9-]+)\s*&\s*\$([0-9.+-]+)\s*\\pm\s*([0-9.]+)\s*\$"
        r"\s*&\s*\$([0-9.+-]+)\s*\\pm\s*([0-9.]+)\s*\$",
        re.M,
    )
    env_sdss = {}
    for m in env_pat.finditer(txt):
        gal, mc, emc, nc, enc = m.groups()
        mc_f, emc_f, nc_f, enc_f = float(mc), float(emc), float(nc), float(enc)
        # Desmond (2023) avg-clustering midpoint and half-range systematic width
        avg_f = 0.5 * (mc_f + nc_f)
        eavg_f = math.hypot(0.5 * (emc_f + enc_f), 0.5 * (mc_f - nc_f))
        env_sdss[gal] = dict(
            log_eN_max=mc_f, err_log_eN_max=emc_f,
            log_eN_no=nc_f, err_log_eN_no=enc_f,
            log_eN_avg=avg_f, err_log_eN_avg=eavg_f,
            eN_max=10.0 ** mc_f, eN_no=10.0 ** nc_f,
            etilde_env_max=10.0 ** (0.5 * mc_f),
            etilde_env_no=10.0 ** (0.5 * nc_f),
            etilde_env_mean=0.5 * (10.0 ** (0.5 * mc_f) + 10.0 ** (0.5 * nc_f)),
        )

    fit_pat = re.compile(
        r"^\s*([A-Za-z0-9-]+)\s*&\s*([PABC])\s*&\s*\$\s*([0-9.+-]+)\s*\$"
        r"\s*&\s*\$\s*([0-9.+-]+)\s*_\{\s*([0-9.+-]+)\s*\}\s*\^\{\s*\+?\s*([0-9.+-]+)\s*\}",
        re.M,
    )
    rc_fit = {}
    for m in fit_pat.finditer(txt):
        gal, qflag, x03, et, elo, ehi = m.groups()
        rc_fit[gal] = dict(
            pdf_quality=qflag,
            x0_3=float(x03),
            etilde_fit=float(et),
            err_etilde_lo=abs(float(elo)),
            err_etilde_hi=float(ehi),
        )
    if len(env_sdss) != 109 or len(rc_fit) != 162:
        raise RuntimeError(f"Unexpected Chae 2021 counts: env={len(env_sdss)} (expected 109), fit={len(rc_fit)} (expected 162)")
    return env_sdss, rc_fit


def parse_chae2020_erratum_table(tex_path: Path) -> dict:
    """Return all-sky 2M++ + BORG environmental fields e_env (corrected 2021 Erratum Table 2)."""
    txt = tex_path.read_text(encoding="utf-8", errors="replace")
    sec = txt.split(r"\section{Fitted values of the parameters}")[1]
    pat = re.compile(
        r"^\s*([A-Za-z0-9-]+)(?:\$\^\{\\rm a\}\$)?\s*&\s*(?:\$\s*([0-9.+-]+)\s*\$|---)"
        r"\s*&\s*\$\s*([0-9.+-]+)\s*_\{\s*([0-9.+-]+)\s*\}\s*\^\{\s*\+?\s*([0-9.+-]+)\s*\}\s*\$"
        r"\s*&\s*\$\s*([0-9.+-]+)\s*_\{\s*([0-9.+-]+)\s*\}\s*\^\{\s*\+?\s*([0-9.+-]+)\s*\}",
        re.M,
    )
    out = {}
    for m in pat.finditer(sec):
        gal, x0m, ef, eflo, efhi, eenv, eenvlo, eenvhi = m.groups()
        ee = float(eenv)
        elo, ehi = abs(float(eenvlo)), float(eenvhi)
        # Convert MOND external field e = g_ext/a0 to Newtonian equivalent e_N = e^2 / (1 + e) under simple IF
        eN_equiv = ee * ee / (1.0 + ee)
        sig_e = 0.5 * (elo + ehi)
        sig_log_e = sig_e / (ee * math.log(10.0))
        out[gal] = dict(
            x0_median=None if x0m is None else float(x0m),
            e_fit=float(ef), err_e_fit=0.5 * (abs(float(eflo)) + float(efhi)),
            e_env=ee, err_e_env_lo=elo, err_e_env_hi=ehi,
            log_e_env=math.log10(ee), err_log_e_env=sig_log_e,
            eN_equiv=eN_equiv, log_eN_equiv=math.log10(eN_equiv),
        )
    if len(out) != 153:
        raise RuntimeError(f"Unexpected Chae 2020 Erratum count: {len(out)} (expected 153)")
    return out


# ---------------------------------------------------------------------------
# Dynamics laws: Authoritative QI, MOND isolated, MOND+EFE, Editorial probes
# ---------------------------------------------------------------------------

def nu_qi(y):
    """Authoritative QI galaxy RAR factor (McCulloch 2017 Eq. 8): g_pred / g_bar = sqrt(1 + 1/y)."""
    y = np.asarray(y, dtype=float)
    return np.sqrt(1.0 + 1.0 / y)


def nu_mond_simple(y):
    """MOND simple interpolating function: nu(y) = 1/2 + sqrt(1/4 + 1/y).
    Also algebraically identical to the editorial exact solution of McCulloch 2017 Eq. 6 when a = 2c^2/Theta.
    """
    y = np.asarray(y, dtype=float)
    return 0.5 + np.sqrt(0.25 + 1.0 / y)


def hat_nu_mond_simple(u):
    """Exact logarithmic derivative d ln nu(u) / d ln u for MOND simple."""
    u = np.asarray(u, dtype=float)
    s = np.sqrt(0.25 + 1.0 / u)
    nu = 0.5 + s
    return -1.0 / (2.0 * u * s * nu)


def hat_nu_qi(u):
    """Exact logarithmic derivative d ln nu_QI(u) / d ln u = -1 / (2 (1 + u))."""
    u = np.asarray(u, dtype=float)
    return -0.5 / (1.0 + u)


def nu_aqual_efe(y, eN, beta=1.1, gamma=1.2):
    """Chae & Milgrom (2022) / Chae (2022) Eq. 6 azimuthally averaged outer-disc AQUAL EFE factor."""
    y = np.asarray(y, dtype=float)
    eN = np.maximum(np.asarray(eN, dtype=float), 0.0)
    yb = np.sqrt(y * y + (beta * eN) ** 2)
    nu0 = nu_mond_simple(yb)
    hnu = hat_nu_mond_simple(yb)
    ratio = np.where(y > 0, (beta * eN) / y, 0.0)
    th = np.tanh(ratio) ** gamma
    return nu0 * (1.0 + th * (hnu / 3.0))


def nu_qi_efe_editorial(y, eN, beta=1.1, gamma=1.2):
    """Editorial sensitivity probe ONLY (not McCulloch's QI, which has no EFE):
    applies the Chae & Milgrom (2022) outer downturn functional structure to nu_QI.
    """
    y = np.asarray(y, dtype=float)
    eN = np.maximum(np.asarray(eN, dtype=float), 0.0)
    yb = np.sqrt(y * y + (beta * eN) ** 2)
    nu0 = nu_qi(yb)
    hnu = hat_nu_qi(yb)
    ratio = np.where(y > 0, (beta * eN) / y, 0.0)
    th = np.tanh(ratio) ** gamma
    return nu0 * (1.0 + th * (hnu / 3.0))


def nu_1d_chae2021(y, etilde):
    """Chae et al. (2021) Eq. 2 signed 1D EFE function parameterized by etilde = sgn(eN)*sqrt(|eN|)."""
    y = np.asarray(y, dtype=float)
    et = np.asarray(etilde, dtype=float)
    abs_eN = et * et
    sgn = np.sign(et)
    D = 1.0 + abs_eN / y
    C = np.sqrt(1.0 + 0.25 * abs_eN)
    return 0.5 + np.sqrt(0.25 * D * D + D / y) - sgn * np.abs(et) * C / y


# ---------------------------------------------------------------------------
# Orthogonal RAR projection x_0 and signed orthogonal residual Delta_perp
# ---------------------------------------------------------------------------

def project_onto_rar(log_gbar, log_gobs, nu_fn, log_a):
    """Project points (u, v) = (log10 g_bar, log10 g_obs) onto isolated curve f(u) = u + log10 nu(10^(u - log_a)).
    Returns (x0, delta_perp, slope_at_x0), where delta_perp > 0 when v > f(u).
    """
    u = np.asarray(log_gbar, dtype=float)
    v = np.asarray(log_gobs, dtype=float)
    scalar = u.ndim == 0
    u1 = np.atleast_1d(u)
    v1 = np.atleast_1d(v)

    def f_and_derivs(x):
        y = 10.0 ** (x - log_a)
        if nu_fn is nu_qi:
            fv = x + 0.5 * np.log10(1.0 + 1.0 / y)
            # df/dx = 1 + d ln nu / d ln y = 1 - 1/(2(1+y)) = (1 + 2y)/(2(1+y))
            fp = (1.0 + 2.0 * y) / (2.0 * (1.0 + y))
            # d^2f/dx^2 = ln(10) * y / (2 (1 + y)^2)
            fpp = math.log(10.0) * y / (2.0 * (1.0 + y) ** 2)
        elif nu_fn is nu_mond_simple:
            s = np.sqrt(0.25 + 1.0 / y)
            nu = 0.5 + s
            fv = x + np.log10(nu)
            hnu = -1.0 / (2.0 * y * s * nu)
            fp = 1.0 + hnu
            eps = 1e-6
            y_p, y_m = y * (10.0 ** eps), y * (10.0 ** (-eps))
            fp_p = 1.0 + hat_nu_mond_simple(y_p)
            fp_m = 1.0 + hat_nu_mond_simple(y_m)
            fpp = (fp_p - fp_m) / (2.0 * eps)
        else:
            eps = 1e-6
            fv = x + np.log10(nu_fn(y))
            fv_p = (x + eps) + np.log10(nu_fn(10.0 ** (x + eps - log_a)))
            fv_m = (x - eps) + np.log10(nu_fn(10.0 ** (x - eps - log_a)))
            fp = (fv_p - fv_m) / (2.0 * eps)
            fpp = (fv_p - 2.0 * fv + fv_m) / (eps * eps)
        return fv, fp, fpp

    # Coarse grid warm-start in [-14.5, -6.5]
    grid = np.linspace(-14.5, -6.5, 401)
    fg, _, _ = f_and_derivs(grid)
    d2 = (grid[:, None] - u1[None, :]) ** 2 + (fg[:, None] - v1[None, :]) ** 2
    x = grid[np.argmin(d2, axis=0)].copy()

    # Newton-Raphson refinement on g(x) = (x - u) + f'(x)(f(x) - v) = 0
    for _ in range(12):
        fv, fp, fpp = f_and_derivs(x)
        grad = (x - u1) + fp * (fv - v1)
        hess = 1.0 + fp * fp + fpp * (fv - v1)
        step = grad / np.maximum(hess, 1e-8)
        x -= np.clip(step, -0.5, 0.5)
        if np.max(np.abs(step)) < 1e-12:
            break

    fv, fp, _ = f_and_derivs(x)
    cos_t = 1.0 / np.sqrt(1.0 + fp * fp)
    sin_t = fp * cos_t
    # Unit upward normal is (-sin_t, cos_t)
    dperp = -(u1 - x) * sin_t + (v1 - fv) * cos_t
    if scalar:
        return float(x[0]), float(dperp[0]), float(fp[0])
    return x, dperp, fp


# ---------------------------------------------------------------------------
# Load SPARC galaxies with full Table 1 metadata + A1b fits
# ---------------------------------------------------------------------------

def load_sparc_with_meta():
    """Load the 153 quality-cut SPARC galaxies (Q < 3, i >= 30 deg) with full Table 1 metadata."""
    A1.fetch()
    gals = A1b.galaxies()
    meta = {}
    for ln in (A1.DATA / "SPARC_Lelli2016c.mrt").read_text().splitlines():
        p = ln.split()
        if len(ln) > 100 and len(p) >= 18 and p[1].isdigit():
            meta[p[0]] = dict(
                T=int(p[1]),
                L36=float(p[7]) * 1e9,
                eL36=float(p[8]) * 1e9,
                Reff=float(p[9]),
                Rdisk=float(p[11]),
                MHI=float(p[13]) * 1e9,
                Vflat=float(p[15]),
            )
    for g in gals:
        g.update(meta[g["name"]])
    return gals


def evaluate_galaxy_curve(g, ud, ub, D, inc, gpred_fn):
    """Compute point-level (R_kpc, log_gbar, log_gobs, sig_log_gobs, V_rot, eV_rot, V_pred, chi2_v) for a galaxy."""
    f = D / g["D0"]
    s = math.sin(math.radians(g["i0"])) / math.sin(math.radians(inc))
    R = g["R"] * f
    V = g["V"] * s
    eV = g["eV"] * s
    vb2 = (np.abs(g["Vg"]) * g["Vg"] + ud * np.abs(g["Vd"]) * g["Vd"] + ub * np.abs(g["Vb"]) * g["Vb"]) * f
    gbar = np.maximum(vb2, 1e-6) * 1e6 / (R * KPC)
    gobs = (V * V) * 1e6 / (R * KPC)
    gpred = gpred_fn(gbar)
    vpred = np.sqrt(gpred * R * KPC) / 1e3
    chi2 = float(np.sum(((V - vpred) / eV) ** 2))
    sig_log_gobs = 2.0 * (eV / V) / math.log(10.0)
    return dict(
        R=R,
        R_over_Rd=R / (g["Rdisk"] * f),  # Note Rdisk scales with D just like R, so R/Rdisk is D-invariant!
        gbar=gbar,
        gobs=gobs,
        gpred=gpred,
        log_gbar=np.log10(gbar),
        log_gobs=np.log10(gobs),
        log_gpred=np.log10(gpred),
        res_log_g=np.log10(gobs / gpred),
        sig_log_gobs=sig_log_gobs,
        V=V,
        eV=eV,
        vpred=vpred,
        chi2=chi2,
    )


def fit_galaxy_custom(g, gpred_fn, x0=None):
    """Minimize A1b objective Q = velocity chi^2 + Li+2018 prior penalty for an arbitrary gpred_fn(gbar)."""
    lo_D = max(0.1 * g["D0"], g["D0"] - 5.0 * g["eD"])
    bnds = (
        [(-1.5, 0.7)]
        + ([(-1.5, 0.7)] if g["bulge"] else [])
        + [(lo_D, g["D0"] + 5.0 * g["eD"]), (max(1.5, g["i0"] - 5.0 * g["ei"]), min(89.5, g["i0"] + 5.0 * g["ei"]))]
    )
    start = x0 if x0 is not None else [math.log10(A1b.UD0)] + ([math.log10(A1b.UB0)] if g["bulge"] else []) + [g["D0"], g["i0"]]

    def obj(p):
        ud, ub, D, inc = A1b.unpack(g, p)
        if D <= 0 or not (1.0 < inc < 90.0):
            return 1e12
        f = D / g["D0"]
        s = math.sin(math.radians(g["i0"])) / math.sin(math.radians(inc))
        R = g["R"] * f
        V, eV = g["V"] * s, g["eV"] * s
        vb2 = (np.abs(g["Vg"]) * g["Vg"] + ud * np.abs(g["Vd"]) * g["Vd"] + ub * np.abs(g["Vb"]) * g["Vb"]) * f
        gbar = np.maximum(vb2, 1e-6) * 1e6 / (R * KPC)
        gpred = gpred_fn(gbar)
        vpred = np.sqrt(gpred * R * KPC) / 1e3
        chi2 = float(np.sum(((V - vpred) / eV) ** 2))
        pen = (
            ((math.log10(ud) - math.log10(A1b.UD0)) / A1b.SIG_LOGU) ** 2
            + ((D - g["D0"]) / g["eD"]) ** 2
            + ((inc - g["i0"]) / g["ei"]) ** 2
        )
        if g["bulge"]:
            pen += ((math.log10(ub) - math.log10(A1b.UB0)) / A1b.SIG_LOGU) ** 2
        return chi2 + pen

    res = minimize(obj, start, method="L-BFGS-B", bounds=bnds)
    if not res.success:
        retry = minimize(obj, [math.log10(A1b.UD0)] + ([math.log10(A1b.UB0)] if g["bulge"] else []) + [g["D0"], g["i0"]], method="L-BFGS-B", bounds=bnds)
        if retry.fun < res.fun:
            res = retry
    ud, ub, D, inc = A1b.unpack(g, res.x)
    ev = evaluate_galaxy_curve(g, ud, ub, D, inc, gpred_fn)
    pen = float(res.fun - ev["chi2"])
    return dict(x=list(map(float, res.x)), ud=ud, ub=ub if g["bulge"] else None, D=D, inc=inc,
                chi2_data=ev["chi2"], prior_penalty=pen, q_total=float(res.fun), curve=ev)


# ---------------------------------------------------------------------------
# Outer-curve summary metrics & correlation statistics
# ---------------------------------------------------------------------------

def weighted_mean_and_err(vals, sigs):
    w = 1.0 / np.maximum(sigs, 0.01) ** 2
    wm = float(np.sum(w * vals) / np.sum(w))
    se = float(1.0 / math.sqrt(np.sum(w)))
    # Also incorporate empirical dispersion among points so high-N galaxies don't get 0.001 dex formal error
    if len(vals) > 1:
        s_emp = float(np.std(vals, ddof=1) / math.sqrt(len(vals)))
        se = max(se, s_emp)
    return wm, se


def summarize_outer_residuals(curve, x0_ref):
    """Extract unbiased outer low-acceleration residual metrics for one galaxy."""
    res = curve["res_log_g"]
    sig = curve["sig_log_gobs"]
    r_rd = curve["R_over_Rd"]

    out = {}
    # 1. Primary unbiased EFE metric: x0 < -10.6 (Chae et al. 2021 Appendix B threshold)
    m_low = x0_ref < -10.6
    if int(np.sum(m_low)) >= 3:
        wm, se = weighted_mean_and_err(res[m_low], sig[m_low])
        out["low_x0"] = (wm, se, int(np.sum(m_low)))
    else:
        out["low_x0"] = None

    # 2. Deep outskirts: x0 < -11.0 (Chae et al. 2020 Fig. 3 downturn regime)
    m_ulow = x0_ref < -11.0
    if int(np.sum(m_ulow)) >= 2:
        wm, se = weighted_mean_and_err(res[m_ulow], sig[m_ulow])
        out["ultra_low_x0"] = (wm, se, int(np.sum(m_ulow)))
    else:
        out["ultra_low_x0"] = None

    # 3. Structural outer disc: R > 2.5 R_d
    m_out = r_rd > 2.5
    if int(np.sum(m_out)) >= 2:
        wm, se = weighted_mean_and_err(res[m_out], sig[m_out])
        out["outer_rc"] = (wm, se, int(np.sum(m_out)))
    else:
        out["outer_rc"] = None

    # 4. Within-galaxy radial downturn across R > 1.5 R_d (outer half minus inner half): cancels global D, i, Y_star offsets
    m_ext = r_rd > 1.5
    if int(np.sum(m_ext)) >= 4:
        idx_ext = np.where(m_ext)[0]
        mid = len(idx_ext) // 2
        i_in, i_out = idx_ext[:mid], idx_ext[mid:]
        wm_in, se_in = weighted_mean_and_err(res[i_in], sig[i_in])
        wm_out, se_out = weighted_mean_and_err(res[i_out], sig[i_out])
        out["radial_downturn"] = (wm_out - wm_in, math.hypot(se_in, se_out), int(len(idx_ext)))
    else:
        out["radial_downturn"] = None

    return out


def correlation_suite(x, y, sy, rng, n_boot=1000, n_perm=5000, intrinsic_floor=0.04):
    """Compute Pearson r, Spearman rho, Kendall tau, weighted slope beta (dex/dex),
    galaxy-bootstrap intervals, and two-sided permutation p-values.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    sy = np.asarray(sy, dtype=float)
    n = len(x)
    if n < 5:
        return None

    r_val, _ = pearsonr(x, y)
    rho_val, _ = spearmanr(x, y)
    tau_val, tau_p_analytic = kendalltau(x, y)

    w = 1.0 / (sy * sy + intrinsic_floor * intrinsic_floor)

    def wls_slope_intercept(xv, yv, wv):
        WS = np.sum(wv)
        xm = np.sum(wv * xv) / WS
        ym = np.sum(wv * yv) / WS
        sxx = np.sum(wv * (xv - xm) ** 2)
        sxy = np.sum(wv * (xv - xm) * (yv - ym))
        b = float(sxy / sxx) if sxx > 0 else 0.0
        a = float(ym - b * xm)
        return b, a

    beta, intercept = wls_slope_intercept(x, y, w)

    # Monte Carlo permutation test (break galaxy-environment pairing)
    perm_r = np.empty(n_perm)
    perm_tau = np.empty(n_perm)
    perm_beta = np.empty(n_perm)
    xc = x - np.mean(x)
    yc = y - np.mean(y)
    denom_r = math.sqrt(float(np.sum(xc * xc) * np.sum(yc * yc)))
    for k in range(n_perm):
        xp = rng.permutation(x)
        perm_r[k] = float(np.sum((xp - np.mean(xp)) * yc)) / denom_r if denom_r > 0 else 0.0
        perm_beta[k], _ = wls_slope_intercept(xp, y, w)
    # Vectorized Kendall/Spearman permutation for tau: 1000 permutations is plenty fast (<0.2s), let's run 2000 for tau
    n_perm_tau = min(n_perm, 2000)
    perm_tau = np.array([kendalltau(rng.permutation(x), y).statistic for _ in range(n_perm_tau)])

    p_perm_r = float((np.sum(np.abs(perm_r) >= abs(r_val)) + 1) / (n_perm + 1))
    p_perm_beta = float((np.sum(np.abs(perm_beta) >= abs(beta)) + 1) / (n_perm + 1))
    p_perm_tau = float((np.sum(np.abs(perm_tau) >= abs(tau_val)) + 1) / (n_perm_tau + 1))

    # Galaxy bootstrap
    b_r, b_tau, b_beta = [], [], []
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        xb, yb, wb = x[idx], y[idx], w[idx]
        if np.std(xb) < 1e-12 or np.std(yb) < 1e-12:
            continue
        b_r.append(float(np.corrcoef(xb, yb)[0, 1]))
        b_tau.append(float(kendalltau(xb, yb).statistic))
        sl, _ = wls_slope_intercept(xb, yb, wb)
        b_beta.append(sl)

    return dict(
        n=int(n),
        pearson_r=float(r_val),
        spearman_rho=float(rho_val),
        kendall_tau=float(tau_val),
        kendall_p_analytic=float(tau_p_analytic),
        slope_dex_per_dex=float(beta),
        intercept_dex=float(intercept),
        p_perm_r=p_perm_r,
        p_perm_tau=p_perm_tau,
        p_perm_slope=p_perm_beta,
        boot_r_16_50_84=[float(np.percentile(b_r, q)) for q in (16, 50, 84)],
        boot_tau_16_50_84=[float(np.percentile(b_tau, q)) for q in (16, 50, 84)],
        boot_slope_16_50_84=[float(np.percentile(b_beta, q)) for q in (16, 50, 84)],
        boot_slope_2p5_97p5=[float(np.percentile(b_beta, q)) for q in (2.5, 97.5)],
    )


# ---------------------------------------------------------------------------
# Per-galaxy LSS-EFE profiling helper (for multiprocessing)
# ---------------------------------------------------------------------------

def _profile_efe_job(args):
    """Profile per-galaxy loss Q across grid_la.
    Note: Chae et al. (2021) Table 3 reports e_{N,1.2} = g_{Ne,env} / A0_CANON (with A0_CANON = 1.2e-10 m s^-2),
    so at acceleration scale `a_scale`, the dimensionless external field g_{Ne,env} / a_scale is eN_val * (A0_CANON / a_scale).
    """
    g, model_kind, eN_val, grid_la = args
    order = np.argsort(np.abs(grid_la - (-9.92)))
    vals = np.empty(len(grid_la))
    pars = [None] * len(grid_la)
    prev = {}
    for idx in order:
        la = float(grid_la[idx])
        a_scale = 10.0 ** la
        en_scaled = eN_val * (A0_CANON / a_scale)
        near = min(prev, key=lambda k: abs(k - la)) if prev else None
        if model_kind == "mond_efe":
            fn = lambda gb, a=a_scale, en=en_scaled: gb * nu_aqual_efe(gb / a, en)
        elif model_kind == "qi_efe_edit":
            fn = lambda gb, a=a_scale, en=en_scaled: gb * nu_qi_efe_editorial(gb / a, en)
        elif model_kind == "mond_isolated":
            fn = lambda gb, a=a_scale: gb * nu_mond_simple(gb / a)
        elif model_kind == "qi_isolated":
            fn = lambda gb, a=a_scale: gb * nu_qi(gb / a)
        else:
            raise ValueError(model_kind)
        res = fit_galaxy_custom(g, fn, prev.get(near))
        vals[idx] = res["q_total"]
        pars[idx] = res["x"]
        prev[la] = res["x"]
    return g["name"], model_kind, vals.tolist(), pars


def _mock_worker(args):
    """Run one synthetic SPARC mock realisation across all 93 quality-cut SDSS galaxies.
    Uses Gaussian intrinsic scatter sig_int_dex = 0.030 dex (Desmond 2023 reports 0.034 ± 0.001 stat ± 0.001 sys dex;
    0.030 dex calibrates mock Q_MOND,iso/N_pts ≈ 3.98 to match the real 93-galaxy 3.88) AND profiles
    a_0 freely across grid_mock_la when computing ΔQ = min_{a_0} Q(MOND+EFE) − min_{a_0} Q(MOND iso).
    """
    seed_i, sub_gals, log_eN_arr, err_log_eN_arr, scenario, la_qi_free, la_mond = args
    rng = np.random.default_rng(seed_i)
    fid_x, fid_y, fid_sy = [], [], []
    fit_x, fit_y, fit_sy = [], [], []
    a0 = 10.0 ** la_mond
    aq_cal = 10.0 ** la_qi_free
    fn_mond_iso = lambda gb, a=a0: gb * nu_mond_simple(gb / a)

    sig_int_dex = 0.030
    # 14-point log10(a_0) profile grid (0.04-dex step + parabolic vertex) over [-10.12, -9.60],
    # sharing the -9.60 ceiling with the [-10.30, -9.60] real-data profile grid
    grid_mock_la = np.round(np.linspace(-10.12, -9.60, 14), 4)
    order_la = np.argsort(np.abs(grid_mock_la - (-9.92)))
    tot_prof_iso = np.zeros(len(grid_mock_la))
    tot_prof_efe = np.zeros(len(grid_mock_la))
    n_pts_tot = 0

    for g, le_bar, le_sig in zip(sub_gals, log_eN_arr, err_log_eN_arr):
        n_pts_tot += len(g["R"])
        D_true = max(0.2 * g["D0"], float(rng.normal(g["D0"], g["eD"])))
        i_true = float(np.clip(rng.normal(g["i0"], g["ei"]), 5.0, 89.0))
        ud_true = 10.0 ** float(rng.normal(math.log10(A1b.UD0), A1b.SIG_LOGU))
        ub_true = 10.0 ** float(rng.normal(math.log10(A1b.UB0), A1b.SIG_LOGU)) if g["bulge"] else A1b.UB0
        le_true = float(rng.normal(le_bar, le_sig))
        eN_true_1p2 = 10.0 ** le_true
        eN_cat_1p2 = 10.0 ** le_bar

        f_D = D_true / g["D0"]
        R_true = g["R"] * f_D
        vb2_true = (np.abs(g["Vg"]) * g["Vg"] + ud_true * np.abs(g["Vd"]) * g["Vd"] + ub_true * np.abs(g["Vb"]) * g["Vb"]) * f_D
        gbar_true = np.maximum(vb2_true, 1e-6) * 1e6 / (R_true * KPC)

        if scenario == "qi_no_efe":
            gobs_clean = gbar_true * nu_qi(gbar_true / AQ_LATE)
            eval_fn = lambda gb: gb * nu_qi(gb / AQ_LATE)
            ref_nu, ref_la = nu_qi, math.log10(AQ_LATE)
        elif scenario == "qi_calibrated_no_efe":
            gobs_clean = gbar_true * nu_qi(gbar_true / aq_cal)
            eval_fn = lambda gb, a=aq_cal: gb * nu_qi(gb / a)
            ref_nu, ref_la = nu_qi, la_qi_free
        elif scenario == "mond_isolated":
            gobs_clean = gbar_true * nu_mond_simple(gbar_true / a0)
            eval_fn = fn_mond_iso
            ref_nu, ref_la = nu_mond_simple, la_mond
        elif scenario == "mond_aqual_efe":
            en_true_scaled = eN_true_1p2 * (A0_CANON / a0)
            gobs_clean = gbar_true * nu_aqual_efe(gbar_true / a0, en_true_scaled)
            eval_fn = fn_mond_iso
            ref_nu, ref_la = nu_mond_simple, la_mond
        elif scenario == "lcdm_pos_env":
            # Editorial illustrative positive-slope toy (+0.06 dex/dex at low g_bar, ΛCDM sign)
            w_low = 1.0 / (1.0 + gbar_true / (0.3 * a0))
            boost_dex = 0.06 * (le_true - (-2.30)) * w_low
            gobs_clean = gbar_true * nu_mond_simple(gbar_true / a0) * (10.0 ** boost_dex)
            eval_fn = fn_mond_iso
            ref_nu, ref_la = nu_mond_simple, la_mond
        else:
            raise ValueError(scenario)

        int_dex = rng.normal(0.0, sig_int_dex, size=len(g["R"]))
        gobs_true = gobs_clean * (10.0 ** int_dex)

        V_rot_true = np.sqrt(gobs_true * R_true * KPC) / 1e3
        s_inv = math.sin(math.radians(i_true)) / math.sin(math.radians(g["i0"]))
        V_obs_mock = np.maximum(1.0, V_rot_true * s_inv + rng.normal(0.0, g["eV"]))
        g_mock = dict(g, V=V_obs_mock)

        # 1. Fiducial evaluation
        c_fid = evaluate_galaxy_curve(g_mock, A1b.UD0, A1b.UB0, g["D0"], g["i0"], eval_fn)
        x0_fid, _, _ = project_onto_rar(c_fid["log_gbar"], c_fid["log_gobs"], ref_nu, ref_la)
        s_fid = summarize_outer_residuals(c_fid, x0_fid)["low_x0"]
        if s_fid is not None:
            fid_x.append(le_bar)
            fid_y.append(s_fid[0])
            fid_sy.append(s_fid[1])

        # 2. A1b per-galaxy nuisance-fitted evaluation
        r_fit = fit_galaxy_custom(g_mock, eval_fn)
        c_fit = r_fit["curve"]
        x0_fit, _, _ = project_onto_rar(c_fit["log_gbar"], c_fit["log_gobs"], ref_nu, ref_la)
        s_fit = summarize_outer_residuals(c_fit, x0_fit)["low_x0"]
        if s_fit is not None:
            fit_x.append(le_bar)
            fit_y.append(s_fit[0])
            fit_sy.append(s_fit[1])

        # 3. Profiled-a0 ΔQ = min_{a_0} Q(MOND + catalogue LSS-EFE) − min_{a_0} Q(isolated MOND)
        prev_i, prev_e = {}, {}
        for idx in order_la:
            la_g = float(grid_mock_la[idx])
            a_g = 10.0 ** la_g
            en_g = eN_cat_1p2 * (A0_CANON / a_g)
            near_i = min(prev_i, key=lambda k: abs(k - la_g)) if prev_i else None
            ri = fit_galaxy_custom(g_mock, lambda gb, a=a_g: gb * nu_mond_simple(gb / a), prev_i.get(near_i))
            prev_i[la_g] = ri["x"]
            tot_prof_iso[idx] += ri["q_total"]
            re_fit = fit_galaxy_custom(g_mock, lambda gb, a=a_g, en=en_g: gb * nu_aqual_efe(gb / a, en), ri["x"])
            prev_e[la_g] = re_fit["x"]
            tot_prof_efe[idx] += re_fit["q_total"]

    la_iso_best, q_iso_best = A1b.profile_minimum(grid_mock_la, tot_prof_iso)
    la_efe_best, q_efe_best = A1b.profile_minimum(grid_mock_la, tot_prof_efe)
    dq_mond_prof = float(q_efe_best - q_iso_best)
    q_per_pt = float(q_iso_best / max(n_pts_tot, 1))

    def quick_stats(xv, yv, syv):
        xv, yv, syv = np.array(xv), np.array(yv), np.array(syv)
        r = float(np.corrcoef(xv, yv)[0, 1])
        tau = float(kendalltau(xv, yv).statistic)
        w = 1.0 / (syv * syv + 0.04 * 0.04)
        xm = np.sum(w * xv) / np.sum(w)
        ym = np.sum(w * yv) / np.sum(w)
        beta = float(np.sum(w * (xv - xm) * (yv - ym)) / np.sum(w * (xv - xm) ** 2))
        return r, tau, beta

    return quick_stats(fid_x, fid_y, fid_sy), quick_stats(fit_x, fit_y, fit_sy), dq_mond_prof, q_per_pt, float(la_iso_best), float(la_efe_best)


# ---------------------------------------------------------------------------
# SVG Figures
# ---------------------------------------------------------------------------

def draw_ebar(p, x, y_lo, y_hi, color):
    px = p.X(x)
    p.el.append(f'<line x1="{px:.1f}" x2="{px:.1f}" y1="{p.Y(y_lo):.1f}" y2="{p.Y(y_hi):.1f}" stroke="{color}" stroke-width="1.4" stroke-opacity="0.75"/>')


def make_figures(sdss_rows, zone_stats, quartet, mock_power, a0_mond):
    a0_m_disp = a0_mond * 1e10
    OUT.mkdir(exist_ok=True)

    # Figure 1: Outer low-acceleration residuals vs log10 e_{N,env} (SDSS max-clustering, x0 < -10.6)
    p = A1.Plot(
        780, 440, (-2.85, -1.65), (-0.42, 0.42),
        "A12: outer low-acceleration residuals vs environmental field (SDSS baryonic LSS)",
        "log₁₀ e_{N,env} = log₁₀(g_{Ne,env} / a₀)  [Chae et al. 2021, max clustering]",
        "outer residual ⟨log₁₀(g_obs / g_pred)⟩  (dex, x₀ &lt; −10.6)",
    )
    P = A1.PALETTE
    p.axes([-2.8, -2.6, -2.4, -2.2, -2.0, -1.8], [-0.4, -0.2, 0.0, 0.2, 0.4])
    y0 = p.Y(0.0)
    p.el.append(f'<line x1="{p.l}" x2="{p.r}" y1="{y0:.1f}" y2="{y0:.1f}" stroke="{P["ink2"]}" stroke-opacity="0.45" stroke-dasharray="4 3"/>')

    # Scatter points for Published QI (A1b refitted)
    for r in sdss_rows:
        item = r["a1b"]["qi_late"]["low_x0"]
        if item is None:
            continue
        xv = r["log_eN_max"]
        yv, syv, _ = item
        yv_c = max(-0.41, min(0.41, yv))
        draw_ebar(p, xv, max(-0.41, yv - syv), min(0.41, yv + syv), P["pt"])
        p.el.append(
            f'<circle cx="{p.X(xv):.1f}" cy="{p.Y(yv_c):.1f}" r="3.2" fill="{P["s2"]}" fill-opacity="0.72">'
            f'<title>{r["name"]}: log e_N={xv:.2f}, QI outer Δ={yv:+.3f}±{syv:.3f} dex</title></circle>'
        )

    # Trend lines across [-2.8, -1.7]
    x_line = [-2.80, -1.70]
    series = [
        ("Published QI (Θ = 8.8×10²⁶ m, fiducial)", "fiducial", "qi_late", P["s1"], "6 4"),
        ("Published QI (Θ = 8.8×10²⁶ m, A1b fit)", "a1b", "qi_late", P["s2"], None),
        ("Editorial calibrated QI (Θ = 1.37×10²⁷ m, A1b fit)", "a1b", "qi_free", P["s3"], None),
        (f"MOND simple (A1b a₀ = {a0_m_disp:.3f}×10⁻¹⁰, A1b fit)", "a1b", "mond_simple", P["s4"], "3 3"),
    ]
    leg = []
    for label_txt, mode, mkey, col, dash in series:
        sub = [r for r in sdss_rows if r[mode][mkey]["low_x0"] is not None]
        xv = np.array([r["log_eN_max"] for r in sub])
        yv = np.array([r[mode][mkey]["low_x0"][0] for r in sub])
        syv = np.array([r[mode][mkey]["low_x0"][1] for r in sub])
        w = 1.0 / (syv * syv + 0.04 * 0.04)
        xm = np.sum(w * xv) / np.sum(w)
        ym = np.sum(w * yv) / np.sum(w)
        sl = float(np.sum(w * (xv - xm) * (yv - ym)) / np.sum(w * (xv - xm) ** 2))
        ic = float(ym - sl * xm)
        ys_line = [ic + sl * xl for xl in x_line]
        p.line(x_line, ys_line, col, dash=dash, tip=f"{label_txt}: slope {sl:+.3f} dex/dex")
        leg.append((f"{label_txt} (slope {sl:+.3f})", col, dash))

    # Theoretical reference slope predicted by AQUAL EFE around y ~ 0.08
    xs_th = np.linspace(-2.80, -1.70, 60)
    ys_aqual = [math.log10(float(nu_aqual_efe(0.08, 10.0 ** x) / nu_mond_simple(0.08))) for x in xs_th]
    p.line(xs_th.tolist(), ys_aqual, P["s5"], dash="2 3", tip="Expected AQUAL EFE downturn at g_bar = 0.08 a₀")
    leg.append(("Expected AQUAL EFE curve (g_bar = 0.08 a₀)", P["s5"], "2 3"))
    p.legend(leg, 76, 54)
    p.save(OUT / "fig-1-outer-residuals-vs-env.svg")

    # Figure 2: Cosmic-web distance zones + Golden/Control quartet comparison
    p = A1.Plot(
        780, 430, (0.4, 8.6), (-0.30, 0.25),
        "A12: cosmic-web distance zones and golden vs isolated control galaxies",
        "cosmic-web distance zones (left, x=1..4)   |   Chae et al. (2020) golden &amp; control quartet (right, x=5..8)",
        "outer residual ⟨log₁₀(g_obs / g_pred)⟩  (dex)",
    )
    p.axes([], [-0.3, -0.2, -0.1, 0.0, 0.1, 0.2])
    y0 = p.Y(0.0)
    p.el.append(f'<line x1="{p.l}" x2="{p.r}" y1="{y0:.1f}" y2="{y0:.1f}" stroke="{P["ink2"]}" stroke-opacity="0.45" stroke-dasharray="4 3"/>')
    sep_x = p.X(4.55)
    p.el.append(f'<line x1="{sep_x:.1f}" x2="{sep_x:.1f}" y1="{p.t}" y2="{p.b}" stroke="{P["ink2"]}" stroke-opacity="0.30"/>')

    zone_labels = ["&lt;11 Mpc", "11–30 Mpc", "30–60 (void)", "≥60 (wall)"]
    for zi, zrec in enumerate(zone_stats, 1):
        p.text(p.X(zi), p.b + 16, zone_labels[zi - 1], "middle")
        for dx, mkey, col, mlab in (
            (-0.18, "qi_late_fid", P["s1"], "Published QI (fiducial)"),
            (-0.06, "qi_late_a1b", P["s2"], "Published QI (A1b)"),
            (+0.06, "qi_free_a1b", P["s3"], "Editorial calibrated QI (A1b)"),
            (+0.18, "mond_a1b", P["s4"], f"MOND simple (A1b a₀={a0_m_disp:.3f})"),
        ):
            med, lo, hi = zrec[mkey]
            draw_ebar(p, zi + dx, max(-0.29, lo), min(0.24, hi), col)
            p.marker(zi + dx, max(-0.29, min(0.24, med)), col, f"{zone_labels[zi-1]} — {mlab}: {med:+.3f} [{lo:+.3f}, {hi:+.3f}]")

    q_names = ["NGC5055", "NGC5033", "NGC1090", "NGC6674"]
    q_tags = ["NGC5055 (gold)", "NGC5033 (gold)", "NGC1090 (ctrl)", "NGC6674 (ctrl)"]
    for qi_idx, (gn, gl) in enumerate(zip(q_names, q_tags), 5):
        p.text(p.X(qi_idx), p.b + 16, gl, "middle")
        qr = quartet[gn]
        for dx, mkey, col, mlab in (
            (-0.18, "qi_late_fid", P["s1"], "Published QI (fiducial)"),
            (-0.06, "qi_late_a1b", P["s2"], "Published QI (A1b)"),
            (+0.06, "qi_free_a1b", P["s3"], "Editorial calibrated QI (A1b)"),
            (+0.18, "mond_a1b", P["s4"], f"MOND simple (A1b a₀={a0_m_disp:.3f})"),
        ):
            val, se = qr[mkey]
            draw_ebar(p, qi_idx + dx, max(-0.29, val - se), min(0.24, val + se), col)
            p.marker(qi_idx + dx, max(-0.29, min(0.24, val)), col, f"{gn} — {mlab}: {val:+.3f}±{se:.3f} dex")

    p.legend([
        ("Published QI (fiducial D₀, i₀, Υ★)", P["s1"], None),
        ("Published QI (A1b nuisance fit)", P["s2"], None),
        ("Editorial calibrated QI (Θ_A1b, A1b fit)", P["s3"], None),
        (f"MOND simple (A1b a₀ = {a0_m_disp:.3f}×10⁻¹⁰, A1b fit)", P["s4"], None),
    ], 76, 54)
    p.save(OUT / "fig-2-cosmic-web-zones-and-quartet.svg")

    # Figure 3: Monte Carlo environmental-slope power distributions (with intrinsic RAR scatter)
    p = A1.Plot(
        780, 420, (-0.26, 0.24), (0.0, 1.05),
        "A12: synthetic SPARC mock power (with intrinsic scatter) — outer slope β_env",
        "weighted outer-residual slope β_env  (dex per dex of e_{N,env})",
        "normalised density across 300 SPARC realisations",
    )
    p.axes([-0.25, -0.20, -0.15, -0.10, -0.05, 0.0, 0.05, 0.10, 0.15, 0.20], [0.0, 0.25, 0.5, 0.75, 1.0])
    bins = np.linspace(-0.26, 0.24, 41)
    ctrs = 0.5 * (bins[:-1] + bins[1:])
    for scen, mode, col, dash, lab in (
        ("mond_aqual_efe", "fiducial", P["s5"], "5 3", "Injected MOND+AQUAL EFE (fiducial)"),
        ("mond_aqual_efe", "a1b", P["s4"], None, "Injected MOND+AQUAL EFE (after A1b refit)"),
        ("qi_no_efe", "a1b", P["s2"], None, "Injected Published QI, no EFE (after A1b refit)"),
        ("lcdm_pos_env", "a1b", P["s3"], "3 3", "Editorial +0.06 toy, ΛCDM sign (after A1b refit)"),
    ):
        arr = np.array(mock_power[scen][mode]["slopes"])
        h, _ = np.histogram(arr, bins=bins)
        h_norm = (h / max(1, h.max())).tolist()
        p.line(ctrs.tolist(), h_norm, col, dash=dash, tip=lab)

    # Observed vertical markers (positioned in clear whitespace away from legend and central A1b peak)
    for obs_val, col, lab, tx_fn, dy, anchor in (
        (mock_power["observed"]["qi_late_fid_slope"], P["s1"], "Observed QI (fiducial)", lambda xo: xo - 6, 132, "end"),
        (mock_power["observed"]["qi_late_a1b_slope"], P["s2"], "Observed QI (A1b)", lambda xo: xo + 24, 22, "start"),
        (mock_power["observed"]["mond_a1b_slope"], P["s4"], "Observed MOND (A1b)", lambda xo: xo + 32, 42, "start"),
    ):
        xo = p.X(obs_val)
        p.el.append(f'<line x1="{xo:.1f}" x2="{xo:.1f}" y1="{p.t}" y2="{p.b}" stroke="{col}" stroke-width="2" stroke-dasharray="2 2"/>')
        p.text(tx_fn(xo), p.t + dy, f"{lab}: {obs_val:+.3f}", anchor)

    p.legend([
        ("Injected MOND+EFE (fiducial)", P["s5"], "5 3"),
        ("Injected MOND+EFE (A1b refit)", P["s4"], None),
        ("Injected QI no-EFE (A1b refit)", P["s2"], None),
        ("Editorial +0.06 toy, ΛCDM sign (A1b)", P["s3"], "3 3"),
    ], 76, 54)
    p.save(OUT / "fig-3-mock-power-distributions.svg")


# ---------------------------------------------------------------------------
# Main analysis orchestration
# ---------------------------------------------------------------------------

def run_a12(boot=1000, n_mocks=300, seed=20261128, procs=4, plots_only=False):
    sparc_sums = A1.fetch()
    efe_sums = fetch_efe_tables()
    env_sdss, rc_fit_21 = parse_chae2021_tables(DATA / "RCLSSr1.tex")
    env_2m = parse_chae2020_erratum_table(DATA / "ms_r2.tex")
    gals_153 = load_sparc_with_meta()

    # Exclude warped/double-peaked UGC06787 in environmental analyses, following Chae et al. (2021, 2022)
    gals = [g for g in gals_153 if g["name"] != "UGC06787"]

    # Load A1b global scales if results.json exists, else match A1b baseline values
    a1b_json_path = HERE.parent / "a1b-sparc-per-galaxy" / "results" / "results.json"
    if a1b_json_path.exists():
        a1b_res = json.loads(a1b_json_path.read_text())
        la_qi_free = float(a1b_res["fits"]["qi"]["log_a"])
        la_mond = float(a1b_res["fits"]["mond_simple"]["log_a"])
    else:
        la_qi_free = math.log10(2.0 * C * C / 1.3694e27)
        la_mond = math.log10(1.1122e-10)

    aq_free = 10.0 ** la_qi_free
    a0_mond = 10.0 ** la_mond
    la_late = math.log10(AQ_LATE)
    la_canon = math.log10(A0_CANON)

    models = {
        "qi_late": (lambda gb: gb * nu_qi(gb / AQ_LATE), nu_qi, la_late, "Authoritative QI (Θ₀ = 8.8 × 10²⁶ m)"),
        "qi_free": (lambda gb: gb * nu_qi(gb / aq_free), nu_qi, la_qi_free, f"Editorial SPARC-calibrated QI (Θ = {2*C*C/aq_free/1e27:.2f} × 10²⁷ m)"),
        "qi_exact_eq6": (lambda gb: gb * nu_mond_simple(gb / AQ_LATE), nu_mond_simple, la_late, "Editorial exact Eq. 6 (MOND simple at a_Q = 2c²/Θ₀)"),
        "mond_simple": (lambda gb: gb * nu_mond_simple(gb / a0_mond), nu_mond_simple, la_mond, f"MOND simple (A1b scale a₀ = {a0_mond*1e10:.3f} × 10⁻¹⁰)"),
        "mond_simple_canon": (lambda gb: gb * nu_mond_simple(gb / A0_CANON), nu_mond_simple, la_canon, "MOND simple (canonical a₀ = 1.200 × 10⁻¹⁰)"),
    }

    print(f"Evaluating fiducial and A1b per-galaxy fits across {len(gals)} SPARC galaxies...", flush=True)
    galaxy_records = []
    for g in gals:
        name = g["name"]
        rec = dict(
            name=name,
            D0=g["D0"], eD=g["eD"], distance_method=g["distance_method"],
            i0=g["i0"], ei=g["ei"], bulge=g["bulge"],
            L36=g["L36"], Rdisk=g["Rdisk"], Reff=g["Reff"],
            in_sdss=name in env_sdss,
            in_2m=name in env_2m,
            fiducial={},
            a1b={},
            a1b_fit_info={},
        )
        if name in env_sdss:
            rec.update(env_sdss[name])
        if name in env_2m:
            rec["e_env_2m"] = env_2m[name]["e_env"]
            rec["log_e_env_2m"] = env_2m[name]["log_e_env"]
            rec["err_log_e_env_2m"] = env_2m[name]["err_log_e_env"]
            rec["log_eN_equiv_2m"] = env_2m[name]["log_eN_equiv"]
        if name in rc_fit_21:
            rec["chae21_x0_3"] = rc_fit_21[name]["x0_3"]
            rec["chae21_etilde_fit"] = rc_fit_21[name]["etilde_fit"]
            rec["chae21_pdf_quality"] = rc_fit_21[name]["pdf_quality"]

        # Unbiased x0 reference on fiducial SPARC coordinates (MOND simple a0=1.20e-10, matching Chae et al. 2021)
        c_ref0 = evaluate_galaxy_curve(g, A1b.UD0, A1b.UB0, g["D0"], g["i0"], lambda gb: gb * nu_mond_simple(gb / A0_CANON))
        x0_canon, _, _ = project_onto_rar(c_ref0["log_gbar"], c_ref0["log_gobs"], nu_mond_simple, la_canon)
        rec["x0_3_fid"] = float(np.sort(x0_canon)[2]) if len(x0_canon) >= 3 else float(np.min(x0_canon))

        for mkey, (gfn, rnu, rla, _) in models.items():
            # Fiducial
            cf = evaluate_galaxy_curve(g, A1b.UD0, A1b.UB0, g["D0"], g["i0"], gfn)
            x0f, _, _ = project_onto_rar(cf["log_gbar"], cf["log_gobs"], rnu, rla)
            rec["fiducial"][mkey] = summarize_outer_residuals(cf, x0f)

            # A1b nuisance refit
            rf = fit_galaxy_custom(g, gfn)
            ca = rf["curve"]
            x0a, _, _ = project_onto_rar(ca["log_gbar"], ca["log_gobs"], rnu, rla)
            rec["a1b"][mkey] = summarize_outer_residuals(ca, x0a)
            rec["a1b_fit_info"][mkey] = dict(
                q_total=rf["q_total"], chi2_data=rf["chi2_data"], prior_penalty=rf["prior_penalty"],
                ud=rf["ud"], ub=rf["ub"], D_ratio=rf["D"] / g["D0"],
                pull_D=(rf["D"] - g["D0"]) / g["eD"], pull_i=(rf["inc"] - g["i0"]) / g["ei"],
            )

        galaxy_records.append(rec)

    sdss_rows = [r for r in galaxy_records if r["in_sdss"]]
    print(f"SDSS sample: {len(sdss_rows)} quality-cut galaxies (of 109 in Chae 2021 Table 3).", flush=True)
    if plots_only:
        cached = json.loads((OUT / "results.json").read_text())
        make_figures(sdss_rows, cached["cosmic_web_zones"], cached["golden_control_quartet"],
                     cached["mock_power"], a0_mond)
        return cached

    # 1. Correlation matrix across models, residual modes, and environmental catalogues
    rng = np.random.default_rng(seed)
    correlations = {}

    sample_defs = [
        ("sdss_max_clust_low_x0", sdss_rows, "log_eN_max", "low_x0", lambda r: True),
        ("sdss_no_clust_low_x0", sdss_rows, "log_eN_no", "low_x0", lambda r: True),
        ("sdss_max_clust_ultra_low_x0", sdss_rows, "log_eN_max", "ultra_low_x0", lambda r: True),
        ("sdss_max_clust_outer_rc", sdss_rows, "log_eN_max", "outer_rc", lambda r: True),
        ("sdss_max_clust_radial_downturn", sdss_rows, "log_eN_max", "radial_downturn", lambda r: True),
        ("sdss_accurate_dist_low_x0", sdss_rows, "log_eN_max", "low_x0", lambda r: r["distance_method"] in (2, 3, 5)),
        ("sdss_hubble_flow_low_x0", sdss_rows, "log_eN_max", "low_x0", lambda r: r["distance_method"] in (1, 4)),
        ("sdss_isolated_half_low_x0", sdss_rows, "log_eN_max", "low_x0",
         lambda r, med=float(np.median([x["log_eN_max"] for x in sdss_rows])): r["log_eN_max"] <= med),
        ("allsky_2mpp_low_x0", [r for r in galaxy_records if r["in_2m"]], "log_e_env_2m", "low_x0", lambda r: True),
    ]

    model_keys_corr = ("qi_late", "qi_free", "qi_exact_eq6", "mond_simple", "mond_simple_canon")
    n_total_tests = 0
    nominal_hits = []
    for sname, rows_pool, env_key, metric_key, pred_fn in sample_defs:
        correlations[sname] = {}
        for mode in ("fiducial", "a1b"):
            correlations[sname][mode] = {}
            for mkey in model_keys_corr:
                sub = [r for r in rows_pool if pred_fn(r) and r[mode][mkey][metric_key] is not None]
                xv = [r[env_key] for r in sub]
                yv = [r[mode][mkey][metric_key][0] for r in sub]
                syv = [r[mode][mkey][metric_key][1] for r in sub]
                st = correlation_suite(xv, yv, syv, rng, n_boot=boot)
                correlations[sname][mode][mkey] = st
                if st is not None:
                    n_total_tests += 1
                    pmin = min(st["p_perm_r"], st["p_perm_tau"], st["p_perm_slope"])
                    if pmin < 0.05:
                        nominal_hits.append(dict(
                            subsample=sname,
                            mode=mode,
                            model=mkey,
                            n=st["n"],
                            pearson_r=st["pearson_r"],
                            p_perm_r=st["p_perm_r"],
                            kendall_tau=st["kendall_tau"],
                            p_perm_tau=st["p_perm_tau"],
                            slope_dex_per_dex=st["slope_dex_per_dex"],
                            p_perm_slope=st["p_perm_slope"],
                            min_p_perm=pmin,
                        ))

    multiple_testing_audit = dict(
        n_subsamples=len(sample_defs),
        n_modes=2,
        n_models=len(model_keys_corr),
        n_total_correlation_tests=n_total_tests,
        n_nominal_p_lt_0p05=len(nominal_hits),
        n_sdss_a1b_tests=8 * len(model_keys_corr),
        n_sdss_a1b_nominal_p_lt_0p05=sum(1 for h in nominal_hits if h["mode"] == "a1b" and h["subsample"].startswith("sdss_")),
        nominal_p_lt_0p05_hits=nominal_hits,
    )

    # Cross-check Chae et al. (2021, Sec. 4.2 & Fig. 9) unweighted correlation between etilde_fit and etilde_env,
    # where Chae et al. define etilde_env = 0.5 * (etilde_env_max + etilde_env_no) (mean of max and no clustering):
    # (a) Full 90-galaxy SDSS x0,3 < -10.6 sample of Chae et al. (2021) (before our i >= 30 deg cut; excludes UGC06787)
    full_90_names = sorted(n for n in env_sdss if n in rc_fit_21 and n != "UGC06787" and rc_fit_21[n]["x0_3"] < -10.6)
    r_c21_90, p_r_c21_90 = pearsonr(
        [env_sdss[n]["etilde_env_mean"] for n in full_90_names],
        [rc_fit_21[n]["etilde_fit"] for n in full_90_names],
    )
    tau_c21_90, p_tau_c21_90 = kendalltau(
        [env_sdss[n]["etilde_env_mean"] for n in full_90_names],
        [rc_fit_21[n]["etilde_fit"] for n in full_90_names],
    )
    # (b) Our 82 quality-cut (Q <= 2, i >= 30 deg) SDSS x0,3 < -10.6 galaxies
    sdss_p_qual = [r for r in sdss_rows if r.get("chae21_x0_3", 0.0) < -10.6]
    r_c21_82, p_r_c21_82 = pearsonr([r["etilde_env_mean"] for r in sdss_p_qual], [r["chae21_etilde_fit"] for r in sdss_p_qual])
    tau_c21_82, p_tau_c21_82 = kendalltau([r["etilde_env_mean"] for r in sdss_p_qual], [r["chae21_etilde_fit"] for r in sdss_p_qual])

    # 2. Direct per-galaxy fit-loss Q comparison on the quality-cut SDSS galaxies: isolated vs fixed LSS e_{N,env}
    sdss_gals = [g for g in gals if g["name"] in env_sdss]
    print(f"Profiling LSS-driven EFE models on the {len(sdss_gals)} SDSS galaxies...", flush=True)
    grid_efe = np.round(np.arange(-10.30, -9.599, 0.01), 3)
    grid_efe_qi = np.unique(np.concatenate([grid_efe, [la_late]]))

    efe_jobs = []
    for g in sdss_gals:
        en_max = env_sdss[g["name"]]["eN_max"]
        efe_jobs.append((g, "qi_isolated", 0.0, grid_efe_qi))
        efe_jobs.append((g, "mond_isolated", 0.0, grid_efe))
        efe_jobs.append((g, "mond_efe", en_max, grid_efe))
        efe_jobs.append((g, "qi_efe_edit", en_max, grid_efe_qi))

    prof_sdss = {k: {} for k in ("qi_isolated", "mond_isolated", "mond_efe", "qi_efe_edit")}
    with mp.Pool(procs) as pool:
        for name, mkind, vals, _ in pool.map(_profile_efe_job, efe_jobs, chunksize=4):
            prof_sdss[mkind][name] = np.array(vals)

    # Also evaluate no-clustering MOND+EFE at A1b scale (scaling eN_no from 1.2e-10 to a0_mond)
    sdss_names = [g["name"] for g in sdss_gals]
    q_mond_no_clust = 0.0
    for g in sdss_gals:
        en_no_scaled = env_sdss[g["name"]]["eN_no"] * (A0_CANON / a0_mond)
        rf = fit_galaxy_custom(g, lambda gb, en=en_no_scaled: gb * nu_aqual_efe(gb / a0_mond, en))
        q_mond_no_clust += rf["q_total"]

    def sum_prof(mkind, sel=None):
        ns = sdss_names if sel is None else sel
        return np.sum([prof_sdss[mkind][n] for n in ns], axis=0)

    idx_late_qi = int(np.argmin(np.abs(grid_efe_qi - la_late)))
    la_qi_sdss, q_qi_free_sdss = A1b.profile_minimum(grid_efe_qi, sum_prof("qi_isolated"))
    q_qi_late_sdss = float(sum_prof("qi_isolated")[idx_late_qi])
    la_qi_efe_sdss, q_qi_free_efe_sdss = A1b.profile_minimum(grid_efe_qi, sum_prof("qi_efe_edit"))
    q_qi_late_efe_sdss = float(sum_prof("qi_efe_edit")[idx_late_qi])
    la_mond_sdss, q_mond_iso_sdss = A1b.profile_minimum(grid_efe, sum_prof("mond_isolated"))
    la_mond_efe_sdss, q_mond_efe_max_sdss = A1b.profile_minimum(grid_efe, sum_prof("mond_efe"))
    n_sdss_pts = int(sum(len(g["R"]) for g in sdss_gals))

    # Bootstrap ΔQ of adding fixed max-clustering LSS e_{N,env} (zero extra free parameters!)
    dq_mond_efe_vs_iso = []
    dq_qi_late_efe_vs_iso = []
    dq_qi_free_efe_vs_iso = []
    dq_qi_late_vs_mond_efe = []
    for _ in range(boot):
        sel = list(rng.choice(sdss_names, size=len(sdss_names), replace=True))
        _, q_mi = A1b.profile_minimum(grid_efe, sum_prof("mond_isolated", sel))
        _, q_me = A1b.profile_minimum(grid_efe, sum_prof("mond_efe", sel))
        _, q_qf = A1b.profile_minimum(grid_efe_qi, sum_prof("qi_isolated", sel))
        _, q_qfe = A1b.profile_minimum(grid_efe_qi, sum_prof("qi_efe_edit", sel))
        q_ql = float(sum_prof("qi_isolated", sel)[idx_late_qi])
        q_qle = float(sum_prof("qi_efe_edit", sel)[idx_late_qi])
        dq_mond_efe_vs_iso.append(q_me - q_mi)
        dq_qi_late_efe_vs_iso.append(q_qle - q_ql)
        dq_qi_free_efe_vs_iso.append(q_qfe - q_qf)
        dq_qi_late_vs_mond_efe.append(q_ql - q_me)

    sdss_fit_comparison = dict(
        n_galaxies=len(sdss_gals),
        n_points=n_sdss_pts,
        q_per_point_mond_iso=q_mond_iso_sdss / n_sdss_pts,
        q_qi_late_no_efe=q_qi_late_sdss,
        q_qi_free_no_efe=q_qi_free_sdss,
        theta_qi_free_sdss_m=2.0 * C * C / (10.0 ** la_qi_sdss),
        q_mond_simple_no_efe=q_mond_iso_sdss,
        a0_mond_iso_sdss=10.0 ** la_mond_sdss,
        q_mond_aqual_lss_max_clust=q_mond_efe_max_sdss,
        a0_mond_efe_sdss=10.0 ** la_mond_efe_sdss,
        q_mond_aqual_lss_no_clust_at_a1b_a0=q_mond_no_clust,
        q_qi_late_lss_max_clust_editorial=q_qi_late_efe_sdss,
        q_qi_free_lss_max_clust_editorial=q_qi_free_efe_sdss,
        delta_q_mond_lss_efe_minus_isolated=q_mond_efe_max_sdss - q_mond_iso_sdss,
        ngc5055_delta_q_at_profiled_sdss_scales=float(
            np.interp(la_mond_efe_sdss, grid_efe, prof_sdss["mond_efe"]["NGC5055"])
            - np.interp(la_mond_sdss, grid_efe, prof_sdss["mond_isolated"]["NGC5055"])
        ),
        boot_delta_q_mond_lss_efe_16_50_84=[float(np.percentile(dq_mond_efe_vs_iso, q)) for q in (16, 50, 84)],
        delta_q_qi_late_lss_efe_minus_isolated_editorial=q_qi_late_efe_sdss - q_qi_late_sdss,
        boot_delta_q_qi_late_lss_efe_16_50_84=[float(np.percentile(dq_qi_late_efe_vs_iso, q)) for q in (16, 50, 84)],
        delta_q_qi_free_lss_efe_minus_isolated_editorial=q_qi_free_efe_sdss - q_qi_free_sdss,
        boot_delta_q_qi_free_lss_efe_16_50_84=[float(np.percentile(dq_qi_free_efe_vs_iso, q)) for q in (16, 50, 84)],
        delta_q_qi_late_minus_mond_efe=q_qi_late_sdss - q_mond_efe_max_sdss,
        decomp_qi_late_minus_qi_free_norm=q_qi_late_sdss - q_qi_free_sdss,
        decomp_qi_free_minus_mond_iso_shape=q_qi_free_sdss - q_mond_iso_sdss,
        decomp_mond_iso_minus_mond_efe_lss=q_mond_iso_sdss - q_mond_efe_max_sdss,
        boot_delta_q_qi_late_minus_mond_efe_16_50_84=[float(np.percentile(dq_qi_late_vs_mond_efe, q)) for q in (16, 50, 84)],
    )

    # 3. Cosmic-web distance zones (Chae et al. 2021 Sec. 4.1–4.2: <11, 11-30, 30-60 underdense void, >=60 Great Wall)
    zone_bounds = [(0.0, 11.0, "Local Volume (< 11 Mpc)"),
                   (11.0, 30.0, "Nearby Virgo/UMa (11–30 Mpc)"),
                   (30.0, 60.0, "Underdense zone (30–60 Mpc)"),
                   (60.0, 500.0, "CfA2 / Perseus–Pisces (≥ 60 Mpc)")]
    zone_stats = []
    for d_lo, d_hi, zlab in zone_bounds:
        zsub = [r for r in galaxy_records if d_lo <= r["D0"] < d_hi and r["a1b"]["qi_late"]["low_x0"] is not None]
        zrec = dict(label=zlab, d_range=[d_lo, d_hi], n=len(zsub),
                    n_primary_dist=sum(r["distance_method"] in (2, 3, 5) for r in zsub))
        for tag, mode, mk in (("qi_late_fid", "fiducial", "qi_late"),
                              ("qi_late_a1b", "a1b", "qi_late"),
                              ("qi_free_a1b", "a1b", "qi_free"),
                              ("mond_a1b", "a1b", "mond_simple")):
            vals = np.array([r[mode][mk]["low_x0"][0] for r in zsub if r[mode][mk]["low_x0"] is not None])
            med = float(np.median(vals))
            bmeds = [float(np.median(rng.choice(vals, size=len(vals), replace=True))) for _ in range(boot)]
            zrec[tag] = [med, float(np.percentile(bmeds, 16)), float(np.percentile(bmeds, 84))]
        zone_stats.append(zrec)

    # 4. Golden (NGC5055, NGC5033) vs Isolated Control (NGC1090, NGC6674) quartet
    # Evaluated at A1b global MOND scale a0_mond (with eN scaled from 1.2e-10 to a0_mond).
    quartet = {}
    g_map = {g["name"]: g for g in gals}
    for gn in ("NGC5055", "NGC5033", "NGC1090", "NGC6674"):
        r = next(x for x in galaxy_records if x["name"] == gn)
        g = g_map[gn]
        in_sdss_flag = "eN_max" in r
        eN_1p2 = r["eN_max"] if in_sdss_flag else env_2m[gn]["eN_equiv"]
        eN_scaled = eN_1p2 * (A0_CANON / a0_mond)
        env_src = "SDSS max_clustering" if in_sdss_flag else "2M++ eN_equiv (outside SDSS)"
        rf_mond_lss = fit_galaxy_custom(g, lambda gb, en=eN_scaled: gb * nu_aqual_efe(gb / a0_mond, en))
        quartet[gn] = dict(
            role="golden (high e_env)" if gn in ("NGC5055", "NGC5033") else "control (isolated)",
            distance_method=A1b.DISTANCE_METHODS[g["distance_method"]],
            D0=g["D0"], eD=g["eD"],
            a0_for_q_mond=a0_mond,
            env_source_for_q_efe=env_src,
            eN_1p2=float(eN_1p2),
            eN_scaled_at_a1b_a0=float(eN_scaled),
            e_env_2m_erratum=r["e_env_2m"],
            log_eN_sdss_max=r.get("log_eN_max"),
            qi_late_fid=list(r["fiducial"]["qi_late"]["low_x0"][:2]),
            qi_late_a1b=list(r["a1b"]["qi_late"]["low_x0"][:2]),
            qi_free_a1b=list(r["a1b"]["qi_free"]["low_x0"][:2]),
            mond_a1b=list(r["a1b"]["mond_simple"]["low_x0"][:2]),
            q_qi_late=r["a1b_fit_info"]["qi_late"]["q_total"],
            q_qi_free=r["a1b_fit_info"]["qi_free"]["q_total"],
            q_mond_iso=r["a1b_fit_info"]["mond_simple"]["q_total"],
            q_mond_lss_efe=rf_mond_lss["q_total"],
            delta_q_mond_lss_efe_minus_iso_at_a1b_a0=rf_mond_lss["q_total"] - r["a1b_fit_info"]["mond_simple"]["q_total"],
            pull_D_qi_late=r["a1b_fit_info"]["qi_late"]["pull_D"],
            pull_D_mond_iso=r["a1b_fit_info"]["mond_simple"]["pull_D"],
            pull_D_mond_lss_efe=(rf_mond_lss["D"] - g["D0"]) / g["eD"],
        )

    # 5. Synthetic SPARC mock power calibration (n_mocks realisations × 5 scenarios across all 93 SDSS galaxies,
    #    calibrated to Desmond 2023 / real Q/N_pts ≈ 3.88 with sig_int = 0.030 dex, profiling a_0 freely for ΔQ)
    print(f"Running {n_mocks} synthetic SPARC realisations × 5 scenarios (sig_int=0.030 dex, profiled-a0 ΔQ)...", flush=True)
    sub_gals_mock = sdss_gals
    le_arr = [env_sdss[g["name"]]["log_eN_max"] for g in sub_gals_mock]
    ele_arr = [env_sdss[g["name"]]["err_log_eN_max"] for g in sub_gals_mock]

    mock_power = dict(
        intrinsic_scatter_model=dict(
            sigma_int_dex=0.030,
            reference="Calibrated to match real 93-galaxy Q_MOND,iso/N_pts ≈ 3.88; Desmond (2023) reports σ_int = 0.034 ± 0.001 (stat) ± 0.001 (sys) dex (i.i.d. per point)",
            real_sdss_q_per_pt_mond_iso=q_mond_iso_sdss / n_sdss_pts,
            mock_profile_grid_log_a=[-10.12, -9.60, 14],
            data_profile_grid_log_a=[float(grid_efe[0]), float(grid_efe[-1]), int(len(grid_efe))],
        )
    )
    obs_dq = q_mond_efe_max_sdss - q_mond_iso_sdss
    scen_list = (
        ("qi_no_efe", 1),
        ("qi_calibrated_no_efe", 5),
        ("mond_isolated", 2),
        ("mond_aqual_efe", 3),
        ("lcdm_pos_env", 4),
    )
    for scen, s_block in scen_list:
        mjobs = [(seed + 10000 * s_block + i, sub_gals_mock, le_arr, ele_arr, scen, la_qi_free, la_mond)
                 for i in range(n_mocks)]
        with mp.Pool(procs) as pool:
            out_mocks = pool.map(_mock_worker, mjobs, chunksize=4)
        fid_res = [x[0] for x in out_mocks]
        fit_res = [x[1] for x in out_mocks]
        dqs = [x[2] for x in out_mocks]
        qpts = [x[3] for x in out_mocks]
        la_isos = [x[4] for x in out_mocks]
        la_efes = [x[5] for x in out_mocks]
        mock_power[scen] = dict(
            mean_q_per_pt_mond_iso=float(np.mean(qpts)),
            sd_q_per_pt_mond_iso=float(np.std(qpts, ddof=1)),
            mean_fitted_a0_mond_iso=float(np.mean(10.0 ** np.array(la_isos))),
            fitted_log_a_iso_min_max=[float(np.min(la_isos)), float(np.max(la_isos))],
            fitted_log_a_efe_min_max=[float(np.min(la_efes)), float(np.max(la_efes))],
            max_fitted_log_a_efe=float(np.max(la_efes)),
            dq_mond_efe_minus_iso_16_50_84=[float(np.percentile(dqs, q)) for q in (16, 50, 84)],
            dq_mond_efe_minus_iso_2p5_97p5=[float(np.percentile(dqs, q)) for q in (2.5, 97.5)],
            dq_mond_efe_minus_iso_le_obs_frac=float(np.mean(np.array(dqs) <= obs_dq)),
        )
        for mlabel, res_list in (("fiducial", fid_res), ("a1b", fit_res)):
            rs = [x[0] for x in res_list]
            taus = [x[1] for x in res_list]
            sls = [x[2] for x in res_list]
            mock_power[scen][mlabel] = dict(
                n_mocks=n_mocks,
                r_16_50_84=[float(np.percentile(rs, q)) for q in (16, 50, 84)],
                tau_16_50_84=[float(np.percentile(taus, q)) for q in (16, 50, 84)],
                slope_16_50_84=[float(np.percentile(sls, q)) for q in (16, 50, 84)],
                slope_2p5_97p5=[float(np.percentile(sls, q)) for q in (2.5, 97.5)],
                slopes=[round(float(v), 5) for v in sls],
                taus=[round(float(v), 5) for v in taus],
            )

    obs_main = correlations["sdss_max_clust_low_x0"]
    mock_power["observed"] = dict(
        qi_late_fid_slope=obs_main["fiducial"]["qi_late"]["slope_dex_per_dex"],
        qi_late_a1b_slope=obs_main["a1b"]["qi_late"]["slope_dex_per_dex"],
        qi_free_a1b_slope=obs_main["a1b"]["qi_free"]["slope_dex_per_dex"],
        mond_a1b_slope=obs_main["a1b"]["mond_simple"]["slope_dex_per_dex"],
        qi_late_fid_tau=obs_main["fiducial"]["qi_late"]["kendall_tau"],
        qi_late_a1b_tau=obs_main["a1b"]["qi_late"]["kendall_tau"],
        mond_a1b_tau=obs_main["a1b"]["mond_simple"]["kendall_tau"],
        delta_q_mond_lss_efe_minus_isolated=q_mond_efe_max_sdss - q_mond_iso_sdss,
    )

    make_figures(sdss_rows, zone_stats, quartet, mock_power, a0_mond)

    result = dict(
        data=dict(sparc_sha256=sparc_sums, efe_tables_sha256=efe_sums),
        scales=dict(
            theta_late_m=A1.THETA_LATE, aq_late=AQ_LATE,
            theta_a1b_m=2.0 * C * C / aq_free, aq_a1b=aq_free,
            a0_mond_a1b=a0_mond, a0_canon=A0_CANON,
        ),
        chae2021_etilde_cross_check=dict(
            etilde_env_definition="0.5 * (etilde_env_max + etilde_env_no) per Chae et al. (2021) Sec. 4.2 & Fig. 9",
            n_chae2021_full_sdss_low_x0=len(full_90_names),
            pearson_r_chae2021_full_90=float(r_c21_90),
            p_r_chae2021_full_90=float(p_r_c21_90),
            kendall_tau_chae2021_full_90=float(tau_c21_90),
            p_tau_chae2021_full_90=float(p_tau_c21_90),
            n_sdss_quality_cut_low_x0=len(sdss_p_qual),
            pearson_r_etilde_fit_vs_env_mean=float(r_c21_82),
            p_r_qual_82=float(p_r_c21_82),
            kendall_tau_etilde_fit_vs_env_mean=float(tau_c21_82),
            p_tau=float(p_tau_c21_82),
        ),
        multiple_testing_audit=multiple_testing_audit,
        correlations=correlations,
        sdss_fit_comparison=sdss_fit_comparison,
        cosmic_web_zones=zone_stats,
        golden_control_quartet=quartet,
        mock_power=mock_power,
    )
    OUT.mkdir(exist_ok=True)
    (OUT / "results.json").write_text(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    write_summary(result)
    return result


def write_summary(res):
    c_main = res["correlations"]["sdss_max_clust_low_x0"]
    a0_m = res["scales"]["a0_mond_a1b"] * 1e10
    lines = [
        "<!-- generated by efe_sparc.py; do not edit -->",
        "# A12 Summary: External Field Effect Discriminator in SPARC",
        "",
        "## 1. Outer low-acceleration residual correlations with SDSS baryonic external field (`max_clustering`, x₀ < −10.6)",
        "",
        "Negative slopes/correlations correspond to declining outer rotation curves in stronger external fields (MOND+EFE direction); "
        "zero corresponds to Quantized Inertia (no EFE); positive corresponds to the ΛCDM halo-environment sign (Paranjape & Sheth 2022).",
        "",
        "| Model & fit regime | Galaxies | Slope β_env (dex/dex) [boot 16–84%] | Pearson r (p_perm) | Kendall τ (p_perm) | Spearman ρ |",
        "|---|---:|---|---|---|---|",
    ]
    labels = {
        ("fiducial", "qi_late"): "Published QI (Θ = 8.8×10²⁶ m, fiducial D₀, i₀, Υ★)",
        ("a1b", "qi_late"): "Published QI (Θ = 8.8×10²⁶ m, A1b per-galaxy fit)",
        ("a1b", "qi_free"): "Editorial calibrated QI (Θ_A1b, A1b fit)",
        ("a1b", "qi_exact_eq6"): "Editorial exact Eq. 6 (a_Q = 2c²/Θ₀, A1b fit)",
        ("fiducial", "mond_simple_canon"): "MOND simple (canonical a₀ = 1.200×10⁻¹⁰, fiducial)",
        ("fiducial", "mond_simple"): f"MOND simple (A1b a₀ = {a0_m:.3f}×10⁻¹⁰, fiducial)",
        ("a1b", "mond_simple_canon"): "MOND simple (canonical a₀ = 1.200×10⁻¹⁰, A1b fit)",
        ("a1b", "mond_simple"): f"MOND simple (A1b a₀ = {a0_m:.3f}×10⁻¹⁰, A1b fit)",
    }
    for (mode, mk), lab in labels.items():
        st = c_main[mode][mk]
        blo, _, bhi = st["boot_slope_16_50_84"]
        lines.append(
            f"| {lab} | {st['n']} | {st['slope_dex_per_dex']:+.3f} [{blo:+.3f}, {bhi:+.3f}] | "
            f"{st['pearson_r']:+.3f} ({st['p_perm_r']:.3f}) | {st['kendall_tau']:+.3f} ({st['p_perm_tau']:.3f}) | "
            f"{st['spearman_rho']:+.3f} |"
        )

    lines += [
        "",
        "*Note:* Outer residuals weight rings with a 0.01-dex floor and galaxy uncertainty max(formal SE, sample SEM); "
        "WLS slopes β_env weight galaxies by 1/(σ_y² + 0.04²), requiring ≥ 3 outer points at x₀ < −10.6 (so N varies from 80 to 83 across models).",
        "",
        "## 2. Sensitivity across environmental catalogues, outer-curve metrics, and distance subsamples (`A1b` fits)",
        "",
        "*Note:* The `Galaxies` column lists Published QI's N; per-model RAR projection changes N by at most ±1–2 galaxies across columns.",
        "",
        f"| Subsample / metric | Galaxies | Published QI slope [16–84%] | Published QI τ (p) | Calibrated QI τ (p) | MOND simple (A1b a₀) τ (p) |",
        "|---|---:|---|---|---|---|",
    ]
    sub_Order = [
        ("sdss_no_clust_low_x0", "SDSS baryonic LSS (`no_clustering`, x₀ < −10.6)"),
        ("sdss_max_clust_ultra_low_x0", "SDSS deepest outskirts (x₀ < −11.0)"),
        ("sdss_max_clust_outer_rc", "SDSS structural outer disc (R > 2.5 R_d)"),
        ("sdss_max_clust_radial_downturn", "SDSS within-galaxy radial downturn (Δ_out−in)"),
        ("sdss_accurate_dist_low_x0", "SDSS primary distances only (TRGB/Cepheid/SNe)"),
        ("sdss_hubble_flow_low_x0", "SDSS Hubble-flow / UMa distances"),
        ("sdss_isolated_half_low_x0", "SDSS most-isolated half (log e_N ≤ median)"),
        ("allsky_2mpp_low_x0", "All-sky 2M++ + BORG (Chae 2020 Erratum, x₀ < −10.6; slope per dex of e_env)"),
    ]
    for skey, slab in sub_Order:
        sq = res["correlations"][skey]["a1b"]["qi_late"]
        sqf = res["correlations"][skey]["a1b"]["qi_free"]
        sm = res["correlations"][skey]["a1b"]["mond_simple"]
        if sq is None:
            continue
        blo, _, bhi = sq["boot_slope_16_50_84"]
        lines.append(
            f"| {slab} | {sq['n']} | {sq['slope_dex_per_dex']:+.3f} [{blo:+.3f}, {bhi:+.3f}] | "
            f"{sq['kendall_tau']:+.3f} ({sq['p_perm_tau']:.3f}) | "
            f"{sqf['kendall_tau']:+.3f} ({sqf['p_perm_tau']:.3f}) | "
            f"{sm['kendall_tau']:+.3f} ({sm['p_perm_tau']:.3f}) |"
        )

    mta = res["multiple_testing_audit"]
    lines += [
        "",
        f"### Multiple-testing audit: {mta['n_nominal_p_lt_0p05']} nominal p < 0.05 cells out of {mta['n_total_correlation_tests']} correlated tests",
        "",
        f"Across {mta['n_subsamples']} subsamples × {mta['n_modes']} fit modes × {mta['n_models']} models = **{mta['n_total_correlation_tests']}** "
        f"(non-independent) correlation suites, **{mta['n_sdss_a1b_nominal_p_lt_0p05']} / {mta['n_sdss_a1b_tests']}** SDSS `A1b` tests have min(p_r, p_τ, p_slope) < 0.05. "
        f"All **{mta['n_nominal_p_lt_0p05']}** nominal p < 0.05 cells across the entire grid are listed below:",
        "",
        "| Subsample | Fit mode | Model | N | Pearson r (p) | Kendall τ (p) | Slope β_env (p) |",
        "|---|---|---|---:|---|---|---|",
    ]
    for h in mta["nominal_p_lt_0p05_hits"]:
        lines.append(
            f"| `{h['subsample']}` | `{h['mode']}` | `{h['model']}` | {h['n']} | "
            f"{h['pearson_r']:+.3f} ({h['p_perm_r']:.3f}) | {h['kendall_tau']:+.3f} ({h['p_perm_tau']:.3f}) | "
            f"{h['slope_dex_per_dex']:+.3f} ({h['p_perm_slope']:.3f}) |"
        )

    fc = res["sdss_fit_comparison"]
    lines += [
        "",
        f"## 3. Direct per-galaxy fit loss Q on {fc['n_galaxies']} SDSS galaxies ({fc['n_points']} points): isolated vs fixed LSS e_{{N,env}}",
        "",
        "Each LSS-EFE run fixes every galaxy's external field to Chae et al. (2021)'s independent `max_clustering` baryonic value (zero extra per-galaxy parameters).",
        "",
        "| Comparison | ΔQ (velocity χ² + prior penalty) | Galaxy-bootstrap 16–84% |",
        "|---|---:|---|",
        f"| MOND + AQUAL LSS-EFE vs isolated MOND simple (both scale-free, k_glob = 1) | {fc['delta_q_mond_lss_efe_minus_isolated']:+.1f} | [{fc['boot_delta_q_mond_lss_efe_16_50_84'][0]:+.1f}, {fc['boot_delta_q_mond_lss_efe_16_50_84'][2]:+.1f}] |",
        f"| Editorial QI (Θ = 8.8×10²⁶ m) + LSS downturn vs published no-EFE QI (k_glob = 0) | {fc['delta_q_qi_late_lss_efe_minus_isolated_editorial']:+.1f} | [{fc['boot_delta_q_qi_late_lss_efe_16_50_84'][0]:+.1f}, {fc['boot_delta_q_qi_late_lss_efe_16_50_84'][2]:+.1f}] |",
        f"| Editorial calibrated QI + LSS downturn vs calibrated no-EFE QI (k_glob = 1) | {fc['delta_q_qi_free_lss_efe_minus_isolated_editorial']:+.1f} | [{fc['boot_delta_q_qi_free_lss_efe_16_50_84'][0]:+.1f}, {fc['boot_delta_q_qi_free_lss_efe_16_50_84'][2]:+.1f}] |",
        f"| Published no-EFE QI (Θ = 8.8×10²⁶ m) vs MOND + AQUAL LSS-EFE (+{fc['decomp_qi_late_minus_qi_free_norm']:.1f} Θ₀ norm +{fc['decomp_qi_free_minus_mond_iso_shape']:.1f} Eq. 8 shape +{fc['decomp_mond_iso_minus_mond_efe_lss']:.1f} EFE) | {fc['delta_q_qi_late_minus_mond_efe']:+.1f} | [{fc['boot_delta_q_qi_late_minus_mond_efe_16_50_84'][0]:+.1f}, {fc['boot_delta_q_qi_late_minus_mond_efe_16_50_84'][2]:+.1f}] |",
        "",
        "## 4. Cosmic-web distance zones and Chae et al. (2020) golden vs isolated control quartet",
        "",
        f"| Zone / Galaxy | N (primary-D) | Published QI (fiducial) | Published QI (A1b) | Calibrated QI (A1b) | MOND simple (A1b a₀ = {a0_m:.3f}×10⁻¹⁰) |",
        "|---|---|---|---|---|---|",
    ]
    for z in res["cosmic_web_zones"]:
        lines.append(
            f"| {z['label']} | {z['n']} ({z['n_primary_dist']}) | "
            f"{z['qi_late_fid'][0]:+.3f} [{z['qi_late_fid'][1]:+.3f}, {z['qi_late_fid'][2]:+.3f}] | "
            f"{z['qi_late_a1b'][0]:+.3f} [{z['qi_late_a1b'][1]:+.3f}, {z['qi_late_a1b'][2]:+.3f}] | "
            f"{z['qi_free_a1b'][0]:+.3f} [{z['qi_free_a1b'][1]:+.3f}, {z['qi_free_a1b'][2]:+.3f}] | "
            f"{z['mond_a1b'][0]:+.3f} [{z['mond_a1b'][1]:+.3f}, {z['mond_a1b'][2]:+.3f}] |"
        )
    for gn, qr in res["golden_control_quartet"].items():
        dq_q = qr["delta_q_mond_lss_efe_minus_iso_at_a1b_a0"]
        lines.append(
            f"| {gn} ({qr['role']}, {qr['distance_method']}, {qr['env_source_for_q_efe']}) | 1 | "
            f"{qr['qi_late_fid'][0]:+.3f} ± {qr['qi_late_fid'][1]:.3f} | "
            f"{qr['qi_late_a1b'][0]:+.3f} ± {qr['qi_late_a1b'][1]:.3f} (Q={qr['q_qi_late']:.1f}) | "
            f"{qr['qi_free_a1b'][0]:+.3f} ± {qr['qi_free_a1b'][1]:.3f} (Q={qr['q_qi_free']:.1f}) | "
            f"{qr['mond_a1b'][0]:+.3f} ± {qr['mond_a1b'][1]:.3f} (Q_iso={qr['q_mond_iso']:.1f}, Q_EFE={qr['q_mond_lss_efe']:.1f}, ΔQ={dq_q:+.1f} at A1b a₀) |"
        )

    mpw = res["mock_power"]
    isc = mpw["intrinsic_scatter_model"]
    mg = isc["mock_profile_grid_log_a"]
    dg = isc["data_profile_grid_log_a"]
    obs_dq_s = mpw["observed"]["delta_q_mond_lss_efe_minus_isolated"]
    lines += [
        "",
        f"## 5. Synthetic SPARC mock power calibration ({mpw['qi_no_efe']['a1b']['n_mocks']} realisations per scenario, σ_int = {isc['sigma_int_dex']:.3f} dex, profiled-a₀ ΔQ)",
        "",
        f"Intrinsic scatter σ_int = {isc['sigma_int_dex']:.3f} dex (i.i.d. per point; Desmond 2023 reports 0.034 ± 0.001 stat ± 0.001 sys dex) calibrates isolated-MOND fit loss Q_MOND,iso/N_pts "
        f"(mean {mpw['mond_isolated']['mean_q_per_pt_mond_iso']:.2f} ± {mpw['mond_isolated']['sd_q_per_pt_mond_iso']:.2f} in isolated-MOND mocks) "
        f"to the real 93-galaxy SDSS data ({isc['real_sdss_q_per_pt_mond_iso']:.2f}). Mock ΔQ profiles log₁₀ a₀ across [{mg[0]:.2f}, {mg[1]:.2f}] "
        f"({mg[2]}-point 0.04-dex grid + parabolic vertex; real data use a {dg[2]}-point 0.01-dex grid over [{dg[0]:.2f}, {dg[1]:.2f}], sharing the {dg[1]:.2f} ceiling), against observed ΔQ = {obs_dq_s:+.1f}.",
        "",
        "| Injected true physics | Mode | Mock Q_MOND,iso/N_pts | Mock slope β_env 16–84% [2.5–97.5%] | Mock Kendall τ 16–84% | Profiled-a₀ Mock ΔQ(MOND+EFE − iso) 16–84% [2.5–97.5%] | P(ΔQ_mock ≤ ΔQ_obs) |",
        "|---|---|---|---|---|---|---:|",
    ]
    for scen, slab in (("qi_no_efe", "Published QI (Θ₀ = 8.8×10²⁶ m, no EFE)"),
                       ("qi_calibrated_no_efe", "Editorial calibrated QI (Θ_A1b = 1.37×10²⁷ m, no EFE)"),
                       ("mond_isolated", "Isolated MOND simple (no EFE)"),
                       ("mond_aqual_efe", "MOND + AQUAL EFE (`max_clustering`)"),
                       ("lcdm_pos_env", "Editorial +0.06 dex/dex toy (ΛCDM sign)")):
        dq16, dq50, dq84 = mpw[scen]["dq_mond_efe_minus_iso_16_50_84"]
        dq2, dq97 = mpw[scen]["dq_mond_efe_minus_iso_2p5_97p5"]
        dq_str = f"{dq50:+.1f} [{dq16:+.1f}, {dq84:+.1f}] (95%: [{dq2:+.1f}, {dq97:+.1f}])"
        qpt_str = f"{mpw[scen]['mean_q_per_pt_mond_iso']:.2f}"
        ple_str = f"{mpw[scen]['dq_mond_efe_minus_iso_le_obs_frac']:.3f}"
        for mode, mlab in (("fiducial", "Fiducial (D₀, i₀, Υ★)"), ("a1b", "After A1b per-galaxy refit")):
            st = mpw[scen][mode]
            s16, s50, s84 = st["slope_16_50_84"]
            s2, s97 = st["slope_2p5_97p5"]
            t16, t50, t84 = st["tau_16_50_84"]
            lines.append(
                f"| {slab} | {mlab} | {qpt_str if mode == 'a1b' else '—'} | {s50:+.3f} [{s16:+.3f}, {s84:+.3f}] (95%: [{s2:+.3f}, {s97:+.3f}]) | "
                f"{t50:+.3f} [{t16:+.3f}, {t84:+.3f}] | {dq_str if mode == 'a1b' else '—'} | {ple_str if mode == 'a1b' else '—'} |"
            )

    (OUT / "summary.md").write_text("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--boot", type=int, default=1000)
    ap.add_argument("--mocks", type=int, default=300)
    ap.add_argument("--seed", type=int, default=20261128)
    ap.add_argument("--procs", type=int, default=max(1, (mp.cpu_count() or 2) - 1))
    ap.add_argument("--plots-only", action="store_true", help="regenerate SVG figures using cached results/results.json")
    args = ap.parse_args()
    res = run_a12(boot=args.boot, n_mocks=args.mocks, seed=args.seed, procs=args.procs, plots_only=args.plots_only)
    print((OUT / "summary.md").read_text())


if __name__ == "__main__":
    main()
