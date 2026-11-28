---
title: "How Uncertainty Saves Physics"
authors: [Mike McCulloch]
year: 2026
type: talk
venue: "YouTube video (Mike McCulloch channel)"
doi: null
arxiv: null
url: "https://www.youtube.com/watch?v=IS76ImmR_8c"
open_access: true
license: null
files: []
status: supports
tags: [video, derivation, uncertainty-principle, planck-mass, rindler-horizon, cosmic-horizon]
---

# How Uncertainty Saves Physics

**Citation:** McCulloch, M. (2026, 6 June). *How Uncertainty Saves Physics*. YouTube video, 6:34. <https://www.youtube.com/watch?v=IS76ImmR_8c>. Read from YouTube's auto-generated English captions, kept as `07-media/2017-mcculloch-youtube-channel/transcripts/20260606-IS76ImmR_8c-how-uncertainty-saves-physics.txt` (local only). Times below are from the captions.

**TL;DR:** In this unreviewed video McCulloch derives the QI inertial mass of a Planck mass from Heisenberg's uncertainty principle. The Rindler horizon (c²/a) and the cosmic horizon (Θ/2) set Δx on each side. The momentum difference, taken across half a Planck length at speed c, gives a force, and the coefficient comes out as exactly m_P(1 − 2c²/aΘ). This is close to the 2016 and 2020 uncertainty routes but not the same as either. We found no paper that prints this exact finite-difference version.

## What he says
- Heisenberg: Δp·Δx ≥ ħ/2. He says QI can be derived "very easily" from this, and with it galaxy rotation and "all the other things" [00:37].
- A Planck mass, drawn as a square, accelerates to the right. There is a Rindler horizon behind it and the cosmic (Hubble) horizon far ahead [01:11].
- Δx is large toward the cosmic horizon and small toward the Rindler horizon, so Δp is larger on the Rindler side. Intuitively, "quantum jitter" pushes the object back against its acceleration [01:45]–[02:18].
- Δx = Θ/2 on the cosmic side, with Θ the cosmic diameter, and c²/a on the Rindler side [02:52].
- Δp on the Rindler side = ħ/(2·c²/a). The cosmic-side momentum is spoken as "two times the reduced Planck Planck's constant divided by the cosmic diameter" [03:26]. Reading Δp = ħ/(2Δx) with Δx = Θ/2 gives ħ/Θ, so the spoken wording may be a slip or a caption error (see the checks below).
- The new assumption, he says, is that Δx in the uncertainty principle is set by horizons [03:26].
- Force = dp/dt = (dp/dx)(dx/dt), with dx/dt = c "because information travels at the speed of light". He takes finite differences: F = c(Δp_left − Δp_right)/(l_P/2), where l_P/2 is "the distance between the two halves of the Planck mass" [04:01].
- This gives a formula that looks "very much like the quantized inertia formula". Reading it as F = ma, the mass is "exactly the same as the quantized inertia one for a Planck mass" [04:35]–[05:10].
- He says this mass formula solves galaxy rotation, wide binaries and Proxima's orbit, and "these lab tests… agrees with them too" [05:10]–[05:42].
- Related videos (local transcripts):
  - `20260708-gCK_lnJCjpY-what-are-gravity-inertia.txt`: a graphical version of the same uncertainty asymmetry, giving gravity (toward a mass) and inertia (from the Rindler horizon). He cites his 2014 and 2016 papers.
  - `20260527-ra3KVxX8tMQ-quantum-gravity.txt`: Newton's law from the uncertainty principle between two Planck masses. He notes that G appears because ħc/m_P² = G "is what it's defined as".
  - `20260822-fhf8zHcG-zo-no-spacetime-required.txt`: a later repeat of the same Planck-mass derivation (outside this reviewer's date range; not summarised here).

## Claims & caveats (editorial)
- Editorial check (algebra): with Δp_L = ħa/(2c²) and Δp_R = ħ/Θ, F = (2c/l_P)(ħa/2c² − ħ/Θ) = (ħ/(c·l_P))·a·(1 − 2c²/(aΘ)). Since ħ/(c·l_P) = m_P = 2.18 × 10⁻⁸ kg by definition, the result is m_P(1 − 2c²/aΘ), as he says.
- Editorial check (spoken coefficient): if the cosmic-side term really were 2ħ/Θ, as the captions say at [03:26], the bracket would become (1 − 4c²/(aΘ)). The 2c²/Θ result needs ħ/Θ.
- **How this differs from the archived routes** ([derivation](../../02-evidence/derivation.md), [equations §4](../../00-overview/equations.md)):
  - [2016](../../01-papers/2016-mcculloch-relativity-uncertainty/README.md) conserves mass-energy plus ħc/Δx with horizon radii, and gets a prefactor 2πβ ≈ 1.26.
  - [2020](../../01-papers/2020-mcculloch-horizon-widths/README.md) removes that prefactor by using half-circumferences (πc²/a, πΘ/2).
  - This video keeps the radii and fixes the prefactor at exactly 1 through two further choices: dx/dt = c and a finite difference over l_P/2. These are construction choices; the video does not derive them.
- Editorial check (scope): the derivation gives the inertial mass of a **Planck mass** only. Like the archived routes, it does not explain the masses of real particles. Extending it to ordinary bodies by counting Planck masses (as in the 2014 gravity route) brings in G through m_P = √(ħc/G); see [2014-mcculloch-gravity-uncertainty](../../01-papers/2014-mcculloch-gravity-uncertainty/README.md) and [2018-haug-mcculloch-derivation](../../01-papers/2018-haug-mcculloch-derivation/README.md).
- Using the uncertainty relation as an equality with horizon distances as Δx is the same unproven premise as in the 2016 and 2020 papers. [Junghanns 2026](../../03-criticism/2026-junghanns-causal-restriction-nogo/README.md) (§10, unreviewed) says this route needs independent assumptions. [Renda 2019](../../03-criticism/2019-renda-sceptical/README.md) and [Dickmann & Dickmann 2023](../../03-criticism/2023-dickmann-casimir-contradicts/README.md) target the Casimir and Unruh-spectrum routes rather than this one. The video does not address any of them.
- The claim that the lab tests agree is not supported in the video. The archive's lab and propulsion tests are null or disputed ([lab-tests](../../02-evidence/lab-tests.md), [propulsion](../../02-evidence/propulsion.md)).
- Θ is not given a number here. Elsewhere in the channel he uses 8.8 × 10²⁶ m.

## Notable quotes
> "the new thing here is that we're assuming that DX in the Heisenberg's uncertainty principle relates to horizons" [03:26]

> "we've derived quantized inertia from the uncertainty extremely simply" [05:10]

## Related
- Evidence: [derivation](../../02-evidence/derivation.md), [lab-tests](../../02-evidence/lab-tests.md)
- Sources: [2017-mcculloch-youtube-channel](../2017-mcculloch-youtube-channel/README.md), [2016-mcculloch-relativity-uncertainty](../../01-papers/2016-mcculloch-relativity-uncertainty/README.md), [2020-mcculloch-horizon-widths](../../01-papers/2020-mcculloch-horizon-widths/README.md), [2018-gine-hawking-unruh-uncertainty](../../01-papers/2018-gine-hawking-unruh-uncertainty/README.md), [2014-mcculloch-gravity-uncertainty](../../01-papers/2014-mcculloch-gravity-uncertainty/README.md), [2018-haug-mcculloch-derivation](../../01-papers/2018-haug-mcculloch-derivation/README.md), [2026-junghanns-causal-restriction-nogo](../../03-criticism/2026-junghanns-causal-restriction-nogo/README.md)
