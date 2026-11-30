"""A6d: reproduce McCulloch's 2017 high-redshift comparisons, then apply his own equations to the same data.

Editorial analysis for the Quantized Inertia research archive. Python 3 standard library only.

McCulloch 2017 (Ap&SS 362, 149; arXiv:1709.04918), Sect. 4, makes two high-z comparisons:
1. Tully-Fisher: Eq. 13 gives M = v^4 Theta_now / (2 G c^2 (1+z)), so at fixed v the mass falls by log10(1+z).
   He compares -0.28 and -0.52 dex with Uebler et al. 2017 at z = 0.9 and 2.3.
2. Genzel et al. 2017: the observed acceleration of six galaxies against the QI "minimum acceleration"
   2c^2/Theta(z), Theta(z) = Theta_now/(1+z). He reports QI 9-19% higher for the four lower-z galaxies.

Inputs are typed from the source tables (numbers only), with locations given below.
The Eq. 8 extension is conditional on Genzel's NFW-derived baryonic parameters. Eq. 13 is a deep-limit
relation, whereas Uebler uses maximum circular velocities; its applicability is not established here.
The Fig. 2 reference is not a floor on ordered rotation alone: Sect. 2 includes a varying component a'.

Run:  python3 -I 09-analysis/a6d-mcculloch-2017-highz/highz_2017.py
"""
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
C = 2.99792458e8
THETA0 = 8.8e26            # McCulloch 2017
KK_TO_SI = 1e6 / 3.0856775814913673e19
A_Q0 = 2 * C * C / THETA0  # 2.04e-10 m/s^2

# Genzel et al. 2017, Nature 543, 397, Table 1 (arXiv:1703.04310v1 p. 4):
# name, z, H-band R1/2 (kpc), R1/2 of the n=1 fit (kpc), vc(R1/2) (km/s), fDM(R1/2), its +-2 rms or upper limit
GENZEL = [
    ("COS4 01351", 0.854, 8.6, 7.3, 276, 0.21, "±0.1"),
    ("D3a 6397", 1.500, 5.9, 7.4, 310, 0.17, "<0.38"),
    ("GS4 43501", 1.613, 4.9, 4.9, 257, 0.19, "±0.09"),
    ("zC 406690", 2.196, 5.5, 5.5, 301, 0.00, "<0.08"),
    ("zC 400569", 2.242, 4.0, 3.3, 364, 0.00, "<0.07"),
    ("D3a 15504", 2.383, 6.3, 6.0, 299, 0.12, "<0.26"),
]
# Uebler et al. 2017, ApJ 842, 121 (arXiv:1703.04321v2), Sect. 3.3 and Fig. 5: baryonic TFR, local slope a = 3.75
# (Lelli et al. 2016), v_ref = 242 km/s. Zero points b and offsets from the local relation.
UEBLER = dict(
    btfr=dict(z=[0.9, 2.3], b=[10.68, 10.85], b_err=[0.04, 0.05], offset_from_local=[-0.44, -0.27]),
    stfr=dict(z=[0.9, 2.3], offset_from_local=[-0.44, -0.42]),
    evolution_first_order_sample=0.28, evolution_w16_sample=0.20,
)
# McCulloch 2017's quoted ranges for the observed mass reduction (Sect. 4).
MCCULLOCH_QUOTED = {"0.9": [-0.38, -0.47], "2.3": [-0.2, -0.47]}
SPARC_A0 = 1.2e-10   # local deep-MOND BTFR normalisation (McGaugh et al. 2016), for the absolute zero-point check


def genzel():
    rows = []
    for name, z, rh, r1, vc, f, ferr in GENZEL:
        a_min = 2 * C * C * (1 + z) / THETA0
        g_n1 = vc ** 2 / r1 * KK_TO_SI
        g_h = vc ** 2 / rh * KK_TO_SI
        gbar = (1 - f) * g_n1
        g_qi = gbar * math.sqrt(1 + a_min / gbar)          # McCulloch 2017 Eq. 8 with Theta(z)
        rows.append(dict(name=name, z=z, a_min=a_min, g_obs_n1=g_n1, g_obs_hband=g_h,
                         ratio_min_over_obs_n1=a_min / g_n1, ratio_min_over_obs_hband=a_min / g_h,
                         gbar=gbar, g_qi_eq8=g_qi, ratio_eq8_over_obs=g_qi / g_n1,
                         fdm_obs=f, fdm_obs_err=ferr, fdm_qi_eq8=1 - gbar / g_qi,
                         below_minimum=g_n1 < a_min))  # Rotational component below the Fig. 2 reference only.
    return rows


def uebler():
    out = []
    for i, z in enumerate(UEBLER["btfr"]["z"]):
        rel = -math.log10(1 + z)                                        # Eq. 13 relative to QI at z = 0
        absolute = rel - math.log10(A_Q0 / SPARC_A0)                    # also shift QI's z = 0 scale against SPARC's
        out.append(dict(z=z, qi_relative=rel, qi_absolute_vs_local=absolute,
                        observed_btfr=UEBLER["btfr"]["offset_from_local"][i],
                        observed_stfr=UEBLER["stfr"]["offset_from_local"][i],
                        mcculloch_quoted=MCCULLOCH_QUOTED[str(z)]))
    b, e = UEBLER["btfr"]["b"], UEBLER["btfr"]["b_err"]
    obs = b[1] - b[0]
    err = math.hypot(*e)
    pred = -math.log10((1 + 2.3) / (1 + 0.9))
    within = dict(observed=obs, observed_err=err, qi_predicted=pred, difference_in_sigma=(obs - pred) / err,
                  alternative_samples=dict(first_order=UEBLER["evolution_first_order_sample"], w16=UEBLER["evolution_w16_sample"]))
    return out, within


PALETTE = {"surface": "#fcfcfb", "ink": "#0b0b0b", "ink2": "#52514e", "grid": "#e4e3df",
           "s1": "#2a78d6", "s2": "#eb6834", "s3": "#1baf7a"}
_SLOT_BY_COLOR = {v: k for k, v in PALETTE.items()}
_TAG_RE = re.compile(r"<(svg|rect|line|path|circle|text)\b([^>]*?)(/?)>")
_ATTR_RE = re.compile(r'([a-zA-Z_:][-a-zA-Z0-9_:.]*)="([^"]*)"')

STYLE = """<style>
text { font-family: -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif; fill: #52514e; font-size: 12px; }
.t { fill: #0b0b0b; font-size: 14px; font-weight: 600; }
@media (prefers-color-scheme: dark) {
  text { fill: #c3c2b7; }
  .t { fill: #f0efec; }
  .f-surface { fill: #1a1a19; } .k-surface { stroke: #1a1a19; }
  .k-ink2 { stroke: #c3c2b7; }
  .k-grid { stroke: #33322f; }
  .f-s1 { fill: #3987e5; } .k-s1 { stroke: #3987e5; }
  .f-s2 { fill: #d95926; } .k-s2 { stroke: #d95926; }
}
</style>"""


def normalize_svg(svg_text):
    def fix_tag(m):
        tag, attr_s, slash = m.group(1), m.group(2), m.group(3)
        attrs = dict(_ATTR_RE.findall(attr_s))
        cls = attrs.get("class", "").split()
        for prop, pref in (("fill", "f-"), ("stroke", "k-")):
            if prop in attrs and attrs[prop] in _SLOT_BY_COLOR:
                slot = _SLOT_BY_COLOR[attrs[prop]]
                attrs[prop] = PALETTE[slot]
                if pref + slot not in cls:
                    cls.append(pref + slot)
        if tag == "svg" and "font-family" not in attrs:
            attrs["font-family"] = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
            attrs["font-size"] = "12"
        elif tag == "text" and "fill" not in attrs:
            attrs["fill"] = PALETTE["ink"] if "t" in cls else PALETTE["ink2"]
        if cls:
            attrs["class"] = " ".join(cls)
        body = " ".join(f'{k}="{v}"' for k, v in attrs.items())
        return f"<{tag}" + (f" {body}" if body else "") + f"{slash}>"

    return _TAG_RE.sub(fix_tag, svg_text)


def fig(rows, path):
    w, h, ml, mr, mt, mb = 620, 560, 64, 20, 44, 50
    lo, hi = 2.0, 17.0
    X = lambda v: ml + (v - lo) / (hi - lo) * (w - ml - mr)
    Y = lambda v: h - mb - (v - lo) / (hi - lo) * (h - mt - mb)
    el = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">',
          "<title>Genzel et al. 2017: Fig. 2 reference and QI conditional on NFW-derived baryons</title>", STYLE,
          f'<rect width="{w}" height="{h}" fill="{PALETTE["surface"]}"/>',
          f'<text class="t" x="{ml}" y="24">Genzel 2017: conditional QI comparison (10⁻¹⁰ m s⁻²)</text>',
          f'<text x="{(ml + w - mr) / 2}" y="{h - 12}" text-anchor="middle">observed v_c²/R₁/₂</text>',
          f'<text transform="translate(16,{(mt + h - mb) / 2}) rotate(-90)" text-anchor="middle">QI reference / conditional prediction</text>']
    for v in (2, 5, 8, 11, 14, 17):
        el.append(f'<line x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{mt}" y2="{h - mb}" stroke="{PALETTE["grid"]}"/>'
                  f'<text x="{X(v):.1f}" y="{h - mb + 16}" text-anchor="middle">{v}</text>'
                  f'<line x1="{ml}" x2="{w - mr}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{PALETTE["grid"]}"/>'
                  f'<text x="{ml - 6}" y="{Y(v) + 4:.1f}" text-anchor="end">{v}</text>')
    el.append(f'<line x1="{X(lo):.1f}" y1="{Y(lo):.1f}" x2="{X(hi):.1f}" y2="{Y(hi):.1f}" stroke="{PALETTE["ink2"]}" stroke-dasharray="3 3"/>')
    for r in rows:
        x = r["g_obs_n1"] * 1e10
        for key, col, lab in (("a_min", PALETTE["s2"], "2017 Fig. 2 reference 2c²(1+z)/Θ₀; not a rotational floor"),
                              ("g_qi_eq8", PALETTE["s1"], "2017 Eq. 8 with Genzel's NFW-derived baryonic acceleration")):
            y = r[key] * 1e10
            el.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="5" fill="{col}" stroke="{PALETTE["surface"]}" stroke-width="2">'
                      f'<title>{r["name"]} (z = {r["z"]}): {lab} = {y:.2f}; observed {x:.2f}</title></circle>')
        el.append(f'<text x="{X(x) + 7:.1f}" y="{Y(r["a_min"] * 1e10) - 6:.1f}">{r["z"]}</text>')
    for i, (lab, col) in enumerate((("Fig. 2 reference: 2c²(1+z)/Θ₀", PALETTE["s2"]),
                                    ("Eq. 8 with Genzel's NFW-derived baryons", PALETTE["s1"]))):
        y = 64 + 18 * i
        el.append(f'<circle cx="{ml + 22}" cy="{y}" r="5" fill="{col}"/><text x="{ml + 34}" y="{y + 4}">{lab}</text>')
    el.append(f'<text x="{X(11):.1f}" y="{Y(10.2):.1f}">line of agreement</text>')
    path.write_text(normalize_svg("\n".join(el + ["</svg>"]) + "\n"))


def main():
    OUT.mkdir(exist_ok=True)
    g = genzel()
    u, within = uebler()
    res = dict(theta0_m=THETA0, a_q0=A_Q0,
               scope=dict(genzel="Eq. 8 conditional on NFW-derived baryonic parameters; no QI refit",
                          below_minimum="Ordered rotation below the Fig. 2 reference, not a violation of the combined-acceleration floor",
                          uebler="Eq. 13 deep-limit comparison using maximum circular velocities; applicability unverified; sigma is not an exclusion significance"),
               genzel=g, uebler=dict(per_redshift=u, within_sample=within, inputs=UEBLER))
    (OUT / "results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, allow_nan=False) + "\n")
    fig(g, OUT / "fig-1-genzel-comparison.svg")
    L = ["# A6d results (generated by highz_2017.py; do not edit)", "",
         "Editorial analysis. Genzel's baryonic accelerations come from NFW halo fits. The Eq. 8 results below are conditional on those inputs; "
         "a no-halo QI refit to the measured kinematics remains open.", "",
         f"QI scale today a_Q(0) = 2c²/Θ₀ = {A_Q0 * 1e10:.3f} × 10⁻¹⁰ m s⁻² (Θ₀ = 8.8 × 10²⁶ m).", "",
         "## Genzel et al. 2017 (accelerations in 10⁻¹⁰ m s⁻²)", "",
         "| Galaxy | z | tabulated v_c²/R₁/₂ (n=1 radius) | Fig. 2 reference 2c²(1+z)/Θ₀ | reference ÷ circular | same, H-band radius | conditional Eq. 8 | Eq. 8 ÷ circular | NFW-fit f_DM | apparent f_DM from Eq. 8 |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in g:
        L.append(f"| {r['name']} | {r['z']} | {r['g_obs_n1'] * 1e10:.2f} | {r['a_min'] * 1e10:.2f} | {r['ratio_min_over_obs_n1']:.2f} | "
                 f"{r['ratio_min_over_obs_hband']:.2f} | {r['g_qi_eq8'] * 1e10:.2f} | {r['ratio_eq8_over_obs']:.2f} | "
                 f"{r['fdm_obs']:.2f} ({r['fdm_obs_err']}) | {r['fdm_qi_eq8']:.2f} |")
    nb = sum(r["below_minimum"] for r in g)
    L += ["", f"The circular acceleration is below the Fig. 2 reference in {nb} of {len(g)} galaxies (n=1 radius). "
          "McCulloch's Eqs. 5–8 include a varying component a′ as well as ordered rotation; the latter can be below 2c²/Θ. "
          "This count is not a violation of Eq. 8 or of the combined-acceleration floor.", "",
          "## Übler et al. 2017 baryonic Tully–Fisher relation (dex of mass at fixed velocity)", "",
          "Eq. 13 assumes slow rotation at the outskirts (McCulloch Sect. 4, Eqs. 10–13). Übler Sect. 2.3–2.4 uses maximum circular velocities "
          "near 2.2 R_d. This reproduces the author's comparison without establishing the deep-limit approximation for that sample.", "",
          "| z | observed bTFR offset from local | observed sTFR offset | McCulloch's quoted range | QI Eq. 13, relative to QI at z = 0 | QI absolute, relative to the SPARC normalisation |",
          "|---|---|---|---|---|---|"]
    for r in u:
        L.append(f"| {r['z']} | {r['observed_btfr']:+.2f} | {r['observed_stfr']:+.2f} | {r['mcculloch_quoted'][0]:+.2f} to {r['mcculloch_quoted'][1]:+.2f} | "
                 f"{r['qi_relative']:+.2f} | {r['qi_absolute_vs_local']:+.2f} |")
    L += ["", f"Within Übler's sample, z ≈ 0.9 → 2.3: observed bTFR zero point changes by {within['observed']:+.2f} ± {within['observed_err']:.2f} dex; "
          f"the Eq. 13 deep-limit formula gives {within['qi_predicted']:+.2f} dex (difference {within['difference_in_sigma']:.1f} times the quoted statistical error). "
          "This is an arithmetic discrepancy in that comparison, not a calibrated QI exclusion significance. "
          f"Übler's alternative samples give +{UEBLER['evolution_first_order_sample']:.2f} and +{UEBLER['evolution_w16_sample']:.2f} dex."]
    (OUT / "summary.md").write_text("\n".join(L) + "\n")
    print((OUT / "summary.md").read_text())


if __name__ == "__main__":
    main()
