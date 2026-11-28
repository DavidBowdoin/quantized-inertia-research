---
title: "Estimator forensics for the wide-binary gravity test: the eccentricity-triple coupling manufactures a pseudo-signal, and a pre-registered protocol for Gaia DR4"
authors: [Hicham Boufourou]
year: 2026
type: preprint
venue: "arXiv preprint (not peer-reviewed)"
doi: null
arxiv: 2608.24556
url: "https://arxiv.org/abs/2608.24556"
open_access: true
license: arXiv-nonexclusive
files: [paper.pdf, figures/fig-1-pseudo-signal-map.png, figures/fig-3-gamma-vs-acceleration.png]
status: neutral
tags: [wide-binaries, gaia, indirect, mond, newtonian-gravity, statistics, methodology, pre-registration, gaia-dr4, preprint]
---

# Estimator forensics for the wide-binary gravity test

<!-- local-only-note -->
> 📁 **Local only:** the stored PDF and its rendered figures are kept out of the public repository because this copy's licence (`arXiv-nonexclusive`) does not permit redistribution. Read the paper at [arXiv:2608.24556](https://arxiv.org/abs/2608.24556).

**Citation:** Boufourou, H. (2026). *Estimator forensics for the wide-binary gravity test: the eccentricity–triple coupling manufactures a pseudo-signal, and a pre-registered protocol for Gaia DR4*. arXiv:[2608.24556](https://arxiv.org/abs/2608.24556) (v1, 25 Aug 2026; 8 pp.; not peer-reviewed). Code, reduced catalogue and protocol: [GitHub](https://github.com/HBoufourou/paperI-wide-binaries), Zenodo [doi:10.5281/zenodo.22073431](https://doi.org/10.5281/zenodo.22073431).

**TL;DR:** An independent researcher (Brussels, no institutional affiliation) builds synthetic Gaia catalogues with known gravity and runs the three families of estimator used in the dispute on them. A full-median estimator of the kind Chae uses turns a 20–30% residual triple population into an apparent boost γ = 1.08–1.13 in a purely Newtonian universe. Robust estimators recover γ ≈ 1.00–1.04 there, and all three recover γ ≥ 1.26 when a MOND boost of 1.4 is injected. On Chae's own sample, the robust estimators give γ ≈ 1.05 and reject γ = 1.4 at about 16σ. The author also freezes a pre-registered analysis protocol for Gaia DR4. The paper does **not** mention QI.

## Key claims
- The Chae–Banik disagreement is methodological. The same parent catalogue (El-Badry et al. 2021) gives opposite verdicts depending on how the high-ṽ tail is treated.
- Three estimators, given identical synthetic data:
  - **E1** full median (Chae-like): on Newtonian truth gives γ = 1.08–1.13 at f_trip = 0.2–0.3.
  - **E2** truncated at ṽ < √2 (the author's choice; √2 is the Keplerian ceiling for bound pairs): ≤ 1.04.
  - **E3** mixture likelihood (Pittordis-like): 1.00.
- Under MOND truth (γ = 1.4 above 2 kau), all three give ≥ 1.26, so the hypotheses "never overlap under robust estimation" and the question is decidable with DR3-class data.
- Two noise traps for median-based analyses: a Rice-type bias (2D noise inflates ṽ more where v_c is small) and parallax-noise injection if perspective corrections use individual distances.

## Key equations
- ṽ = |Δv⊥| / √(G_N M_tot / s_2D). Under G_eff = γ G_N the whole ṽ distribution scales by √γ.
- MOND with EFE: γ ≈ 1.35–1.40 (about +18% in velocity).

## Data used
- Chae (2024) public sample: 81,088 pairs within 200 pc from El-Badry et al. (2021). The fiducial cuts (RUWE < 1.4, R_chance < 0.01, σ_ṽ < 0.10) leave 41,760 pairs.
- Generative model of Keplerian binaries plus hierarchical triples, validated against Pittordis et al. (2025) published statistics without tuning. The author notes the triple tail runs 10–14% heavier than PS25's, so the quoted pseudo-signal is an upper edge.

## Results & predictions
- E2, 2–30 kau: γ = 1.045 [1.025, 1.068]. The eccentricity-model systematic band is 0.957–1.068.
- E3 joint fit: γ = 1.05 [1.04, 1.07] with f_trip = 0.15 (PS25 found 0.17 independently). γ = 1.4 is rejected at Δln L = 129 (≈ 16σ, statistical). γ = 1 is disfavoured at ≈ 3.1σ statistically, which is within the systematic band.
- Deep-MOND bin (g_N < 0.3 a₀, N = 341): γ = 0.97 without and 1.11 ± 0.07 with the perspective correction. The full bracket ≈ 0.97–1.19 excludes 1.35–1.40 at ≈ 3σ.
- Read backwards: a full-median analysis of this sample "would report γ ≈ 1.12 (global) to 1.20 (deep)", i.e. it would reproduce the claimed anomaly.
- **Gaia DR4 protocol** (v1.0, 15 July 2026): cuts, zones, estimators E2 (primary) and E3 (secondary), a mandatory eccentricity band and decision rules are fixed in advance, including a stop-and-publish rule and a declared grey zone. The author expects DR4 to give σ_stat(γ) ≲ 0.005, so estimator systematics will dominate.

## Figures
*Figure (local only): Fig. 1: pseudo-signal map; recovered γ against residual triple fraction for three estimators, under Newtonian truth (top) and MOND-EFE truth γ = 1.4 (bottom). Panel labels are in French in the original*

*Figure (local only): Fig. 3: recovered γ against internal Newtonian acceleration on Gaia DR3 (estimator E2); the MOND-AQUAL + EFE band is shaded*

## Notable quotes
> "the divergence is manufactured by the residual-triple tail acting on full medians, not by gravity" (§8, p. 7)

> "the controversy is decidable" (abstract)

## Criticisms & responses
- Not peer-reviewed. Single author, no institutional affiliation. The author states that large language models were used throughout for scripts, scans, figures and literature summaries, and that all numbers are reproducible from the released code.
- Caveats the author lists: the per-pair eccentricities of Chae (2024) are prior-dependent and set the upper edge of the systematic band; the deep bin is small and sensitive to the perspective correction; only one triple-model family is used.
- The author did not audit any published pipeline line by line. The claim that Chae's analyses are full-median estimators affected this way is an inference from the synthetic tests.
- No response from Chae or Hernandez found (as of 27 Nov 2026).
- **Editorial (relevance to QI):** like Cookson et al., this tests MOND+EFE (γ ≈ 1.4). QI, with no EFE, predicts a larger boost, so a γ ≈ 1.05 measurement would weigh at least as heavily against QI ([wide-binaries](../../02-evidence/wide-binaries.md)). This is our inference.
- **Editorial (for A8):** the frozen DR4 protocol and public code are directly reusable for the planned A8 analysis ([ideas-and-tests](../../08-synthesis/ideas-and-tests.md)). A QI-specific γ(g_N) curve could be added as a further hypothesis under the same pre-registered rules.

## Related
- Evidence: [wide-binaries](../../02-evidence/wide-binaries.md)
- Sources: [2026-chae-wide-binary-anomaly](../2026-chae-wide-binary-anomaly/README.md), [2026-cookson-wide-binary-quality](../2026-cookson-wide-binary-quality/README.md), [2023-chae-wide-binaries](../2023-chae-wide-binaries/README.md), [2023-banik-gaia-dr3-wide-binaries](../../03-criticism/2023-banik-gaia-dr3-wide-binaries/README.md), [2024-hernandez-wide-binary-review](../2024-hernandez-wide-binary-review/README.md)
