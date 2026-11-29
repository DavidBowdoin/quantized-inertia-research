---
title: "A catalogue of masses, structural parameters and velocity dispersion profiles of 112 Milky Way globular clusters"
authors: [Holger Baumgardt, Michael Hilker]
year: 2018
type: paper
venue: "Monthly Notices of the Royal Astronomical Society 478(2), 1520-1557"
doi: 10.1093/mnras/sty1057
arxiv: 1804.08359
url: "https://doi.org/10.1093/mnras/sty1057"
open_access: true
license: arXiv-nonexclusive
files: [paper.pdf, citation.bib, figures/fig-1-dispersion-comparison.png]
status: neutral
role: background
tags: [globular-clusters, milky-way, velocity-dispersion, stellar-masses, n-body-models, catalogue]
---

# A catalogue of masses, structural parameters and velocity dispersion profiles of 112 Milky Way globular clusters

<!-- local-only-note -->
> 📁 **Local only:** the stored PDF and its rendered figures are kept out of the public repository because this copy's licence (`arXiv-nonexclusive`) does not permit redistribution. Read the paper at [arXiv:1804.08359](https://arxiv.org/abs/1804.08359) · [doi:10.1093/mnras/sty1057](https://doi.org/10.1093/mnras/sty1057).

**Citation:** Baumgardt, H., & Hilker, M. (2018). *A catalogue of masses, structural parameters and velocity dispersion profiles of 112 Milky Way globular clusters*. Monthly Notices of the Royal Astronomical Society, 478(2), 1520–1557. https://doi.org/10.1093/mnras/sty1057. Preprint: [arXiv:1804.08359](https://arxiv.org/abs/1804.08359) (`paper.pdf` is arXiv v2, 30 June 2018; arXiv non-exclusive licence). Companion live database (v4, expanded to 167 clusters with Gaia EDR3/DR3 and HST proper motions): <https://people.smp.uq.edu.au/HolgerBaumgardt/globular/>.

**TL;DR:** Combining $\sim 42{,}000$ radial-velocity measurements of $\sim 35{,}000$ stars (15,000 newly reduced from ESO/VLT and Keck archives plus literature RVs and MUSE cores), HST proper-motion dispersion profiles, surface-density profiles, and HST main-sequence mass functions for 47 clusters, Baumgardt & Hilker fit a grid of 1,200 mass-segregated collisional `NBODY6` simulations to determine dynamical masses, core/half-light/half-mass/tidal radii, central dispersions, and mass-to-light ratios for 112 Milky Way globular clusters (mean $M/L_V \approx 1.8\text{–}2.0\,M_\odot/L_\odot$, consistent with dark-matter-free stellar populations). **Quantized Inertia is not mentioned**; this catalogue and its online v4 database provide the population-wide velocity-dispersion dataset for [A16](../../09-analysis/a16-globular-clusters/README.md).

## Key claims
- **Background observational catalogue & Newtonian $N$-body benchmark (not QI):** Establishes homogeneous radial velocity dispersion profiles, structural radii ($r_c, r_{h,l}, r_{h,m}, r_t$), stellar mass-function slopes, and total masses across 112 Milky Way globular clusters, continuously maintained online (`combined_table.txt`, 167 clusters; `rv.dat` / `veldis.html`, 2,095 radial dispersion points across 155 clusters in v4) (pp. 1–4).
- Multi-epoch radial-velocity $\chi^2$ screening ($P < 0.05$ variability cut) removes spectroscopic binaries before maximum-likelihood dispersion estimation, halving binary-inflated dispersions in sparse clusters such as Pal 13 (p. 3).
- Fitting mass-depleted multi-mass `NBODY6` models (plus radially anisotropic Osipkov–Merritt King models for NGC 2419) reproduces surface-density, radial-velocity, proper-motion, and radial mass-function profiles across the Galactic globular-cluster system with purely Newtonian stellar + compact-remnant mass-to-light ratios ($M/L_V \approx 1.8 \pm 0.3\,M_\odot/L_\odot$), without dark matter halos (pp. 4–5).
- Confirms a strong correlation between present-day mass-function slope $\alpha$ and half-mass relaxation time $T_{rh}$, reflecting preferential low-mass star loss in dissolving clusters (p. 1).

## Key equations
Iterative star-by-star membership probability statistic (Eq. 1, p. 3; note printed $e^{-\frac{1}{2}(\dots)}$ form in preprint):
$$P_i = 1 - \operatorname{erf}\!\left(\sqrt{\chi_i^2 / 0.5}\right), \qquad \Delta v_i^2 / (\epsilon_i^2 + \sigma_r^2)$$

## Data used
- 42,000 radial velocities of $\sim 35{,}000$ individual stars across 109 clusters from VLT (FLAMES, UVES, X-Shooter, FEROS, FORS2, MUSE/Kamann et al. 2018), Keck (DEIMOS, HIRES, NIRSPEC), and APOGEE DR14, plus HST proper motions (Watkins et al. 2015) and HST/ACS + WFPC2 deep luminosity functions in 47 clusters (Sollima & Baumgardt 2017) (pp. 2–4).
- Online v4 release (`combined_table.txt` and `rv.dat`) adds Gaia EDR3 proper-motion profiles (Vasiliev & Baumgardt 2021) and HST proper-motion updates (Libralato et al. 2022) across 155–167 clusters.

## Results & predictions
- Provides uniform structural parameters ($M, r_c, r_{h,l}, r_{h,m}, r_t, \sigma_0, M/L_V, R_{\rm GC}$) and resolved radial dispersion profiles $\sigma(R)$ spanning $R_{\rm GC} = 0.5\text{ to }147\text{ kpc}$, including outer-halo clusters (AM 1, Crater, Pal 3, Pal 4, NGC 2419, Eridanus, Pal 14, Pyxis) and all six clusters in Scarpa et al. (2007) ($\omega$ Cen / NGC 5139, NGC 288, NGC 6171, NGC 6341, NGC 7078, NGC 7099).

## Figures
*Figure (local only): Fig. 1 — Comparison of radial velocity dispersion profiles derived from literature radial velocities (blue triangles) versus newly reduced VLT/Keck archival spectra (red circles) for six well-sampled globular clusters. Preprint p. 3.*

## Notable quotes
> "The errors should therefore be small enough to reliably derive the velocity dispersion profiles of most globular clusters, except for the lowest mass clusters in which the internal velocity dispersion is less than 1 km/sec." (p. 3)

> "We applied the above procedure to all clusters except NGC 2419, where the radial velocity dispersion profile could not be fitted with isotropic N-body models since it drops too quickly with radius in the outer parts." (p. 5)

## Criticisms & responses
- **Circularity caution when testing modified gravity (editorial, enforced in [A16](../../09-analysis/a16-globular-clusters/README.md)):** Because Baumgardt & Hilker's tabulated `Mass` column is fitted under *Newtonian* `NBODY6` dynamics, plugging Newtonian dynamical masses directly into QI or MOND would bias low-acceleration tests toward overprediction! In [A16](../../09-analysis/a16-globular-clusters/README.md), we therefore derive purely **photometric baryonic masses** $M_{\rm bar} = \Upsilon_V L_V$ from observed $V$-band luminosities using stellar-population priors ($\Upsilon_V = 1.8 \pm 0.3\,M_\odot/L_\odot$, plus a conservative lower bound $\Upsilon_V = 1.0\,M_\odot/L_\odot$ and direct HST star-count masses for Pal 14, Pal 4, and NGC 2419), keeping Baumgardt's `Mass` strictly as a Newtonian consistency cross-check.

## Related
- Evidence: [globular-clusters](../../02-evidence/globular-clusters.md)
- Analyses: [A15](../../09-analysis/a15-solar-system-bound-criterion/README.md), [A16](../../09-analysis/a16-globular-clusters/README.md)
- Sources: [2009-jordi-palomar14-mond](../2009-jordi-palomar14-mond/README.md), [2011-ibata-ngc2419-gravity](../2011-ibata-ngc2419-gravity/README.md), [2012-frank-palomar4-dispersion](../2012-frank-palomar4-dispersion/README.md), [2026-mcculloch-globular-clusters](../../07-media/2026-mcculloch-globular-clusters/README.md)
