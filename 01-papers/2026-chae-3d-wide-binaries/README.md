---
title: "Detection of Gravitational Anomaly at Low Acceleration from a Highest-quality Sample of 36 Wide Binaries with Accurate 3D Velocities"
authors: [Kyu-Hyun Chae, Byeong-Cheol Lee, Xavier Hernandez, Valeri G. Orlov, Dongwook Lim, David A. Turnshek, Young-Wook Lee]
year: 2026
type: preprint
venue: "arXiv preprint (AASTeX7 draft, v4)"
doi: null
arxiv: 2601.21728
url: "https://arxiv.org/abs/2601.21728"
open_access: true
license: CC-BY-4.0
files: [paper.pdf, figures/fig-16-gamma-posteriors.png, figures/fig-18-gamma-vs-gn.png]
status: neutral
role: background
tags: [wide-binaries, gaia, radial-velocities, 3d-velocities, mond, qumond, external-field-effect, preprint]
---

# Detection of Gravitational Anomaly at Low Acceleration from a Highest-quality Sample of 36 Wide Binaries with Accurate 3D Velocities

**Citation:** Chae, K.-H., Lee, B.-C., Hernandez, X., Orlov, V. G., Lim, D., Turnshek, D. A., & Lee, Y.-W. (2026). *Detection of Gravitational Anomaly at Low Acceleration from a Highest-quality Sample of 36 Wide Binaries with Accurate 3D Velocities*. arXiv:[2601.21728](https://arxiv.org/abs/2601.21728) (v4, 5 Nov 2026; 40 pp. + appendices; `paper.pdf` is arXiv v4, CC BY 4.0). Dataset and code: Zenodo `10.5281/zenodo.22803893`.

**TL;DR:** Assembling 36 nearby ($d < 150\text{ pc}$) wide binaries at $g_N < 10^{-9.1}\text{ m s}^{-2}$ with precise relative radial velocities ($\sigma_{v_r} < 100\text{ m s}^{-1}$, median $47\text{ m s}^{-1}$) vetted by multi-epoch spectroscopy, speckle interferometry, CMD cuts, `RUWE < 1.25`, and Hipparcos–Gaia proper-motion consistency, Chae et al. infer an effective gravity boost $\gamma \equiv G/G_N = 1.60^{+0.24}_{-0.14}$ ($\Gamma \equiv \log_{10}\sqrt{\gamma} = 0.102^{+0.028}_{-0.021}$ for $g_N < 10^{-9.1}\text{ m s}^{-2}$; $0.132^{+0.035}_{-0.027}$ for $g_N < 10^{-9.5}\text{ m s}^{-2}$). Two pairs (`TYC 259-236-1`/`906-1` and `HD 189739`/`189760`) exceed Newtonian escape velocity ($v_{\text{obs}}/v_{\text{escN}} = 1.68$ and $1.15$); removing them lowers the signal to $\Gamma = 0.042^{+0.027}_{-0.024}$ ($\gamma \approx 1.21$, $\approx 1.8\sigma$) overall and $\Gamma = 0.085^{+0.059}_{-0.045}$ ($\gamma \approx 1.48$) at $g_N < 10^{-10.1}\text{ m s}^{-2}$, matching QUMOND+EFE. **Quantized Inertia is not mentioned.**

## Key claims
- **Background observational & MOND test (not QI):** Moves from 2D sky-plane population statistics to per-system Bayesian 3D velocity + sky-position inference consolidated across 36 vetted wide binaries in the low-acceleration regime ($10^{-11} < g_N < 10^{-9}\text{ m s}^{-2}$).
- Speckle imaging of 390 wide binaries at the 2.1 m OAN-SPM telescope shows $\sim 5\%$ host resolvable faint companions, allowing resolved contaminants to be removed directly alongside multi-epoch RV stability checks (LCO/NRES, Gemini MAROON-X, HARPS, APOGEE).
- Consolidated $\Gamma$ rises from zero above $10^{-9}\text{ m s}^{-2}$ to positive values below $10^{-9.5}\text{ m s}^{-2}$, ruling out Newtonian gravity at $\gtrsim 5\sigma$ under the authors' per-system geometric deprojection + consolidation framework.
- Two clean pairs have 3D relative speeds above Newtonian escape (`#3`: $s = 19.32\text{ kau}$, $v_{\text{obs}} = 0.755 \pm 0.091\text{ km s}^{-1}$, $v_{\text{obs}}/v_{\text{escN}} = 1.682$; `#59`: $s = 5.79\text{ kau}$, $v_{\text{obs}} = 0.945 \pm 0.039\text{ km s}^{-1}$, $v_{\text{obs}}/v_{\text{escN}} = 1.152$), which the authors argue have negligible 3D fly-by probability ($\lesssim 0.04$ expected across $2 \times 10^6$ stars within $150\text{ pc}$).

## Key equations
Logarithmic velocity-boost parameter and effective gravitational constant (Eq. 1):
$$\Gamma \equiv \log_{10}\sqrt{\gamma} \equiv \log_{10}\sqrt{\frac{G}{G_N}}, \qquad \gamma = 10^{2\Gamma}$$
Phase-occupancy prior along an elliptical orbit (Eq. 3):
$$f_{\text{pr}}(\Delta\phi) = \frac{(1 - e^2)^{3/2}}{2\pi\,[1 + e\cos(\Delta\phi)]^2}$$

## Data used
- 36 clean wide binaries within $d < 150\text{ pc}$ ($g_N < 10^{-9.1}\text{ m s}^{-2}$, `RUWE < 1.25`, narrow CMD locus, Hipparcos–Gaia PM agreement, consistent component metallicities) selected from 75 basic-cut and 306 candidate Gaia DR3 + RV systems.
- Sky-plane velocity precision $\sigma_{v_p} < 20\text{ m s}^{-1}$ (median $7.5\text{ m s}^{-1}$); relative RV precision $\sigma_{v_r} < 100\text{ m s}^{-1}$ (median $47\text{ m s}^{-1}$, corrected for gravitational redshift and convective blueshift where available).

## Results & predictions
- **Full 36-pair clean sample:** $\Gamma = 0.102^{+0.028}_{-0.021}$ ($\gamma = 1.60^{+0.24}_{-0.14}$, quoting halves of 95.4% bounds in v4; v1 reported $1.60^{+0.17}_{-0.14}$) for $g_N < 10^{-9.1}\text{ m s}^{-2}$, and $\Gamma = 0.132^{+0.035}_{-0.027}$ ($\gamma \approx 1.84$) for $g_N < 10^{-9.5}\text{ m s}^{-2}$ ($2\sigma$ range $1.32 < \gamma < 2.07$).
- **Excluding the two $v_{\text{obs}} > v_{\text{escN}}$ systems (`#3` and `#59`):** $\Gamma = 0.042^{+0.027}_{-0.024}$ ($\gamma \approx 1.21$, $\approx 1.8\sigma$ above Newton) for $g_N < 10^{-9.1}\text{ m s}^{-2}$, $\Gamma = 0.057^{+0.035}_{-0.031}$ ($\gamma \approx 1.30$) for $g_N < 10^{-9.5}\text{ m s}^{-2}$, and $\Gamma = 0.085^{+0.059}_{-0.045}$ ($\gamma \approx 1.48$) in the lowest bin $g_N < 10^{-10.1}\text{ m s}^{-2}$, matching Pflamm-Altenburg (2025)'s numerical QUMOND+EFE curve ($\gamma \approx 1.4\text{–}1.5$).

## Figures
![Fig. 16 — Individual (thin blue) and consolidated (thick red) posterior PDFs of Γ for the 36-binary clean sample, with (left) and without (right) the two η_r > 1 systems, and excluding the transition regime (bottom). Rendered PDF p. 25.](figures/fig-16-gamma-posteriors.png)

![Fig. 18 — Inferred Γ across internal acceleration g_N for the 36 low-acceleration wide binaries plus 23 high-acceleration pairs from Chae (2026), with (grey) and without (red) the two η_r > 1 pairs, compared against MOND+EFE numerical curves. Rendered PDF p. 29.](figures/fig-18-gamma-vs-gn.png)

## Notable quotes
> "This strong anomaly is dominated by two systems (the pairs of HD 189739, HD 189760, and TYC 259-236-1, TYC 259-906-1) that have 3D relative velocities exceeding their estimated Newtonian escape velocities." (p. 1, abstract)

> "Our 2σ range of the boost factor 1.32 < γ < 2.07 can be consistent with some nonstandard theories of gravity including MOND gravity models" (p. 39)

## Criticisms & responses
- **Direct reanalysis of the same 36 binaries ([Saad & Ting 2026](../2026-saad-3d-wide-binaries/README.md)):** Using a hierarchical Bayesian forward model with an independent semi-major axis parameter ($P(a) \propto a^{-1}$ below $5\text{ kau}$, $a^{-1.6}$ above $5\text{ kau}$) and a Student-$t_5$ RV likelihood, Saad & Ting obtain $\gamma = 1.00^{+0.24}_{-0.19}$ (consistent with Newton), while reproducing $\gamma = 1.56^{+0.21}_{-0.18}$ when replacing $a$ with Chae et al.'s geometric deprojection of observed $r_\perp$. They also note that cross-instrument absolute RV zero-point offsets ($\sim 100\text{ m s}^{-1}$), ~15% mass/distance errors, or residual companions can produce apparent $v_{\text{obs}} > v_{\text{escN}}$ outliers.
- **Saglia et al. (2025, *A&A* 699, A151):** Supplied HARPS RVs for overlapping pairs and found Newtonian Keplerian orbits adequate for nearly all systems (with one fast pair, `#59`).
- **Editorial (relevance to QI):** Although the full-sample $\gamma = 1.60^{+0.24}_{-0.14}$ slightly exceeds MOND+EFE ($\approx 1.4\text{–}1.5$), removing the two escape-exceeding pairs drops the deep-bin boost to $\gamma \approx 1.48$ (and Saad & Ting's forward model gives $1.00^{+0.24}_{-0.19}$). Even $1.32 < \gamma < 2.07$ ($2\sigma$) remains below [McCulloch & Lucio (2019)](../2019-mcculloch-wide-binaries/README.md)'s no-EFE prediction at $g_N < 10^{-10.1}\text{ m s}^{-2}$ ($\gamma_{\text{ML19}} \gtrsim 3.0$, or $\gamma_{\text{Eq8}} \gtrsim 2.0$; see [A8](../../09-analysis/a8-gaia-dr4-wide-binaries/README.md)). No response from McCulloch to this 3D sample was found.

## Related
- Evidence: [wide-binaries](../../02-evidence/wide-binaries.md)
- Analyses: [A8](../../09-analysis/a8-gaia-dr4-wide-binaries/README.md), [A15](../../09-analysis/a15-solar-system-bound-criterion/README.md)
- Sources: [2026-saad-3d-wide-binaries](../2026-saad-3d-wide-binaries/README.md), [2023-chae-wide-binaries](../2023-chae-wide-binaries/README.md), [2026-chae-wide-binary-anomaly](../2026-chae-wide-binary-anomaly/README.md), [2026-cookson-wide-binary-quality](../2026-cookson-wide-binary-quality/README.md), [2023-banik-gaia-dr3-wide-binaries](../../03-criticism/2023-banik-gaia-dr3-wide-binaries/README.md), [2019-mcculloch-wide-binaries](../2019-mcculloch-wide-binaries/README.md)
