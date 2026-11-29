#!/usr/bin/env python3
"""A11: Inner vs outer SPARC rotation-curve test of Modified Inertia (Chae 2022) — QI vs MOND.

Needs numpy + scipy (see ../requirements.txt). Run from the repository root:

    .venv/bin/python -I 09-analysis/a11-inner-outer-mi/test_inner_outer_mi.py
    .venv/bin/python -I 09-analysis/a11-inner-outer-mi/inner_outer_mi.py

Self-contained on ../a1-sparc-rar-refit and ../a1b-sparc-per-galaxy (does not import A12).
Tests Mike McCulloch's published 2017 galaxy formula first (McCulloch 2017 Eq. 8 with
Theta_0 = 8.8e26 m, a_Q = 2c^2/Theta_0 = 2.043e-10 m s^-2), before comparing editorial
SPARC-calibrated Theta scales (A1 and A1b), the editorial exact solution of McCulloch 2017
Eq. 6, McCulloch's additive law, MOND simple, MOND standard, and McGaugh's empirical RAR.
"""
import argparse
import hashlib
import io
import json
import math
import multiprocessing as mp
import struct
import sys
import tarfile
import urllib.request
import zlib
from pathlib import Path

import numpy as np
from scipy.ndimage import center_of_mass, distance_transform_edt, label, maximum_filter
from scipy.optimize import linear_sum_assignment, minimize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "a1-sparc-rar-refit"))
sys.path.insert(0, str(HERE.parent / "a1b-sparc-per-galaxy"))
import rar_refit as A1  # noqa: E402
import fit_galaxies as A1b  # noqa: E402

DATA = HERE / "data"
OUT = HERE / "results"
C = A1.C
KPC = A1.KPC
LN10 = math.log(10.0)
A0_CANON = 1.2e-10
AQ_LATE = A1.theta_to_a(A1.THETA_LATE)   # 2.042625e-10 m s^-2 (Theta_0 = 8.8e26 m)
AQ_EARLY = A1.theta_to_a(A1.THETA_EARLY)  # 6.913501e-10 m s^-2 (Theta = 2.6e26 m)

CHAE22_EPRINT_URL = "https://arxiv.org/e-print/2207.11069"
FIG2_NAME = "fig_Rturn_hist.png"

# Pixel-to-data axis calibration of Chae (2022) Fig. 2 (2000 x 2500 px PNG)
X0_PX, DX_PX = 293.0, 207.75
Y6_PX, DY_PX = 1782.6, 129.615


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fetch_chae22_fig2() -> str:
    """Ensure Chae (2022, CC BY 4.0) Fig. 2 PNG exists in git-ignored data/ and return its SHA-256."""
    DATA.mkdir(exist_ok=True)
    dest = DATA / FIG2_NAME
    if not dest.exists():
        req = urllib.request.Request(
            CHAE22_EPRINT_URL,
            headers={"User-Agent": "quantized-inertia-research/1.0 (reproducible analysis)"},
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read()
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:*") as tf:
            found = False
            for m in tf.getmembers():
                if m.isfile() and Path(m.name).name == FIG2_NAME:
                    dest.write_bytes(tf.extractfile(m).read())
                    found = True
                    break
            if not found:
                raise RuntimeError(f"{FIG2_NAME} not found in {CHAE22_EPRINT_URL}")
    return sha256_file(dest)


# ---------------------------------------------------------------------------
# Self-contained RAR laws, orthogonal projection, and SPARC / A1b helpers
# ---------------------------------------------------------------------------

def nu_qi(y):
    """Authoritative QI galaxy RAR factor (McCulloch 2017 Eq. 8): sqrt(1 + 1/y)."""
    y = np.asarray(y, dtype=float)
    return np.sqrt(1.0 + 1.0 / y)


def nu_mond_simple(y):
    """MOND simple interpolating function: 1/2 + sqrt(1/4 + 1/y)."""
    y = np.asarray(y, dtype=float)
    return 0.5 + np.sqrt(0.25 + 1.0 / y)


def nu_mond_standard(y):
    """MOND standard interpolating function mu(x) = x / sqrt(1 + x^2)."""
    y = np.asarray(y, dtype=float)
    return np.sqrt(0.5 + np.sqrt(0.25 + 1.0 / (y * y)))


def nu_mcgaugh_rar(y):
    """McGaugh et al. (2016) empirical RAR interpolating function: 1 / (1 - exp(-sqrt(y)))."""
    y = np.asarray(y, dtype=float)
    return 1.0 / (-np.expm1(-np.sqrt(y)))


def nu_qi_additive(y):
    """McCulloch's additive orbit law (2010 / 2019 / 2025): g_pred = g_bar + 2c^2/Theta."""
    y = np.asarray(y, dtype=float)
    return 1.0 + 1.0 / y


def hat_nu_mond_simple(u):
    u = np.asarray(u, dtype=float)
    s = np.sqrt(0.25 + 1.0 / u)
    nu = 0.5 + s
    return -1.0 / (2.0 * u * s * nu)


def hat_nu_qi(u):
    u = np.asarray(u, dtype=float)
    return -0.5 / (1.0 + u)


def nu_aqual_efe(y, eN, beta=1.1, gamma=1.2):
    """Chae & Milgrom (2022) / Chae (2022) Eq. 6 outer-disc AQUAL EFE factor."""
    y = np.asarray(y, dtype=float)
    eN = np.maximum(np.asarray(eN, dtype=float), 0.0)
    yb = np.sqrt(y * y + (beta * eN) ** 2)
    nu0 = nu_mond_simple(yb)
    hnu = hat_nu_mond_simple(yb)
    ratio = np.where(y > 0, (beta * eN) / y, 0.0)
    return nu0 * (1.0 + (np.tanh(ratio) ** gamma) * (hnu / 3.0))


def nu_qi_efe_editorial(y, eN, beta=1.1, gamma=1.2):
    """Editorial downturn curve probe replacing nu_mond_simple with nu_qi in Chae (2022) Eq. 6."""
    y = np.asarray(y, dtype=float)
    eN = np.maximum(np.asarray(eN, dtype=float), 0.0)
    yb = np.sqrt(y * y + (beta * eN) ** 2)
    nu0 = nu_qi(yb)
    hnu = hat_nu_qi(yb)
    ratio = np.where(y > 0, (beta * eN) / y, 0.0)
    return nu0 * (1.0 + (np.tanh(ratio) ** gamma) * (hnu / 3.0))


def project_onto_rar(log_gbar, log_gobs, nu_fn, log_a):
    """Project (u, v) = (log10 g_bar, log10 g_obs) orthogonally onto f(u) = u + log10 nu(10^(u - log_a))."""
    u = np.asarray(log_gbar, dtype=float)
    v = np.asarray(log_gobs, dtype=float)
    scalar = u.ndim == 0
    u1, v1 = np.atleast_1d(u), np.atleast_1d(v)

    def f_and_derivs(x):
        y = 10.0 ** (x - log_a)
        if nu_fn is nu_qi:
            fv = x + 0.5 * np.log10(1.0 + 1.0 / y)
            fp = (1.0 + 2.0 * y) / (2.0 * (1.0 + y))
            fpp = LN10 * y / (2.0 * (1.0 + y) ** 2)
        elif nu_fn is nu_mond_simple:
            s = np.sqrt(0.25 + 1.0 / y)
            nu = 0.5 + s
            fv = x + np.log10(nu)
            fp = 1.0 - 1.0 / (2.0 * y * s * nu)
            eps = 1e-6
            fp_p = 1.0 + hat_nu_mond_simple(y * (10.0 ** eps))
            fp_m = 1.0 + hat_nu_mond_simple(y * (10.0 ** (-eps)))
            fpp = (fp_p - fp_m) / (2.0 * eps)
        else:
            eps = 1e-6
            fv = x + np.log10(nu_fn(y))
            fv_p = (x + eps) + np.log10(nu_fn(10.0 ** (x + eps - log_a)))
            fv_m = (x - eps) + np.log10(nu_fn(10.0 ** (x - eps - log_a)))
            fp = (fv_p - fv_m) / (2.0 * eps)
            fpp = (fv_p - 2.0 * fv + fv_m) / (eps * eps)
        return fv, fp, fpp

    grid = np.linspace(-14.5, -6.5, 401)
    fg, _, _ = f_and_derivs(grid)
    d2 = (grid[:, None] - u1[None, :]) ** 2 + (fg[:, None] - v1[None, :]) ** 2
    x = grid[np.argmin(d2, axis=0)].copy()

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
    dperp = -(u1 - x) * sin_t + (v1 - fv) * cos_t
    if scalar:
        return float(x[0]), float(dperp[0]), float(fp[0])
    return x, dperp, fp


def load_sparc_with_meta():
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
    """Evaluate galaxy acceleration coordinates and MLS2016 / Chae et al. (2022b) error bars."""
    f = D / g["D0"]
    s = math.sin(math.radians(g["i0"])) / math.sin(math.radians(inc))
    R = g["R"] * f
    V = g["V"] * s
    eV = g["eV"] * s
    vg2 = np.abs(g["Vg"]) * g["Vg"] * f
    vd2 = ud * np.abs(g["Vd"]) * g["Vd"] * f
    vb2 = ub * np.abs(g["Vb"]) * g["Vb"] * f
    vbar2 = np.maximum(vg2 + vd2 + vb2, 1e-6)
    gbar = vbar2 * 1e6 / (R * KPC)
    gobs = (V * V) * 1e6 / (R * KPC)
    gpred = gpred_fn(gbar)
    vpred = np.sqrt(gpred * R * KPC) / 1e3
    chi2 = float(np.sum(((V - vpred) / eV) ** 2))

    # Velocity-only error (for within-galaxy weights) and full MLS2016 (su, sv) for Chae (2022) Eq. 7
    sig_log_gobs_vel = 2.0 * (eV / V) / LN10
    fl = g["eL36"] / max(g["L36"], 1.0)
    sig_vd2 = math.hypot(0.25, fl) * np.abs(vd2)
    sig_vb2 = math.hypot(0.25, fl) * np.abs(vb2)
    sig_vg2 = 0.20 * np.abs(vg2)
    su_mls = np.sqrt(sig_vg2 ** 2 + sig_vd2 ** 2 + sig_vb2 ** 2) / (vbar2 * LN10)
    frac_D = g["eD"] / g["D0"]
    frac_i = 2.0 * math.radians(g["ei"]) / math.tan(math.radians(inc))
    sv_mls = np.sqrt((2.0 * eV / V) ** 2 + frac_i ** 2 + frac_D ** 2) / LN10

    return dict(
        R=R,
        gbar=gbar,
        gobs=gobs,
        gpred=gpred,
        log_gbar=np.log10(gbar),
        log_gobs=np.log10(gobs),
        sig_log_gobs=sig_log_gobs_vel,
        su_mls=su_mls,
        sv_mls=sv_mls,
        chi2=chi2,
    )


def fit_galaxy_custom(g, gpred_fn, x0=None):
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
    return dict(x=list(map(float, res.x)), ud=ud, ub=ub if g["bulge"] else None, D=D, inc=inc,
                chi2_data=ev["chi2"], prior_penalty=float(res.fun - ev["chi2"]), q_total=float(res.fun), curve=ev)


def draw_ebar(p, x, y_lo, y_hi, color):
    px = p.X(x)
    p.el.append(f'<line x1="{px:.1f}" x2="{px:.1f}" y1="{p.Y(y_lo):.1f}" y2="{p.Y(y_hi):.1f}" stroke="{color}" stroke-width="1.4" stroke-opacity="0.75"/>')


# ---------------------------------------------------------------------------
# Pure-stdlib + NumPy PNG RGB reader & Split Builders
# ---------------------------------------------------------------------------

def read_png_rgb(path: Path) -> np.ndarray:
    """Decode an 8-bit RGB/RGBA PNG file into a (H, W, 3) float32 array using stdlib struct + zlib."""
    raw = path.read_bytes()
    if raw[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Not a valid PNG file: {path}")
    pos = 8
    idat = bytearray()
    w = h = ct = 0
    while pos < len(raw):
        ln, ctype = struct.unpack(">I4s", raw[pos:pos + 8])
        cdata = raw[pos + 8:pos + 8 + ln]
        pos += 12 + ln
        if ctype == b"IHDR":
            w, h, bd, ct, comp, filt, inter = struct.unpack(">IIBBBBB", cdata)
            if bd != 8 or inter != 0 or ct not in (2, 6):
                raise ValueError(f"Unsupported PNG format bd={bd}, ct={ct}, inter={inter}")
        elif ctype == b"IDAT":
            idat.extend(cdata)
    bpp = 4 if ct == 6 else 3
    dec = zlib.decompress(bytes(idat))
    stride = w * bpp
    im = np.zeros((h, w, bpp), dtype=np.uint8)
    prev = np.zeros(stride, dtype=np.int32)
    idx = 0
    for y in range(h):
        ft = dec[idx]
        row = np.frombuffer(dec[idx + 1:idx + 1 + stride], dtype=np.uint8).astype(np.int32).copy()
        idx += 1 + stride
        if ft == 1:
            for x in range(bpp, stride):
                row[x] = (row[x] + row[x - bpp]) & 255
        elif ft == 2:
            row = (row + prev) & 255
        elif ft == 3:
            for x in range(stride):
                a = row[x - bpp] if x >= bpp else 0
                row[x] = (row[x] + ((a + prev[x]) >> 1)) & 255
        elif ft == 4:
            for x in range(stride):
                a = row[x - bpp] if x >= bpp else 0
                b = prev[x]
                c = prev[x - bpp] if x >= bpp else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                row[x] = (row[x] + pr) & 255
        im[y] = row.reshape(w, bpp)
        prev = row
    return im[:, :, :3].astype(np.float32)


def reconstruct_chae22_fig2_split(gals, png_path: Path) -> dict:
    """Reconstruct Chae (2022) R_turn / R_d from Fig. 2 (fig_Rturn_hist.png) via sub-pixel
    dot extraction + Hungarian assignment to discrete SPARC ring radii.

    NOTE: Chae (2022) did not publish a machine-readable R_turn table. This plot-digitised
    reconstruction matches the published full-sample counts (108 + 44 = 152 galaxies;
    1,413 inner + 1,684 outer = 3,097 points), pure-disc outer points (680), and gas-rich
    inner points (336 across 29 galaxies), while giving 636 inner points on pure-disc
    galaxies with outer segments where Chae (§3.2) reports 607 (+29-point discrepancy).
    Exact per-ring identity with the unpublished file remains [!UNVERIFIED].
    """
    im = read_png_rgb(png_path)
    sub = im[941:1782, 293:2371]
    R, G, B = sub[:, :, 0], sub[:, :, 1], sub[:, :, 2]
    red_mask = (R > 165) & (G < 95) & (B < 95)
    blue_mask = (B > 130) & (R < 95)
    red_mask[:164, 752:] = False
    blue_mask[:164, 752:] = False

    dots = []
    lbl_r, nr = label(red_mask)
    for i in range(1, nr + 1):
        m = lbl_r == i
        cnt = max(1, int(round(int(m.sum()) / 69.0)))
        if cnt == 1:
            yc, xc = center_of_mass(m)
            dots.append(((xc + 293.0 - X0_PX) / DX_PX, 6.0 + (Y6_PX - (yc + 941.0)) / DY_PX, True))
        else:
            dt = distance_transform_edt(m)
            peaks = (dt == maximum_filter(dt, size=4)) & (dt > 1.5)
            py, px = np.where(peaks)
            for k in np.argsort(-dt[py, px])[:cnt]:
                dots.append(((px[k] + 293.0 - X0_PX) / DX_PX, 6.0 + (Y6_PX - (py[k] + 941.0)) / DY_PX, True))

    lbl_b, nb = label(blue_mask)
    for i in range(1, nb + 1):
        m = lbl_b == i
        area = int(m.sum())
        if area < 15:
            continue
        ys, xs = np.where(m)
        span = max(int(ys.max() - ys.min() + 1), int(xs.max() - xs.min() + 1))
        cnt = max(1, int(round(area / 62.0)))
        if span >= 12 and cnt == 1:
            cnt = 2
        if cnt == 1:
            yc, xc = center_of_mass(m)
            dots.append(((xc + 293.0 - X0_PX) / DX_PX, 6.0 + (Y6_PX - (yc + 941.0)) / DY_PX, False))
        else:
            dt = distance_transform_edt(m)
            peaks = (dt == maximum_filter(dt, size=4)) & (dt >= 1.5)
            py, px = np.where(peaks)
            for k in np.argsort(-dt[py, px])[:cnt]:
                dots.append(((px[k] + 293.0 - X0_PX) / DX_PX, 6.0 + (Y6_PX - (py[k] + 941.0)) / DY_PX, False))

    in_frame = [g for g in gals if g["name"] not in ("DDO154", "NGC3741")]
    cost = np.full((len(in_frame), len(dots)), 1e6)
    for gi, g in enumerate(in_frame):
        Rd = g["Rdisk"]
        logL = math.log10(g["L36"])
        ring_rds = np.concatenate(([0.0], g["R"] / Rd))
        rmax_rd = float(ring_rds[-1])
        for di, (xd, yd, is_red) in enumerate(dots):
            dy = (logL - yd) / 0.008
            if abs(logL - yd) > 0.06:
                continue
            if is_red:
                dx = (rmax_rd - xd) / 0.012
                if abs(rmax_rd - xd) < 0.06:
                    cost[gi, di] = dy * dy + dx * dx
            else:
                if xd <= rmax_rd + 0.05:
                    min_rd = float(np.min(np.abs(ring_rds - xd)))
                    if min_rd < 0.06:
                        cost[gi, di] = dy * dy + (min_rd / 0.012) ** 2

    ri, ci = linear_sum_assignment(cost)
    split = {}
    for gi, di in zip(ri, ci):
        if cost[gi, di] >= 1e5:
            continue
        g = in_frame[gi]
        xd, _, is_red = dots[di]
        ring_rds = np.concatenate(([0.0], g["R"] / g["Rdisk"]))
        rturn_rd = float(ring_rds[-1]) if is_red else float(ring_rds[int(np.argmin(np.abs(ring_rds - xd)))])
        split[g["name"]] = dict(rturn_over_rd=rturn_rd, rising_only=bool(is_red))

    for g in in_frame:
        if g["name"] in split:
            continue
        logL = math.log10(g["L36"])
        yp = int(round(Y6_PX - (logL - 6.0) * DY_PX))
        strip = im[yp - 2:yp + 3, 293:2371]
        b_cols = np.where((strip[:, :, 2] - strip[:, :, 0]).max(axis=0) > 60)[0] + 293
        cand_x = [(c - X0_PX) / DX_PX for c in b_cols]
        ring_rds = np.concatenate(([0.0], g["R"] / g["Rdisk"]))
        best_r = float(min(ring_rds, key=lambda rr: min(abs(rr - cx) for cx in cand_x)))
        split[g["name"]] = dict(rturn_over_rd=best_r, rising_only=False)

    # Blob extraction recovers 149 centroids (106 blue + 43 red) and the strip scan above resolves the 150th
    # in-frame dot (NGC5585). Only two of the 152 SPARC galaxies have transition radii R_turn/R_d > 10 beyond
    # Fig. 2's x <= 10 axis (30 have R_max/R_d > 10, 28 of which turn over at R_turn/R_d <= 8.64):
    # - NGC3741 (R_max/R_d = 35.0) rises to its last measured point -> the 44th rising-only galaxy;
    # - DDO154 (R_max/R_d = 16.0) flattens after its 8th ring, 0-based index 7 (R[7]/R_d = 10.68; 8 inner + 4 outer pts),
    #   which is the 108th outer-bearing galaxy and the unique ring split matching Chae's 1,413 total inner
    #   points and 336 gas-dominated inner points.
    g_map = {g["name"]: g for g in gals}
    split["NGC3741"] = dict(rturn_over_rd=float(g_map["NGC3741"]["R"][-1] / g_map["NGC3741"]["Rdisk"]), rising_only=True)
    split["DDO154"] = dict(rturn_over_rd=float(g_map["DDO154"]["R"][7] / g_map["DDO154"]["Rdisk"]), rising_only=False)
    return split


def kinematic_plateau_split(gals, frac_tol=0.08, min_outer=3) -> dict:
    """Algorithmic kinematic plateau split (8% / 1.5σ_V tolerance, ≥3 outer points; no per-galaxy visual inspection)."""
    out = {}
    for g in gals:
        R_rd = g["R"] / g["Rdisk"]
        V, eV = g["V"], g["eV"]
        n = len(V)
        if n < 5:
            out[g["name"]] = dict(rturn_over_rd=float(R_rd[-1]), rising_only=True)
            continue
        v_out = float(np.mean(V[-3:]))
        k_start = n
        for k in range(n - 1, -1, -1):
            tol = max(frac_tol * v_out, 1.5 * float(eV[k]))
            if abs(float(V[k]) - v_out) <= tol:
                k_start = k
            else:
                break
        n_outer = n - k_start
        if n_outer < min_outer:
            out[g["name"]] = dict(rturn_over_rd=float(R_rd[-1]), rising_only=True)
        elif k_start == 0:
            out[g["name"]] = dict(rturn_over_rd=0.0, rising_only=False)
        else:
            out[g["name"]] = dict(rturn_over_rd=float(R_rd[k_start - 1]), rising_only=False)
    return out


def structural_split(gals, multiple=2.5, scale_key="Rdisk") -> dict:
    """Purely photometric split: inner R <= multiple * R_scale vs outer R > multiple * R_scale."""
    out = {}
    for g in gals:
        r_scale = g[scale_key]
        r_cut_rd = multiple * (r_scale / g["Rdisk"])
        has_outer = bool(np.any((g["R"] / g["Rdisk"]) > r_cut_rd + 1e-9))
        out[g["name"]] = dict(rturn_over_rd=float(r_cut_rd), rising_only=not has_outer)
    return out


def split_masks_for_galaxy(g, split_entry):
    r_rd = g["R"] / g["Rdisk"]
    rt = split_entry["rturn_over_rd"]
    if split_entry["rising_only"]:
        m_in = np.ones(len(r_rd), dtype=bool)
        m_out = np.zeros(len(r_rd), dtype=bool)
    else:
        m_in = r_rd <= rt + 1e-7
        m_out = ~m_in
    return m_in, m_out


# ---------------------------------------------------------------------------
# Residual Summaries & Galaxy-Cluster Bootstrap
# ---------------------------------------------------------------------------

def clipped_mean(arr, n_iter=3, clip_sig=3.0) -> float:
    x = np.asarray(arr, dtype=float)
    for _ in range(n_iter):
        if len(x) < 5:
            break
        med = float(np.median(x))
        mad_sig = 1.4826 * float(np.median(np.abs(x - med)))
        if mad_sig < 1e-9:
            break
        keep = np.abs(x - med) <= clip_sig * mad_sig
        if int(np.sum(keep)) < 5:
            break
        x = x[keep]
    return float(np.mean(x))


def evaluate_stacked_split(gal_curves, split_dict, nu_fn, log_a, rng, n_boot=1000, gal_filter=None):
    use_gals = [gc for gc in gal_curves if (gal_filter is None or gal_filter(gc))]

    per_gal_in_dp, per_gal_out_dp = [], []
    per_gal_in_vg, per_gal_out_vg = [], []
    per_gal_in_w, per_gal_out_w = [], []

    for gc in use_gals:
        m_in, m_out = split_masks_for_galaxy(gc["g"], split_dict[gc["name"]])
        _, dp, fp = project_onto_rar(gc["log_gbar"], gc["log_gobs"], nu_fn, log_a)
        vg = gc["log_gobs"] - (gc["log_gbar"] + np.log10(nu_fn(10.0 ** (gc["log_gbar"] - log_a))))
        cos_t = 1.0 / np.sqrt(1.0 + fp * fp)
        sig_dp = np.hypot(gc["sig_log_gobs"] * cos_t, 0.04)
        w_dp = 1.0 / (sig_dp * sig_dp)

        per_gal_in_dp.append(dp[m_in])
        per_gal_out_dp.append(dp[m_out])
        per_gal_in_vg.append(vg[m_in])
        per_gal_out_vg.append(vg[m_out])
        per_gal_in_w.append(w_dp[m_in])
        per_gal_out_w.append(w_dp[m_out])

    in_dp = np.concatenate(per_gal_in_dp)
    out_dp = np.concatenate(per_gal_out_dp)
    in_vg = np.concatenate(per_gal_in_vg)
    out_vg = np.concatenate(per_gal_out_vg)
    in_w = np.concatenate(per_gal_in_w)
    out_w = np.concatenate(per_gal_out_w)

    mean_in = float(np.mean(in_dp))
    mean_out = float(np.mean(out_dp))
    diff_mean = mean_in - mean_out
    med_in = float(np.median(in_dp))
    med_out = float(np.median(out_dp))
    diff_med = med_in - med_out
    clip_in = clipped_mean(in_dp)
    clip_out = clipped_mean(out_dp)
    diff_clip = clip_in - clip_out
    wmean_in = float(np.sum(in_w * in_dp) / np.sum(in_w))
    wmean_out = float(np.sum(out_w * out_dp) / np.sum(out_w))
    diff_wmean = wmean_in - wmean_out
    vmean_in = float(np.mean(in_vg))
    vmean_out = float(np.mean(out_vg))
    diff_vmean = vmean_in - vmean_out

    se_indep_in = float(np.std(in_dp, ddof=1) / math.sqrt(len(in_dp)))
    se_indep_out = float(np.std(out_dp, ddof=1) / math.sqrt(len(out_dp)))
    se_indep_diff = math.hypot(se_indep_in, se_indep_out)

    n_g = len(use_gals)
    b_diff_mean = np.empty(n_boot)
    b_diff_med = np.empty(n_boot)
    b_diff_clip = np.empty(n_boot)
    b_diff_vmean = np.empty(n_boot)
    for b in range(n_boot):
        idx = rng.integers(0, n_g, size=n_g)
        bi = np.concatenate([per_gal_in_dp[k] for k in idx])
        bo = np.concatenate([per_gal_out_dp[k] for k in idx])
        vi = np.concatenate([per_gal_in_vg[k] for k in idx])
        vo = np.concatenate([per_gal_out_vg[k] for k in idx])
        b_diff_mean[b] = float(np.mean(bi) - np.mean(bo))
        b_diff_med[b] = float(np.median(bi) - np.median(bo))
        b_diff_clip[b] = clipped_mean(bi) - clipped_mean(bo)
        b_diff_vmean[b] = float(np.mean(vi) - np.mean(vo))

    se_cluster_diff = float(np.std(b_diff_mean, ddof=1))
    se_cluster_med = float(np.std(b_diff_med, ddof=1))
    se_cluster_clip = float(np.std(b_diff_clip, ddof=1))
    se_cluster_vmean = float(np.std(b_diff_vmean, ddof=1))

    paired_diffs = []
    for k in range(n_g):
        if len(per_gal_in_dp[k]) >= 2 and len(per_gal_out_dp[k]) >= 2:
            paired_diffs.append(float(np.mean(per_gal_in_dp[k]) - np.mean(per_gal_out_dp[k])))
    paired_arr = np.array(paired_diffs)
    paired_mean = float(np.mean(paired_arr)) if len(paired_arr) else 0.0
    paired_se = float(np.std(paired_arr, ddof=1) / math.sqrt(len(paired_arr))) if len(paired_arr) > 1 else 0.0

    return dict(
        n_galaxies=n_g,
        n_inner=int(len(in_dp)),
        n_outer=int(len(out_dp)),
        mean_perp_in=mean_in,
        mean_perp_out=mean_out,
        diff_perp_mean=diff_mean,
        med_perp_in=med_in,
        med_perp_out=med_out,
        diff_perp_med=diff_med,
        clip_perp_in=clip_in,
        clip_perp_out=clip_out,
        diff_perp_clip=diff_clip,
        wmean_perp_diff=diff_wmean,
        mean_vert_in=vmean_in,
        mean_vert_out=vmean_out,
        diff_vert_mean=diff_vmean,
        se_point_indep=se_indep_diff,
        z_point_indep=diff_mean / se_indep_diff if se_indep_diff > 0 else 0.0,
        se_galaxy_cluster=se_cluster_diff,
        z_galaxy_cluster=diff_mean / se_cluster_diff if se_cluster_diff > 0 else 0.0,
        se_med_galaxy_cluster=se_cluster_med,
        z_med_galaxy_cluster=diff_med / se_cluster_med if se_cluster_med > 0 else 0.0,
        se_clip_galaxy_cluster=se_cluster_clip,
        z_clip_galaxy_cluster=diff_clip / se_cluster_clip if se_cluster_clip > 0 else 0.0,
        z_vert_galaxy_cluster=diff_vmean / se_cluster_vmean if se_cluster_vmean > 0 else 0.0,
        boot_diff_perp_16_50_84=[float(np.percentile(b_diff_mean, q)) for q in (16, 50, 84)],
        n_paired_galaxies=int(len(paired_arr)),
        paired_within_gal_diff=paired_mean,
        paired_within_gal_se=paired_se,
        paired_within_gal_z=paired_mean / paired_se if paired_se > 0 else 0.0,
    )


# ---------------------------------------------------------------------------
# Chae (2022) Eq. 6 Curve & Eq. 7 Orthogonal Likelihood (MLS2016 errors)
# ---------------------------------------------------------------------------

def _etilde_n2ll(xg, u_pts, v_pts, su2, sv2, curve_kind, log_a, etilde):
    """Smooth exact projection onto piecewise-linear curve segments for Chae (2022) Eq. 7."""
    y = 10.0 ** (xg - log_a)
    eN = max(0.0, float(etilde)) ** 2
    nu = nu_aqual_efe(y, eN) if curve_kind == "mond_aqual" else nu_qi_efe_editorial(y, eN)
    fg = xg + np.log10(nu)
    dx_seg = xg[1:] - xg[:-1]
    df_seg = fg[1:] - fg[:-1]
    l2_seg = dx_seg * dx_seg + df_seg * df_seg
    slope_seg = df_seg / dx_seg

    ux = u_pts[None, :] - xg[:-1, None]
    vy = v_pts[None, :] - fg[:-1, None]
    t = np.clip((ux * dx_seg[:, None] + vy * df_seg[:, None]) / l2_seg[:, None], 0.0, 1.0)
    rx = ux - t * dx_seg[:, None]
    ry = vy - t * df_seg[:, None]
    d2 = rx * rx + ry * ry
    imin = np.argmin(d2, axis=0)
    dperp2 = d2[imin, np.arange(len(u_pts))]
    gam = slope_seg[imin]
    # Chae (2022) Eq. 7: s_theta^2 sigma_u^2 + c_theta^2 sigma_v^2 = (gamma^2 su^2 + sv^2)/(1 + gamma^2)
    sperp2 = (gam * gam * su2 + sv2) / (1.0 + gam * gam)
    return float(np.sum(dperp2 / sperp2 + np.log(sperp2)))


def fit_etilde_orthogonal(u_pts, v_pts, su_pts, sv_pts, curve_kind="mond_aqual", fixed_log_a=None):
    """Maximize Chae (2022) Eq. 7 orthogonal curve-fit likelihood for (log10 a_scale, etilde)."""
    u_pts = np.asarray(u_pts, dtype=float)
    v_pts = np.asarray(v_pts, dtype=float)
    su2 = np.asarray(su_pts, dtype=float) ** 2
    sv2 = np.asarray(sv_pts, dtype=float) ** 2
    xg = np.linspace(-13.2, -7.8, 109)

    def neg2lnL(params):
        if fixed_log_a is None:
            log_a, etilde = float(params[0]), float(params[1])
        else:
            log_a, etilde = float(fixed_log_a), float(params[0])
        return _etilde_n2ll(xg, u_pts, v_pts, su2, sv2, curve_kind, log_a, etilde)

    if fixed_log_a is None:
        init = [-9.92 if curve_kind == "mond_aqual" else math.log10(AQ_LATE), 0.10]
        bnds = [(-10.5, -9.3), (0.0, 0.5)]
    else:
        init = [0.10]
        bnds = [(0.0, 0.5)]

    res = minimize(neg2lnL, init, method="L-BFGS-B", bounds=bnds, options={"ftol": 1e-8, "eps": 1e-4})
    if fixed_log_a is None:
        la_hat, et_hat = float(res.x[0]), max(0.0, float(res.x[1]))
    else:
        la_hat, et_hat = float(fixed_log_a), max(0.0, float(res.x[0]))
    return dict(log_a=la_hat, a_scale=10.0 ** la_hat, etilde=et_hat, eN=et_hat * et_hat, obj=float(res.fun))


def _etilde_boot_worker(args):
    bi_u, bi_v, bi_su, bi_sv, bo_u, bo_v, bo_su, bo_sv, ckind, fix_la = args
    bfi = fit_etilde_orthogonal(bi_u, bi_v, bi_su, bi_sv, ckind, fix_la)
    bfo = fit_etilde_orthogonal(bo_u, bo_v, bo_su, bo_sv, ckind, fix_la)
    return bfi["log_a"], bfi["etilde"], bfo["log_a"], bfo["etilde"]


def run_etilde_comparison(gal_curves, split_dict, rng, n_boot=500, procs=4):
    """Run Chae (2022) Eq. 6 + Eq. 7 (a_scale, etilde) inner vs outer fits using standard RAR
    error propagation (su_mls, sv_mls), plus galaxy-cluster bootstrap (including boundary mass at etilde_out = 0).
    """
    per_gal = []
    for gc in gal_curves:
        m_in, m_out = split_masks_for_galaxy(gc["g"], split_dict[gc["name"]])
        u, v = gc["log_gbar"], gc["log_gobs"]
        su, sv = gc["su_mls"], gc["sv_mls"]
        per_gal.append(dict(
            in_u=u[m_in], in_v=v[m_in], in_su=su[m_in], in_sv=sv[m_in],
            out_u=u[m_out], out_v=v[m_out], out_su=su[m_out], out_sv=sv[m_out],
        ))

    def concat_sub(idxs, prefix):
        u = np.concatenate([per_gal[k][f"{prefix}_u"] for k in idxs])
        v = np.concatenate([per_gal[k][f"{prefix}_v"] for k in idxs])
        su = np.concatenate([per_gal[k][f"{prefix}_su"] for k in idxs])
        sv = np.concatenate([per_gal[k][f"{prefix}_sv"] for k in idxs])
        return u, v, su, sv

    all_idx = list(range(len(per_gal)))
    in_u, in_v, in_su, in_sv = concat_sub(all_idx, "in")
    out_u, out_v, out_su, out_sv = concat_sub(all_idx, "out")
    xg = np.linspace(-13.2, -7.8, 109)

    configs = [
        ("mond_aqual_free_a0", "mond_aqual", None),
        ("qi_editorial_free_theta", "qi_efe_edit", None),
        ("qi_editorial_fixed_theta_late", "qi_efe_edit", math.log10(AQ_LATE)),
    ]
    out = {}
    n_g = len(per_gal)
    boot_indices = [rng.integers(0, n_g, size=n_g) for _ in range(n_boot)]

    with mp.Pool(procs) as pool:
        for key, ckind, fix_la in configs:
            fin = fit_etilde_orthogonal(in_u, in_v, in_su, in_sv, ckind, fix_la)
            fout = fit_etilde_orthogonal(out_u, out_v, out_su, out_sv, ckind, fix_la)

            # 2D Hessian / profile point-independent SE on etilde (accounting for log_a covariance when log_a is free)
            def se_point_profile(u, v, su, sv, fit_d):
                eps = 0.006
                et0 = max(eps + 1e-4, fit_d["etilde"])
                su2, sv2 = su * su, sv * sv
                if fix_la is not None:
                    la0 = fit_d["log_a"]
                    fp = _etilde_n2ll(xg, u, v, su2, sv2, ckind, la0, et0 + eps)
                    f0 = _etilde_n2ll(xg, u, v, su2, sv2, ckind, la0, et0)
                    fm = _etilde_n2ll(xg, u, v, su2, sv2, ckind, la0, et0 - eps)
                else:
                    # Profile over log_a at et0 +- eps
                    def prof_la(et_val):
                        r = minimize(
                            lambda p: _etilde_n2ll(xg, u, v, su2, sv2, ckind, float(p[0]), et_val),
                            [fit_d["log_a"]], method="L-BFGS-B", bounds=[(-10.5, -9.3)], options={"ftol": 1e-8},
                        )
                        return float(r.fun)
                    fp, f0, fm = prof_la(et0 + eps), prof_la(et0), prof_la(et0 - eps)
                d2f = (fp - 2.0 * f0 + fm) / (eps * eps)
                return math.sqrt(2.0 / max(d2f, 1e-6))

            se_in_pt = se_point_profile(in_u, in_v, in_su, in_sv, fin)
            se_out_pt = se_point_profile(out_u, out_v, out_su, out_sv, fout)
            se_diff_pt = math.hypot(se_in_pt, se_out_pt)

            jobs = [
                (*concat_sub(bidx, "in"), *concat_sub(bidx, "out"), ckind, fix_la)
                for bidx in boot_indices
            ]
            res_pairs = pool.map(_etilde_boot_worker, jobs, chunksize=8)
            b_la_in = [p[0] for p in res_pairs]
            b_in = [p[1] for p in res_pairs]
            b_la_out = [p[2] for p in res_pairs]
            b_out = [p[3] for p in res_pairs]
            b_diff = [p[1] - p[3] for p in res_pairs]

            n_la_bound = sum(
                (la <= -10.499 or la >= -9.301)
                for la in (b_la_in + b_la_out)
            ) if fix_la is None else 0
            n_et_hi_bound = sum(et >= 0.499 for et in (b_in + b_out))

            diff_et = fin["etilde"] - fout["etilde"]
            se_cluster_std = float(np.std(b_diff, ddof=1))
            p16, p50, p84 = [float(np.percentile(b_diff, q)) for q in (16, 50, 84)]
            se_cluster_68 = 0.5 * (p84 - p16)
            frac_le_zero = float(np.mean(np.array(b_diff) <= 0.0))
            mc_se_frac = math.sqrt(frac_le_zero * (1.0 - frac_le_zero) / max(n_boot, 1))
            frac_out_zero = float(np.mean(np.array(b_out) < 1e-4))
            out[key] = dict(
                n_boot=n_boot,
                inner=dict(fin, se_point_profile=se_in_pt),
                outer=dict(fout, se_point_profile=se_out_pt),
                diff_etilde_in_minus_out=diff_et,
                se_point_profile=se_diff_pt,
                z_point_profile=diff_et / se_diff_pt if se_diff_pt > 0 else 0.0,
                se_galaxy_cluster_std=se_cluster_std,
                z_galaxy_cluster_std=diff_et / se_cluster_std if se_cluster_std > 0 else 0.0,
                se_galaxy_cluster_68half=se_cluster_68,
                z_galaxy_cluster_68half=diff_et / se_cluster_68 if se_cluster_68 > 0 else 0.0,
                frac_boot_diff_le_zero=frac_le_zero,
                mc_se_frac_boot_diff_le_zero=mc_se_frac,
                frac_boot_out_at_zero=frac_out_zero,
                n_boot_log_a_at_bound=int(n_la_bound),
                n_boot_etilde_at_upper_bound=int(n_et_hi_bound),
                boot_etilde_in_16_50_84=[float(np.percentile(b_in, q)) for q in (16, 50, 84)],
                boot_etilde_out_16_50_84=[float(np.percentile(b_out, q)) for q in (16, 50, 84)],
                boot_diff_16_50_84=[p16, p50, p84],
            )
    return out


# ---------------------------------------------------------------------------
# Model-Independent Matched-g_bar Inner vs Outer Comparison (with bin-centring)
# ---------------------------------------------------------------------------

def matched_gbar_comparison(gal_curves, split_dict, rng, n_boot=1000):
    """Compare log10(g_obs) between inner and outer points inside narrow bins of log10(g_bar).
    Reports BOTH raw bin means (alongside within-bin Δ<log10 g_bar>) AND bin-centre-adjusted
    differences (evaluating both inner and outer at the exact bin centre u_c via local RAR slope,
    eliminating residual within-bin g_bar mismatch up to ~0.04 dex).
    """
    edges = np.round(np.arange(-11.6, -9.199, 0.3), 2)
    la_ref = math.log10(A0_CANON)
    per_gal = []
    for gc in gal_curves:
        m_in, m_out = split_masks_for_galaxy(gc["g"], split_dict[gc["name"]])
        per_gal.append((
            gc["log_gbar"][m_in], gc["log_gobs"][m_in],
            gc["log_gbar"][m_out], gc["log_gobs"][m_out],
        ))

    def eval_bins(gal_list):
        in_gb = np.concatenate([x[0] for x in gal_list])
        in_go = np.concatenate([x[1] for x in gal_list])
        out_gb = np.concatenate([x[2] for x in gal_list])
        out_go = np.concatenate([x[3] for x in gal_list])
        rows = []
        for lo, hi in zip(edges[:-1], edges[1:]):
            ctr = 0.5 * (lo + hi)
            # Local RAR slope d log g_obs / d log g_bar at bin midpoint ctr (~0.52 at low g_bar, ~0.85 at high g_bar)
            yc = 10.0 ** (ctr - la_ref)
            slope_c = 1.0 - 0.5 / (1.0 + yc)
            mi = (in_gb >= lo) & (in_gb < hi)
            mo = (out_gb >= lo) & (out_gb < hi)
            ni, no = int(np.sum(mi)), int(np.sum(mo))
            if ni >= 8 and no >= 8:
                d_gb = float(np.mean(in_gb[mi]) - np.mean(out_gb[mo]))
                vi_raw, vo_raw = float(np.mean(in_go[mi])), float(np.mean(out_go[mo]))
                in_adj = in_go[mi] + slope_c * (ctr - in_gb[mi])
                out_adj = out_go[mo] + slope_c * (ctr - out_gb[mo])
                vi_c, vo_c = float(np.mean(in_adj)), float(np.mean(out_adj))
                vi_cl, vo_cl = clipped_mean(in_adj), clipped_mean(out_adj)
                se_pt = math.hypot(float(np.std(in_adj, ddof=1) / math.sqrt(ni)),
                                   float(np.std(out_adj, ddof=1) / math.sqrt(no)))
                se_pt_raw = math.hypot(float(np.std(in_go[mi], ddof=1) / math.sqrt(ni)),
                                       float(np.std(out_go[mo], ddof=1) / math.sqrt(no)))
                rows.append((ctr, float(lo), float(hi), ni, no, d_gb, vi_raw, vo_raw, vi_raw - vo_raw, vi_c, vo_c, vi_c - vo_c, se_pt, vi_cl - vo_cl, se_pt_raw))
            else:
                rows.append((ctr, float(lo), float(hi), ni, no, None, None, None, None, None, None, None, None, None, None))
        return rows

    base_rows = eval_bins(per_gal)
    n_g = len(per_gal)
    boot_in_c = [[] for _ in base_rows]
    boot_out_c = [[] for _ in base_rows]
    boot_diffs_c = [[] for _ in base_rows]
    boot_diffs_raw = [[] for _ in base_rows]
    boot_diffs_clip = [[] for _ in base_rows]
    boot_weighted_overlap_c = []
    boot_weighted_overlap_raw = []
    boot_weighted_overlap_clip = []

    for _ in range(n_boot):
        idx = rng.integers(0, n_g, size=n_g)
        br = eval_bins([per_gal[k] for k in idx])
        num_c, num_r, num_cl, den, den_r = 0.0, 0.0, 0.0, 0.0, 0.0
        for bi, item in enumerate(br):
            if item[11] is not None:
                boot_in_c[bi].append(item[9])
                boot_out_c[bi].append(item[10])
                boot_diffs_raw[bi].append(item[8])
                boot_diffs_c[bi].append(item[11])
                boot_diffs_clip[bi].append(item[13])
                if item[2] <= -9.79:
                    w = 1.0 / max(item[12], 0.01) ** 2
                    w_r = 1.0 / max(item[14], 0.01) ** 2
                    num_r += w_r * item[8]
                    den_r += w_r
                    num_c += w * item[11]
                    num_cl += w * item[13]
                    den += w
        if den > 0:
            boot_weighted_overlap_raw.append(num_r / den_r)
            boot_weighted_overlap_c.append(num_c / den)
            boot_weighted_overlap_clip.append(num_cl / den)

    bins_out = []
    num0_c, num0_r, num0_cl, den0, den0_r = 0.0, 0.0, 0.0, 0.0, 0.0
    for bi, (ctr, lo, hi, ni, no, d_gb, vi_r, vo_r, df_r, vi_c, vo_c, df_c, se_pt, df_cl, se_pt_raw) in enumerate(base_rows):
        if df_c is None:
            continue
        se_in_cl = float(np.std(boot_in_c[bi], ddof=1)) if len(boot_in_c[bi]) > 1 else 0.0
        se_out_cl = float(np.std(boot_out_c[bi], ddof=1)) if len(boot_out_c[bi]) > 1 else 0.0
        se_cl_c = float(np.std(boot_diffs_c[bi], ddof=1)) if len(boot_diffs_c[bi]) > 1 else 0.0
        se_cl_r = float(np.std(boot_diffs_raw[bi], ddof=1)) if len(boot_diffs_raw[bi]) > 1 else 0.0
        se_cl_clip = float(np.std(boot_diffs_clip[bi], ddof=1)) if len(boot_diffs_clip[bi]) > 1 else 0.0
        if hi <= -9.79:
            w = 1.0 / max(se_pt, 0.01) ** 2
            w_r = 1.0 / max(se_pt_raw, 0.01) ** 2
            num0_r += w_r * df_r
            den0_r += w_r
            num0_c += w * df_c
            num0_cl += w * df_cl
            den0 += w
        bins_out.append(dict(
            log_gbar_center=round(ctr, 2),
            bin=[lo, hi],
            n_inner=ni,
            n_outer=no,
            delta_mean_log_gbar_in_minus_out=d_gb,
            mean_log_gobs_in_centred=vi_c,
            mean_log_gobs_out_centred=vo_c,
            se_in_galaxy_cluster=se_in_cl,
            se_out_galaxy_cluster=se_out_cl,
            diff_centred_in_minus_out_dex=df_c,
            diff_clip3_centred_in_minus_out_dex=df_cl,
            diff_raw_in_minus_out_dex=df_r,
            se_point_indep=se_pt,
            se_galaxy_cluster=se_cl_c,
            se_clip3_galaxy_cluster=se_cl_clip,
            se_raw_galaxy_cluster=se_cl_r,
            z_galaxy_cluster=df_c / se_cl_c if se_cl_c > 0 else 0.0,
            z_clip3_galaxy_cluster=df_cl / se_cl_clip if se_cl_clip > 0 else 0.0,
        ))

    ov_diff_c = num0_c / den0 if den0 > 0 else 0.0
    ov_se_c = float(np.std(boot_weighted_overlap_c, ddof=1)) if boot_weighted_overlap_c else 0.0
    ov_diff_cl = num0_cl / den0 if den0 > 0 else 0.0
    ov_se_cl = float(np.std(boot_weighted_overlap_clip, ddof=1)) if boot_weighted_overlap_clip else 0.0
    ov_diff_r = num0_r / den0_r if den0_r > 0 else 0.0
    ov_se_r = float(np.std(boot_weighted_overlap_raw, ddof=1)) if boot_weighted_overlap_raw else 0.0
    return dict(
        bins=bins_out,
        low_accel_overlap_diff_dex=ov_diff_c,
        low_accel_overlap_se_cluster=ov_se_c,
        low_accel_overlap_z_cluster=ov_diff_c / ov_se_c if ov_se_c > 0 else 0.0,
        low_accel_overlap_clip3_diff_dex=ov_diff_cl,
        low_accel_overlap_clip3_se_cluster=ov_se_cl,
        low_accel_overlap_clip3_z_cluster=ov_diff_cl / ov_se_cl if ov_se_cl > 0 else 0.0,
        low_accel_overlap_raw_diff_dex=ov_diff_r,
        low_accel_overlap_raw_se_cluster=ov_se_r,
        low_accel_overlap_raw_z_cluster=ov_diff_r / ov_se_r if ov_se_r > 0 else 0.0,
    )


# ---------------------------------------------------------------------------
# Outer-Only -> Inner Holdout Nuisance Test
# ---------------------------------------------------------------------------

def fit_outer_predict_inner(gals, split_dict, gpred_fn, nu_fn, log_a, rng, n_boot=500):
    in_dp_list, out_dp_list = [], []
    for g in gals:
        m_in, m_out = split_masks_for_galaxy(g, split_dict[g["name"]])
        if int(np.sum(m_out)) < 4 or int(np.sum(m_in)) < 2:
            continue
        g_out_only = dict(
            g,
            R=g["R"][m_out], V=g["V"][m_out], eV=g["eV"][m_out],
            Vg=g["Vg"][m_out], Vd=g["Vd"][m_out], Vb=g["Vb"][m_out],
            bulge=bool(np.any(g["Vb"][m_out] > 0)),
        )
        rf_out = fit_galaxy_custom(g_out_only, gpred_fn)
        ud = rf_out["ud"]
        ub = rf_out["ub"] if rf_out["ub"] is not None else A1b.UB0
        c_full = evaluate_galaxy_curve(g, ud, ub, rf_out["D"], rf_out["inc"], gpred_fn)
        _, dp, _ = project_onto_rar(c_full["log_gbar"], c_full["log_gobs"], nu_fn, log_a)
        in_dp_list.append(dp[m_in])
        out_dp_list.append(dp[m_out])

    in_all = np.concatenate(in_dp_list)
    out_all = np.concatenate(out_dp_list)
    diff = float(np.mean(in_all) - np.mean(out_all))
    diff_clip = clipped_mean(in_all) - clipped_mean(out_all)
    n_g = len(in_dp_list)
    b_diffs, b_clips = [], []
    for _ in range(n_boot):
        idx = rng.integers(0, n_g, size=n_g)
        bi = np.concatenate([in_dp_list[k] for k in idx])
        bo = np.concatenate([out_dp_list[k] for k in idx])
        b_diffs.append(float(np.mean(bi) - np.mean(bo)))
        b_clips.append(clipped_mean(bi) - clipped_mean(bo))
    se_cl = float(np.std(b_diffs, ddof=1))
    se_cl_clip = float(np.std(b_clips, ddof=1))
    paired_arr = np.array([float(np.mean(in_dp_list[k]) - np.mean(out_dp_list[k])) for k in range(n_g)])
    p_mean = float(np.mean(paired_arr))
    p_se = float(np.std(paired_arr, ddof=1) / math.sqrt(n_g)) if n_g > 1 else 0.0
    return dict(
        n_galaxies=n_g,
        n_inner_heldout=int(len(in_all)),
        n_outer_fitted=int(len(out_all)),
        mean_perp_in_heldout=float(np.mean(in_all)),
        mean_perp_out_fitted=float(np.mean(out_all)),
        diff_in_minus_out=diff,
        se_galaxy_cluster=se_cl,
        z_galaxy_cluster=diff / se_cl if se_cl > 0 else 0.0,
        diff_clip_in_minus_out=diff_clip,
        se_clip_galaxy_cluster=se_cl_clip,
        z_clip_galaxy_cluster=diff_clip / se_cl_clip if se_cl_clip > 0 else 0.0,
        paired_within_gal_diff=p_mean,
        paired_within_gal_se=p_se,
        paired_within_gal_z=p_mean / p_se if p_se > 0 else 0.0,
    )


# ---------------------------------------------------------------------------
# SVG Figures
# ---------------------------------------------------------------------------

def make_figures(fid_curves, split_chae, stacked_res, etilde_res, matched_res, a1b_res, scales):
    OUT.mkdir(exist_ok=True)

    # Figure 1: Stacked inner vs outer RAR orthogonal residuals
    p = A1.Plot(
        780, 440, (-0.50, 0.50), (0.0, 1.08),
        "A11: inner (rising) vs outer (flat) orthogonal RAR residuals — Chae (2022) SPARC split",
        "orthogonal RAR residual Δ_⊥  (dex; negative = below isolated curve)",
        "normalised point density (1,413 inner vs 1,684 outer points)",
    )
    p.axes([-0.5, -0.4, -0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3, 0.4, 0.5], [0.0, 0.25, 0.5, 0.75, 1.0])
    x0_px = p.X(0.0)
    p.el.append(f'<line x1="{x0_px:.1f}" x2="{x0_px:.1f}" y1="{p.t}" y2="{p.b}" stroke="var(--ink2)" stroke-opacity="0.45" stroke-dasharray="4 3"/>')

    bins = np.linspace(-0.50, 0.50, 41)
    ctrs = 0.5 * (bins[:-1] + bins[1:])

    def get_dp_split(nu_fn, la):
        ins, outs = [], []
        for gc in fid_curves:
            mi, mo = split_masks_for_galaxy(gc["g"], split_chae[gc["name"]])
            _, dp, _ = project_onto_rar(gc["log_gbar"], gc["log_gobs"], nu_fn, la)
            ins.append(dp[mi])
            outs.append(dp[mo])
        return np.concatenate(ins), np.concatenate(outs)

    qi_in, qi_out = get_dp_split(nu_qi, math.log10(AQ_LATE))
    mo_in, mo_out = get_dp_split(nu_mond_simple, math.log10(A0_CANON))

    for arr, col, dash, lab in (
        (qi_out, "var(--s2)", None, f"Published QI outer (mean {np.mean(qi_out):+.3f} dex)"),
        (qi_in, "var(--s1)", "6 3", f"Published QI inner (mean {np.mean(qi_in):+.3f} dex)"),
        (mo_out, "var(--s4)", None, f"MOND simple outer (mean {np.mean(mo_out):+.3f} dex)"),
        (mo_in, "var(--s5)", "3 3", f"MOND simple inner (mean {np.mean(mo_in):+.3f} dex)"),
    ):
        h, _ = np.histogram(arr, bins=bins)
        hn = (h / max(1, h.max())).tolist()
        p.line(ctrs.tolist(), hn, col, dash=dash, tip=lab)

    p.legend([
        (f"Published QI outer (mean {np.mean(qi_out):+.3f})", "var(--s2)", None),
        (f"Published QI inner (mean {np.mean(qi_in):+.3f})", "var(--s1)", "6 3"),
        (f"MOND simple outer (mean {np.mean(mo_out):+.3f})", "var(--s4)", None),
        (f"MOND simple inner (mean {np.mean(mo_in):+.3f})", "var(--s5)", "3 3"),
    ], 76, 52)
    p.save(OUT / "fig-1-inner-outer-rar-residuals.svg")

    # Figure 2: Model-independent bin-centred matched-g_bar inner vs outer RAR
    p = A1.Plot(
        780, 450, (-11.9, -8.9), (-11.3, -8.8),
        "A11: bin-centred matched-g_bar inner vs outer SPARC points vs QI and MOND curves",
        "log₁₀ g_bar  (m s⁻², fiducial SPARC coordinates)",
        "bin-centred ⟨log₁₀ g_obs⟩  (m s⁻², evaluated at exact bin midpoint)",
    )
    p.axes([-11.5, -11.0, -10.5, -10.0, -9.5, -9.0], [-11.0, -10.5, -10.0, -9.5, -9.0])
    p.line([-11.3, -8.9], [-11.3, -8.9], "var(--ink2)", dash="2 4", tip="Newtonian g_obs = g_bar")

    xg = np.linspace(-11.85, -8.95, 120)
    for fn, la, col, dash, lab in (
        (nu_qi, math.log10(AQ_LATE), "var(--s1)", None, "Published QI (Θ₀ = 8.8×10²⁶ m)"),
        (nu_qi, math.log10(scales["aq_a1b"]), "var(--s3)", "6 3", "Editorial calibrated QI (Θ = 1.37×10²⁷ m)"),
        (nu_mond_simple, math.log10(A0_CANON), "var(--s4)", "3 3", "MOND simple (a₀ = 1.20×10⁻¹⁰)"),
        (nu_mond_standard, math.log10(A0_CANON), "var(--s5)", "2 2", "MOND standard (a₀ = 1.20×10⁻¹⁰)"),
    ):
        yg = (xg + np.log10(fn(10.0 ** (xg - la)))).tolist()
        p.line(xg.tolist(), yg, col, dash=dash, tip=lab)

    for b in matched_res["bins"]:
        xc = b["log_gbar_center"]
        yi, yo = b["mean_log_gobs_in_centred"], b["mean_log_gobs_out_centred"]
        si, so = b["se_in_galaxy_cluster"], b["se_out_galaxy_cluster"]
        draw_ebar(p, xc - 0.03, yo - so, yo + so, "var(--s2)")
        p.marker(xc - 0.03, yo, "var(--s2)", f"Outer at log g_bar={xc:.2f}: {yo:.3f}±{so:.3f} (N={b['n_outer']})")
        draw_ebar(p, xc + 0.03, yi - si, yi + si, "var(--s1)")
        p.marker(xc + 0.03, yi, "var(--s1)", f"Inner at log g_bar={xc:.2f}: {yi:.3f}±{si:.3f} (N={b['n_inner']}, Δ={b['diff_centred_in_minus_out_dex']:+.3f})")

    p.legend([
        ("Published QI Eq. 8 (Θ₀ = 8.8×10²⁶ m)", "var(--s1)", None),
        ("Editorial calibrated QI Eq. 8 (Θ = 1.37×10²⁷ m)", "var(--s3)", "6 3"),
        ("MOND simple (a₀ = 1.20×10⁻¹⁰)", "var(--s4)", "3 3"),
        ("MOND standard (a₀ = 1.20×10⁻¹⁰)", "var(--s5)", "2 2"),
        ("Newtonian g_obs = g_bar", "var(--ink2)", "2 4"),
    ], 76, 52)
    for idx_m, (mlab_pt, mcol_pt) in enumerate((
        ("Observed outer flat points (±1σ cluster SE)", "var(--s2)"),
        ("Observed inner rising points (±1σ cluster SE)", "var(--s1)"),
    )):
        ly = 52 + 18 * (5 + idx_m)
        p.el.append(f'<line x1="88" x2="88" y1="{ly - 6}" y2="{ly + 6}" stroke="{mcol_pt}" stroke-width="1.5"/>')
        p.el.append(f'<circle cx="88" cy="{ly}" r="4.2" fill="{mcol_pt}" stroke="var(--surface)" stroke-width="1.5"/>')
        p.text(106, ly + 4, mlab_pt, "start")
    p.save(OUT / "fig-2-matched-gbar-inner-vs-outer.svg")

    # Figure 3: Inner-minus-outer Δ_⊥ across splits, subsamples, and A1b regimes
    p = A1.Plot(
        780, 440, (0.4, 8.6), (-0.18, 0.08),
        "A11: inner-minus-outer offset Δ_⊥(in − out) across splits, subsamples, and A1b fits",
        "test regime (error bars = galaxy-level 1σ SE)",
        "⟨Δ_⊥⟩_inner − ⟨Δ_⊥⟩_outer  (dex)",
    )
    p.axes([], [-0.15, -0.10, -0.05, 0.0, 0.05])
    y0 = p.Y(0.0)
    p.el.append(f'<line x1="{p.l}" x2="{p.r}" y1="{y0:.1f}" y2="{y0:.1f}" stroke="var(--ink2)" stroke-opacity="0.45" stroke-dasharray="4 3"/>')

    paired_regime = {
        mk: dict(
            diff_perp_mean=stacked_res["chae22_fig2"]["full_152"][mk]["paired_within_gal_diff"],
            se_galaxy_cluster=stacked_res["chae22_fig2"]["full_152"][mk]["paired_within_gal_se"],
        )
        for mk in ("qi_late", "qi_a1b", "mond_simple_canon", "mond_standard")
    }
    regimes = [
        ("Chae Fig.2", stacked_res["chae22_fig2"]["full_152"]),
        ("Paired 92", paired_regime),
        ("Alg. plat.", stacked_res["kinematic_plateau"]["full_152"]),
        ("2.5 R_d", stacked_res["structural_2p5Rd"]["full_152"]),
        ("Pure disc", stacked_res["chae22_fig2"]["pure_disc_111"]),
        ("Gas-rich", stacked_res["chae22_fig2"]["gas_rich_inner_vs_puredisc_outer"]),
        ("A1b full", a1b_res["full_curve_fit"]),
        ("Out→In (pool)", a1b_res["outer_only_holdout"]),
    ]
    for xi, (rlab, rdict) in enumerate(regimes, 1):
        p.text(p.X(xi), p.b + 16, rlab, "middle")
        for dx, mk, col, mlab in (
            (-0.18, "qi_late", "var(--s1)", "Published QI (Θ₀ = 8.8×10²⁶)"),
            (-0.06, "qi_a1b", "var(--s3)", "Editorial calibrated QI (Θ_A1b)"),
            (+0.06, "mond_simple_canon", "var(--s4)", "MOND simple"),
            (+0.18, "mond_standard", "var(--s5)", "MOND standard"),
        ):
            if mk not in rdict:
                continue
            item = rdict[mk]
            val = item.get("diff_perp_mean", item.get("diff_in_minus_out"))
            se = item["se_galaxy_cluster"]
            draw_ebar(p, xi + dx, max(-0.175, val - se), min(0.075, val + se), col)
            p.marker(xi + dx, max(-0.175, min(0.075, val)), col, f"{rlab} — {mlab}: {val:+.4f}±{se:.4f} dex")

    p.legend([
        ("Published QI Eq. 8 (Θ₀ = 8.8×10²⁶ m)", "var(--s1)", None),
        ("Editorial calibrated QI (Θ_A1b)", "var(--s3)", None),
        ("MOND simple (a₀ = 1.20×10⁻¹⁰)", "var(--s4)", None),
        ("MOND standard (a₀ = 1.20×10⁻¹⁰)", "var(--s5)", None),
    ], 76, 52)
    p.save(OUT / "fig-3-splits-subsamples-and-a1b.svg")


# ---------------------------------------------------------------------------
# Main A11 Analysis
# ---------------------------------------------------------------------------

def run_a11(boot=1000, boot_etilde=500, seed=20261128):
    sparc_sums = A1.fetch()
    fig2_sha = fetch_chae22_fig2()
    gals_153 = load_sparc_with_meta()
    gals = [g for g in gals_153 if g["name"] != "UGC06787"]

    a1_json = HERE.parent / "a1-sparc-rar-refit" / "results" / "results.json"
    a1b_json = HERE.parent / "a1b-sparc-per-galaxy" / "results" / "results.json"
    aq_a1 = float(json.loads(a1_json.read_text())["fits"]["qi_free"]["a"]) if a1_json.exists() else 1.4639e-10
    if a1b_json.exists():
        a1b_d = json.loads(a1b_json.read_text())
        aq_a1b = float(a1b_d["fits"]["qi"]["a"])
        a0_a1b = float(a1b_d["fits"]["mond_simple"]["a"])
    else:
        aq_a1b = 1.3126e-10
        a0_a1b = 1.1122e-10

    scales = dict(
        theta_late_m=A1.THETA_LATE, aq_late=AQ_LATE,
        theta_early_m=A1.THETA_EARLY, aq_early=AQ_EARLY,
        theta_a1_m=2.0 * C * C / aq_a1, aq_a1=aq_a1,
        theta_a1b_m=2.0 * C * C / aq_a1b, aq_a1b=aq_a1b,
        a0_canon=A0_CANON, a0_a1b=a0_a1b,
    )

    print("Building Chae (2022) Fig. 2 reconstruction and non-visual splits...", flush=True)
    splits = {
        "chae22_fig2": reconstruct_chae22_fig2_split(gals, DATA / FIG2_NAME),
        "kinematic_plateau": kinematic_plateau_split(gals),
        "structural_2p5Rd": structural_split(gals, 2.5, "Rdisk"),
        "structural_1p7Reff": structural_split(gals, 1.7, "Reff"),
    }

    split_counts = {}
    for skey, sdict in splits.items():
        n_rise = sum(1 for g in gals if sdict[g["name"]]["rising_only"])
        n_with_out = len(gals) - n_rise
        n_in = sum(int(np.sum(split_masks_for_galaxy(g, sdict[g["name"]])[0])) for g in gals)
        n_out = sum(int(np.sum(split_masks_for_galaxy(g, sdict[g["name"]])[1])) for g in gals)
        pd_all = [g for g in gals if (not g["bulge"]) and g["L36"] < 1e11]
        pd_both = [g for g in pd_all if not sdict[g["name"]]["rising_only"]]
        pd_both_in = sum(int(np.sum(split_masks_for_galaxy(g, sdict[g["name"]])[0])) for g in pd_both)
        pd_out = sum(int(np.sum(split_masks_for_galaxy(g, sdict[g["name"]])[1])) for g in pd_all)
        gd_gals = [g for g in gals if 40.0 <= g["i0"] < 80.0 and 1.33 * g["MHI"] >= 2.2 * (0.5 * g["L36"])]
        gd_in = sum(int(np.sum(split_masks_for_galaxy(g, sdict[g["name"]])[0])) for g in gd_gals)
        split_counts[skey] = dict(
            n_galaxies=len(gals),
            n_outer_bearing_galaxies=n_with_out,
            n_rising_only_galaxies=n_rise,
            n_inner_points=n_in,
            n_outer_points=n_out,
            n_puredisc_Llt1e11_galaxies=len(pd_all),
            n_puredisc_Llt1e11_outer_bearing_galaxies=len(pd_both),
            n_puredisc_Llt1e11_outer_bearing_inner_points=pd_both_in,
            n_puredisc_Llt1e11_outer_points=pd_out,
            n_gas_dominated_galaxies=len(gd_gals),
            n_gas_dominated_inner_points=gd_in,
        )

    fid_curves = []
    dummy_fn = lambda gb: gb * nu_qi(gb / AQ_LATE)
    for g in gals:
        ev = evaluate_galaxy_curve(g, A1b.UD0, A1b.UB0, g["D0"], g["i0"], dummy_fn)
        fid_curves.append(dict(
            name=g["name"], g=g,
            log_gbar=ev["log_gbar"], log_gobs=ev["log_gobs"],
            sig_log_gobs=ev["sig_log_gobs"], su_mls=ev["su_mls"], sv_mls=ev["sv_mls"],
        ))

    models = {
        "qi_late": (nu_qi, math.log10(AQ_LATE), "Authoritative QI Eq. 8 (Θ₀ = 8.8×10²⁶ m)"),
        "qi_early": (nu_qi, math.log10(AQ_EARLY), "Authoritative early QI Eq. 8 (Θ = 2.6×10²⁶ m)"),
        "qi_add_late": (nu_qi_additive, math.log10(AQ_LATE), "Authoritative additive QI (g_bar + 2c²/Θ₀)"),
        "qi_a1": (nu_qi, math.log10(aq_a1), f"Editorial A1-calibrated QI (Θ = {scales['theta_a1_m']/1e27:.2f}×10²⁷ m)"),
        "qi_a1b": (nu_qi, math.log10(aq_a1b), f"Editorial A1b-calibrated QI (Θ = {scales['theta_a1b_m']/1e27:.2f}×10²⁷ m)"),
        "qi_exact_eq6": (nu_mond_simple, math.log10(AQ_LATE), "Editorial exact Eq. 6 (MOND simple at a_Q = 2c²/Θ₀)"),
        "mond_simple_canon": (nu_mond_simple, math.log10(A0_CANON), "MOND simple (a₀ = 1.20×10⁻¹⁰ m s⁻²)"),
        "mond_simple_a1b": (nu_mond_simple, math.log10(a0_a1b), f"MOND simple (A1b a₀ = {a0_a1b*1e10:.3f}×10⁻¹⁰ m s⁻²)"),
        "mond_standard": (nu_mond_standard, math.log10(A0_CANON), "MOND standard (a₀ = 1.20×10⁻¹⁰ m s⁻²)"),
        "rar_mcgaugh": (nu_mcgaugh_rar, math.log10(A0_CANON), "McGaugh 2016 empirical RAR (a† = 1.20×10⁻¹⁰ m s⁻²)"),
    }

    rng = np.random.default_rng(seed)

    print("Running Layer A & C: stacked inner vs outer orthogonal residuals + galaxy-cluster bootstrap...", flush=True)
    stacked_results = {}
    for skey in ("chae22_fig2", "kinematic_plateau", "structural_2p5Rd", "structural_1p7Reff"):
        sdict = splits[skey]
        stacked_results[skey] = {"full_152": {}}
        for mkey, (nufn, la, _) in models.items():
            nb = boot if (skey == "chae22_fig2" or mkey in ("qi_late", "qi_a1b", "mond_simple_canon", "mond_standard")) else 300
            stacked_results[skey]["full_152"][mkey] = evaluate_stacked_split(fid_curves, sdict, nufn, la, rng, n_boot=nb)

    s_chae = splits["chae22_fig2"]
    stacked_results["chae22_fig2"]["pure_disc_111"] = {}
    stacked_results["chae22_fig2"]["gas_rich_inner_vs_puredisc_outer"] = {}

    for mkey in ("qi_late", "qi_a1b", "qi_exact_eq6", "mond_simple_canon", "mond_standard", "rar_mcgaugh"):
        nufn, la, _ = models[mkey]
        stacked_results["chae22_fig2"]["pure_disc_111"][mkey] = evaluate_stacked_split(
            fid_curves, s_chae, nufn, la, rng, n_boot=boot,
            gal_filter=lambda gc: (not gc["g"]["bulge"]) and gc["g"]["L36"] < 1e11,
        )
        # Joint 152-galaxy cluster bootstrap (preserving within-galaxy covariance for the 17 gas-rich galaxies
        # that also sit in the 67 outer-bearing pure-disc set), plus paired comparison on shared galaxies:
        per_gal_gp = []
        n_gas_rising = 0
        paired_17 = []
        for gc in fid_curves:
            g = gc["g"]
            mi, mo = split_masks_for_galaxy(g, s_chae[g["name"]])
            _, dp, _ = project_onto_rar(gc["log_gbar"], gc["log_gobs"], nufn, la)
            is_gd = 40.0 <= g["i0"] < 80.0 and 1.33 * g["MHI"] >= 2.2 * (0.5 * g["L36"])
            is_pd_out = (not g["bulge"]) and g["L36"] < 1e11 and bool(np.any(mo))
            if is_gd and not np.any(mo):
                n_gas_rising += 1
            if is_gd and is_pd_out and int(np.sum(mi)) >= 2 and int(np.sum(mo)) >= 2:
                paired_17.append(float(np.mean(dp[mi]) - np.mean(dp[mo])))
            per_gal_gp.append((dp[mi] if is_gd else None, dp[mo] if is_pd_out else None))

        in_all = np.concatenate([x[0] for x in per_gal_gp if x[0] is not None])
        out_all = np.concatenate([x[1] for x in per_gal_gp if x[1] is not None])
        diff_gp = float(np.mean(in_all) - np.mean(out_all))
        diff_gp_clip = clipped_mean(in_all) - clipped_mean(out_all)
        se_pt = math.hypot(float(np.std(in_all, ddof=1) / math.sqrt(len(in_all))),
                           float(np.std(out_all, ddof=1) / math.sqrt(len(out_all))))
        b_gp, b_gp_clip = [], []
        n_tot_g = len(per_gal_gp)
        for _ in range(boot):
            idx_g = rng.integers(0, n_tot_g, size=n_tot_g)
            bi_parts = [per_gal_gp[k][0] for k in idx_g if per_gal_gp[k][0] is not None]
            bo_parts = [per_gal_gp[k][1] for k in idx_g if per_gal_gp[k][1] is not None]
            if bi_parts and bo_parts:
                bi = np.concatenate(bi_parts)
                bo = np.concatenate(bo_parts)
                b_gp.append(float(np.mean(bi) - np.mean(bo)))
                b_gp_clip.append(clipped_mean(bi) - clipped_mean(bo))
        se_cl = float(np.std(b_gp, ddof=1))
        se_cl_clip = float(np.std(b_gp_clip, ddof=1))
        p17_arr = np.array(paired_17)
        p17_mean = float(np.mean(p17_arr)) if len(p17_arr) else 0.0
        p17_se = float(np.std(p17_arr, ddof=1) / math.sqrt(len(p17_arr))) if len(p17_arr) > 1 else 0.0
        n_shared_both = sum(1 for x in per_gal_gp if x[0] is not None and x[1] is not None)
        stacked_results["chae22_fig2"]["gas_rich_inner_vs_puredisc_outer"][mkey] = dict(
            n_gas_galaxies=sum(1 for x in per_gal_gp if x[0] is not None),
            n_gas_rising_only=n_gas_rising,
            n_gas_shared_with_puredisc_outer=n_shared_both,
            n_inner=int(len(in_all)),
            n_puredisc_outer_galaxies=sum(1 for x in per_gal_gp if x[1] is not None),
            n_outer=int(len(out_all)),
            mean_perp_in=float(np.mean(in_all)),
            mean_perp_out=float(np.mean(out_all)),
            diff_perp_mean=diff_gp,
            diff_perp_clip=diff_gp_clip,
            se_point_indep=se_pt,
            z_point_indep=diff_gp / se_pt,
            se_galaxy_cluster=se_cl,
            z_galaxy_cluster=diff_gp / se_cl,
            se_clip_galaxy_cluster=se_cl_clip,
            z_clip_galaxy_cluster=diff_gp_clip / se_cl_clip if se_cl_clip > 0 else 0.0,
            n_paired_shared_galaxies=int(len(p17_arr)),
            paired_within_gal_diff=p17_mean,
            paired_within_gal_se=p17_se,
            paired_within_gal_z=p17_mean / p17_se if p17_se > 0 else 0.0,
        )

    print(f"Running Chae (2022) Eq. 6 + Eq. 7 (a_scale, etilde) fits ({boot_etilde} cluster bootstraps)...", flush=True)
    etilde_results = run_etilde_comparison(fid_curves, s_chae, rng, n_boot=boot_etilde, procs=max(1, (mp.cpu_count() or 2) - 1))

    print("Running Layer B: bin-centred matched-g_bar comparison...", flush=True)
    matched_results = {
        "chae22_fig2": matched_gbar_comparison(fid_curves, s_chae, rng, n_boot=boot),
        "kinematic_plateau": matched_gbar_comparison(fid_curves, splits["kinematic_plateau"], rng, n_boot=500),
        "structural_2p5Rd": matched_gbar_comparison(fid_curves, splits["structural_2p5Rd"], rng, n_boot=500),
    }

    print("Running Layer D: A1b per-galaxy nuisance fits and outer-only -> inner holdout predictions...", flush=True)
    a1b_test_models = {
        "qi_late": (lambda gb: gb * nu_qi(gb / AQ_LATE), nu_qi, math.log10(AQ_LATE)),
        "qi_a1b": (lambda gb: gb * nu_qi(gb / aq_a1b), nu_qi, math.log10(aq_a1b)),
        "mond_simple_canon": (lambda gb: gb * nu_mond_simple(gb / A0_CANON), nu_mond_simple, math.log10(A0_CANON)),
        "mond_standard": (lambda gb: gb * nu_mond_standard(gb / A0_CANON), nu_mond_standard, math.log10(A0_CANON)),
    }
    a1b_results = {"full_curve_fit": {}, "outer_only_holdout": {}, "matched_gbar_after_a1b": {}}
    for mkey, (gfn, nufn, la) in a1b_test_models.items():
        fitted_curves = []
        for g in gals:
            rf = fit_galaxy_custom(g, gfn)
            ca = rf["curve"]
            fitted_curves.append(dict(
                name=g["name"], g=g,
                log_gbar=ca["log_gbar"], log_gobs=ca["log_gobs"],
                sig_log_gobs=ca["sig_log_gobs"], su_mls=ca["su_mls"], sv_mls=ca["sv_mls"],
            ))
        a1b_results["full_curve_fit"][mkey] = evaluate_stacked_split(fitted_curves, s_chae, nufn, la, rng, n_boot=boot)
        a1b_results["matched_gbar_after_a1b"][mkey] = matched_gbar_comparison(fitted_curves, s_chae, rng, n_boot=500)
        a1b_results["outer_only_holdout"][mkey] = fit_outer_predict_inner(gals, s_chae, gfn, nufn, la, rng, n_boot=500)

    make_figures(fid_curves, s_chae, stacked_results, etilde_results, matched_results["chae22_fig2"], a1b_results, scales)

    result = dict(
        data=dict(sparc_sha256=sparc_sums, chae22_fig2_sha256=fig2_sha),
        scales=scales,
        split_counts=split_counts,
        stacked_residuals=stacked_results,
        etilde_curve_fits=etilde_results,
        matched_gbar=matched_results,
        a1b_nuisance_and_holdout=a1b_results,
    )
    OUT.mkdir(exist_ok=True)
    (OUT / "results.json").write_text(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    write_summary(result, models)
    return result


def write_summary(res, models):
    sc = res["split_counts"]["chae22_fig2"]
    s_main = res["stacked_residuals"]["chae22_fig2"]["full_152"]
    n_pair = s_main["qi_late"]["n_paired_galaxies"]
    n_hold = res["a1b_nuisance_and_holdout"]["outer_only_holdout"]["qi_late"]["n_galaxies"]
    ms_c = s_main["mond_simple_canon"]
    ratio_clip = abs(ms_c["diff_perp_clip"]) / 0.021
    ratio_mean = abs(ms_c["diff_perp_mean"]) / 0.021
    lines = [
        "<!-- generated by inner_outer_mi.py; do not edit -->",
        "# A11 Summary: Inner vs Outer SPARC Modified-Inertia Test (Chae 2022)",
        "",
        f"Sample (`chae22_fig2` digitisation): **{sc['n_galaxies']}** SPARC galaxies ({sc['n_outer_bearing_galaxies']} with flat outer segments + "
        f"{sc['n_rising_only_galaxies']} rising-only; **{sc['n_inner_points']}** inner + **{sc['n_outer_points']}** outer = "
        f"**{sc['n_inner_points'] + sc['n_outer_points']}** points; {sc['n_puredisc_Llt1e11_outer_points']} pure-disc outer points and "
        f"{sc['n_puredisc_Llt1e11_outer_bearing_inner_points']} inner points across {sc['n_puredisc_Llt1e11_outer_bearing_galaxies']} outer-bearing pure discs "
        f"[Chae 2022 §3.2 reports 607 inner / 680 outer; +29 inner-point digitisation difference]; "
        f"{sc['n_gas_dominated_inner_points']} gas-dominated inner points across {sc['n_gas_dominated_galaxies']} galaxies).",
        "",
        "## 1. Stacked fiducial orthogonal RAR residuals Δ_⊥ (Chae 2022 Fig. 2 split)",
        "",
        f"Chae (2022) reports Gaussian-fitted centres for MOND simple: μ_in = −0.031 ± 0.004 vs μ_out = −0.010 ± 0.002 dex (Δ = −0.021 dex, ≈5σ); "
        f"our median ({ms_c['diff_perp_med']:+.3f} dex) comes close, while our 3σ-clipped mean ({ms_c['diff_perp_clip']:+.3f} dex, {ratio_clip:.1f}×; "
        f"3-iteration median ± 3 × 1.4826 MAD applied separately per segment/bin) lies between that "
        f"and our unclipped sample mean ({ms_c['diff_perp_mean']:+.3f} dex, {ratio_mean:.1f}× larger due to low-S/N inner tail points).",
        "",
        f"| Model | ⟨Δ_⊥⟩_in / out | Mean Δ_⊥ ± SE_cl (z) | 3σ-clipped Δ_⊥ ± SE_cl (z) | Median Δ_⊥ ± SE_cl (z) | Paired within-gal Δ ± SE (z, N={n_pair}) |",
        "|---|---|---|---|---|---|",
    ]
    for mk, (_, _, mlab) in models.items():
        st = s_main[mk]
        lines.append(
            f"| {mlab} | {st['mean_perp_in']:+.4f} / {st['mean_perp_out']:+.4f} | "
            f"**{st['diff_perp_mean']:+.4f}** ± {st['se_galaxy_cluster']:.4f} (**{st['z_galaxy_cluster']:+.2f}σ**; pt {st['z_point_indep']:+.2f}σ) | "
            f"**{st['diff_perp_clip']:+.4f}** ± {st['se_clip_galaxy_cluster']:.4f} (**{st['z_clip_galaxy_cluster']:+.2f}σ**) | "
            f"{st['diff_perp_med']:+.4f} ± {st['se_med_galaxy_cluster']:.4f} ({st['z_med_galaxy_cluster']:+.2f}σ) | "
            f"{st['paired_within_gal_diff']:+.4f} ± {st['paired_within_gal_se']:.4f} ({st['paired_within_gal_z']:+.2f}σ) |"
        )

    et_keys = ("mond_aqual_free_a0", "qi_editorial_free_theta", "qi_editorial_fixed_theta_late")
    n_b_et = res["etilde_curve_fits"]["mond_aqual_free_a0"]["n_boot"]
    tot_la_bh = sum(res["etilde_curve_fits"][k]["n_boot_log_a_at_bound"] for k in et_keys)
    tot_et_bh = sum(res["etilde_curve_fits"][k]["n_boot_etilde_at_upper_bound"] for k in et_keys)
    lines += [
        "",
        f"## 2. Chae (2022) Eq. 6 curve + Eq. 7 likelihood: effective downturn ẽ_inner vs ẽ_outer ({n_b_et} cluster bootstraps)",
        "",
        "Chae (2022) MCMC benchmarks under MOND+AQUAL: inner `(a₀ = 1.114 ± 0.035, ẽ_in = 0.155 ± 0.005)`, outer `(a₀ = 1.199 ± 0.023, ẽ_out = 0.078 +0.010/−0.013)`, Δẽ = +0.077 (6.9σ point-level).",
        f"Because galaxy-cluster resamples pile up at the physical boundary ẽ_out = 0, both Gaussian-equivalent cluster widths and the non-parametric tail fraction P(Δẽ ≤ 0) ± MC_SE are reported "
        f"({tot_la_bh} optimizer bound hits on log₁₀ a and {tot_et_bh} on upper ẽ = 0.5).",
        "",
        "| Curve family | Inner (a_scale×10¹⁰, ẽ_in) | Outer (a_scale×10¹⁰, ẽ_out) | ẽ_in − ẽ_out | Point-profile SE (z) | Cluster 68% half-width (z) | Cluster SD (z) | Boot P(Δẽ ≤ 0) ± MC [P(ẽ_out=0)] |",
        "|---|---|---|---|---|---|---|---|",
    ]
    et_labels = {
        "mond_aqual_free_a0": "MOND + AQUAL curve (a₀ free, Chae 2022 Eq. 6)",
        "qi_editorial_free_theta": "Editorial QI downturn curve (Θ free)",
        "qi_editorial_fixed_theta_late": "Editorial QI downturn curve (fixed Θ₀ = 8.8×10²⁶ m)",
    }
    for ek, elab in et_labels.items():
        et = res["etilde_curve_fits"][ek]
        lines.append(
            f"| {elab} | ({et['inner']['a_scale']*1e10:.3f}, {et['inner']['etilde']:.3f}) | "
            f"({et['outer']['a_scale']*1e10:.3f}, {et['outer']['etilde']:.3f}) | **{et['diff_etilde_in_minus_out']:+.3f}** | "
            f"{et['se_point_profile']:.3f} ({et['z_point_profile']:+.2f}σ) | "
            f"**{et['se_galaxy_cluster_68half']:.3f} ({et['z_galaxy_cluster_68half']:+.2f}σ)** | "
            f"{et['se_galaxy_cluster_std']:.3f} ({et['z_galaxy_cluster_std']:+.2f}σ) | "
            f"**{et['frac_boot_diff_le_zero']:.3f}** ± {et['mc_se_frac_boot_diff_le_zero']:.3f} [{et['frac_boot_out_at_zero']:.3f}] |"
        )

    mg = res["matched_gbar"]["chae22_fig2"]
    lines += [
        "",
        "## 3. Matched-g_bar test (raw difference invariant; bin-centred uses reference RAR slope)",
        "",
        f"Low-acceleration overlap (`log₁₀ g_bar < −9.8`) bin-centred offset: **{mg['low_accel_overlap_diff_dex']:+.4f} ± "
        f"{mg['low_accel_overlap_se_cluster']:.4f} dex** (**{mg['low_accel_overlap_z_cluster']:+.2f}σ** galaxy-cluster; "
        f"3σ-clipped within bins: **{mg['low_accel_overlap_clip3_diff_dex']:+.4f} ± {mg['low_accel_overlap_clip3_se_cluster']:.4f} dex, "
        f"{mg['low_accel_overlap_clip3_z_cluster']:+.2f}σ**; "
        f"unadjusted raw bin difference: {mg['low_accel_overlap_raw_diff_dex']:+.4f} ± {mg['low_accel_overlap_raw_se_cluster']:.4f} dex, {mg['low_accel_overlap_raw_z_cluster']:+.2f}σ).",
        "",
        "| log₁₀ g_bar bin | N_in | N_out | Δ⟨log g_bar⟩ | Centred Δ(in − out) | 3σ-clip Δ(in − out) | Raw Δ(in − out) | Point SE | Cluster SE (z; clip z) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for b in mg["bins"]:
        lines.append(
            f"| [{b['bin'][0]:.1f}, {b['bin'][1]:.1f}) | {b['n_inner']} | {b['n_outer']} | "
            f"{b['delta_mean_log_gbar_in_minus_out']:+.3f} | **{b['diff_centred_in_minus_out_dex']:+.4f}** | "
            f"{b['diff_clip3_centred_in_minus_out_dex']:+.4f} | "
            f"{b['diff_raw_in_minus_out_dex']:+.4f} | {b['se_point_indep']:.4f} | "
            f"{b['se_galaxy_cluster']:.4f} ({b['z_galaxy_cluster']:+.2f}σ; clip {b['z_clip3_galaxy_cluster']:+.2f}σ) |"
        )

    sc_kp = res["split_counts"]["kinematic_plateau"]
    sc_25 = res["split_counts"]["structural_2p5Rd"]
    sc_17 = res["split_counts"]["structural_1p7Reff"]
    lines += [
        "",
        "## 4. Non-visual splits, systematic subsamples, A1b full fits, post-A1b matched-g_bar, and outer→inner holdout",
        "",
        "| Regime | Published QI Δ ± SE_cl (z) | Calibrated QI Δ ± SE_cl (z) | MOND simple Δ ± SE_cl (z) | MOND standard Δ ± SE_cl (z) |",
        "|---|---|---|---|---|",
    ]
    n_gp_pair = res["stacked_residuals"]["chae22_fig2"]["gas_rich_inner_vs_puredisc_outer"]["qi_late"]["n_paired_shared_galaxies"]
    extra_rows = [
        (f"Algorithmic kinematic plateau ({sc_kp['n_outer_bearing_galaxies']}+{sc_kp['n_rising_only_galaxies']} gal; {sc_kp['n_inner_points']}/{sc_kp['n_outer_points']} pts)",
         res["stacked_residuals"]["kinematic_plateau"]["full_152"]),
        (f"Photometric 2.5 R_d ({sc_25['n_outer_bearing_galaxies']}+{sc_25['n_rising_only_galaxies']} gal; {sc_25['n_inner_points']}/{sc_25['n_outer_points']} pts)",
         res["stacked_residuals"]["structural_2p5Rd"]["full_152"]),
        (f"Photometric 1.7 R_eff ({sc_17['n_outer_bearing_galaxies']}+{sc_17['n_rising_only_galaxies']} gal; {sc_17['n_inner_points']}/{sc_17['n_outer_points']} pts)",
         res["stacked_residuals"]["structural_1p7Reff"]["full_152"]),
        ("Bulgeless pure-disc L < 10¹¹ L_☉ (111 gal)", res["stacked_residuals"]["chae22_fig2"]["pure_disc_111"]),
        ("29 gas-rich inner (336, incl. 12 rising-only) vs pure-disc outer (680), joint boot", res["stacked_residuals"]["chae22_fig2"]["gas_rich_inner_vs_puredisc_outer"]),
        (f"Paired within-galaxy gas-rich pure discs (N={n_gp_pair} shared gal)", {
            mk: dict(
                diff_perp_mean=res["stacked_residuals"]["chae22_fig2"]["gas_rich_inner_vs_puredisc_outer"][mk]["paired_within_gal_diff"],
                se_galaxy_cluster=res["stacked_residuals"]["chae22_fig2"]["gas_rich_inner_vs_puredisc_outer"][mk]["paired_within_gal_se"],
                z_galaxy_cluster=res["stacked_residuals"]["chae22_fig2"]["gas_rich_inner_vs_puredisc_outer"][mk]["paired_within_gal_z"],
            )
            for mk in ("qi_late", "qi_a1b", "mond_simple_canon", "mond_standard")
        }),
        ("After A1b full-curve nuisance fit (Δ_⊥, 152 gal)", res["a1b_nuisance_and_holdout"]["full_curve_fit"]),
        ("After A1b full-curve fit (matched-g_bar < −9.8)", {
            mk: dict(
                diff_perp_mean=res["a1b_nuisance_and_holdout"]["matched_gbar_after_a1b"][mk]["low_accel_overlap_diff_dex"],
                se_galaxy_cluster=res["a1b_nuisance_and_holdout"]["matched_gbar_after_a1b"][mk]["low_accel_overlap_se_cluster"],
                z_galaxy_cluster=res["a1b_nuisance_and_holdout"]["matched_gbar_after_a1b"][mk]["low_accel_overlap_z_cluster"],
                diff_perp_clip=res["a1b_nuisance_and_holdout"]["matched_gbar_after_a1b"][mk]["low_accel_overlap_clip3_diff_dex"],
                z_clip_galaxy_cluster=res["a1b_nuisance_and_holdout"]["matched_gbar_after_a1b"][mk]["low_accel_overlap_clip3_z_cluster"],
            )
            for mk in ("qi_late", "qi_a1b", "mond_simple_canon", "mond_standard")
        }),
        (f"Outer-only fit → held-out inner, pooled points (N={n_hold} gal)", res["a1b_nuisance_and_holdout"]["outer_only_holdout"]),
        (f"Outer-only fit → held-out inner, paired per galaxy (N={n_hold} gal)", {
            mk: dict(
                diff_perp_mean=res["a1b_nuisance_and_holdout"]["outer_only_holdout"][mk]["paired_within_gal_diff"],
                se_galaxy_cluster=res["a1b_nuisance_and_holdout"]["outer_only_holdout"][mk]["paired_within_gal_se"],
                z_galaxy_cluster=res["a1b_nuisance_and_holdout"]["outer_only_holdout"][mk]["paired_within_gal_z"],
            )
            for mk in ("qi_late", "qi_a1b", "mond_simple_canon", "mond_standard")
        }),
    ]
    for rlab, rdict in extra_rows:
        cells = []
        for mk in ("qi_late", "qi_a1b", "mond_simple_canon", "mond_standard"):
            st = rdict[mk]
            df = st.get("diff_perp_mean", st.get("diff_in_minus_out"))
            se = st["se_galaxy_cluster"]
            zv = st["z_galaxy_cluster"]
            if "z_clip_galaxy_cluster" in st:
                dc = st.get("diff_perp_clip", st.get("diff_clip_in_minus_out"))
                zc = st["z_clip_galaxy_cluster"]
                cells.append(f"{df:+.4f} ± {se:.4f} ({zv:+.2f}σ; 3σ-clip {dc:+.4f}, {zc:+.2f}σ)")
            else:
                cells.append(f"{df:+.4f} ± {se:.4f} ({zv:+.2f}σ)")
        lines.append(f"| {rlab} | " + " | ".join(cells) + " |")

    (OUT / "summary.md").write_text("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--boot", type=int, default=1000)
    ap.add_argument("--boot-etilde", type=int, default=500)
    ap.add_argument("--seed", type=int, default=20261128)
    args = ap.parse_args()
    run_a11(boot=args.boot, boot_etilde=args.boot_etilde, seed=args.seed)
    print((OUT / "summary.md").read_text())


if __name__ == "__main__":
    main()
