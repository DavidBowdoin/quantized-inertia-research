#!/usr/bin/env python3
"""Unit tests for A15 (bound_criterion_qi.py)."""
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bound_criterion_qi as bc  # noqa: E402


class TestBoundCriterionQI(unittest.TestCase):
    def test_high_gn_asymptotics_no_float_underflow(self):
        """Verify high-g_N expansions avoid float64 cancellation up to Earth/Moon g_N ~ 1e-2 m/s^2:
          - C1 (Eq. 8): Delta a_r -> 0.5 * a_Q
          - C2 (Additive): Delta a_r -> a_Q
          - C5 (Smooth n=2): Delta a_r -> 0.25 * a_Q^2 / g_N
        """
        g_earth = bc.GM_SUN / (bc.AU_M**2)
        d_c1 = float(bc.evaluate_candidate_delta("C1_qi_eq8_local", g_earth))
        d_c2 = float(bc.evaluate_candidate_delta("C2_qi_add_local", g_earth))
        d_c5 = float(bc.evaluate_candidate_delta("C5_smooth_n2_gate", g_earth))

        self.assertAlmostEqual(d_c1 / (0.5 * bc.A_Q_2017), 1.0, delta=1e-6)
        self.assertAlmostEqual(d_c2 / bc.A_Q_2017, 1.0, delta=1e-9)
        self.assertAlmostEqual(d_c5 / (0.25 * bc.A_Q_2017**2 / g_earth), 1.0, delta=1e-5)

    def test_gauss_precession_matches_iorio_2011_eq30(self):
        """For a constant inward acceleration Delta a_r = A_const (Candidate C2), Gauss's
        secular perihelion rate must equal -sqrt(1 - e^2) * A_const / (n * a) (retrograde,
        matching Iorio 2011 Eq. 30 in magnitude to < 0.05%).
        """
        a_au, ecc = 9.537070, 0.054151  # Saturn
        a_m = a_au * bc.AU_M
        n_mean = math.sqrt(bc.GM_SUN / (a_m**3))
        exact_rad_s = -math.sqrt(1.0 - ecc**2) * bc.A_Q_2017 / (n_mean * a_m)
        exact_arcsec_cy = exact_rad_s * bc.JULIAN_CENTURY_S / bc.ARCSEC_RAD

        num_arcsec_cy = bc.gauss_secular_precession_arcsec_cy(a_au, ecc, "C2_qi_add_local")
        self.assertLess(num_arcsec_cy, 0.0)
        self.assertAlmostEqual(num_arcsec_cy / exact_arcsec_cy, 1.0, delta=5e-4)

    def test_proxima_mcculloch_2024_circular_and_apastron_ecc(self):
        """Verify McCulloch (2024)'s circular Proxima speed (~0.483 km/s) sits at +4.28 sigma
        above Kervella et al. (2017)'s 0.273 +/- 0.049 km/s, while Newtonian self-consistent
        apastron eccentricity for 0.273 km/s at 12.947 kau reproduces Kervella's e ~ 0.50.
        """
        prox = bc.evaluate_proxima_centauri()
        obs = prox["kervella_2017_observed"]
        self.assertAlmostEqual(obs["mcculloch_2024_deep_eq6_15kau_kms"], 0.4825, delta=1e-3)
        self.assertAlmostEqual(obs["z_mcculloch_2024_circ_vs_kervella"], 4.28, delta=0.03)
        e_newt = prox["candidates"]["C3_unbound_only"]["self_consistent_apastron_ecc_for_0p273kms"]
        self.assertAlmostEqual(e_newt, 0.498, delta=0.015)

    def test_pearson_2023_jumbos_reproduce_mcculloch_2025(self):
        """Verify exact extraction of 42 JuMBOs from Pearson & McCaughrean (2023), reproducing
        McCulloch (2025)'s JuMBO 1 & 10 below a_Q (including +50% bars) and ~66.0 m/s peak boost.
        """
        jumbos, _ = bc.load_pearson_2023_jumbos()
        self.assertEqual(len(jumbos), 42)
        jsum = bc.evaluate_jumbos_summary(jumbos)
        self.assertEqual(jsum["names_below_aQ_even_with_plus50pct_bar"], ["JuMBO 1", "JuMBO 10"])
        self.assertAlmostEqual(jsum["jumbo1_mc25_eq9_boost_ms"], 66.002, delta=0.02)
        self.assertGreater(jsum["onc_g_ext_model_over_aQ_min_med_max"][0], 1.0)

    def test_prescriptions_symmetry_properties(self):
        """Verify symmetric mutual acceleration conserves momentum exactly (a_com = 0), whereas
        the editorial per-body extension yields non-zero CoM drift; verify component floor breaks
        rotational invariance and dropping |a| breaks reflection invariance.
        """
        audit = bc.audit_acceleration_prescriptions()
        pw = audit["pairwise_interaction_2019_2024_2026"]
        self.assertAlmostEqual(pw["symmetric_mutual_accel_a_com_ms2"], 0.0, places=24)
        self.assertGreater(pw["editorial_asymmetric_single_orbit_apsidal_dv_ms"], 50.0)
        self.assertGreater(audit["per_component_floor_2026"]["spurious_transverse_accel_over_aQ"], 0.1)
        self.assertNotEqual(
            audit["signed_no_modulus_2026"]["mi_over_m_at_plus_10aQ"],
            audit["signed_no_modulus_2026"]["mi_over_m_at_minus_10aQ"],
        )

    def test_no_candidate_passes_all_four_hard_constraints(self):
        """Verify 0 of the 9 candidates pass or remain non-excluded across all 4 hard constraints
        (E1, E2, E3, E4), C8 straddles the 2 sigma marginal/fail boundary on E3 (gamma = 1.19 vs A8
        [-10.5, -10.0) E2 = 1.068: z = 1.73 on E2, 2.66 on E2w) and fails E4 (Outer GCs), while C3 passes 3/4 by sacrificing SPARC.
        """
        res = bc.run_all(write_outputs=False)
        mat = {r["id"]: r for r in res["unification_matrix"]}
        self.assertTrue(all(r["hard_constraints_passed_of_4"] < 4 for r in mat.values()))
        self.assertTrue(all(r["non_excluded_of_4"] < 4 for r in mat.values()))
        self.assertEqual(mat["C3_unbound_only"]["hard_constraints_passed_of_4"], 3)
        self.assertEqual(mat["C3_unbound_only"]["E2_sparc_galaxies"], "FAIL")
        self.assertEqual(mat["C8_hybrid_n2_efe"]["hard_constraints_passed_of_4"], 2)
        self.assertEqual(mat["C8_hybrid_n2_efe"]["non_excluded_of_4"], 3)
        self.assertEqual(mat["C8_hybrid_n2_efe"]["E3_gaia_wide_binaries"], "MARGINAL")
        self.assertTrue(1.0 < mat["C8_hybrid_n2_efe"]["metrics"]["wb_z_vs_a8_e2"] <= 2.0)
        self.assertEqual(mat["C8_hybrid_n2_efe"]["E4_outer_globular_clusters"], "FAIL")
        self.assertAlmostEqual(mat["C1_qi_eq8_local"]["metrics"]["pal14_sigma_kms"] / 2.004, 1.0, delta=0.025)

        fig3 = Path(__file__).resolve().parent / "results" / "fig-3-unification-truth-matrix.svg"
        if fig3.exists():
            txt = fig3.read_text(encoding="utf-8")
            self.assertIn(f'{mat["C8_hybrid_n2_efe"]["metrics"]["wb_z_vs_a8_e2"]:.2f} sigma', txt)


if __name__ == "__main__":
    unittest.main()
