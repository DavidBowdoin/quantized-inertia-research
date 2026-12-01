#!/usr/bin/env python3
"""Unit and synthetic injection-recovery tests for A8 (wide_binaries_qi.py)."""
from __future__ import annotations

import math
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import wide_binaries_qi as wb  # noqa: E402


DR4_HDR = (
    "source_id1,source_id2,R_chance,R_chance_source,s_kau,d1_pc,d1_err_pc,d2_pc,d2_err_pc,"
    "abs_g1,abs_g2,ag1,ag2,pmra1,pmra1_error,pmdec1,pmdec1_error,pmra2,pmra2_error,"
    "pmdec2,pmdec2_error,radial_velocity1,radial_velocity1_error,"
    "radial_velocity2,radial_velocity2_error,ruwe1,ruwe2,bp_rp1,bp_rp2,"
    "ra1,dec1,ra2,dec2,ipd_frac_multi_peak1,ipd_frac_multi_peak2,"
    "non_single_star1,non_single_star2\n"
)


def write_synthetic_dr4_csv(path: Path, n: int = 600, seed: int = 7) -> None:
    """Small DR4-format pair catalogue (no per-pair eccentricities) whose rows pass load_catalog's cuts."""
    rng = np.random.default_rng(seed)
    s = 10.0 ** rng.uniform(np.log10(0.25), np.log10(28.0), n)
    vc = 29.78 * np.sqrt(1.6 / (s * 1000.0))                      # km/s, M_tot ~ 1.6 Msun
    ang = rng.uniform(0.0, 2.0 * np.pi, n)
    dmu = 0.6 * vc / (wb.KAPPA * 100.0)                            # mas/yr at d = 100 pc
    lines = []
    for k in range(n):
        lines.append(
            f"{2 * k + 1},{2 * k + 2},0.001,test,{s[k]:.6f},100.0,0.2,100.0,0.2,6.0,7.0,0.0,0.0,"
            f"10.0,0.02,-10.0,0.02,{10.0 + dmu[k] * np.cos(ang[k]):.6f},0.02,{-10.0 + dmu[k] * np.sin(ang[k]):.6f},0.02,"
            f"15.0,0.5,-20000.0,99.0,1.02,1.03,1.2,1.5,"
            f"180.0,30.0,{180.0 + s[k] * 10.0 / 3600.0 / np.cos(np.radians(30.0)):.8f},30.0,0,0,0,0\n"
        )
    path.write_text(DR4_HDR + "".join(lines))


class TestWideBinariesQI(unittest.TestCase):
    def test_ml19_exact_equations_and_limits(self) -> None:
        """Reproduce McCulloch & Lucio (2019) Eqs. 5, 9, 13 numbers and asymptotic limits."""
        v_asym = wb.ml19_qi_dv(1.0e22, m_star_kg=1.0e30, theta_m=8.8e26) * 1e-3
        expected = (8.0 * wb.G_SI * 1.0e30 * wb.C_LIGHT ** 2 / 8.8e26) ** 0.25 * 1e-3
        self.assertAlmostEqual(v_asym, expected, places=5)
        self.assertAlmostEqual(v_asym, 0.483, places=3)

        d20 = 20000.0 * wb.AU_M
        vn = wb.ml19_newton_dv(d20, 1.0e30) * 1e-3
        vm = wb.ml19_mond_efe_dv(d20, 1.0e30) * 1e-3
        vq = wb.ml19_qi_dv(d20, 1.0e30) * 1e-3
        self.assertAlmostEqual(vn, 0.211, places=2)
        self.assertTrue(0.28 < vm < 0.33)
        self.assertTrue(vq > 0.50)

        d_far = 1.0e20
        ratio = wb.ml19_mond_efe_dv(d_far, 1.0e30, a0=1.2e-10, ag=1.0e-10) / wb.ml19_newton_dv(d_far, 1.0e30)
        self.assertAlmostEqual(ratio, math.sqrt(2.2), places=6)

    def test_perstar_eq8_and_galactic_cap_relations(self) -> None:
        """Verify per-star ML19, symmetric Eq. 8, Galactic cap C7, and hybrid C8 limits."""
        m_msun = 1.0e30 / wb.M_SUN
        d_arr = np.geomspace(1e2 * wb.AU_M, 1e6 * wb.AU_M, 30)
        m1 = np.full_like(d_arr, m_msun)
        g_per = wb.gamma_boost("qi_ml19_perstar", d_arr, m1, m1)
        g_eq = wb.gamma_boost("qi_ml19_equal", d_arr, m1, m1)
        g_ml19 = (wb.ml19_qi_dv(d_arr, 1.0e30) / wb.ml19_newton_dv(d_arr, 1.0e30)) ** 2
        np.testing.assert_allclose(g_per, g_eq, rtol=1e-12)
        np.testing.assert_allclose(g_per, g_ml19, rtol=1e-12)

        # In deep limit, equal-mass ML19 per-star boost is sqrt(2) * Eq. 8 mutual boost!
        d_deep = np.array([1.0e8 * wb.AU_M])
        g_eq8_deep = wb.gamma_boost("qi_eq8_mutual", d_deep, np.array([0.5]), np.array([0.5]))[0]
        g_ml19_deep = wb.gamma_boost("qi_ml19_perstar", d_deep, np.array([0.5]), np.array([0.5]))[0]
        self.assertAlmostEqual(g_ml19_deep / g_eq8_deep, math.sqrt(2.0), places=4)

        # C7 and C8 remain bounded by Galactic external field as r -> inf
        g_c7 = wb.gamma_boost("qi_c7_gal_cap", d_deep, np.array([0.5]), np.array([0.5]), g_ext_ms2=2.16e-10)[0]
        g_c8 = wb.gamma_boost("qi_c8_hybrid_efe", d_deep, np.array([0.5]), np.array([0.5]), g_ext_ms2=2.16e-10)[0]
        self.assertAlmostEqual(g_c7, 1.0 + wb.AQ_PUBLISHED / 2.16e-10, places=5)
        self.assertTrue(1.15 < g_c8 < 1.35)

        prox = wb.proxima_predictions(m_ab_msun=2.00, r_au=15000.0, theta_m=8.8e26)
        self.assertAlmostEqual(prox["v_newton_circ_kms"], 0.344, places=3)
        self.assertAlmostEqual(prox["v_qi_deep_eq6_kms"], 0.483, places=3)

    def test_exact_potential_derivatives_match_gamma_boost(self) -> None:
        """Verify analytical central potentials differentiate to gamma_boost * G M_tot / r^2."""
        r = np.array([2.0e14, 1.5e15, 6.0e15])
        m1 = np.array([0.65, 0.55, 0.40])
        m2 = np.array([0.45, 0.35, 0.30])
        eps = 1e-6 * r
        for mk in ("newton", "qi_eq8_mutual", "qi_rel_simple", "qi_ml19_perstar"):
            dphi = (wb.exact_central_potential(mk, r + eps, m1, m2) - wb.exact_central_potential(mk, r - eps, m1, m2)) / (2.0 * eps)
            arel = wb.gamma_boost(mk, r, m1, m2) * wb.G_SI * wb.M_SUN * (m1 + m2) / (r * r)
            np.testing.assert_allclose(dphi, arel, rtol=1e-8)

    def test_spherical_perspective_exact_zero_for_comoving_pair(self) -> None:
        """Two stars with identical 3D velocity at common distance yield zero intrinsic proper-motion diff."""
        ra1 = np.array([359.7, 120.0])
        dec1 = np.array([72.0, -55.0])
        ra2 = np.array([0.3, 121.2])
        dec2 = np.array([72.4, -54.5])
        dm = np.array([25.0, 40.0])
        V = np.array([[22.0, -35.0, 48.0], [-18.0, 42.0, -29.0]])

        def project_star(ra_d: np.ndarray, dec_d: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
            ra, dec = np.deg2rad(ra_d), np.deg2rad(dec_d)
            rhat = np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], axis=-1)
            ea = np.stack([-np.sin(ra), np.cos(ra), np.zeros_like(ra)], axis=-1)
            ed = np.stack([-np.sin(dec) * np.cos(ra), -np.sin(dec) * np.sin(ra), np.cos(dec)], axis=-1)
            vr = np.sum(V * rhat, axis=-1)
            mua = np.sum(V * ea, axis=-1) / (wb.KAPPA * dm)
            mud = np.sum(V * ed, axis=-1) / (wb.KAPPA * dm)
            return vr, mua, mud

        _, mua1, mud1 = project_star(ra1, dec1)
        _, mua2, mud2 = project_star(ra2, dec2)
        r1 = np.stack([np.cos(np.deg2rad(dec1)) * np.cos(np.deg2rad(ra1)), np.cos(np.deg2rad(dec1)) * np.sin(np.deg2rad(ra1)), np.sin(np.deg2rad(dec1))], axis=-1)
        r2 = np.stack([np.cos(np.deg2rad(dec2)) * np.cos(np.deg2rad(ra2)), np.cos(np.deg2rad(dec2)) * np.sin(np.deg2rad(ra2)), np.sin(np.deg2rad(dec2))], axis=-1)
        rm = (r1 + r2) / np.linalg.norm(r1 + r2, axis=-1, keepdims=True)
        vr_bisect = np.sum(V * rm, axis=-1)
        dmua_c, dmud_c = wb.spherical_perspective_correction(
            ra1, dec1, ra2, dec2, mua1, mud1, mua2, mud2, dm, vr_bisect
        )
        np.testing.assert_allclose(np.hypot(dmua_c, dmud_c), 0.0, atol=1e-11)

    def test_extinction_dereddening_and_ruwe_triple_mass_monotonicity(self) -> None:
        """Verify dereddened MagG_0 ensures m_true > m_cat and RUWE rejects large short-period wobbles."""
        rng = np.random.default_rng(99)
        mg0 = np.linspace(5.0, 13.5, 400)
        m_cat = 10.0 ** wb.poly_eval(wb.POLY_MV, mg0)
        m_tr, _, _ = wb.simulate_inner_triple_kick(rng, mg0, np.full(400, 100.0), np.full(400, 5.0))
        self.assertTrue(np.all(m_tr > m_cat))

        # At d = 2 pc, a_max = 2 AU so every candidate inner orbit has P_in < 2.83 yr, yet unequal pairs with
        # a_in ~ 0.1-2 AU have wobble_mas >= 0.75 and must be rejected on RUWE < 1.2 (n_rejected > 100 for 200 draws).
        m_near, _, _, n_rej = wb.simulate_inner_triple_kick(
            rng, np.full(200, 6.0), np.full(200, 2.0), np.full(200, 5.0), return_n_rejected=True
        )
        self.assertEqual(len(m_near), 200)
        self.assertGreater(n_rej, 100)

        # Verify Chae (2023, p. 11) csv_individual truncated Gaussian uses full (e - e0), (e1 - e) 1-sigma widths on (0.001, 0.999)
        C_e = {
            "e_csv": np.array([0.50]),
            "e0_csv": np.array([0.40]),
            "e1_csv": np.array([0.60]),
        }
        ii = np.zeros(50000, dtype=int)
        ed = wb.draw_eccentricities(rng, np.ones(50000), "csv_individual", C=C_e, ii=ii)
        self.assertTrue(np.all((ed > 0.001) & (ed < 0.999)))
        self.assertAlmostEqual(float(np.std(ed)), 0.10, delta=0.003)

    def test_kepler_projection_and_synthetic_recovery(self) -> None:
        """Verify 3D Keplerian projection moments and E2w recovery of Newton and QI."""
        rng = np.random.default_rng(12345)
        e_zero = np.full(60000, 0.0005)
        s_over_a, _, vt_circ = wb.kepler_3d_projection(rng, e_zero)
        self.assertAlmostEqual(float(np.mean(s_over_a)), math.pi / 4.0, places=2)
        self.assertAlmostEqual(float(np.mean((vt_circ ** 2) / s_over_a)), 2.0 / 3.0, places=2)
        self.assertTrue(float(np.max(vt_circ)) <= 1.001)

        n = 1200
        s_kau = np.full(n, 12.0)
        s_m = s_kau * 1e3 * wb.AU_M
        m1 = np.full(n, 0.55)
        m2 = np.full(n, 0.45)
        mtot = m1 + m2
        vc = 1e-3 * np.sqrt(wb.G_SI * wb.M_SUN * mtot / s_m)
        dm = np.full(n, 80.0)
        sig_mu = np.full(n, 0.015)
        C_syn = {
            "s_kau": s_kau, "s_m": s_m, "dm": dm, "M1": m1, "M2": m2, "mtot": mtot, "vc": vc,
            "MagG1": np.full(n, 8.2), "MagG2": np.full(n, 9.1),
            "MagG1_0": np.full(n, 8.2), "MagG2_0": np.full(n, 9.1),
            "sig_mua": sig_mu, "sig_mud": sig_mu,
            "sig_vp_iso": wb.KAPPA * dm * sig_mu,
        }
        idx = np.arange(n)
        ens_n = wb.simulate_ensemble(C_syn, idx, rng, model="newton", n_rep=5)
        vt_n = wb.mix_samples(ens_n, 0.15, rng)
        rec_n = wb.estimate_gamma_from_template(vt_n, 0.15, C_syn, idx, rng, trunc=2.2, n_boot=40)
        self.assertAlmostEqual(rec_n["gamma"], 1.0, delta=0.06)

        ens_q = wb.simulate_ensemble(C_syn, idx, rng, model="qi_ml19_perstar", n_rep=5)
        vt_q = wb.mix_samples(ens_q, 0.15, rng)
        rec_q = wb.estimate_gamma_from_template(vt_q, 0.15, C_syn, idx, rng, trunc=2.2, n_boot=40)
        self.assertGreater(rec_q["gamma"], 2.5)

    def test_per_pair_eccentricity_preserved_under_separation_prior(self) -> None:
        """Verify beta_a=1.6 rejection sampling keeps each pair's own separation-dependent eccentricity."""
        rng = np.random.default_rng(20261128)
        n_half = 40000
        s_pooled = np.concatenate([np.full(n_half, 0.3), np.full(n_half, 25.0)])
        e_pooled = wb.draw_eccentricities(rng, s_pooled, "hwang_sep")
        _, _, vt_pooled = wb.kepler_3d_projection(rng, e_pooled, beta_a=1.6)
        med_close = float(np.median(vt_pooled[:n_half]))
        med_wide = float(np.median(vt_pooled[n_half:]))
        self.assertAlmostEqual(med_close, 0.539, delta=0.006)
        self.assertAlmostEqual(med_wide, 0.518, delta=0.006)
        self.assertGreater(med_close - med_wide, 0.014)

    def test_dr4_mode_requires_computed_r_chance_and_applies_ag(self) -> None:
        """--dr4-csv needs R_chance + R_chance_source on every row (no placeholders); ag1/ag2 deredden masses."""
        hdr = (
            "source_id1,source_id2,R_chance,s_kau,d1_pc,d1_err_pc,d2_pc,d2_err_pc,"
            "abs_g1,abs_g2,ag1,ag2,pmra1,pmra1_error,pmdec1,pmdec1_error,pmra2,pmra2_error,"
            "pmdec2,pmdec2_error,radial_velocity1,radial_velocity1_error,"
            "radial_velocity2,radial_velocity2_error,ruwe1,ruwe2,bp_rp1,bp_rp2,"
            "ra1,dec1,ra2,dec2,ipd_frac_multi_peak1,ipd_frac_multi_peak2,"
            "non_single_star1,non_single_star2\n"
        )
        row_zero = (
            "1,2,0.0,5.0,100.0,0.2,100.0,0.2,8.5,9.5,0.5,0.5,10.0,0.02,-10.0,0.02,"
            "10.05,0.02,-10.02,0.02,15.0,0.5,-20000.0,99.0,1.02,1.03,1.8,2.1,"
            "180.0,30.0,180.01,30.0,0,0,0,0\n"
        )
        hdr_src = hdr.replace("R_chance,", "R_chance,R_chance_source,")
        row_valid = row_zero.replace("1,2,0.0,", "1,2,0.0012,dr4_pairs,")
        with tempfile.TemporaryDirectory() as td:
            def load(name: str, text: str) -> dict:
                path = Path(td) / name
                path.write_text(text)
                return wb.load_catalog(path, is_dr4=True)

            # Former ADQL placeholder export: R_chance column of zeros, no provenance -> refuse
            with self.assertRaises(ValueError):
                load("placeholder.csv", hdr + row_zero)
            # Partly computed: one row without provenance, or with a missing R_chance -> refuse
            with self.assertRaises(ValueError):
                load("partial.csv", hdr_src + row_valid + row_zero.replace("1,2,0.0,", "3,4,0.0,,"))
            with self.assertRaises(ValueError):
                load("nan_r.csv", hdr_src + row_valid + row_zero.replace("1,2,0.0,", "3,4,,dr4_pairs,"))
            # A computed R of exactly 0 (no shifted-control pairs nearby) is legitimate
            self.assertEqual(len(load("zero_r.csv", hdr_src + row_zero.replace("1,2,0.0,", "1,2,0.0,dr4_pairs,"))["s_kau"]), 1)
            cat = load("ok.csv", hdr_src + row_valid)
            self.assertEqual(int(cat["is_dr4"][0]), 1)
            # abs_g1 = 8.5, ag1 = 0.5 -> MagG1_0 = 8.0!
            expected_m1 = float(10.0 ** wb.poly_eval(wb.POLY_MV, np.array([8.0]))[0])
            self.assertAlmostEqual(float(cat["M1"][0]), expected_m1, places=10)
            # DR4 catalogues model unresolved triples over the 66-month baseline, not DR3's 34 months
            self.assertAlmostEqual(float(cat["baseline_yr"]), 66.0 / 12.0, places=12)
            # ...and have no per-pair eccentricities, so the CSV-e prior must refuse rather than silently fall back
            self.assertTrue(np.all(np.isnan(cat["e_csv"])))
            with self.assertRaises(ValueError):
                wb.draw_eccentricities(np.random.default_rng(1), cat["s_kau"], "csv_individual", C=cat, ii=np.array([0]))

    @staticmethod
    def _synthetic_stars(seed: int, n_field: int, n_bin: int, s_range: tuple[float, float], dv_kms) -> dict:
        """Field stars in a 10 x 10 deg high-latitude patch plus n_bin injected companions to the first n_bin stars."""
        rng = np.random.default_rng(seed)
        ra = rng.uniform(150.0, 160.0, n_field)
        dec = np.degrees(np.arcsin(rng.uniform(np.sin(np.radians(35.0)), np.sin(np.radians(45.0)), n_field)))
        d = rng.uniform(30.0 ** 3, 300.0 ** 3, n_field) ** (1.0 / 3.0)
        pm = (rng.normal(0.0, 30.0, (n_field, 2)) + [-10.0, 5.0]) / (wb.KAPPA * d[:, None])
        k = np.arange(n_bin)
        s_kau = 10.0 ** rng.uniform(np.log10(s_range[0]), np.log10(s_range[1]), n_bin)
        th, pa = s_kau * 1000.0 / d[k] / 3600.0, rng.uniform(0.0, 2.0 * np.pi, n_bin)
        dv = dv_kms(s_kau)
        cols = {
            "ra": np.r_[ra, ra[k] + th * np.sin(pa) / np.cos(np.radians(dec[k]))],
            "dec": np.r_[dec, dec[k] + th * np.cos(pa)],
            "parallax": np.r_[1000.0 / d, 1000.0 / d[k]],
            "pmra": np.r_[pm[:, 0], pm[k, 0] + dv * np.cos(pa) / (wb.KAPPA * d[k])],
            "pmdec": np.r_[pm[:, 1], pm[k, 1] + dv * np.sin(pa) / (wb.KAPPA * d[k])],
            "phot_g_mean_mag": np.r_[rng.uniform(6.0, 17.0, n_field), rng.uniform(12.0, 17.5, n_bin)],
        }
        n = n_field + n_bin
        return dict(cols, source_id=np.arange(n, dtype=np.int64) * 5 + 1, b=np.full(n, 60.0),
                    parallax_error=cols["parallax"] / 150.0, pmra_error=np.full(n, 0.02), pmdec_error=np.full(n, 0.02),
                    bp_rp=np.full(n, 1.5), ruwe=np.full(n, 1.0), radial_velocity=np.full(n, np.nan),
                    radial_velocity_error=np.full(n, np.nan), ag_gspphot=np.zeros(n),
                    ipd_frac_multi_peak=np.zeros(n), non_single_star=np.zeros(n))

    @staticmethod
    def _injected(res: dict, n_field: int, n_bin: int) -> np.ndarray:
        lo, hi = np.minimum(res["i"], res["j"]), np.maximum(res["i"], res["j"])
        return (lo < n_bin) & (hi == lo + n_field)

    def test_dr4_pairs_finds_binaries_and_assigns_r_chance(self) -> None:
        """dr4_pairs.py recovers injected binaries with low R, gives field coincidences R ~ 1, and its CSV loads."""
        import dr4_pairs as dp
        n_field, n_bin = 60000, 150
        S = self._synthetic_stars(11, n_field, n_bin, (0.3, 3.0), lambda s: 0.7 * 29.78 * np.sqrt(1.2 / (s * 1000.0)))
        res = dp.compute_r_chance(S, n_real=8, seed=5)
        injected = self._injected(res, n_field, n_bin)
        self.assertEqual(int(injected.sum()), n_bin)                       # every injected binary is found
        self.assertGreater(float(np.mean(res["R"][injected] < 0.01)), 0.9)  # close binaries look bound
        self.assertGreater(int((~injected).sum()), 20)                     # some field coincidences exist
        self.assertGreater(float(np.median(res["R"][~injected])), 0.3)      # ...and look like chance alignments
        self.assertGreater(res["n_shifted_pairs_total"], 0)
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "pairs.csv"
            self.assertEqual(dp.write_pairs_csv(S, res, out), len(res["i"]))
            cat = wb.load_catalog(out, is_dr4=True)
            stars = Path(td) / "stars.csv"
            with stars.open("w") as f:
                f.write(",".join(dp.STAR_COLS) + "\n")
                for r in range(3):
                    f.write(",".join(str(int(S[c][r])) if c == "source_id" else repr(float(S[c][r])) for c in dp.STAR_COLS) + "\n")
                f.write("999,1,1,60,2.0,0.01,1,0.02,1,0.02,10,1.5,1.0,,,0,0,0\n")   # d = 500 pc: fails per-star cut
            self.assertEqual(len(dp.load_stars(stars)["source_id"]), 3)
        self.assertEqual(len(cat["s_kau"]), len(res["i"]))
        self.assertTrue(np.all(np.isfinite(cat["R_chance"])))

    def test_dr4_r_chance_does_not_reimpose_newtonian_ceiling(self) -> None:
        """Stress case: if every wide binary moved at 2x El-Badry's Eq. 7 (5 Msun circular) ceiling -- ~4x Newton for
        these ~1.2 Msun pairs, well above A8's own no-EFE QI templates -- the QI-safe R must still classify them as
        bound as often as Keplerian ones; El-Badry's 7-D R does not."""
        import dr4_pairs as dp
        n_field, n_bin = 60000, 600
        frac = {}
        for factor in (0.7, 2.0):
            S = self._synthetic_stars(21, n_field, n_bin, (5.0, 40.0), lambda s, f=factor: f * 2.1 * s ** -0.5)
            res = dp.compute_r_chance(S, n_real=10, seed=3)
            inj = self._injected(res, n_field, n_bin)
            self.assertEqual(int(inj.sum()), n_bin)
            frac[factor] = (float(np.mean(res["R"][inj] < 0.01)), float(np.mean(res["R_elbadry7d"][inj] < 0.01)))
        self.assertGreater(frac[0.7][0], 0.95)
        self.assertGreater(frac[2.0][0], 0.95)                      # QI-safe: super-Keplerian binaries kept
        self.assertLess(frac[2.0][1], frac[2.0][0] - 0.1)          # El-Badry 7-D: Newtonian ceiling bites

    def test_dr4_pairs_reuses_sky_kdtree(self) -> None:
        """compute_r_chance builds the 3D sky cKDTree once and reuses it across density and shifted searches."""
        from unittest.mock import patch
        import dr4_pairs as dp
        S = self._synthetic_stars(13, 15000, 40, (0.3, 3.0), lambda s: 0.7 * 29.78 * np.sqrt(1.2 / (s * 1000.0)))
        sky_builds = 0
        real_ckdtree = dp.cKDTree

        def counting_tree(data, *args, **kwargs):
            nonlocal sky_builds
            if np.asarray(data).ndim == 2 and np.asarray(data).shape[1] == 3:
                sky_builds += 1
            return real_ckdtree(data, *args, **kwargs)

        with patch.object(dp, "cKDTree", side_effect=counting_tree):
            res = dp.compute_r_chance(S, n_real=5, seed=7)
        self.assertEqual(sky_builds, 1)
        # Standalone calls without prebuilt u/tree match
        np.testing.assert_array_equal(dp.local_density_per_deg2(S), dp.local_density_per_deg2(S, u=dp.unit_vectors(S["ra"], S["dec"]), tree=real_ckdtree(dp.unit_vectors(S["ra"], S["dec"]))))
        ci, cj, cth = dp.candidate_pairs(S, S["ra"], S["dec"], shifted=False)
        np.testing.assert_array_equal(ci, res["i"])
        np.testing.assert_array_equal(cj, res["j"])
        np.testing.assert_allclose(cth, res["theta_as"], rtol=0.0, atol=0.0)

    def test_dr4_pairs_hardens_error_columns_and_pole_shift(self) -> None:
        """load_stars drops invalid/non-finite astrometry & bounds; compute_r_chance clamps near-pole RA shift."""
        from unittest.mock import patch
        import dr4_pairs as dp
        with tempfile.TemporaryDirectory() as td:
            stars = Path(td) / "stars.csv"
            # Columns: source_id,ra,dec,b,parallax,parallax_error,pmra,pmra_error,pmdec,pmdec_error,
            #          phot_g_mean_mag,bp_rp,ruwe,radial_velocity,radial_velocity_error,ag_gspphot,ipd_frac_multi_peak,non_single_star
            rows = [
                "1,10,20,60,10.0,0.05,1.0,0.02,1.0,0.02,10,1.5,1.0,,,0,0,0",      # valid
                "2,10,20,60,10.0,0.0,1.0,0.02,1.0,0.02,10,1.5,1.0,,,0,0,0",       # zero parallax_error
                "3,10,20,60,10.0,-0.01,1.0,0.02,1.0,0.02,10,1.5,1.0,,,0,0,0",     # negative parallax_error
                "4,10,20,60,10.0,0.05,1.0,,1.0,0.02,10,1.5,1.0,,,0,0,0",          # NaN pmra_error
                "5,10,20,60,10.0,0.05,1.0,0.02,1.0,-0.02,10,1.5,1.0,,,0,0,0",     # negative pmdec_error
                "6,10,20,60,inf,0.05,1.0,0.02,1.0,0.02,10,1.5,1.0,,,0,0,0",       # inf parallax
                "7,10,20,60,10.0,0.05,1.0,0.02,1.0,0.02,-inf,1.5,1.0,,,0,0,0",    # -inf phot_g_mean_mag
                "8,10,20,inf,10.0,0.05,1.0,0.02,1.0,0.02,10,1.5,1.0,,,0,0,0",     # inf b
                "9,10,20,60,10.0,0.05,1.0,0.02,1.0,0.02,10,1.5,0.0,,,0,0,0",      # non-positive ruwe
                "10,10,95,60,10.0,0.05,1.0,0.02,1.0,0.02,10,1.5,1.0,,,0,0,0",     # |dec| > 90
            ]
            stars.write_text(",".join(dp.STAR_COLS) + "\n" + "\n".join(rows) + "\n")
            loaded = dp.load_stars(stars)
            np.testing.assert_array_equal(loaded["source_id"], np.array([1], dtype=np.int64))

        S = self._synthetic_stars(19, 12000, 30, (0.3, 3.0), lambda s: 0.7 * 29.78 * np.sqrt(1.2 / (s * 1000.0)))
        S["ra"][-2:] = [12.345, 234.567]
        S["dec"][-2:] = [90.0, -90.0]
        expected_pole_ra = (S["ra"][-2:] + 0.5 / 1e-4) % 360.0
        shifted_seen = 0
        with patch.object(dp, "candidate_pairs", wraps=dp.candidate_pairs) as spy:
            res = dp.compute_r_chance(S, n_real=3, seed=9)
            for call in spy.call_args_list:
                if call.kwargs.get("shifted"):
                    shifted_seen += 1
                    np.testing.assert_allclose(call.args[1][-2:], expected_pole_ra, rtol=0.0, atol=1e-10)
        self.assertEqual(shifted_seen, 3)
        self.assertTrue(np.all(np.isfinite(res["R"])))
        self.assertTrue(np.all(np.isfinite(res["R_elbadry7d"])))

    def test_dr4_pairs_velocity_cut_is_symmetric_in_row_order(self) -> None:
        """candidate_pairs uses mean-parallax distance for v_ok, so the 5 km/s cut is independent of row order."""
        import dr4_pairs as dp
        # Two stars with d_1 = 99.01 pc (plx = 10.1), d_2 = 101.01 pc (plx = 9.9), d_mean = 100.0 pc.
        # Both pass d_ok (|d1 - d2| = 2.0 pc < 3 * sqrt(0.98^2 + 1.02^2 + 0.04) = 4.29 pc).
        def make_pair(v_at_dmean: float) -> dict[str, np.ndarray]:
            dmu = v_at_dmean / (dp.KAPPA * 100.0)
            return {
                "source_id": np.array([1, 2], dtype=np.int64),
                "ra": np.array([10.0, 10.01]),
                "dec": np.array([20.0, 20.0]),
                "b": np.array([60.0, 60.0]),
                "parallax": np.array([10.1, 9.9]),
                "parallax_error": np.array([0.1, 0.1]),
                "pmra": np.array([0.0, dmu]),
                "pmra_error": np.array([0.02, 0.02]),
                "pmdec": np.array([0.0, 0.0]),
                "pmdec_error": np.array([0.02, 0.02]),
                "phot_g_mean_mag": np.array([10.0, 11.0]),
                "bp_rp": np.array([1.5, 1.5]),
                "ruwe": np.array([1.0, 1.0]),
                "radial_velocity": np.array([np.nan, np.nan]),
                "radial_velocity_error": np.array([np.nan, np.nan]),
                "ag_gspphot": np.array([0.0, 0.0]),
                "ipd_frac_multi_peak": np.array([0.0, 0.0]),
                "non_single_star": np.array([0.0, 0.0]),
            }

        # Case 1: v(d_mean) = 4.98 < 5.0, while v(d_1) = 4.93 < 5.0 < v(d_2) = 5.03 -> kept in both orders
        S_keep = make_pair(4.98)
        S_keep_rev = {k: v[::-1].copy() for k, v in S_keep.items()}
        self.assertEqual(len(dp.candidate_pairs(S_keep, S_keep["ra"], S_keep["dec"], shifted=False)[0]), 1)
        self.assertEqual(len(dp.candidate_pairs(S_keep_rev, S_keep_rev["ra"], S_keep_rev["dec"], shifted=False)[0]), 1)

        # Case 2: v(d_mean) = 5.02 > 5.0, while v(d_1) = 4.97 < 5.0 < v(d_2) = 5.07 -> rejected in both orders
        S_drop = make_pair(5.02)
        S_drop_rev = {k: v[::-1].copy() for k, v in S_drop.items()}
        self.assertEqual(len(dp.candidate_pairs(S_drop, S_drop["ra"], S_drop["dec"], shifted=False)[0]), 0)
        self.assertEqual(len(dp.candidate_pairs(S_drop_rev, S_drop_rev["ra"], S_drop_rev["dec"], shifted=False)[0]), 0)

    def test_elbadry_ceiling_matches_eqs_3_5_7(self) -> None:
        """Template ceiling = El-Badry+21 Eq. 7 orbit term + 2 sigma, with Eq. 5's error projected on the observed dv."""
        s = np.array([4.0, 4.0, 25.0])
        vx = np.array([0.3, 0.0, 0.2])
        vy = np.array([0.4, 0.5, 0.0])
        sx = np.array([0.01, 0.01, 0.05])
        sy = np.array([0.03, 0.03, 0.02])
        got = wb.elbadry_vp_ceiling(s, vx, vy, sx, sy)
        sig_proj = np.sqrt((sx * vx) ** 2 + (sy * vy) ** 2) / np.hypot(vx, vy)
        np.testing.assert_allclose(got, 2.1 / np.sqrt(s) + 2.0 * sig_proj, rtol=1e-12)
        self.assertAlmostEqual(float(got[1]), 1.05 + 2.0 * 0.03, places=12)   # dv along Dec -> Dec error only
        self.assertAlmostEqual(float(got[2]), 2.1 / 5.0 + 2.0 * 0.05, places=12)  # dv along RA -> RA error only

    def test_dr4_runs_default_to_separate_output_dir_and_release_label(self) -> None:
        """A --dr4-csv run must not overwrite the DR3 baseline in results/, and must label itself DR4."""
        self.assertEqual(wb.resolve_out_dir(None, None), wb.OUT_DIR)
        self.assertEqual(wb.resolve_out_dir(Path("x.csv"), None), wb.DR4_OUT_DIR)
        self.assertNotEqual(wb.DR4_OUT_DIR, wb.OUT_DIR)
        self.assertEqual(wb.resolve_out_dir(Path("x.csv"), Path("/tmp/a8")), Path("/tmp/a8"))
        self.assertEqual(wb.release_label({"inputs": {"release": "Gaia DR4"}}), "Gaia DR4")
        self.assertEqual(wb.release_label({}), "Gaia DR3")

    def test_writers_use_release_label_not_hardcoded_dr3(self) -> None:
        """Summary and figure writers must name the loaded release (catches hard-coded 'Gaia DR3' text)."""
        res_path = HERE / "results" / "results.json"
        if not res_path.exists():
            self.skipTest("results/results.json not generated yet")
        import json
        res = json.loads(res_path.read_text())
        res["inputs"]["release"] = "Gaia DR4"
        res["inputs"]["source"] = {"filename": "dr4.csv", "sha256": "0" * 64, "n_rows": 1}
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            wb.write_fig1_gamma_vs_gn(res, res["inputs"]["constants"]["a_Q_a1b_sparc_ms2"], tdp / "f1.svg")
            wb.write_fig2_vtilde_hist(res, tdp / "f2.svg")
            texts = [(tdp / "f1.svg").read_text(), (tdp / "f2.svg").read_text(), wb.build_summary_markdown(res)]
        for txt in texts:
            self.assertIn("Gaia DR4", txt)
            self.assertNotIn("Gaia DR3", txt)

    def test_dr4_forensics_skip_csv_eccentricity_and_native_forecast_needs_f_multi(self) -> None:
        """Without per-pair e, forensics report None (not a silent Hwang fallback); native mode needs f_multi."""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "dr4.csv"
            write_synthetic_dr4_csv(p)
            cat = wb.load_catalog(p, is_dr4=True)
        self.assertGreater(int(cat["cuts"]["chae_vp50_norv"].sum()), 300)
        rows = wb.run_chae_methodology_forensics(cat, seed=3)
        self.assertGreater(len(rows), 0)
        for r in rows:
            self.assertFalse(r["csv_e_available"])
            self.assertIsNone(r["f_multi_csv_e"])
            self.assertIsNone(r["gamma_E1_csv_e_persp"])
            self.assertIsNone(r["gamma_E1_csv_e_raw_nopersp"])
            self.assertTrue(math.isfinite(r["gamma_E2_hwang_persp"]))
        with self.assertRaises(ValueError):
            wb.run_dr4_injection_forecast(cat, None, seed=1, native_f_multi=None)

    def test_forensics_empty_cut_and_streaming_sha256(self) -> None:
        """run_chae_methodology_forensics returns [] on an empty cut; sha256_file matches hashlib.sha256."""
        import hashlib
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "dr4.csv"
            write_synthetic_dr4_csv(p, n=40)
            self.assertEqual(wb.sha256_file(p), hashlib.sha256(p.read_bytes()).hexdigest())
            cat = wb.load_catalog(p, is_dr4=True)
        cat["cuts"]["chae_vp50_norv"] = np.zeros_like(cat["cuts"]["chae_vp50_norv"], dtype=bool)
        self.assertEqual(wb.run_chae_methodology_forensics(cat, seed=3), [])

    def test_seed_spread_structure_on_small_catalogue(self) -> None:
        """run_seed_spread returns per-seed spreads for the test zone, g_N zones and injection-recovery."""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "dr4.csv"
            write_synthetic_dr4_csv(p)
            cat = wb.load_catalog(p, is_dr4=True)
        sp = wb.run_seed_spread(cat, None, None, f_cal=0.2, n_seeds=2)
        self.assertEqual(sp["n_seeds"], 2)
        self.assertEqual(len(set(sp["seeds"])), 2)
        c8 = sp["test_zone_2_30kau"]["dnll_vs_newton_fixed_f"]["qi_c8_hybrid_efe"]
        self.assertTrue(c8["min"] <= c8["mean"] <= c8["max"] and c8["sd"] >= 0.0 and c8["n_seeds"] == 2)
        self.assertGreater(len(sp["dnll_by_zone"]), 0)
        for d in sp["dr4_injection_recovery"].values():
            self.assertTrue(0 <= d["E3_identified_of_seeds"] <= 2)
            self.assertEqual(d["E2w"]["n_seeds"], 2)
        self.assertEqual(wb._spread([1.0, 3.0]), {"mean": 2.0, "sd": 1.414, "min": 1.0, "max": 3.0, "n_seeds": 2})

    def test_writers_handle_dr4_native_mode_and_missing_csv_e(self) -> None:
        """Summary and figures render n/a CSV-e columns, native §8 / Fig. 3b wording and DR4 selection labels."""
        res_path = HERE / "results" / "results.json"
        if not res_path.exists():
            self.skipTest("results/results.json not generated yet")
        import json
        res = json.loads(res_path.read_text())
        res["inputs"]["release"] = "Gaia DR4"
        for r in res["chae_methodology_forensics"]:
            r.update(csv_e_available=False, f_multi_csv_e=None, gamma_E1_csv_e_persp=None, gamma_E1_csv_e_raw_nopersp=None)
        res["dr4_forecast"]["mode"] = "native_dr4_injection_recovery"
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            wb.write_fig1_gamma_vs_gn(res, res["inputs"]["constants"]["a_Q_a1b_sparc_ms2"], tdp / "f1.svg")
            wb.write_fig2_vtilde_hist(res, tdp / "f2.svg")
            wb.write_fig3_ml19_and_dr4(res, tdp / "f3.svg")
            f1, f2, f3 = ((tdp / f).read_text() for f in ("f1.svg", "f2.svg", "f3.svg"))
            for f in (f1, f2, f3):
                ET.fromstring(f)
        md = wb.build_summary_markdown(res)
        self.assertNotIn("<polygon", f1)            # no Chae CSV-e diamonds
        self.assertNotIn("CSV-e", f1)
        self.assertIn("flat 5 km/s", f2)
        self.assertIn("Injection–recovery on the loaded Gaia DR4 sample", f3)
        self.assertNotIn("forecast", f3.split("</style>")[1])
        self.assertIn("n/a (this catalogue has no per-pair", md)
        self.assertIn("## 8. Injection–Recovery on the Loaded Gaia DR4 Sample", md)
        self.assertIn("Upstream flat 5 km/s survival", md)
        self.assertNotIn("El-Badry survival", md)

    def test_dr3_self_built_pairs_mode(self) -> None:
        """--release dr3: DR3 query and output dir, DR3 baseline for self-built pairs, flat-ceiling labels."""
        q3 = wb.single_star_adql("dr3")
        self.assertIn("FROM gaiadr3.gaia_source", q3)
        self.assertNotIn("UNVERIFIED", q3)
        self.assertEqual(wb.single_star_adql("dr4"), wb.DR4_SINGLE_STAR_ADQL)
        with self.assertRaises(ValueError):
            wb.single_star_adql("dr5")
        self.assertEqual(wb.resolve_out_dir(Path("x.csv"), None, "dr3"), wb.DR3_FLAT_OUT_DIR)
        self.assertNotEqual(wb.DR3_FLAT_OUT_DIR, wb.OUT_DIR)
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "pairs.csv"
            write_synthetic_dr4_csv(p, n=50)
            self.assertAlmostEqual(float(wb.load_catalog(p, is_dr4=True, release="dr3")["baseline_yr"]), wb.BASELINE_YR_DR3)
            self.assertAlmostEqual(float(wb.load_catalog(p, is_dr4=True)["baseline_yr"]), wb.BASELINE_YR_DR4)
        res = {"inputs": {"release": "Gaia DR3 (self-built pairs, flat 5 km/s ceiling)", "flat_ceiling": True}}
        self.assertEqual(wb.selection_label(res), "flat 5 km/s")
        self.assertEqual(wb.selection_label({"inputs": {"release": "Gaia DR3"}}), "El-Badry")

    def test_generated_svgs_are_well_formed_xml(self) -> None:
        """Verify all SVG figures in results/ parse cleanly as strict XML."""
        for svg_name in (
            "fig-1-gamma-vs-acceleration.svg",
            "fig-2-low-gn-vtilde-distributions.svg",
            "fig-3-ml19-and-dr4-forecast.svg",
        ):
            svg_path = HERE / "results" / svg_name
            if svg_path.exists():
                self.assertNotIn("var(--", svg_path.read_text())
                root = ET.parse(svg_path).getroot()
                self.assertTrue(root.tag.endswith("svg"))


if __name__ == "__main__":
    unittest.main()
