---
title: "Testing the Strong Equivalence Principle: Detection of the External Field Effect in Rotationally Supported Galaxies"
authors: [Kyu-Hyun Chae, Federico Lelli, Harry Desmond, Stacy S. McGaugh, Pengfei Li, James M. Schombert]
year: 2020
type: paper
venue: "The Astrophysical Journal 904(1), 51 (Erratum: ApJ 910(1), 81, 2021)"
doi: 10.3847/1538-4357/abbb96
arxiv: 2009.11525
url: "https://doi.org/10.3847/1538-4357/abbb96"
open_access: true
license: arXiv-nonexclusive
files: [paper.pdf, figures/fig-2-golden-control-rcs.png, figures/fig-3-rar-efe-residuals.png]
status: neutral
role: background
tags: [galaxy-rotation, sparc, mond, external-field-effect, equivalence-principle]
---

# Testing the Strong Equivalence Principle: Detection of the External Field Effect in Rotationally Supported Galaxies

<!-- local-only-note -->
> 📁 **Local only:** the stored PDF and its rendered figures are kept out of the public repository because this copy's licence (`arXiv-nonexclusive`) does not permit redistribution. Read the paper at [arXiv:2009.11525](https://arxiv.org/abs/2009.11525) · [doi:10.3847/1538-4357/abbb96](https://doi.org/10.3847/1538-4357/abbb96).

**Citation:** Chae, K.-H., Lelli, F., Desmond, H., McGaugh, S. S., Li, P., & Schombert, J. M. (2020). *Testing the Strong Equivalence Principle: Detection of the External Field Effect in Rotationally Supported Galaxies*. The Astrophysical Journal, 904(1), 51. https://doi.org/10.3847/1538-4357/abbb96 (Erratum: *ApJ* 910, 81, 2021, https://doi.org/10.3847/1538-4357/abe94a). Preprint: [arXiv:2009.11525](https://arxiv.org/abs/2009.11525) (`paper.pdf` is arXiv v2, 4 March 2021, incorporating the erratum; arXiv non-exclusive licence).

**TL;DR:** Chae et al. fit 153 SPARC galaxy rotation curves with a one-dimensional AQUAL-inspired external-field-effect (EFE) generalization of MOND's simple interpolating function and compare the fitted external field parameter $e = g_{\rm ext}/g_\dagger$ against all-sky 2M++ + BORG $\Lambda$CDM environmental field estimates $e_{\rm env}$ (Desmond et al. 2018). They report $8\sigma\text{–}11\sigma$ individual detections of $e > 0$ in two declining-curve "golden" galaxies (NGC 5033 and NGC 5055), null detections in isolated control galaxies (NGC 1090 and NGC 6674), and a $>4\sigma$ statistical shift toward $e > 0$ across low-acceleration galaxies ($\langle e \rangle = 0.052 \pm 0.011$ vs. $\langle e_{\rm env} \rangle = 0.034 \pm 0.001$). **Quantized Inertia is not mentioned**, making this an observational background dataset for testing QI's no-EFE claim ([A12](../../09-analysis/a12-sparc-efe/README.md)).

## Key claims
- **Background observational/MOND study (not QI):** Tests whether internal disc kinematics in 153 SPARC galaxies ($Q \le 2$, $i_{\rm obs} \ge 30^\circ$) depend on the external gravitational field $g_{\rm ext}$, violating the strong equivalence principle (SEP).
- In NGC 5055 ($e = 0.054^{+0.005}_{-0.004}$, $\Delta\text{BIC} = 144$) and NGC 5033 ($e = 0.104^{+0.013}_{-0.012}$, $\Delta\text{BIC} = 83.9$), allowing $e > 0$ substantially improves the rotation-curve fit relative to $e = 0$, whereas isolated control galaxies NGC 1090 and NGC 6674 show no preference for $e > 0$.
- Across 113 galaxies with low median projected acceleration ($\langle x_0 \rangle < -10.3$), 78/113 have $e > 0$ ($4\sigma$ binomial) with sample median $\langle e \rangle = 0.052 \pm 0.011$, matching the corrected 2M++ environmental median $\langle e_{\rm env} \rangle = 0.034 \pm 0.001$.
- Stacked RAR orthogonal residuals turn downward by $0.05\text{–}0.08\text{ dex}$ below $x_0 \lesssim -11$.
- **2021 Erratum:** Fixes a table-indexing mismatch and positioning error affecting $e_{\rm env}$ in six galaxies; NGC 5055 and NGC 5033 move from $e_{\rm env} \approx 0.10$ to $0.040$ and $0.050$ (still $\sim 4\text{–}5\times$ above NGC 1090 and NGC 6674 at $0.011$).

## Key equations
One-dimensional AQUAL-inspired EFE interpolating function (Eqs. 5–6), with $z \equiv g_{\rm bar}/g_\dagger$, $g_\dagger = 1.2 \times 10^{-10}\text{ m s}^{-2}$, $e \equiv g_{\rm ext}/g_\dagger$:
$$g_{\rm MOND}(R) = \nu_e(z)\,g_{\rm bar}(R), \qquad \nu_e(z) = \frac{1}{2} - \frac{A_e}{z} + \sqrt{\left(\frac{1}{2} - \frac{A_e}{z}\right)^2 + \frac{B_e}{z}}$$
where $A_e \equiv e(1 + e/2)/(1 + e)$ and $B_e \equiv 1 + e$. For $e = 0$, $\nu_0(z) = \frac{1}{2} + \sqrt{\frac{1}{4} + \frac{1}{z}}$ (MOND simple).

## Data used
- 153 SPARC galaxies ($Q \le 2$, $i_{\rm obs} \ge 30^\circ$; Lelli, McGaugh & Schombert 2016) with MCMC nuisance parameters $\{\Upsilon_{\rm disk}, \Upsilon_{\rm bul}, \Upsilon_{\rm gas}, \hat{D}, i, e\}$ at fixed $g_\dagger = 1.2 \times 10^{-10}\text{ m s}^{-2}$.
- All-sky environmental gravitational field $e_{\rm env}$ for all 153 galaxies from the 2M++ survey + N-body halo completion + BORG long-wavelength modes (Desmond et al. 2018; corrected in the 2021 Erratum Table 2).

## Results & predictions
- NGC 5055: $e = 0.054^{+0.005}_{-0.004}$ vs. corrected $e_{\rm env} = 0.040^{+0.006}_{-0.003}$.
- NGC 5033: $e = 0.104^{+0.013}_{-0.012}$ vs. corrected $e_{\rm env} = 0.050^{+0.008}_{-0.003}$ (requires Hubble-flow distance shift from $15.7 \pm 4.7\text{ Mpc}$ to $23.5^{+2.0}_{-1.8}\text{ Mpc}$).
- Control galaxies: NGC 1090 ($e = 0.061^{+0.025}_{-0.024}$, $e_{\rm env} = 0.011^{+0.002}_{-0.001}$), NGC 6674 ($e = -0.015^{+0.019}_{-0.022}$, $e_{\rm env} = 0.011^{+0.003}_{-0.002}$).
- Stacked orthogonal RAR residuals: $\langle \Delta_\perp \rangle = -0.061 \pm 0.008\text{ dex}$ for $x_0 < -11.3$.

## Figures
*Figure (local only): Fig. 2 — MCMC rotation-curve fits with free EFE parameter e (left) versus no EFE e = 0 (right) for golden galaxies NGC 5055 and NGC 5033 and isolated control galaxies NGC 1090 and NGC 6674. Rendered PDF p. 6.*

*Figure (local only): Fig. 3 — Stacked SPARC RAR and orthogonal residuals Δ_⊥ versus projected acceleration x_0 for fiducial SPARC mass models (left) and MCMC-fitted mass models (right). Rendered PDF p. 8.*

## Notable quotes
> "While in GR the internal dynamics of a gravitationally-bound system is not affected by a uniform external field, our analysis indicates that external fields *do* impact the internal dynamics." (p. 12)

> "Our two 'golden galaxies' NGC 5033 and NGC 5055 are no longer in exceptionally high-density environmental fields with $e_{\rm env} \sim 0.1$." (p. 15, Erratum)

## Criticisms & responses
- **Paranjape & Sheth (2022, *MNRAS* 517, 130, arXiv:2112.00026):** Show that rotation-curve uncertainties and 2M++ external-field estimation errors weaken the claimed detection significance, and demonstrate analytically and in baryonified $\Lambda$CDM mocks that halo environment correlations induce an EFE-like RAR residual signal of the *opposite* sign to MOND without violating the SEP.
- **Joint HMC & ML reanalyses ([2023-desmond-underlying-rar](../2023-desmond-underlying-rar/README.md), [2023-stiskalek-desmond-rar-fundamentality](../2023-stiskalek-desmond-rar-fundamentality/README.md)):** When $a_0$, intrinsic scatter $\sigma_{\rm int}$, and all galaxy nuisance parameters are sampled jointly, global $\langle e_{\rm N} \rangle$ is preferred only weakly ($\Delta\text{BIC} > 0$ against no-EFE) and adding $e_{\rm N}$ does not improve out-of-sample RAR predictions.
- **Relevance to QI (editorial):** Authoritative QI galaxy and dwarf papers ([2017-mcculloch-dwarf-galaxies](../2017-mcculloch-dwarf-galaxies/README.md), [2017-mcculloch-galaxy-rotations-sparc](../2017-mcculloch-galaxy-rotations-sparc/README.md)) explicitly omit an external field effect. Note that NGC 5055—Chae et al.'s strongest declining-curve galaxy—is also the single largest contributor ($+275$ in $\Delta Q$) against fixed-$\Theta$ QI in [A1b](../../09-analysis/a1b-sparc-per-galaxy/README.md). Our [A12](../../09-analysis/a12-sparc-efe/README.md) tests QI's zero-correlation prediction directly against corrected Table 2's $e_{\rm env}$ and Paper II's baryonic $e_{\rm N,env}$.

## Related
- Evidence: [galaxy-rotation](../../02-evidence/galaxy-rotation.md), [wide-binaries](../../02-evidence/wide-binaries.md), [dwarf-galaxies](../../02-evidence/dwarf-galaxies.md)
- Analyses: [A1b](../../09-analysis/a1b-sparc-per-galaxy/README.md), [A12](../../09-analysis/a12-sparc-efe/README.md)
- Sources: [2021-chae-efe-cosmic-environment](../2021-chae-efe-cosmic-environment/README.md), [2022-chae-inner-outer-modified-inertia](../2022-chae-inner-outer-modified-inertia/README.md), [2023-desmond-underlying-rar](../2023-desmond-underlying-rar/README.md), [2023-stiskalek-desmond-rar-fundamentality](../2023-stiskalek-desmond-rar-fundamentality/README.md), [2017-mcculloch-galaxy-rotations-sparc](../2017-mcculloch-galaxy-rotations-sparc/README.md)
