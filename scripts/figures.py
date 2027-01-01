"""Draw vector illustrations from frozen observations. No external fonts or images.

Every data figure is written four times, for two languages and two color schemes:
name.svg (English, light), name-dark.svg, name-zh.svg and name-zh-dark.svg.
"""

import json
import math
from html import escape
from pathlib import Path

base = Path(__file__).resolve().parents[1]
out = base / "docs/assets"

SANS = "'Helvetica Neue', Arial, 'PingFang SC', 'Microsoft YaHei', 'Noto Sans CJK SC', sans-serif"
SERIF = "Georgia, 'Songti SC', 'Noto Serif CJK SC', SimSun, serif"

# Each color has one job. Measured and predicted always differ in shape as well.
THEMES = {
    "light": {
        "bg": "#fcfbf6",
        "ink": "#102c36",
        "soft": "#46606a",
        "grid": "#dfe8e4",
        "rule": "#b9cac4",
        "measured": "#007a5f",
        "predicted": "#b7401c",
        "bar": "#7f989e",
        "cell": "#edf2ee",
        "Pd": ("#007a5f", "#ffffff"),
        "Pb": ("#4a6a80", "#ffffff"),
        "Bi": ("#b7401c", "#ffffff"),
    },
    "dark": {
        "bg": "#10212a",
        "ink": "#e8f1ee",
        "soft": "#a9bec1",
        "grid": "#243d47",
        "rule": "#3c5862",
        "measured": "#2fa386",
        "predicted": "#d9683f",
        "bar": "#5f7f88",
        "cell": "#0b181e",
        "Pd": ("#7be1c5", "#0e2631"),
        "Pb": ("#ccdfed", "#0e2631"),
        "Bi": ("#ffab79", "#0e2631"),
    },
}
# The cover is a single dark panel in both color schemes.
DEEP = "#102c36"
ATOMS = {
    "Pt": ("#e1fff6", "#58d1b3", "#138678"),
    "Pb": ("#ffffff", "#c6d9e3", "#55778e"),
    "Bi": ("#fff1d5", "#ffa171", "#b44a2d"),
}


def data(stem):
    return json.loads((base / "evidence" / f"{stem}.json").read_text())


gp = data("gp")
pt = data("ptpb3bi")


def n(value):
    """Fixed precision keeps the output identical across platforms."""
    return f"{value:.2f}".rstrip("0").rstrip(".")


def t(x, y, s, size=18, color="", weight=400, anchor="start", font=SANS):
    return f'<text x="{n(x)}" y="{n(y)}" fill="{color}" font-family="{font}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>'


def line(x1, y1, x2, y2, color, width=1, extra=""):
    return f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" stroke="{color}" stroke-width="{n(width)}" {extra}/>'


def dot(x, y, r, color, extra=""):
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{color}" {extra}/>'


def box(x, y, w, h, color, extra=""):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="{color}" {extra}/>'


def wrap(w, h, title, body, fill):
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{escape(title)}</title>',
            box(0, 0, w, h, fill),
            *body,
            "</svg>\n",
        ]
    )


def draw(name, figure):
    for lang in ("en", "zh"):
        for theme, c in THEMES.items():
            tx = lambda zh, en: zh if lang == "zh" else en
            w, h, title, body = figure(tx, c)
            suffix = ("-zh" if lang == "zh" else "") + ("-dark" if theme == "dark" else "")
            (out / f"{name}{suffix}.svg").write_text(wrap(w, h, title, body, c["bg"]))


def measured(x, y, c, r=8):
    return dot(x, y, r, c["measured"], f'stroke="{c["bg"]}" stroke-width="2"')


def predicted(x, y, c, r=7):
    return box(x - r, y - r, 2 * r, 2 * r, c["predicted"], f'stroke="{c["bg"]}" stroke-width="2"')


def family(tx, c):
    title = tx(
        "三种后续材料实测相差 1.50 K，模型只拉开 0.106 K",
        "Follow-ups span 1.50 K in the lab and 0.106 K in the model",
    )
    a = [
        t(40, 58, title, 29, c["ink"], 700),
        measured(49, 97, c),
        t(66, 103, tx("实测", "Measured"), 18, c["soft"]),
        predicted(tx(136, 171), 97, c),
        t(tx(153, 188), 103, tx("四通道 GP 回算", "Four-channel GP"), 18, c["soft"]),
    ]
    x = lambda v: 206 + (v - 2.5) * 276
    for j in range(6):
        u = 2.5 + 0.5 * j
        a += [
            line(x(u), 150, x(u), 390, c["grid"], 1.5),
            t(x(u), 418, f"{u:.1f}" + (" K" if j == 5 else ""), 17, c["soft"], anchor="middle"),
        ]
    mean = gp["constant_mean"]
    a += [
        line(x(mean), 142, x(mean), 390, c["soft"], 2, 'stroke-dasharray="5 5"'),
        t(x(mean), 134, tx(f"常数均值 {mean:.3f}", f"Constant mean {mean:.3f}"), 16, c["soft"], anchor="middle"),
    ]
    for i, (key, temp) in enumerate(gp["experimental_K"].items()):
        y = 180 + i * 60
        v = next(r["mean_K"] for r in gp["pt"] if r["element"] == key and r["strain"] == 0)
        a += [
            t(40, y + 8, key, 24, c["ink"], 700),
            t(84, y + 7, tx("后续", "follow-up") if i else tx("起点", "parent"), 16, c["soft"]),
            line(x(v), y, x(temp), y, c["rule"], 3),
            predicted(x(v), y, c),
            measured(x(temp), y, c),
            t(x(v) - 16, y + 6, f"{v:.3f}", 17, c["ink"], 500, "end"),
            t(x(temp) + 16, y + 6, f"{temp:g}", 18, c["ink"], 700),
        ]
    a += [
        t(
            40,
            458,
            tx(
                "只画点估计。结构来自合成后的精修，参数固定，预测标准差约 5 K。",
                "Point estimates on post-synthesis structures. Fixed parameters, predictive SD near 5 K.",
            ),
            16,
            c["soft"],
        )
    ]
    return 960, 484, title, a


def coverage(tx, c):
    title = tx(
        "预测超过 10 K 时，95% 区间漏掉一半以上的实测值",
        "Above 10 K, the 95% intervals miss more than half the values",
    )
    x = lambda u: 92 + (u - 50) * 8.6
    y = lambda v: 410 - v * 2.9
    a = [t(40, 58, title, 29, c["ink"], 700)]
    a += [t(40, 98, tx("实际覆盖率", "Observed coverage"), 17, c["soft"])]
    for tick in (0, 25, 50, 75, 100):
        a += [
            line(92, y(tick), 522, y(tick), c["grid"], 1.5),
            t(80, y(tick) + 6, f"{tick}%", 16, c["soft"], anchor="end"),
        ]
    for tick in (50, 60, 70, 80, 90, 100):
        a += [t(x(tick), 436, f"{tick}%", 16, c["soft"], anchor="middle")]
    a += [
        line(x(50), y(50), x(100), y(100), c["soft"], 2, 'stroke-dasharray="5 5"'),
        t(307, 464, tx("名义覆盖率。虚线表示完全校准。", "Nominal level. Dashed line is exact calibration."), 16, c["soft"], anchor="middle"),
        t(590, 138, tx("名义 95% 的区间", "At nominal 95%"), 18, c["ink"], 700),
    ]
    series = [
        ("prediction_at_most_10K", tx("预测 ≤ 10 K", "Predicted ≤ 10 K"), c["bar"]),
        ("all", tx("全部留出记录", "All held-out rows"), c["ink"]),
        ("prediction_above_10K", tx("预测 > 10 K", "Predicted > 10 K"), c["predicted"]),
    ]
    for j, (key, name, color) in enumerate(series):
        r = gp["report"][key]
        pts = [(x(float(k)), y(100 * v / r["n"])) for k, v in r["coverage_counts"].items()]
        a += [
            f'<polyline points="{" ".join(n(u) + "," + n(v) for u, v in pts)}" stroke="{color}" stroke-width="3" fill="none"/>'
        ]
        a += [dot(u, v, 5, color, f'stroke="{c["bg"]}" stroke-width="2"') for u, v in pts]
        hits = r["coverage_counts"]["95"]
        top = 178 + 84 * j
        share = hits / r["n"]
        a += [
            dot(596, top - 6, 6, color),
            t(612, top, name, 18, c["ink"], 500),
            t(920, top, f"{100 * share:.1f}%", 22, c["ink"], 700, "end"),
            box(590, top + 16, 330, 12, c["grid"]),
            box(590, top + 16, 330 * share, 12, color),
            line(590 + 330 * 0.95, top + 11, 590 + 330 * 0.95, top + 33, c["ink"], 2),
            t(920, top + 50, f"{hits} / {r['n']}", 16, c["soft"], anchor="end"),
        ]
    a += [t(590, 464, tx("竖线标出 95%。高斯区间已含观测噪声。", "Marker at 95%. Intervals include noise."), 16, c["soft"])]
    return 960, 490, title, a


def ranking(tx, c):
    d = data("benchmark")
    probs = d["checkpoints"]["gp21"]["contrasts"]["observation"]["order_probabilities"]
    title = tx(
        "三个均值排对了，六种顺序仍难分高下",
        "The means are in order. The six rankings are nearly tied",
    )
    a = [
        t(40, 58, title, 29, c["ink"], 700),
        measured(49, 103, c),
        t(66, 109, tx("实测", "Measured"), 17, c["soft"]),
        predicted(tx(134, 165), 103, c),
        t(tx(151, 182), 109, tx("GP21 均值 / K", "GP21 mean / K"), 17, c["soft"]),
        t(520, 109, tx("联合分布中的排序概率", "Joint probability of each order"), 17, c["soft"]),
    ]
    x = lambda v: 84 + 146 * (v - 2.5)
    for j in range(6):
        value = 2.5 + j * 0.5
        a += [
            line(x(value), 136, x(value), 388, c["grid"], 1.5),
            t(x(value), 416, f"{value:.1f}", 16, c["soft"], anchor="middle"),
        ]
    for i, name in enumerate(("Au", "Pd", "Rh")):
        y = 182 + i * 80
        v = d["family"]["gp21"]["values_K"][name]
        ref = d["measured_K"][name]
        a += [
            t(40, y + 8, name, 22, c["ink"], 700),
            line(x(v), y, x(ref), y, c["rule"], 3),
            predicted(x(v), y, c),
            measured(x(ref), y, c),
            t(x(v), y + 32, f"{v:.6f}", 16, c["ink"], 500, "middle"),
            t(x(ref), y - 17, f"{ref:.1f}", 17, c["ink"], 700, "middle"),
        ]
    left, scale = 656, 1000
    for i, (order, p) in enumerate(probs.items()):
        y = 158 + 43 * i
        seen = order == "Au>Pd>Rh"
        weight = 700 if seen else 400
        a += [
            t(520, y + 6, order.replace(">", " > "), 17, c["ink"], weight),
            box(left, y - 8, scale * p, 16, c["measured"] if seen else c["bar"]),
            t(920, y + 6, f"{100 * p:.2f}%", 17, c["ink"], weight, "end"),
        ]
    sixth = left + scale / 6
    a += [
        line(sixth, 136, sixth, 388, c["ink"], 1.5, 'stroke-dasharray="4 4"'),
        t(sixth, 416, "1/6", 16, c["soft"], anchor="middle"),
        t(
            40,
            458,
            tx(
                "绿条是实测顺序。固定权重，含观测噪声。均值多列几位，只为看清先后。",
                "Green bar is the measured order. Frozen weights, noise included. Extra digits separate the means.",
            ),
            16,
            c["soft"],
        ),
    ]
    return 960, 484, title, a


def ordering(tx, c):
    d, cell = data("pd-summary"), data("pd-cell")
    pair = d["largest_mp1_contrast_same_gp_inputs"]
    gap = pair["delta_meV_atom"][0]
    title = tx(
        f"GP 看到的输入完全相同，能量却差 {gap:.3f} meV/原子",
        f"Identical GP inputs, energies {gap:.3f} meV per atom apart",
    )
    a = [t(40, 58, title, 29, c["ink"], 700)]
    for k, symbol in enumerate(("Pd", "Pb", "Bi")):
        u = 48 + 76 * k
        fill = c[symbol][0]
        a += [
            box(u - 8, 89, 16, 16, fill, 'rx="3"') if symbol == "Pd" else dot(u, 97, 8, fill),
            t(u + 15, 103, symbol, 17, c["soft"]),
        ]
    a += [
        t(
            920,
            103,
            tx("Pd₄Pb₈Bi₈ 晶胞的两层，坐标固定", "Two layers of one Pd₄Pb₈Bi₈ cell, fixed coordinates"),
            17,
            c["soft"],
            anchor="end",
        )
    ]
    size = 196
    for j, mask in enumerate(pair["masks"]):
        left = 40 + j * 456
        a += [t(left, 152, f"{'AB'[j]}   {mask:04X}", 20, c["ink"], 700)]
        for layer in (0, 1):
            ox, oy = left + layer * 228, 178
            a += [box(ox, oy, size, size, c["cell"], f'stroke="{c["rule"]}"')]
            for g in (1, 2, 3):
                u = size * g / 4
                a += [
                    line(ox + u, oy, ox + u, oy + size, c["grid"]),
                    line(ox, oy + u, ox + size, oy + u, c["grid"]),
                ]
            for i, (fx, fy, fz) in enumerate(cell["fractional"]):
                if fz * 2 != layer:
                    continue
                name = "Pd" if i >= 16 else ("Bi" if mask >> i & 1 else "Pb")
                px, py = ox + fx * size, oy + (1 - fy) * size
                fill, label = c[name]
                a += [
                    box(px - 13, py - 13, 26, 26, fill, 'rx="4"') if name == "Pd" else dot(px, py, 15, fill),
                    t(px, py + 4.5, name, 13, label, 700, "middle"),
                ]
            a += [t(ox + size / 2, 410, ("z = 0", "z = ½")[layer], 16, c["soft"], anchor="middle")]
    p = pair["predictions"]
    a += [
        t(
            40,
            458,
            tx(
                f"两者都得到 GP4 {p['gp4']:.4f} K、GP21 {p['gp21']:.4f} K。按 MP-1 最大能量差挑选，不代表常见程度。",
                f"Both give GP4 {p['gp4']:.4f} K and GP21 {p['gp21']:.4f} K. Selected for the largest MP-1 gap, so not a typical pair.",
            ),
            16,
            c["soft"],
        )
    ]
    return 960, 484, title, a


def lattice(cx, cy, scale, left, right, height):
    """A patch of the refined structure down c, with one Pt shell in front."""
    sites, edge = pt["sites"], pt["a_A"]
    hx, hy = sites[0]["frac"][0], sites[0]["frac"][1]
    spot = lambda s, i, j: (
        cx + (s["frac"][0] + i - hx) * edge * scale,
        cy - (s["frac"][1] + j - hy) * edge * scale,
    )
    atoms = []
    for i in range(-3, 4):
        for j in range(-3, 4):
            for s in sites:
                u, v = spot(s, i, j)
                if left - 60 < u < right + 60 and -60 < v < height + 60:
                    atoms.append((u, v, s["element"], s["frac"][2]))
    a = []
    # Sites sit at z = 0 or 1/2, so contacts between layers are half of c apart.
    for mu, mv, metal, mz in atoms:
        if metal != "Pt":
            continue
        for u, v, _, z in atoms:
            gap = 0 if z == mz else pt["c_A"] / 2
            if 0 < math.hypot((u - mu) / scale, (v - mv) / scale, gap) <= pt["cutoff_A"]:
                a += [line(mu, mv, u, v, "#2f525d", 2.5)]
    for u, v, e, z in atoms:
        a += [dot(u, v, scale * (0.62 if z else 0.5), {"Pt": "#2f7f74", "Pb": "#4d6b79", "Bi": "#8d5a47"}[e])]
    return a


def gradients():
    return [
        f'<radialGradient id="{e}" cx=".3" cy=".23" r=".79"><stop stop-color="{hi}"/><stop offset=".52" stop-color="{mid}"/><stop offset="1" stop-color="{lo}"/></radialGradient>'
        for e, (hi, mid, lo) in ATOMS.items()
    ]


def shell(cx, cy, scale):
    """The nine neighbors within 3.10 Å of Pt, slightly tilted so that both c offsets show."""
    az, tilt = -2.27, 1.16
    pts = []
    for item in pt["neighbors"]:
        x, y, z = item["displacement_A"]
        u = math.cos(az) * x + math.sin(az) * y
        v = -math.sin(az) * x + math.cos(az) * y
        depth = math.cos(tilt) * v + math.sin(tilt) * z
        pts.append((depth, cx + scale * u, cy + scale * (math.sin(tilt) * v - math.cos(tilt) * z), item["element"]))
    a = [line(cx, cy, x, y, "#86aab0", scale * 0.11) for _, x, y, _ in pts]
    for depth, x, y, e in sorted([*pts, (0, cx, cy, "Pt")]):
        r = scale * (0.56 if (x, y) == (cx, cy) else 0.37 + depth * 0.02)
        a += [dot(x, y, r, f"url(#{e})")]
    return a


def panel(w, h, cx, cy, grain, zoom):
    """Shared right-hand scene. The fade keeps the text area quiet."""
    return [
        "<defs>",
        *gradients(),
        f'<linearGradient id="fade" x1="0" x2="1"><stop offset=".50" stop-color="{DEEP}"/><stop offset=".72" stop-color="{DEEP}" stop-opacity=".35"/><stop offset="1" stop-color="{DEEP}" stop-opacity=".2"/></linearGradient>',
        f'<radialGradient id="well" cx="{cx}" cy="{cy}" r="{n(zoom * 4.1)}" gradientUnits="userSpaceOnUse"><stop offset=".55" stop-color="{DEEP}"/><stop offset="1" stop-color="{DEEP}" stop-opacity="0"/></radialGradient>',
        "</defs>",
        *lattice(cx, cy, grain, w * 0.48, w, h),
        box(0, 0, w, h, "url(#fade)"),
        dot(cx, cy, zoom * 4.1, "url(#well)"),
        *shell(cx, cy, zoom),
    ]


READINGS = [
    ("2.93 K", "论文预测", "Published", "#fdac83"),
    ("2.98 K", "样品实测", "Measured", "#7ee3c6"),
    ("2.934 K", "公开权重回算", "Recomputed", "#fdac83"),
]


def cover():
    for lang in ("en", "zh"):
        zh = lang == "zh"
        a = panel(1200, 420, 952, 204, 25, 52)
        a += [
            t(56, 128, "晶格与证据" if zh else "Lattice & Evidence", 68, "#fefff5", 700 if zh else 400, font=SERIF),
            t(
                58,
                184,
                "从一条超导预测，到一个结构家族" if zh else "From one prediction to a structural family",
                25,
                "#c8dedc",
            ),
        ]
        for i, (v, name_zh, name_en, color) in enumerate(READINGS):
            a += [
                t(58 + i * 190, 292, v, 38, color, 700),
                t(58 + i * 190, 324, name_zh if zh else name_en, 17, "#c8dedc"),
            ]
        a += [
            t(
                58,
                376,
                "PtPb₃Bi 的超导转变温度。右侧是 Pt 周围 3.10 Å 内的九个近邻。"
                if zh
                else "Transition temperature of PtPb₃Bi. Right, the nine neighbors within 3.10 Å of Pt.",
                17,
                "#a9c3c6",
            )
        ]
        title = "晶格与证据。PtPb₃Bi 的预测、实测与回算" if zh else "Lattice and Evidence. PtPb3Bi predicted, measured and recomputed"
        (out / f"cover{'-zh' if zh else ''}.svg").write_text(wrap(1200, 420, title, a, DEEP))


def social():
    """Source of social.png, the 1280 x 640 card shown when a page is shared."""
    a = panel(1280, 640, 985, 318, 34, 70)
    a += [
        t(72, 176, "晶格与证据", 84, "#fefff5", 700, font=SERIF),
        t(74, 240, "Lattice & Evidence", 42, "#c8dedc", font=SERIF),
        t(74, 330, "从一条超导预测，到一个结构家族", 29, "#fefff5"),
        t(74, 372, "Auditing materials AI against measurements", 24, "#c8dedc"),
    ]
    for i, (v, zh, en, color) in enumerate(READINGS):
        a += [
            t(74 + i * 196, 500, v, 42, color, 700),
            t(74 + i * 196, 536, zh, 21, "#fefff5"),
            t(74 + i * 196, 564, en, 18, "#c8dedc"),
        ]
    (out / "social.svg").write_text(wrap(1280, 640, "晶格与证据 Lattice & Evidence", a, DEEP))


def build():
    out.mkdir(parents=True, exist_ok=True)
    cover()
    social()
    for figure in (family, coverage, ranking, ordering):
        draw(figure.__name__, figure)


if __name__ == "__main__":
    build()
