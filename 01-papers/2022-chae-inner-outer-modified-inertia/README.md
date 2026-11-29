---
title: "Distinguishing Dark Matter, Modified Gravity, and Modified Inertia with the Inner and Outer Parts of Galactic Rotation Curves"
authors: [Kyu-Hyun Chae]
year: 2022
type: paper
venue: "The Astrophysical Journal 941(1), 55"
doi: 10.3847/1538-4357/ac93fc
arxiv: 2207.11069
url: "https://doi.org/10.3847/1538-4357/ac93fc"
open_access: true
license: CC-BY-4.0
files: [paper.pdf, figures/fig-1-inner-outer-examples.png, figures/fig-6-inner-outer-rar-aqual.png, figures/fig-7-corner-inner-outer.png]
status: neutral
role: background
tags: [galaxy-rotation, sparc, mond, aqual, modified-inertia, dark-matter]
---

# Distinguishing Dark Matter, Modified Gravity, and Modified Inertia with the Inner and Outer Parts of Galactic Rotation Curves

**Citation:** Chae, K.-H. (2022). *Distinguishing Dark Matter, Modified Gravity, and Modified Inertia with the Inner and Outer Parts of Galactic Rotation Curves*. The Astrophysical Journal, 941(1), 55. https://doi.org/10.3847/1538-4357/ac93fc. Preprint: [arXiv:2207.11069](https://arxiv.org/abs/2207.11069) (`paper.pdf` is arXiv v4, 18 October 2022, CC BY 4.0).

**TL;DR:** Chae splits 152 SPARC rotation curves (3,097 points; no $\text{S/N} > 10$ cut) into visually separated rising inner parts (1,413 points) and quasi-flat outer parts (1,684 points across 108 galaxies). In MOND *modified inertia* (Milgrom 1994), circular orbits in any axisymmetric disc follow a single universal algebraic curve $g_{\rm obs} = g_{\rm bar}\,\nu(g_{\rm bar}/a_0)$, whereas in MOND *modified gravity* (AQUAL/QUMOND), non-spherical disc geometry depresses the inner rising part below the outer RAR even without an external field. Using MOND's simple interpolating function on fiducial SPARC mass models, Chae finds that inner points sit below outer points by $\approx 5\sigma$ in orthogonal residuals ($-0.031 \pm 0.004$ vs. $-0.010 \pm 0.002\text{ dex}$) and by $6.9\sigma$ in fitted shape parameter $\tilde{e}$ ($0.155 \pm 0.005$ vs. $0.078^{+0.010}_{-0.013}$), concluding this is inconsistent with current modified-inertia proposals while matching numerical AQUAL solutions. **QI is not mentioned**; because QI is a modified-inertia theory whose 2017 galaxy formula ([2017-mcculloch-galaxy-rotations-sparc](../2017-mcculloch-galaxy-rotations-sparc/README.md) Eq. 8) differs in transition shape from MOND's simple $\mu$, [A11](../../09-analysis/a11-inner-outer-mi/README.md) reruns this test directly with QI's equations.

## Key claims
- **Background observational/MOND study (not QI):** Tests three frameworks—$\Lambda$CDM hydrodynamical halo profiles (DC14, NIHAO, FIRE-2), AQUAL modified gravity, and algebraic modified inertia—using the inner rising vs. outer quasi-flat split of 152 SPARC galaxies ($Q \le 2$, $i_{\rm obs} \ge 30^\circ$, excluding `UGC06787`).
- Retains velocities with $\text{S/N} \le 10$ (469 points, mostly in inner rising curves) to preserve inner-curve leverage, propagating measurement and $\Upsilon_\star$ errors into orthogonal RAR likelihoods and Monte Carlo medians.
- **Against universal-curve modified inertia:** Fitting Chae & Milgrom (2022)'s outer-curve AQUAL formula (Eq. 6) as an empirical curve shape to stacked fiducial SPARC points yields $\tilde{e} = 0.078^{+0.010}_{-0.013}$, $a_0 = 1.199^{+0.023}_{-0.022} \times 10^{-10}\text{ m s}^{-2}$ for outer points vs. $\tilde{e} = 0.155 \pm 0.005$, $a_0 = 1.114^{+0.035}_{-0.034} \times 10^{-10}\text{ m s}^{-2}$ for inner points—a $6.9\sigma$ difference in $\tilde{e}$ under point-independent likelihoods.
- Orthogonal residuals relative to isolated MOND simple ($a_0 = 1.199 \times 10^{-10}\text{ m s}^{-2}$) have Gaussian-fitted mean $\mu = -0.010 \pm 0.002$ ($\sigma = 0.09\text{ dex}$) for outer points vs. $\mu = -0.031 \pm 0.004$ ($\sigma = 0.13\text{ dex}$) for inner points ($\approx 5\sigma$ offset), matching numerical axisymmetric AQUAL disc solutions ($\mu = -0.009 \pm 0.002$ outer, $-0.041 \pm 0.003$ inner).
- The inner–outer offset persists in 111 bulgeless galaxies with $L_{[3.6]} < 10^{11}\,L_\odot$, in pure-disc galaxies possessing both inner and outer parts (607 inner vs. 680 outer points: $\tilde{e} = 0.140 \pm 0.008$ vs. $0.069^{+0.010}_{-0.014}$ at fixed $a_0 = 1.20$, $5.5\sigma$), and in 29 gas-dominated galaxies ($M_{\rm gas} \ge 2.2\,M_\star$, $40^\circ \le i < 80^\circ$; 336 inner points give $\tilde{e} = 0.155 \pm 0.005$).
- Bayesian MCMC fits of DC14, NIHAO, and FIRE-2 dark-matter halos produce $20\text{–}30\%$ wider RAR scatter than observed and deviate systematically in running $\Delta_\perp$ medians.

## Key equations
Azimuthally averaged outer-disc AQUAL EFE formula (Eq. 6; from Chae & Milgrom 2022; Eq. 5 in the paper is the AQUAL field equation $\nabla \cdot [\mu \nabla\Phi] = 4\pi G\rho_{\rm bar}$), used both as the outer AQUAL model and as a two-parameter $(a_0, \tilde{e})$ curve-shape diagnostic on inner vs. outer points:
$$g_{\rm MOND} = g_{\rm bar}\,\nu(y_{1.1})\left[1 + \tanh\!\left(\frac{1.1\,e_{\rm N}}{g_{\rm bar}/a_0}\right)^{1.2}\frac{\hat{\nu}(y_{1.1})}{3}\right], \qquad y_{1.1} \equiv \sqrt{\left(\frac{g_{\rm bar}}{a_0}\right)^2 + (1.1\,e_{\rm N})^2}$$
where $\tilde{e} \equiv \sqrt{e_{\rm N}}$, $\nu(y) = \frac{1}{2} + \sqrt{\frac{1}{4} + y^{-1}}$, and $\hat{\nu}(y) \equiv d\ln\nu(y)/d\ln y$.

Orthogonal-distance curve-fit log-likelihood (Eq. 7) on $(u_i, v_i) = (\log_{10} g_{{\rm bar},i}, \log_{10} g_{{\rm obs},i})$:
$$\ln \mathcal{L}_{\rm curve\text{-}fit} = -\frac{1}{2}\sum_i \left[\frac{\Delta_{\perp,i}^2}{s_\theta^2 \sigma_{u_i}^2 + c_\theta^2 \sigma_{v_i}^2} + \ln\!\left(2\pi(s_\theta^2 \sigma_{u_i}^2 + c_\theta^2 \sigma_{v_i}^2)\right)\right]$$

## Data used
- 152 SPARC galaxies ($Q = 1, 2$; $i_{\rm obs} \ge 30^\circ$; excluding `UGC06787`), providing 3,097 positive-velocity points at SPARC fiducial $\Upsilon_{\rm disk} = 0.5$, $\Upsilon_{\rm bulge} = 0.7$, $\Upsilon_{\rm gas} = 1.33$ (1.36 in AQUAL mass models).
- Visual inner/outer split at transition radius $R_{\rm turn}$ (median $2.6\,R_d$): 108 galaxies have an outer quasi-flat region (1,684 outer points) and 44 rise to their last measured point (contributing to 1,413 total inner points). No machine-readable $R_{\rm turn}$ table was published with the article.

## Results & predictions
- Stacked $(a_0, \tilde{e})$ posterior fits (152 galaxies):
  - Outer (1,684 pts): $a_0 = 1.199^{+0.023}_{-0.022} \times 10^{-10}\text{ m s}^{-2}$, $\tilde{e} = 0.078^{+0.010}_{-0.013}$.
  - Inner (1,413 pts): $a_0 = 1.114^{+0.035}_{-0.034} \times 10^{-10}\text{ m s}^{-2}$, $\tilde{e} = 0.155 \pm 0.005$ ($6.9\sigma$ shift in $\tilde{e}$).
- Chae notes (§4, p. 12) that Sanders (2019)'s gas-dominated inner curves appeared visually consistent with MOND's *standard* interpolating function $\mu(x) = x/\sqrt{1+x^2}$ because the standard IF predicts lower $g_{\rm obs}$ than the simple IF at $0.1 \lesssim g_{\rm bar}/a_0 \lesssim 10$.

## Figures
![Fig. 1 — Visual separation of SPARC rotation curves into rising inner (red) and quasi-flat outer (blue) segments for three galaxies with outer plateaus (UGC 06786, NGC 5055, F568-V1) and three rising to their last measured point (ESO 079-G014, F568-3, UGC 05414). Rendered PDF p. 3.](figures/fig-1-inner-outer-examples.png)

![Fig. 6 — Inner and outer SPARC rotation-curve segments on the acceleration plane compared with AQUAL numerical simulations (A), orthogonal-residual histograms relative to algebraic MOND simple (B), and running orthogonal-residual medians across x_0 (C). Rendered PDF p. 10.](figures/fig-6-inner-outer-rar-aqual.png)

![Fig. 7 — Posterior contours of e-tilde and a_0 from fitting Eq. 6 to all points, outer points only, and inner points only across 152 SPARC galaxies. Rendered PDF p. 11.](figures/fig-7-corner-inner-outer.png)

## Notable quotes
> "Taken at face value there is a $6.9\sigma$ difference between the inner and outer parts on an acceleration plane which would be inconsistent with current proposals of modified inertia." (p. 1, Abstract)

> "For modified inertia, no modeling or simulation is performed. Modified inertia is simply tested by comparing the SPARC data points of the inner parts with those of the outer parts on the acceleration plane." (p. 5)

## Criticisms & responses
- **Methodological assumptions in the $6.9\sigma$ figure:**
  1. *Point-level independence:* Equation 7 treats all 3,097 points as statistically independent, even though shared distance, inclination, $\Upsilon_\star$, beam-smearing, and non-circular motion errors correlate all points within a galaxy ([2023-desmond-underlying-rar](../2023-desmond-underlying-rar/README.md)).
  2. *No per-galaxy nuisance fitting for modified inertia:* Unlike the $\Lambda$CDM and 65-galaxy AQUAL comparisons, Chae evaluates modified inertia only on unadjusted fiducial SPARC coordinates ($\Upsilon_{\rm disk}=0.5$, $\Upsilon_{\rm bulge}=0.7$, $D=D_{\rm obs}$, $i=i_{\rm obs}$).
  3. *Interpolating-function and non-circular-orbit scope:* Chae tests MOND's *simple* function, and Milgrom (1994; 2022, *PRD* 106, 064060, arXiv:2208.07073) stresses that modified inertia guarantees a universal algebraic RAR *only* for exact circular orbits, with non-circular/epicyclic motions or radial inflow modifying the effective inertia non-locally.
- **Relevance to QI (editorial; tested in [A11](../../09-analysis/a11-inner-outer-mi/README.md)):** No reply from McCulloch to Chae (2022) was found. QI modifies inertia rather than gravity, and McCulloch (2017) applies a single algebraic curve $g_{\rm pred} = g_{\rm bar}\sqrt{1 + 2c^2/(g_{\rm bar}\Theta)}$ (Eq. 8) across SPARC. Crucially, QI's Eq. 8 has a sharper intermediate transition than MOND's simple function (lying between simple and standard $\mu$), *but* any single-valued function $f(g_{\rm bar})$ predicts identical $g_{\rm obs}$ for inner and outer points at the *same* $g_{\rm bar}$. [A11](../../09-analysis/a11-inner-outer-mi/README.md) tests both whether QI's Eq. 8 reduces the global inner–outer offset and whether inner and outer curves still separate at matched $g_{\rm bar}$ and after [A1b](../../09-analysis/a1b-sparc-per-galaxy/README.md) per-galaxy nuisance refits.

## Related
- Evidence: [galaxy-rotation](../../02-evidence/galaxy-rotation.md), [derivation](../../02-evidence/derivation.md)
- Analyses: [A1](../../09-analysis/a1-sparc-rar-refit/README.md), [A1b](../../09-analysis/a1b-sparc-per-galaxy/README.md), [A2b](../../09-analysis/a2b-derivation-trace/README.md), [A11](../../09-analysis/a11-inner-outer-mi/README.md), [A12](../../09-analysis/a12-sparc-efe/README.md)
- Sources: [2017-mcculloch-galaxy-rotations-sparc](../2017-mcculloch-galaxy-rotations-sparc/README.md), [2012-mcculloch-galactic-scales](../2012-mcculloch-galactic-scales/README.md), [2020-chae-sparc-external-field](../2020-chae-sparc-external-field/README.md), [2021-chae-efe-cosmic-environment](../2021-chae-efe-cosmic-environment/README.md), [2023-desmond-underlying-rar](../2023-desmond-underlying-rar/README.md)
