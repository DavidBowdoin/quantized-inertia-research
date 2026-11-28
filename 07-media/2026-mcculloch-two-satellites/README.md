---
title: "A Tale of Two Satellites"
authors: [Mike McCulloch]
year: 2026
type: article
venue: "Physics with an edge (physicsfromtheedge.blogspot.com blog)"
doi: null
arxiv: null
url: "https://physicsfromtheedge.blogspot.com/2026/01/a-tale-of-two-satellites.html"
open_access: true
license: null
files: []
status: supports
tags: [blog, ivo, propulsion, in-space-test, orbit-decay]
---

# A Tale of Two Satellites

**Citation:** McCulloch, M. (2026, 30 January). *A Tale of Two Satellites*. Physics with an edge (blog). <https://physicsfromtheedge.blogspot.com/2026/01/a-tale-of-two-satellites.html> (accessed 2026-11-27).

**TL;DR:** McCulloch's own analysis of IVO's second flight. He compares the altitude loss of the Rogue OTP-2 CubeSat carrying an IVO Quantum Drive (NORAD 63235) with a same-shape, same-mass satellite launched on the same Falcon 9 (NORAD 63220). Over 30 Sep–30 Dec 2025 the IVO satellite fell 600 m less. He shows this is about what intermittent firing would give, but says it could be a Lorentz force and that "we are not in a position to say that yet". This is the primary source for the account relayed in [2026-nextbigfuture-ivo-review](../2026-nextbigfuture-ivo-review/README.md).

## What the post says
- OTP-2 launched in March 2025. An engineering fault meant the drive could not run for more than about a minute before problems arose, so the hoped-for orbit raise of kilometres did not happen.
- He tracked the orbit almost daily from SatNOGS DB. When he understood from "personal communications" that the drive was on, it "did seem to push up by about a few metres", but he calls such analyses "very subjective".
- Altitudes: IVO satellite 506.3 → 501.42 km (−4,880 m); control 504.98 → 499.5 km (−5,480 m).
- Expected rise: thrust 1.75 mN on a 20 kg satellite gives 8.75 × 10⁻⁵ m s⁻². Assuming one-minute burns every other day ("a reasonable guess"), Δv ≈ 2.6 mm/s per day and Δh = 2Δv√(r³/GM) ≈ 5 m/day, against an observed 6.6 m/day relative rise.
- Alternative: a Lorentz force from the drive's current in Earth's magnetic field. His own estimate says it is too small, but he lacks details of the drive's circuitry.
- He hopes IVO will publish a more detailed press release.

## Claims & caveats
- One comparison satellite, no error bars, no treatment of drag differences from attitude or cross-section, and no drive-on log. The burn schedule is assumed.
- The 1.75 mN thrust is, per McCulloch in the APEC interview, what the drive produced "in a vacuum chamber". That is an unpublished company ground measurement, not an in-orbit one.
- **Second thruster on board:** Rogue's OTP-2 page lists the hosted payloads as "Quantum Drive, Water-Based Ion Thruster" ([rogue.space/missions/otp-2](https://rogue.space/missions/otp-2/), checked 27 Nov 2026). The post does not mention it, and it could also change OTP-2's decay.
- **Mass and schedule:** the post uses 20 kg and burns every other day. In the APEC interview (confirmed from the recording's captions) McCulloch gives the IVO satellite as about 11 kg and the comparison as about 10 kg, and describes the firing as "every few days" ([2026-ventura-mcculloch-interview](../2026-ventura-mcculloch-interview/README.md)). At 11 kg with the post's schedule the same method gives about 8.6 m/day; a sparser schedule lowers it again (editorial). The inputs are too loose to make the "match" with 6.6 m/day informative.
- **IVO's own reading:** in the interview McCulloch says IVO's internal analysis attributed part of the movement to a Lorentz force, and also mentioned a further, unexplained "other force".
- **Editorial check (arithmetic):** with r ≈ 6,874 km, Δh = 2 × 2.625 × 10⁻³ m s⁻¹ × √(r³/GM) ≈ 4.7 m/day, matching his "5 metres per day". 600 m / 90 days = 6.7 m/day.
- **Editorial check (later data):** our check of CelesTrak elements on 19 Oct 2026 (A10 in [ideas-and-tests](../../08-synthesis/ideas-and-tests.md)) found that OTP-2's lead over the comparison satellite (AeroCube 18A) had fallen from 1.9 km to 0.7 km since December, and that its drag term B* is about 15% higher than both AeroCubes. So since the end of his window it has decayed *faster*. This is our reading of public elements, not McCulloch's.

## Notable quotes
> "analyses like this are very subjective"

> "It looks plausible, but it could be that the drive was generating a Lorentz force and pushing off the Earth's magnetic field."

## Tone
- Hopeful but explicitly hedged.

## Criticisms & responses
- Controlled lab tests of QI-motivated thrusters at TU Dresden were null ([propulsion](../../02-evidence/propulsion.md)). Any propellantless drive above the photon-rocket limit (≈ 3.3 µN/kW) faces the energy-conservation objection Higgins raised ([2023-universetoday-ivo](../2023-universetoday-ivo/README.md)).

## Related
- Evidence: [propulsion](../../02-evidence/propulsion.md)
- Sources: [2026-ventura-mcculloch-interview](../2026-ventura-mcculloch-interview/README.md), [2026-altsci-ivo-orbital-test](../2026-altsci-ivo-orbital-test/README.md), [2026-nextbigfuture-ivo-update](../2026-nextbigfuture-ivo-update/README.md), [2026-nextbigfuture-ivo-review](../2026-nextbigfuture-ivo-review/README.md), [2026-altsci-apec-mcculloch](../2026-altsci-apec-mcculloch/README.md), [2024-debrief-ivo-failure](../2024-debrief-ivo-failure/README.md), [2022-satnews-ivo](../2022-satnews-ivo/README.md)
