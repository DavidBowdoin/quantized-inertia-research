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

> [!IMPORTANT]
> **Author's catalogue-provenance correction (8 September 2026):** In [`CORRECTION.md`](https://github.com/HBoufourou/paperI-wide-binaries/blob/main/CORRECTION.md) and [`protocole/STATUS_2026-09-08.md`](https://github.com/HBoufourou/paperI-wide-binaries/blob/main/protocole/STATUS_2026-09-08.md), Boufourou reports that the 81,088-pair input file analysed as observed Gaia DR3 wide binaries in `arXiv:2608.24556v1` matches all 36 non-identifier columns of `Newton_dr3_MSMS_d200pc_5.csv` (Chae's official Newtonian mock #5 in [Zenodo 10652994](https://doi.org/10.5281/zenodo.10652994)), rather than Chae's real 81,880-pair Gaia DR3 file (`gaia_dr3_MSMS_d200pc_ruwe.csv` in [Zenodo 10986733](https://doi.org/10.5281/zenodo.10986733)). **All observational sky measurements and gravity-exclusion claims in v1 are formally withdrawn by the author**, and the replacement GitHub manuscript restricts its scope to conditional simulation decisions. Our editorial [A8](../../09-analysis/a8-gaia-dr4-wide-binaries/README.md) runs the estimators directly on Chae's verified 81,880-pair real Gaia DR3 catalogue.

**TL;DR:** An independent researcher (Brussels, no institutional affiliation) builds synthetic Gaia catalogues with known gravity and runs the three families of estimator used in the dispute on them. A full-median estimator of the kind Chae uses turns a 20–30% residual triple population into an apparent boost γ = 1.08–1.13 in a purely Newtonian universe. Robust estimators recover γ ≈ 1.00–1.04 there, and all three recover γ ≥ 1.26 when a MOND boost of 1.4 is injected. In `arXiv:2608.24556v1`, applying those estimators to an 81,088-pair input file gave γ ≈ 1.05 and rejected γ = 1.4 at about 16σ, **but on 8 Sep 2026 the author withdrew that observational sky verdict after identifying the 81,088-pair file as Chae's Newtonian mock #5**. The paper also freezes a pre-registered analysis protocol for Gaia DR4 and does **not** mention QI.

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
- Input file described in v1 as Chae's (2024) public sample (81,088 pairs within 200 pc from El-Badry et al. 2021; fiducial cuts RUWE < 1.4, R_chance < 0.01, σ_ṽ < 0.10 leaving 41,760 pairs), **subsequently identified by the author (8 Sep 2026) as Chae's simulated Newtonian mock #5** (`Newton_dr3_MSMS_d200pc_5.csv`, Zenodo 10652994; the real Gaia DR3 catalogue is the 81,880-pair file in Zenodo 10986733).
- Generative model of Keplerian binaries plus hierarchical triples, validated against Pittordis et al. (2025) published statistics without tuning. The author notes the triple tail runs 10–14% heavier than PS25's, so the quoted pseudo-signal is an upper edge.

## Results & predictions
- *Withdrawn v1 sky claims (computed on the misidentified Newtonian mock #5; observational interpretation formally withdrawn on 8 Sep 2026):*
  - E2, 2–30 kau: γ = 1.045 [1.025, 1.068]; eccentricity-model systematic band 0.957–1.068.
  - E3 joint fit: γ = 1.05 [1.04, 1.07] with f_trip = 0.15; γ = 1.4 rejected at Δln L = 129 (≈ 16σ, statistical).
  - Deep-MOND bin (g_N < 0.3 a₀, N = 341): γ = 0.97 without and 1.11 ± 0.07 with the perspective correction (bracket ≈ 0.97–1.19).
  - Full-median readback on the same file: γ ≈ 1.12 (global) to 1.20 (deep).
- **Gaia DR4 protocol** (v1.0, 15 July 2026; retained with a dated 8 Sep 2026 status note): cuts, zones, estimators E2 (primary) and E3 (secondary), a mandatory eccentricity band and decision rules are fixed in advance, including a stop-and-publish rule and a declared grey zone. The author expects DR4 to give σ_stat(γ) ≲ 0.005, so estimator systematics will dominate; `STATUS_2026-09-08.md` states that the historical protocol "must not be cited as evidence that a decisive DR4 gravity test has already been validated."

## Figures
*Figure (local only): Fig. 1: pseudo-signal map; recovered γ against residual triple fraction for three estimators, under Newtonian truth (top) and MOND-EFE truth γ = 1.4 (bottom). Panel labels are in French in the original*

*Figure (local only): Fig. 3: recovered γ against internal Newtonian acceleration (estimator E2; plotted in v1 as Gaia DR3, input later identified as Newtonian mock #5)*

## Notable quotes
> "the divergence is manufactured by the residual-triple tail acting on full medians, not by gravity" (§8, p. 7)

> "the controversy is decidable" (abstract)

## Criticisms & responses
- Not peer-reviewed. Single author, no institutional affiliation. The author states that large language models were used throughout for scripts, scans, figures and literature summaries, and that all numbers are reproducible from the released code.
- Caveats the author lists: the per-pair eccentricities of Chae (2024) are prior-dependent and set the upper edge of the systematic band; the deep bin is small and sensitive to the perspective correction; only one triple-model family is used.
- The author did not audit any published pipeline line by line. The claim that Chae's analyses are full-median estimators affected this way is an inference from the synthetic tests.
- No response from Chae or Hernandez found (as of 27 Nov 2026).
- **Editorial (relevance to QI):** like Cookson et al., the paper frames its test around MOND+EFE (γ ≈ 1.4). Because v1's sky verdict was withdrawn over the mock-catalogue mix-up, this source supplies synthetic estimator diagnostics rather than an observational constraint on QI; see [A8](../../09-analysis/a8-gaia-dr4-wide-binaries/README.md) for the direct test on the real 81,880-pair Gaia DR3 catalogue ([wide-binaries](../../02-evidence/wide-binaries.md)).
- **Editorial (for A8):** accounting for the 8 Sep 2026 provenance correction, [A8](../../09-analysis/a8-gaia-dr4-wide-binaries/README.md) applies the E1/E2/E3 estimator framework and Newtonian validation gate to Chae's real 81,880-pair Gaia DR3 catalogue ([Zenodo 10986733](https://doi.org/10.5281/zenodo.10986733)) alongside McCulloch & Lucio (2019)'s exact QI equations and a QI-safe Gaia DR4 ADQL query ([ideas-and-tests](../../08-synthesis/ideas-and-tests.md)).

## Related
- Evidence: [wide-binaries](../../02-evidence/wide-binaries.md)
- Sources: [2026-chae-wide-binary-anomaly](../2026-chae-wide-binary-anomaly/README.md), [2026-cookson-wide-binary-quality](../2026-cookson-wide-binary-quality/README.md), [2023-chae-wide-binaries](../2023-chae-wide-binaries/README.md), [2023-banik-gaia-dr3-wide-binaries](../../03-criticism/2023-banik-gaia-dr3-wide-binaries/README.md), [2024-hernandez-wide-binary-review](../2024-hernandez-wide-binary-review/README.md)
