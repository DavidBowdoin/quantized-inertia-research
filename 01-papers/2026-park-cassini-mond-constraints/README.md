---
title: "Improved constraints on modified Newtonian gravity from Cassini radio tracking data"
authors: [Ryan S. Park, Aurélien Hees, Benoît Famaey, Harry Desmond, Amir Durakovic]
year: 2026
type: paper
venue: "Physical Review D 114(2), 024066"
doi: 10.1103/r7n8-kw38
arxiv: 2602.17884
url: "https://doi.org/10.1103/r7n8-kw38"
open_access: true
license: CC-BY-NC-SA-4.0
files: [paper.pdf, citation.bib, figures/fig-3-cassini-residuals.png, figures/fig-4-rar-vs-q2-posteriors.png]
status: neutral
role: background
tags: [solar-system, cassini, ephemerides, mond, external-field-effect, quadrupole, sparc]
---

# Improved constraints on modified Newtonian gravity from Cassini radio tracking data

<!-- local-only-note -->
> 📁 **Local only:** the stored PDF and its rendered figures are kept out of the public repository because this copy's licence (`CC-BY-NC-SA-4.0`) does not permit redistribution. Read the paper at [arXiv:2602.17884](https://arxiv.org/abs/2602.17884) · [doi:10.1103/r7n8-kw38](https://doi.org/10.1103/r7n8-kw38).

**Citation:** Park, R. S., Hees, A., Famaey, B., Desmond, H., & Durakovic, A. (2026). *Improved constraints on modified Newtonian gravity from Cassini radio tracking data*. Physical Review D, 114(2), 024066. https://doi.org/10.1103/r7n8-kw38. Preprint: [arXiv:2602.17884](https://arxiv.org/abs/2602.17884) (`paper.pdf` is arXiv v2, 28 July 2026; arXiv `CC-BY-NC-SA-4.0` licence, kept local-only because ShareAlike + NC is incompatible with this repository's CC BY 4.0 redistribution licence; the APS version of record is CC BY 4.0).

**TL;DR:** Fitting the Galactic external-field quadrupole parameter $Q_2$ simultaneously with all 792 JPL DE440 planetary-ephemeris parameters across the full Cassini radio-tracking dataset through August 2017 (~4 m weighted RMS Earth–Saturn range residuals), Park et al. obtain $Q_2 = (1.6 \pm 1.8) \times 10^{-27}\text{ s}^{-2}$ ($1\sigma$), tightening Hees et al. (2014)'s bound by 40% and proving analytically that Jupiter shifts $Q_2$ by only $0.05\%$. For classical AQUAL/QUMOND modified-gravity MOND, this creates $3\text{–}15\sigma$ tension with SPARC rotation curves, caps the MOND boost at the Sun's Galactocentric radius to $\le 2\%$ (95% C.L., >$10\sigma$ below Milky Way rotation-curve estimates), and implies near-zero QUMOND/AQUAL wide-binary boost—leaving additional scales/screening or *modified inertia* as the remaining MOND avenues. **Quantized Inertia is not mentioned**; central to [A15](../../09-analysis/a15-solar-system-bound-criterion/README.md).

## Key claims
- **Background celestial-mechanics & MOND study (not QI):** Distinguishes three Solar System signatures of MOND-like dynamics: (1) generic high-acceleration radial departure $\nu(a_N/a_0) - 1$ (shared by *both* modified gravity and algebraic modified inertia, which already excludes slow-transition functions like `Simple` $n = 1$ in the inner Solar System); (2) isolated Solar System asphericity ($\sim 10^{-34}\text{ s}^{-2}$, negligible); and (3) the Milky Way EFE quadrupole $Q_2$ in AQUAL/QUMOND, which depends on the interpolating function at $a_e \approx 2.32 \times 10^{-10}\text{ m s}^{-2}$ regardless of how fast $\nu(x) \to 1$ at $x \gg 1$ (pp. 2–3).
- Proves analytically and numerically (Appendix A, pp. 5, 13–14) that adding Jupiter modifies the Sun-only QUMOND quadrupole by $\Delta Q_2 / Q_2 \simeq -\frac{1}{2}M_{\rm Jup}/M_\odot \simeq -5 \times 10^{-4}$ ($0.05\%$).
- Global 792-parameter DE440 + SAT441 least-squares fit (2004–2017 Cassini ranging, ~4 m weighted RMS) yields $Q_2 = (1.6 \pm 1.8) \times 10^{-27}\text{ s}^{-2}$ ($-1.6 \pm 3.6$ on 2004–2012 Subset 1; $-2.4 \pm 3.9 \times 10^{-27}\text{ s}^{-2}$ on 2012–2017 Subset 2, Table I, p. 7).
- Combining $Q_2$ with SPARC RAR posteriors ([2023-desmond-underlying-rar](../2023-desmond-underlying-rar/README.md)) yields $12\text{–}15.9\sigma$ tension across 6 of 7 M/L prior models and $2.8\text{–}3.8\sigma$ on bulgeless spirals (Table II, p. 8), restricts the Milky Way radial MOND boost at the Sun to $a_e/a_e^N \le 1.010\text{–}1.018$ (95% C.L., vs. $\ge 1.1$ observed, pp. 10–11), and points to an additional length/frequency scale, screening, or non-local *modified inertia* (citing Milgrom 2022, 2023) as alternatives (p. 11).

## Key equations
Inner Solar System trace-free EFE quadrupole potential and anomalous acceleration (Eq. 6 & p. 5):
$$\delta\Phi(\mathbf{x}) = -\frac{Q_2}{2}\!\left[(\hat{\mathbf{e}}\cdot\mathbf{x})^2 - \frac{|\mathbf{x}|^2}{3}\right], \qquad \mathbf{a}_p = Q_2\!\left[(\hat{\mathbf{e}}\cdot\mathbf{x})\hat{\mathbf{e}} - \frac{\mathbf{x}}{3}\right]$$
QUMOND quadrupole amplitude (Eqs. 9a–9b, p. 4):
$$Q_2 = -\frac{3 a_0^{3/2}}{2\sqrt{GM_\odot}}\,q(e_N)$$

## Data used
- Complete JPL DE440 planetary ephemeris dataset (Park et al. 2021) + Cassini radio-tracking range data from May 2004 through August 2017 (SAT441, Jacobson 2022).
- Gaia EDR3 Solar System acceleration $a_e = (2.32 \pm 0.16) \times 10^{-10}\text{ m s}^{-2}$, local baryonic surface density $\Sigma_b = 47 \pm 3\,M_\odot\text{ pc}^{-2}$, and SPARC HMC posteriors from Desmond, Hees & Famaey (2024).

## Results & predictions
- $Q_2 = (1.6 \pm 1.8) \times 10^{-27}\text{ s}^{-2}$ ($95\%$ bound $|Q_2| \lesssim 5.2 \times 10^{-27}\text{ s}^{-2}$; at Saturn $r \approx 9.58\text{ AU} = 1.43 \times 10^{12}\text{ m}$, $|Q_2|\,r \lesssim 7.4 \times 10^{-15}\text{ m s}^{-2}$).
- Predicted wide-binary gravity parameter $\alpha_{\rm grav} \equiv (\sqrt{\eta} - 1)/0.193$ in AQUAL/QUMOND is tightly concentrated near $0$ (Newtonian), far tighter than current Gaia wide-binary uncertainties (Fig. 5, pp. 9–10).

## Figures
*Figure (local only): Fig. 3 — Post-fit Earth–Saturn 1-way range residuals from Cassini radio tracking (2004–2017, ~4 m weighted RMS) in the global 792-parameter DE440 + Q_2 solution. Preprint p. 7.*

*Figure (local only): Fig. 4 — Joint posteriors on a_0 and transition sharpness δ from SPARC rotation curves versus the updated Cassini Q_2 constraint across three M/L prior models. Preprint p. 9.*

## Notable quotes
> "The Simple IF ($n = 1$) is a prime example of an IF that works remarkably well for rotation curves [28, 29] but can readily be excluded in the Solar System [18] because it predicts a residual anomalous gravitational acceleration of the order of $a_0$" (p. 3)

> "Another viable possibility is for MOND to be a modification of inertia rather than gravity [13, 56]." (p. 11)

## Criticisms & responses
- **Relevance to QI (editorial, two-sided in [A15](../../09-analysis/a15-solar-system-bound-criterion/README.md)):**
  1. *Effect 1 (fatal to unmodified algebraic QI):* Just like MOND's `Simple` ($n = 1$) function, McCulloch's published algebraic laws (`2007/2010/2025` additive $+a_Q$, `2019` exact Eq. 6 $+a_Q$, and `2017 Eq. 8` $+\frac{1}{2}a_Q$) leave an unsuppressed $\sim (1\text{–}2) \times 10^{-10}\text{ m s}^{-2}$ radial Sunward acceleration at Saturn, violating Cassini/DE440 ranging by $>10^4\times$ ([2011-iorio-rindler-solar-system](../2011-iorio-rindler-solar-system/README.md)).
  2. *Effect 3 ($Q_2$ quadrupole):* Conversely, *if* QI modifies inertia rather than the Poisson equation *and* omits an external field effect (R2), it naturally predicts $Q_2 = 0$ (passing Park et al.'s quadrupole test where AQUAL/QUMOND struggle)—**unless** QI adopts McCulloch's 2026 per-interaction or $1/r^2$-weighted Galactic acceleration rules (`20261120`, `20260603`), which reintroduce directional Galactic tidal/anomalous terms inside the Solar System ([A15](../../09-analysis/a15-solar-system-bound-criterion/README.md)).

## Related
- Evidence: [pioneer-anomaly](../../02-evidence/pioneer-anomaly.md), [galaxy-rotation](../../02-evidence/galaxy-rotation.md), [wide-binaries](../../02-evidence/wide-binaries.md)
- Analyses: [A8](../../09-analysis/a8-gaia-dr4-wide-binaries/README.md), [A12](../../09-analysis/a12-sparc-efe/README.md), [A15](../../09-analysis/a15-solar-system-bound-criterion/README.md)
- Sources: [2011-iorio-rindler-solar-system](../2011-iorio-rindler-solar-system/README.md), [2023-desmond-underlying-rar](../2023-desmond-underlying-rar/README.md), [2020-chae-sparc-external-field](../2020-chae-sparc-external-field/README.md), [2017-mcculloch-galaxy-rotations-sparc](../2017-mcculloch-galaxy-rotations-sparc/README.md)
