---
title: "Testing the Strong Equivalence Principle. II. Relating the External Field Effect in Galaxy Rotation Curves to the Large-Scale Structure of the Universe"
authors: [Kyu-Hyun Chae, Harry Desmond, Federico Lelli, Stacy S. McGaugh, James M. Schombert]
year: 2021
type: paper
venue: "The Astrophysical Journal 921(2), 104"
doi: 10.3847/1538-4357/ac1bba
arxiv: 2109.04745
url: "https://doi.org/10.3847/1538-4357/ac1bba"
open_access: true
license: CC-BY-4.0
files: [paper.pdf, figures/fig-3-etilde-cylindrical-radius.png, figures/fig-7-etilde-vs-env.png]
status: neutral
role: background
tags: [galaxy-rotation, sparc, mond, external-field-effect, large-scale-structure]
---

# Testing the Strong Equivalence Principle. II. Relating the External Field Effect in Galaxy Rotation Curves to the Large-Scale Structure of the Universe

**Citation:** Chae, K.-H., Desmond, H., Lelli, F., McGaugh, S. S., & Schombert, J. M. (2021). *Testing the Strong Equivalence Principle. II. Relating the External Field Effect in Galaxy Rotation Curves to the Large-Scale Structure of the Universe*. The Astrophysical Journal, 921(2), 104. https://doi.org/10.3847/1538-4357/ac1bba. Preprint: [arXiv:2109.04745](https://arxiv.org/abs/2109.04745) (`paper.pdf` is arXiv v1, 10 September 2021, CC BY 4.0).

**TL;DR:** Replacing Paper I's $\Lambda$CDM halo-based external-field proxy with a direct census of observed baryons (NASA-Sloan Atlas, Karachentsev Local Volume, 2M++, and MCXC X-ray clusters), Chae et al. compute the Newtonian external gravitational field $e_{\rm N,env} = g_{\rm Ne,env}/a_0$ for 109 SPARC galaxies inside the SDSS footprint under "max clustering" and "no clustering" missing-baryon models. Comparing with MCMC rotation-curve fits ($\tilde{e}_{\rm fit} = e_{\rm N,fit}/\sqrt{|e_{\rm N,fit}|}$) across 143 low-acceleration SPARC galaxies, they match the overall median and large-scale radial modulation (voids vs. CfA2 Great Wall / Perseus–Pisces), while finding a weak galaxy-by-galaxy linear correlation ($r = 0.057$ across 90 SDSS galaxies) consistent with observational noise. **QI is not mentioned**; Appendix B supplies the environmental field tables used in [A12](../../09-analysis/a12-sparc-efe/README.md).

## Key claims
- **Background observational/MOND study (not QI):** Parameterizes outer rotation-curve decline directly by the *Newtonian* external field $e_{\rm N} \equiv g_{\rm Ne}/a_0$ ($a_0 = 1.2 \times 10^{-10}\text{ m s}^{-2}$), which sums linearly over surrounding baryonic structures without assuming $\Lambda$CDM dark-matter halos.
- Among 143 SPARC galaxies reaching low acceleration ($x_{0,3} < -10.6$), the median fitted parameter is $\langle \tilde{e}_{\rm fit} \rangle = 0.053^{+0.008}_{-0.012}$ ($\langle e_{\rm N} \rangle \simeq 0.0028$), with 97/143 positive ($4.1\sigma$ binomial).
- Northern-sky SPARC galaxies in an underdense cylindrical ring ($22 < R < 45\text{ Mpc}$) give $\langle \tilde{e}_{\rm fit} \rangle = 0.016^{+0.015}_{-0.027}$ (consistent with zero), whereas galaxies at $R > 45\text{ Mpc}$ near the CfA2 Great Wall and Perseus–Pisces supercluster give $\langle \tilde{e}_{\rm fit} \rangle = 0.103^{+0.030}_{-0.008}$.
- For the 90 low-acceleration SPARC galaxies in the SDSS footprint, $\tilde{e}_{\rm fit}$ agrees in median and distance trend with the "max clustering" baryonic census ($\tilde{e}_{\rm env,max} \approx 0.071$ vs. $\tilde{e}_{\rm env,no} \approx 0.025$ for unclustered missing baryons; editorial check from Table 3), though individual galaxy-by-galaxy Pearson correlation is small ($r = 0.057$) because individual $\tilde{e}_{\rm fit}$ uncertainties ($\sim 0.05$) exceed environmental variation.

## Key equations
One-dimensional QUMOND/AQUAL EFE function (Eq. 2), with $y \equiv g_{\rm N}/a_0$, $C_{e_{\rm N}} \equiv \sqrt{1 + |e_{\rm N}|/4}$, $D_{e_{\rm N}}(y) \equiv 1 + |e_{\rm N}|/y$:
$$\nu_{e_{\rm N}}(y) = \frac{1}{2} + \sqrt{\frac{1}{4} D_{e_{\rm N}}^2(y) + \frac{D_{e_{\rm N}}(y)}{y}} - \frac{e_{\rm N}}{\sqrt{|e_{\rm N}|}}\frac{C_{e_{\rm N}}}{y}, \qquad \tilde{e} \equiv \frac{e_{\rm N}}{\sqrt{|e_{\rm N}|}}$$

## Data used
- 162 SPARC galaxies ($Q \le 2$, excluding warped `UGC06787`; including 10 galaxies with $i_{\rm obs} < 30^\circ$), narrowed to 143 galaxies with third-lowest projected acceleration $x_{0,3} < -10.6$ (Appendix B, Table 2).
- Baryonic large-scale structure census (NSA $D < 500\text{ Mpc}$, Karachentsev $D < 11\text{ Mpc}$, MCXC clusters, plus mock faint galaxies and external uniform grid), yielding $\log_{10} e_{\rm N,env}$ for 109 SPARC galaxies in the SDSS footprint under "max clustering" and "no clustering" (Appendix B, Table 3).

## Results & predictions
- Sample medians: $\langle \tilde{e}_{\rm fit} \rangle = 0.044^{+0.012}_{-0.009}$ ($N = 162$) and $0.053^{+0.008}_{-0.012}$ ($N = 143$, $x_{0,3} < -10.6$).
- Cylindrical-radius bins ($N = 126$, $\delta > 0^\circ$, §4.1 & Fig. 3): $R < 22\text{ Mpc}$ ($0.053^{+0.011}_{-0.013}$, $N = 96$), $22 < R < 45\text{ Mpc}$ ($0.016^{+0.015}_{-0.027}$ in text / $0.016^{+0.013}_{-0.027}$ on Fig. 3, $N = 11$), $R > 45\text{ Mpc}$ ($0.103^{+0.030}_{-0.008}$, $N = 19$).
- Direct galaxy-by-galaxy correlation ($N = 90$ in SDSS with $x_{0,3} < -10.6$, using the mean of `max clustering` and `no clustering` for $\tilde{e}_{\rm env}$, §4.2 & Fig. 9): Pearson $r(\tilde{e}_{\rm env}, \tilde{e}_{\rm fit}) = 0.057$ ($p = 0.27$ of lower $r$ in noisy MOND mocks).

## Figures
![Fig. 3 — Rotation-curve fitted external field parameter e-tilde versus northern-sky cylindrical radius R for 126 SPARC galaxies, showing near-zero median in the 22–45 Mpc underdense zone and elevated median beyond 45 Mpc. Rendered PDF p. 9.](figures/fig-3-etilde-cylindrical-radius.png)

![Fig. 7 — Comparison of rotation-curve fitted e-tilde (black dots and red distance-bin medians) with independent baryonic large-scale-structure estimates e-tilde_env (blue band spanning no-clustering to max-clustering) across 90 SDSS SPARC galaxies. Rendered PDF p. 12.](figures/fig-7-etilde-vs-env.png)

## Notable quotes
> "Regardless of the precise error model, it is clear that the theoretically expected correlation between $\tilde{e}_{\rm fit}$ and $\tilde{e}_{\rm env}$ values of individual galaxies cannot be directly inferred given the current observational uncertainties." (p. 11)

> "In particular, $\tilde{e}_{\rm fit}$ is well matched with $\tilde{e}_{\rm env}$ when the missing baryons needed to bring the local baryon density into agreement with Big Bang Nucleosynthesis ($\Omega_b h^2 = 0.022$, Cooke et al. 2018) are strongly clustered with galaxies and galaxy clusters." (pp. 12–13)

## Criticisms & responses
- **Distance-confounding & $\Lambda$CDM environment critique (Paranjape & Sheth 2022, *MNRAS* 517, 130):** Point out that galaxy selection, distance errors ($R > 45\text{ Mpc}$ galaxies are predominantly Hubble-flow spirals), and halo assembly bias in $\Lambda$CDM create environmental trends without SEP violation, and that individual galaxy-by-galaxy correlation ($r = 0.057$) is statistically indistinguishable from zero.
- **Desmond (2023) & Stiskalek & Desmond (2023):** Using these exact Table 3 $e_{\rm N,env}$ values in joint 915-parameter HMC fits ([2023-desmond-underlying-rar](../2023-desmond-underlying-rar/README.md)) and machine-learning out-of-sample tests ([2023-stiskalek-desmond-rar-fundamentality](../2023-stiskalek-desmond-rar-fundamentality/README.md)), find that $e_{\rm N,env}$ is disfavoured by BIC when per-galaxy parameters are counted and fails to reduce held-out test loss.
- **Relevance to QI (editorial):** Table 3 provides the primary independent baryonic external-field catalogue for [A12](../../09-analysis/a12-sparc-efe/README.md). Notice that already in Chae et al.'s own MOND fits, the galaxy-by-galaxy linear correlation with environment is $r = 0.057$—highlighting why testing outer-curve QI and MOND residuals directly against $e_{\rm N,env}$ (and separating TRGB/Cepheid distances from Hubble-flow distances at $D > 45\text{ Mpc}$) is essential.

## Related
- Evidence: [galaxy-rotation](../../02-evidence/galaxy-rotation.md), [wide-binaries](../../02-evidence/wide-binaries.md), [dwarf-galaxies](../../02-evidence/dwarf-galaxies.md)
- Analyses: [A1b](../../09-analysis/a1b-sparc-per-galaxy/README.md), [A12](../../09-analysis/a12-sparc-efe/README.md)
- Sources: [2020-chae-sparc-external-field](../2020-chae-sparc-external-field/README.md), [2022-chae-inner-outer-modified-inertia](../2022-chae-inner-outer-modified-inertia/README.md), [2023-desmond-underlying-rar](../2023-desmond-underlying-rar/README.md), [2023-stiskalek-desmond-rar-fundamentality](../2023-stiskalek-desmond-rar-fundamentality/README.md)
