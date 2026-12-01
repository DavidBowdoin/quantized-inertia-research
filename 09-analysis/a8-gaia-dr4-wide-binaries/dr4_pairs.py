#!/usr/bin/env python3
"""A8 Gaia DR4 pair search and chance-alignment probabilities R_chance.

Builds the pair catalogue that `wide_binaries_qi.py --dr4-csv` reads, from a single-star Gaia DR4 export,
and assigns every pair an empirical chance-alignment ratio R following El-Badry, Rix & Heintz (2021,
MNRAS 506, 2269; arXiv:2101.05282v3) Section 3 and Appendix A:

  * Shifted control catalogue (Sect. 3; Appendix A): each star's search position is moved by
    +0.5 sec(dec) deg in RA and by U(-0.5, 0.5) deg in Dec, independently in each of N realisations
    (default 30), and companions are searched among the unshifted stars with the same cuts as real pairs.
    Shifting "doubles the number of possible chance alignments", so each shifted pair carries weight 0.5
    (El-Badry keep them with 50% probability; a 0.5 weight has the same expectation and less noise).
  * Densities (Appendix A, Table A1): 7-D Gaussian KDE, bandwidth 0.2, on the rescaled features
    log10(theta/arcsec), 4/parallax_1, 4 sigma_dparallax, 4 log10(Sigma), v_perp,1 / 50,
    |dparallax|/sigma_dparallax, 2 erf((dmu - dmu_orbit)/sigma_dmu); star 1 = brighter component.
    Candidate densities use leave-10%-out; the chance density is divided by N.
  * R = N_chance(x) / N_candidates(x) (El-Badry Eq. 8).

Two R values are written per pair:
  * R_chance (used by wide_binaries_qi.py's R_chance < 0.01 cut) is an EDITORIAL "QI-safe" variant. El-Badry's
    7th feature, 2 erf((dmu - dmu_orbit)/sigma_dmu), measures each pair against a Newtonian 5 Msun circular-orbit
    ceiling (their Eqs. 6-7); with A8's precise astrometry it becomes a step at that ceiling, so cutting on it
    would reimpose the Newtonian velocity bound that A8's flat 5 km/s ceiling exists to avoid (super-Keplerian
    pairs land among the chance alignments). R_chance replaces that feature with a model-free
    1.5 log10(dv_perp / 0.01 km/s), where dv_perp = 4.74 d_1 dmu, so the KDE learns the velocity-separation
    relation of bound pairs from the data rather than from Newton.
  * R_chance_elbadry7d uses El-Badry's seven features unchanged, for comparison only.

Editorial adaptations (not El-Badry's exact procedure; label them when reporting), including:
  * The QI-safe 7th feature above (R_chance); El-Badry's version is kept only as R_chance_elbadry7d.
  * Search and cuts are A8's former DR4 self-join query, not El-Badry's 1 kpc / 1 pc search with their
    Eq. 2 parallax and Eq. 3 proper-motion cuts: per-star d < 300 pc, parallax_over_error > 100, |b| > 15 deg,
    G < 18, RUWE < 1.25 (DR4_SINGLE_STAR_ADQL, re-applied in load_stars); per-pair projected s < 50 kau,
    |d1 - d2| < 3 sqrt(sd1^2 + sd2^2 + 0.04 pc^2) and a flat 5 km/s ceiling. No cluster, moving-group or
    resolved-triple cleaning, and no removal of theta < 0.5 arcsec pairs.
  * Sigma (feature 4) is the density of the downloaded single-star sample within 1 deg of star 1, per deg^2
    of footprint (corrected for the |b| = 15 deg edge), not El-Badry's density of all G < 18 sources.
  * Shifted pairs carry weight 0.5 instead of being kept at random with 50% probability.
  * Shifted pairs that coincide with a real candidate pair (possible for d < ~30 pc, where 50 kau exceeds
    0.5 deg) are dropped from the control so true binaries cannot enter it.
  * Leave-10%-out candidate densities are rescaled by 1/0.9 to the full sample; kernels are truncated at
    6 bandwidths. A pair whose candidate kernel sum is below exp(-2) (less than about one other candidate
    within ~2 bandwidths) is unclassifiable and gets R = 1e9 (never passes R < 0.01); R can be exactly 0 when
    candidates but no control pairs lie nearby.

Usage (repo root; data/ is git-ignored):
    A8=09-analysis/a8-gaia-dr4-wide-binaries
    .venv/bin/python -I $A8/dr4_pairs.py --emit-adql > /tmp/q.adql      # run this query on the Gaia archive
    .venv/bin/python -I $A8/dr4_pairs.py --stars $A8/data/gaia_dr4_single_stars.csv \\
        --out $A8/data/gaia_dr4_wide_binaries.csv
    .venv/bin/python -I $A8/wide_binaries_qi.py --dr4-csv $A8/data/gaia_dr4_wide_binaries.csv
"""
from __future__ import annotations

import argparse
import csv
import math
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.special import erf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from wide_binaries_qi import DR4_SINGLE_STAR_ADQL, KAPPA, single_star_adql  # noqa: E402  (KAPPA: km/s per pc*mas/yr)

R_CHANCE_SOURCE = "A8 dr4_pairs.py v1: El-Badry+21 App. A shifted-catalogue 7-D KDE (bw 0.2), QI-safe dv feature"
S_MAX_KAU = 50.0
VP_MAX_KMS = 5.0
ARCSEC_PER_RAD = 180.0 / math.pi * 3600.0
N_CAND_MIN = math.exp(-2.0)   # minimum leave-out candidate kernel sum for a pair to be classifiable


STAR_COLS = (
    "source_id", "ra", "dec", "b", "parallax", "parallax_error", "pmra", "pmra_error", "pmdec", "pmdec_error",
    "phot_g_mean_mag", "bp_rp", "ruwe", "radial_velocity", "radial_velocity_error",
    "ag_gspphot", "ipd_frac_multi_peak", "non_single_star",
)

# Output columns: exactly the aliases that wide_binaries_qi.load_catalog accepts for DR4 exports
OUT_COLS = (
    "source_id1", "source_id2", "R_chance", "R_chance_source", "R_chance_elbadry7d", "s_kau",
    "d1_pc", "d1_err_pc", "d2_pc", "d2_err_pc", "abs_g1", "abs_g2", "ag1", "ag2",
    "pmra1", "pmra1_error", "pmdec1", "pmdec1_error", "pmra2", "pmra2_error", "pmdec2", "pmdec2_error",
    "radial_velocity1", "radial_velocity1_error", "radial_velocity2", "radial_velocity2_error",
    "ruwe1", "ruwe2", "bp_rp1", "bp_rp2", "ra1", "dec1", "ra2", "dec2",
    "ipd_frac_multi_peak1", "ipd_frac_multi_peak2", "non_single_star1", "non_single_star2",
)


def load_stars(path: Path) -> dict[str, np.ndarray]:
    """Stream the single-star export (source_id int64, other columns float; blank -> NaN) and re-apply the
    per-star cuts of DR4_SINGLE_STAR_ADQL, so a looser export cannot silently break the pair-search radius."""
    from array import array
    with path.open(newline="") as f:
        reader = csv.reader(f)
        hdr = [h.strip() for h in next(reader)]
        missing = [c for c in STAR_COLS if c not in hdr]
        if missing:
            raise KeyError(f"{path} is missing columns {missing}")
        idx = [hdr.index(c) for c in STAR_COLS]
        sid = array("q")
        vals = [array("d") for _ in STAR_COLS[1:]]
        nan_tokens = ("", "nan", "NaN", "NULL", "None", "null")
        for row in reader:
            if not row:
                continue
            sid.append(int(row[idx[0]]))
            for a, ci in zip(vals, idx[1:]):
                v = row[ci].strip()
                a.append(float("nan") if v in nan_tokens else float(v))
    if len(sid) == 0:
        raise ValueError(f"{path} has no rows")
    S = {"source_id": np.frombuffer(sid, dtype=np.int64).copy()}
    for c, a in zip(STAR_COLS[1:], vals):
        S[c] = np.frombuffer(a, dtype=float).copy()
    with np.errstate(invalid="ignore", divide="ignore"):
        keep = ((S["parallax"] > 3.333) & np.isfinite(S["parallax"])
                & (S["parallax_error"] > 0.0) & np.isfinite(S["parallax_error"])
                & (S["parallax"] / S["parallax_error"] > 100.0)
                & (np.abs(S["b"]) > 15.0) & (np.abs(S["b"]) <= 90.0)
                & (S["phot_g_mean_mag"] < 18.0) & np.isfinite(S["phot_g_mean_mag"])
                & (S["ruwe"] > 0.0) & (S["ruwe"] < 1.25)
                & np.isfinite(S["pmra"]) & np.isfinite(S["pmdec"])
                & np.isfinite(S["pmra_error"]) & (S["pmra_error"] >= 0.0)
                & np.isfinite(S["pmdec_error"]) & (S["pmdec_error"] >= 0.0)
                & np.isfinite(S["ra"]) & (S["dec"] >= -90.0) & (S["dec"] <= 90.0))
    if not np.all(keep):
        print(f"load_stars: dropped {int(np.sum(~keep))} of {len(keep)} rows failing the per-star cuts")
        S = {k: v[keep] for k, v in S.items()}
    return S


def unit_vectors(ra_deg: np.ndarray, dec_deg: np.ndarray) -> np.ndarray:
    ra, dec = np.deg2rad(ra_deg), np.deg2rad(dec_deg)
    return np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], axis=-1)


def chord(theta_rad: np.ndarray | float) -> np.ndarray | float:
    return 2.0 * np.sin(0.5 * np.asarray(theta_rad))


def candidate_pairs(
    S: dict[str, np.ndarray],
    search_ra: np.ndarray,
    search_dec: np.ndarray,
    shifted: bool,
    u_true: np.ndarray | None = None,
    tree: cKDTree | None = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (i, j, theta_arcsec) for pairs passing A8's pair cuts.

    Star i sits at (search_ra, search_dec); star j at its true position. For real pairs search = true and only
    i < j is kept (each pair once); for a shifted control every ordered (i, j), i != j, is kept.
    """
    plx = S["parallax"]
    if u_true is None:
        u_true = unit_vectors(S["ra"], S["dec"])
    u_search = u_true if (not shifted and search_ra is S["ra"] and search_dec is S["dec"]) else unit_vectors(search_ra, search_dec)
    if tree is None:
        tree = cKDTree(u_true)
    # 50 kau subtends 50 * parallax[mas] arcsec at star i's distance. Search 20% wider (the partner's parallax is
    # not known yet; with parallax_over_error > 100 consistent pairs differ by ~2%), then cut s < 50 kau using the
    # mean parallax (the former query cut on star 1's parallax and reported s_kau with the mean; negligible here).
    theta_max = S_MAX_KAU * plx / ARCSEC_PER_RAD * 1.2   # rad
    nbrs = tree.query_ball_point(u_search, r=chord(theta_max))
    ii = np.repeat(np.arange(len(plx)), [len(n) for n in nbrs])
    jj = np.fromiter((j for n in nbrs for j in n), dtype=np.int64, count=len(ii))
    keep = (ii != jj) if shifted else (ii < jj)
    ii, jj = ii[keep], jj[keep]
    cosang = np.clip(np.sum(u_search[ii] * u_true[jj], axis=1), -1.0, 1.0)
    theta_as = np.arccos(cosang) * ARCSEC_PER_RAD
    d_mean = 1000.0 / (0.5 * (plx[ii] + plx[jj]))
    s_kau = theta_as * d_mean / 1000.0
    d_i, d_j = 1000.0 / plx[ii], 1000.0 / plx[jj]
    sd_i = 1000.0 * S["parallax_error"][ii] / plx[ii] ** 2
    sd_j = 1000.0 * S["parallax_error"][jj] / plx[jj] ** 2
    d_ok = np.abs(d_i - d_j) < 3.0 * np.sqrt(sd_i ** 2 + sd_j ** 2 + 0.04)
    dmu = np.hypot(S["pmra"][ii] - S["pmra"][jj], S["pmdec"][ii] - S["pmdec"][jj])
    v_ok = KAPPA * d_mean * dmu < VP_MAX_KMS
    ok = (s_kau < S_MAX_KAU) & d_ok & v_ok & (theta_as > 0.0)
    return ii[ok], jj[ok], theta_as[ok]


def local_density_per_deg2(
    S: dict[str, np.ndarray],
    radius_deg: float = 1.0,
    u: np.ndarray | None = None,
    tree: cKDTree | None = None,
) -> np.ndarray:
    """Sources of the downloaded sample within radius_deg of each star, per deg^2 (editorial Sigma proxy)."""
    if u is None:
        u = unit_vectors(S["ra"], S["dec"])
    if tree is None:
        tree = cKDTree(u)
    counts = tree.query_ball_point(u, r=chord(math.radians(radius_deg)), return_length=True)
    # Fraction of the cap inside the |b| > 15 deg footprint (flat-sky circular-segment approximation)
    h = np.clip((np.abs(S["b"]) - 15.0) / radius_deg, -1.0, 1.0)
    frac_in = 1.0 - (np.arccos(h) - h * np.sqrt(1.0 - h * h)) / math.pi
    return np.maximum(counts, 1) / (math.pi * radius_deg ** 2 * np.maximum(frac_in, 0.25))


def pair_features(
    S: dict[str, np.ndarray], i: np.ndarray, j: np.ndarray, theta_as: np.ndarray, sigma: np.ndarray,
    variant: str = "qi_safe",
) -> np.ndarray:
    """El-Badry+21 Table A1 scaled features; star 1 = the brighter component of each pair.

    variant="elbadry7d": Table A1 unchanged. variant="qi_safe" (editorial): the 7th feature is
    1.5 log10(dv_perp / 0.01 km/s) instead of El-Badry's Newtonian-ceiling 2 erf((dmu - dmu_orbit)/sigma_dmu).
    """
    bright_i = S["phot_g_mean_mag"][i] <= S["phot_g_mean_mag"][j]
    p, q = np.where(bright_i, i, j), np.where(bright_i, j, i)
    plx1, plx2 = S["parallax"][p], S["parallax"][q]
    sig_dplx = np.hypot(S["parallax_error"][p], S["parallax_error"][q])
    dmua = S["pmra"][p] - S["pmra"][q]
    dmud = S["pmdec"][p] - S["pmdec"][q]
    dmu = np.maximum(np.hypot(dmua, dmud), 1e-12)
    sig_dmu = np.sqrt((S["pmra_error"][p] ** 2 + S["pmra_error"][q] ** 2) * dmua ** 2
                      + (S["pmdec_error"][p] ** 2 + S["pmdec_error"][q] ** 2) * dmud ** 2) / dmu   # Eq. 5
    dmu_orb = 0.44 * plx1 ** 1.5 * np.maximum(theta_as, 1e-6) ** -0.5                           # Eq. 6
    v_perp1 = KAPPA * (1000.0 / plx1) * np.hypot(S["pmra"][p], S["pmdec"][p])
    if variant == "elbadry7d":
        f7 = 2.0 * erf((dmu - dmu_orb) / np.maximum(sig_dmu, 1e-12))
    elif variant == "qi_safe":
        f7 = 1.5 * np.log10(np.maximum(KAPPA * (1000.0 / plx1) * dmu, 0.01) / 0.01)
    else:
        raise ValueError(f"unknown feature variant {variant}")
    return np.column_stack([
        np.log10(np.maximum(theta_as, 1e-6)),
        4.0 / plx1,
        4.0 * sig_dplx,
        4.0 * np.log10(sigma[p]),
        v_perp1 / 50.0,
        np.abs(plx1 - plx2) / sig_dplx,
        f7,
    ])


def kde_sum(train: np.ndarray, query: np.ndarray, weights: np.ndarray | None = None,
            bw: float = 0.2, cutoff_sigma: float = 6.0, max_pairs_per_chunk: float = 1.0e7) -> np.ndarray:
    """Unnormalised Gaussian kernel sums sum_k w_k exp(-|x - t_k|^2 / 2 bw^2), truncated at cutoff_sigma*bw.

    Query chunks are cut from each query's own neighbour count so no sparse distance block exceeds about
    max_pairs_per_chunk entries (1e7 entries peaked at about 1-2 GB in review probes), even where dense queries are
    contiguous (rows arrive in source_id order, i.e. clustered on the sky).
    """
    out = np.zeros(len(query))
    if len(train) == 0 or len(query) == 0:
        return out
    w = np.ones(len(train)) if weights is None else np.asarray(weights, dtype=float)
    tree = cKDTree(train)
    n_nb = np.asarray(tree.query_ball_point(query, r=cutoff_sigma * bw, return_length=True), dtype=float)
    bounds = [0]
    acc = 0.0
    for q_idx, c in enumerate(n_nb):
        if acc + c > max_pairs_per_chunk and q_idx > bounds[-1]:
            bounds.append(q_idx)
            acc = 0.0
        acc += c
    bounds.append(len(query))
    for a, b in zip(bounds[:-1], bounds[1:]):
        qt = cKDTree(query[a:b])
        # 'ndarray' output keeps exact-zero distances (identical feature vectors), unlike dok output
        dm = qt.sparse_distance_matrix(tree, cutoff_sigma * bw, output_type="ndarray")
        contrib = w[dm["j"]] * np.exp(-0.5 * (dm["v"] / bw) ** 2)
        out[a:b] += np.bincount(dm["i"], weights=contrib, minlength=b - a)
    return out


def compute_r_chance(
    S: dict[str, np.ndarray],
    n_real: int = 30,
    seed: int = 20261202,
    bw: float = 0.2,
) -> dict[str, np.ndarray]:
    """Real candidate pairs plus El-Badry-style R for each (R = N_chance / N_candidates), in both feature variants."""
    if n_real < 1:
        raise ValueError("need at least one shifted realisation")
    rng = np.random.default_rng(seed)
    u_true = unit_vectors(S["ra"], S["dec"])
    sky_tree = cKDTree(u_true)
    sigma = local_density_per_deg2(S, u=u_true, tree=sky_tree)
    ci, cj, cth = candidate_pairs(S, S["ra"], S["dec"], shifted=False, u_true=u_true, tree=sky_tree)
    real_keys = set(zip(np.minimum(ci, cj).tolist(), np.maximum(ci, cj).tolist()))

    sh_i, sh_j, sh_th = [], [], []
    for _ in range(n_real):
        ra_s = (S["ra"] + 0.5 / np.maximum(np.cos(np.deg2rad(S["dec"])), 1e-4)) % 360.0
        dec_s = np.clip(S["dec"] + rng.uniform(-0.5, 0.5, len(S["dec"])), -89.999, 89.999)
        si, sj, sth = candidate_pairs(S, ra_s, dec_s, shifted=True, u_true=u_true, tree=sky_tree)
        if len(si):
            lo, hi = np.minimum(si, sj), np.maximum(si, sj)
            fresh = np.fromiter(((a, b) not in real_keys for a, b in zip(lo.tolist(), hi.tolist())), dtype=bool, count=len(si))
            sh_i.append(si[fresh]); sh_j.append(sj[fresh]); sh_th.append(sth[fresh])
    si = np.concatenate(sh_i) if sh_i else np.empty(0, dtype=np.int64)
    sj = np.concatenate(sh_j) if sh_j else np.empty(0, dtype=np.int64)
    sth = np.concatenate(sh_th) if sh_th else np.empty(0)
    if len(si) == 0:
        raise ValueError("the shifted control catalogue is empty, so R_chance cannot be estimated; "
                         "check the input (too few stars?) or increase --realisations")
    w_ch = np.full(len(si), 0.5)   # shifting doubles the possible chance pairs (El-Badry Sect. 3)
    fold = rng.integers(0, 10, len(ci))

    out = {"i": ci, "j": cj, "theta_as": cth, "n_shifted_pairs_total": int(len(si))}
    for variant, key in (("qi_safe", "R"), ("elbadry7d", "R_elbadry7d")):
        x_cand = pair_features(S, ci, cj, cth, sigma, variant=variant)
        x_ch = pair_features(S, si, sj, sth, sigma, variant=variant)
        n_chance = kde_sum(x_ch, x_cand, w_ch, bw=bw) / float(n_real)
        n_cand = np.zeros(len(ci))
        for k in range(10):   # leave-10%-out, rescaled from the 90% training set to the full sample
            te, tr = fold == k, fold != k
            n_cand[te] = kde_sum(x_cand[tr], x_cand[te], bw=bw) / 0.9
        # Candidate density below exp(-2) (less than one other candidate within ~2 bandwidths): unclassifiable
        # outlier -> conservative sentinel 1e9, so far-tail pairs cannot pass as R = 0
        out[key] = np.where(n_cand >= N_CAND_MIN, n_chance / np.maximum(n_cand, 1e-300), 1e9)
        out["n_chance_" + variant] = n_chance
        out["n_cand_" + variant] = n_cand
    return out


def write_pairs_csv(S: dict[str, np.ndarray], res: dict[str, np.ndarray], path: Path) -> int:
    """Write the --dr4-csv input: star 1 = lower source_id (as in the former self-join), one row per pair."""
    i, j = res["i"], res["j"]
    swap = S["source_id"][i] > S["source_id"][j]
    a, b = np.where(swap, j, i), np.where(swap, i, j)
    plx_mean = 0.5 * (S["parallax"][a] + S["parallax"][b])
    s_kau = res["theta_as"] * (1000.0 / plx_mean) / 1000.0

    def nz(x: np.ndarray, fill: float) -> np.ndarray:
        return np.where(np.isfinite(x), x, fill)

    def absg(k: np.ndarray) -> np.ndarray:
        return S["phot_g_mean_mag"][k] + 5.0 * np.log10(S["parallax"][k] / 100.0)

    cols = {
        "source_id1": S["source_id"][a], "source_id2": S["source_id"][b],
        "R_chance": res["R"], "R_chance_elbadry7d": res["R_elbadry7d"], "s_kau": s_kau,
        "d1_pc": 1000.0 / S["parallax"][a], "d1_err_pc": 1000.0 * S["parallax_error"][a] / S["parallax"][a] ** 2,
        "d2_pc": 1000.0 / S["parallax"][b], "d2_err_pc": 1000.0 * S["parallax_error"][b] / S["parallax"][b] ** 2,
        "abs_g1": absg(a), "abs_g2": absg(b),
        "ag1": nz(S["ag_gspphot"][a], 0.0), "ag2": nz(S["ag_gspphot"][b], 0.0),
        "pmra1": S["pmra"][a], "pmra1_error": S["pmra_error"][a], "pmdec1": S["pmdec"][a], "pmdec1_error": S["pmdec_error"][a],
        "pmra2": S["pmra"][b], "pmra2_error": S["pmra_error"][b], "pmdec2": S["pmdec"][b], "pmdec2_error": S["pmdec_error"][b],
        # Same sentinels as the former ADQL COALESCE (load_catalog treats RV <= -999 as missing)
        "radial_velocity1": nz(S["radial_velocity"][a], -10000.0), "radial_velocity1_error": nz(S["radial_velocity_error"][a], 99.0),
        "radial_velocity2": nz(S["radial_velocity"][b], -20000.0), "radial_velocity2_error": nz(S["radial_velocity_error"][b], 99.0),
        "ruwe1": S["ruwe"][a], "ruwe2": S["ruwe"][b], "bp_rp1": S["bp_rp"][a], "bp_rp2": S["bp_rp"][b],
        "ra1": S["ra"][a], "dec1": S["dec"][a], "ra2": S["ra"][b], "dec2": S["dec"][b],
        "ipd_frac_multi_peak1": nz(S["ipd_frac_multi_peak"][a], 0.0), "ipd_frac_multi_peak2": nz(S["ipd_frac_multi_peak"][b], 0.0),
        "non_single_star1": nz(S["non_single_star"][a], 0.0), "non_single_star2": nz(S["non_single_star"][b], 0.0),
    }
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(OUT_COLS)
        for k in range(len(a)):
            row = []
            for c in OUT_COLS:
                if c == "R_chance_source":
                    row.append(R_CHANCE_SOURCE)
                elif c in ("source_id1", "source_id2"):
                    row.append(int(cols[c][k]))
                else:
                    row.append(repr(float(cols[c][k])))
            w.writerow(row)
    return int(len(a))


def main() -> None:
    ap = argparse.ArgumentParser(description="A8 Gaia DR4 pair search + El-Badry-style R_chance")
    ap.add_argument("--emit-adql", action="store_true", help="Print the single-star ADQL query and exit")
    ap.add_argument("--release", choices=("dr4", "dr3"), default="dr4", help="Gaia release for --emit-adql (default dr4)")
    ap.add_argument("--stars", type=Path, help="Single-star CSV exported with the --emit-adql query")
    ap.add_argument("--out", type=Path, help="Output pair CSV for wide_binaries_qi.py --dr4-csv")
    ap.add_argument("--realisations", type=int, default=30, help="Shifted-catalogue realisations (El-Badry: 30; >= 1)")
    ap.add_argument("--seed", type=int, default=20261202)
    args = ap.parse_args()
    if args.emit_adql:
        print(single_star_adql(args.release), end="")
        return
    if args.stars is None or args.out is None:
        ap.error("--stars and --out are required unless --emit-adql is given")
    S = load_stars(args.stars)
    res = compute_r_chance(S, n_real=args.realisations, seed=args.seed)
    n = write_pairs_csv(S, res, args.out)
    n_clean = int(np.sum(res["R"] < 0.01))
    n_clean7 = int(np.sum(res["R_elbadry7d"] < 0.01))
    print(f"{len(S['source_id'])} stars -> {n} candidate pairs ({n_clean} with R_chance < 0.01; "
          f"{n_clean7} with El-Badry 7-D R < 0.01; "
          f"{res['n_shifted_pairs_total']} shifted control pairs over {args.realisations} realisations). Wrote {args.out}")


if __name__ == "__main__":
    main()
