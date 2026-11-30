---
title: "How to Get to Proxima"
authors: [Mike McCulloch]
year: 2026
type: talk
venue: "YouTube video (Mike McCulloch channel)"
doi: null
arxiv: null
url: "https://www.youtube.com/watch?v=Tw0WiHztfjQ"
open_access: true
license: null
files: []
status: supports
tags: [video, propulsion, interstellar, capacitor-thrust, proxima-centauri, energy-balance]
---

# How to Get to Proxima

**Citation:** McCulloch, M. (2026, 30 June). *How to Get to Proxima*. YouTube video, 6:54. <https://www.youtube.com/watch?v=Tw0WiHztfjQ>. Read from YouTube's auto-generated English captions, kept as `07-media/2017-mcculloch-youtube-channel/transcripts/20260630-Tw0WiHztfjQ-how-to-get-to-proxima.txt` (local only). Times below are from the captions.

**TL;DR:** In this unreviewed video McCulloch outlines a propellant-free interstellar probe of about 11 kg:
- a dust shield;
- a 2 kg SNAP-3B radioisotope generator rated at 52 W;
- 1,000 QI capacitor thrusters giving 6 N in total;
- instruments.

At about 0.7 m/s² it would reach 100 AU in 75 days and Proxima Centauri in about 15 years. He says a paper is planned but has had trouble in peer review (later video). Our checks show the design's kinetic energy exceeds the power source's output by a factor of about 10⁷.

## What he says
- Voyager 1 travels at about 17 km/s and would take 75,000 years to reach Proxima [00:38].
- Breakthrough Starshot (a 200 GW laser on a 4 m sail) carries less than a gram of instruments [01:11]. Rockets need "a mini planet worth of fuel" for half light-speed [01:45].
- QI needs only an energy source (solar, an RTG or fission): "about 10 Newtons per kilowatt from quantized inertia, according to the theory" [02:17].
- He says this has been seen in several labs, including Becker & Bhatt's and his own, "Not continuously", and in a vacuum chamber by IVO [02:17]–[02:50].
- He says he has run the design past engineers, captioned as "Kelvin Long and Richard Arndt and Al". Kelvin Long is plausible; "Richard Arndt" may be Richard Arundal. The names are uncertain [02:50].
- Design [03:21]–[04:24]:
  - an elongated craft with a shield a few centimetres thick;
  - a SNAP-3B RTG "invented by by NASA back in 1961", 2 kg, "about 52 W in power";
  - 1,000 capacitors, each about 4 cm on a side with an 8 µm plate gap, giving 6 N in total, based on "what's been seen… in the lab";
  - instruments and a radio link.
- Performance [04:24]–[05:31]:
  - mass about 11 kg, so an acceleration of "something like 0.7 m/s/s";
  - 100 AU (catching the Voyagers) in about 75 days;
  - the Oort cloud beyond 2,000 AU in about 1 year;
  - accelerate for 6 years to about half light-speed, cruise for about 2 years, then reverse the capacitor polarity to decelerate;
  - Proxima in "something like 50 15 years" (captions; context gives 15).
- Related videos (local transcripts):
  - `20260514-Adb9HonqmI0-the-interstellar-express.txt` (earlier): a probe of about 8 kg with about 1,000 capacitors reaches about half light-speed, the Oort cloud (2,300 AU) "in a few months" and Proxima in "10 to 15 years".
  - `20260903-kkaentyA3T4-next-stop-proxima.txt` (later): the same design from "my recent book", with 6 mN per capacitor, 0.7 m/s², half light-speed in 6 years, 2 years' cruise and about 15 years in total. He says a paper has been "a bit difficult to get… through peer review".

## Claims & caveats (editorial)
- Editorial check (energy balance):
  - At 0.44c (0.7 m/s² for 6 years) an 11 kg craft has relativistic kinetic energy (γ − 1)mc² ≈ 1.1 × 10¹⁷ J (Newtonian ½mv² ≈ 9.7 × 10¹⁶ J).
  - A 52 W source running for 6 years delivers about 9.8 × 10⁹ J.
  - The kinetic energy is therefore about 10⁷ times the energy supplied. This is the over-unity problem raised in [open-questions](../../08-synthesis/open-questions.md) (question 3) and [conservation-of-momentum](../../05-context/conservation-of-momentum.md); the video does not address it.
- Editorial check (thrust per watt):
  - 6 N from 52 W is about 115 N/kW, not the "10 N per kilowatt" stated at [02:17]. At 10 N/kW, 52 W would give about 0.5 N.
  - For comparison, a photon rocket at 52 W gives 52/c ≈ 1.7 × 10⁻⁷ N, so the design assumes about 3.5 × 10⁷ times the photon limit (1/c ≈ 3.3 µN/kW).
- Editorial check (kinematics):
  - 6 N ÷ 11 kg = 0.55 m/s², not 0.7.
  - At 0.7 m/s², 100 AU takes about 76 days and 2,000 AU about 0.93 years, both as stated.
  - After 6 years the speed is 0.44c, and 6 + 2 + 6 years covers about 3.5 light-years against Proxima's 4.24. About 3.6 years of cruise (≈ 15.6 years in total) are needed, so "about 15 years" is roughly right.
  - At 0.55 m/s² the peak speed is 0.34c and the trip takes about 18 years.
  - The 75,000-year Voyager figure checks (4.24 ly at 17 km/s ≈ 74,800 years).
- Editorial check (capacitor current): his own law F ≈ 0.00014·IA/d² (see [2026-mcculloch-buhler-capacitor-test](../2026-mcculloch-buhler-capacitor-test/README.md)) needs about 1.7 µA per capacitor for 6 mN with A = (4 cm)² and d = 8 µm. No voltage is given, so the power per capacitor cannot be checked against 52 W.
- Editorial check (SNAP-3B power): NASA/INL specifications for the SNAP-3B RTG (flown on Transit 4A, 1961) list **52.5 W thermal** (from ~92.7 g of Pu-238) and **2.7 W electrical** at beginning of life. The 52 W figure used in the video is therefore its thermal output, not electrical output; at 2.7 W electrical, 6 N corresponds to ~2,220 N/kW (~$6.7 \times 10^8\times$ the photon limit), widening the thrust-per-watt gap by nearly a factor of 20.
- The 6 mN per capacitor rests on Becker & Bhatt's unreplicated result ([2018-bhatt-capacitor-thrust](../../04-experiments/2018-bhatt-capacitor-thrust/README.md)), which he himself calls intermittent. The Dresden capacitor test was null ([2020-tajmar-capacitor-thrust](../../03-criticism/2020-tajmar-capacitor-thrust/README.md)). The IVO vacuum-chamber result is an unpublished company test ([2026-ventura-mcculloch-interview](../2026-ventura-mcculloch-interview/README.md)).
- Probe mass varies between versions: about 8 kg in May and about 11 kg here.

## Notable quotes
> "you can get about 10 Newtons per kilowatt from quantized inertia, according to the theory" [02:17]

> "Not continuously, but it has been seen." [02:17]

## Related
- Evidence: [propulsion](../../02-evidence/propulsion.md), [lab-tests](../../02-evidence/lab-tests.md)
- Sources: [2017-mcculloch-youtube-channel](../2017-mcculloch-youtube-channel/README.md), [2026-mcculloch-buhler-capacitor-test](../2026-mcculloch-buhler-capacitor-test/README.md), [2026-ventura-mcculloch-interview](../2026-ventura-mcculloch-interview/README.md), [2018-bhatt-capacitor-thrust](../../04-experiments/2018-bhatt-capacitor-thrust/README.md), [2020-tajmar-capacitor-thrust](../../03-criticism/2020-tajmar-capacitor-thrust/README.md), [2022-mcculloch-qi-thrust-casimir](../../01-papers/2022-mcculloch-qi-thrust-casimir/README.md), [2024-mcculloch-quantised-accelerations](../2024-mcculloch-quantised-accelerations/README.md), [a3-thrust-ledger](../../09-analysis/a3-thrust-ledger/README.md)
