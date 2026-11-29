---
title: "Proxima's orbit around Alpha Centauri"
authors: [Pierre Kervella, Frédéric Thévenin, Christophe Lovis]
year: 2017
type: paper
venue: "Astronomy & Astrophysics 598, L7"
doi: 10.1051/0004-6361/201629930
arxiv: 1611.03495
url: "https://doi.org/10.1051/0004-6361/201629930"
open_access: true
license: arXiv-nonexclusive
files: [paper.pdf, citation.bib, figures/fig-1-3-proxima-orbit-velocity.png]
status: neutral
role: background
tags: [proxima-centauri, alpha-centauri, wide-binaries, eccentric-orbit, astrometry, radial-velocity]
---

# Proxima's orbit around Alpha Centauri

<!-- local-only-note -->
> 📁 **Local only:** the stored PDF and its rendered figures are kept out of the public repository because this copy's licence (`arXiv-nonexclusive`) does not permit redistribution. Read the paper at [arXiv:1611.03495](https://arxiv.org/abs/1611.03495) · [doi:10.1051/0004-6361/201629930](https://doi.org/10.1051/0004-6361/201629930).

**Citation:** Kervella, P., Thévenin, F., & Lovis, C. (2017). *Proxima's orbit around α Centauri*. Astronomy & Astrophysics, 598, L7. https://doi.org/10.1051/0004-6361/201629930. Preprint: [arXiv:1611.03495](https://arxiv.org/abs/1611.03495) (`paper.pdf` is arXiv v3, 18 January 2017; arXiv non-exclusive licence).

**TL;DR:** Combining HARPS high-precision absolute radial velocities (2004–2016), differential convective-blueshift and gravitational-redshift corrections ($+504 \pm 17\text{ m s}^{-1}$ for Proxima), and Hipparcos/HST astrometry, Kervella et al. measure Proxima Centauri's 3D space velocity relative to $\alpha\text{ Cen AB}$ as $v_{\alpha\text{–Prox}} = 273 \pm 49\text{ m s}^{-1}$ at 3D separation $d_{\alpha\text{–Prox}} = 12{,}947 \pm 260\text{ au}$. Because the Newtonian escape speed is $545 \pm 11\text{ m s}^{-1}$, Proxima is gravitationally bound under standard Newtonian dynamics at $5.4\sigma$ ($P_{\rm unbound} = 4 \times 10^{-8}$), moving near apastron ($13.0^{+0.3}_{-0.1}\text{ kau}$) on an eccentric orbit ($a = 8.7^{+0.7}_{-0.4}\text{ kau}$, $e = 0.50^{+0.08}_{-0.09}$, $P = 547^{+66}_{-40}\text{ kyr}$). **Quantized Inertia is not mentioned**; directly tests the premise of [McCulloch (2024)](../2024-mcculloch-proxima-centauri/README.md) and bound-orbit rules in [A15](../../09-analysis/a15-solar-system-bound-criterion/README.md).

## Key claims
- **Background astrometric/orbital determination (not QI):** Resolves the century-old question of whether Proxima Centauri is gravitationally bound to $\alpha\text{ Cen AB}$ using HARPS emission-line absolute radial velocities calibrated for convective blueshift and gravitational redshift (pp. 1–3).
- Adopts dynamically constrained masses $m_{\rm A} = 1.1055 \pm 0.0039\,M_\odot$, $m_{\rm B} = 0.9373 \pm 0.0033\,M_\odot$ ($m_{\rm A+B} = 2.0429 \pm 0.0072\,M_\odot$), and $m_{\rm Prox} = 0.1221 \pm 0.0022\,M_\odot$ ($m_{\rm tot} = 2.165 \pm 0.008\,M_\odot$, Table 1, p. 3).
- Correcting raw HARPS RVs for gravitational redshift yields $v_{r,\rm abs}[\alpha\text{ Cen}] = -22.332 \pm 0.005\text{ km s}^{-1}$ and $v_{r,\rm abs}[\text{Proxima}] = -22.204 \pm 0.032\text{ km s}^{-1}$, reducing the 3D relative speed to $v_{\alpha\text{–Prox}} = 273 \pm 49\text{ m s}^{-1}$ ($309 \pm 55\text{ m s}^{-1}$ using interferometric $R_{\rm Prox}$, still $4.2\sigma$ bound) at 3D separation $12{,}947 \pm 260\text{ au}$ (pp. 2–3).
- Monte Carlo Keplerian orbit inversion ($10^5$ draws, Table 3, p. 3) gives semi-major axis $a = 8.7^{+0.7}_{-0.4}\text{ kau}$, eccentricity $e = 0.50^{+0.08}_{-0.09}$, period $P = 547^{+66}_{-40}\text{ kyr}$, periastron $4.3^{+1.1}_{-0.9}\text{ kau}$, and apastron $13.0^{+0.3}_{-0.1}\text{ kau}$ (Proxima is currently very close to apastron).

## Key equations
Gravitational redshift and Newtonian escape-speed threshold (p. 2 & Eq. 2, p. 3):
$$v_{\rm GRS} = \frac{Gm}{Rc}, \qquad v_{\max} = \sqrt{\frac{2Gm_{\rm tot}}{d_{\alpha\text{–Prox}}}} = 545 \pm 11\text{ m s}^{-1}$$

## Data used
- HARPS archival high-resolution spectra of Proxima (2004–2016) and solar-template-calibrated HARPS RVs of $\alpha\text{ Cen AB}$ (Kervella et al. 2016c; Pourbaix & Boffin 2016).
- Hipparcos (1991.25) positions and proper motions plus HST/FGS parallax of Proxima ($\pi = 768.77 \pm 0.37\text{ mas}$, Benedict et al. 1999) and $\alpha\text{ Cen AB}$ ($\pi = 747.17 \pm 0.61\text{ mas}$, Table 2, p. 4).

## Results & predictions
- Observed 3D relative speed: $0.273 \pm 0.049\text{ km s}^{-1}$ (vs. the older uncalibrated $0.53 \pm 0.14\text{ km s}^{-1}$ from Anosova et al. 1994 used in [McCulloch 2024](../2024-mcculloch-proxima-centauri/README.md)).
- Bound Newtonian Keplerian apastron speed at $a = 8.7\text{ kau}, e = 0.50$: $v_{\rm apa} = \sqrt{\frac{Gm_{\rm tot}}{a}\frac{1-e}{1+e}} \approx 0.269\text{ km s}^{-1}$, matching $0.273 \pm 0.049\text{ km s}^{-1}$.

## Figures
*Figure (local only): Fig. 1–3 — Sky-projected orbit (left), 3D Galactic Cartesian trajectory (top right), and relative velocity and separation over time (bottom right) for Proxima Centauri around Alpha Centauri AB, marking the present near-apastron phase. Preprint p. 4.*

## Notable quotes
> "The observed velocity is therefore lower than the unbound velocity limit by $-5.4\,\sigma$, corresponding to a theoretical probability of $4 \times 10^{-8}$ that the stars are not gravitationally bound." (p. 3)

> "Its orbital phase is currently close to apastron ($13.0^{+0.3}_{-0.1}\text{ kau}$)." (p. 1)

## Criticisms & responses
- **Relevance to QI (editorial):** [McCulloch (2024)](../2024-mcculloch-proxima-centauri/README.md) did not cite Kervella et al. (2017), relying instead on Anosova et al. (1994)'s pre-GRS-corrected $0.53 \pm 0.14\text{ km s}^{-1}$ at $15{,}000\text{ au}$ to argue that Proxima appears unbound in Newtonian gravity and matches QI's circular-orbit speed $0.483\text{ km s}^{-1}$. Against Kervella et al.'s calibrated $0.273 \pm 0.049\text{ km s}^{-1}$ at $12{,}947\text{ au}$ ($m_{\rm tot} = 2.165\,M_\odot$), Proxima is bound in Newtonian gravity at $5.4\sigma$, and McCulloch's own $0.483\text{ km s}^{-1}$ circular prediction sits $+4.28\sigma$ high ($0.533\text{ km s}^{-1}$, $+5.31\sigma$ for circular Eq. 8 at $12{,}947\text{ au}$). Because Kervella's $(a = 8.7\text{ kau}, e = 0.50)$ were fitted assuming Newtonian gravity, an eccentric orbit can match $0.273\text{ km s}^{-1}$ near apastron under either Newton ($e_{\rm ap} \approx 0.50$) or QI Eq. 8 ($e_{\rm ap} \approx 0.61$) if orbital elements are refitted ([A15](../../09-analysis/a15-solar-system-bound-criterion/README.md)).

## Related
- Evidence: [wide-binaries](../../02-evidence/wide-binaries.md)
- Analyses: [A8](../../09-analysis/a8-gaia-dr4-wide-binaries/README.md), [A15](../../09-analysis/a15-solar-system-bound-criterion/README.md)
- Sources: [2024-mcculloch-proxima-centauri](../2024-mcculloch-proxima-centauri/README.md), [2019-mcculloch-wide-binaries](../2019-mcculloch-wide-binaries/README.md)
