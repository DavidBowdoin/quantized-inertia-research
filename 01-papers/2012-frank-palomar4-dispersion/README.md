---
title: "The velocity dispersion and mass function of the outer halo globular cluster Palomar 4"
authors: [Matthias J. Frank, Michael Hilker, Holger Baumgardt, Patrick Côté, Eva K. Grebel, Hosein Haghi, Andreas H. W. Küpper, S. G. Djorgovski]
year: 2012
type: paper
venue: "Monthly Notices of the Royal Astronomical Society 423(3), 2917-2932"
doi: 10.1111/j.1365-2966.2012.21105.x
arxiv: 1205.2693
url: "https://doi.org/10.1111/j.1365-2966.2012.21105.x"
open_access: true
license: arXiv-nonexclusive
files: [paper.pdf, citation.bib, figures/fig-11-pal4-mass-vs-sigma.png, figures/fig-12-pal4-ks-cdf.png]
status: neutral
role: background
tags: [globular-clusters, palomar-4, mond, low-acceleration, velocity-dispersion, mass-segregation]
---

# The velocity dispersion and mass function of the outer halo globular cluster Palomar 4

<!-- local-only-note -->
> 📁 **Local only:** the stored PDF and its rendered figures are kept out of the public repository because this copy's licence (`arXiv-nonexclusive`) does not permit redistribution. Read the paper at [arXiv:1205.2693](https://arxiv.org/abs/1205.2693) · [doi:10.1111/j.1365-2966.2012.21105.x](https://doi.org/10.1111/j.1365-2966.2012.21105.x).

**Citation:** Frank, M. J., Hilker, M., Baumgardt, H., Côté, P., Grebel, E. K., Haghi, H., Küpper, A. H. W., & Djorgovski, S. G. (2012). *The velocity dispersion and mass function of the outer halo globular cluster Palomar 4*. Monthly Notices of the Royal Astronomical Society, 423(3), 2917–2932. https://doi.org/10.1111/j.1365-2966.2012.21105.x. Preprint: [arXiv:1205.2693](https://arxiv.org/abs/1205.2693) (`paper.pdf` is arXiv v2, 30 November 2016; arXiv non-exclusive licence).

**TL;DR:** Using Keck I/HIRES radial velocities of 23 clean red-giant/AGB members (24 including probable binary Star 12) together with deep HST/WFPC2 star counts and Keck II/LRIS surface photometry of the remote globular cluster Palomar 4 ($d = 102.8 \pm 2.4\text{ kpc}$, $R_{\rm GC} \approx 103\text{ kpc}$, $r_{\rm hl} = 18\text{ pc}$), Frank et al. measure $\sigma_{\rm los} = 0.87 \pm 0.18\text{ km s}^{-1}$ ($1.15 \pm 0.20\text{ km s}^{-1}$ with Star 12) and a total photometric stellar + white-dwarf mass $M_{\rm phot} = 29{,}800 \pm 800\,M_\odot$ ($20{,}100 \pm 600\,M_\odot$ under a strongly depleted low-mass IMF). This matches Newtonian $N$-body predictions ($M_{\rm Newton} = 32{,}000 \pm 13{,}000\,M_\odot$) while exceeding MOND's predicted mass ($M_{\rm MOND} = 3{,}900^{+1{,}400}_{-1{,}500}\,M_\odot$), though a 23-star KS test still leaves a 19% (27% with Star 12) tail probability for MOND. **Quantized Inertia is not mentioned**; used as a primary outer-halo test in [A16](../../09-analysis/a16-globular-clusters/README.md).

## Key claims
- **Background observational/MOND test (not QI):** Probes internal dynamics at $R_{\rm GC} \approx 103\text{ kpc}$ (second most distant Galactic GC after AM 1 in Harris 2010; third after Crater and AM 1 in Baumgardt v4), where both internal and external accelerations lie well below $a_0$ (pp. 1–2).
- From 23 clean member giants, $v_r = 72.55 \pm 0.22\text{ km s}^{-1}$ and $\sigma_{\rm los} = 0.87 \pm 0.18\text{ km s}^{-1}$; including multi-epoch $5\sigma$-variable Star 12 raises $\sigma_{\rm los}$ to $1.15 \pm 0.20\text{ km s}^{-1}$ (p. 6).
- Completeness-corrected HST/WFPC2 star counts ($0.55 \le M/M_\odot \le 0.85$) show radial mass segregation ($\alpha$ steepening from $\lesssim 1$ inside $1.3\,r_h$ to $\gtrsim 2.3$ outside $1.7\,r_h$) and yield $M_{\rm phot} = 29{,}800 \pm 800\,M_\odot$ ($M_{\rm phot}/L_V = 1.52 \pm 0.09\,M_\odot/L_\odot$), or $20{,}100 \pm 600\,M_\odot$ for a declining $\alpha = -1.0$ low-mass function, and $15{,}100 \pm 800\,M_\odot$ even with *zero* stars below $0.55\,M_\odot$ (pp. 12–13; note Baumgardt's later $N$-body grid fit in `combined_table.txt` gives dynamical $M = 1.53 \pm 0.28 \times 10^4\,M_\odot$).
- Haghi et al. (2011) MOND $N$-body simulations predict $M_{\rm MOND} = 3{,}900^{+1{,}400}_{-1{,}500}\,M_\odot$ ($6{,}900^{+3{,}100}_{-2{,}300}\,M_\odot$ with Star 12) for the observed dispersion, well below all photometric mass bounds; however, following Gentile et al. (2010), a small-sample KS test at fixed $M_{\rm phot} = 29{,}800\,M_\odot$ gives $P_{\rm Newton} = 0.87$ vs. $P_{\rm MOND} = 0.19$ ($0.68$ vs. $0.27$ with Star 12), requiring $\sim 40$ RVs for $P_{\rm MOND} < 0.05$ on Pal 4 alone (p. 13).
- `McLuster` simulations show mass segregation, unresolved binaries, and unbound potential escapers all bias measured $\sigma_{\rm los}$ *upward*, meaning any correction lowers the true dispersion and sharpens the tension against MOND-like boosts (pp. 13–15).

## Key equations
Vogt et al. (1995) cross-correlation velocity error calibration (p. 3):
$$\epsilon(v_r) = \frac{\alpha}{1 + R_{\rm TD}}, \qquad \alpha \simeq 9.0\text{ km s}^{-1}$$
Power-law stellar mass function (p. 11):
$$\frac{dN}{dm} \propto m^{-\alpha}, \qquad \alpha_{\rm global} = 1.40 \pm 0.25 \;\;(0.55 \le m/M_\odot \le 0.85)$$

## Data used
- Keck I/HIRES ($R = 45{,}000$) multi-epoch radial velocities of 24 RGB/AGB stars within $r \lesssim 100''$ (Table 1, pp. 7–8), calibrated with 53 repeat observations.
- Keck II/LRIS $B, V$ wide-field imaging + archival HST/WFPC2 ($F555W, F814W$, GO-5672) and HST/ACS (GO-10622) photometry with 275,000 artificial-star completeness tests.

## Results & predictions
- $\sigma_{\rm los} = 0.87 \pm 0.18\text{ km s}^{-1}$ ($N = 23$) vs. Newtonian $N$-body expectation $\approx 0.85\text{ km s}^{-1}$ and MOND $N$-body expectation $\approx 1.65\text{ km s}^{-1}$ at $M_{\rm phot} = 29{,}800\,M_\odot$ (Fig. 11, p. 12).

## Figures
*Figure (local only): Fig. 11 — Theoretical global line-of-sight velocity dispersion versus log cluster mass in Newtonian (red squares) and MOND (black circles) N-body models (Haghi et al. 2011), compared with Palomar 4's measured dispersion (with and without Star 12) and HST photometric masses. Preprint p. 12.*

*Figure (local only): Fig. 12 — Cumulative radial-velocity distributions for Palomar 4 with (top) and without (bottom) Star 12 against Newtonian and MOND predictions at M_phot = 29,800 M_sun, with KS probabilities. Preprint p. 14.*

## Notable quotes
> "For this mass, the measured velocity dispersion is consistent with the expectations of Newtonian dynamics and below the prediction of MOND." (p. 1)

> "The combined effects of mass segregation, binaries and unbound stars render it possible that the intrinsic velocity dispersion in Pal 4 is lower than our measured value of $\sigma = 0.87 \pm 0.18\text{ km s}^{-1}$. If this was the case, it would further strengthen the case against MONDian dynamics in this cluster" (p. 15)

## Criticisms & responses
- **Sample size vs. joint outer-halo inference:** As Frank et al. stress via their KS test ($P_{\rm MOND} = 0.19$ for $N = 23$ alone), individual sparse clusters have modest per-cluster sample sizes, which is why combining Pal 4, Pal 14, NGC 2419, and the wider outer-halo globular-cluster population ([2018-baumgardt-globular-cluster-catalogue](../2018-baumgardt-globular-cluster-catalogue/README.md)) is decisive.
- **Relevance to QI (editorial):** Because QI's acceleration scale $a_Q = 2.043 \times 10^{-10}\text{ m s}^{-2}$ is $1.70\times$ MOND's $a_0$ and QI has no external field effect, QI predicts an even larger dispersion in Pal 4 than MOND ($\sigma_{\rm los,QI} = 2.51\text{ km s}^{-1}$ virial / $2.55\text{ km s}^{-1}$ $<100''$ Jeans at $M_{\rm phot} = 29{,}800\,M_\odot$ vs Newtonian Jeans $0.92\text{ km s}^{-1}$, or $v_{\rm edge} = (2GMc^2/\Theta_0)^{1/4} \approx 5.33\text{ km s}^{-1}$ under McCulloch's 2017 dwarf proxy), driving the 23-star sample-dispersion Monte Carlo tail probability below $10^{-4}$ ([A16](../../09-analysis/a16-globular-clusters/README.md)).

## Related
- Evidence: [globular-clusters](../../02-evidence/globular-clusters.md), [dwarf-galaxies](../../02-evidence/dwarf-galaxies.md)
- Analyses: [A15](../../09-analysis/a15-solar-system-bound-criterion/README.md), [A16](../../09-analysis/a16-globular-clusters/README.md)
- Sources: [2009-jordi-palomar14-mond](../2009-jordi-palomar14-mond/README.md), [2011-ibata-ngc2419-gravity](../2011-ibata-ngc2419-gravity/README.md), [2018-baumgardt-globular-cluster-catalogue](../2018-baumgardt-globular-cluster-catalogue/README.md), [2026-mcculloch-globular-clusters](../../07-media/2026-mcculloch-globular-clusters/README.md)
