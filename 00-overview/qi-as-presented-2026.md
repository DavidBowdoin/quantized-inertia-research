---
title: "QI as McCulloch presents it in his 2026 videos"
type: overview
updated: 2026-11-28
---

# QI as McCulloch presents it in his 2026 videos

> **Editorial.** This note summarises how Mike McCulloch explains and extends Quantized Inertia in his own YouTube videos, and compares that with the archive's account of his published papers ([what-is-qi.md](what-is-qi.md), [equations.md](equations.md)). Because McCulloch is the theory's creator, these videos are authoritative evidence of how he informally presents and extends QI today (distinct from his peer-reviewed papers and from third-party commentary). The internal tensions identified below (four acceleration rules, $\Theta$ history, steady-state vs. growing $\Theta(z)$) are author-level open questions for the theory. Our own arithmetic is labelled "editorial check".

**Sources.** All 134 videos on his channel (June 2017 – November 2026, 14.9 hours; 123 of them posted in 2026), read from YouTube auto-captions. The index is in [2017-mcculloch-youtube-channel](../07-media/2017-mcculloch-youtube-channel/README.md). The transcripts are kept local only. They are cited here as `<date>-<video id> [mm:ss]`, and the full filenames are in that folder's `videos.json`. Auto-captions garble names and terms, so wording may differ slightly from the audio. The most important passages were checked against the transcript text. The videos are unreviewed popular presentations by the theory's author. They are evidence of what he claims, not independent support.

**Bottom line.** The core formula is stable, but since 2026 the theory has grown well beyond the papers: new derivations, a derived G, a varying G, "mass ∝ area", a theory of time, gravity as Unruh shadowing, and a turn towards steady-state cosmology. Most of this is unpublished. The most consequential finding is that the videos use **four different rules for which acceleration sets an object's inertia**. That choice decides whether QI has an external field effect, which is the crux of the wide-binary test ([wide-binaries](../02-evidence/wide-binaries.md)). Several new numerical claims fail simple checks. None of the evidence verdicts changes; the open questions sharpen.

---

## 1. The core formula, and Θ

- He always states m′ = m(1 − 2c²/(|a|Θ)), with minimum acceleration 2c²/Θ ≈ 2 × 10⁻¹⁰ m s⁻² and the deep-limit law v⁴ = 2GMc²/Θ (e.g. `20170606-1itasiXNUPg [15:43]`, `20261125-bi-xm07f7GQ [02:16]`, `20260909-5CPdQHXRdA4 [01:44]`).
- **Θ is always 8.8 × 10²⁶ m** (stated at `20170606-1itasiXNUPg [13:33]`, `20260610-ZR_AGujcM1I [04:00]`, `20261125-bi-xm07f7GQ [02:47]`; every quoted 2 × 10⁻¹⁰ implies it). The 2007–2013 value of 2.6–2.7 × 10²⁶ m never appears, and the change is never mentioned. That matters for his repeated "no adjustment" claim ([equations §7 #1](equations.md#7-discrepancies-and-inconsistencies-between-papers)).
  - *Editorial check (Dragonfly 44, `20260909-5CPdQHXRdA4 [02:15]`):* for 10⁸ M☉, v⁴ = 2GMc²/Θ gives 40.6 km s⁻¹ with Θ = 8.8 × 10²⁶ m, which he says "agrees perfectly" with the observed 41–55 km s⁻¹. The older Θ would give 54.5 km s⁻¹.
- **The factor of 2 moves.** The Rindler distance is c²/a in `20260908-U_UIYl_M2GM [04:28]` but 2c²/a in `20261123-DXmX8gr7tG8 [01:10]`, where the 2 is needed to write m′/m = 1 − d/Θ. His cross-scale rule is aΘ ≈ 2c² in `20260820-f3ydN7q1weM [02:19]` but "something like c²" in `20260902-eEj5EnvOPNg [02:19]`.

## 2. What is new since the papers (mostly unpublished)

| Theme | What he says | Where |
|---|---|---|
| **Derivation: uncertainty gradient across a Planck mass** | Δx = c²/a on the Rindler side, Θ/2 on the cosmic side, Δp = ħ/2Δx; a finite difference over a Planck length with dx/dt = c gives F = m_P·a(1 − 2c²/aΘ). *Editorial check:* the algebra works, but the prefactor is fixed by choosing the step l_P/2 (Renda's 2013 objection to choosing 1/l_P applies), and it yields only the Planck mass. | [2026-mcculloch-uncertainty-saves-physics](../07-media/2026-mcculloch-uncertainty-saves-physics/README.md); repeated in `20260822-fhf8zHcG-zo` |
| **Derivation: "mass is forgetting"** | m′/m = (Θ − d)/Θ: the inertial mass is proportional to the length of space the Rindler horizon "deletes". The deletion lowers entropy, and the heat released is the Unruh radiation. This links the 2020 information route to the 2013 Casimir picture. He says the 2020 paper had "a bit of a mathematical error", corrected in his 2024 book (`20260509-lNbquNs2kQE [04:31]`). | [2026-mcculloch-mass-is-forgetting](../07-media/2026-mcculloch-mass-is-forgetting/README.md) |
| **G derived from cosmology; G varies** | From GM/R² ≥ 2c²/Θ with Θ = 2R: G = c²Θ/(2M_universe) ("c squared theta over 2m actually", `20260604-TdWlh71n0jE [03:56]`). G is "not actually a constant"; applied to the faint young Sun (G a third larger 4.6 Gyr ago). | [2026-mcculloch-big-g-derivation](../07-media/2026-mcculloch-big-g-derivation/README.md), [2026-mcculloch-mass-area](../07-media/2026-mcculloch-mass-area/README.md) |
| **Mass ∝ area** | M = 2c²R²/(GΘ) ≈ 3.1 R² "from the cosmic down to the atomic", tied to Dirac's large numbers. *Editorial check:* the coefficient is 3.06 kg m⁻² only in SI units, and his own proton row is 10³ off. | [2026-mcculloch-mass-area](../07-media/2026-mcculloch-mass-area/README.md) |
| **Galaxy speeds from the mass of the universe** | v = c(M/M_universe)^¼. *Editorial check:* this is v⁴ = 2GMc²/Θ with his G relation substituted, so it adds nothing new at fixed Θ. | [2026-mcculloch-high-z-galaxies](../07-media/2026-mcculloch-high-z-galaxies/README.md) |
| **Time** | From ΔEΔt ≥ ħ/2 with ΔE = k·T_Unruh: Δt = πc/a, "the uncertainty in time" of a system (`20260609-7j2WhINkeBU [03:53]`, `20260709-hz0quXSbJXk [04:07]`). Low-acceleration systems have a long "now", which he uses for EPR and delayed choice. A second, different route uses the de Broglie wavelength (`20261115-6HnxJ4Zyhko`). Time is "change". | [2021-mcculloch-epr-paradox](../01-papers/2021-mcculloch-epr-paradox/README.md) |
| **Gravity** | Gravity as Le Sage-type mutual shadowing of Unruh radiation (`20261110-3IpQ8BD7QvA`), and separately as an uncertainty-principle asymmetry (`20260708-gCK_lnJCjpY`). He concedes that G enters the Planck-mass route "by definition" (`20260527-ra3KVxX8tMQ [02:48]`). | — |
| **Particles, light, "aether"** | Particles as trapped photons, with the horizon as the trap (`20260817-6blm-KcLyQU`); light as a quantum pressure wave; QI as "a kind of aether" (`20260804-_GWU0QUBeRc`); a "speed horizon" d = c²/a ± vc/a (`20260908-U_UIYl_M2GM [04:28]`, `20260906-gypgymfpefU [05:35]`). | [2026-mcculloch-light-pressure-wave](../07-media/2026-mcculloch-light-pressure-wave/README.md) |
| **Capacitor thrust derivation** | Start from the Casimir force π²ħcA/240d⁴ (spoken as "d squared") and replace ħ with (energy in) × (dwell time), giving F ≈ 0.00014·IA/d² (`20260703-PqGWHntgaPU [02:19]–[06:45]`). A new route via Planck's law with an "effective h" leaves "a factor of pi" (`20260505-8OaFsyDDu4o`). | [2026-mcculloch-buhler-capacitor-test](../07-media/2026-mcculloch-buhler-capacitor-test/README.md) |
| **Equivalence principle** | The extra 2c²/Θ term is mass-independent, so Galileo's balls fall together "just both slightly faster"; QI "strictly" violates the principle, but undetectably (`20260722-9-yKvVlWykk`, `20260830-6Giwz1KJiIU [03:58]`), or "bends it a little" (`20260914-0uqc7mSbQIY [04:34]`). | [equivalence-principle](../05-context/equivalence-principle.md) |

## 3. Which acceleration counts? Four rules

The papers use |a|, the magnitude of acceleration "relative to surrounding matter" (2010). The videos use four different rules, each where it helps:

| Rule | Where he uses it |
|---|---|
| **Only the mutual acceleration within the system** ("the accelerations within the system", `20260601-rirDiqUjFfQ [03:22]`) | Proxima Centauri, wide binaries; this is how QI avoids MOND's external field effect (`20260519-Tqw5na3jLWs [05:31]`) |
| **Acceleration relative to all matter, weighted by 1/r²** ("I added that in there. That assumption", `20260603-x-bPa32Y_8Q [05:03]`) | Tajmar's spinning rings; Mach's bucket; flybys (relative to every particle of the Earth, `20260518-8hVqn3Oh3yA [02:21]`) |
| **The minimum acceleration applied per component** | Dark comets: out-of-plane accelerations "must be above the QI minimum line" (`20261112-OU7zrg1-iYU`, `20261118-aZQEEdB22yI`) |
| **A separate inertial mass for each interaction** ("a different inertial mass for every single interaction", `20261120-VSKxvTYEgnw [01:42]`) | Asteroids relative to the Sun and to the Galaxy; he says this is not yet worked out |

```mermaid
flowchart TD
    Q["Which acceleration |a| enters m_i = m(1 − 2c²/|a|Θ)?"]
    Q --> R1["1. Mutual internal only<br/>(wide binaries, Proxima)"]
    Q --> R2["2. All matter weighted by 1/r²<br/>(flybys, Tajmar rings, Mach)"]
    Q --> R3["3. Per-component minimum<br/>(dark comets out-of-plane)"]
    Q --> R4["4. Separate m_i per interaction<br/>(asteroids vs Sun & Galaxy)"]
    R1 --> C1["Avoids MOND-like EFE"]
    R2 --> C2["Reintroduces EFE-like coupling"]
    R4 --> C2
    R3 --> C3["Coordinate-dependent floor"]
    C1 -. "tensions" .- C2
```

*Editorial.* These cannot all hold. A 1/r²-weighted sum over all matter, or a separate inertial mass relative to the Galaxy, reintroduces something like MOND's external field effect. That is the property QI claims not to have, and the basis of its wide-binary prediction. This sharpens [open question 8](../08-synthesis/open-questions.md) and the "bound systems" test A15 in [ideas-and-tests](../08-synthesis/ideas-and-tests.md).

## 4. Bound systems and the Pioneer anomaly

- He now says QI effects for the Sun begin only "thousands of AU out", in the inner Oort cloud (`20261031-PpJ2onmsmvQ [02:44]`). *Editorial check:* r = √(GM☉Θ/2c²) ≈ 5,400 AU for Θ = 8.8 × 10²⁶ m.
- He still defends the Pioneer anomaly (20–70 AU) as a QI success, calling its 8.74 × 10⁻¹⁰ m s⁻² "very close" to 2 × 10⁻¹⁰ (`20260905-quBEkSiks9k [01:08]`), a factor of about 4. He relays six objections to the thermal explanation ([2026-mcculloch-pioneer-not-thermal](../07-media/2026-mcculloch-pioneer-not-thermal/README.md)). The two positions conflict unless he invokes the 2008 rule that only unbound trajectories are affected, which these videos do not ([pioneer-anomaly](../02-evidence/pioneer-anomaly.md)).
- Planets would feel the universal +2c²/Θ term he writes for every falling body (`20260722-9-yKvVlWykk [02:20]`, `20260826-4fAlEcD54V4 [02:13]`). No video explains why planetary ephemerides do not show it.

## 5. Cosmology: steady state and an expanding horizon at once

- He now leans to a **steady state**: "I would not say that the acceleration is actually a physical one" (`20260621-CA_lZgrmcUk [01:10]`); "It's steady state" (`20260826-4fAlEcD54V4 [01:08]`). He endorses Hoyle and Arp, and proposes a QI mechanism for Arp's intrinsic, quantised redshifts (`20260701-8S6wWeMRy7Q`, `20260926-C1TCM943c8g`).
- Yet his (1+z) growth of the galaxy anomaly, his varying G and his little-red-dot argument all need Θ to grow with time (`20260526-nfGGBLd9Kso [03:59]`), and he still lists cosmic acceleration among QI's successes (`20260621-CA_lZgrmcUk [00:37]`).
- *Editorial check:* in `20260826-4fAlEcD54V4` the balance GM/R² = 2c²/Θ is offered as a test, but it is the same relation he uses to *define* G in `20260721-iDwVRkdM60I [01:11]`.
- *Editorial check:* with G = c²Θ/(2M_U) and M ∝ R², G ∝ 1/Θ, so at fixed mass v⁴ ∝ (1+z)², not the (1+z) of the 2017 paper and the archive's A6 analyses ([2026-mcculloch-mass-area](../07-media/2026-mcculloch-mass-area/README.md)).

## 6. New quantitative claims and our checks

| Claim (video) | Editorial check |
|---|---|
| Little red dots: v = c(M/M_U)^¼ gives ~1,500 km s⁻¹, as observed, so no black holes are needed (`20260526-nfGGBLd9Kso [01:16]`) | At z ≈ 4–6, 1,500 km s⁻¹ requires M ≈ 3 × 10¹³ M☉ if M_U scales as (1+z)⁻¹, or ≈ 4–8 × 10¹² M☉ if as (1+z)⁻² (M_U today = c²Θ/2G ≈ 5.9 × 10⁵³ kg). He calls these objects 1–4% of the Milky Way's mass (`20261023-RP-KirNjWlE [03:52]`); 10¹⁰ M☉ gives ~200 km s⁻¹. The observed widths are emission-line widths, not rotation speeds. |
| 14 galaxies to z ≈ 6: QI "much closer" than Newton ([high-z galaxies](../07-media/2026-mcculloch-high-z-galaxies/README.md)) | No error bars yet (his words); overlaps the archive's A6d–A6f analyses. |
| Peak Unruh wavelength 8c²/a equals the size of the cosmos at "exactly" the galaxy-edge radius (`20260511-LuFdNhKZHgA`) | 8c²/a = Θ gives a ≈ 8 × 10⁻¹⁰ m s⁻², four times his own minimum acceleration. |
| Unruh temperature from the uncertainty principle (`20200505-5JWx4DTHeVk`, `20260724-HOGs7ULlc84`) | Off by 2π in one version and by π in the other (the latter he acknowledges). |
| Proxima probe: 1,000 capacitors, 6 N, 52 W, 11 kg, 0.5c in 6 years ([proxima probe](../07-media/2026-mcculloch-proxima-probe/README.md)) | 11 kg at 0.44c needs ~10¹⁷ J; 52 W for 6 years supplies ~10¹⁰ J. This is open question 3, by a factor of ~10⁷. |
| 3I/ATLAS stays bound under QI and stalls at ~2,700 AU (unpublished Fortran model, `20260713---qi5WA4MTk`) | An extra inward term of order 2 × 10⁻¹⁰ m s⁻² over 2,700 AU removes ~10⁵ J kg⁻¹, against ~10⁹ J kg⁻¹ of excess energy. The model's equations are not shown. |
| Galactic lensing α = (4GM/rc²)√(1 + 2c²r²/GMΘ) (`20260920-251bX-tkfvQ`) | For a flat rotation curve the standard deflection is 2πv²/c², not 4v²/c². See [2026-mcculloch-galactic-lensing](../07-media/2026-mcculloch-galactic-lensing/README.md). |
| Allais effect: eclipse pendulum shifts of 6.4° and 7.4° vs ~10° observed ([allais effect](../07-media/2026-mcculloch-allais-effect/README.md)) | A new, testable dependence on pendulum length and latitude. |
| Wide exoplanets: all 14 lie inside their QI radius, "good for QI" ([exoplanets](../07-media/2026-mcculloch-quantised-exoplanets/README.md)) | The radius marks where anomalies begin, not a forbidden zone, so this is not a test. |
| Dark comets: out-of-plane accelerations lie above the floor ([dark comets](../07-media/2026-mcculloch-dark-comets/README.md)) | Uses the per-component rule; he equates au/day² with m s⁻², but 1 au/day² ≈ 20 m s⁻². |
| Lifters: QI predicts ~140 mN against ~40 mN needed ([lifters](../07-media/2026-mcculloch-lifters/README.md)) | Not tested. |
| Buhler capacitor: 5.8 mN predicted vs ~4.5 mN observed ([Buhler](../07-media/2026-mcculloch-buhler-capacitor-test/README.md)) | The formula πε₀AV²/d² is 2π times the ordinary electrostatic attraction between the plates. He quotes ~5.3 mN in the [APEC interview](../07-media/2026-ventura-mcculloch-interview/README.md). |

## 7. How he engages with criticism

- **Addressed:** Ray Fleming's video (`20261019-byBEaW1V-6I`; he concedes textbook QFT is on Fleming's side and appeals to predictive success); Google's AI list of nine criticisms ([2026-mcculloch-responding-criticisms](../07-media/2026-mcculloch-responding-criticisms/README.md)); Turyshev's Pioneer analysis; Cookson et al. on wide binaries ([2026-mcculloch-wide-binaries-under-fire](../07-media/2026-mcculloch-wide-binaries-under-fire/README.md)).
- **New fact:** he says he refereed Renda's 2019 critique: "I reviewed it before it was published" (`20260830-6Giwz1KJiIU [06:44]`).
- **Not mentioned in any of the 134 videos:** the Dresden null results (EmDrive, lasers, capacitors), Dickmann & Dickmann, Junghanns, or the substance of Banik et al.'s 19σ result. He presents the EmDrive and capacitor thrust as predicted successes.
- **Unruh radiation "observed".** He cites Bell (storage rings), Smolyaninov (nanotips) and Lynch et al. 2021 (positron channelling) as observations, calling the last "pretty conclusive" while adding "still debated" (`20260512-ilqrxRFzulM`, `20261102-0a28qSaGPsA`). The archive treats direct observation as not established ([unruh-effect](../05-context/unruh-effect.md)).
- **Cookson et al.:** he argues that distant third stars would loosen, not tighten, binaries (`20261011-GNsTaLDnUt8 [03:21]`), and says his research is incomplete. *Editorial:* their contamination model is about one member of the pair being itself an unresolved close binary, which is the configuration he describes.

## 8. What this means for the archive

- **No evidence verdict changes.** The videos add claims, not independent tests.
- **Open questions sharpen:** the acceleration rule and the external field effect (Q8); bound systems (A15); steady state against a growing Θ (new Q, [open-questions](../08-synthesis/open-questions.md)); energy balance in propulsion (Q3).
- **The Θ history should travel with every "no adjustment" claim**, including the ones he makes in the videos.
- **The 2024 book** is cited as the home of several of these derivations (the corrected information route, gravity as shadowing, Arp redshifts). The archive has not read it ([2024-mcculloch-quantised-accelerations](../07-media/2024-mcculloch-quantised-accelerations/README.md)).

## Related
- [what-is-qi.md](what-is-qi.md) · [equations.md](equations.md) · [open-questions](../08-synthesis/open-questions.md) · [2017-mcculloch-youtube-channel](../07-media/2017-mcculloch-youtube-channel/README.md) · [2026-ventura-mcculloch-interview](../07-media/2026-ventura-mcculloch-interview/README.md)
