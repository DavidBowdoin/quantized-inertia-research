#!/usr/bin/env python3
"""Unit tests for A12 (09-analysis/a12-sparc-efe/efe_sparc.py)."""
import json
import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import efe_sparc as E


class TestEfeSparc(unittest.TestCase):
    def test_logarithmic_derivatives_match_finite_differences(self):
        us = np.logspace(-3.5, 2.5, 50)
        eps = 1e-6
        # MOND simple hat_nu (symmetric central difference in ln u)
        fd_mond = (np.log(E.nu_mond_simple(us * math.exp(eps))) - np.log(E.nu_mond_simple(us * math.exp(-eps)))) / (2.0 * eps)
        an_mond = E.hat_nu_mond_simple(us)
        np.testing.assert_allclose(an_mond, fd_mond, rtol=1e-9, atol=1e-9)
        # Deep-MOND expansion u -> 0 gives -1/2 + (1/4)*sqrt(u); Newtonian limit u -> inf gives 0
        self.assertAlmostEqual(float(E.hat_nu_mond_simple(1e-9)), -0.5 + 0.25 * math.sqrt(1e-9), places=10)
        self.assertAlmostEqual(float(E.hat_nu_mond_simple(1e9)), 0.0, places=6)

        # QI Eq. 8 hat_nu
        fd_qi = (np.log(E.nu_qi(us * math.exp(eps))) - np.log(E.nu_qi(us * math.exp(-eps)))) / (2.0 * eps)
        an_qi = E.hat_nu_qi(us)
        np.testing.assert_allclose(an_qi, fd_qi, rtol=1e-9, atol=1e-9)
        self.assertAlmostEqual(float(E.hat_nu_qi(1e-9)), -0.5, places=6)
        self.assertAlmostEqual(float(E.hat_nu_qi(1e9)), 0.0, places=6)

    def test_aqual_efe_asymptotic_limits(self):
        ys = np.logspace(-3.0, 2.0, 30)
        # eN = 0 recovers isolated MOND simple identically
        np.testing.assert_allclose(E.nu_aqual_efe(ys, 0.0), E.nu_mond_simple(ys), rtol=1e-13, atol=1e-13)
        np.testing.assert_allclose(E.nu_qi_efe_editorial(ys, 0.0), E.nu_qi(ys), rtol=1e-13, atol=1e-13)
        # Quasi-Newtonian deep-EFE limit y << eN << 1: nu_EFE -> nu_0(beta*eN) * (1 + (-1/2)/3) = (5/6) * nu_0(1.1 * eN)
        eN = 1e-3
        y_tiny = 1e-10
        expected = E.nu_mond_simple(1.1 * eN) * (1.0 + E.hat_nu_mond_simple(1.1 * eN) / 3.0)
        self.assertAlmostEqual(float(E.nu_aqual_efe(y_tiny, eN)), float(expected), places=11)
        # Stronger external field lowers nu_aqual_efe monotonically at fixed low y
        vals = [float(E.nu_aqual_efe(0.05, en)) for en in (0.0, 0.002, 0.005, 0.01, 0.02)]
        self.assertTrue(all(vals[i] > vals[i + 1] for i in range(len(vals) - 1)))

    def test_orthogonal_rar_projection_stationarity_and_sign(self):
        rng = np.random.default_rng(42)
        u = rng.uniform(-12.2, -8.5, size=40)
        for nu_fn, la in ((E.nu_qi, math.log10(E.AQ_LATE)), (E.nu_mond_simple, math.log10(E.A0_CANON))):
            f_on = u + np.log10(nu_fn(10.0 ** (u - la)))
            # Points on curve give x0 == u and delta_perp == 0
            x0_on, dp_on, _ = E.project_onto_rar(u, f_on, nu_fn, la)
            np.testing.assert_allclose(x0_on, u, atol=1e-9)
            np.testing.assert_allclose(dp_on, 0.0, atol=1e-9)

            # Perturbed points satisfy Euclidean distance identity and stationarity condition (x0 - u) + f'(x0)(f(x0) - v) = 0
            dv = rng.normal(0.0, 0.18, size=40)
            v = f_on + dv
            x0, dp, fp = E.project_onto_rar(u, v, nu_fn, la)
            fx0 = x0 + np.log10(nu_fn(10.0 ** (x0 - la)))
            stat = (x0 - u) + fp * (fx0 - v)
            np.testing.assert_allclose(stat, 0.0, atol=1e-8)
            dist = np.sqrt((u - x0) ** 2 + (v - fx0) ** 2)
            np.testing.assert_allclose(np.abs(dp), dist, atol=1e-9)
            # Point strictly above curve has positive delta_perp; strictly below has negative delta_perp
            _, dp_up, _ = E.project_onto_rar(-10.8, float(-10.8 + math.log10(float(nu_fn(10.0 ** (-10.8 - la)))) + 0.12), nu_fn, la)
            _, dp_dn, _ = E.project_onto_rar(-10.8, float(-10.8 + math.log10(float(nu_fn(10.0 ** (-10.8 - la)))) - 0.12), nu_fn, la)
            self.assertGreater(dp_up, 0.0)
            self.assertLess(dp_dn, 0.0)

    def test_chae_table_parsers(self):
        E.fetch_efe_tables()
        env_sdss, rc_fit = E.parse_chae2021_tables(E.DATA / "RCLSSr1.tex")
        env_2m = E.parse_chae2020_erratum_table(E.DATA / "ms_r2.tex")
        self.assertEqual(len(env_sdss), 109)
        self.assertEqual(len(rc_fit), 162)
        self.assertEqual(len(env_2m), 153)
        # Spot-check published golden & control quartet entries (all 4 in all-sky 2M++; NGC5055 & NGC5033 in SDSS)
        self.assertIn("NGC5055", env_sdss)
        self.assertIn("NGC5033", env_sdss)
        for gn in ("NGC5055", "NGC5033", "NGC1090", "NGC6674"):
            self.assertIn(gn, env_2m)
        self.assertAlmostEqual(env_2m["NGC5055"]["e_env"], 0.040, places=3)
        self.assertGreater(env_2m["NGC5055"]["e_env"], env_2m["NGC1090"]["e_env"])
        self.assertGreater(env_2m["NGC5033"]["e_env"], env_2m["NGC6674"]["e_env"])
        # Reproduce Chae et al. (2021, Sec. 4.2 & Fig. 9) unweighted Pearson r = 0.057 on 90 SDSS low-x0 galaxies
        # using their stated mean of max-clustering and no-clustering etilde_env
        full_90 = sorted(n for n in env_sdss if n in rc_fit and n != "UGC06787" and rc_fit[n]["x0_3"] < -10.6)
        self.assertEqual(len(full_90), 90)
        r90 = float(np.corrcoef([env_sdss[n]["etilde_env_mean"] for n in full_90], [rc_fit[n]["etilde_fit"] for n in full_90])[0, 1])
        self.assertAlmostEqual(r90, 0.0574, places=3)

    def test_fit_galaxy_custom_matches_a1b_loss(self):
        gals = E.load_sparc_with_meta()
        g = next(x for x in gals if x["name"] == "NGC2403")
        a1b_json = Path(__file__).resolve().parent.parent / "a1b-sparc-per-galaxy" / "results" / "results.json"
        self.assertTrue(a1b_json.exists(), "A1b results.json must exist for cross-analysis loss check")
        a1b_res = json.loads(a1b_json.read_text())
        rec_ref = next(x for x in a1b_res["per_galaxy"]["qi_late"] if x["name"] == "NGC2403")
        rf = E.fit_galaxy_custom(g, lambda gb: gb * E.nu_qi(gb / E.AQ_LATE))
        self.assertAlmostEqual(rf["q_total"], rec_ref["chi2p"], places=4)

    def test_en_scaling_with_a0_and_mock_scenarios(self):
        gals = E.load_sparc_with_meta()
        g = next(x for x in gals if x["name"] == "NGC5055")
        eN_1p2 = 0.007
        grid = np.array([-10.05, -9.85])
        _, _, vals, _ = E._profile_efe_job((g, "mond_efe", eN_1p2, grid))
        for k, la in enumerate(grid):
            a_scale = 10.0 ** float(la)
            en_scaled = eN_1p2 * (E.A0_CANON / a_scale)
            direct_scaled = E.fit_galaxy_custom(g, lambda gb, a=a_scale, en=en_scaled: gb * E.nu_aqual_efe(gb / a, en))["q_total"]
            direct_unscaled = E.fit_galaxy_custom(g, lambda gb, a=a_scale, en=eN_1p2: gb * E.nu_aqual_efe(gb / a, en))["q_total"]
            self.assertAlmostEqual(vals[k], direct_scaled, places=5)
            self.assertGreater(abs(vals[k] - direct_unscaled), 0.1)

        # Verify all 5 mock truth scenarios execute deterministically and order fiducial slopes & ΔQ physically
        sub = [x for x in gals if x["name"] in ("NGC5055", "NGC5033", "NGC2403", "NGC3198", "DDO154", "UGC02885")]
        le_arr = [-1.7, -1.9, -2.5, -2.7, -2.9, -2.2]
        ele_arr = [0.01] * len(sub)
        la_qf = math.log10(2.0 * E.C * E.C / 1.37e27)
        la_m = math.log10(1.112e-10)
        outs = {}
        for scen in ("qi_no_efe", "qi_calibrated_no_efe", "mond_isolated", "mond_aqual_efe", "lcdm_pos_env"):
            outs[scen] = E._mock_worker((12345, sub, le_arr, ele_arr, scen, la_qf, la_m))
            self.assertEqual(outs[scen], E._mock_worker((12345, sub, le_arr, ele_arr, scen, la_qf, la_m)))
        # With fixed seed=12345 across identical galaxies, fiducial slope orders MOND+EFE < MOND_iso < LCDM_pos_env
        self.assertLess(outs["mond_aqual_efe"][0][2], outs["mond_isolated"][0][2])
        self.assertLess(outs["mond_isolated"][0][2], outs["lcdm_pos_env"][0][2])
        # And MOND+EFE ΔQ is strictly lower (more negative) under mond_aqual_efe than under mond_isolated or qi_no_efe
        self.assertLess(outs["mond_aqual_efe"][2], outs["mond_isolated"][2])
        self.assertLess(outs["mond_isolated"][2], outs["qi_no_efe"][2])

    def test_svg_outputs_are_valid_xml_and_within_bounds(self):
        import xml.etree.ElementTree as ET
        out_dir = Path(__file__).resolve().parent / "results"
        svg_files = sorted(out_dir.glob("fig-*.svg"))
        self.assertEqual(len(svg_files), 3)
        for svg_path in svg_files:
            self.assertNotIn("var(--", svg_path.read_text())
            tree = ET.parse(svg_path)
            root = tree.getroot()
            vb = [float(x) for x in root.attrib["viewBox"].split()]
            w, h = vb[2], vb[3]
            for el in root.iter():
                for attr, lim in (("cx", w), ("x", w), ("x1", w), ("x2", w), ("cy", h), ("y", h), ("y1", h), ("y2", h)):
                    if attr in el.attrib:
                        val = float(el.attrib[attr])
                        self.assertGreaterEqual(val, -2.0, f"{svg_path.name} {attr}={val}")
                        self.assertLessEqual(val, lim + 2.0, f"{svg_path.name} {attr}={val}")


if __name__ == "__main__":
    unittest.main()
