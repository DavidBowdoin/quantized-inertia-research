---
title: "Buhler's Capacitor Test"
authors: [Mike McCulloch]
year: 2026
type: talk
venue: "YouTube video (Mike McCulloch channel)"
doi: null
arxiv: null
url: "https://www.youtube.com/watch?v=8tRNVQe2TkE"
open_access: true
license: null
files: []
status: supports
tags: [video, capacitor-thrust, buhler, propulsion, casimir, dielectric]
---

# Buhler's Capacitor Test

**Citation:** McCulloch, M. (2026, 4 July). *Buhler's Capacitor Test*. YouTube video, 4:12. <https://www.youtube.com/watch?v=8tRNVQe2TkE>. Read from YouTube's auto-generated English captions, kept as `07-media/2017-mcculloch-youtube-channel/transcripts/20260704-8tRNVQe2TkE-buhler-s-capacitor-test.txt` (local only). Times below are from the captions. The companion video of the previous day is summarised below from `07-media/2017-mcculloch-youtube-channel/transcripts/20260703-PqGWHntgaPU-quantum-qi-thrust-from-capacitors.txt` (local only; *Quantum (QI) Thrust from Capacitors*, 3 July 2026, 11:01, <https://www.youtube.com/watch?v=PqGWHntgaPU>).

**TL;DR:** In this unreviewed video McCulloch applies a QI formula, F = πε₀AV²/d², to a capacitor-thrust test by Charles Buhler (Exodus Propulsion Technologies). He works from Buhler's December 2023 APEC presentation and gets 5.8 mN predicted against about 4.5 mN seen. He admits his information about the test is uncertain. In the companion video he re-derives his general capacitor law, F ≈ 0.00014·IA/d², from the Casimir force. Buhler's measurement is not published in the archive, and neither video gives error bars.

## What he says
**Buhler's test (4 July video)**
- Buhler is an ex-leader of NASA's electrostatics and surface physics lab who founded "Exodus Technologies". He is getting results similar to Becker & Bhatt's, IVO's and McCulloch's own team's [00:05].
- Source: Buhler's presentation of 23 December 2023 on Tim Ventura's APEC channel. "my information about this test is not 100% uh sure" [00:39]–[01:12].
- Setup as he understands it: two plates "about 10 cm on the side", 3,600 V, various dielectrics, plate gap about 2.5 cm [01:12]–[01:45].
- Formula, from "a paper I published in 2018": F_QI = π·ε₀·A·V²/d² [01:45].
- Values he states: "0.1 for A, 3,600 for V, and 0.025 for for D", giving 5.8 mN against about 4.5 mN seen "as far as I can tell" [02:19].
- With different dielectrics on each side of the plates, his 2017 "EmDrive and dielectrics" formula gives about 14 mN. He calls this "just an illustration" because he does not know the dielectrics [02:51]–[03:27].

**Capacitor-thrust derivation (3 July video)**
- History: after his EmDrive-dielectrics paper, Frank Becker emailed about T. T. Brown-effect experiments. Becker then reproduced the thrust experimentally, and QI "does predict it" [00:39]–[02:19].
- Mechanism: electrons tunnelling from cathode to anode accelerate so fast (about 10¹⁹ m/s² "or something like that") that their Unruh waves are damped between the plates. More waves behind than in front push the capacitor toward the anode [03:24]–[05:06].
- Derivation [05:06]–[06:45]:
  - Start from the Casimir force, spoken as "pi squared c h bar A … over 240 d squared".
  - Replace ħ by (energy put in) × (time it stays in the cavity), which gives "PD squared over V squared".
  - Take the electron speed from v² ~ qV/m (captions: "QEV over ME 2ME") and P = IV.
  - Result: F = 0.00014 × current × area / separation².
- Comparison with Becker & Bhatt [07:16]–[08:20]:
  - thrust rises steeply as the gap shrinks from about 100 µm to 10 µm, with the prediction "perfectly in sync";
  - maximum thrust about 6 mN;
  - he says the law also predicts tests by IVO, his Plymouth lab with Richard Arundal (captions: "Arindal") and "other labs in Italy".
- Requirements and drawbacks [08:52]–[10:00]:
  - Fowler–Nordheim tunnelling is needed, so the voltage must approach dielectric breakdown, which caused explosions in their lab;
  - thrust per watt is "about 300 times" an ion drive's;
  - the thrust is still intermittent because the Kapton dielectric burns out.
- He says the Casimir effect was "measured by Alain Aspect" [02:19].

## Claims & caveats (editorial)
- Editorial check (Buhler number): π·ε₀·(0.01 m²)·(3,600 V)²/(0.025 m)² = 5.8 mN. The stated 5.8 mN therefore corresponds to A = 0.01 m², i.e. 10 cm plates. With A = 0.1 as spoken it would be 58 mN, so "0.1" is probably the side length in metres.
- Editorial check (size of the effect): πε₀AV²/d² is exactly 2π times the ordinary electrostatic attraction between the plates, ε₀AV²/(2d²) ≈ 0.92 mN here. The predicted "QI" force is thus of the same order as ordinary electrostatic forces in the apparatus, which is why such measurements need careful control of electrostatic and Lorentz artefacts. The formula also has no dielectric permittivity, although he says Buhler varied the dielectric.
- **Two different predictions for the same test:** in the [Ventura interview](../2026-ventura-mcculloch-interview/README.md) he quotes about 5.3 mN predicted against about 4.5 mN. Here he gives 5.8 mN. Neither source explains the difference.
> [!UNVERIFIED] The "2018 paper" giving F = πε₀AV²/d² has not been matched. The archived [2018-mcculloch-propellantless-propulsion](../../01-papers/2018-mcculloch-propellantless-propulsion/README.md) gives F = (PQL/2c)(1/Δx_left − 1/Δx_right). Buhler's own presentation has not been checked for the plate size, voltage, gap or measured 4.5 mN.
- The 14 mN mixed-dielectric figure cannot be checked: no formula values are given ([2017-mcculloch-emdrives-dielectrics](../../01-papers/2017-mcculloch-emdrives-dielectrics/README.md)).
- Editorial check (0.00014 coefficient):
  - The archived [2022-mcculloch-qi-thrust-casimir](../../01-papers/2022-mcculloch-qi-thrust-casimir/README.md) starts from the Casimir force with d⁴ in the denominator. The spoken "240 d squared" is a slip or caption error.
  - With ħ → P·d²/v², P = IV and v² = q_eV/(2m_e), the coefficient is (π²/240)(2m_ec/q_e) ≈ 1.40 × 10⁻⁴ (SI), as the archive's notes on the 2021 and 2022 preprints already found.
  - With the usual kinematics ½m_ev² = q_eV, i.e. v² = 2q_eV/m_e, it would be ≈ 3.5 × 10⁻⁵, a factor of 4 smaller.
  - This video answers the archive's `[!UNVERIFIED]` question about the force law in [2026-mcculloch-quantum-thrust-capacitors](../../01-papers/2026-mcculloch-quantum-thrust-capacitors/README.md) only to the extent that the video and the SSRN paper agree. That is still unchecked.
- The Casimir force was measured precisely by Lamoreaux (1997) and others. Alain Aspect is known for Bell-inequality tests, so the attribution at [02:19] is wrong (or misheard).
- Neither video mentions the Dresden null result for charged capacitors (< 0.3 mg where 6.8 mg was predicted; [2020-tajmar-capacitor-thrust](../../03-criticism/2020-tajmar-capacitor-thrust/README.md)). Becker & Bhatt's result has not been independently replicated ([2018-bhatt-capacitor-thrust](../../04-experiments/2018-bhatt-capacitor-thrust/README.md)). The thrust-per-watt claims belong in the [A3 thrust ledger](../../09-analysis/a3-thrust-ledger/README.md) context: they exceed the photon-rocket limit (1/c ≈ 3.3 µN/kW) by many orders of magnitude, which raises the energy and momentum questions in [conservation-of-momentum](../../05-context/conservation-of-momentum.md).
- Auto-captions garble names: "Bekem Bet Ivo" and "Becker and Bacht" for Becker & Bhatt (and IVO), "Bueller" for Buhler, "Arindal" for Arundal.

## Notable quotes
> "my information about this test is not 100% uh sure" [00:39]–[01:12]

> "so this is just an illustration" [03:27]

> "the thrust, although it's it's there most of the time, is still intermittent" (3 July video, [09:28]–[10:00])

## Related
- Evidence: [propulsion](../../02-evidence/propulsion.md), [emdrive](../../02-evidence/emdrive.md), [lab-tests](../../02-evidence/lab-tests.md)
- Sources: [2017-mcculloch-youtube-channel](../2017-mcculloch-youtube-channel/README.md), [2026-ventura-mcculloch-interview](../2026-ventura-mcculloch-interview/README.md), [2026-altsci-apec-mcculloch](../2026-altsci-apec-mcculloch/README.md), [2026-mcculloch-quantum-thrust-capacitors](../../01-papers/2026-mcculloch-quantum-thrust-capacitors/README.md), [2022-mcculloch-qi-thrust-casimir](../../01-papers/2022-mcculloch-qi-thrust-casimir/README.md), [2021-mcculloch-symmetric-capacitors](../../01-papers/2021-mcculloch-symmetric-capacitors/README.md), [2018-mcculloch-propellantless-propulsion](../../01-papers/2018-mcculloch-propellantless-propulsion/README.md), [2017-mcculloch-emdrives-dielectrics](../../01-papers/2017-mcculloch-emdrives-dielectrics/README.md), [2018-bhatt-capacitor-thrust](../../04-experiments/2018-bhatt-capacitor-thrust/README.md), [2020-tajmar-capacitor-thrust](../../03-criticism/2020-tajmar-capacitor-thrust/README.md), [2026-mcculloch-lifters](../2026-mcculloch-lifters/README.md)
