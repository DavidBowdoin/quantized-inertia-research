#!/usr/bin/env python3
"""Unit and synthetic injection-recovery tests for A8 (wide_binaries_qi.py)."""
from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import wide_binaries_qi as wb  # noqa: E402


class TestWideBinariesQI(unittest.TestCase):
    def test_ml19_exact_equations_and_limits(self) -> None:
        """Reproduce McCulloch & Lucio (2019) Eqs. 5, 9, 13 numbers and asymptotic limits."""
        # Asymptotic flat speed for M = 10^30 kg, Theta = 8.8e26 m: (8 G M c^2 / Theta)^(1/4) = 0.4833 km/s
        v_asym = wb.ml19_qi_dv(1.0e22, m_star_kg=1.0e30, theta_m=8.8e26) * 1e-3
        expected = (8.0 * wb.G_SI * 1.0e30 * wb.C_LIGHT ** 2 / 8.8e26) ** 0.25 * 1e-3
        self.assertAlmostEqual(v_asym, expected, places=5)
        self.assertAlmostEqual(v_asym, 0.483, places=3)

        # At d = 20 kAU (~0.097 pc), ML19 p. 5 notes ~0.2 km/s Newton and ~0.3 km/s MOND
        d20 = 20000.0 * wb.AU_M
        vn = wb.ml19_newton_dv(d20, 1.0e30) * 1e-3
        vm = wb.ml19_mond_efe_dv(d20, 1.0e30) * 1e-3
        vq = wb.ml19_qi_dv(d20, 1.0e30) * 1e-3
        self.assertAlmostEqual(vn, 0.211, places=2)
        self.assertTrue(0.28 < vm < 0.33)
        self.assertTrue(vq > 0.50)

        # Large-d limit of ML19 Eq. 9 MOND+EFE: dv_MOND / dv_N -> sqrt(1 + a0 / ag) = sqrt(2.2)
        d_far = 1.0e20
        ratio = wb.ml19_mond_efe_dv(d_far, 1.0e30, a0=1.2e-10, ag=1.0e-10) / wb.ml19_newton_dv(d_far, 1.0e30)
        self.assertAlmostEqual(ratio, math.sqrt(2.2), places=6)

    def test_perstar_bridges_ml19_and_proxima2024(self) -> None:
        """Verify per-star rule matches ML19 Eq. 13 when M1=M2 and Proxima (2024) Eq. 6 when M2<<M1."""
        # Equal-mass case: M1 = M2 = M -> gamma_perstar == gamma_ml19_equal == (dv_QI / dv_N)^2
        m_msun = 1.0e30 / wb.M_SUN
        d_arr = np.geomspace(1e2 * wb.AU_M, 1e6 * wb.AU_M, 30)
        m1 = np.full_like(d_arr, m_msun)
        g_per = wb.gamma_boost("qi_ml19_perstar", d_arr, m1, m1)
        g_eq = wb.gamma_boost("qi_ml19_equal", d_arr, m1, m1)
        g_ml19 = (wb.ml19_qi_dv(d_arr, 1.0e30) / wb.ml19_newton_dv(d_arr, 1.0e30)) ** 2
        np.testing.assert_allclose(g_per, g_eq, rtol=1e-12)
        np.testing.assert_allclose(g_per, g_ml19, rtol=1e-12)

        # Test-particle limit M2 << M1: per-star reflex scales as sqrt(M2/M1) in deep QI (~7e-5 for M2/M1 = 5e-9),
        # converging to relative-coordinate rule as M2/M1 -> 0, and Proxima (2024) gives 0.344 / 0.483 km/s
        m_big = np.full_like(d_arr, 2.00)
        m_tiny = np.full_like(d_arr, 1e-12)
        g_tp = wb.gamma_boost("qi_ml19_perstar", d_arr, m_big, m_tiny)
        g_rel = wb.gamma_boost("qi_rel_simple", d_arr, m_big, m_tiny)
        np.testing.assert_allclose(g_tp, g_rel, rtol=2e-6)

        prox = wb.proxima_predictions(m_ab_msun=2.00, r_au=15000.0, theta_m=8.8e26)
        self.assertAlmostEqual(prox["v_newton_circ_kms"], 0.344, places=3)
        self.assertAlmostEqual(prox["v_qi_deep_eq6_kms"], 0.483, places=3)

    def test_spherical_perspective_exact_zero_for_comoving_pair(self) -> None:
        """Two stars with identical 3D velocity at common distance yield zero intrinsic proper-motion diff."""
        # Test including high declination (72 deg) and RA wrap-around (359.7 -> 0.3 deg)!
        ra1 = np.array([359.7, 120.0])
        dec1 = np.array([72.0, -55.0])
        ra2 = np.array([0.3, 121.2])
        dec2 = np.array([72.4, -54.5])
        dm = np.array([25.0, 40.0])
        # True common 3D space velocity vector V = (Vx, Vy, Vz) in ICRS (km/s)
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

        vr1, mua1, mud1 = project_star(ra1, dec1)
        vr2, mua2, mud2 = project_star(ra2, dec2)
        raw_dmu = np.hypot(mua1 - mua2, mud1 - mud2)
        self.assertTrue(np.all(raw_dmu > 0.5))
        # Exact systemic radial speed along bisector rm = (r1 + r2) / |r1 + r2|
        r1 = np.stack([np.cos(np.deg2rad(dec1)) * np.cos(np.deg2rad(ra1)), np.cos(np.deg2rad(dec1)) * np.sin(np.deg2rad(ra1)), np.sin(np.deg2rad(dec1))], axis=-1)
        r2 = np.stack([np.cos(np.deg2rad(dec2)) * np.cos(np.deg2rad(ra2)), np.cos(np.deg2rad(dec2)) * np.sin(np.deg2rad(ra2)), np.sin(np.deg2rad(dec2))], axis=-1)
        rm = (r1 + r2) / np.linalg.norm(r1 + r2, axis=-1, keepdims=True)
        vr_bisect = np.sum(V * rm, axis=-1)
        dmua_c, dmud_c = wb.spherical_perspective_correction(
            ra1, dec1, ra2, dec2, mua1, mud1, mua2, mud2, dm, vr_bisect
        )
        np.testing.assert_allclose(np.hypot(dmua_c, dmud_c), 0.0, atol=1e-11)

    def test_kepler_projection_and_synthetic_recovery(self) -> None:
        """Verify 3D Keplerian projection moments and E2/E2w recovery of Newton, MOND+EFE, and QI."""
        rng = np.random.default_rng(12345)
        # Circular (e -> 0): <s/a> = pi/4 = 0.7854, and <(vp/va)^2> = <(vt^2) / (s/a)> = 2/3
        e_zero = np.full(60000, 0.0005)
        s_over_a, _, vt_circ = wb.kepler_3d_projection(rng, e_zero)
        self.assertAlmostEqual(float(np.mean(s_over_a)), math.pi / 4.0, places=2)
        self.assertAlmostEqual(float(np.mean((vt_circ ** 2) / s_over_a)), 2.0 / 3.0, places=2)
        self.assertTrue(float(np.max(vt_circ)) <= 1.001)

        # Synthetic low-g_N catalog (s ~ 12 kau, g_N ~ 6e-11 m/s^2)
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
            "sig_mua": sig_mu, "sig_mud": sig_mu,
            "sig_vp_iso": wb.KAPPA * dm * sig_mu,
        }
        idx = np.arange(n)
        ens_n = wb.simulate_ensemble(C_syn, idx, rng, model="newton", n_rep=5)
        vt_n = wb.mix_samples(ens_n, 0.15, rng)
        rec_n = wb.estimate_gamma_from_template(vt_n, ens_n, 0.15, C_syn, idx, rng, trunc=2.2, n_boot=40)
        self.assertAlmostEqual(rec_n["gamma"], 1.0, delta=0.06)

        ens_q = wb.simulate_ensemble(C_syn, idx, rng, model="qi_ml19_perstar", n_rep=5)
        vt_q = wb.mix_samples(ens_q, 0.15, rng)
        rec_q = wb.estimate_gamma_from_template(vt_q, ens_n, 0.15, C_syn, idx, rng, trunc=2.2, n_boot=40)
        # At 12 kau (g_N ~ 4.1e-11 m/s^2), QI ML19 predicts gamma ~ 3.7 >> MOND+EFE (1.38) >> Newton (1.0)
        self.assertGreater(rec_q["gamma"], 2.5)

    def test_per_pair_eccentricity_preserved_under_separation_prior(self) -> None:
        """Verify beta_a=1.6 rejection sampling keeps each pair's own separation-dependent eccentricity."""
        rng = np.random.default_rng(20261128)
        n_half = 40000
        # Concatenate close (0.3 kau) and wide (25 kau) pairs in a single pooled call!
        s_pooled = np.concatenate([np.full(n_half, 0.3), np.full(n_half, 25.0)])
        e_pooled = wb.draw_eccentricities(rng, s_pooled, "hwang_sep")
        _, _, vt_pooled = wb.kepler_3d_projection(rng, e_pooled, beta_a=1.6)
        med_close = float(np.median(vt_pooled[:n_half]))
        med_wide = float(np.median(vt_pooled[n_half:]))
        # Close pairs (0.3 kau, near-thermal) must have distinctly higher median vtilde (~0.539) than 25 kau (~0.518)
        self.assertAlmostEqual(med_close, 0.539, delta=0.006)
        self.assertAlmostEqual(med_wide, 0.518, delta=0.006)
        self.assertGreater(med_close - med_wide, 0.014)

    def test_dr4_mode_rejects_placeholder_all_zero_r_chance(self) -> None:
        """Verify --dr4-csv refuses raw exports whose R_chance placeholder is still all 0.0."""
        import tempfile

        hdr = (
            "source_id1,source_id2,R_chance,s_kau,d1_pc,d1_err_pc,d2_pc,d2_err_pc,"
            "abs_g1,abs_g2,pmra1,pmra1_error,pmdec1,pmdec1_error,pmra2,pmra2_error,"
            "pmdec2,pmdec2_error,radial_velocity1,radial_velocity1_error,"
            "radial_velocity2,radial_velocity2_error,ruwe1,ruwe2,bp_rp1,bp_rp2,"
            "ra1,dec1,ra2,dec2,ipd_frac_multi_peak1,ipd_frac_multi_peak2,"
            "non_single_star1,non_single_star2\n"
        )
        row_zero = (
            "1,2,0.0,5.0,100.0,0.2,100.0,0.2,8.0,9.0,10.0,0.02,-10.0,0.02,"
            "10.05,0.02,-10.02,0.02,15.0,0.5,-20000.0,99.0,1.02,1.03,1.8,2.1,"
            "180.0,30.0,180.01,30.0,0,0,0,0\n"
        )
        row_valid = row_zero.replace("1,2,0.0,", "1,2,0.0012,")
        with tempfile.TemporaryDirectory() as td:
            p_zero = Path(td) / "dr4_zero.csv"
            p_zero.write_text(hdr + row_zero)
            with self.assertRaises(ValueError):
                wb.load_catalog(p_zero, is_dr4=True)

            p_ok = Path(td) / "dr4_ok.csv"
            p_ok.write_text(hdr + row_valid)
            cat = wb.load_catalog(p_ok, is_dr4=True)
            self.assertEqual(int(cat["is_dr4"][0]), 1)


if __name__ == "__main__":
    unittest.main()
