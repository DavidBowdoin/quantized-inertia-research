---
title: "The IVO Drive & Quantised Inertia | Mike McCulloch"
authors: [Tim Ventura, Mike McCulloch]
year: 2026
type: talk
venue: "YouTube video interview (Tim Ventura / Alternative Propulsion Engineering Conference)"
doi: null
arxiv: null
url: "https://www.youtube.com/watch?v=TknPq8lbmf4"
open_access: true
license: unknown
files: [transcript.txt]
status: supports
tags: [interview, ivo, propulsion, in-space-test, capacitor-thrust, orbit-decay, resonance-test, lifters]
---

# The IVO Drive & Quantised Inertia | Mike McCulloch

<!-- local-only-note -->
> 📁 **Local only:** `transcript.txt` (licence `unknown`) is kept out of the public repository. Use the source link in the citation below.

**Citation:** Ventura, T. & McCulloch, M. (2026, 21 August). *The IVO Drive & Quantised Inertia | Mike McCulloch*. Video interview, 66 min, Tim Ventura's YouTube channel. <https://www.youtube.com/watch?v=TknPq8lbmf4>. Read from YouTube's auto-generated English captions, kept here as `transcript.txt` (local only). Times below are from the captions.

**TL;DR:** A friendly long-form interview, not peer-reviewed. Ventura is openly promotional ("a tremendous first"). McCulloch is more careful about the orbital result: there is "a chance that there was some thrust", the satellites compared "were not exactly the same", and the space test is "inconclusive". He describes the origins of the IVO collaboration, the OTP-2 orbit comparison, the capacitor mechanism and its anode asymmetry, his list of labs reporting capacitor thrust, and his plan for a decisive resonance test. McCulloch calls this his "APEC interview"; the interviewer's written article based on it is [2026-altsci-ivo-orbital-test](../2026-altsci-ivo-orbital-test/README.md).

## What is said
- **Origins (2:05–4:07):** IVO CEO Richard Mansell emailed McCulloch around May 2019. IVO had worked on lifters and a capacitor-based wireless power system ("CBAT"), and Mansell, interested in push gravity, had found McCulloch's blog. McCulloch introduced IVO to Becker & Bhatt. McCulloch credits IVO with moving from a digital balance to a pendulum and with the oxidised-aluminium dielectric idea (11:30–12:24).
- **Stacking (13:31–14:25):** he advised that stacked capacitors need a gap of "at least a centimeter or so" so their Rindler horizons do not interfere. He was not told most details of the final design.
- **OTP-2 (16:13–18:12):** McCulloch says he has "to kind of be careful what I say". Movement was seen and "caused some excitement". IVO's internal analysis said part of it could be a Lorentz force, given its direction and size. His own estimate found that too small, but he lacked the detailed data. IVO "also mentioned there was another force there as well, potentially", and has not spoken about it since.
- **Orbit comparison (19:01–22:05):** he tracked the satellite daily against a sibling from the same Falcon 9. The height difference was about 600 m after about 3 months, which he says matches his "very loosely" estimated thrust. He gives the drive force as 1.75 mN with firing "every few days". The satellites differ: IVO's is about 11 kg and the comparison about 10 kg, with cross-sections of about 0.05 and 0.04 m². The comparison satellite sits slightly lower (more drag), while IVO's larger cross-section points the other way.
- **Mechanism (22:44–23:52, 54:28–56:16):** electrons tunnelling across the gap accelerate so fast that the Unruh waves they see are short enough to be damped by the plates, "a bit like an enhanced Casimir effect". The deceleration at the anode is "not tuned", so it does not cancel the thrust.
- **Unruh radiation claims:** he says it "has now been seen at CERN in particle accelerators" (23:11) and "recently by Lynch" (47:41). No source is given for CERN.
- **Lifters (30:42–31:10):** he says QI can also predict lifter (Biefeld–Brown) thrust, and that thrust falling with wire–foil distance contradicts ion drift.
- **Resonance test (33:40–34:25, 1:03:04, 1:05:13):** the "unambiguous" lab test would show a force peak when the electron acceleration makes the Unruh waves fit the cavity, falling off on either side. He says no other theory predicts that peak, and he has "applied for funding" for it. No funder or laboratory is named.
- **Plymouth tests (38:47–39:41):** with Richard Arundal, a capacitor on a digital balance. It took "six or nine months" to start seeing thrust after removing Lorentz forces, vibration and similar effects.
- **Lab list (56:58–59:12):** "five or six labs":
  - Becker & Bhatt: about 6 mN, QI predicted 6.
  - IVO in vacuum at E-Labs, Fredericksburg: "about the same".
  - Plymouth.
  - An unnamed tester in Italy: results depended on heating.
  - Charles Buhler: about 4.5 mN against about 5.3 mN predicted, read from Buhler's APEC video.
  - Barnhart & Ryan Weed, California: intermittent, marked with a question mark.
  - IVO in space: "inconclusive".
- **Applications (24:57–27:36, 59:34–1:01:32):** satellite station-keeping; the Oort cloud (~3,000 AU) in about a year; Proxima Centauri in 10–15 years. He says the drive produced about 1.75 mN in a vacuum chamber (1:00:12). He compares it with Dawn's ion drive (about 90 mN, nearly half a ton of propellant).
- **Plans (1:05:04–1:05:48):** a third QI textbook, the funding application, several papers, daily YouTube videos and twice-weekly Patreon articles.

## Claims & caveats (editorial)
- No data, uncertainties or command logs are shown for OTP-2. The "matches 600 m" statement rests on a loosely estimated schedule. With 11 kg and burns every few days, the blog's ~5 m/day estimate changes by roughly a factor of two either way, so agreement with 6.6 m/day is not informative ([2026-mcculloch-two-satellites](../2026-mcculloch-two-satellites/README.md)).
- He does not mention that OTP-2 also carries a water-based ion thruster (listed on Rogue's mission page).
- The 1.75 mN vacuum-chamber figure and the E-Labs result are unpublished company tests.
- The lab list does not include the Dresden null capacitor test ([2020-tajmar-capacitor-thrust](../../03-criticism/2020-tajmar-capacitor-thrust/README.md)).
- Auto-captions misspell names and terms ("lens force" for Lorentz force, "seabbat" for CBAT, "Becca and Bat" for Becker & Bhatt). Quotes here are checked against context, but the wording could differ slightly from the audio.
- The interviewer's article adds details that are **not** in the recording, such as NPL, the Plymouth run counts and an IVO "6 ± 2 mN". See [2026-altsci-ivo-orbital-test](../2026-altsci-ivo-orbital-test/README.md).

## Notable quotes
> "Movement was seen and it caused some excitement." (17:26)

> "Yes, there's a chance that there was some thrust" (19:01)

> "as far as I know no other theory could predict that peak" (34:17)

## Related
- Evidence: [propulsion](../../02-evidence/propulsion.md)
- Sources: [2026-altsci-ivo-orbital-test](../2026-altsci-ivo-orbital-test/README.md), [2026-altsci-apec-mcculloch](../2026-altsci-apec-mcculloch/README.md), [2026-mcculloch-two-satellites](../2026-mcculloch-two-satellites/README.md), [2026-mcculloch-capacitor-asymmetry](../2026-mcculloch-capacitor-asymmetry/README.md), [2026-mcculloch-garage-black-hole](../2026-mcculloch-garage-black-hole/README.md), [2026-nextbigfuture-ivo-update](../2026-nextbigfuture-ivo-update/README.md), [2018-bhatt-capacitor-thrust](../../04-experiments/2018-bhatt-capacitor-thrust/README.md), [2023-arundal-tiverton-lecture](../2023-arundal-tiverton-lecture/README.md), [2023-lynch-accelerated-electron-thermometer](../../01-papers/2023-lynch-accelerated-electron-thermometer/README.md)
