# Priority List — Moving Quantized Inertia Forward on Evidence

**Created:** 2026-11-28  
**Standard:** Every test starts from **Mike McCulloch's own published equations** (sole- and co-authored works) before comparing any locally calibrated, third-party, or editorial variant. See [AGENTS.md](AGENTS.md), [08-synthesis/open-questions.md](08-synthesis/open-questions.md), and [08-synthesis/ideas-and-tests.md](08-synthesis/ideas-and-tests.md).

---

## 1. Build `A8` for Gaia DR4 (Highest Discriminating Power — DR4 Releases 2 Dec 2026) — **DR3 Baseline & Frozen DR4 Pipeline Done**
- **Why it matters:** Wide binaries contain negligible dark matter, and **QI's no-external-field-effect (no-EFE) prediction cleanly separates it from both Newton and MOND**. In the Milky Way's external field, MOND+EFE predicts a velocity boost that plateaus near $\gamma \approx 1.4$, whereas [McCulloch & Lucio (2019)](01-papers/2019-mcculloch-wide-binaries/README.md) predict a boost that keeps rising below $\sim 10^{-10.5}\text{ m s}^{-2}$. Gaia DR4 adds epoch astrometry to cleanly remove hidden triple stars—the main confound in DR3.
- **Concrete action:**
  - [x] Scaffold [09-analysis/a8-gaia-dr4-wide-binaries/](09-analysis/a8-gaia-dr4-wide-binaries/README.md) (incorporating the 8 Sep 2026 provenance audit of [2026-boufourou-estimator-forensics](01-papers/2026-boufourou-estimator-forensics/README.md) and running directly on Chae's verified 81,880-pair real Gaia DR3 catalogue).
  - [x] Implement **McCulloch & Lucio (2019)'s exact equation** ($\Theta = 8.8 \times 10^{26}\text{ m}$), [McCulloch (2024)](01-papers/2024-mcculloch-proxima-centauri/README.md), [McCulloch (2025)](01-papers/2025-mcculloch-jupiter-mass-binaries/README.md), and SPARC-calibrated $\Theta$ variants alongside Newton and MOND+EFE, binned by internal acceleration.
  - [ ] Execute `results/gaia_dr4_single_stars.adql`, then `dr4_pairs.py` (pairs + `R_chance`) and `--dr4-csv`, as soon as Gaia DR4 opens on **2 Dec 2026**.

---

## 2. Run the Fast SPARC Discriminator Tests (`A12` and `A11`) — **Done**
Both reuse the existing [A1b](09-analysis/a1b-sparc-per-galaxy/README.md) per-galaxy SPARC pipeline and public data:
- **`A12` — External Field Effect in SPARC ([09-analysis/a12-sparc-efe/](09-analysis/a12-sparc-efe/README.md)):**
  - [x] Correlate `A1b`'s outer-curve QI residuals against each galaxy's environmental field strength ([Chae et al. 2021](01-papers/2021-chae-efe-cosmic-environment/README.md)): `0 / 40` SDSS `A1b` tests reach $p < 0.05$ (published QI $\tau = +0.049$, $p = 0.508$; fiducial $\tau = -0.136$, $p = 0.082$; 10/90 nominal $p < 0.05$ across fiducial and 2M++ cuts).
  - [x] Test QI's **zero-correlation** prediction against MOND's negative correlation and $\Lambda$CDM's environmental sign, plus data-calibrated 300-mock checks across five scenarios ($\sigma_{\rm int} = 0.030\text{ dex}$, matching real $Q/N_{\rm pts} = 3.88$, with profiled-$a_0$ $\Delta Q$) and zero-extra-parameter LSS-EFE fit loss ($\Delta Q = -13.9\text{ [-70.0, +40.1]}$ for MOND+EFE vs isolated MOND across 93 SDSS galaxies, driven by `NGC5055`). Post-fit slopes lose nearly all power while profiled-$a_0$ $\Delta Q$ mildly, non-significantly leans toward MOND+EFE (69th percentile vs 16th of isolated MOND) and shows an $\approx 1.7\text{–}1.9\sigma$ (mock-calibrated) Eq. 8 curve-shape tension (lowest $4.3\%$ / $3.0\%$ of published / calibrated QI mocks, corroborating `A1b`'s conditional `+612` shape gap at baseline priors and errors).
- **`A11` — Chae's Inner/Outer Modified-Inertia Test with QI's Own Eq. 8 ([09-analysis/a11-inner-outer-mi/](09-analysis/a11-inner-outer-mi/README.md)):**
  - [x] Rerun [Chae (2022)](01-papers/2022-chae-inner-outer-modified-inertia/README.md)'s rising-inner vs. flat-outer SPARC split using **McCulloch's 2017 Eq. 8** ($\Theta_0 = 8.8 \times 10^{26}\text{ m}$) alongside calibrated $\Theta$, MOND simple, and MOND standard.
  - [x] Determine whether QI's shape reduces Chae's offset: Eq. 8 gives no curve-shape advantage over MOND's single-curve laws (Chae-split $\Delta_\perp = -0.061\text{ dex}$ unclipped, $-3.99\sigma$, and $-0.044\text{ dex}$, $-2.71\sigma$ $3\sigma$-clipped; bin-centred matched-$g_{\rm bar}$ $-0.052 \pm 0.016\text{ dex}$, $-3.20\sigma$ unclipped / $-2.52\sigma$ $3\sigma$-clipped). Reproducing `Chae (2022) Eqs. 6–7` gives $\Delta\tilde{e} = +0.077$ at $+7.17\sigma$ point-profile (against Chae's $6.9\sigma$) vs $\pm 0.071$ ($+1.10\sigma$, $P(\Delta\tilde{e} \le 0) = 0.180 \pm 0.017$) under galaxy-cluster bootstrap, post-`A1b` unclipped deficits ($-2.30\sigma$ on $\Delta_\perp$, $-2.42\sigma$ / $-3.18\sigma$ on matched-$g_{\rm bar}$ for QI / MOND simple) drop near zero when $3\sigma$-clipped ($+0.22\sigma$ and $+0.56\sigma$ / $-0.27\sigma$), and pairing within galaxies reduces pooled deficits ($N=92$: $+0.19\sigma$ for published QI vs $-0.91\sigma$ calibrated QI / $-1.09\sigma$ MOND simple; $N=17$ shared gas-rich pure discs: $+0.05\sigma$ / $-0.12\sigma$; $N=81$ paired holdout: $-1.04\sigma$ published QI vs $-1.79\sigma$ / $-1.85\sigma$).

---

## 3. Resolve the #1 Internal Theory Blocker: Unify the Acceleration Rule & Bound-System Criterion (`A15` + `A16`)
- **Why it is essential:** McCulloch's papers and 2026 videos currently use **four incompatible rules** for which $|a|$ enters $m_i = m(1 - 2c^2/|a|\Theta)$ ([qi-as-presented-2026.md §3](00-overview/qi-as-presented-2026.md#3-which-acceleration-counts-four-rules)), plus an unquantified bound-orbit exemption (planetary and Cassini ephemerides bound any extra Solar System acceleration to $\lesssim 10^{-14}\text{–}10^{-15}\text{ m s}^{-2}$, $10^4\text{–}10^5\times$ below $2c^2/\Theta$).
- **Concrete action:**
  - [ ] Build `09-analysis/a15-acceleration-rules/` to test each of McCulloch's four stated acceleration rules (and explicit candidate bound-system criteria) across one shared benchmark suite: **Solar System ephemerides (planets/Cassini), wide binaries, SPARC, dwarf galaxies (`A13`), and outer-halo globular clusters (`A16`)**.
  - [ ] Add `A16` (first quantitative QI prediction for outer-halo globular clusters such as Pal 14, Pal 4, and NGC 2419; see [02-evidence/globular-clusters.md](02-evidence/globular-clusters.md)).
  - [ ] Identify whether any single rule can be made self-consistent across all five regimes—or pinpoint the exact mathematical condition a revised formulation must satisfy.

---

## 4. Close the High-$z$ Redshift & Derivation Gaps (`A6` Direct Refit + `A2b` 2024 Book Audit)
- **High-$z$ redshift scaling (`A6` follow-up):**
  - [ ] Send the drafted MUSE-DARK data request (`drafts/2026-10-23-muse-dark-data-request.md`, local only) to obtain the exact rotation curves.
  - [ ] Run a **direct no-halo QI fit** to raw high-$z$ kinematics with independent baryonic priors (eliminating the halo-fitted mass confound identified in [A6–A6f](09-analysis/INDEX.md)).
  - [ ] Keep McCulloch's published $\Theta_0 = 8.8 \times 10^{26}\text{ m}$ and $(1+z)$ law separate from any pre-registered or locally calibrated $\Theta$ variant (`A7`).
- **Derivation audit (`A2b` extension):**
  - [ ] Obtain McCulloch's **2024 book (*Quantised Accelerations*, [2024-mcculloch-quantised-accelerations](07-media/2024-mcculloch-quantised-accelerations/README.md))**—which he cites in his Aug 2026 response to Renda (2019) as holding his updated uncertainty-principle and information-erasure derivations.
  - [ ] Extend [A2b](09-analysis/a2b-derivation-trace/README.md) to audit whether the 2024 book fixes both the linear bracket and the $P = 1$ prefactor without ad-hoc choices (half-circumference, $\log_2$), and check how it stands against [Renda (2019)](03-criticism/2019-renda-sceptical/README.md), [Dickmann & Dickmann (2023)](03-criticism/2023-dickmann-casimir-contradicts/README.md), and [Junghanns (2026)](03-criticism/2026-junghanns-causal-restriction-nogo/README.md).
  - [ ] Monitor for full text of the two remaining unavailable McCulloch papers: [2021-mcculloch-epr-paradox](01-papers/2021-mcculloch-epr-paradox/README.md) and [2026-mcculloch-quantum-thrust-capacitors](01-papers/2026-mcculloch-quantum-thrust-capacitors/README.md).

---

## 5. Joint Dwarf/UDG Population Test (`A13`) & Targeted Outreach (`A10`)
- **`A13` — Joint isolated-vs-EFE dwarf & UDG population test:**
  - [ ] Compute a single joint $\chi^2$ for QI-as-isolated across Coma UDGs, Milky Way dwarfs (with revised Tri II / Boo II dispersions), Crater II, Antlia 2, NGC 1052-DF2/DF4, and Andromeda dwarfs (avoiding object-by-object cherry-picking).
- **`A10` — Independent OTP-2 orbital-decay test:**
  - [ ] Request the **OTP-2 drive-on log** (from IVO Ltd / McCulloch) and Rogue's **water ion-thruster operating log** so drag-normalised Space-Track `gp_history` residuals can actually test for anomalous thrust.

---

## Recommended Execution Order
1. **Immediate (before 2 Dec 2026):** Scaffold **`A8`** for Gaia DR4.
2. **Next (days):** Run **`A12`** and **`A11`** using the existing `A1b` SPARC setup.
3. **Core theory push:** Run **`A15` + `A16`** (unifying the acceleration rule and bound-system criterion).
4. **Parallel outreach & follow-ups:** Send MUSE-DARK (`A6`) and OTP-2 (`A10`) data requests; run **`A13`**; extend **`A2b`** once the 2024 book is available.
