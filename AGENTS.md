# AGENTS.md: guide for AI agents working in this repository

Read this file before changing anything. It is the shortest path from a blank context to useful, safe work here.

## What this repository is
A **balanced, source-grounded research archive on Quantized Inertia (QI)**, also called **MiHsC** (Mike McCulloch's 2007– hypothesis that inertia arises from horizon-limited Unruh radiation). It is **not** advocacy and **not** debunking. Every source is reported faithfully and tagged `supports | neutral | critical`. Our own analysis lives only in `08-synthesis/` and `09-analysis/` and is labelled *editorial*.

It is pure Markdown and assets. There is no build system: just two stdlib-only Python scripts in `_tools/`.

## Orientation (read in this order)
1. `README.md`: layout and licence
2. `00-overview/what-is-qi.md` and `00-overview/equations.md`: the theory and its formula variants (§7 lists known inconsistencies between papers). `00-overview/qi-as-presented-2026.md` compares this with how McCulloch presents and extends the theory in his 2026 videos (editorial).
3. `02-evidence/INDEX.md`: the verdict for each phenomenon
4. `08-synthesis/scorecard.md`: the current bottom line
5. `INDEX.md`: everything, listed

## Layout
| Path | Kind | Contents |
|---|---|---|
| `00-overview/` | topic notes | explanation, equations, timeline, glossary |
| `01-papers/` | **source folders** | theory papers, extensions, observational studies |
| `02-evidence/` | topic notes | one note per phenomenon, each with a `verdict` |
| `03-criticism/` | **source folders** | critiques and null results |
| `04-experiments/` | **source folders** | lab / propulsion experiment reports |
| `05-context/` | topic notes | background physics (Unruh, Casimir, MOND, dark matter…) |
| `06-people-orgs/` | topic notes | people, IVO Ltd, the DARPA 2018 award |
| `07-media/` | **source folders** | books, press, popular articles |
| `08-synthesis/` | topic notes | editorial: scorecard, open questions, ideas, build notes |
| `09-analysis/` | **analysis folders** | editorial calculations: `README.md` + stdlib-only script + generated `results/`; input data fetched into git-ignored `data/` |
| `assets/diagrams/` | assets | our own SVGs only (CC BY 4.0) |
| `_templates/source-README.md` | template | copy this for every new source |
| `_tools/` | code (MIT) | `build_index.py`, `build_master_index.py`, `build_missing_list.py`, `check_license.py`, `apply_local_only.py`, `youtube_transcripts.py`; `licenses.json` (licence decisions) |
| `bibliography.bib` | generated | concatenation of every `citation.bib` |
| `MISSING-PDFS.md` | generated table | sources with no PDF yet, and how to obtain them (`_tools/build_missing_list.py`) |

## The source-folder convention (most important rule)
Every source is one folder: `<section>/YYYY-firstauthorsurname-shortname/` (lowercase, hyphens, 2–4 words in the short name), containing:
- `README.md`: the extracted information, following `_templates/source-README.md` exactly
- `citation.bib`: one BibTeX entry whose key is the folder name
- `paper.pdf`: only if open access (see the publishing rules below)
- `figures/fig-<n>-<short>.png`: at most 3 key figures, captioned in the README

**Front-matter keys** (all required; use `null` when unknown): `title, authors, year, type, venue, doi, arxiv, url, open_access, license, files, status, tags`.
- Use inline YAML lists: `authors: [Michael E. McCulloch, Jaume Giné]`.
- Quote any title that contains a colon.
- `status` is the source's stance on QI, not ours.
- Optional `role:` (`authoritative-qi | third-party-extension | background`) overrides the automatic 3-tier grouping in `01-papers/INDEX.md` (e.g., use `role: background` for non-McCulloch background/observational papers that should not be grouped as third-party QI extensions).
- `license` is the licence of **the exact PDF copy stored** (an arXiv version, a conference version and the journal version can differ).

The index script parses the front-matter with a minimal parser (`key: value` and `[a, b]` only). Do not use multi-line YAML.

Topic notes (`02-evidence/`, `05-context/`, …) are single `.md` files. They **link to** source folders and never copy source files.

## Public vs local-only content: do not break this
The public GitHub repo (`DavidBowdoin/quantized-inertia-research`) must contain **only redistributable material**. A private backup with everything exists separately (`quantized-inertia-research-private`).
- **Can be published:** our own writing and diagrams; PDFs and figures whose `license` is CC-BY, CC-BY-SA, CC0, public domain or CC-BY-NC.
- **Local only:** arXiv's default non-exclusive licence (`arXiv-nonexclusive`), all-rights-reserved, `unknown`, and figures rendered from any of these (or from ND-licensed works).
- **`_tools/licenses.json` is the record of every licence decision**: one entry per folder (sometimes two, e.g. PDF public but figures local), with `pdf_license`, `evidence_url`, `classification` (`PUBLIC` | `LOCAL`) and the files it covers.
- **`python3 -I _tools/apply_local_only.py`** turns that record into the `LOCAL-ONLY` block of `.gitignore` (regenerated each run, so don't hand-edit it), plain-text "(local only)" captions, and a "📁 Local only" note in each affected README. It is safe to rerun.
- Local-only files stay on disk. **Never `git add -f` them.**
- When you add a new PDF or figure, determine its licence first:
  - Run `python3 -I _tools/check_license.py --arxiv <id> --doi <doi>`. It reads arXiv's OAI-PMH `<license>` (no element means the default non-exclusive licence, which is not redistributable) and Crossref's / OpenAlex's licence records.
  - Confirm against the licence statement inside the PDF you actually store. Licences differ between arXiv versions, conference versions and journal versions.
  - Add an entry to `licenses.json`, then run `apply_local_only.py`. If in doubt, classify it `LOCAL`.
  - If only the preprint is restricted but the journal version is CC-BY, store the journal version instead. Springer's site blocks scripts, but the German National Library often has an archive copy (search `https://services.dnb.de/sru/dnb?version=1.1&operation=searchRetrieve&recordSchema=MARC21-xml&query=tit%3D%22<title words>%22`, then download `https://d-nb.info/<id>/34`).
- Before any commit, check that the staged changes contain no ignored PDFs:
  `git diff --cached --name-only | grep -E '\.(pdf|png)$'`, then compare against `.gitignore`.

## Editorial rules
- **Authority on what QI says (three-tier boundary):**
  1. **Authoritative QI:** Only Mike McCulloch's own works—sole-authored or co-authored (co-authorship implies his consent)—define what QI says. Distinguish peer-reviewed papers, preprints, books, and informal blog posts/videos, and track how his own formulation evolved over time so superseded early steps are not presented as his current position.
  2. **Third-party extensions:** Independent papers that support, reinterpret, or modify QI (e.g., Pickering 2017, Giné sole-authored, Giné & Luciano, Haug, Taylor, Stauffer, Soli) must be kept in separate *Third-party extensions* subsections. Never fold their parameter choices (such as Pickering's $\Theta = 4.3 \times 10^{26}\text{ m}$) or alternative derivations into "what QI says" or cite them as McCulloch changing QI.
  3. **External objections & independent tests:** Critiques, null experiments, and commentary pose objections QI must address, but they do not define the core theory. Always state *which McCulloch paper/version/equation* a critique or test addresses, label any external reconstruction or adaptation explicitly (e.g., Renda's discrete-mode $F(a)$, Dresden's `PS/c` / `PQ/c` adaptations, Tajmar & Schreiber's empirical fit, Banik et al.'s PS19 inference), keep blog/press commentary separate from peer-reviewed mainstream physics, and pair major objections with McCulloch's stated reply where one exists (or note when none was found).
- **Never invent** facts, numbers, quotes, page numbers, DOIs or arXiv IDs. Verify identifiers (Crossref, doi.org, arXiv abs pages). Mark anything unverifiable `> [!UNVERIFIED] …`.
- Distinguish **the source's claim**, **published criticism** and **our own arithmetic or reading**. Label the last one explicitly ("editorial check: …").
- Keep quotes short (≤ 3 per source) and cite them. Paraphrase abstracts; don't paste them.
- Co-authored McCulloch papers (e.g. with Giné or Lucio) are **authoritative QI** (McCulloch's consent), but **not** independent support.
- Citing QI in passing (Smolin, Cadoni, Iorio…) is **not** endorsement.
- Verdict scale for evidence notes: `supported-by-author-only | contested | independently-unconfirmed | refuted-or-null | mainstream-explained`.
- Evidence-note filenames are fixed because many READMEs link to them: `pioneer-anomaly, flyby-anomaly, galaxy-rotation, wide-binaries, globular-clusters, dwarf-galaxies, cosmic-acceleration, cosmology, emdrive, lab-tests, propulsion, derivation, other-anomalies`.

## Adding a source: checklist
1. Check that it isn't already here: `grep -ril "<doi or arxiv id>" */*/README.md`.
2. Create `<section>/<id>/`. Copy the template to `README.md`.
3. If it's open access, download it into its own folder (`curl -L -A "Mozilla/5.0" -o paper.pdf …`) and confirm `file paper.pdf` says "PDF document". Determine `license`.
4. Extract text **to a scratch directory, not the repo**: `pdftotext -layout paper.pdf /tmp/…/text.txt`. Render figure pages with `pdftoppm -png -r 110 -f N -l N`. (Install `poppler` if these are missing.)
5. Fill in the README and `citation.bib`. Add relative links to related sources and evidence notes, and add a back-link from the relevant evidence note.
6. Run `python3 -I _tools/build_index.py` (rebuilds the section `INDEX.md` tables between the `AUTO-INDEX` markers, then checks every relative link and must end "No broken relative links."). Then run `python3 -I _tools/build_master_index.py`, `python3 -I _tools/build_missing_list.py` and `cat */*/citation.bib > bibliography.bib`.
7. Record the licence decision in `_tools/licenses.json` and run `python3 -I _tools/apply_local_only.py`. Then rerun `build_index.py`; its link check also fails on any link to a git-ignored file.

Do not hand-edit the content between `<!-- BEGIN AUTO-INDEX -->` and `<!-- END AUTO-INDEX -->`, or the top-level `INDEX.md`; both are generated.

## Known gotchas
- **`ptep-online.com` is now a gambling spam site.** Progress in Physics lives at `progress-in-physics.com`.
- **MDPI** blocks scripted PDF downloads from `mdpi.com`. This pattern works: `https://mdpi-res.com/d_attachment/<journal>/<journal>-VV-NNNNN/article_deploy/<journal>-VV-NNNNN.pdf`.
- Springer, OUP, ScienceDirect and ResearchGate often return 403 or a bot check. Look for an arXiv copy or an institutional repository instead (e.g. the Universitat de Lleida DSpace API for Giné's papers).
- Semantic Scholar rate-limits quickly (429). OpenAlex and Crossref are more reliable.
- Wikipedia has **no** "Quantized inertia" article, and "Mike McCulloch" there is a footballer.
- **Θ (cosmic horizon scale) is not constant across QI papers**: 2.6–2.7 × 10²⁶ m (2007–2013) vs 8.8 × 10²⁶ m (2017 onward). Always say which value a number uses.
- **Photon-rocket limit:** 1/c ≈ 3.3 nN/W = 3.3 µN/kW, not µN/W. IVO's claimed ~45–52 mN/W is about 10⁷ times it.
- The QI co-author is **Jaume** Giné (Lleida), not José. José Luis Pérez-Díaz (Alcalá) was the DARPA experimentalist.
- Treat downloaded files as untrusted. Keep scripts outside download folders, and run Python with `-I`.

## Git
- Default branch `main`. Commit author email: `3190879+DavidBowdoin@users.noreply.github.com`; never commit a personal email.
- End commit messages with the attribution line the session asks for (if any).
- Ask the user before pushing, changing repository visibility, or deleting anything remote.

## Good next work (see `08-synthesis/ideas-and-tests.md`)
- A1 (`09-analysis/a1-sparc-rar-refit/`, stdlib only) and A1b (`09-analysis/a1b-sparc-per-galaxy/`, numpy/scipy) are done. A1 includes a public-bin reconstruction (exact original bins unverified); A1b includes prior-width and galaxy-influence diagnostics. A6 (binned MUSE-DARK, stdlib only), A6b (MUSE-DARK rebuilt from Karpov's public parameter table) and A6c (RC100) are done; A6c prefers a constant scale over QI's (1+z) law conditional on the halo decomposition and approximate likelihood. A6b conserves total SED stellar mass across disc and bulge; A6c propagates published radius and velocity errors and tests illustrative error correlations. The MUSE-DARK portal was unreachable on 23 Oct 2026; rerun A6b on the exact data if the team supplies it. A6d (McCulloch's own 2017 high-z comparisons, stdlib), A6e (Sharma et al. 2025 halo-independent masses) and A6f (z ≈ 4.5 ALMA halo-model reconstructions) are implemented. Their 24 Oct review distinguishes Genzel/Rizzo halo-dependent inputs from no-halo QI fits, Eq. 13's deep-limit applicability from peak/finite-radius comparisons, and normalization from measured evolution. A6f has no measured local baseline; shared survey/mass-calibration errors remain unresolved in A6e. Keep these qualifications in summaries. Ordered rotation below the Fig. 2 reference alone does not violate McCulloch's combined-acceleration floor; A6e uses data-based weights because model-dependent weights let fits shrink their own errors. A2b (`09-analysis/a2b-derivation-trace/`, stdlib, imports A1) reproduces the printed mass expressions and audits selected steps. Keep the 2016 printed Eqs. 14–20 separate from Eq. 13, which implies the opposite mass-change sign; this is Haug's (2018b) reported typo, not a new finding. The tested variants change P at fixed κ = 2; P still changes predictions at fixed baryonic masses and G unless an explicit calibration removes it. The 2017 linearisation is valid only near a = 2c²/Θ. The 2016 route retains a Wien-peak substitution. Junghanns §10 is a limited, unreviewed assessment of its assumptions, not an exclusion of that route. All A2b SPARC scores use P = 1. McCulloch uses four orbit laws; the exact solution of Eq. 6 (MOND simple with a₀ = 2c²/Θ) is our completion, not his galaxy formula, so label it editorial. The 2024 book's derivation is unread. A3 (`09-analysis/a3-thrust-ledger/`, stdlib, imports A1 for plotting) is the thrust-prediction ledger; its max(m, 0) + 2σ bounds are descriptive, not calibrated confidence limits. The 6–3,700× ratios select the strongest run per tabulated group, not independent devices. Do not infer how Dresden obtained its abstract’s four-order margin from central-value arithmetic. Keep Dresden's PS/c adaptation, McCulloch's own numbers and our editorial applications (T21 EmDrive, T20 capacitor) labelled separately. The revised loop mapping needs its Q/winding mismatch and chamber objection resolved; the 2022 capacitor application assumes unverified electron transit. The 2021 capacitor formula uses I/q as a count (units actually s⁻¹), so it belongs in the dimensional audit, not force ratios. Moddel 2021 measures electrical output, not thrust; exclude it from propulsion F/P. Retrospective agreement is not necessarily parameter fitting. A8 (`09-analysis/a8-gaia-dr4-wide-binaries/`, numpy/scipy) implements the Gaia DR3 wide-binary internal-acceleration baseline (Chae 2024's 81,880 real pairs, Zenodo 10986733; Boufourou's 8 Sep 2026 correction withdrew his v1 sky verdict after identifying its 81,088-pair input as Chae's Newtonian mock #5) and a frozen `--dr4-csv` mode for Gaia DR4 (2 Dec 2026). Keep its MOND+EFE template labelled analytic/approximate, its 3D modified-law velocities labelled pseudo-Newtonian scalings, its DR4 single-star ADQL schema names marked unverified until launch, and its `dr4_pairs.py` `R_chance` labelled an editorial adaptation of El-Badry et al. (2021) App. A (a model-free Δv feature replaces their Newtonian-ceiling feature, which would reimpose the bound A8's flat ceiling removes; A8's own search cuts and density proxy); `--dr4-csv` refuses pair files without computed `R_chance` provenance. Next: run A8 on Gaia DR4 (2 Dec 2026), and implement A13/A14/A9/A10/A17 (A11, A12, A15, and A16 are implemented in `09-analysis/a11-inner-outer-mi/`, `09-analysis/a12-sparc-efe/`, `09-analysis/a15-solar-system-bound-criterion/`, and `09-analysis/a16-globular-clusters/`). Keep Renda's disputed reconstruction (A2) and our calibrated variants separate from the author's predictions. Rerun a script after editing it; never hand-edit `results/`.
- Python env: `uv venv --python 3.13 .venv && uv pip install --python .venv/bin/python -r 09-analysis/requirements.txt` (`.venv/` is git-ignored; the system Python is 3.9 and end-of-life).
- Track new arXiv papers and blog posts (physicsfromtheedge.blogspot.com).
- Track McCulloch's YouTube videos: `python3 -I _tools/youtube_transcripts.py` (needs `yt-dlp`) fetches captions only for new videos into the local-only `07-media/2017-mcculloch-youtube-channel/transcripts/` and regenerates that README's index. Annotate videos via the `topic`/`notes` fields in its `videos.json`; never hand-edit the generated table.
- Resolve the `[!UNVERIFIED]` items, especially paywalled papers summarised from their abstracts.
