---
title: "The Globular Cluster NGC 2419: A Crucible for Theories of Gravity"
authors: [R. Ibata, A. Sollima, C. Nipoti, M. Bellazzini, S. C. Chapman, E. Dalessandro]
year: 2011
type: paper
venue: "The Astrophysical Journal 738(2), 186"
doi: 10.1088/0004-637X/738/2/186
arxiv: 1106.4909
url: "https://doi.org/10.1088/0004-637X/738/2/186"
open_access: true
license: arXiv-nonexclusive
files: [paper.pdf, citation.bib, figures/fig-1-gc-accelerations.png, figures/fig-8-ngc2419-dispersion-models.png]
status: neutral
role: background
tags: [globular-clusters, ngc-2419, mond, external-field-effect, jeans-modelling, velocity-dispersion]
---

# The Globular Cluster NGC 2419: A Crucible for Theories of Gravity

<!-- local-only-note -->
> 📁 **Local only:** the stored PDF and its rendered figures are kept out of the public repository because this copy's licence (`arXiv-nonexclusive`) does not permit redistribution. Read the paper at [arXiv:1106.4909](https://arxiv.org/abs/1106.4909) · [doi:10.1088/0004-637X/738/2/186](https://doi.org/10.1088/0004-637X/738/2/186).

**Citation:** Ibata, R., Sollima, A., Nipoti, C., Bellazzini, M., Chapman, S. C., & Dalessandro, E. (2011). *The Globular Cluster NGC 2419: A Crucible for Theories of Gravity*. The Astrophysical Journal, 738(2), 186. https://doi.org/10.1088/0004-637X/738/2/186. Preprint: [arXiv:1106.4909](https://arxiv.org/abs/1106.4909) (`paper.pdf` is arXiv v1, 24 June 2011; arXiv non-exclusive licence).

**TL;DR:** Ibata et al. combine Keck II/DEIMOS + HIRES radial velocities of 166 member stars (157 in clean Sample A) with HST/ACS, Subaru/Suprime-Cam, and CFHT/MegaCam surface-brightness profiles out to $\sim 10'$ ($\sim 255\text{ pc}$) in the massive, remote globular cluster NGC 2419 ($d = 87.5\text{ kpc}$, $R_{\rm GC} \approx 95\text{ kpc}$, $g_{\rm ext} \sim 0.1\,a_0$). Radially anisotropic Newtonian Michie models ($M = 9.12 \times 10^5\,M_\odot$, $M/L_V = 1.90\,M_\odot/L_\odot$, $r_a = 1.5\,r_c$) match both the luminosity profile and the steeply falling outer velocity dispersion ($\sigma_{\rm los}$ dropping from $6.57\text{ km s}^{-1}$ at $0.34'$ to $0.76^{+0.44}_{-0.32}\text{ km s}^{-1}$ at $5.07' \approx 129\text{ pc}$), whereas the best stable MOND Michie model is $\sim 4 \times 10^4$ times less likely ($350\times$ in general MCMC spherical Jeans fits). **Quantized Inertia is not mentioned**; this is the premier resolved outer-halo cluster test for [A16](../../09-analysis/a16-globular-clusters/README.md).

## Key claims
- **Background observational/MOND test (not QI):** Selects NGC 2419 because it is uniquely both rich/luminous ($M \approx 9 \times 10^5\,M_\odot$, fourth brightest Galactic GC) and remote/extended ($R_{\rm GC} \approx 95\text{ kpc}$, $r_h \approx 24\text{ pc}$, $g_{\rm ext} \approx 0.1\,a_0$, internal $g_N < a_0$ outside $r_h$), avoiding both small-number noise and strong Galactic EFE suppression (pp. 1–3).
- Isotropic King models are ruled out in both Newtonian and MOND gravity, while a radially anisotropic Newtonian Michie model (#17: $M/L_V = 1.903$, $r_c = 11.70\text{ pc}$, $r_h = 23.87\text{ pc}$, $r_a/r_c = 1.5$, $\sigma_0 = 6.36\text{ km s}^{-1}$) yields an unbinned star-by-star + surface-brightness fit surpassed by 61% of synthetic draws from itself (pp. 14–15, Table 4).
- In MOND ($\mu(x) = x/(1+x)$, and checked with $\mu(x) = x/\sqrt{1+x^2}$ and $N$-body EFE runs in `N-MODY`), models matching the surface-brightness profile either strongly overpredict outer $\sigma_{\rm los}$ at stellar-population $M/L_V \in [1.6, 3.0]$ or underpredict central $\sigma_{\rm los}$ at implausibly low $M/L_V$; the best stable anisotropic MOND Michie model is $\sim 4 \times 10^4$ ($2 \times 10^5$ on Sample A+B) times less likely than Newtonian #17, and general MCMC Jeans solutions respecting the Global Density Slope–Anisotropy Inequality remain $350\times$ less likely (pp. 1, 15–18).
- Unresolved binaries ($b_f \approx 8\%$ best fit in Sample A+B) inflate outer dispersions and worsen MOND fits, which force $b_f = 0\%$ (p. 15).

## Key equations
Spherical AQUAL/MOND Poisson equation (Eq. 1 & p. 10):
$$\frac{1}{r^2}\frac{d}{dr}\!\left[r^2\,\mu\!\left(\frac{1}{a_0}\frac{d\psi}{dr}\right)\frac{d\psi}{dr}\right] = 4\pi G\rho(r)$$
Spherical Jeans equation and Global Density Slope–Anisotropy Inequality (Eqs. 10–11, p. 16):
$$\frac{GM(r)}{r} = -\overline{v_r^2}\!\left[\frac{d\ln\rho}{d\ln r} + \frac{d\ln\overline{v_r^2}}{d\ln r} + 2\beta(r)\right], \qquad \beta(r) \equiv 1 - \frac{\overline{v_\theta^2}}{\overline{v_r^2}} \le -\frac{1}{2}\frac{d\ln\rho}{d\ln r}$$

## Data used
- 15-annulus surface-brightness profile ($0''\text{–}612''$, Table 2, p. 5) from HST/ACS, Subaru/Suprime-Cam, and 1 deg² CFHT/MegaCam background fields ($d = 87.5 \pm 3.3\text{ kpc}$, $25.452\text{ pc arcmin}^{-1}$).
- 178 unique RGB stars with Keck II/DEIMOS ($R \approx 7{,}000$ Ca II triplet) and Keck I/HIRES (Baumgardt et al. 2009) radial velocities: 157 clean members in Sample A plus 9 metal-poor velocity-wing members in Sample B (Table 3 binned dispersions, p. 9; Table 5 star-by-star catalogue).

## Results & predictions
- Binned $\sigma_{\rm los}(R)$ (Table 3, p. 9, Sample A / Sample A+B):
  - $0.343'$ ($8.7\text{ pc}$): $6.57^{+1.41}_{-0.58}$ / $7.06^{+1.42}_{-0.70}\text{ km s}^{-1}$
  - $0.912'$ ($23.2\text{ pc}$): $3.82^{+1.03}_{-0.47}$ / $3.78^{+1.00}_{-0.44}\text{ km s}^{-1}$
  - $1.340'$ ($34.1\text{ pc}$): $2.65^{+0.83}_{-0.38}$ / $3.90^{+1.08}_{-0.50}\text{ km s}^{-1}$
  - $1.978'$ ($50.3\text{ pc}$): $2.66^{+0.73}_{-0.45}$ / $3.11^{+0.78}_{-0.49}\text{ km s}^{-1}$
  - $2.613'$ ($66.5\text{ pc}$): $1.00^{+0.58}_{-0.55}$ / $1.99^{+0.66}_{-0.65}\text{ km s}^{-1}$
  - $5.068'$ ($129.0\text{ pc}$): $0.76^{+0.44}_{-0.32}$ / $1.30^{+0.68}_{-0.38}\text{ km s}^{-1}$

## Figures
*Figure (local only): Fig. 1 — External Milky Way acceleration (top) and internal half-light Newtonian acceleration (bottom) across Galactic globular clusters relative to a_0, highlighting NGC 2419 in the low-g_ext, low-g_int regime. Preprint p. 2.*

*Figure (local only): Fig. 8 — Observed line-of-sight velocity dispersion profile of NGC 2419 (Sample A in green, Sample A+B in black) compared against 26 isotropic (solid) and anisotropic (dashed) Newtonian (blue) and MOND (red) Michie models. Preprint p. 10.*

## Notable quotes
> "Clearly NGC 2419, the target of this study, is minimally affected by the external Galactic acceleration field, and is also sufficiently extended so as to have a significant amount of its member stars in the low acceleration regime." (p. 2)

> "In contrast, with MOND we find that Michie models that reproduce the luminosity profile either over-predict the velocity dispersion on the outskirts of the cluster if the mass to light ratio is kept at astrophysically-motivated values, or else they under-predict the central velocity dispersion if the mass to light ratio is taken to be very small." (p. 1)

## Criticisms & responses
- **Polytropic / non-isothermal MOND debate:** Sanders (2012a, *MNRAS* 419, L6; 2012b, *MNRAS* 422, L21) proposed high-order polytropic MOND spheres to fit NGC 2419; Ibata et al. (2011b, *ApJ* 743, 43, arXiv:1110.3892) tested polytropic MOND models directly against the unbinned data and found them still $\sim 5{,}000\times$ less likely than Newtonian Michie models unless strong radial M/L variations or systematic errors exist. Note also that in modified-inertia theories (Milgrom 1994, 2022), strongly eccentric radial orbits in outer halos need not obey the circular-orbit algebraic RAR, though McCulloch has formulated no radial-orbit suppression in QI.
- **Relevance to QI (editorial):** With $a_Q = 2c^2/\Theta_0 = 2.043 \times 10^{-10}\text{ m s}^{-2}$ ($1.70\,a_0$) and no EFE, spherical Jeans integration of NGC 2419's surface-brightness profile under McCulloch's Eq. 8 predicts an even higher outer dispersion floor than MOND ($\sigma_{\rm los}(5.1') = 2.62\text{–}5.37\text{ km s}^{-1}$ across Osipkov–Merritt, maximally radial GDSAI, and isotropic profiles at $M/L_V = 1.903$, or $v_{\rm edge} = (2GMc^2/\Theta_0)^{1/4} \approx 12.5\text{ km s}^{-1}$ under McCulloch 2017's circular-speed dwarf proxy), against $0.76^{+0.44}_{-0.32}\text{ km s}^{-1}$ observed ([A16](../../09-analysis/a16-globular-clusters/README.md)).

## Related
- Evidence: [globular-clusters](../../02-evidence/globular-clusters.md), [dwarf-galaxies](../../02-evidence/dwarf-galaxies.md)
- Analyses: [A15](../../09-analysis/a15-solar-system-bound-criterion/README.md), [A16](../../09-analysis/a16-globular-clusters/README.md)
- Sources: [2009-jordi-palomar14-mond](../2009-jordi-palomar14-mond/README.md), [2012-frank-palomar4-dispersion](../2012-frank-palomar4-dispersion/README.md), [2018-baumgardt-globular-cluster-catalogue](../2018-baumgardt-globular-cluster-catalogue/README.md), [2017-mcculloch-dwarf-galaxies](../2017-mcculloch-dwarf-galaxies/README.md), [2026-mcculloch-globular-clusters](../../07-media/2026-mcculloch-globular-clusters/README.md)
