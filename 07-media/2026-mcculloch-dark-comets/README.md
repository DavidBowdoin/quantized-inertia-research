---
title: "Mysterious Drifting Asteroids"
authors: [Mike McCulloch]
year: 2026
type: talk
venue: "YouTube video (Mike McCulloch channel)"
doi: null
arxiv: null
url: "https://www.youtube.com/watch?v=aZQEEdB22yI"
open_access: true
license: null
files: []
status: supports
tags: [video, dark-comets, asteroids, minimum-acceleration, non-gravitational-acceleration, inertial-mass, solar-system]
---

# Mysterious Drifting Asteroids

**Citation:** McCulloch, M. (2026, 18 November). *Mysterious Drifting Asteroids*. YouTube video, 8:28. <https://www.youtube.com/watch?v=aZQEEdB22yI>. Transcript: `07-media/2017-mcculloch-youtube-channel/transcripts/20261118-aZQEEdB22yI-mysterious-drifting-asteroids.txt` (local only, from YouTube auto-captions). This note also covers *Dark Comets* (12 November 2026, 6:18, <https://www.youtube.com/watch?v=OU7zrg1-iYU>; transcript `07-media/2017-mcculloch-youtube-channel/transcripts/20261112-OU7zrg1-iYU-dark-comets.txt`) and *Inertia is Relative* (20 November 2026, 3:48, <https://www.youtube.com/watch?v=VSKxvTYEgnw>; transcript `07-media/2017-mcculloch-youtube-channel/transcripts/20261120-VSKxvTYEgnw-inertia-is-relative.txt`). Times below are from the captions.

**TL;DR:** Three short, unreviewed videos about the "dark comets" of Seligman et al. (2023): near-Earth asteroids with non-gravitational accelerations but no visible coma. McCulloch argues that five objects with out-of-ecliptic accelerations stay above QI's minimum acceleration of about 2 × 10⁻¹⁰ m/s². He estimates that outgassing would exhaust their volatiles in about 2,000 years. He proposes, without calculation, that each interaction has its own inertial mass, so the asteroids respond more strongly to the Galaxy's gravity. None of this is published. Two of the ideas (a separate floor for each component, and per-interaction inertia) are not in his papers.

## What he says
**20261112, *Dark Comets***
- **Context [00:35]–[01:06]:** testing QI where its minimum acceleration should show, as with galaxy edges, wide binaries and Jupiter-mass binary objects, which "did not go below the QI minimum" (his 2025 paper).
- **Data [01:06]–[02:13]:** Seligman et al. 2023, a plot of non-gravitational acceleration against magnitude. The unit is "astronomical units per per day squared", which he calls "very similar to meters per second per second" [01:39].
- **The floor [02:46]:** he draws the QI minimum, captioned as "about 10 to the minus two times 10 to the minus 10" m/s² (garbled; elsewhere he says 2 × 10⁻¹⁰).
- **A separate floor for each component [03:20]–[04:26]:** Yarkovsky (along-track) and radiation-pressure (radial) accelerations may lie below the line, because other accelerations act in those directions.
- **Out of the plane [04:26]–[05:30]:** five objects (orange diamonds) accelerate out of the plane of the Solar System, where "there'll be very few other accelerations acting on them". These "do seem to respect the QI minimum acceleration", like the Jupiter-mass binary objects.

**20261118, *Mysterious Drifting Asteroids***
- **Recap [00:05]–[02:50]:** Yarkovsky and radiation-pressure accelerations can fall below the QI minimum because other accelerations along those directions mask it.
- **Floor [03:23]–[03:56]:** QI "should preclude" an out-of-ecliptic acceleration below "about two times 10 to minus 10 m per second per second"; all five are above it.
- **Outgassing estimate [04:29]–[06:39]:** radius "about 12 m", density "about 2,000 kg/m³", mass "about 7 * 10 ^ 7 kg", volatiles "10%" (he quotes 10–30%), acceleration "something like 5 * 10 ^ -10 m/s/s". By conservation of momentum the gas "would have run out" in "about 2,000 years", far less than ages of "millions of years". He calls it an order-of-magnitude estimate.
- **Interpretation [06:39]–[07:47]:** "the short answer is I don't know". Perhaps reduced inertia in that direction makes them respond more to "the gravitational field of the galaxy".

**20261120, *Inertia is Relative***
- **Per-interaction inertia [01:09]–[02:14]:** an asteroid's inertial mass for its solar orbit depends on its high acceleration relative to the Sun, so it is barely changed. But "you have to have a different inertial mass for every single interaction". Its acceleration relative to the Galaxy, perpendicular to the ecliptic, is tiny, so that inertial mass "goes down".
- **Status [02:47]:** "I haven't worked it out exactly mathematically yet and I haven't tested empirically either."

## Claims & caveats (editorial)
- **Editorial check: units.** 1 au/day² = 1.496 × 10¹¹ m / (86,400 s)² ≈ 20.0 m/s², not "very similar" to 1 m/s². If the QI line was drawn on Seligman's au/day² axis without conversion, its position relative to the data could be off by a factor of about 20. The plot is not available to check this.
- **Editorial check: asteroid mass.** (4/3)π(12 m)³ × 2,000 kg/m³ ≈ 1.4 × 10⁷ kg, not 7 × 10⁷ kg. This does not affect the depletion time, which is independent of mass: t = f·v_e/a for volatile fraction f and exhaust speed v_e. He gives no exhaust speed. His ~2,000 years with f = 0.1 and a = 5 × 10⁻¹⁰ m/s² implies v_e ≈ 316 m/s. The argument assumes continuous outgassing at today's rate throughout the object's life. Episodic or perihelion-limited activity, or a recent change of orbit, is not considered.
- **Editorial check: a separate floor for each component.** QI papers apply the formula to the magnitude |a| of the total acceleration relative to surrounding matter ([what-is-qi §2](../../00-overview/what-is-qi.md), [2010-mcculloch-minimum-accelerations](../../01-papers/2010-mcculloch-minimum-accelerations/README.md)). An asteroid at ~1 AU has a total (solar) acceleration of about 6 × 10⁻³ m/s², far above the floor, so the floor applied to |a| says nothing about the out-of-plane component. Applying it to one component is a new rule, used only in these videos.
- **Editorial check: per-interaction inertia and the Galaxy.** The measured non-gravitational accelerations are heliocentric orbit-fit residuals. The Galaxy pulls the Sun and the asteroids almost equally, so a uniform galactic pull does not appear in heliocentric residuals unless their responses differ. A sharper sensitivity to the Galaxy is an external-field-like dependence, which QI elsewhere is said not to have ([open-questions](../../08-synthesis/open-questions.md), item 8). The per-interaction principle is not in the archive's account of any paper. It also leaves open how the inertial masses for different interactions combine in one equation of motion.
- **Bound orbits.** These videos are consistent with McCulloch's view that bound Solar System orbits feel little QI effect (see [2026-mcculloch-quantised-exoplanets](../2026-mcculloch-quantised-exoplanets/README.md)). That view sits awkwardly with his defence of a QI Pioneer anomaly ([2026-mcculloch-pioneer-not-thermal](../2026-mcculloch-pioneer-not-thermal/README.md)).

- **Check against Seligman et al. (2023, *PSJ* 4(2), 35, [arXiv:2212.08115](https://arxiv.org/abs/2212.08115)):** Table 1 does report five newly detected photometrically inactive NEOs with statistically robust ($\ge 3\sigma$) out-of-plane nongravitational accelerations $A_3$ (in units of $10^{-10}\text{ au d}^{-2}$): `1998 KY26` ($+0.320 \pm 0.115$, $3\sigma$), `2005 VL1` ($-0.240 \pm 0.041$, $6\sigma$), `2016 NJ33` ($+0.848 \pm 0.163$, $5\sigma$), `2010 VL65` ($-0.913 \pm 0.130$, $7\sigma$), and `2010 RF12` ($-0.168 \pm 0.021$, $8\sigma$), alongside `2006 RH120` ($A_3 = -0.130 \pm 0.032$, $4\sigma$, plus strong $A_1, A_2$) and `2003 RM` ($A_2 = 0.0215 \pm 0.0004$, $56\sigma$, $A_3$ consistent with 0). Because $10^{-10}\text{ au d}^{-2} \approx 2.00 \times 10^{-9}\text{ m s}^{-2}$, the five objects' $|A_3|$ values at 1 AU are $3.4 \times 10^{-10}$ to $1.8 \times 10^{-9}\text{ m s}^{-2}$—about $1.7\times$ to $9\times$ McCulloch's $2c^2/\Theta \approx 2.0 \times 10^{-10}\text{ m s}^{-2}$, confirming the factor-of-20 unit-conversion caveat above. Seligman et al. attribute the accelerations to volatile-driven outgassing.

## Notable quotes
> "the short answer is I don't know" (20261118, [06:39])

> "which makes this gaseous recoil theory a bit ridiculous" (20261118, [06:07])

> "you have to calculate a different inertial mass for every interaction" (20261120, [03:18])

## Related
- Evidence: [other-anomalies](../../02-evidence/other-anomalies.md), [cosmic-acceleration](../../02-evidence/cosmic-acceleration.md)
- Sources: [2017-mcculloch-youtube-channel](../2017-mcculloch-youtube-channel/README.md), [2025-mcculloch-jupiter-mass-binaries](../../01-papers/2025-mcculloch-jupiter-mass-binaries/README.md), [2010-mcculloch-minimum-accelerations](../../01-papers/2010-mcculloch-minimum-accelerations/README.md), [2008-mcculloch-flyby-anomalies-mnras](../../01-papers/2008-mcculloch-flyby-anomalies-mnras/README.md), [2026-mcculloch-quantised-exoplanets](../2026-mcculloch-quantised-exoplanets/README.md)
