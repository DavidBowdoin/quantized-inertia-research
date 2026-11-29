# A16: Milky Way Globular Clusters in Quantized Inertia (Outer-Halo Benchmarks, Scarpa 2007 Audit & 155-Cluster Population Test)

> **Editorial.** Quantitative spherical-Jeans and virial calculations carried out for this repository using public data from [Jordi et al. (2009)](../../01-papers/2009-jordi-palomar14-mond/README.md), [Ibata et al. (2011)](../../01-papers/2011-ibata-ngc2419-gravity/README.md), [Frank et al. (2012)](../../01-papers/2012-frank-palomar4-dispersion/README.md), and [Baumgardt & Hilker (2018) / v4 catalogue](../../01-papers/2018-baumgardt-globular-cluster-catalogue/README.md); not peer-reviewed. Proposed as A16 in [ideas-and-tests](../../08-synthesis/ideas-and-tests.md).

## Question

Milky Way globular clusters occupy the exact acceleration regime where Quantized Inertia (QI) modifies dynamics ($g_N < a_Q = 2c^2/\Theta_0 \approx 2.043 \times 10^{-10}\text{ m s}^{-2}$ for $\Theta_0 = 8.8 \times 10^{26}\text{ m}$), yet they contain little or no dark matter. In peer-reviewed papers, McCulloch applied QI to dwarf spheroidal galaxies ([McCulloch 2017, *Ap&SS* 362, 57](../../01-papers/2017-mcculloch-dwarf-galaxies/README.md), Eq. 11: $v = (2GMc^2/\Theta_0)^{1/4} = (G M a_Q)^{1/4}$, which he compared directly against observed $\sigma_{\rm los}$ without a $/ \sqrt{3}$ factor) and cited Scarpa et al. (2006/2007) in passing as evidence for a $2c^2/\Theta$ minimum acceleration in four 2019–2020 papers ([2019-mcculloch-superluminal-travel](../../01-papers/2019-mcculloch-superluminal-travel/README.md), [2019-mcculloch-wide-binaries](../../01-papers/2019-mcculloch-wide-binaries/README.md), [2020-mcculloch-information-theory](../../01-papers/2020-mcculloch-information-theory/README.md), [2020-mcculloch-nano-materials](../../01-papers/2020-mcculloch-nano-materials/README.md)), without computing cluster dispersion profiles. In his [10 Aug 2026 YouTube video (*Dark Matter Does Not Exist*)](../../07-media/2026-mcculloch-globular-clusters/README.md), McCulloch shows Scarpa et al.'s 2007 outer-dispersion plots—matching Scarpa et al. (2007, *The Messenger* 128, 41, `arXiv:0707.2459`, our editorial identification of the six unnamed clusters: $\omega$ Cen, M15, NGC 6171, NGC 7099, M92, NGC 288)—and states *"this is exactly what Quantized Inertia predicts"*.

Crucially for unifying QI's acceleration rule ([A15](../a15-solar-system-bound-criterion/README.md)), **outer-halo globular clusters** at Galactocentric radii $R_{\rm GC} = 60\text{–}147\text{ kpc}$ (Palomar 14, Palomar 4, NGC 2419, Eridanus, AM 1) have **both** internal Newtonian accelerations $g_{\rm int} \ll a_Q$ **and** external Milky Way accelerations $g_{\rm ext} \approx (0.05\text{–}0.09)\,a_Q \ll a_Q$:
- Unlike inner-halo clusters or Solar-neighbourhood wide binaries ([A8](../a8-gaia-dr4-wide-binaries/README.md)), **no Galactic external-field / combined-acceleration rule can suppress QI in the outer halo**.
- Unlike inner Solar System planets ([A15](../a15-solar-system-bound-criterion/README.md)), **no high-$g_N$ cutoff can suppress QI there either**, because $g_{\rm int} \sim 10^{-11}\text{ m s}^{-2}$ is the exact low-acceleration regime where QI must boost dwarf spheroidals and outer galaxy discs.

What does QI quantitatively predict for Palomar 14, Palomar 4, the 6-bin radial profile of NGC 2419, Scarpa et al. (2007)'s six clusters, and all 155 Milky Way globular clusters (2,095 radial dispersion bins, plus the 765-bin pure radial-velocity subset) in Baumgardt's v4 database when evaluated with photometric stellar masses?

## Bottom line

1. **Distant outer-halo clusters ($R_{\rm GC} = 69\text{–}104\text{ kpc}$, $g_{\rm int} \ll a_Q$ and $g_{\rm ext} \le 0.09\,a_Q$) strongly disfavour published QI Eq. 8 on clean member samples (with one sample-dependent reversal on NGC 2419's wing-inclusive Sample A+B under the GDSAI profile).**
   - **Palomar 14** ($R_{\rm GC} = 68.6\text{ kpc}$, $g_{\rm ext} = 0.09\,a_Q$): At [Jordi et al. (2009)](../../01-papers/2009-jordi-palomar14-mond/README.md)'s HST star-count mass $M = 12{,}040\,M_\odot$ (Kroupa IMF), spherical Jeans integration of published QI Eq. 8 predicts aperture dispersion **$\sigma_{\rm QI}(<2.5') = 2.06\text{ km s}^{-1}$** (deep-QI virial theorem $2.00\text{ km s}^{-1}$; McCulloch 2017's direct dwarf formula $(GMa_Q)^{1/4} = 4.25\text{ km s}^{-1}$, or $2.45\text{ km s}^{-1}$ under an editorial isotropic $/ \sqrt{3}$ conversion) versus Newtonian **$0.46\text{ km s}^{-1}$**, observed clean-16 **$0.38 \pm 0.12\text{ km s}^{-1}$** (`5.4×` below QI Jeans), all-17 **$0.64 \pm 0.15\text{ km s}^{-1}$** (`3.2×` below QI), and Baumgardt v4's 16-star re-reduction **$0.71^{+0.18}_{-0.14}\text{ km s}^{-1}$** (`2.9×` below QI). Even at the strict direct HST star-count lower limit $2 M_{\rm obs}(<r_{\rm hl}) = 4{,}400\,M_\odot$, $\sigma_{\rm QI} = 1.60\text{ km s}^{-1}$, and 20,000-trial finite-sample Monte Carlo draws on the noise-subtracted sample dispersion $\hat{\sigma}_{\rm los}$ give **$P(\sigma_{\rm mock} \le 0.38) = 0$** (`< 5 \times 10^{-5}`) and **$P(\sigma_{\rm mock} \le 0.71) \le 6.5 \times 10^{-4}$**.
   - **Palomar 4** ($R_{\rm GC} = 104.1\text{ kpc}$, $g_{\rm ext} = 0.05\,a_Q$): At [Frank et al. (2012)](../../01-papers/2012-frank-palomar4-dispersion/README.md)'s direct HST + white-dwarf mass $M = 29{,}800 \pm 800\,M_\odot$, QI Eq. 8 Jeans predicts **$\sigma_{\rm QI}(<100'') = 2.55\text{ km s}^{-1}$** (virial $2.51\text{ km s}^{-1}$, McCulloch 2017 $(GMa_Q)^{1/4} = 5.33\text{ km s}^{-1}$) whereas Newtonian Jeans predicts **$0.92\text{ km s}^{-1}$**, matching observed **$0.87 \pm 0.18\text{ km s}^{-1}$** (`0.27σ` from Newton; **`2.9×` overprediction in $\sigma$ = `8.6×` in dynamical mass** for QI; Baumgardt v4 gives $0.88^{+0.20}_{-0.17}\text{ km s}^{-1}$). Even on the zero-remnant $>0.55\,M_\odot$ star-count floor ($15{,}100\,M_\odot$) and retaining outlier Star 12 ($1.15 \pm 0.20\text{ km s}^{-1}$), finite-$N$ dispersion Monte Carlo gives **$P(\sigma_{\rm mock} \le 0.87) = 0$** and **$P(\sigma_{\rm mock} \le 1.15) = 4.0 \times 10^{-4}$** (whereas Frank et al.'s lower-power shifted-mean KS test for MOND gave $P_{\rm MOND} = 0.19$).
   - **NGC 2419 radial profile** ($R_{\rm GC} = 95.9\text{ kpc}$, $g_{\rm ext} \approx 0.06\,a_Q$, 157 clean Sample A / 166 Sample A+B stars across 6 radial bins to $129\text{ pc}$; [Ibata et al. 2011](../../01-papers/2011-ibata-ngc2419-gravity/README.md)): Observed $\sigma_{\rm los}$ drops from $6.57\text{ km s}^{-1}$ in the core to **$0.76^{+0.44}_{-0.32}\text{ km s}^{-1}$** at $R = 129\text{ pc}$ ($1.30^{+0.68}_{-0.38}\text{ km s}^{-1}$ in Sample A+B). Comparing under matched anisotropy at Ibata's stellar-population $M/L_V = 1.903$, **Osipkov–Merritt** Newtonian wins on *both* samples (**$\chi^2 = 4.6$** Sample A / **$11.1$** Sample A+B, outer bin $0.95\text{ km s}^{-1}$) against published QI Eq. 8 (**$65.4$** / **$21.3$**, outer bin $2.62\text{ km s}^{-1}$, `3.5×`). Under the **GDSAI-equality radial profile** $\beta(r) = \min[\max(-\frac{1}{2}\mathrm{d}\ln\nu/\mathrm{d}\ln r, 0), 0.98]$, Newtonian wins on clean Sample A ($\chi^2 = 10.4$, or $4.8$ profiled, vs QI $51.1$), **but Sample A+B reverses under that profile**—favouring published QI ($\chi^2 = 13.1$, and $7.4$ for `A1b`-calibrated QI) over Newtonian GDSAI ($\chi^2 = 24.1$). (Isotropic models fail on Sample A for *both* Newtonian at $\chi^2 = 29.3$ and QI at $\chi^2 = 236.8$.) Profiling $M/L_V$ over $[1.6, 3.0]$ on Sample A leaves $\chi^2_{\rm QI} \ge 43.6$.

2. **Across the 155-cluster Baumgardt v4 database (both all 2,095 radial bins and the pure spectroscopic radial-velocity subset), bound cluster interiors ($R \le 0.5\,r_t$) show no isolated-QI boost.**
   - Using two-scale King-like density profiles matched to $(r_c, r_{\rm hl}, r_{\rm hm}, r_t)$ at photometric $\Upsilon_V = 1.80\,M_\odot/L_{V,\odot}$ (excluding central harmonic-core points inside $r_{\rm peak}$):
     - Across all **366 outer low-acceleration bound interior bins** ($g_N < a_Q$ outside $r_{\rm peak}$ and $R \le 0.5\,r_t$ in 111 clusters), Newtonian Jeans gives median **$\log_{10}(\sigma_{\rm obs}/\sigma_{\rm pred}) = +0.019\text{ dex}$** ($\chi^2/N = 1.08$), whereas **published QI Eq. 8 overpredicts by $-0.139\text{ dex}$** (`1.38×` in velocity, `1.90×` in mass, $\chi^2/N = 3.38$).
     - Restricting strictly to the **186 pure line-of-sight radial-velocity (`RV`) bins across 97 clusters** (excluding all proper-motion bins and radially anisotropic NGC 2419), QI's overprediction **sharpens to $-0.170\text{ dex}$** (`1.48×` in velocity, $\chi^2/N = 3.99$, vs Newtonian $+0.011\text{ dex}$, $\chi^2/N = 1.14$).
     - Across **outer-halo $R_{\rm GC} > 50\text{ kpc}$ bins** (9 bins in 7 clusters), published QI Eq. 8 overpredicts by **$-0.303\text{ dex}$** (`2.01×` in $\sigma$, $\chi^2/N = 8.40$). Super-Newtonian medians appear only in the **4 bins near the Galactic Jacobi radius** ($R > 0.5\,r_t$, $+0.192\text{ dex}$).
   - **Audit of Scarpa et al. (2007)'s 6 clusters (editorial match to McCulloch's 10 Aug 2026 video):** All six sit in the **inner halo** ($R_{\rm GC} = 3.7\text{–}12.2\text{ kpc}$, $g_{\rm ext} = 0.73\text{–}2.33\,a_Q$). In Baumgardt v4 profiles (combining VLT/Keck RVs from Baumgardt & Hilker 2018 with HST and Gaia EDR3 proper motions added in v4), isolated QI Eq. 8 overpredicts the outer low-$g_N$ median dispersion of **all six clusters** by $16\%\text{–}77\%$ (and McCulloch's 2017 formula $(GMa_Q)^{1/4}$ exceeds them by $2.1\text{–}3.2\times$): outer medians in M92, M15, and NGC 7099 (`3.10, 3.67, 2.42 km s^-1`) sit slightly below even isotropic Newton (`3.53, 4.64, 2.78 km s^-1`, vs QI Jeans `5.10, 6.48, 4.12 km s^-1`), while $\omega$ Cen, NGC 6171, and NGC 288 sit within $12\%\text{–}17\%$ of Newton and closer to external-field-capped laws (`MOND+EFE` or `QI+Galactic cap`).

## Method

### 1. Photometric stellar mass inputs ($M_{\rm bar} = \Upsilon_V L_V$)
Because Baumgardt & Hilker (2018)'s tabulated `Mass` column is fitted with Newtonian `NBODY6` models, we recover extinction-corrected luminosity $L_V = M_{\rm dyn} / (M/L_V)_{\rm dyn}$ (matching Ibata et al. 2011's $4.80 \times 10^5\,L_\odot$ for NGC 2419 within $2.8\%$ and Frank et al. 2012's $1.96 \times 10^4\,L_\odot$ for Pal 4 within $3.6\%$) and set $M_{\rm bar} = \Upsilon_V L_V$ at fiducial stellar-population synthesis $\Upsilon_V = 1.80\,M_\odot/L_{V,\odot}$, sweeping $\Upsilon_V \in \{1.00, 1.50, 1.80, 1.95, 2.20\}$ alongside direct HST star-count masses for Pal 14, Pal 4, and NGC 2419.

### 2. Deprojected density models, spherical Jeans solver & three anisotropy profiles
- **Spherical Jeans equation & Abel projection:** Integrates $\mathrm{d}(\nu\sigma_r^2)/\mathrm{d}r + (2\beta/r)\nu\sigma_r^2 = -\nu g_{\rm tot}(r)$ and Abel-projects onto $\sigma_{\rm los}(R)$, reproducing the Newtonian Plummer virial identity $\langle\sigma_{\rm los}^2\rangle = \pi G M / (32 a_P)$ to $<0.6\%$ and Milgrom (1994, *ApJ* 429, 540)'s deep-regime spherical virial theorem $\sigma_{\rm los,vir} = (\sqrt{2}/3)(G M a_Q)^{1/4} \approx 0.4714\,(G M a_Q)^{1/4}$ to $<1.5\%$. (Note: McCulloch 2017 compared $v = (GMa_Q)^{1/4}$ directly with $\sigma_{\rm los}$; an editorial isotropic $v/\sqrt{3} \approx 0.5774\,(GMa_Q)^{1/4}$ is still $22\%$ higher than the exact self-gravitating virial dispersion, so spherical Jeans gives QI its lowest, fairest equilibrium prediction.)
- **NGC 2419 deprojection & anisotropy:** Fits a two-component tidally tapered 3D luminosity profile to Ibata et al. (2011, Table 2) (`RMS = 0.057 mag arcsec^-2`) and evaluates three specific $\beta(r)$ models: (i) isotropic ($\beta = 0$), (ii) Ibata Model #17 Osipkov–Merritt ($\beta = r^2/(r^2 + r_a^2)$, $r_a = 17.55\text{ pc}$), and (iii) the local GDSAI-equality radial profile $\beta(r) = \min[\max(-\frac{1}{2}\mathrm{d}\ln\nu/\mathrm{d}\ln r, 0), 0.98]$ (one boundary profile inspired by Ciotti & Morganti 2010 / Ibata Eq. 10, rather than an optimization over all allowed $\beta(r)$).
- **155-cluster two-scale King profiles:** Matches observed $(r_c, r_{\rm hm})$ for mass and $(r_c, 1.33\,r_{\rm hl})$ for tracer light with tidal taper at $r_t$.

## Results

Full generated tables and SHA-256 input checksums are in [summary.md](results/summary.md) and [results.json](results/results.json).

### 1. Outer-halo benchmarks: NGC 2419, Palomar 14, Palomar 4 & all $R_{\rm GC} > 50\text{ kpc}$ clusters

![NGC 2419 radial velocity dispersion profile and outer-halo R_GC > 50 kpc globular clusters](results/fig-1-ngc2419-and-outer-halo-benchmarks.svg)

#### Palomar 14 ($R_{\rm GC} = 68.6\text{ kpc}$, $g_{\rm ext} = 0.09\,a_Q$, $r_{\rm hm} = 37.7\text{ pc}$)
Observed $\sigma_{\rm los}$: **$0.38 \pm 0.12\text{ km s}^{-1}$** (Jordi et al. 2009 clean 16 stars), **$0.64 \pm 0.15\text{ km s}^{-1}$** (all 17 stars incl. Star 15), **$0.71^{+0.18}_{-0.14}\text{ km s}^{-1}$** (Baumgardt v4 16-star re-reduction).

| Baryonic mass input | $M_{\rm bar}\ (M_\odot)$ | McCulloch 2017 $(GMa_Q)^{1/4}$ | Deep-QI virial | **QI Eq. 8 Jeans ($<2.5'$)** | Calib. QI (`A1b`) | MOND+EFE | Editorial QI+Gal cap | **Newton Jeans** | MC $P(\sigma \le 0.38 / 0.71)$ QI |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Jordi+2009 HST Kroupa IMF | $12{,}040$ | $4.25$ | $2.00$ | **$2.06$** | $1.85$ | $1.24$ | $1.42$ | **$0.46$** | $0\ /\ 5\times 10^{-5}$ |
| Baumgardt $L_V \times 1.80$ | $20{,}224$ | $4.84$ | $2.28$ | **$2.35$** | $2.10$ | $1.59$ | $1.75$ | **$0.59$** | $0\ /\ 0$ |
| Jordi+2009 depleted $\alpha = -1.0$ | $5{,}860$ | $3.55$ | $1.67$ | **$1.72$** | $1.54$ | $0.87$ | $1.04$ | **$0.32$** | $0\ /\ 3.0\times 10^{-4}$ |
| Strict $2 M_{\rm obs}(<r_{\rm hl})$ floor | $4{,}400$ | $3.31$ | $1.56$ | **$1.60$** | $1.44$ | $0.75$ | $0.91$ | **$0.28$** | $0\ /\ 6.5\times 10^{-4}$ |

#### Palomar 4 ($R_{\rm GC} = 104.1\text{ kpc}$, $g_{\rm ext} = 0.05\,a_Q$, $r_{\rm hm} = 21.1\text{ pc}$)
Observed $\sigma_{\rm los}$: **$0.87 \pm 0.18\text{ km s}^{-1}$** (Frank et al. 2012 clean 23 stars; Baumgardt v4 **$0.88^{+0.20}_{-0.17}\text{ km s}^{-1}$**), **$1.15 \pm 0.20\text{ km s}^{-1}$** (all 24 stars incl. Star 12).

| Baryonic mass input | $M_{\rm bar}\ (M_\odot)$ | McCulloch 2017 $(GMa_Q)^{1/4}$ | Deep-QI virial | **QI Eq. 8 Jeans ($<100''$)** | Calib. QI (`A1b`) | MOND+EFE | Editorial QI+Gal cap | **Newton Jeans** | MC $P(\sigma \le 0.87 / 1.15)$ QI |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Frank+2012 HST + WD mass | $29{,}800$ | $5.33$ | $2.51$ | **$2.55$** | $2.29$ | $2.28$ | $2.39$ | **$0.92$** | $0\ /\ 1.0\times 10^{-4}$ |
| Baumgardt $L_V \times 1.80$ | $34{,}000$ | $5.51$ | $2.60$ | **$2.63$** | $2.37$ | $2.37$ | $2.49$ | **$0.98$** | $0\ /\ 0$ |
| Frank+2012 depleted $\alpha = -1.0$ | $20{,}100$ | $4.83$ | $2.28$ | **$2.31$** | $2.07$ | $2.02$ | $2.10$ | **$0.75$** | $0\ /\ 2.0\times 10^{-4}$ |
| Strict $>0.55\,M_\odot$ star-count floor | $15{,}100$ | $4.50$ | $2.12$ | **$2.14$** | $1.92$ | $1.85$ | $1.91$ | **$0.65$** | $0\ /\ 4.0\times 10^{-4}$ |

#### NGC 2419 6-bin radial profile ($R_{\rm GC} = 95.9\text{ kpc}$, $L_V = 4.79 \times 10^5\,L_\odot$, fiducial $M/L_V = 1.903$)

| Dynamical model | Outer bin 6 ($129\text{ pc}$, obs $0.76^{+0.44}_{-0.32}$) | $\chi^2$ fiducial Sample A / A+B | Best SSP $M/L_V \in [1.6, 3.0]$ ($\chi^2$ A) | Best unconstrained $M/L_V$ ($\chi^2$ A) |
|---|---:|---:|---:|---:|
| **Newtonian (Ibata #17 OM anisotropy)** | **$0.95\text{ km s}^{-1}$ (`1.26×`)** | **$4.6$** / $11.1$ | **$2.15$ ($4.0$)** | $2.15$ ($4.0$) |
| Newtonian (GDSAI radial profile) | $0.96\text{ km s}^{-1}$ (`1.27×`) | $10.4$ / $24.1$ | $2.65$ ($4.8$) | $2.65$ ($4.8$) |
| Newtonian (isotropic) | $2.06\text{ km s}^{-1}$ (`2.73×`) | $29.3$ / $10.0$ | $1.60$ ($26.2$) | $1.40$ ($25.6$) |
| **QI Eq. 8 ($\Theta_0 = 8.8\times 10^{26}\text{ m}$, isotropic)** | **$5.37\text{ km s}^{-1}$ (`7.10×`)** | **$236.8$** / $98.7$ | $1.60$ ($209.8$) | $0.10$ ($73.5$) |
| **QI Eq. 8 ($\Theta_0$, Ibata OM anisotropy)** | **$2.62\text{ km s}^{-1}$ (`3.47×`)** | **$65.4$** / $21.3$ | $1.60$ ($55.7$) | $0.40$ ($24.2$) |
| **QI Eq. 8 ($\Theta_0$, GDSAI radial profile)** | **$2.64\text{ km s}^{-1}$ (`3.50×`)** | **$51.1$** / $13.1$ | $1.60$ ($43.6$) | $0.55$ ($23.5$) |
| QI Eq. 8 (early $\Theta = 2.6\times 10^{26}\text{ m}$, OM) | $3.54\text{ km s}^{-1}$ (`4.69×`) | $164.4$ / $75.2$ | $1.60$ ($143.7$) | $0.10$ ($25.7$) |
| Editorial calibrated QI ($\Theta_{\rm A1b}$, GDSAI radial) | $2.37\text{ km s}^{-1}$ (`3.14×`) | $35.8$ / $7.4$ | $1.60$ ($30.4$) | $0.85$ ($21.8$) |
| MOND + MW EFE ($g_{\rm ext} = 0.10\,a_0$, OM / GDSAI) | $2.35\text{–}2.37\text{ km s}^{-1}$ | $50.8\text{–}38.6$ / $14.9\text{–}8.4$ | $1.60$ ($41.9\text{–}32.1$) | $0.55\text{–}0.75$ ($18.5\text{–}18.3$) |
| Editorial QI + Galactic cap (OM) | $2.45\text{ km s}^{-1}$ (`3.24×`) | $63.3$ / $21.4$ | $1.60$ ($52.0$) | $0.45$ ($16.8$) |
| Editorial QI smooth high-$g_N$ gate (OM) | $2.61\text{ km s}^{-1}$ (`3.45×`) | $61.4$ / $19.0$ | $1.60$ ($52.8$) | $0.40$ ($25.5$) |

### 2. Full 155-cluster Baumgardt v4 acceleration plane (`2,095` radial bins, photometric $\Upsilon_V = 1.80$)

![Globular cluster radial acceleration plane across 155 Milky Way clusters](results/fig-2-baumgardt-gc-acceleration-plane.svg)

| Regime slice (`Upsilon_V = 1.80`) | Bins (GCs) | **Newton** $\text{med }\log_{10}(\text{obs}/\text{pred})$ ($\chi^2/N$) | **Published QI Eq. 8** | Calib. QI (`A1b`) | MOND+EFE | Editorial QI+Gal cap |
|---|---:|---:|---:|---:|---:|---:|
| All radial bins (RV + PM) | $2{,}095$ ($155$) | **$+0.013$** ($0.88$) | **$-0.032$** ($1.28$) | $-0.022$ ($1.07$) | $-0.019$ ($0.90$) | $-0.027$ ($0.97$) |
| All pure spectroscopic `RV` bins | $765$ ($152$) | **$+0.010$** ($0.86$) | **$-0.044$** ($1.63$) | $-0.033$ ($1.30$) | $-0.028$ ($0.99$) | $-0.036$ ($1.11$) |
| **Outer low-$g_N$ bound interior ($R \le 0.5\,r_t$, all)** | **$366$ ($111$)** | **$+0.019$** ($1.08$) | **$-0.139$** ($3.38$) | $-0.107$ ($2.41$) | $-0.066$ ($1.43$) | $-0.082$ ($1.73$) |
| **Outer low-$g_N$ bound interior (`RV`-only, excl. NGC 2419)** | **$186$ ($97$)** | **$+0.011$** ($1.14$) | **$-0.170$** ($3.99$) | $-0.138$ ($2.90$) | $-0.085$ ($1.55$) | $-0.106$ ($1.92$) |
| Outer low-$g_N$ near Jacobi boundary ($R > 0.5\,r_t$) | $4$ ($4$) | $+0.192$ ($5.11$) | **$-0.240$** ($7.15$) | $-0.193$ ($5.42$) | $+0.061$ ($3.82$) | $+0.013$ ($3.55$) |
| Outer halo $R_{\rm GC} > 25\text{ kpc}$, low-$g_N$ | $21$ ($14$) | $+0.052$ ($1.77$) | **$-0.222$** ($6.14$) | $-0.175$ ($4.85$) | $-0.137$ ($3.86$) | $-0.173$ ($4.58$) |
| **Outer halo $R_{\rm GC} > 50\text{ kpc}$ (all bins)** | **$9$ ($7$)** | $+0.083$ ($3.30$) | **$-0.303$** ($8.40$) | $-0.256$ ($7.06$) | $-0.160$ ($6.25$) | $-0.194$ ($7.04$) |
| Inner halo $R_{\rm GC} < 15\text{ kpc}$, low-$g_N$, $R \le 0.5\,r_t$ | $285$ ($78$) | **$+0.019$** ($0.89$) | **$-0.128$** ($2.79$) | $-0.094$ ($1.92$) | $-0.052$ ($1.04$) | $-0.066$ ($1.27$) |

### 3. Audit of Scarpa et al. (2007)'s six clusters (editorial match to McCulloch 2026)

![Audit of Scarpa et al. 2007 six inner-halo globular clusters vs Baumgardt v4](results/fig-3-scarpa-2007-six-clusters-audit.svg)

| Cluster | $R_{\rm GC}$ (kpc) | $g_{\rm ext}/a_Q$ | Outer low-$g_N$ / total bins | Outer $R$ range (pc) | Obs outer $\sigma_{\rm los}$ ($\text{km s}^{-1}$) | **Newton** | **QI Eq. 8** | McCulloch 2017 $(GMa_Q)^{1/4}$ | MOND+EFE | Editorial QI+Gal cap |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NGC 6171 (M107) | $3.74$ | $2.33$ | $6 / 17$ | $4.2\text{–}14.9$ | **$2.76$** | $2.35$ | **$3.37$** | $6.37$ | $2.62$ | $2.73$ |
| NGC 5139 ($\omega$ Cen) | $6.50$ | $1.40$ | $4 / 80$ | $29.7\text{–}46.7$ | **$7.73$** | $6.77$ | **$9.00$** | $16.19$ | $7.90$ | $8.15$ |
| NGC 7099 (M30) | $7.36$ | $1.25$ | $8 / 31$ | $6.3\text{–}24.8$ | **$2.42$** | $2.78$ | **$4.12$** | $7.78$ | $3.34$ | $3.49$ |
| NGC 6341 (M92) | $9.85$ | $0.93$ | $3 / 33$ | $13.3\text{–}23.5$ | **$3.10$** | $3.53$ | **$5.10$** | $9.44$ | $4.40$ | $4.56$ |
| NGC 7078 (M15) | $10.76$ | $0.84$ | $3 / 46$ | $16.9\text{–}32.1$ | **$3.67$** | $4.64$ | **$6.48$** | $11.83$ | $5.81$ | $5.98$ |
| NGC 288 | $12.21$ | $0.73$ | $18 / 18$ | $0.6\text{–}27.9$ | **$2.67$** | $2.38$ | **$3.38$** | $6.78$ | $3.05$ | $3.14$ |

## Caveats

1. **Fiducial $\Upsilon_V = 1.80$ & mixed RV/proper-motion bins in the 155-cluster table:** Because $\Upsilon_V = 1.80\,M_\odot/L_{V,\odot}$ lies close to Baumgardt & Hilker (2018)'s mean Newtonian dynamical $M/L_V$, Newton's near-zero overall residual ($+0.013$ to $+0.019\text{ dex}$) is expected for standard old stellar populations; however, QI's low-$g_N$ overprediction persists across the entire stellar-population range $\Upsilon_V \in [1.50, 2.20]$ ($-0.103$ to $-0.178\text{ dex}$ on `low_gn_bound_interior`, $-0.283$ to $-0.325\text{ dex}$ at $R_{\rm GC} > 50\text{ kpc}$, and $-0.239\text{ dex}$ even at an unphysical $\Upsilon_V = 1.00$). Likewise, `veldis.html` combines 765 individual-star radial-velocity (`RV`) bins with 1,330 HST/Gaia proper-motion and IFU bins and treats all 155 population clusters as isotropic (whereas NGC 2419 is radially anisotropic, modelled separately in §1); isolating the 186 pure `RV` low-$g_N$ interior bins (excluding NGC 2419) yields an even stronger QI overprediction ($-0.170\text{ dex}$).
2. **Unresolved binaries, KS vs dispersion Monte Carlo & non-equilibrium alternatives:** Hard binaries inflate $\sigma_{\rm obs}$, so removing them can only widen QI's overprediction in Pal 14 and Pal 4. Gentile et al. (2010) and Frank et al. (2012, reporting $P_{\rm MOND} = 0.19$ and noting *"MOND cannot be ruled out"* on Pal 4's KS test alone) used a shifted-mean KS statistic with lower power against pure variance inflation than our dispersion Monte Carlo (`P <= 6.5e-4` for QI). Alternative MOND-side defences—such as Küpper & Kroupa (2010)'s pericentre "deep freeze" on eccentric orbits or Sanders (2012)'s non-isothermal polytropes for NGC 2419 (disputed by Ibata et al. 2011b)—have not been derived for QI.

## Reproduction

```sh
.venv/bin/python -I 09-analysis/a16-globular-clusters/test_globular_clusters_qi.py
.venv/bin/python -I 09-analysis/a16-globular-clusters/globular_clusters_qi.py
```
