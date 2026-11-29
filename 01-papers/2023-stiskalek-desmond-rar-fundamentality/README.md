---
title: "On the fundamentality of the radial acceleration relation for late-type galaxy dynamics"
authors: [Richard Stiskalek, Harry Desmond]
year: 2023
type: paper
venue: "Monthly Notices of the Royal Astronomical Society 525(4), 6130–6145"
doi: 10.1093/mnras/stad2675
arxiv: 2305.19978
url: "https://doi.org/10.1093/mnras/stad2675"
open_access: true
license: CC-BY-4.0
files: [paper.pdf, figures/fig-2-3-partial-correlations.png, figures/fig-4-5-rar-loss.png]
status: neutral
role: background
tags: [galaxy-rotation, sparc, mond, external-field-effect, machine-learning]
---

# On the fundamentality of the radial acceleration relation for late-type galaxy dynamics

**Citation:** Stiskalek, R., & Desmond, H. (2023). *On the fundamentality of the radial acceleration relation for late-type galaxy dynamics*. Monthly Notices of the Royal Astronomical Society, 525(4), 6130–6145. https://doi.org/10.1093/mnras/stad2675. Preprint: [arXiv:2305.19978](https://arxiv.org/abs/2305.19978) (`paper.pdf` is arXiv v2, 18 September 2023, CC BY 4.0).

**TL;DR:** Using Kendall partial correlations and machine-learning regressors (neural networks, Extra-Trees, XGBoost) evaluated on 10,000 galaxy-level train–test splits of 147 SPARC galaxies (2,696 points), Stiskalek & Desmond test whether any secondary galaxy or environmental variable—including [Chae et al. (2021)](../2021-chae-efe-cosmic-environment/README.md)'s external gravitational field $e_{\rm N}$—improves predictions of $g_{\rm obs}$ beyond $g_{\rm bar}$ alone. Although $e_{\rm N}$ shows the largest raw Kendall partial correlation ($\tau(g_{\rm obs}, e_{\rm N} \mid g_{\rm bar}) \approx -0.2$, $\sim 2\sigma$ relative to mocks), neither analytic EFE functions nor ML regressors improve out-of-sample test loss when $e_{\rm N}$ or any other feature is added. **QI is not mentioned.**

## Key claims
- **Background observational/statistical study (not QI):** Tests two criteria for whether the RAR is the unique fundamental 1D dynamical relation in SPARC discs: (1) absence of statistically significant residual correlations with secondary galaxy/environmental properties, and (2) superiority over all other $V_{\rm obs}^\alpha / r^\beta$ projections.
- Across 11 candidate secondary features ($r/R_{\rm eff}$, $\Sigma_{\rm disk}$, $\Sigma_{\rm bulge}$, $\Sigma_{\rm tot}$, $D$, $i$, $L_{3.6}$, $R_{\rm eff}$, $M_{\rm HI}$, $T$, $e_{\rm N}$), all Kendall partial correlations $\tau(g_{\rm obs}, x_k \mid g_{\rm bar})$ are consistent within $\sim 2\sigma$ with mock SPARC realisations having no secondary dependence.
- The strongest partial correlation in SPARC is $\tau(g_{\rm obs}, e_{\rm N} \mid g_{\rm bar}) \approx -0.2$ ($\sim 2\sigma$), in the negative direction predicted by MOND's EFE, but realistic SPARC distance, inclination, and $\delta V_{\rm obs}$ errors wash out mock EFE signals of Chae et al. (2021)'s amplitude toward $\tau \approx 0$.
- Under 60%/40% galaxy-level train–test splits, `Simple IF + EFE` no longer outperforms the 1-parameter `RAR IF` (which is weakly preferred on average), and adding $e_{\rm N}$ to Extra-Trees slightly *worsens* held-out loss ($0.912 \pm 0.152$ vs. $0.894 \pm 0.152$ for $g_{\rm bar}$ alone).

## Key equations
Profile negative log-likelihood loss per rotation-curve observation $(x, y) = (\log_{10} g_{\rm bar}, \log_{10} g_{\rm obs})$ propagating independent-variable uncertainty (Eqs. 9–10):
$$\mathcal{L}(x, y \mid I) = \frac{1}{2}\frac{(y - f(x))^2}{\sigma_y^2 + \sigma_x^2 \left.\frac{df}{dx}\right|_x^2}$$

## Data used
- 147 SPARC galaxies ($Q < 3$, $i \ge 30^\circ$, $\delta V_{\rm obs}/V_{\rm obs} \le 0.10$; 2,696 points).
- Baryonic external field $e_{\rm N}$ (max clustering) for 90 SDSS galaxies from [Chae et al. (2021)](../2021-chae-efe-cosmic-environment/README.md), with the remaining 57 imputed to the measured median for ML feature matrices.

## Results & predictions
- Out-of-sample Extra-Trees test loss $\mathcal{L}_0$: $g_{\rm bar}$ alone gives $0.894 \pm 0.152$ (best); $g_{\rm bar} + i$ gives $0.910 \pm 0.149$; $g_{\rm bar} + e_{\rm N}$ gives $0.912 \pm 0.152$; $g_{\rm bar} + r$ gives $0.920 \pm 0.163$.
- Conclude that SPARC equilibrium in-plane radial kinematics are statistically accounted for by a 1D $g_{\rm obs}(g_{\rm bar})$ relation without statistically significant environmental augmentation.

## Figures
![Figs. 2 & 3 — Kendall partial correlation coefficients of RAR residuals with galaxy/environmental properties compared against mock distributions (top), and attenuation of mock τ(g_obs, e_N | g_bar) by SPARC uncertainties (bottom). Rendered PDF p. 8.](figures/fig-2-3-partial-correlations.png)

![Figs. 4 & 5 — Analytic and ML fits to the SPARC RAR (left/top) and held-out galaxy-split test loss distributions comparing RAR IF, Simple IF + EFE, and ML regressors with g_bar only vs. all features (bottom). Rendered PDF p. 9.](figures/fig-4-5-rar-loss.png)

## Notable quotes
> "However, when performing test-train splits the Simple IF + EFE no longer outperforms the RAR IF (Fig. 5), and none of our regressors can utilize $e_{\rm N}$ to improve the prediction of $g_{\rm obs}$ (shown for the ET regressor in Fig. 6). We therefore do not find significant evidence for the EFE, and conclude that better data is required to establish the validity or breakdown of the strong equivalence principle in galaxy RCs." (p. 13)

## Criticisms & responses
- **Imputation & full-curve scope:** Filling missing $e_{\rm N}$ with the sample median for 57 non-SDSS galaxies dilutes environmental leverage in the 147-galaxy ML matrix, and pooling all radii mixes high-$g_{\rm bar}$ inner points (where EFE is negligible) with low-$g_{\rm bar}$ outer points. In [A12](../../09-analysis/a12-sparc-efe/README.md) we restrict un-imputed tests strictly to the measured quality-cut SDSS sample ($N = 93/109$, with $80\text{–}82$ reaching $x_0 < -10.6$) and isolate low-acceleration outer rotation-curve residuals directly.
- **Relevance to QI (editorial):** Supports the view that SPARC does not establish a predictive environmental dependence beyond a single $g_{\rm obs}(g_{\rm bar})$ relation—consistent with QI's zero-EFE prediction—while simultaneously showing via Fig. 3 that SPARC measurement noise can also mask a weak MOND-level EFE.

## Related
- Evidence: [galaxy-rotation](../../02-evidence/galaxy-rotation.md)
- Analyses: [A1](../../09-analysis/a1-sparc-rar-refit/README.md), [A1b](../../09-analysis/a1b-sparc-per-galaxy/README.md), [A11](../../09-analysis/a11-inner-outer-mi/README.md), [A12](../../09-analysis/a12-sparc-efe/README.md)
- Sources: [2020-chae-sparc-external-field](../2020-chae-sparc-external-field/README.md), [2021-chae-efe-cosmic-environment](../2021-chae-efe-cosmic-environment/README.md), [2022-chae-inner-outer-modified-inertia](../2022-chae-inner-outer-modified-inertia/README.md), [2023-desmond-underlying-rar](../2023-desmond-underlying-rar/README.md)
