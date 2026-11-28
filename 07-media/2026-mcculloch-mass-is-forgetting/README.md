---
title: "Mass is Forgetting"
authors: [Mike McCulloch]
year: 2026
type: talk
venue: "YouTube video (Mike McCulloch channel)"
doi: null
arxiv: null
url: "https://www.youtube.com/watch?v=DXmX8gr7tG8"
open_access: true
license: null
files: []
status: supports
tags: [video, derivation, information-theory, landauer, rindler-horizon, inertial-mass]
---

# Mass is Forgetting

**Citation:** McCulloch, M. (2026, 23 November). *Mass is Forgetting*. YouTube video, 5:29. <https://www.youtube.com/watch?v=DXmX8gr7tG8>. Transcript: `07-media/2017-mcculloch-youtube-channel/transcripts/20261123-DXmX8gr7tG8-mass-is-forgetting.txt` (local only, from YouTube auto-captions). Times below are from the captions.

**TL;DR:** A short, unreviewed video by the author. McCulloch rewrites the QI formula m′ = m(1 − 2c²/(aΘ)) as m′/m = (Θ − d)/Θ, where d is the distance to the Rindler horizon. He reads the numerator as the length of space "deleted" by the horizon, so inertial mass is proportional to what has been forgotten. This is a new framing of his published 2020 Landauer (information-erasure) derivation, not a new derivation. To get it he takes the Rindler distance to be 2c²/a, not the usual c²/a.

## What he says
- **Rindler distance [00:37]–[01:10]:** an object accelerating to the right sees the cosmic horizon (a large circle) and a Rindler horizon behind it at distance d, which "is going to be 2C squared over the acceleration".
- **QI formula [01:10]–[01:43]:** m′ = m(1 − 2c²/(aΘ)), where m is "the unmodified inertial mass" and Θ is "the cosmic scale or the Hubble scale".
- **Substitution [01:43]–[02:19]:** replacing 2c²/a with d gives m′/m = 1 − d/Θ.
- **Rearrangement [02:19]–[03:29]:** m′/m = (Θ − d)/Θ. Θ − d is "the length of space that's been deleted by the formation of the Rindler horizon". He calls it ł (a Polish "l with a line through it"), so m′/m = ł/Θ.
- **Interpretation [03:29]–[04:03]:** "the more distance that's been deleted the more inertial mass you get". The title's "mass is forgetting" is captioned once as "mass is guessing" [03:29], a caption error.
- **Link to Landauer [04:03]–[04:36]:** deleting space lowers the apparent entropy of your universe, so heat must be emitted, and "this is the Unruh radiation". The energy is NkT with N the number of bits deleted, one bit per Planck length.
- **Result [04:36]–[05:09]:** working this out "you do get quantized inertia". The released Unruh radiation is damped asymmetrically by the horizon and produces "Unruh mass".
- Related video in the same period: `20261104-bKLC424bB9Q-what-is-potential.txt` restates the 2020 Landauer derivation (one bit per Planck length cut off by the Rindler horizon) and proposes, without numbers, that potential energy is erased possible futures [02:15]–[05:34].

## Claims & caveats (editorial)
- **Editorial check: the Rindler distance.** The standard Rindler distance is c²/a, which is what [equations.md](../../00-overview/equations.md) uses and what McCulloch himself derives in `20260908-U_UIYl_M2GM-physics-from-the-future.txt` [04:28]. With d = c²/a the substitution gives m′/m = 1 − 2d/Θ, not 1 − d/Θ. The published 2016 and 2020 routes get the same bracket by putting the cosmic horizon at Θ/2 instead ([2016-mcculloch-relativity-uncertainty](../../01-papers/2016-mcculloch-relativity-uncertainty/README.md), [2020-mcculloch-horizon-widths](../../01-papers/2020-mcculloch-horizon-widths/README.md)). The factor of 2 is placed differently in different tellings. The archive's [A2b trace](../../09-analysis/a2b-derivation-trace/README.md) shows that such choices change the coefficient.
- **Editorial check: the algebra is an identity.** (Θ − d)/Θ equals 1 − d/Θ by definition. Reading Θ − d as "deleted space" is an interpretation; the video contains no new physics or number.
- **Editorial check: the deleted length.** If the cosmic horizon is at Θ/2, as in the 2013 figure and the 2016 derivation, the length cut off behind the object is Θ/2 − c²/a, not Θ − 2c²/a. The ratios are the same, so the identification works only up to this factor-of-2 bookkeeping.
- The Landauer step restates [2020-mcculloch-information-theory](../../01-papers/2020-mcculloch-information-theory/README.md). The archive notes that that route reaches the formula only with log₂ rather than ln and with a particular way of counting bits ([derivation](../../02-evidence/derivation.md)). The video does not show the calculation.
- The video does not address Renda's or Dickmann & Dickmann's critiques of the mechanism.

## Notable quotes
> "inertia is in some sense forgetting." [04:36]

> "the more distance that's been deleted the more inertial mass you get." [03:29]

## Related
- Evidence: [derivation](../../02-evidence/derivation.md)
- Sources: [2017-mcculloch-youtube-channel](../2017-mcculloch-youtube-channel/README.md), [2020-mcculloch-information-theory](../../01-papers/2020-mcculloch-information-theory/README.md), [2020-mcculloch-horizon-widths](../../01-papers/2020-mcculloch-horizon-widths/README.md), [2016-mcculloch-relativity-uncertainty](../../01-papers/2016-mcculloch-relativity-uncertainty/README.md), [2017-mcculloch-information-loss](../../01-papers/2017-mcculloch-information-loss/README.md), [a2b-derivation-trace](../../09-analysis/a2b-derivation-trace/README.md)
