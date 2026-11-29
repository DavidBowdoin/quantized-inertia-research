---
title: "Solar system constraints on a Rindler-type extra-acceleration from modified gravity at large distances"
authors: [Lorenzo Iorio]
year: 2011
type: paper
venue: "Journal of Cosmology and Astroparticle Physics 2011(05), 019"
doi: 10.1088/1475-7516/2011/05/019
arxiv: 1012.0226
url: "https://doi.org/10.1088/1475-7516/2011/05/019"
open_access: true
license: arXiv-nonexclusive
files: [paper.pdf, citation.bib, figures/fig-4-5-mars-saturn-range.png]
status: neutral
role: background
tags: [solar-system, ephemerides, rindler-acceleration, pioneer-anomaly, perihelion-precession, cassini]
---

# Solar system constraints on a Rindler-type extra-acceleration from modified gravity at large distances

<!-- local-only-note -->
> 📁 **Local only:** the stored PDF and its rendered figures are kept out of the public repository because this copy's licence (`arXiv-nonexclusive`) does not permit redistribution. Read the paper at [arXiv:1012.0226](https://arxiv.org/abs/1012.0226) · [doi:10.1088/1475-7516/2011/05/019](https://doi.org/10.1088/1475-7516/2011/05/019).

**Citation:** Iorio, L. (2011). *Solar system constraints on a Rindler-type extra-acceleration from modified gravity at large distances*. Journal of Cosmology and Astroparticle Physics, 2011(05), 019. https://doi.org/10.1088/1475-7516/2011/05/019. Preprint: [arXiv:1012.0226](https://arxiv.org/abs/1012.0226) (`paper.pdf` is arXiv v3, 10 May 2011; arXiv non-exclusive licence).

**TL;DR:** Motivated by Grumiller (2010)'s long-range spherical dilaton metric containing a constant radial "Rindler" extra-acceleration $A_{\rm Rin}$, Iorio derives exact analytical Keplerian perturbations to two-body interplanetary range $\Delta\rho$, range-rate $\Delta\dot{\rho}$, and secular perihelion precessions $\Delta\dot{\varpi}$, cross-checked by numerical orbit integration. Confronting these signatures with DE421, EPM2008, and INPOP08/10a spacecraft ranging and perihelion residuals bounds any constant Sunward acceleration to $\lesssim 10^{-15}\text{–}8 \times 10^{-14}\text{ m s}^{-2}$ at Mars, $\lesssim 1\text{–}3 \times 10^{-14}\text{ m s}^{-2}$ at Saturn (Cassini), and $\lesssim 7 \times 10^{-16}\text{ m s}^{-2}$ from Earth's perihelion ($5 \times 10^{-16}\text{ m s}^{-2}$ for the Earth–Moon LLR system). **Quantized Inertia is not mentioned**, but the bounded term has the exact mathematical form of QI's high-acceleration radial offset ([A15](../../09-analysis/a15-solar-system-bound-criterion/README.md)).

## Key claims
- **Background celestial-mechanics constraint paper (not QI):** Bounds a constant, uniform radial extra-acceleration $\mathbf{A} = A_{\rm Rin}\hat{\mathbf{r}}$ (inspired by Grumiller 2010, *PRL* 105, 211303) across major Solar System bodies (pp. 1–4).
- Works out exact-in-eccentricity Gauss perturbation expressions for radial, transverse, and normal shifts $(\Delta R, \Delta T, \Delta N)$, two-body range $\Delta\rho$, range-rate $\Delta\dot{\rho}$, and secular perihelion precession $d\varpi/dt = -A\sqrt{1 - e^2}/(na)$, verified against direct numerical integrations from JPL HORIZONS initial conditions (pp. 5–11, 16).
- **Range/range-rate residual bounds:** $|A_{\rm Rin}| \lesssim 1\text{–}2 \times 10^{-13}\text{ m s}^{-2}$ (Mercury and Venus, 33–34 yr radar + Magellan), $\lesssim 1 \times 10^{-15}\text{ m s}^{-2}$ at Mars (Mars Odyssey 2002–2008 1.2 m RMS and MGS 1998–2006 1.4 m RMS; citing Folkner 2010's dedicated DE solve-for upper bound $A \le 8 \times 10^{-14}\text{ m s}^{-2}$ at Mars), $\lesssim 1 \times 10^{-14}\text{ m s}^{-2}$ at Saturn (Cassini 2004–2006 20 m RMS, matching Folkner 2010's $A \le 1 \times 10^{-14}\text{ m s}^{-2}$), and $\lesssim 5 \times 10^{-16}\text{ m s}^{-2}$ for a terrestrial Rindler term from 20 yr of cm-level Lunar Laser Ranging (pp. 12–15).
- **Secular perihelion-precession bounds (Table 2, p. 18, from EPM2008, INPOP08, INPOP10a):** Mercury $\le 2 \times 10^{-13}$, Venus $\le 3 \times 10^{-13}$, Earth $\le 7 \times 10^{-16}$, Mars $\le 7 \times 10^{-15}$, Jupiter $\le 2 \times 10^{-12}$, Saturn $\le 3 \times 10^{-14}$, Uranus $\le 4 \times 10^{-11}$, Neptune $\le 4 \times 10^{-11}$, and Pluto $\le 3 \times 10^{-11}\text{ m s}^{-2}$.
- Notes explicitly caveat-wise that comparing against post-fit residuals without simultaneously re-fitting initial conditions can slightly tighten bounds, whereas dedicated global solve-for fits (Folkner 2010) confirm $\le 1 \times 10^{-14}\text{ m s}^{-2}$ at Saturn and $\le 8 \times 10^{-14}\text{ m s}^{-2}$ at Mars (pp. 1, 15–16, 18).

## Key equations
Grumiller (2010) spherical metric potential (Eq. 3, p. 2):
$$K^2 = 1 - \frac{2GM}{r} - \Lambda r^2 + 2Ar, \qquad A_{\rm Rin} \equiv Ac^2$$
Secular perihelion-longitude precession under a constant Sunward radial extra-acceleration $A$ (Eq. 30, p. 16):
$$\frac{d\varpi}{dt} = -A\,\frac{\sqrt{1 - e^2}}{na}$$

## Data used
- Published planetary range and range-rate residual summaries from DE421 (Folkner et al. 2008, 2010) and EPM2008 (Pitjeva 2010), Lunar Laser Ranging cm-level residuals (1990–2010), and solved-for secular perihelion corrections $\Delta\dot{\varpi}$ from EPM2008, INPOP08 (Fienga et al. 2010), and INPOP10a (Fienga 2010), with initial states from JPL HORIZONS.

## Results & predictions
- Constant radial accelerations of Pioneer magnitude are excluded on bound planetary orbits even at Uranus–Pluto ($3\text{–}4 \times 10^{-11}\text{ m s}^{-2}$): smaller than Iorio's $1\sigma$ Pioneer floor ($A_{\rm Pio} = 7.41 \times 10^{-10}\text{ m s}^{-2}$) by $18\text{–}25\times$ and $3\sigma$ floor ($A_{\rm Pio} = 4.75 \times 10^{-10}\text{ m s}^{-2}$) by $12\text{–}16\times$ (p. 15; editorial check: $2.6\text{–}3.4\times$ for QI Eq. 8's $\frac{1}{2}a_Q \approx 1.02 \times 10^{-10}\text{ m s}^{-2}$). At Saturn ($\le 1\text{–}3 \times 10^{-14}\text{ m s}^{-2}$) and Mars/Earth ($\le 7 \times 10^{-16}\text{ to }8 \times 10^{-14}\text{ m s}^{-2}$), a $10^{-10}\text{ m s}^{-2}$ offset exceeds bounds by $1.3 \times 10^3\text{–}1.5 \times 10^5\times$.

## Figures
*Figure (local only): Fig. 4 & Fig. 5 — Simulated Earth–Mars (Odyssey 6 yr and MGS 8 yr at A_Rin = 10^-15 m s^-2) and Earth–Saturn (Cassini 2 yr at A_Rin = 10^-14 m s^-2) two-body range perturbations Δρ. Preprint p. 14.*

## Notable quotes
> "Thus, it is not possible that $A_{\rm Rin}$, being constrained to $10^{-14} - 10^{-15}\text{ m s}^{-2}$ level by the inner planets, suddenly jumps to $10^{-10}\text{ m s}^{-2}$ in the regions in which the Pioneer anomaly manifested itself in its presently known form." (pp. 14–15)

> "Another analysis existing in literature, likely based on a different method, points towards $A_{\rm Rin} \le 8 \times 10^{-14}\text{ m s}^{-2}$ at the Mars' distance, while it agrees with our result for Saturn." (p. 18)

## Criticisms & responses
- **Global ephemeris re-fitting:** As Iorio himself notes (pp. 15, 18), exact parameter covariance requires estimating $A_{\rm Rin}$ simultaneously with all ephemeris parameters (as Folkner 2010 did for radial $A$, and [2026-park-cassini-mond-constraints](../2026-park-cassini-mond-constraints/README.md) later did across 792 DE440 parameters for the MOND quadrupole $Q_2$).
- **Relevance to QI (editorial):** Every published algebraic QI orbit law produces a constant Sunward radial extra-acceleration in the high-acceleration limit $g_N \gg a_Q = 2c^2/\Theta_0 \approx 2.043 \times 10^{-10}\text{ m s}^{-2}$: $+a_Q$ for the 2007/2010/2025 additive law and the exact Eq. 6 / ML19 law, and $+\frac{1}{2}a_Q \approx 1.022 \times 10^{-10}\text{ m s}^{-2}$ for 2017 Eq. 8 ($6.90 \times 10^{-10}$ and $3.45 \times 10^{-10}\text{ m s}^{-2}$ at pre-2017 $\Theta = 2.6 \times 10^{26}\text{ m}$). Without a quantitative bound-system or high-$g_N$ suppression rule, QI exceeds Iorio's Saturn and Mars bounds by $3.4 \times 10^3$ to $2.9 \times 10^5\times$ ([A15](../../09-analysis/a15-solar-system-bound-criterion/README.md)).

## Related
- Evidence: [pioneer-anomaly](../../02-evidence/pioneer-anomaly.md), [other-anomalies](../../02-evidence/other-anomalies.md)
- Analyses: [A15](../../09-analysis/a15-solar-system-bound-criterion/README.md)
- Sources: [2015-iorio-solar-system-anomalies](../2015-iorio-solar-system-anomalies/README.md), [2026-park-cassini-mond-constraints](../2026-park-cassini-mond-constraints/README.md), [2007-mcculloch-pioneer-anomaly](../2007-mcculloch-pioneer-anomaly/README.md), [2010-mcculloch-minimum-accelerations](../2010-mcculloch-minimum-accelerations/README.md), [2011-gine-pioneer-holographic](../2011-gine-pioneer-holographic/README.md)
