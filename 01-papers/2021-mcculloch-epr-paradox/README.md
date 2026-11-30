---
title: "The EPR paradox and the uncertainty principle"
authors: [Michael Edward McCulloch, Jaume Giné]
year: 2021
type: paper
venue: "Modern Physics Letters B 35(04), 2150072"
doi: 10.1142/s021798492150072x
arxiv:
url: "https://doi.org/10.1142/s021798492150072x"
open_access: false
license: unknown
files: [paper.pdf]
status: supports
tags: [quantum-foundations, derivation, horizons, uncertainty-principle, entanglement, landauer]
---

# The EPR paradox and the uncertainty principle

<!-- local-only-note -->
> 📁 **Local only:** the stored PDF and its rendered figures are kept out of the public repository because this copy's licence (`unknown`) does not permit redistribution. Read the paper at [doi:10.1142/s021798492150072x](https://doi.org/10.1142/s021798492150072x).

**Citation:** McCulloch, M. E. & Giné, J. (2021). *The EPR paradox and the uncertainty principle*. Modern Physics Letters B, 35(04), 2150072 (published online 18 January 2021). https://doi.org/10.1142/s021798492150072x. The stored PDF (`paper.pdf`, local only) is the 11-page author manuscript (`epr12.pdf`, dated 16 July 2020; acknowledges DARPA grant `HR001118C0125`, MINECO `2017-84383-P`, and AGAUR `2017SGR 1276`, p. 9). Page numbers below refer to this manuscript.

**TL;DR:** The authors propose a "simple resolution" of the EPR paradox using the Mandelstam–Tamm energy–time uncertainty relation and the Fulling–Davies–Unruh temperature. Because an isolated entangled pair undergoes minimal acceleration/interaction while separating, its Unruh-radiation energy uncertainty $\Delta E = \hbar a/(2\pi c)$ is small, forcing $\Delta t \ge \pi c/a$ (Eq. 10). Setting an average absolute acceleration $\bar{a}_m \approx v^2/d$ yields $\Delta t \ge \pi \tau / \gamma^2 > \tau$ (where $\gamma = v/c < 1$ and $\tau = d/c$), which they interpret as making the present and past values of an observable indistinguishable, so a measurement yields the same value as when the particles were together. They argue qualitatively that this erasure of past/present distinction should release heat by Landauer's principle, without giving a numerical estimate.

## Key claims
- Standard interpretations of quantum mechanics (Copenhagen, Many Worlds, Wheeler–Feynman/Transactional) "fail to explain the EPR paradox totally in a way that [can] be accepted by the whole community"; Relational QM (Smerlak & Rovelli 2007; Yang 2019) and virtual-particle entanglement (Melkikh 2017) are discussed as partial precursors (pp. 1–4).
- Using Mandelstam–Tamm's energy–time uncertainty relation $\Delta H \tau_A \ge \hbar/2$ (with $\tau_A$ the time for $\langle A\rangle$ to change by $\Delta A$) and thermalised Unruh radiation $\Delta E = k_B T = \hbar a/(2\pi c)$, the authors obtain $\Delta t \ge \pi c/a$ (Eq. 10, p. 7).
- Evaluating $\bar{a}_m \approx v^2/d$ gives $\Delta t \ge \pi \tau/\gamma^2$, which exceeds the separation time $\tau = d/c$ for $v < c$, so "the present and past become indistinguishable because when we measure an observable in the system its value is the same as if the two particle were still together or very close" (abstract, p. 1; p. 8).
- Destroying information as past and present become indistinguishable must release heat by Landauer's principle, making the proposal "testable" (abstract, p. 1; §3, p. 9).

## Key equations
Spin-singlet state (Eq. 1, p. 2) and photon decay energy (Eq. 3, p. 5; editorial note: Eq. 1 swaps the $e, p$ subscripts in the second term and Eq. 3 prints $m_\pm = m_0 c^2/\sqrt{1-v^2/c^2}$ with an extra $c^2$):
$$ |\psi\rangle = \frac{1}{\sqrt{2}}\left(|+z\rangle_e \otimes |-z\rangle_p - |-z\rangle_p \otimes |+z\rangle_e\right), \qquad E = h\nu = m_+ c^2 + m_- c^2 \qquad (1, 3) $$
Fulling–Davies–Unruh temperature and energy–time uncertainty relation (Eqs. 4–5, pp. 6; Mandelstam–Tamm form in Eqs. 6–9, pp. 6–7):
$$ T = \frac{\hbar a}{2\pi c k_B}, \qquad \Delta E\,\Delta t \ge \frac{\hbar}{2}, \qquad \tau_A := \frac{\Delta A}{|d\langle A\rangle/dt|}, \qquad \Delta H\,\tau_A \ge \frac{\hbar}{2} \qquad (4, 5, 8, 9) $$
Substituting $\Delta E = k_B T = \hbar a/(2\pi c)$ into Eq. (5) gives Eq. (10) (p. 7)—matching McCulloch's 2026 video recollection verbatim:
$$ \Delta t \ge \frac{\pi c}{a} \qquad (10) $$
Taking the average absolute acceleration over the journey of distance $d$ and duration $t_T = d/v_m$ as $\bar{a}_m = v_m/t_T \approx v^2/d$, with $\gamma = v/c < 1$ and $\tau = d/c$ (p. 8):
$$ \Delta t \ge \frac{\pi c d}{v^2} = \frac{\pi}{\gamma^2}\frac{d}{c} = \frac{\pi\tau}{\gamma^2} $$

**Note on McCulloch's 2026 videos:** He cites $\Delta t = \pi c/a$ from this paper (`20260609-7j2WhINkeBU [03:22]–[03:53]`, `20260709-hz0quXSbJXk [04:07]`) and a later variant $\Delta t = \pi c/(2.7a)$ using $\Delta E = 2.7 k_B T$ (`20261102-0a28qSaGPsA [03:57]`). Transcripts: [2017-mcculloch-youtube-channel](../../07-media/2017-mcculloch-youtube-channel/README.md) (local only).

## Data used
- None (conceptual/theoretical paper).

## Results & predictions
- **Qualitative prediction only:** heat release by Landauer's principle when past and present become indistinguishable upon measurement of an entangled pair (§3, p. 9). **No numerical estimate** of the heat release is given anywhere in the paper.
- Predicts that time is "porous" in isolated, weakly interacting quantum systems (e.g., neutrinos), with $\tau_A \to \infty$ as $a \to 0$ (p. 9).

## Figures
None (the 11-page manuscript contains no figures).

## Notable quotes
> "the present and past become indistinguishable because when we measure an observable in the system its value is the same as if the two particle were still together or very close." (abstract, p. 1)

> "This links time uncertainty more closely with the concept of change and implies that time is 'porous' in an isolated simple quantum system in the sense that their observables does not change their values." (p. 9)

## Criticisms & responses
- No published critique of this specific paper was found in a brief search. Crossref recorded 2 citing works as of 2026-10.
- **Bell's theorem:** Bell (1964) and Aspect, Grangier & Roger (1982) are cited explicitly in §1 (p. 2, refs. [2, 4]) as ruling out local hidden variables. However, the paper does not derive the quantum-mechanical Bell correlation function ($\cos\theta$) or show quantitatively how $\Delta t \ge \pi\tau/\gamma^2$ reproduces violations of Bell inequalities across arbitrary measurement angles.
- **Editorial check (kinematics & Mandelstam–Tamm):** On p. 8, the paper defines $\bar{a}_m = v_m / t_T \approx v^2/d$ for a particle that accelerates over $t_1$, coasts at constant velocity $v$ for $t_2 \gg t_1, t_3$, and decelerates over $t_3$; for a coasting particle, $v/t_T$ is not its instantaneous acceleration (and Unruh radiation requires proper acceleration, which is zero during the coasting phase). Furthermore, Mandelstam–Tamm's $\tau_A \to \infty$ when $[A, H] = 0$ simply means conserved observables have constant expectation values—it does not make past and present space-like events indistinguishable or erase information in Landauer's sense.
- The paper is listed here as QI-adjacent. It extends the horizon/uncertainty-principle reasoning McCulloch uses for inertia and gravity to quantum foundations.

## Related
- Evidence: [derivation](../../02-evidence/derivation.md), [other-anomalies](../../02-evidence/other-anomalies.md)
- Sources: [2014-mcculloch-gravity-uncertainty](../2014-mcculloch-gravity-uncertainty/README.md), [2016-mcculloch-relativity-uncertainty](../2016-mcculloch-relativity-uncertainty/README.md), [2018-gine-casimir-uncertainty](../2018-gine-casimir-uncertainty/README.md), [2020-mcculloch-information-theory](../2020-mcculloch-information-theory/README.md), [2017-mcculloch-information-loss](../2017-mcculloch-information-loss/README.md)
