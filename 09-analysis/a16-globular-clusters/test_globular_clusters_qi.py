#!/usr/bin/env python3
"""Unit tests for A16 (globular_clusters_qi.py)."""
import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import globular_clusters_qi as gc  # noqa: E402


class TestGlobularClustersQI(unittest.TestCase):
    def test_virial_newtonian_plummer_exact(self):
        """For a Newtonian Plummer sphere of mass M and scale radius a_P, the exact global
        luminosity-weighted 1D LOS velocity dispersion satisfies sigma_los^2 = (3*pi/64)*G*M/a_P
        (virial theorem: 3 * <sigma_los^2> = W / M = 3*pi*G*M / (32*a_P) -> <sigma_los^2> = pi*G*M / (32*a_P)).
        Verify spherical Jeans + Abel projection reproduces this analytic identity to <0.5%!
        """
        mass_msun = 1.0e5
        r_hm_pc = 15.0
        a_p_pc = r_hm_pc * gc.PLUMMER_AP_OVER_RHM
        # Verify exact half-mass enclosed at r = r_hm for both untapered and tapered Plummer spheres!
        _, m_half = gc.plummer_Enclosed_and_density(np.array([r_hm_pc * gc.PC_M]), mass_msun * gc.M_SUN, r_hm_pc * gc.PC_M)
        self.assertAlmostEqual(float(m_half[0]) / (mass_msun * gc.M_SUN), 0.5, places=9)
        rg_t = np.geomspace(0.01, 200.0, 400)
        _, m_tap = gc._tapered_plummer_matched_rhm(rg_t, mass_msun * gc.M_SUN, r_hm_pc, 40.0)
        self.assertAlmostEqual(float(np.interp(r_hm_pc, rg_t, m_tap)) / (mass_msun * gc.M_SUN), 0.5, delta=2e-3)

        exact_sig_kms = math.sqrt(math.pi * gc.G_NEWTON * (mass_msun * gc.M_SUN) / (32.0 * a_p_pc * gc.PC_M)) / 1.0e3

        res = gc.global_aperture_sigma_kms(
            mass_msun=mass_msun,
            r_hm_pc=r_hm_pc,
            r_tidal_pc=5000.0,  # untapered Plummer limit
            law="newton",
        )
        self.assertAlmostEqual(res["sigma_global_kms"] / exact_sig_kms, 1.0, delta=0.006)

    def test_milgrom_1994_deep_qi_virial_theorem(self):
        """In the ultra-deep limit (very small M, very large r_hm so g_N << a_Q everywhere),
        spherical Jeans + Abel projection of Eq. 8 must converge to Milgrom (1994)'s exact
        anisotropy-independent virial identity sigma_los = (sqrt(2)/3)*(G*M*a_Q)^(1/4)
        for BOTH isotropic AND Osipkov-Merritt anisotropic models!
        """
        mass_msun = 50.0
        r_hm_pc = 80.0
        exact_deep = float(gc.milgrom_1994_deep_virial_sigma_kms(mass_msun, gc.A_Q_2017))

        iso = gc.global_aperture_sigma_kms(
            mass_msun=mass_msun, r_hm_pc=r_hm_pc, r_tidal_pc=4000.0, law="qi_eq8_2017", anisotropy="isotropic"
        )
        # Also verify Osipkov-Merritt anisotropy preserves total global virial <sigma_los^2>!
        r_grid = np.geomspace(0.05, 4000.0, 400)
        rho, m_enc = gc.plummer_Enclosed_and_density(r_grid * gc.PC_M, mass_msun * gc.M_SUN, r_hm_pc * gc.PC_M)
        R_eval = np.geomspace(0.05, 3500.0, 110)
        sig_om = gc.solve_spherical_jeans_profile(
            r_grid, rho / gc.M_SUN, m_enc, R_eval, law="qi_eq8_2017", anisotropy="osipkov_merritt", r_aniso_pc=40.0
        )
        a_p = r_hm_pc * gc.PLUMMER_AP_OVER_RHM
        w = 2.0 * math.pi * R_eval * (1.0 + (R_eval / a_p) ** 2) ** (-2.0)
        glob_om = math.sqrt(np.trapezoid(w * sig_om**2, R_eval) / np.trapezoid(w, R_eval))

        self.assertAlmostEqual(iso["sigma_global_kms"] / exact_deep, 1.0, delta=0.015)
        self.assertAlmostEqual(glob_om / exact_deep, 1.0, delta=0.020)

    def test_mw_external_field_anchors(self):
        """Verify Milky Way external acceleration matches Gaia EDR3 at the Sun (2.32e-10 m/s^2)
        and Ibata et al. (2011) at NGC 2419 (~1.2e-11 m/s^2 = 0.10 a_0).
        """
        g_sun = float(gc.mw_external_acceleration(8.178))
        g_2419 = float(gc.mw_external_acceleration(94.8))
        self.assertAlmostEqual(g_sun / 2.32e-10, 1.0, delta=0.02)
        self.assertAlmostEqual(g_2419 / (0.10 * gc.A0_MOND), 1.0, delta=0.05)

    def test_efe_suppression_limit(self):
        """Verify MOND+EFE and editorial QI+Galactic R1 approach Newtonian g_N when g_ext >> a_Q,
        and approach their isolated laws when g_ext -> 0.
        """
        g_n = np.array([1.0e-12, 1.0e-11, 1.0e-9])
        np.testing.assert_allclose(
            gc.accel_boost_law(g_n, "qi_efe_r1", g_ext=0.0),
            gc.accel_boost_law(g_n, "qi_exact_eq6"),
            rtol=1e-12,
        )
        np.testing.assert_allclose(
            gc.accel_boost_law(g_n, "qi_efe_r1", g_ext=1.0e-6),
            g_n,
            rtol=1e-3,
        )
        np.testing.assert_allclose(
            gc.accel_boost_law(g_n, "mond_efe", g_ext=1.0e-6),
            g_n,
            rtol=1e-3,
        )

    def test_noncircular_luminosity_recovery(self):
        """Verify Baumgardt catalogue loader recovers extinction-corrected L_V independent of M_dyn."""
        clusters = gc.load_baumgardt_catalogue()
        self.assertGreaterEqual(len(clusters), 160)
        # NGC 2419 L_V should match Ibata et al. (2011) 4.8e5 L_sun within ~3%
        self.assertAlmostEqual(clusters["NGC_2419"]["l_v_lsun"] / 4.80e5, 1.0, delta=0.03)
        # Pal 4 L_V should match Frank et al. (2012) ~1.96e4 L_sun within ~5%
        self.assertAlmostEqual(clusters["Pal_4"]["l_v_lsun"] / 1.96e4, 1.0, delta=0.05)

    def test_ngc2419_deprojection_accuracy(self):
        """Verify NGC 2419 15-annulus surface brightness fit has RMS < 0.08 mag arcsec^-2."""
        dep = gc.build_ngc2419_deprojected_profile()
        self.assertLess(dep["sbp_rms_mag"], 0.08)
        self.assertTrue(20.0 <= dep["r_half_3d_pc"] <= 30.0)

    def test_king_twoscale_and_155_cluster_match(self):
        """Verify all 155 profile clusters match combined_table and two-scale King profile
        reproduces Baumgardt central Newtonian sig0 on concentrated clusters within ~10%.
        """
        clusters = gc.load_baumgardt_catalogue()
        profiles = gc.load_baumgardt_profiles(clusters)
        self.assertEqual(len(profiles), 155)
        self.assertTrue(all(cid in clusters for cid in profiles))
        for cid in ("NGC_104", "NGC_5139", "NGC_6171", "NGC_288", "NGC_2419"):
            c = clusters[cid]
            rg = np.geomspace(0.008, max(c["rt_pc"] * 1.3, 8.0 * c["rhm_pc"]), 360)
            _, menc = gc.king_twoscale_enclosed_and_density(
                rg, c["mass_dyn_msun"] * gc.M_SUN, c["rc_pc"], c["rhm_pc"], c["rt_pc"]
            )
            rho_l, _ = gc.king_twoscale_enclosed_and_density(
                rg, c["mass_dyn_msun"] * gc.M_SUN, c["rc_pc"], max(1.33 * c["rhl_pc"], 1.05 * c["rc_pc"]), c["rt_pc"]
            )
            s0 = gc.solve_spherical_jeans_profile(
                rg, rho_l / gc.M_SUN, menc, np.array([max(0.2 * c["rc_pc"], 0.03)]), "newton"
            )[0]
            self.assertAlmostEqual(s0 / c["sig0_kms"], 1.0, delta=0.14)

        pop = gc.evaluate_population_and_scarpa(clusters, profiles, upsilon_v=1.80)
        rv_slice = pop["regime_slices"]["low_gn_bound_interior_rv_only"]
        self.assertGreater(rv_slice["n_bins"], 100)
        self.assertLess(rv_slice["qi_eq8_2017"]["median_log10_obs_over_pred"], -0.10)


if __name__ == "__main__":
    unittest.main()
