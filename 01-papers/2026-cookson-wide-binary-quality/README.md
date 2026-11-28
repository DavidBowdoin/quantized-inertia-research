---
title: "A Quality Framework for Testing Gravity with Wide Binaries: No Evidence for MOND"
authors: [Stephen A. Cookson, Indranil Banik, Kareem El-Badry, Will Sutherland, Zephyr Penoyre, Charalambos Pittordis, Cathie J. Clarke]
year: 2026
type: paper
venue: "Monthly Notices of the Royal Astronomical Society 547(2), stag342"
doi: 10.1093/mnras/stag342
arxiv: 2602.24035
url: "https://arxiv.org/abs/2602.24035"
open_access: true
license: CC-BY-4.0
files: [paper.pdf, figures/fig-8-median-ve.png, figures/fig-12-distance-cut-test.png]
status: neutral
tags: [wide-binaries, gaia, indirect, mond, newtonian-gravity, statistics, methodology]
---

# A Quality Framework for Testing Gravity with Wide Binaries: No Evidence for MOND

**Citation:** Cookson, S. A., Banik, I., El-Badry, K., Sutherland, W., Penoyre, Z., Pittordis, C. & Clarke, C. J. (2026). *A Quality Framework for Testing Gravity with Wide Binaries: No Evidence for MOND*. Monthly Notices of the Royal Astronomical Society, 547(2), stag342. https://doi.org/10.1093/mnras/stag342. arXiv:[2602.24035](https://arxiv.org/abs/2602.24035) (v1, 27 Feb 2026; `paper.pdf` is this arXiv version, CC BY 4.0).

**TL;DR:** The authors write a quality checklist for the wide-binary test (sample selection, astrometric filtering, contamination by undetected close binaries and chance alignments, projection corrections, error propagation). They apply it to a high-purity Gaia DR3 sample within 130 pc and find no sign of the ~20% velocity boost that MOND (with the Galactic external field effect) predicts. The paper does **not** mention QI. It bears on QI only through the archive's existing inference about wide binaries (see below).

## Key claims
- Undetected close binaries, chance alignments and mishandled projection effects can each mimic a MOND-like signal.
- A scored checklist (their Table 4) is applied to every earlier wide-binary test since Hernandez, Jiménez & Allen (2012). The authors argue that apparent MOND signals shrink as methodological rigour improves.
- They single out Chae (2024c) as the most compelling pro-MOND study. They say it omits the spherical projection correction and has no colour–magnitude (HRD) cut, "casting doubt on its preference for MOND".
- If a low-acceleration departure from Newton exists, they suggest it must depend on more than acceleration (for example on density or scale).

## Key equations
- Observable: ṽ = v_sky / v_c, the sky-projected relative velocity scaled by the Newtonian circular speed. Plotted against r_sky / r_M, where r_M is the MOND radius (≈ 7 kAU for a Sun-like star).
- MOND (with EFE) is modelled as a step-like **20% rise** in median ṽ near r_sky ≈ r_M. Newton is a flat line; the Newtonian normalisation is fitted freely (best value 0.489).

## Data used
- Gaia DR3 wide binaries within 130 pc, projected separations 1–30 kAU, sample sizes 1,216–1,421 depending on cuts (Table 3).
- Covers internal accelerations from about a₀/10 to 200 a₀.

## Results & predictions
- χ² fits of the binned median ṽ against r_sky / r_M (5 degrees of freedom) favour Newton in every variant: preference ratios 535× to 1,501× (Table 3). The cleanest sample (ṽ ≤ 1.5 and `ipd_frac_multi_peak` = 0, 1,216 binaries) gives 1,500×.
- **Sensitivity check (their Fig. 12):** extending to 150 pc *without* the extra `ipd_frac_multi_peak` cut gives MOND 12× more likely than Newton. Adding that cut restores the Newtonian preference (88×). The authors read this as contamination producing a "fake MOND signal".
- Section 7.4 argues that once the EFE is included, studies claiming isolated-MOND behaviour (Hernandez et al. 2012, 2019, 2022) are invalidated.

## Figures
![Fig. 8: median ṽ against r_sky/r_M for the main 130 pc sample, with the Newtonian (solid) and MOND (dashed, +20%) expectations](figures/fig-8-median-ve.png)

![Fig. 12: the same test at 150 pc (a), with an extra multi-peak cut at 150 pc (b) and at 130 pc (c); the MOND preference in (a) disappears with the cut](figures/fig-12-distance-cut-test.png)

## Notable quotes
> "there is no observational evidence for MOND-induced velocity boosts in wide binaries" (abstract)

> "Newtonian dynamics is some 1500× more likely than MOND" (§8, p. 18)

## Criticisms & responses
- **Chae & Yoon (2026, preprint)** reply directly ([2026-chae-wide-binary-anomaly](../2026-chae-wide-binary-anomaly/README.md)). They argue that the flat median-ṽ profile here is mainly a random fluctuation from only 61 binaries in the MOND regime (r_p/r_M > 1). They say a larger sample meeting the same quality framework shows the rise, and that this paper's Newtonian normalisation (0.486) is wrong because of an incorrect magnitude–mass relation. They also say the ṽ cut and several checklist items bias or are irrelevant to some test methods.
- **Boufourou (2026, preprint)** reaches a Newtonian result by a different route and treats this paper as one side of a purely methodological dispute ([2026-boufourou-estimator-forensics](../2026-boufourou-estimator-forensics/README.md)).
- The result assumes that the eccentricity distribution and close-binary fraction do not vary with separation. The authors argue that trends large enough to cancel a MOND signal would conflict with independent constraints.
- **Editorial (relevance to QI):** the paper tests MOND with the EFE, not QI. The archive's existing inference ([wide-binaries](../../02-evidence/wide-binaries.md)) is that QI, which has no EFE, predicts a *larger* boost than MOND+EFE, so a Newtonian-favouring result weighs at least as heavily against QI. That inference is ours, not the authors'.

## Related
- Evidence: [wide-binaries](../../02-evidence/wide-binaries.md)
- McCulloch's reply (video): [2026-mcculloch-wide-binaries-under-fire](../../07-media/2026-mcculloch-wide-binaries-under-fire/README.md)
- Sources: [2023-banik-gaia-dr3-wide-binaries](../../03-criticism/2023-banik-gaia-dr3-wide-binaries/README.md), [2023-chae-wide-binaries](../2023-chae-wide-binaries/README.md), [2024-hernandez-wide-binary-review](../2024-hernandez-wide-binary-review/README.md), [2019-mcculloch-wide-binaries](../2019-mcculloch-wide-binaries/README.md), [2026-chae-wide-binary-anomaly](../2026-chae-wide-binary-anomaly/README.md), [2026-boufourou-estimator-forensics](../2026-boufourou-estimator-forensics/README.md)
