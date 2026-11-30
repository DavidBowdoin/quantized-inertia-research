---
title: "Propulsive Forces using High-Q Asymmetric High Energy Laser Resonators"
authors: [T. S. Taylor]
year: 2017
type: paper
venue: "Journal of the British Interplanetary Society 70:238-243"
doi:
arxiv:
url: "https://bis-space.com/shop/?p=9802"
open_access: false
license: all-rights-reserved
files: [paper.pdf]
status: supports
tags: [laser, propulsion, prediction]
---

# Propulsive Forces using High-Q Asymmetric High Energy Laser Resonators

<!-- local-only-note -->
> 📁 **Local only:** the stored PDF and its rendered figures are kept out of the public repository because this copy's licence (`all-rights-reserved`) does not permit redistribution. Read the paper at [source](https://bis-space.com/shop/?p=9802).

**Citation:** Taylor, T. S. (2017). *Propulsive Forces using High-Q Asymmetric High Energy Laser Resonators*. Journal of the British Interplanetary Society (JBIS), 70, 238–243 (received 6 September 2017; revised & accepted 4 October 2017). BIS refcode 2017.70.238. https://bis-space.com/shop/?p=9802 (the shop listing spells the title "Aysmmetric"). Author affiliation: U.S. Army Space and Missile Defense Command (p. 238).

**TL;DR:** A **third-party engineering proposal** (not by McCulloch; does not define canonical QI) applying McCulloch's quantised inertia (MiHsC) to optical cavities. Combining McCulloch's (2015) EmDrive thrust equation with $Q = 2\pi f_o \Delta t / \xi$ and $\Delta t = 2l/c$, Taylor derives an optical-cavity thrust law scaling as $l^2/(\lambda_o \xi)$ (Eq. 7) and proposes a frustum-shaped $\text{Nd:YVO}_4$ laser resonator ($\lambda_o = 1064\text{ nm}$, $l = 5\text{ cm}$, $W_{\rm big} = 2\text{ cm}$, $W_{\rm small} = 0.5\text{ cm}$, $\xi = 0.1$) predicted to yield $1\text{–}2\text{ mN}$ at $10\text{ mW}$ cavity power ($\approx 100\text{ N/kW}$ cavity, $\approx 30\text{ N/kW}$ electrical at 30% wall-plug efficiency). Neunzig, Weikert & Tajmar (2021/2022) later tested optical resonators and fibre-optic loops and found no net thrust at the nanonewton level.

## Key claims
- Spacecraft flyby anomalies (Galileo $3.92\text{ mm/s}$, NEAR $13.46\text{ mm/s}$, Cassini $0.11\text{ mm/s}$, Rosetta $1.82\text{ mm/s}$) and galaxy rotation curves suggest "unusual short-lived changes in their inertia", which MiHsC attributes to Unruh radiation modified by a Hubble-scale Casimir effect (pp. 238–239).
- The EmDrive (Shawyer 2008, NASA Eagleworks 2017, Tajmar & Fiedler 2015) is the microwave laboratory test; no tests had been reported in the optical regime (pp. 238–240).
- Because $F \propto 1/\lambda_o$ and optical "supermirrors" achieve reflectivities up to $99.99965\%$ (Rempe et al. 1992), a high-$Q$ asymmetric convex–concave Fabry–Pérot laser resonator should produce much larger thrust than microwave cavities (pp. 240–241).
- Proposed experiment (Fig. 8, p. 241): a frustum-shaped $\text{Nd:YVO}_4$ crystal gain medium (serving also as dielectric), anti-reflection coated on its ends, transversely pumped by circumferential arrays of $808\text{ nm}$ diode lasers between a small convex supermirror and a large concave supermirror.

## Key equations
MiHsC modified inertial mass (Eq. 1, p. 239; note Taylor mislabels $\Theta \approx 8.8 \times 10^{26}\text{ m}$ as "distance to the Rindler horizon which is twice the Hubble distance"):
$$ m_i = m\left(1 - \frac{2c^2}{a\Theta}\right) = m\left(1 - \frac{\lambda}{4\Theta}\right) \qquad (1) $$
McCulloch's (2015, *EPL* 111, 60005) frustum thrust law (Eq. 2, p. 239):
$$ F = -\frac{P_{\rm in} Q l}{c}\left(\frac{1}{W_{\rm big}} - \frac{1}{W_{\rm small}}\right) \qquad (2) $$
Cavity quality factor (Eqs. 3–5, p. 240, citing Saleh & Teich 1991), with resonant frequency $f_o$, stored energy $E$, dissipated power $P = \Delta E/\Delta t$, round-trip time $\Delta t = 2l/c$, and fractional loss per round trip $\xi = \Delta E/E$:
$$ Q = \frac{2\pi f_o E}{P} = \frac{2\pi f_o \Delta t}{\xi} \qquad (3, 5) $$
Substituting Eq. (5) with $\Delta t = 2l/c$ and $f_o = c/\lambda_o$ into Eq. (2) gives Taylor's optical-cavity thrust equation (Eq. 7, p. 240):
$$ F = -\frac{4\pi P_{\rm in} l^2}{\lambda_o c \xi}\left(\frac{1}{W_{\rm big}} - \frac{1}{W_{\rm small}}\right) \qquad (7) $$
McCulloch (2018, *J. Space Explor.*) cites Taylor (2017) as the source of $Q = 2\pi f E / P$; see [2018-mcculloch-propellantless-propulsion](../2018-mcculloch-propellantless-propulsion/README.md).

## Data used
- No new experimental data. Uses published flyby-anomaly $\Delta v$ values (Anderson et al. 2007), Shawyer's (2008) claimed $16\text{ mN}$ at $850\text{ W}$ ($Q = 5900$), and laser-mirror / diode-pumped $\text{Nd:YVO}_4$ / SAFE-400 reactor specifications from the literature.

## Results & predictions
- **Baseline lab resonator** ($\lambda_o = 1064\text{ nm}$, $\xi = 0.1$, $l = 5\text{ cm}$, $W_{\rm big} = 2\text{ cm}$, $W_{\rm small} = 0.5\text{ cm}$; Fig. 9, p. 241):
  - At **$10\text{ mW}$** trapped cavity power: **$1\text{ to }2\text{ mN}$** thrust (editorial check: Eq. 7 gives $|F| = 1.48\text{ mN}$).
  - At **$10\text{ W}$** trapped cavity power: **$\sim 1\text{ N}$** thrust ($\approx 100\text{ N/kW}$ of cavity power; at 30% wall-plug efficiency, **$\approx 30\text{ N/kW}$** electrical, "roughly 3 gee acceleration to a one kilogram mass", pp. 241–242).
- **Spacecraft scaling (pp. 241–242):**
  - $10{,}000\text{ kg}$ spacecraft (Fig. 10): $\sim 2\text{ MW}$ wall-plug power for $1g$; two $100\text{ kW}$ SAFE-400 fission reactors ($700\text{ kg}$ each) for $\sim 0.1g$ continuous acceleration.
  - $10\text{ kg}$ CubeSat (Fig. 11): $100\text{ W}$ wall-plug power stated as giving "$6\text{ mN}$ thrust or an acceleration on the order of $0.3\text{ m/s}^2$" (editorial check: $30\text{ N/kW} \times 0.1\text{ kW} = 3\text{ N}$ gives $0.3\text{ m/s}^2$ on $10\text{ kg}$, whereas $6\text{ mN}/10\text{ kg} = 6 \times 10^{-4}\text{ m/s}^2$, so the "$6\text{ mN}$" figure in the text is inconsistent with $0.3\text{ m/s}^2$).
  - Moving to blue or near-UV wavelengths is predicted to triple or more the thrust-to-power ratio (p. 242).
- **Test outcome:** Neunzig, Weikert & Tajmar (2021, *CEAS Space Journal* 14, 45–62; https://doi.org/10.1007/s12567-021-00366-4) tested asymmetric laser resonators, reflective cavities and fibre-optic loops on a dedicated thrust balance. From their abstract: "all devices showed no net thrust within our resolution at the Nanonewton range", which "puts strong limits on all proposed theories like quantised inertia by at least 4 orders of magnitude for the laboratory-scale geometries and power levels used".

## Figures
The stored PDF (6 pages, local only) contains 11 figures: Fig. 1 (EmDrive schematic), Fig. 2 (MiHsC $m_i/m$ vs $a$), Figs. 3–7 (Eq. 7 parameter sweeps vs $P_{\rm in}$, $l$, $\lambda_o$, $\xi$, $W_{\rm small}$), Fig. 8 (asymmetric $\text{Nd:YVO}_4$ laser resonator concept), Fig. 9 (thrust vs cavity power), and Figs. 10–11 (predicted acceleration of $10{,}000\text{ kg}$ and $10\text{ kg}$ craft vs wall-plug power).

## Notable quotes
> "a high-Q asymmetric, but stable, Fabry-Perot laser resonator should produce very large propulsive forces if the theory is correct." (abstract)

> "the net propulsive force generated is a function of the cavity Q and input power." (abstract)

## Criticisms & responses
- **Direct experimental test (null result):** [Neunzig, Weikert & Tajmar 2021/2022](../../03-criticism/2022-neunzig-laser-resonators/README.md). They found no thrust at the nN level, with limits on QI "by at least 4 orders of magnitude".
- The EmDrive results that motivated the paper were later attributed to experimental artefacts by the same Dresden group: [2021-tajmar-emdrive-false-positive](../../03-criticism/2021-tajmar-emdrive-false-positive/README.md), [2022-neunzig-emdrive-thrust](../../03-criticism/2022-neunzig-emdrive-thrust/README.md).
- The flyby anomalies cited as motivation remain unexplained but contested; see [flyby-anomaly](../../02-evidence/flyby-anomaly.md).

## Related
- Evidence: [propulsion](../../02-evidence/propulsion.md), [emdrive](../../02-evidence/emdrive.md), [lab-tests](../../02-evidence/lab-tests.md), [flyby-anomaly](../../02-evidence/flyby-anomaly.md)
- Sources: [2015-mcculloch-emdrive-epl](../2015-mcculloch-emdrive-epl/README.md), [2015-mcculloch-emdrive-pip](../2015-mcculloch-emdrive-pip/README.md), [2017-mcculloch-emdrives-dielectrics](../2017-mcculloch-emdrives-dielectrics/README.md), [2008-mcculloch-flyby-anomalies-mnras](../2008-mcculloch-flyby-anomalies-mnras/README.md), [2018-mcculloch-propellantless-propulsion](../2018-mcculloch-propellantless-propulsion/README.md), [2022-neunzig-laser-resonators](../../03-criticism/2022-neunzig-laser-resonators/README.md), [2018-tajmar-spacedrive](../../04-experiments/2018-tajmar-spacedrive/README.md)
