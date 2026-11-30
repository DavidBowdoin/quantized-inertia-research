# Diagrams

These diagrams were made for this repository. They are hand-written SVG on a light background, and each file has a `<title>` and `<desc>` for accessibility. The plot and the wave paths were generated from formulas by small Python scripts run outside the repository (`python3 -I`). No figure is copied from a paper. Paper figures live in each source folder's `figures/`.

| File | What it shows | Used in |
|---|---|---|
| [qi-mechanism.svg](qi-mechanism.svg) | **Panel A.** An object accelerating to the right. Behind it is the Rindler horizon at c²/\|a\| (hatched region). Unruh waves in front fit up to the distant cosmic horizon; behind, only short waves fit. The radiation pressure is therefore unequal, and the net force opposes the acceleration (McCulloch 2013). **Panel B.** At very low acceleration the Rindler horizon lies beyond the cosmic horizon. Unruh waves that do not fit λ = 2Θ/n are disallowed, so inertia falls as mᵢ = m(1 − 2c²/(\|a\|Θ)) (McCulloch 2007). Not to scale. *Note:* This illustrates McCulloch's original 2007/2013 Casimir-cutoff picture; his later papers (2016, 2020) and 2024 book also derive the same formula from horizon-limited quantum uncertainty and information erasure (see [what-is-qi.md](../../00-overview/what-is-qi.md) §2 and [equations.md](../../00-overview/equations.md) §4). | [what-is-qi.md](../../00-overview/what-is-qi.md) |
| [low-acceleration-regime.svg](low-acceleration-regime.svg) | m_i/m against \|a\| on a log scale, **computed** from m_i/m = 1 − 2c²/(\|a\|Θ). There are two curves: Θ = 2c/H = 2.607 × 10²⁶ m (H = 2.3 × 10⁻¹⁸ s⁻¹, as in 2007; scale 6.9 × 10⁻¹⁰ m s⁻²) and Θ = 8.8 × 10²⁶ m (used from 2017; scale 2.0 × 10⁻¹⁰ m s⁻²). For comparison, the MOND "simple" function μ = x/(1 + x) with a₀ = 1.2 × 10⁻¹⁰ m s⁻² is shown dashed. Shaded bands mark the regions with m_i ≤ 0, which QI interprets as forbidden (a minimum acceleration). The darker band applies to both curves and the lighter band only to the old Θ. 400 points per curve; c = 2.998 × 10⁸ m s⁻¹. | [what-is-qi.md](../../00-overview/what-is-qi.md), [equations.md](../../00-overview/equations.md) |
| [evidence-map.svg](evidence-map.svg) | QI in the centre, with the phenomena it has been applied to arranged around it and colour-coded by status as of Nov 2026. | [what-is-qi.md](../../00-overview/what-is-qi.md), [02-evidence/INDEX.md](../../02-evidence/INDEX.md) |
| [acceleration-regimes-ladder.svg](acceleration-regimes-ladder.svg) | Log-scale acceleration ladder ($10^{-12}$ to $10^2\text{ m s}^{-2}$) placing every tested phenomenon against MOND $a_0$ and QI's 2007 vs. 2017 $a_Q = 2c^2/\Theta$, colour-coded by verdict. | [what-is-qi.md](../../00-overview/what-is-qi.md), [02-evidence/INDEX.md](../../02-evidence/INDEX.md) |
| [theta-evolution.svg](theta-evolution.svg) | Chronological plot (2007–2026) of McCulloch's published cosmic horizon scale $\Theta$ and implied $a_Q = 2c^2/\Theta$, alongside MOND $a_0$, editorial A1/A1b SPARC calibration, and third-party Pickering (2017) plotted separately. | [equations.md](../../00-overview/equations.md) |
| [derivation-lineage.svg](derivation-lineage.svg) | Four chronological QI derivation routes (2007/2013 Unruh–Casimir, 2016 uncertainty principle, 2017–2020 information/widths, 2024 book), their key assumptions, and which published critiques target each route. | [equations.md](../../00-overview/equations.md), [derivation.md](../../02-evidence/derivation.md) |
| [cavity-thrust-schematic.svg](cavity-thrust-schematic.svg) | Three-panel schematic of QI's proposed laboratory thrust setups (EmDrive frustum, asymmetric optical cavity, shielded high-voltage capacitor) with an order-of-magnitude $F/P$ comparison against the $1/c$ photon-rocket limit. | [emdrive.md](../../02-evidence/emdrive.md), [propulsion.md](../../02-evidence/propulsion.md) |
| [qi-vs-mond-efe.svg](qi-vs-mond-efe.svg) | Two-panel comparison of MOND's External Field Effect vs. QI's no-EFE rule, mapping isolated galaxies, Gaia wide binaries, inner-halo GCs, and outer-halo GCs in the $(g_{\rm int}/a_Q, g_{\rm ext}/a_Q)$ plane. | [mond.md](../../05-context/mond.md) |
| [rindler-spacetime.svg](rindler-spacetime.svg) | Standard $(x, ct)$ Minkowski spacetime diagram showing a uniformly accelerated observer's hyperbolic worldline, right Rindler wedge, and future/past Rindler horizons at $d_R = c^2/|a|$. | [rindler-horizons.md](../../05-context/rindler-horizons.md) |

## Status categories used in the evidence map

| Colour | Meaning | Rule applied |
|---|---|---|
| Green | **Claimed fit (QI authors only)** | Published by McCulloch, alone or with co-authors. No independent confirmation or refutation found in this repository. *Green does not mean the claim is confirmed.* |
| Amber | **Contested / inconclusive** | The phenomenon itself is disputed (flybys, Tajmar/Podkletnov, wide binaries), there are conflicting results (capacitors), the outcome is self-described as inconclusive (IVO OTP-2), or a premise or derivation has been challenged in print (Renda 2019; Dickmann & Dickmann 2023; Unruh radiation unobserved). |
| Red | **Refuted or null test** | The target anomaly has a conventional explanation (Pioneer, thermal recoil), a QI prediction was not observed (Pioneer inside 10 AU), or a dedicated lab test was null (EmDrive, laser resonators). |
| Grey | **No result** | The test never ran (IVO Barry-1). |

Tell the maintainers if new sources change any classification. The diagram is generated, so edit the generator rather than the SVG by hand.

## Mermaid versions

GitHub and many Markdown viewers render these directly.

### Mechanism (simplified)

```mermaid
flowchart LR
    A["Object accelerates with a"] --> B["Rindler horizon forms behind it at c²/|a|"]
    A --> C["Object sees Unruh radiation at T = ħa/2πck"]
    B --> D["Behind: only short Unruh waves fit (Rindler-scale cut)"]
    C --> D
    C --> E["In front: waves fit up to the cosmic horizon (Hubble-scale cut)"]
    D --> F["Radiation-pressure imbalance"]
    E --> F
    F --> G["Net force opposes acceleration = inertia (claim)"]
    A -->|"very small a"| H["Unruh waves approach Hubble scale; non-fitting λ ≠ 2Θ/n disallowed"]
    H --> I["Less Unruh energy, so m_i = m(1 − 2c²/|a|Θ)"]
    I --> J["Minimum acceleration ~2c²/Θ; flat rotation curves without dark matter (claim)"]
```

### Evidence map (simplified)

```mermaid
flowchart TB
    QI(("Quantized Inertia"))
    QI --- G1["Galaxy rotation / RAR"]:::g
    QI --- G2["Tully–Fisher"]:::g
    QI --- G3["Cosmic acceleration / a_min"]:::g
    QI --- G4["Dwarf galaxies"]:::g
    QI --- G5["JuMBOs"]:::g
    QI --- A1["Wide binaries & Proxima"]:::a
    QI --- A2["Globular clusters"]:::a
    QI --- A3["Flyby anomalies"]:::a
    QI --- A4["Derivation (Renda, Dickmann, Junghanns)"]:::a
    QI --- A5["Capacitor thrust / IVO OTP-2"]:::a
    QI --- R1["Pioneer & planetary ephemerides"]:::r
    QI --- R2["EmDrive"]:::r
    QI --- R3["Laser resonators"]:::r
    QI --- N1["IVO Barry-1 (no data)"]:::n
    classDef g fill:#e6f4ea,stroke:#2e7d32
    classDef a fill:#fff4d6,stroke:#b07800
    classDef r fill:#fdecea,stroke:#c62828
    classDef n fill:#eeeeee,stroke:#757575
```
