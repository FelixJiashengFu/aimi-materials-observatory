"""Small inline charts for the home page. They read the evidence and follow the page theme."""

from figures import data, n


def svg(w, h, body):
    return f'<svg aria-hidden="true" viewBox="0 0 {w} {h}">{"".join(body)}</svg>'


def rect(x, y, w, h, css):
    return f'<rect class="{css}" x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"/>'


def words(x, y, s, css="", anchor="start"):
    return f'<text class="{css}" x="{n(x)}" y="{n(y)}" text-anchor="{anchor}">{s}</text>'


def ordering(tx):
    """Matched arrangements. Sites that hold the same element in both are dimmed."""
    cell = data("pd-cell")
    pair = data("pd-summary")["largest_mp1_contrast_same_gp_inputs"]
    a, b = pair["masks"]
    size, body = 168, []
    for left, mask, name in ((8, a, "A"), (304, b, "B")):
        body += [rect(left, 12, size, size, "cell")]
        for i, (x, y, _) in enumerate(cell["fractional"]):
            symbol = "Pd" if i >= 16 else ("Bi" if mask >> i & 1 else "Pb")
            same = i >= 16 or not (a ^ b) >> i & 1
            body += [
                f'<circle class="{symbol}{" same" if same else ""}" cx="{n(left + x * size)}" cy="{n(12 + (1 - y) * size)}" r="9.5"/>'
            ]
        body += [words(left + size / 2, 206, name, "strong", "middle")]
    body += [
        words(240, 66, "GP21", "", "middle"),
        words(240, 90, f"{pair['predictions']['gp21']:.4f} K", "strong", "middle"),
        words(240, 126, tx("能量差", "Energy gap"), "", "middle"),
        words(240, 150, f"{pair['delta_meV_atom'][0]:.1f} " + tx("meV/原子", "meV/atom"), "strong", "middle"),
    ]
    assert (a ^ b).bit_count() == 8
    return svg(480, 218, body)


def ranking():
    contrast = data("benchmark")["checkpoints"]["gp21"]["contrasts"]["observation"]
    left, scale = 142, 1230
    body = []
    for i, (order, p) in enumerate(contrast["order_probabilities"].items()):
        y = 14 + 31 * i
        seen = order == "Au>Pd>Rh"
        css = "strong" if seen else ""
        body += [
            words(0, y + 15, order.replace(">", " &gt; "), css),
            rect(left, y, scale * p, 19, "measured" if seen else "bar"),
            words(480, y + 15, f"{100 * p:.2f}%", css, "end"),
        ]
    x = n(left + scale / 6)
    body += [f'<path class="mark" d="M{x} 6V198"/>', words(left + scale / 6, 213, "1/6", "", "middle")]
    return svg(480, 218, body)


def project(key, tx):
    """One chart and the sentence it supports."""
    body = []
    if key == "sci-llm":
        scores = [row["score"] for row in data("scoring")["synthetic_csv_no_sources"]]
        for i, score in enumerate(scores):
            body += [rect(20 * i + 2, 34 - 20 * k, 16, 16, "bar" if k < score else "empty") for k in (0, 1)]
        full = scores.count(2)
        text = tx(
            f"{len(scores)} 个没有来源的答案，{full} 个得满分",
            f"{len(scores)} uncited answers, {full} with full marks",
        )
    elif key == "graphlet-database":
        changed = sorted(
            row["changed"] for name, row in data("graphlets")["resolution"]["20"].items() if name != "Si"
        )
        for i, value in enumerate(changed):
            body += [rect(23 * i, 52 - value * 0.64, 19, max(value * 0.64, 1.5), "bar")]
        text = tx(
            f"七种结构对照硅，{changed[0]} 到 {changed[-1]} 个通道改变",
            f"Seven structures against Si, {changed[0]} to {changed[-1]} channels change",
        )
    elif key == "gp-tc":
        report = data("gp")["report"]
        for i, name in enumerate(("prediction_at_most_10K", "all", "prediction_above_10K")):
            share = report[name]["coverage_counts"]["95"] / report[name]["n"]
            body += [
                rect(0, 5 + 17 * i, 160, 11, "track"),
                rect(0, 5 + 17 * i, 160 * share, 11, "predicted" if i == 2 else "bar"),
            ]
        body += ['<path class="mark" d="M152 1V54"/>']
        r = report["prediction_above_10K"]
        text = tx(
            f"预测超过 10 K 时，95% 区间只覆盖 {r['coverage_counts']['95'] / r['n']:.1%}",
            f"Nominal 95% intervals cover {r['coverage_counts']['95'] / r['n']:.1%} above 10 K",
        )
    else:
        models = data("nequix")["models"]
        for i, model in enumerate(models.values()):
            ends = [(0, 0)] + [(s["h_A"], s["Fminus"]) for s in model["steps"]]
            path = "L".join(f"{n(4 + h * 3800)} {n(52 - f * 92)}" for h, f in ends)
            body += [f'<path class="trace{" first" if not i else ""}" d="M{path}"/>']
        low, high = (pick(m["ad_eV_A2"] for m in models.values()) for pick in (min, max))
        text = tx(
            f"三套权重，硅的曲率从 {low:.2f} 到 {high:.2f} eV/Å²",
            f"Three checkpoints, Si curvature {low:.2f} to {high:.2f} eV/Å²",
        )
    return f'<figure class="glance">{svg(160, 56, body)}<figcaption>{text}</figcaption></figure>'
