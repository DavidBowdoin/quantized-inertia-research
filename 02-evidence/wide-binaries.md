---
title: "Wide binary stars (and Proxima Centauri)"
tags: [wide-binaries, gaia, mond, low-acceleration, external-field-effect]
verdict: contested
---

# Wide binary stars

## The phenomenon and the data
- For a pair of solar-mass stars, internal accelerations fall below a₀ ≈ 1.2 × 10⁻¹⁰ m s⁻² at separations beyond about 7000 AU. Wide binaries therefore test gravity at low acceleration in systems where dark matter should be negligible.
- **Hipparcos/SDSS (Hernandez, Jiménez & Allen 2012)** ([2012-hernandez-wide-binaries](../01-papers/2012-hernandez-wide-binaries/README.md)):
  - Samples: 280 Hipparcos pairs and 417 SDSS pairs.
  - Result: a flat upper envelope of projected ΔV at 3 ± 1 km s⁻¹ over three decades in separation, and RMS ΔV₁D ≈ 1 ± 0.5 km s⁻¹, about 10× the Newtonian tidal simulation of Jiang & Tremaine 2010.
  - Data quality: the mean S/N is low (0.5 for SDSS).
- **Gaia DR2 (Hernandez et al. 2019)** ([2019-hernandez-gaia-wide-binaries](../01-papers/2019-hernandez-gaia-wide-binaries/README.md)):
  - Sample: 81 cleaned pairs within 100 pc (83 in arXiv v1).
  - Result: consistent with Newton below 7000 AU and with a velocity floor above it. The authors say this favours MOND variants with a suppressed external field effect (EFE).
- **Gaia DR3, results favouring an anomaly:**
  - Chae 2023 ([2023-chae-wide-binaries](../01-papers/2023-chae-wide-binaries/README.md)) used 26,615 binaries within 200 pc, with a clean subset of 4,077. He finds g_obs/g_pred = 1.43 ± 0.06 at g_N ≈ 10^−10.15 m s⁻², 10σ combined, matching AQUAL *with* the Galactic EFE.
  - Hernandez, Chae & Aguayo-Ortiz 2024 ([2024-hernandez-wide-binary-review](../01-papers/2024-hernandez-wide-binary-review/README.md)) report G → (1.5 ± 0.2)G at 2–20 kau.
  - Chae & Yoon 2026 (preprint, [2026-chae-wide-binary-anomaly](../01-papers/2026-chae-wide-binary-anomaly/README.md)) reply to the quality-cut and triple-modelling objections. Calibrating the triple fraction on Newtonian-regime data, they find the anomaly at > 5σ for g_N ≲ 10⁻⁹ m s⁻², best matched by full QUMOND orbit solutions (i.e. MOND *with* EFE). They argue that Cookson et al.'s flat profile is a small-sample fluctuation (61 binaries in the MOND regime).
  - Chae et al. 2026 (preprint v4, [2026-chae-3d-wide-binaries](../01-papers/2026-chae-3d-wide-binaries/README.md)) assemble 36 nearby ($d < 150\text{ pc}$) low-acceleration wide binaries with high-precision 3D velocities ($\sigma_{v_r} < 100\text{ m s}^{-1}$) and speckle imaging, reporting $\gamma = 1.60^{+0.24}_{-0.14}$ overall—dominated by two pairs with $v_{\text{obs}} > v_{\text{escN}}$, without which the boost drops to $\gamma \approx 1.21$ ($\approx 1.8\sigma$) overall and $\gamma \approx 1.48$ at $g_N < 10^{-10.1}\text{ m s}^{-2}$ (matching QUMOND+EFE).
- **Gaia DR3, results favouring Newton:**
  - Banik et al. 2024 (MNRAS 527, 4573; [2023-banik-gaia-dr3-wide-binaries](../03-criticism/2023-banik-gaia-dr3-wide-binaries/README.md)) used 8,611 binaries within 250 pc at 2–30 kau, forward-modelling close companions and line-of-sight contamination. Newton is preferred over MOND at **19σ**, with α_grav = −0.021 (+0.065/−0.045), which excludes MOND at 16σ.
  - Pittordis & Sutherland 2019 and 2023 reached similar conclusions.
  - Cookson et al. 2026 (MNRAS 547, stag342; [2026-cookson-wide-binary-quality](../01-papers/2026-cookson-wide-binary-quality/README.md)) set out a quality checklist and apply it to 1,216–1,421 binaries within 130 pc. Newton is preferred over MOND by 535–1,500× in likelihood. Without one of their cuts, a 150 pc sample instead gives MOND 12× more likely, which they attribute to contamination.
  - Saad & Ting 2026 (*Open J. Astrophys.* 9; [2026-saad-3d-wide-binaries](../01-papers/2026-saad-3d-wide-binaries/README.md)) reanalyse the exact 36-pair 3D-velocity sample of Chae et al. (2026) with a hierarchical Bayesian forward model and a broken power-law semi-major axis prior ($P(a) \propto a^{-1.6}$ above $5\text{ kau}$), obtaining $\gamma = 1.00^{+0.24}_{-0.19}$ (consistent with Newton), while reproducing $\gamma = 1.56^{+0.21}_{-0.18}$ when $a$ is replaced by Chae et al.'s geometric deprojection of observed $r_\perp$.
  - Boufourou 2026 (preprint, [2026-boufourou-estimator-forensics](../01-papers/2026-boufourou-estimator-forensics/README.md)) tests the competing estimators on synthetic catalogues, showing that a full-median estimator turns a 20–30% residual triple population into γ ≈ 1.08–1.13 under pure Newton, and freezes a pre-registered Gaia DR4 protocol. *Correction (8 Sep 2026):* on his repository Boufourou withdrew v1's observational sky verdict (γ ≈ 1.05, 16σ rejection of 1.4) after identifying his 81,088-pair input file as Chae's official Newtonian mock #5 rather than the 81,880-pair real Gaia DR3 file.

## Mainstream explanation(s)
- Newtonian gravity, plus **contamination and systematics**: unresolved triples and hidden close companions, chance alignments, and loose moving groups.
- Pittordis & Sutherland (2019) found that many Gaia DR2 candidates have velocities too high for any plausible gravity law.
- Banik et al. show that simple population statistics produce an apparent MOND-like signal from contamination. A cut on ṽ uncertainty "completely removes" Chae's signal.
- The pro-anomaly groups reply that these Newtonian-favouring analyses ignore observational noise and omit a deep-Newtonian calibration region (0.2–2 kau). They argue that this pushes hidden-tertiary fractions too high: f_multi = 0.65 vs about 0.4 ([2024-hernandez-wide-binary-review](../01-papers/2024-hernandez-wide-binary-review/README.md)).

## QI's prediction
- **McCulloch & Lucio 2019**, Ap&SS 364, 121, funded by DARPA ([2019-mcculloch-wide-binaries](../01-papers/2019-mcculloch-wide-binaries/README.md)):

  $$ \Delta v_{QI} = \sqrt{\frac{GM}{d} + \sqrt{\frac{G^2M^2}{d^2} + \frac{8GMc^2}{\Theta}}}, \qquad \Theta = 8.8\times10^{26}\ \mathrm{m} $$

  - QI has **no external field effect**, so it predicts an asymptotically flat Δv of about 0.5 km s⁻¹ at large separation.
  - The 83 DR2 bins sit at about 0.8 km s⁻¹, inside the uncertainty band. The paper says "QI alone agrees with the data given the error bars". Newton and MOND+EFE under-predict beyond ~0.3 pc.
  - The authors note that all data points lie *above* QI, and that false binaries "are likely still an issue".
- **Proxima Centauri** ([McCulloch 2024, MNRAS Letters 532, L67](../01-papers/2024-mcculloch-proxima-centauri/README.md)):
  - Observed orbital speed: 0.53 ± 0.14 km s⁻¹ (as cited), at 15,000 ± 700 AU.
  - Predictions: Newton 0.344 ± 0.018, MOND 0.424 ± 0.001, QI **0.483 ± 0.01 km s⁻¹** (from v⁴ = 2GMc²/Θ).
  - QI is claimed to bind Proxima without extra mass.
- **JuMBOs:** see [other-anomalies](other-anomalies.md).

## Independent tests, critiques and null results
- **Banik et al. 2024 on QI.** They state that the absence of the expected peak shift in the ṽ distribution in PS19 "falsifies the quantized inertia proposal (McCulloch & Lucio 2019)". They cite McCulloch & Lucio as an example of reaching "erroneous conclusions" from simple population statistics. The paper does not fit a QI model itself.
  - **Archive inference** (not a calculation in Banik et al.): because QI has no EFE, it predicts a *larger* local boost than MOND+EFE. Any Newtonian-favouring result therefore weighs at least as heavily against QI.
- **Even the pro-anomaly analyses do not support QI directly.** Chae 2023 and the 2024 review find agreement with AQUAL *with* EFE and a boost of about 1.4–1.5 in G; Chae & Yoon 2026 prefer QUMOND orbit solutions with EFE; Chae et al. 2026's 36-pair 3D-velocity sample gives $\gamma = 1.60^{+0.24}_{-0.14}$ ($\approx 1.48$ at $g_N < 10^{-10.1}$ without two escape-exceeding pairs, and $1.00^{+0.24}_{-0.19}$ in Saad & Ting 2026's hierarchical forward reanalysis). None of these papers mentions QI. Neither do the 2026 Newtonian-favouring papers (Cookson et al., Saad & Ting, Boufourou).
- **Data-version issue.** McCulloch & Lucio used Hernandez et al. v1 (83 binaries). The published v3 has 81 binaries.
- **Model simplifications.** The QI comparison assumes equal-mass circular orbits. It does not forward-model projection, eccentricity or contamination.
- **Editorial analysis ([A8](../09-analysis/a8-gaia-dr4-wide-binaries/README.md)):**
  - *Gaia DR2 projection check:* Quantifying the missing projection step noted in [2019-mcculloch-wide-binaries](../01-papers/2019-mcculloch-wide-binaries/README.md), projecting an isotropic 3D circular speed ($\Delta v_{\text{QI}} \to 0.483\text{ km s}^{-1}$) onto one sky axis divides its 1D RMS by $\sqrt{3}$ to $0.279\text{ km s}^{-1}$ ($0.332\text{ km s}^{-1}$ at $2M$), below Hernandez et al.'s bin 3 ($0.48\text{–}0.71\text{ km s}^{-1}$) and outer bins 4–5 ($0.75\text{–}1.14\text{ km s}^{-1}$).
  - *Direct Gaia DR3 test (`0.2–30 kau` plus `30–50 kau` sensitivity check, Chae 2024's 81,880 real pairs, Zenodo 10986733):* Dereddened $M_G - A_G$ masses and RUWE-conditioned inner triples across all inner periods pass the `< 2%` Newtonian validation gate across five quality cuts (`+0.83%` to `+1.56%`). Over `2–30 kau`, $\gamma_{E2} = 1.011\text{–}1.057$, reaching $1.068$ ($0.997\text{–}1.140$) in `[-10.5, -10.0)` and $1.248$ ($1.169\text{–}1.394$, prior band $1.14\text{–}1.25$) in the 198-pair `[-11.6, -10.5)` ultra-deep bin ($1.211$, $1.155\text{–}1.326$ across $N = 239$ when 41 `30–50 kau` pairs are included; self-calibrated Chae CSV per-pair eccentricities give $1.19\text{–}1.32$ perspective-corrected, or $1.25\text{–}1.40$ without the spherical perspective correction noted by Cookson et al. 2026, accounting for part of the gap to Chae's $\gamma \approx 1.43$, with the rest likely reflecting acceleration-plane geometric deprojection—editorial inference from Saad & Ting 2026). All no-EFE QI laws strongly overpredict the $g_N < 10^{-10}\text{ m s}^{-2}$ subset ($N = 705$, observed median $\tilde{v} = 0.585$ full / $0.577$ `< √2` vs $1.075$ for authoritative ML19 per-star, $1.239$ for 2025 additive, $0.911$ for editorial mutual 2017 Eq. 8, and $0.834$ for SPARC-A1b Eq. 8; conditional $\Delta(-\ln L) = +116$ to $+496$, and $+59$ to $+451$ on `2–30 kau` even if $f_{\text{multi}} \to 0$). Integrating exact 3D non-Keplerian QI orbits lowers pure-binary median $\tilde{v}$ by $2\text{–}7\%$ while driving sky angle $\psi$ to $32^\circ\text{–}33^\circ$ vs $45.6^\circ$ observed. An editorial Galactic-EFE hybrid (`C8` from [A15](../09-analysis/a15-solar-system-bound-criterion/README.md), $\gamma \approx 1.22\text{–}1.24$) matches the deepest bins ($\Delta(-\ln L) = -4.2$ at $g_N < 10^{-10}$) but is no better than Newton across `2–30 kau` (`−0.9` to `+7.9` across the five sample cuts; seed sd 2.6 on `primary_rv_banik`), abandons QI's no-EFE claim, and fails outer-halo globular clusters. A frozen Gaia DR4 mode (`< 5.0 km s⁻¹` ceiling with `ag_gspphot`, and an editorial El-Badry-style shifted-catalogue `R_chance`, without their Newtonian-ceiling feature, computed locally for every pair) is ready for 2 Dec 2026.
- **Proxima Centauri:**
  - [Kervella, Thévenin & Lovis 2017 (*A&A* 598, L7)](../01-papers/2017-kervella-proxima-orbit/README.md) concluded from HARPS radial velocities ($v_{\alpha\text{–Prox}} = 0.273 \pm 0.049\text{ km s}^{-1}$ vs Newtonian escape $0.545 \pm 0.011\text{ km s}^{-1}$ at $d = 12.95\text{ kau}$) that Proxima is **bound under Newtonian gravity** ($P \approx 547\text{ kyr}$, $e = 0.50^{+0.08}_{-0.09}$, apastron $13.0^{+0.3}_{-0.1}\text{ kau}$). That undercuts the premise of McCulloch's 2024 letter, which cites a 1994 speed ($0.53 \pm 0.14\text{ km s}^{-1}$) and assumes a circular orbit.
  - *Editorial circular-prediction & symmetry check ([A15](../09-analysis/a15-solar-system-bound-criterion/README.md)):* Against Kervella's $0.273 \pm 0.049\text{ km s}^{-1}$ ($5.4\sigma$ below Newtonian escape), McCulloch (2024)'s own circular prediction ($0.483\text{ km s}^{-1}$) sits $+4.28\sigma$ high ($0.533\text{ km s}^{-1}$, $+5.31\sigma$ for circular Eq. 8 at $12.95\text{ kau}$), whereas an eccentric orbit near apastron can match $0.273\text{ km s}^{-1}$ under either Newton ($e_{\rm ap} \approx 0.50$) or QI Eq. 8 ($e_{\rm ap} \approx 0.61$) if orbital elements are refitted. On two-body momentum, McCulloch (2024)'s symmetric *"mutual acceleration"* conserves total momentum, whereas extending ML19's single-body $GM_{\rm other}/r^2$ to unequal masses ($M_{AB} \neq M_{\rm Prox}$, editorial check) induces an apsidal CoM drift ($\sim 155\text{ m s}^{-1}$ per orbit).
  - Banik & Kroupa 2019 propose a decisive astrometric test (~10 yr at 0.5 μas precision).
- **McCulloch's responses:**
  - Blog (30 Aug 2026): calls the falsification claim "backwards" and says wide binaries are "the best proof" of QI, without addressing the contamination or peak-shift arguments ([2026-mcculloch-responding-criticisms](../07-media/2026-mcculloch-responding-criticisms/README.md), [2023-banik-gaia-dr3-wide-binaries](../03-criticism/2023-banik-gaia-dr3-wide-binaries/README.md)).
  - Video (Oct 2026): responds to Cookson et al. 2026 by arguing distant third stars would loosen rather than tighten binaries ([2026-mcculloch-wide-binaries-under-fire](../07-media/2026-mcculloch-wide-binaries-under-fire/README.md); see [qi-as-presented-2026](../00-overview/qi-as-presented-2026.md) §3 & §7 for the unresolved contamination point and his four competing acceleration rules that bear on whether QI has an EFE).

![Editorial: Gaia DR3 wide-binary effective gravity boost vs internal acceleration](../09-analysis/a8-gaia-dr4-wide-binaries/results/fig-1-gamma-vs-acceleration.svg)
*Editorial ([A8](../09-analysis/a8-gaia-dr4-wide-binaries/README.md)): Effective gravity boost $\gamma = g_{\rm tot}/g_N$ across 81,880 Gaia DR3 wide binaries compared with Newton, MOND+EFE, and no-EFE QI formulations.*

![Editorial: Gaia DR2 ML19 projection check and Gaia DR4 forecast](../09-analysis/a8-gaia-dr4-wide-binaries/results/fig-3-ml19-and-dr4-forecast.svg)
*Editorial ([A8](../09-analysis/a8-gaia-dr4-wide-binaries/README.md)): Projection check on McCulloch & Lucio (2019)'s Gaia DR2 comparison and forecast for Gaia DR4.*

## Assessment
Whether Gaia wide binaries show any low-acceleration anomaly is still disputed, mainly over contamination modelling, noise and calibration. Strong statistical claims have been made on both sides: 10σ for an anomaly (Chae) and 19σ for Newton (Banik et al.). The 2026 exchange (Cookson et al.; Chae & Yoon; Boufourou) narrows the dispute to estimator choice, triple-fraction calibration and quality cuts, but does not settle it. Gaia DR4 (expected December 2026) is widely expected to decide it, and one pre-registered protocol already exists. QI's own support comes from one comparison with 83 DR2 binaries that sat above even the QI curve, with no forward modelling. The largest Newtonian-favouring analysis states explicitly that QI is falsified. The anomaly-favouring analyses match MOND *with* an external field effect, which QI says it does not have, so neither side of the current debate supports QI's specific prediction. The single-system Proxima Centauri test relies on a circular-orbit assumption that conflicts with the measured eccentric, bound Newtonian orbit. The phenomenon is contested, and the QI-specific claim is weak.

## Sources
- [2012-hernandez-wide-binaries](../01-papers/2012-hernandez-wide-binaries/README.md)
- [2019-hernandez-gaia-wide-binaries](../01-papers/2019-hernandez-gaia-wide-binaries/README.md)
- [2019-mcculloch-wide-binaries](../01-papers/2019-mcculloch-wide-binaries/README.md)
- [2023-chae-wide-binaries](../01-papers/2023-chae-wide-binaries/README.md)
- [2024-hernandez-wide-binary-review](../01-papers/2024-hernandez-wide-binary-review/README.md)
- [2017-kervella-proxima-orbit](../01-papers/2017-kervella-proxima-orbit/README.md)
- [2024-mcculloch-proxima-centauri](../01-papers/2024-mcculloch-proxima-centauri/README.md)
- [2025-mcculloch-jupiter-mass-binaries](../01-papers/2025-mcculloch-jupiter-mass-binaries/README.md)
- [2026-chae-3d-wide-binaries](../01-papers/2026-chae-3d-wide-binaries/README.md)
- [2026-saad-3d-wide-binaries](../01-papers/2026-saad-3d-wide-binaries/README.md)
- [2026-cookson-wide-binary-quality](../01-papers/2026-cookson-wide-binary-quality/README.md)
- [2026-chae-wide-binary-anomaly](../01-papers/2026-chae-wide-binary-anomaly/README.md)
- [2026-boufourou-estimator-forensics](../01-papers/2026-boufourou-estimator-forensics/README.md)
- [2023-banik-gaia-dr3-wide-binaries](../03-criticism/2023-banik-gaia-dr3-wide-binaries/README.md)
- [2026-mcculloch-responding-criticisms](../07-media/2026-mcculloch-responding-criticisms/README.md)
- Video (2026; the author's own, unreviewed): [2026-mcculloch-wide-binaries-under-fire](../07-media/2026-mcculloch-wide-binaries-under-fire/README.md), his reply to Cookson et al.; see also [qi-as-presented-2026](../00-overview/qi-as-presented-2026.md) §3 on which acceleration counts.
- Related evidence: [galaxy-rotation](galaxy-rotation.md), [globular-clusters](globular-clusters.md), [other-anomalies](other-anomalies.md)
