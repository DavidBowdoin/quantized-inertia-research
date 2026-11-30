---
title: "No Gravitational Anomaly in Wide Binaries from Forward Modeling of 3D Orbits"
authors: [Serat M. Saad, Yuan-Sen Ting]
year: 2026
type: paper
venue: "The Open Journal of Astrophysics 9 (September 2026)"
doi: 10.33232/001c.170182
arxiv: 2603.11015
url: "https://doi.org/10.33232/001c.170182"
open_access: true
license: CC-BY-4.0
files: [paper.pdf, figures/fig-2-3-gamma-posteriors-and-model.png, figures/fig-9-injection-recovery.png]
status: neutral
role: background
tags: [wide-binaries, gaia, radial-velocities, 3d-velocities, newtonian-gravity, mond, statistics, bayesian]
---

# No Gravitational Anomaly in Wide Binaries from Forward Modeling of 3D Orbits

**Citation:** Saad, S. M., & Ting, Y.-S. (2026). *No Gravitational Anomaly in Wide Binaries from Forward Modeling of 3D Orbits*. The Open Journal of Astrophysics, 9 (September 2026). https://doi.org/10.33232/001c.170182. arXiv:[2603.11015](https://arxiv.org/abs/2603.11015) (v2, 9 Sep 2026; 12 pp.; `paper.pdf` is the OJA/arXiv v2 copy, CC BY 4.0). Code: `https://github.com/seratsaad/wb3d-gamma`.

**TL;DR:** Reanalysing the exact 36 wide-binary 3D-velocity sample of [Chae et al. (2026)](../2026-chae-3d-wide-binaries/README.md) with a hierarchical Bayesian model that forward-models full 3D Keplerian orbital elements under an independent broken power-law semi-major axis prior ($P(a) \propto a^{-1}$ for $a \le 5\text{ kau}$, $a^{-1.6}$ for $a > 5\text{ kau}$), Saad & Ting infer a global gravity boost $\gamma \equiv G_{\text{eff}}/G_N = 1.00^{+0.24}_{-0.19}$ (95% CI `[0.66, 1.54]`, completely consistent with Newton). When they replace the independent semi-major axis $a$ with Chae et al.'s geometric deprojection of observed projected separation $r_\perp$, the identical pipeline shifts by $\Delta\gamma \approx +0.56$ to $\gamma = 1.56^{+0.21}_{-0.18}$, identifying the latent-scale parameterization as the source of the claimed 3D anomaly. **Quantized Inertia is not mentioned.**

## Key claims
- **Background Bayesian 3D orbit reanalysis (not QI):** Fits a single global boost $\gamma = G_{\text{eff}}/G_N$ across all 36 wide binaries from [Chae et al. (2026)](../2026-chae-3d-wide-binaries/README.md) using Hamiltonian Monte Carlo (NUTS in PyMC), predicting $\{r_\perp, \Delta v_r, \Delta\mu_\alpha, \Delta\mu_\delta\}$ from six per-system orbital elements $\{a, e, i, \Omega, \omega, M\}$ and stellar masses $\{M_1, M_2\}$.
- Treating semi-major axis $a$ as an independent latent parameter with a physically motivated broken power-law prior gives $\gamma = 1.00^{+0.24}_{-0.19}$ ($P(\gamma > 1) = 0.50$).
- Replacing $a$ with geometric deprojection $r_{\text{true}} = r_\perp / \sqrt{\cos^2\phi + \cos^2 i \sin^2\phi}$ (tying the 3D orbital scale directly to the observed $r_\perp$ rather than forward-predicting $r_\perp$) shifts the posterior to $\gamma = 1.56^{+0.21}_{-0.18}$ ($1.59^{+0.23}_{-0.19}$ when $\sigma_{r_\perp}$ is also set to zero), reproducing Chae et al.'s $\gamma \approx 1.60$.
- Five Newtonian ($\gamma_{\text{true}} = 1$) synthetic injection–recovery catalogues matched system-by-system to the 36 binaries recover $\gamma = \{0.69, 0.88, 0.95, 1.04, 1.10\}$ (median $0.95$, mean $0.93$, scatter $0.14$), confirming the forward model is unbiased.
- **High-velocity outliers (Appendix D):** Six of the 36 systems have central $v_{\text{obs}} > \sqrt{2 G_N M_{\text{tot}}/r_\perp}$ (three $> 2\sigma$, one $> 3\sigma$). Fitted alone they prefer $\gamma \approx 4$ (above MOND), which the authors attribute to multi-instrument/multi-epoch absolute RV zero-point offsets ($\sim 124\text{ m s}^{-1}$ in the most extreme pair), ~15% mass/distance errors, residual close companions, or unbound pairs; excluding those 4 or 6 pairs shifts the baseline $\gamma$ by less than one posterior width.

## Key equations
Forward velocity scaling and broken power-law semi-major axis prior (Eqs. 4–5, 12, 14):
$$\mathbf{v}_{\text{orb}} = \sqrt{\gamma}\,\dot{\mathbf{r}}_{\text{orb}}, \qquad P(a)\,da \propto \begin{cases} a^{-1}\,da & a \le 5\text{ kau} \\ a^{-1.6}\,da & a > 5\text{ kau} \end{cases}, \qquad \Delta v_{r,\text{obs}} \sim t_5\!\left(\Delta v_{r,\text{model}},\, \sqrt{\sigma_{\Delta v_r}^2 + \sigma_{\text{jitter}}^2}\right)$$

## Data used
- The exact 36 wide-binary dataset compiled by [Chae et al. (2026)](../2026-chae-3d-wide-binaries/README.md) (Gaia DR3 astrometry, Gaia FLAME / Chae 2023 masses, and HARPS, MAROON-X, LCO/NRES, and APOGEE radial velocities), with Hwang et al. (2022) separation-dependent eccentricity priors.

## Results & predictions
- **Baseline forward model (independent $a$, broken power law):** $\gamma = 1.00^{+0.24}_{-0.19}$ (68% CI `[0.81, 1.24]`, 95% CI `[0.66, 1.54]`).
- **Geometric $r_{\text{true}}$ deprojection (Chae-like):** $\gamma = 1.56^{+0.21}_{-0.18}$ (`[1.38, 1.77]`), or $\gamma = 1.59^{+0.23}_{-0.19}$ (`[1.40, 1.82]`) with exact $r_\perp$ ($\Delta\gamma \approx 0.03$ from $\sigma_{r_\perp}$ vs $\Delta\gamma \approx 0.56$ from the $a$ parameterization).
- Consistent with Mahmud Saad & Ting (2025, `arXiv:2512.19652`), where 3D forward modelling of the single-instrument C3PO differential-RV wide-binary sample disfavoured canonical $a_0 = 1.2 \times 10^{-10}\text{ m s}^{-2}$ at $\sim 2\text{–}3\sigma$.

## Figures
![Figs. 2 & 3 — Top: posterior distributions of γ (left) and Γ = log₁₀√γ (right) for the independent-a broken power-law model (blue, γ = 1.00) vs geometric r_true deprojection (orange, γ = 1.56). Bottom: diagram showing the exact branch point where the two models diverge. Rendered PDF p. 6.](figures/fig-2-3-gamma-posteriors-and-model.png)

![Fig. 9 — Synthetic Newtonian injection–recovery check (γ_true = 1, orange, recovered 1.04) overlaid on the real 36-binary posterior (blue, γ = 1.00), well separated from Chae et al.'s γ ≈ 1.6. Rendered PDF p. 12.](figures/fig-9-injection-recovery.png)

## Notable quotes
> "The two models are identical in every respect except the treatment of the three-dimensional separation, yet the inferred γ differs by Δγ ≈ 0.56, shifting from a result consistent with Newtonian gravity to one consistent with the reported gravitational anomaly." (§4.1, p. 5)

> "Fitted on their own, by contrast, the high-velocity systems prefer γ ≈ 4, well above any MOND-predicted boost, which is the behaviour expected of contaminated or unbound pairs rather than of a universal modification of gravity." (Appendix D, p. 12)

## Criticisms & responses
- **Relationship to [Chae et al. (2026)](../2026-chae-3d-wide-binaries/README.md) v4 (5 Nov 2026):** Chae et al. argue that genuine near-periastron orbits or non-Newtonian bound pairs should not be down-weighted as outliers, and that removing their two $v_{\text{obs}} > v_{\text{escN}}$ systems still leaves a $\sim 1.8\sigma$ positive consolidated $\Gamma$ ($\gamma \approx 1.21$ overall, $\gamma \approx 1.48$ at $g_N < 10^{-10.1}\text{ m s}^{-2}$) under their per-system geometric deprojection method; v4 does not explicitly cite Saad & Ting's semi-major-axis prior comparison.
- **Sample size:** With $N = 36$ binaries spanning $10^{-11} < g_N < 10^{-9}\text{ m s}^{-2}$, the 95% credible interval `[0.66, 1.54]` is wide enough that a modest EFE-capped boost ($\gamma \approx 1.2\text{–}1.4$) is not individually excluded at $> 2\sigma$ by these 36 pairs alone, whereas a global $\gamma \gtrsim 2$ lies well outside the 95% interval.
- **Editorial (relevance to QI):** Reinforces that the apparent $\gamma \approx 1.6$ 3D boost in Chae et al. (2026) depends critically on geometric deprojection vs forward semi-major axis priors (compare our $(s/a)^{\beta_a - 1}$ Bayes conditioning in [A8](../../09-analysis/a8-gaia-dr4-wide-binaries/README.md)), and shows that population-level 3D wide-binary kinematics remain incompatible with [McCulloch & Lucio (2019)](../2019-mcculloch-wide-binaries/README.md)'s large no-EFE boost.

## Related
- Evidence: [wide-binaries](../../02-evidence/wide-binaries.md)
- Analyses: [A8](../../09-analysis/a8-gaia-dr4-wide-binaries/README.md)
- Sources: [2026-chae-3d-wide-binaries](../2026-chae-3d-wide-binaries/README.md), [2026-chae-wide-binary-anomaly](../2026-chae-wide-binary-anomaly/README.md), [2026-cookson-wide-binary-quality](../2026-cookson-wide-binary-quality/README.md), [2026-boufourou-estimator-forensics](../2026-boufourou-estimator-forensics/README.md), [2023-banik-gaia-dr3-wide-binaries](../../03-criticism/2023-banik-gaia-dr3-wide-binaries/README.md), [2019-mcculloch-wide-binaries](../2019-mcculloch-wide-binaries/README.md)
