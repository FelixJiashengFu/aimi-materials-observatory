"""Draw vector illustrations from frozen observations. No external fonts or images."""

import json
import math
from html import escape
from pathlib import Path

base = Path(__file__).resolve().parents[1]
out = base / "docs/assets"


def data(stem):
    return json.loads((base / "evidence" / f"{stem}.json").read_text())


gp = data("gp")
pt = data("ptpb3bi")
ink = "#102c36"
slate = "#405c66"
teal = "#006958"
red = "#b7401c"
light = "#e5ecea"
white = "#fcfcf8"


def start(w, h, title, fill=white):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{escape(title)}</title><rect width="{w}" height="{h}" fill="{fill}"/>'
    ]


def save(a, name):
    (out / (name + ".svg")).write_text("\n".join(a + ["</svg>"]) + "\n")


def t(
    x,
    y,
    s,
    size=22,
    color=ink,
    weight=400,
    anchor="start",
    font="Arial, Helvetica, sans-serif",
):
    return f'<text x="{x}" y="{y}" fill="{color}" font-family="{font}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>'


def line(x1, y1, x2, y2, c=light, w=1, extra=""):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" {extra}/>'


def dot(x, y, r, c):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'


def family():
    a = start(
        1080,
        503,
        "Transition temperatures from the experiments and the frozen GP on refined structures",
    )
    a += [
        t(48, 46, "01    /    FAMILY TEST", 17, teal, 700),
        t(48, 92, "Can the model rank the next three compounds?", 34, ink, 700),
    ]
    a += [
        dot(56, 130, 7, teal),
        t(73, 137, "Experiment", 19, slate),
        t(285, 137, "GP reconstruction", 19, slate),
        '<rect x="263" y="123" width="14" height="14" fill="' + red + '"/>',
        line(538, 130, 580, 130, slate, 2, 'stroke-dasharray="6 5"'),
        t(593, 137, "Fitted constant mean", 19, slate),
    ]
    x = lambda v: 228 + (v - 2.5) * 285
    for j in range(6):
        u = 2.5 + 0.5 * j
        a += [
            line(x(u), 164, x(u), 415, light, 2),
            t(x(u), 449, f"{u:.1f}", 18, slate, anchor="middle"),
        ]
    a += [
        line(
            x(gp["constant_mean"]),
            161,
            x(gp["constant_mean"]),
            415,
            slate,
            2,
            'stroke-dasharray="6 6"',
        ),
        t(991, 450, "K", 19, slate),
    ]
    for i, (key, temp) in enumerate(gp["experimental_K"].items()):
        y = 195 + i * 61
        v = next(
            r["mean_K"] for r in gp["pt"] if r["element"] == key and r["strain"] == 0
        )
        a += [
            t(48, y + 8, key, 25, ink, 700),
            t(101, y + 7, "parent" if not i else "follow-up", 17, slate),
            line(x(v), y, x(temp), y, "#96b7b2", 3),
            dot(x(temp), y, 8, teal),
            f'<rect x="{x(v) - 7}" y="{y - 7}" width="14" height="14" fill="{red}"/>',
            t(x(v) - 16, y + 6, f"{v:.3f}", 18, red, 700, "end"),
            t(x(temp) + 16, y + 6, str(temp), 18, teal, 700),
        ]
    a += [
        line(48, 468, 1032, 468),
        t(
            48,
            491,
            "Point estimates only. Post-synthesis structures, fixed parameters. See the report for uncertainty.",
            16,
            slate,
        ),
    ]
    save(a, "family")


def coverage():
    a = start(
        1080,
        540,
        "Coverage by predicted temperature band in the 865-row regression test set",
    )
    a += [
        t(48, 46, "02    /    INTERVAL COVERAGE", 17, teal, 700),
        t(48, 91, "How often does the measured value fall inside?", 34, ink, 700),
    ]
    x = lambda u: 98 + (u - 50) * 10.1
    y = lambda v: 437 - (v - 10) * 3.35
    for tick in [20, 40, 60, 80, 100]:
        a += [
            line(98, y(tick), 603, y(tick), light, 2),
            t(83, y(tick) + 6, str(tick) + "%", 17, slate, anchor="end"),
        ]
    for tick in [50, 60, 70, 80, 90, 100]:
        a += [
            line(x(tick), y(100), x(tick), 437, light),
            t(x(tick), 466, str(tick) + "%", 17, slate, anchor="middle"),
        ]
    a += [
        line(x(50), y(50), x(100), y(100), slate, 2, 'stroke-dasharray="6 5"'),
        t(98, 125, "Observed", 16, slate),
        t(335, 502, "Nominal central interval", 18, slate, anchor="middle"),
        t(675, 150, "AT NOMINAL 95%", 17, slate, 700),
    ]
    series = [
        ("prediction_at_most_10K", "Predicted ≤ 10 K", teal),
        ("all", "All held-out rows", ink),
        ("prediction_above_10K", "Predicted > 10 K", red),
    ]
    for j, (key, name, c) in enumerate(series):
        r = gp["report"][key]
        a0 = [
            (x(float(l)), y(n * 100 / r["n"])) for l, n in r["coverage_counts"].items()
        ]
        a += [
            '<polyline points="'
            + " ".join(f"{a:.2f},{b:.2f}" for a, b in a0)
            + f'" stroke="{c}" stroke-width="3.5" fill="none"/>'
        ] + [dot(a, b, 5.5, c) for a, b in a0]
        v = 200 + 98 * j
        n = r["coverage_counts"]["95"]
        a += [
            dot(682, v - 6, 6, c),
            t(700, v, name, 19, c, 700),
            t(700, v + 39, f"{100 * n / r['n']:.1f}%", 33, c, 700),
            t(827, v + 37, f"{n} / {r['n']}", 19, slate),
        ]
    a += [
        t(675, 481, "Dashed line = exact calibration.", 16, slate),
        t(675, 506, "Gaussian intervals include noise.", 16, slate),
    ]
    save(a, "coverage")


def cover():
    a = start(
        1200,
        428,
        "Lattice and Evidence. PtPb3Bi and its measured neighbors in the refined cell",
        ink,
    )
    palette = {
        "Pt": ("#e1fff6", "#58d1b3", "#138678"),
        "Pb": ("#ffffff", "#c6d9e3", "#55778e"),
        "Bi": ("#fff1d5", "#ffa171", "#b44a2d"),
    }
    for e, (hi, mid, lo) in palette.items():
        a += [
            f'<defs><radialGradient id="{e}" cx=".3" cy=".23" r=".79"><stop stop-color="{hi}"/><stop offset=".52" stop-color="{mid}"/><stop offset="1" stop-color="{lo}"/></radialGradient></defs>'
        ]
    for x in range(670, 1200, 38):
        for y in range(23, 423, 38):
            a += [dot(x, y, 1, "#365762")]
    a += [
        t(
            55,
            54,
            "CORNELL AI-MI     /     INDEPENDENT RESEARCH     /     01",
            17,
            "#9ddcca",
            700,
        ),
        t(51, 151, "Lattice & Evidence", 66, "#fefff5", 400, font="Georgia, serif"),
        t(55, 206, "From one transition to a family of superconductors", 25, "#c8dedc"),
        line(55, 251, 638, 251, "#45616c", 1.4),
    ]
    for i, (name, v, c) in enumerate(
        [
            ("PUBLISHED GP", "2.93 K", "#fdac83"),
            ("MEASURED", "2.98 K", "#78dfc1"),
            ("REPLAY", "2.934 K", "#fafaf5"),
        ]
    ):
        a += [
            t(55 + i * 204, 296, name, 16, "#bbcecf", 700),
            t(55 + i * 204, 346, v, 36, c, 700),
        ]
    a += [
        t(
            55,
            399,
            "PtPb₃Bi    /    P4₂/mnm    /    a = 11.4557 Å    /    c = 4.0836 Å",
            17,
            "#bbcecf",
        )
    ]
    pts = []
    for item in pt["neighbors"]:
        x, y, z = item["displacement_A"]
        u = math.cos(-2.27) * x + math.sin(-2.27) * y
        v = -math.sin(-2.27) * x + math.cos(-2.27) * y
        pts.append(
            (
                0.4 * v + 0.916 * z,
                933 + 58 * u,
                199 + 58 * (0.916 * v - 0.4 * z),
                item["element"],
            )
        )
    for depth, x, y, e in pts:
        a += [line(933, 199, x, y, "#6b959d", 7)]
    for dep, x, y, e in sorted(pts + [(0, 933, 199, "Pt")]):
        rad = 33 if x == 933 else 21 + dep * 1.1
        a += [dot(x, y, rad, "url(#" + e + ")")]
    for i, e in enumerate(palette):
        a += [
            dot(832 + 91 * i, 399, 7, palette[e][1]),
            t(847 + 91 * i, 405, e, 17, "#d5e9ea"),
        ]
    save(a, "cover")


if __name__ == "__main__":
    out.mkdir(parents=True, exist_ok=True)
    cover()
    family()
    coverage()
