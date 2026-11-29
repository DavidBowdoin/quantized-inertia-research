---
title: "The underlying radial acceleration relation"
authors: [Harry Desmond]
year: 2023
type: paper
venue: "Monthly Notices of the Royal Astronomical Society 526(3), 3342–3351"
doi: 10.1093/mnras/stad2762
arxiv: 2303.11314
url: "https://doi.org/10.1093/mnras/stad2762"
open_access: true
license: CC-BY-4.0
files: [paper.pdf, figures/fig-1-underlying-rar.png, figures/fig-3-4-residuals-priors.png]
status: neutral
role: background
tags: [galaxy-rotation, sparc, mond, external-field-effect, bayesian]
---

# The underlying radial acceleration relation

**Citation:** Desmond, H. (2023). *The underlying radial acceleration relation*. Monthly Notices of the Royal Astronomical Society, 526(3), 3342–3351. https://doi.org/10.1093/mnras/stad2762. Preprint: [arXiv:2303.11314](https://arxiv.org/abs/2303.11314) (`paper.pdf` is arXiv v2, 5 October 2023, CC BY 4.0).

**TL;DR:** Using Hamiltonian Monte Carlo (`numpyro` NUTS, up to 915 parameters), Desmond jointly infers global RAR parameters ($a_0$, intrinsic scatter $\sigma_{\rm int}$, and optional external field $e_{\rm N}$) simultaneously with all per-galaxy nuisance parameters ($D, i, L_{3.6}, \Upsilon_{\rm disk}, \Upsilon_{\rm bulge}, \Upsilon_{\rm gas}$) across 147 SPARC galaxies (2,696 points). He finds $a_0 = (1.19 \pm 0.04\text{ stat} \pm 0.09\text{ sys}) \times 10^{-10}\text{ m s}^{-2}$, a tiny underlying scatter $\sigma_{\rm int} = (0.034 \pm 0.001\text{ stat} \pm 0.001\text{ sys})\text{ dex}$ (consistent with zero if baryonic velocity profiles carry 10% 3D-geometry errors), and **only weak evidence for the external field effect** (global $e_{\rm N}$ is disfavoured by BIC, and per-galaxy $e_{\rm N}$ improves likelihood only under informative cosmic-web priors while incurring a large BIC penalty). **QI is not mentioned**; this provides a key benchmark for [A12](../../09-analysis/a12-sparc-efe/README.md).

## Key claims
- **Background observational/MOND study (not QI):** Treats galaxy distance, inclination, luminosity, and mass-to-light uncertainties properly as correlated galaxy-level systematic parameters coupled to global RAR parameters rather than uncorrelated point-level scatter or uncoupled per-galaxy fits.
- Infers $a_0 = 1.070^{+0.032}_{-0.031} \times 10^{-10}\text{ m s}^{-2}$ (with $\sigma_{\rm int} = 0.035 \pm 0.001\text{ dex}$, no EFE) up to $1.236^{+0.043}_{-0.041} \times 10^{-10}\text{ m s}^{-2}$ (with max-clustering EFE prior, due to positive $a_0\text{–}e_{\rm N}$ degeneracy).
- **Weak EFE evidence:** With a uniform global prior, $\langle e_{\rm N} \rangle = 0.0017^{+0.0009}_{-0.0010}$ ($\Delta\ln\hat{L} = -1$, $\Delta\text{BIC} = +9$ relative to scatter + no-EFE). Sampling 147 per-galaxy $e_{\rm N}$ values with [Chae et al. (2021)](../2021-chae-efe-cosmic-environment/README.md)'s max-clustering prior raises $\ln\hat{L}$ by $+32$ but worsens $\ln\hat{P}$ by $-161$ and $\Delta\text{BIC}$ by $+1,097$ relative to scatter + no-EFE.
- Notes that small non-circular orbit deviations in modified inertia could account for $\sigma_{\rm int} \approx 0.034\text{ dex}$, and cautions that Chae & Milgrom (2022)'s outer-curve AQUAL formula was applied across full rotation curves.

## Key equations
Joint Gaussian likelihood in $\log_{10} g_{\rm obs}$ after conditioning on sampled galaxy parameters $\vec{p}$ (Eqs. 10–13, 16):
$$\mathcal{L}(d \mid \vec{p}) = \prod_j \frac{1}{\sqrt{2\pi \sigma_{{\rm tot},j}^2}} \exp\!\left[-\frac{(\log_{10} g_{{\rm obs},j} - \log_{10} g_{{\rm obs},j}^{\rm pred})^2}{2\sigma_{{\rm tot},j}^2}\right], \qquad \sigma_{{\rm tot},j}^2 = \delta\log_{10}(g_{{\rm obs},j})^2 + \sigma_{\rm int}^2 + \left(\frac{d\log_{10} g_{\rm obs}^{\rm pred}}{d\log_{10} g_{\rm bar}}\right)^2 \delta\log_{10}(g_{{\rm bar},j})^2$$

## Data used
- 147 SPARC galaxies ($Q < 3$, $i \ge 30^\circ$, $\delta V_{\rm obs}/V_{\rm obs} \le 0.10$; 2,696 points, 31 with bulges).
- Baryonic environmental external-field priors $e_{\rm N,env}$ for 90 SDSS galaxies from [Chae et al. (2021)](../2021-chae-efe-cosmic-environment/README.md) (remaining 57 assigned sample median with $2\times$ median log-uncertainty).

## Results & predictions
- Model comparison relative to `No scatter, no EFE`:
  - `Scatter, no EFE`: $a_0 = 1.070^{+0.032}_{-0.031}$, $\sigma_{\rm int} = 0.035 \pm 0.001\text{ dex}$, $\Delta\ln\hat{L} = +2020$, $\Delta\text{BIC} = -4032$ (**overall BIC winner**).
  - `Scatter, global EFE`: $a_0 = 1.077^{+0.033}_{-0.032}$, $e_{\rm N} = 0.0017^{+0.0009}_{-0.0010}$, $\Delta\ln\hat{L} = +2019$, $\Delta\text{BIC} = -4023$.
  - `Scatter, max-clustering EFE`: $a_0 = 1.236^{+0.043}_{-0.041}$, $\sigma_{\rm int} = 0.033 \pm 0.001\text{ dex}$, $\Delta\ln\hat{L} = +2052$, $\Delta\text{BIC} = -2935$.

## Figures
![Fig. 1 — The underlying SPARC RAR transformed to median posterior galaxy parameters (blue) with Simple IF fit and 2σ band (red), compared against the unadjusted fiducial SPARC RAR (faded grey). Rendered PDF p. 3.](figures/fig-1-underlying-rar.png)

![Figs. 3 & 4 — Normalised posterior-minus-prior parameter pulls (top) and prior versus posterior fractional parameter uncertainties (bottom) across 147 SPARC galaxies. Rendered PDF p. 8.](figures/fig-3-4-residuals-priors.png)

## Notable quotes
> "My work does not resolve this issue: there is weak evidence for a positive average external field strength across the sample, while inferring it galaxy-by-galaxy with a prior from independent measurements of environment improves the likelihood but is not favoured by the Bayesian information criterion." (p. 9)

> "An important caveat is that the fitting formula I use (Eq. 7) was only designed for the outer regions of rotation curves (Chae & Milgrom 2022)—while I am applying it to them in their entirety—and is only valid within the AQUAL model." (p. 9)

## Criticisms & responses
- **Inner vs. outer curve caveat (self-noted by Desmond):** Applying an outer-disc EFE formula to full rotation curves conflates inner disc-geometry deviations ([2022-chae-inner-outer-modified-inertia](../2022-chae-inner-outer-modified-inertia/README.md)) with outer environmental downturns—motivating [A12](../../09-analysis/a12-sparc-efe/README.md)'s focus on **outer** rotation-curve residuals.
- **Symbolic regression comparison:** Desmond, Bartlett & Ferreira (2023, *MNRAS* 521, 1817) find via Exhaustive Symbolic Regression that functions flattening at low $g_{\rm bar}$ compress SPARC efficiently, though without marginalising per-galaxy parameters.
- **Relevance to QI (editorial):** Desmond's finding that SPARC alone provides only weak evidence for the EFE once galaxy nuisance parameters and intrinsic scatter are coupled means Chae et al. (2020, 2021)'s claimed EFE detection is not an open-and-shut refutation of no-EFE theories like QI; [A12](../../09-analysis/a12-sparc-efe/README.md) tests QI's outer residuals directly against $e_{\rm N,env}$.

## Related
- Evidence: [galaxy-rotation](../../02-evidence/galaxy-rotation.md)
- Analyses: [A1](../../09-analysis/a1-sparc-rar-refit/README.md), [A1b](../../09-analysis/a1b-sparc-per-galaxy/README.md), [A12](../../09-analysis/a12-sparc-efe/README.md)
- Sources: [2020-chae-sparc-external-field](../2020-chae-sparc-external-field/README.md), [2021-chae-efe-cosmic-environment](../2021-chae-efe-cosmic-environment/README.md), [2022-chae-inner-outer-modified-inertia](../2022-chae-inner-outer-modified-inertia/README.md), [2023-stiskalek-desmond-rar-fundamentality](../2023-stiskalek-desmond-rar-fundamentality/README.md)
