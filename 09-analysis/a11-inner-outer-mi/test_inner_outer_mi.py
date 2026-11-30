#!/usr/bin/env python3
"""Unit tests for A11 (09-analysis/a11-inner-outer-mi/inner_outer_mi.py)."""
import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inner_outer_mi as M


class TestInnerOuterMi(unittest.TestCase):
    def test_split_structural_invariants_and_sample_alignment(self):
        M.A1.fetch()
        M.fetch_chae22_fig2()
        gals_153 = M.load_sparc_with_meta()
        gals = [g for g in gals_153 if g["name"] != "UGC06787"]
        self.assertEqual(len(gals), 152)
        self.assertEqual(sum(len(g["R"]) for g in gals), 3097)

        sp_chae = M.reconstruct_chae22_fig2_split(gals, M.DATA / M.FIG2_NAME)
        # Verify exact full-sample & subsample counts of Chae (2022) Fig. 2 reconstruction
        n_rise = sum(1 for g in gals if sp_chae[g["name"]]["rising_only"])
        n_out_g = len(gals) - n_rise
        n_in_pts = sum(int(np.sum(M.split_masks_for_galaxy(g, sp_chae[g["name"]])[0])) for g in gals)
        n_out_pts = sum(int(np.sum(M.split_masks_for_galaxy(g, sp_chae[g["name"]])[1])) for g in gals)
        self.assertEqual((n_out_g, n_rise), (108, 44))
        self.assertEqual((n_in_pts, n_out_pts), (1413, 1684))
        pd_all = [g for g in gals if (not g["bulge"]) and g["L36"] < 1e11]
        pd_both = [g for g in pd_all if not sp_chae[g["name"]]["rising_only"]]
        self.assertEqual((len(pd_all), len(pd_both)), (111, 67))
        self.assertEqual(sum(int(np.sum(M.split_masks_for_galaxy(g, sp_chae[g["name"]])[1])) for g in pd_all), 680)
        self.assertEqual(sum(int(np.sum(M.split_masks_for_galaxy(g, sp_chae[g["name"]])[0])) for g in pd_both), 636)
        gd_gals = [g for g in gals if 40.0 <= g["i0"] < 80.0 and 1.33 * g["MHI"] >= 2.2 * (0.5 * g["L36"])]
        self.assertEqual(len(gd_gals), 29)
        self.assertEqual(sum(int(np.sum(M.split_masks_for_galaxy(g, sp_chae[g["name"]])[0])) for g in gd_gals), 336)

        for sp in (
            sp_chae,
            M.kinematic_plateau_split(gals),
            M.structural_split(gals, 2.5, "Rdisk"),
            M.structural_split(gals, 1.7, "Reff"),
        ):
            self.assertEqual(len(sp), 152)
            tot_pts = 0
            for g in gals:
                mi, mo = M.split_masks_for_galaxy(g, sp[g["name"]])
                # Partition must be mutually exclusive and exhaustive on every galaxy
                self.assertFalse(bool(np.any(mi & mo)))
                self.assertTrue(bool(np.all(mi | mo)))
                if sp[g["name"]]["rising_only"]:
                    self.assertEqual(int(np.sum(mo)), 0)
                if np.any(mi) and np.any(mo):
                    self.assertLess(float(np.max(g["R"][mi])), float(np.min(g["R"][mo])))
                tot_pts += int(np.sum(mi) + np.sum(mo))
            self.assertEqual(tot_pts, 3097)

    def test_interpolating_function_ordering_at_transition(self):
        v_std = float(M.nu_mond_standard(1.0))
        v_qi = float(M.nu_qi(1.0))
        v_rar = float(M.nu_mcgaugh_rar(1.0))
        v_sim = float(M.nu_mond_simple(1.0))
        v_add = float(M.nu_qi_additive(1.0))
        self.assertAlmostEqual(v_qi, math.sqrt(2.0), places=12)
        self.assertTrue(v_std < v_qi < v_rar < v_sim < v_add)

    def test_bin_centred_matched_gbar_removes_within_bin_gbar_drift(self):
        # Construct inner and outer points lying on the EXACT SAME RAR curve, but with inner points
        # shifted by +0.06 dex in log10(g_bar) inside each 0.3 dex bin: raw difference is biased positive
        # (~+0.032 dex), whereas bin-centred difference cancels within-bin drift to < 0.002 dex!
        rng = np.random.default_rng(7)
        la0 = math.log10(M.A0_CANON)
        ctrs = np.array([-11.45, -11.15, -10.85, -10.55, -10.25, -9.95])
        gb_out = np.repeat(ctrs - 0.03, 12)
        gb_in = np.repeat(ctrs + 0.03, 12)
        go_out = gb_out + np.log10(M.nu_mond_simple(10.0 ** (gb_out - la0)))
        go_in = gb_in + np.log10(M.nu_mond_simple(10.0 ** (gb_in - la0))) - 0.08  # true -0.080 dex inner offset
        n_half = len(gb_in)
        fake_g = dict(R=np.arange(1, 2 * n_half + 1, dtype=float), Rdisk=1.0)
        fake_sp = {"G1": dict(rturn_over_rd=float(n_half), rising_only=False)}
        fake_curves = [dict(
            name="G1", g=fake_g,
            log_gbar=np.concatenate([gb_in, gb_out]),
            log_gobs=np.concatenate([go_in, go_out]),
            sig_log_gobs=np.full(2 * n_half, 0.05),
        )]
        res = M.matched_gbar_comparison(fake_curves, fake_sp, rng, n_boot=20)
        for b in res["bins"]:
            self.assertAlmostEqual(b["delta_mean_log_gbar_in_minus_out"], +0.06, places=6)
            # Raw difference is biased away from -0.08 by ~+0.032 dex due to +0.06 dex g_bar mismatch:
            self.assertGreater(b["diff_raw_in_minus_out_dex"], -0.06)
            # Bin-centred difference recovers the true -0.080 dex offset cleanly:
            self.assertAlmostEqual(b["diff_centred_in_minus_out_dex"], -0.08, delta=0.002)

    def test_etilde_orthogonal_recovery_on_noiseless_curve(self):
        xg = np.linspace(-11.8, -9.2, 60)
        la_true = -9.92
        et_true = 0.14
        yg_m = xg + np.log10(M.nu_aqual_efe(10.0 ** (xg - la_true), et_true ** 2))
        su = np.full_like(xg, 0.05)
        sv = np.full_like(xg, 0.05)
        fit_m = M.fit_etilde_orthogonal(xg, yg_m, su, sv, "mond_aqual", None)
        self.assertAlmostEqual(fit_m["log_a"], la_true, delta=0.015)
        self.assertAlmostEqual(fit_m["etilde"], et_true, delta=0.012)

    def test_orthogonal_projection_and_clipped_mean(self):
        la = math.log10(M.AQ_LATE)
        u0 = -10.5
        f0 = u0 + math.log10(float(M.nu_qi(10.0 ** (u0 - la))))
        # Points above and below the curve
        xu, dpu, fpu = M.project_onto_rar(u0, f0 + 0.12, M.nu_qi, la)
        xd, dpd, fpd = M.project_onto_rar(u0, f0 - 0.12, M.nu_qi, la)
        self.assertGreater(dpu, 0.0)
        self.assertLess(dpd, 0.0)
        for u_pt, v_pt, x_s, dp_s, fp_s in ((u0, f0 + 0.12, xu, dpu, fpu), (u0, f0 - 0.12, xd, dpd, fpd)):
            fx_s = x_s + math.log10(float(M.nu_qi(10.0 ** (x_s - la))))
            self.assertAlmostEqual(abs(dp_s), math.hypot(u_pt - x_s, v_pt - fx_s), places=11)
            self.assertAlmostEqual((x_s - u_pt) + fp_s * (fx_s - v_pt), 0.0, places=7)

        arr = np.concatenate([np.linspace(-0.10, 0.10, 41), np.array([-0.85, -0.72, +0.91])])
        self.assertAlmostEqual(M.clipped_mean(arr), 0.0, places=10)
        self.assertAlmostEqual(M.clipped_mean(np.array([0.05, 0.05, 0.05])), 0.05, places=8)

    def test_svg_outputs_are_valid_xml_and_within_plot_box(self):
        import re
        import xml.etree.ElementTree as ET
        out_dir = Path(__file__).resolve().parent / "results"
        svg_files = sorted(out_dir.glob("fig-*.svg"))
        self.assertEqual(len(svg_files), 3)
        for svg_path in svg_files:
            txt = svg_path.read_text()
            self.assertNotIn("var(--", txt)
            ET.parse(svg_path)
            axs = re.findall(r'<line class="ax[^"]*" x1="([0-9.]+)" x2="([0-9.]+)" y1="([0-9.]+)" y2="([0-9.]+)"[^>]*/>', txt)
            xlo, xhi = float(axs[0][0]), float(axs[0][1])
            ylo, yhi = float(axs[1][2]), float(axs[1][3])
            for d in re.findall(r'<path[^>]*d="([^"]+)"', txt):
                for xs, ys in re.findall(r"[ML]([0-9.-]+),([0-9.-]+)", d):
                    self.assertTrue(xlo - 2.0 <= float(xs) <= xhi + 2.0, f"{svg_path.name} path x={xs}")
                    self.assertTrue(ylo - 2.0 <= float(ys) <= yhi + 2.0, f"{svg_path.name} path y={ys}")


if __name__ == "__main__":
    unittest.main()
