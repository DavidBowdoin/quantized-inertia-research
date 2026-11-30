---
title: "Lifters - An Easier Way to See QI?"
authors: [Mike McCulloch]
year: 2026
type: talk
venue: "YouTube video (Mike McCulloch channel)"
doi: null
arxiv: null
url: "https://www.youtube.com/watch?v=cguTDaiY0w4"
open_access: true
license: null
files: []
status: supports
tags: [video, lifters, biefeld-brown, ion-wind, capacitor-thrust, propulsion]
---

# Lifters - An Easier Way to See QI?

**Citation:** McCulloch, M. (2026, 17 June). *Lifters - An Easier Way to See QI?*. YouTube video, 7:57. <https://www.youtube.com/watch?v=cguTDaiY0w4>. Read from YouTube's auto-generated English captions, kept as `07-media/2017-mcculloch-youtube-channel/transcripts/20260617-cguTDaiY0w4-lifters-an-easier-way-to-see-qi.txt` (local only). Times below are from the captions.

**TL;DR:** In this unreviewed video McCulloch argues that lifters (wire-over-foil high-voltage devices) are better explained by QI than by the accepted ion-wind mechanism. He relies on a 2014 experimental paper whose authors the captions garble, and which we have not identified. He applies a QI capacitor formula, F = PQ/c, and gets about 140 mN against the roughly 40 mN needed for lift-off. He proposes lifters as an easier public test of QI than capacitor thrusters. We found no published QI paper on lifters.

## What he says
- Lifters go back to T. T. Brown about 100 years ago. They have an aluminium-foil skirt, usually grounded, and a thin wire held above it on balsa sticks at high voltage, positive or negative [00:05]–[00:37].
- Accepted explanation: ions form at the thin wire, drift to the foil, and the recoil of this ion wind lifts the device [01:12].
- He cites "a very interesting paper published in 2014 by Ain and Caldeira on" (captions; later "I and I and Caldeira" [06:46] and "I know and showed on" [04:01]). It reports [01:45]–[04:33]:
  - more wires give *less* thrust;
  - more foils give more thrust;
  - thrust is proportional to foil area.
- QI explanation [02:54]–[03:27]:
  - The ions accelerate so fast that their Unruh waves are short enough to interact with the structure.
  - The large foil area below damps more Unruh waves than the thin wire above, making "a supervoid in the vacuum below" that pulls the ions down more than expected.
  - Adding wires damps waves above too, so thrust falls [03:27]–[04:01].
  - He links this to the capacitor experiments of Becker and Bhatt (captions: "Becker and Batten") [02:54].
- Formulas [05:06]:
  - The ion-drift theory gives force = current × wire–foil distance ÷ a constant.
  - The 2014 paper found force "inversely proportional" to the distance.
  - QI gives "the current times the area divided by the distance squared".
- Calculation from his capacitor paper [05:41]–[06:15]:
  - F = PQ/c, assuming the Unruh waves resonate in the cavity between wire and foil.
  - Q = 2πfE/P, with f the resonant frequency and E = ½CV² the stored energy.
  - P cancels, so F = 2πf·½CV²/c.
- For "a typical lifter" this gives about 140 mN, against a lift-off force "on the order of 40 mN", depending on weight [06:15]–[06:46].
- Lifters would be a test "many more people could do". The anomalies "may already be" showing QI [06:46]–[07:20].
- Related video (local transcript): `20260703-PqGWHntgaPU-quantum-qi-thrust-from-capacitors.txt` gives his capacitor formula F ≈ 0.00014·IA/d²; see [2026-mcculloch-buhler-capacitor-test](../2026-mcculloch-buhler-capacitor-test/README.md). In the Ventura interview he also says QI predicts lifter thrust ([2026-ventura-mcculloch-interview](../2026-ventura-mcculloch-interview/README.md)).

## Claims & caveats (editorial)
- **Check against Einat & Kalderon (2014, *AIP Advances* 4, 077120, doi:10.1063/1.4890353):** This is the 2014 lifter paper garbled in the captions ("Ain and Caldeira", "I and I and Caldeira"). Checked against the full text:
  - **Fewer wires:** Exp. #2 (Fig. 6) confirms that adding copper wires significantly reduced the measured force, approximately linearly decreasing with wire count.
  - **More foils / area scaling:** Exp. #3 (Figs. 9, 26) confirms that adding aluminum foils significantly increased force; Exps. #3–#4 and #6 show larger collector area increases force even for similar potential maps.
  - **Gap dependence:** Exp. #1 (Figs. 3–4) confirms that shorter wire–foil gaps yield greater force at the same voltage and power (no exact $1/d$ power law is fitted in the text).
  - **Ion wind in air:** Section IVa states explicitly that *"This device generates wind that regardless of the voltage polarity always goes towards the big electrode"*; all tests were performed in air. In Table IV (Exp. 9), a 4-plate ruggedized device produced $31.29\text{ mN}$ vs $3.49\text{ mN}$ predicted by the standard EHD formula $F = P(l/U)[(1/b)(1+\phi)]$ ($\approx 9\times$ higher, $72.74\text{ N/kW}$).
- Editorial check (formula): with Q = 2πfE/P and E = ½CV², F = PQ/c = πfCV²/c. Here c is the speed of light and C the capacitance; the captions do not distinguish them. The video gives no values for f, C or V, so the 140 mN cannot be reproduced. For scale (illustrative values, not his): 140 mN needs fCV² ≈ 1.3 × 10⁷ W, i.e. f ≈ 1.5 GHz for C = 10 pF and V = 30 kV. The video does not say what sets f in a lifter.
- Editorial check (formula consistency): he says the observed force is inversely proportional to distance [05:06], but calls the QI law, which goes as 1/d², "more consistent". The two scalings differ.
- The standard electrohydrodynamic thrust law F = I·d/μ (μ = ion mobility) applies at a given current. At fixed voltage the current falls as the gap widens, so thrust can fall with distance without contradicting ion drift. The video does not say whether current or voltage was held fixed.
- Ion-wind thrust needs air. The video does not discuss vacuum tests of lifters or asymmetric capacitors, which are the obvious discriminator. The archive's [2018-mcculloch-propellantless-propulsion](../../01-papers/2018-mcculloch-propellantless-propulsion/README.md) cites a NASA asymmetric-capacitor test in vacuum as reported by Martins & Pinheiro.
- F = PQ/c is the same family of formula as his EmDrive and capacitor work ([2018-mcculloch-propellantless-propulsion](../../01-papers/2018-mcculloch-propellantless-propulsion/README.md)). The capacitor claims have not survived independent tests ([2020-tajmar-capacitor-thrust](../../03-criticism/2020-tajmar-capacitor-thrust/README.md); [propulsion](../../02-evidence/propulsion.md)).

## Notable quotes
> "this is more consistent with uh quantized inertia" [02:20]

> "quantized inertia is perfectly capable of predicting these these forces" [06:46]

## Related
- Evidence: [propulsion](../../02-evidence/propulsion.md), [lab-tests](../../02-evidence/lab-tests.md)
- Sources: [2017-mcculloch-youtube-channel](../2017-mcculloch-youtube-channel/README.md), [2026-ventura-mcculloch-interview](../2026-ventura-mcculloch-interview/README.md), [2026-mcculloch-buhler-capacitor-test](../2026-mcculloch-buhler-capacitor-test/README.md), [2018-mcculloch-propellantless-propulsion](../../01-papers/2018-mcculloch-propellantless-propulsion/README.md), [2018-bhatt-capacitor-thrust](../../04-experiments/2018-bhatt-capacitor-thrust/README.md), [2020-tajmar-capacitor-thrust](../../03-criticism/2020-tajmar-capacitor-thrust/README.md)
