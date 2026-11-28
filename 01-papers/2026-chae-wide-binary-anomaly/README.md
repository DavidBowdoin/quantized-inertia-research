---
title: "Revisiting Data Quality Control and Multiple-star Modeling in Wide Binary Gravity Tests: Confirmation of MOND-type Gravitational Anomaly at Low Acceleration"
authors: [Kyu-Hyun Chae, Youngsub Yoon]
year: 2026
type: preprint
venue: "arXiv preprint (submitted to the AAS journals)"
doi: null
arxiv: 2607.14450
url: "https://arxiv.org/abs/2607.14450"
open_access: true
license: CC-BY-4.0
files: [paper.pdf, figures/fig-25-acceleration-plane.png, figures/fig-50-median-ve-150pc.png]
status: neutral
tags: [wide-binaries, gaia, indirect, mond, qumond, aqual, external-field-effect, statistics, methodology, preprint]
---

# Revisiting Data Quality Control and Multiple-star Modeling in Wide Binary Gravity Tests

**Citation:** Chae, K.-H. & Yoon, Y. (2026). *Revisiting Data Quality Control and Multiple-star Modeling in Wide Binary Gravity Tests: Confirmation of MOND-type Gravitational Anomaly at Low Acceleration*. arXiv:[2607.14450](https://arxiv.org/abs/2607.14450) (v1, 16 Jul 2026; 49 pp.; submitted to the AAS journals, not yet peer-reviewed). `paper.pdf` is v1 (CC BY 4.0).

**TL;DR:** Chae (Sejong University) and Yoon answer the two main objections from the Newtonian side: data-quality cuts (Banik et al. 2024; Cookson et al. 2026) and hidden triple systems (Pittordis et al. 2025). Using three tests on several Gaia DR3 samples, they argue that neither objection removes the low-acceleration anomaly, and that the signal best matches full numerical QUMOND orbit solutions (Pflamm-Altenburg 2025), i.e. MOND **with** the external field effect. The paper does **not** mention QI.

## Key claims
- The Banik cut (σ_ṽ < 0.1) biases the scaling of ṽ with separation even for precise velocities, and preferentially removes low-mass systems. A cut on the absolute velocity error (e.g. σ_vp < 50 m/s) does not.
- The hidden-triple fraction f_trip must be calibrated on Newtonian-regime (small-separation) data. Calibrated this way it is lower than Pittordis et al.'s ≈ 0.2: 0.10 ± 0.03 for the Chae (2023) sample and 0.12 ± 0.03 or 0.07 ± 0.03 for the Pittordis–Sutherland–Shepherd (PSS) sample.
- Raising f_trip enough to make the MOND regime look Newtonian would make the Newtonian regime disagree with Newton.
- Against Cookson et al. (2026): their flat median-ṽ profile is "mainly a consequence of random fluctuation" from only 61 binaries at r_p/r_M > 1 (p. 47), and their Newtonian normalisation (0.486) uses an incorrect magnitude–mass relation. The authors find 0.527 ± 0.004.

## Key equations
- ṽ: sky-plane 2D relative velocity normalised by the Newtonian circular velocity.
- Anomaly parameter δ_obs−newt = (log₁₀ γ_g)/√2 on the acceleration plane, where γ_g is the gravity boost factor.

## Data used
- Gaia DR3 samples: Chae (2023), Banik et al. (2024) and PSS (Pittordis et al. 2025), with the PSS numerical triple model supplied by its authors.
- A highest-quality subsample: d < 150 pc, RUWE < 1.2, a "Lobster" CMD cut and ṽ < 1.5, for which they fit f_trip = 0.03 ± 0.03.

## Results & predictions
- Abstract: binaries wider than several thousand AU show a boost factor γ ≈ 1.3–1.6 (citing this and earlier studies).
- Acceleration-plane test: δ_obs−newt > 0 for g_N ≲ 10⁻⁹ m s⁻² at combined significance > 5σ in both the Chae (2023) and PSS samples.
- The transition regime (10⁻¹⁰ ≲ g_N ≲ 10⁻⁹ m s⁻²) agrees better with Pflamm-Altenburg's QUMOND orbit solutions than with earlier approximate AQUAL/QUMOND solutions. The authors call this "the first result of its kind" but "not conclusive" (p. 48).
- With the Cookson et al. framework but a larger sample, median ṽ rises with r_p/r_M at > 3σ.
- They expect Gaia DR4 in December 2026 to give "dramatically larger samples" (p. 48).

## Figures
![Fig. 25: acceleration-plane test for the Chae (2023) sample (RUWE < 1.2) with the PSS triple model; lower panels show the deviation from Newton against AQUAL and QUMOND predictions](figures/fig-25-acceleration-plane.png)

![Fig. 50: median ṽ against log(r_p/r_M) for all wide binaries within 150 pc (top) and with ṽ upper limits; blue = Newton, magenta = approximate AQUAL, red = QUMOND orbit solution](figures/fig-50-median-ve-150pc.png)

## Notable quotes
> "proper data quality control or reasonable variation in multiple-star modeling cannot remove the low-acceleration gravitational anomaly" (abstract)

> "the same Gaia DR3 data cannot imply different gravities" (§7, p. 45)

## Criticisms & responses
- This is the latest round of a running dispute. Banik et al. (2024) and Cookson et al. (2026) attribute Chae's signal to contamination and missing projection/HRD cuts ([2023-banik-gaia-dr3-wide-binaries](../../03-criticism/2023-banik-gaia-dr3-wide-binaries/README.md), [2026-cookson-wide-binary-quality](../2026-cookson-wide-binary-quality/README.md)).
- Boufourou (2026, preprint) argues from synthetic catalogues that full-median estimators of the kind used here turn a residual triple tail into a spurious γ ≈ 1.08–1.13; his v1 observational sky claim (γ ≈ 1.05 on an 81,088-pair file) was withdrawn on 8 Sep 2026 after that input file was identified as Chae's Newtonian mock #5 ([2026-boufourou-estimator-forensics](../2026-boufourou-estimator-forensics/README.md)). Chae & Yoon do not respond to this; it appeared later.
- Not yet peer-reviewed.
- **Editorial (relevance to QI):** the signal claimed here is MOND with the Galactic EFE, matched to QUMOND orbit solutions. QI has no EFE and predicts a larger local boost ([wide-binaries](../../02-evidence/wide-binaries.md)), so even if this paper is right it supports MOND+EFE, not QI's specific prediction. Chae is not a QI author.

## Related
- Evidence: [wide-binaries](../../02-evidence/wide-binaries.md)
- Sources: [2023-chae-wide-binaries](../2023-chae-wide-binaries/README.md), [2024-hernandez-wide-binary-review](../2024-hernandez-wide-binary-review/README.md), [2023-banik-gaia-dr3-wide-binaries](../../03-criticism/2023-banik-gaia-dr3-wide-binaries/README.md), [2026-cookson-wide-binary-quality](../2026-cookson-wide-binary-quality/README.md), [2026-boufourou-estimator-forensics](../2026-boufourou-estimator-forensics/README.md), [2019-mcculloch-wide-binaries](../2019-mcculloch-wide-binaries/README.md)
