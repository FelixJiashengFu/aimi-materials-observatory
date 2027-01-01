"""Build portable, bilingual reading pages from reviewed Markdown and local evidence."""

import json
import re
import subprocess
from functools import cache
from html import escape as e
from pathlib import Path

import glances
import interactive
from bibliography import build as bibliography
from figures import build as figures

root = Path(__file__).resolve().parents[1]
docs = root / "docs"
git = "https://github.com/FelixJiashengFu/aimi-materials-observatory"
web = "https://felixjiashengfu.github.io/aimi-materials-observatory/"
ev = root / "evidence"


def data(key):
    return json.loads((ev / f"{key}.json").read_text())


projects = {
    "sci-llm": (
        "sci-llm",
        "文献与证据",
        "Evidence extraction",
        "一个回答得了满分，原文支持它吗？",
        "Can a perfect score hide an unsupported claim?",
        "核对 31,761 条属性，逐一检验八个有意设计的答案。",
        "Audit 31,761 properties and test eight designed responses.",
    ),
    "graphlet-database": (
        "GraphletDatabase",
        "结构与距离",
        "Structure and distance",
        "两张直方图，怎样才算可比？",
        "When are two histograms comparable?",
        "在八个晶体输入上，重新排列通道，改变分箱，看哪些差异还在。",
        "Change resolution and align channels across eight crystal inputs.",
    ),
    "gp-tc": (
        "GP-Tc",
        "预测与实验",
        "Prediction and experiment",
        "2.93 K 的预测，能排对同族材料吗？",
        "Can a 2.93 K prediction rank a family?",
        "检验 865 个预测区间，再比较 Au、Pd 和 Rh 三个新成员。",
        "Test 865 intervals and compare the Au, Pd and Rh follow-ups.",
    ),
    "nequix": (
        "Nequix",
        "晶格动力学",
        "Lattice dynamics",
        "力算得准，声子就一定准吗？",
        "Do accurate forces imply accurate phonons?",
        "改变硅原子的位移，对照三套权重和两种求导方法。",
        "Displace one Si atom and compare three checkpoints and two derivatives.",
    ),
}
stems = list(projects)
pins = data("sources")
lib = data("library")
snapshot = max(ev.glob("updates-????-??-??.json"))
reviewed = data(snapshot.stem)
date = reviewed["checked_utc"][:10]
assert date == snapshot.stem[8:]


def tx(zh, en):
    return zh if lang == "zh" else en


def link(url, body, css=""):
    return f'<a class="{css}" href="{e(url, quote=True)}">{body}</a>'


def asset(name):
    return prefix + "assets/" + name


def picture(name, alt, css=""):
    """Light and dark versions of one figure, in the language of the page."""
    stem = name + tx("-zh", "")
    return (
        f'<picture><source media="(prefers-color-scheme: dark)" srcset="{asset(stem + "-dark.svg")}">'
        f'<img class="{css}" src="{asset(stem + ".svg")}" alt="{e(alt, quote=True)}" width="960" height="484"></picture>'
    )


@cache
def mathml():
    """Newer Pandoc releases spell the MathML switch differently. The page is the same."""
    text = subprocess.run(["pandoc", "--help"], text=True, capture_output=True, check=True).stdout
    return "--math-method=mathml" if "--math-method" in text else "--mathml"


def render_md(markdown):
    html = subprocess.run(
        [
            "pandoc",
            "-f",
            "markdown+pipe_tables+tex_math_dollars-implicit_figures-smart",
            "-t",
            "html5",
            "--wrap=none",
            mathml(),
            "--fail-if-warnings",
        ],
        input=markdown,
        text=True,
        capture_output=True,
        check=True,
    ).stdout
    return same_math(html)


def same_math(html):
    """Give equations one spelling, since Pandoc releases vary in order, nesting and attributes."""
    html = re.sub(
        r'<math display="(\w+)" xmlns="([^"]+)">', r'<math xmlns="\2" display="\1">', html
    )
    # These letters are already styled Unicode characters, so the attribute is redundant.
    html = re.sub(r'(<m[in]) mathvariant="(?:double-struck|script|bold)">', r"\1>", html)
    token = r"(<m[in][^>]*>[^<]*</m[in]>)"
    return re.sub(
        rf"<msub><msup>{token}(.*?)</msup>{token}</msub>", r"<msubsup>\1\3\2</msubsup>", html
    )


def tablewrap(s):
    return re.sub(
        r"<table[^>]*>(.*?)</table>",
        lambda m: (
            '<div class="tablebox" tabindex="0" role="region" aria-label="'
            + tx("数据表，可横向滚动", "Data table, scroll horizontally")
            + '"><table>'
            + re.sub("<colgroup>.*?</colgroup>", "", m[1], flags=re.DOTALL)
            + "</table></div>"
        ),
        s,
        flags=re.DOTALL,
    )


def details(k):
    return link(
        git + "/blob/main/evidence/" + k + ".json",
        tx("查看数据 ↗", "View data ↗"),
        "smallink",
    )


def icon():
    return '<svg aria-hidden="true" viewBox="0 0 40 40" width="36" height="36"><g fill="none" stroke="currentColor" stroke-width="1.6"><path d="M20 3 35 11v18l-15 8-15-8V11Z M5 11l30 18M5 29l30-18M20 3v34"/></g><g fill="currentColor"><circle cx="20" cy="3" r="3"/><circle cx="35" cy="29" r="3"/><circle cx="5" cy="29" r="3"/></g><circle cx="20" cy="20" r="5" fill="#db6842"/></svg>'


def shell(key, title, description, main, extras=None):
    file = key + ".html"
    alt = ("en/" if lang == "zh" else "../") + file
    public = web + tx("", "en/") + ("" if key == "index" else file)
    nav = [
        ("index", tx("首页", "Home")),
        ("overview", tx("总报告", "Study")),
        ("ordering", tx("实验室", "Lab")),
        ("index#projects", tx("四个项目", "Projects")),
        ("tracking", tx("跟进与文献", "Updates & sources")),
    ]
    links = ""
    for name, label in nav:
        active = (
            key == name
            or (key in projects and name.endswith("#projects"))
            or (key in interactive.LABS and name == "ordering")
        )
        path = (
            name.replace("#projects", "")
            + ".html"
            + ("#projects" if "#" in name else "")
        )
        links += (
            f'<a href="{path}"'
            + (' aria-current="page"' if active else "")
            + ">"
            + label
            + "</a>"
        )
    resources = ""
    if key in interactive.LABS:
        resources = f'<link rel="stylesheet" href="{asset("study.css")}"><script defer src="{asset("study.js")}"></script><script defer src="{asset(key + ".js")}"></script>'
    structured = json.dumps(
        extras or {}, ensure_ascii=False, separators=(",", ":")
    ).replace("</", "<\\/")
    doc = f'''<!doctype html>
<html lang="{tx("zh-Hans", "en")}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} | Lattice &amp; Evidence</title>
<meta name="description" content="{e(description)}">
<meta name="theme-color" content="#102c36">
<meta property="og:type" content="{"website" if key == "index" else "article"}"><meta property="og:site_name" content="Lattice &amp; Evidence">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{public}"><meta property="og:locale" content="{tx("zh_CN", "en_US")}">
<meta property="og:image" content="{web}assets/social.png"><meta property="og:image:width" content="1280"><meta property="og:image:height" content="640">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{public}"><link rel="icon" href="{asset("mark.svg")}" type="image/svg+xml">
<script>try{{const t=localStorage.getItem("theme");if(t==="light"||t==="dark")document.documentElement.dataset.theme=t}}catch{{}}</script>
<link rel="stylesheet" href="{asset("site.css")}"><link rel="alternate" hreflang="{tx("en", "zh-Hans")}" href="{alt}">
<script id="evidence" type="application/json">{structured}</script>
<script defer src="{asset("site.js")}"></script>{resources}
</head><body data-page="{key}"><a href="#content" class="skip">{tx("跳到正文", "Skip to content")}</a>
<header><div class="wrap top"><a class="brand" href="index.html">{icon()}<span>{tx("晶格与证据", "Lattice &amp; Evidence")}</span></a>
<nav aria-label="{tx("主要导航", "Main")}">{links}</nav>
<div class="tools"><button type="button" class="theme enhanced" aria-pressed="false" aria-label="{tx("深色模式", "Dark mode")}" title="{tx("切换深浅色", "Switch color scheme")}"><svg aria-hidden="true" viewBox="0 0 20 20" width="18" height="18"><circle cx="10" cy="10" r="7.2" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M10 2.8a7.2 7.2 0 0 1 0 14.4Z" fill="currentColor"/></svg></button><a class="language" lang="{tx("en", "zh")}" href="{alt}">{tx("English", "中文")}</a><a class="repo" href="{git}" target="_blank" rel="noopener noreferrer" aria-label="GitHub Star · {tx("在 GitHub 上给项目点星", "Star this project on GitHub")}" title="{tx("在 GitHub 上给项目点星", "Star this project on GitHub")}"><span aria-hidden="true">★</span> GitHub<span class="star-label"> Star</span></a></div></div></header>
<main id="content">{main}</main>
<footer><div class="wrap footer"><div><b>Lattice &amp; Evidence</b><p>{tx("独立研究，非 Cornell 官方出版物。", "Independent research. Unaffiliated with Cornell.")}</p></div>
<div>{link("tracking.html", tx("资料与版本", "Sources & versions"))}{link(git + "/tree/main/experiments", tx("复算手册 ↗", "Reproduce ↗"))}<a href="#content">{tx("回到顶部 ↑", "Back to top ↑")}</a></div>
<small>Jiasheng Fu · {date}</small></div></footer></body></html>'''
    (out / file).write_text(doc + "\n")


def option(v, t):
    return f'<option value="{e(str(v))}">{e(str(t))}</option>'


def lab(k):
    if k == "sci-llm":
        inputs = {"cases": data("scoring")["synthetic_csv_no_sources"]}
        form = f"""<label>{tx("合成案例", "Synthetic case")}<select id="case">{"".join(option(c["id"], c["id"] + "   /   " + c["answer"] + "   " + str(c["values_K"]) + " K") for c in inputs["cases"])}</select></label>"""
        name = tx("一个满分答案，证据在哪里？", "What does a perfect score leave out?")
        note = tx(
            "八次真实评分，测试输入均无来源。这不是语言模型排行榜。",
            "Eight executions of the scorer on synthetic replies without sources. These are not model rankings.",
        )
        evname = "scoring"
    if k == "graphlet-database":
        d = data("graphlets")
        inputs = {
            "resolution": d["resolution"],
            "names": d["channels"],
            "fields": d["selected"],
            "indices": d["gp_indices"],
        }
        name = tx("下标会选中什么？", "Which channel does an index select?")
        note = tx(
            "分箱实验以 Si（5.43 Å）为参照。W₁ 表示二阶键长分布的距离。",
            "The bin test uses Si at 5.43 Å. W₁ measures the distance between pair-length distributions.",
        )
        form = f"""<label>{tx("回归下标", "GP index")}<select id="channel">{"".join(option(i, x) for i, x in enumerate(d["gp_indices"]))}</select></label>
<label>{tx("比较晶体", "Compare crystal")}<select id="crystal">{"".join(option(c, c.replace("_", " ")) for c in ["Si_5.65", "Si_5.45", "Ge", "NaCl", "MgO", "Si_shift", "Si_2x", "Si"])}</select></label>
<label>{tx("箱数", "Bins")}<select id="bins">{"".join(option(n, n) for n in [20, 10, 40])}</select></label>"""
        evname = "graphlets"
    if k == "gp-tc":
        d = data("gp")
        inputs = {
            "report": d["report"],
            "calibration": d["exploratory"],
            "thresholds": data("classification")["thresholds"],
        }
        name = tx(
            "预测区间覆盖了多少个测量值？",
            "How many observations did the interval cover?",
        )
        note = tx(
            "前两项控制回归留出集。分类和校准分别读取独立的结果表。",
            "The first two controls select regression rows. Classification and calibration use separate result tables.",
        )
        labels = {
            "all": tx("全部", "All"),
            "prediction_above_10K": tx("预测 > 10 K", "Predicted > 10 K"),
            "prediction_at_most_10K": tx("预测 ≤ 10 K", "Predicted ≤ 10 K"),
            "seen": tx("已见元素集合", "Seen element sets"),
            "unseen": tx("未见元素集合", "Unseen element sets"),
        }
        form = f"""<label>{tx("回归样本", "Regression sample")}<select id="slice">{"".join(option(x, v) for x, v in labels.items())}</select></label>
<label>{tx("名义覆盖", "Nominal coverage")}<select id="nominal">{"".join(option(n, str(n) + "%") for n in [95, 50, 68, 80, 90, 99])}</select></label>
<label>{tx("分类阈值", "Class cutoff")}<select id="cut">{"".join(option(n, f"{n:.2f}") for n in [0.5, 0.25, 0.4, 0.6, 0.7, 0.75, 0.8, 0.9])}</select></label>"""
        form += (
            "<label>"
            + tx("校准试验", "Calibration")
            + '<select id="cal">'
            + "".join(
                option(x, v)
                for x, v in {
                    "gaussian": tx("原高斯区间", "Gaussian"),
                    "constant": tx("统一半宽", "Common radius"),
                    "scaled": tx("标准差缩放", "SD-scaled"),
                    "by_band": tx("10 K 分段", "10 K bands"),
                }.items()
            )
            + "</select></label>"
        )
        evname = "gp"
    if k == "nequix":
        inputs = {
            "models": data("nequix")["models"],
            "parent": data("nequix-parent")["models"],
            "pt": data("forces"),
        }
        name = tx(
            "移动一个 Si 原子，测量力的变化", "Displace one Si atom and compare forces"
        )
        note = tx(
            "两原子硅原胞，固定晶胞。每个选项都来自一次 CPU 计算。",
            "Two-atom primitive silicon cell at fixed lattice vectors. Each setting was evaluated on CPU.",
        )
        form = f"""<label>{tx("权重", "Checkpoint")}<select id="model">{"".join(option(n, n.replace("nequix-", "")) for n in inputs["models"])}</select></label><label>{tx("步长 h / Å", "Step h / Å")}<select id="step">{"".join(option(n, f"{n:.3f}") for n in [0.005, 0.001, 0.002, 0.01, 0.02, 0.04])}</select></label>"""
        evname = "nequix"
    return (
        f'''<section class="lab enhanced" aria-label="{tx("交互计算", "Interactive check")}"><div class="labtop"><h2>{name}</h2>{details(evname)}</div><p>{note}</p><div class="controls">{form}</div><div id="numbers" aria-live="polite"></div></section>''',
        inputs,
    )


def home():
    title = tx("一条预测，一个超导家族", "One prediction, a family of superconductors")
    desc = tx(
        "从 PtPb₃Bi 的 2.98 K 转变出发，比较同族材料的实测与预测。交换 PdPb₂Bi₂ 的铅、铋位点，看看排布怎样改变模型判断。",
        "Start with the 2.98 K transition in PtPb₃Bi. Compare predictions across the family and swap Pb and Bi sites in PdPb₂Bi₂ to see what the models can resolve.",
    )
    hero = f'''<section class="hero"><div class="wrap hero-grid"><div class="lead">
    <h1>{tx("一条预测，<br>一个超导家族", "One prediction,<br>a family of<br>superconductors")}</h1><p>{desc}</p>
    <div class="hero-links">{link("ordering.html", tx("动手交换原子　→", "Swap atoms　→"), "cta")}{link("overview.html", tx("阅读研究总报告", "Read the study"), "ghost")}{link("#projects", tx("四个项目 ↓", "Projects ↓"), "ghost")}</div>
    <p class="independent">{tx("独立研究，跟踪 Cornell AI‑MI 的四个公开项目，与原作者无隶属关系。", "An independent study of four public Cornell AI‑MI projects. Unaffiliated with the original authors.")}</p>
    </div>
    <figure id="crystal-view"><div class="viewer"><div class="viewer-label"><b>PtPb₃Bi</b><span>P4₂/mnm　·　136</span></div>
    <canvas width="1000" height="760" id="shell" tabindex="0" role="img" aria-label="{tx("首个铂原子 3.10 埃以内的九个周期近邻。拖动或用方向键旋转。", "Nine periodic neighbors within 3.10 angstrom of the first platinum. Drag or use arrow keys to rotate.")}"></canvas>
    <div class="viewtools enhanced"><button id="pb2" aria-pressed="false">Pb2 × 2</button><button id="atoms-reset">{tx("复位", "Reset")}</button><button id="rotate">{tx("旋转", "Rotate")}</button></div></div>
    <figcaption><div class="legend"><span>Pt</span><span>Pb</span><span>Bi</span></div><span id="contact" aria-live="polite">{tx("拖动旋转 · 3.10 Å 内的近邻", "Drag to rotate · 3.10 Å shell")}</span></figcaption>
    <noscript>{link(git + "/blob/main/evidence/ptpb3bi.json", tx("查看坐标与距离", "View coordinates"))}</noscript></figure></div></section>'''
    stats = [
        ("2.93", tx("论文预测", "Published prediction"), "predicted"),
        ("2.98", tx("样品实测", "Measured transition"), "measured"),
        ("2.934", tx("公开权重回算", "Reconstruction"), "predicted"),
    ]
    stats = "".join(
        f'<div><span class="{kind}">{s}</span><strong>{num} <small>K</small></strong></div>'
        for num, s, kind in stats
    )
    rows = ""
    for key, p in projects.items():
        rows += f'''<a class="project-row" href="{key}.html"><div class="subject"><h3>{p[0]}</h3><span>{tx(p[1], p[2])}</span></div><div class="question"><b>{tx(p[3], p[4])}</b><p>{tx(p[5], p[6])}</p></div>{glances.project(key, tx)}<span class="arrow" aria-hidden="true">→</span></a>'''
    main = (
        hero
        + f'''<div class="readings"><div class="wrap stats">{stats}<p>{tx("同一个材料，三个不同来源。<br>查看", "Three numbers, three sources. See ")}{link("gp-tc.html#s06", tx("结构与计算依据 ↗", "the reconstruction ↗"))}</p></div></div>
    <section class="wrap new-studies"><div class="section-title"><h2>{tx("本期实验", "New experiments")}</h2><span>{tx("第二期", "Issue 02")} · {date}</span></div>
      <div class="experiments-list">
        <a href="ordering.html">{glances.ordering(tx)}
        <h3>{tx("同一化学式，12,870 种排法", "One formula, 12,870 arrangements")}</h3>
        <p>{tx("交换 Pb 和 Bi，查看预测、能量与对称性。图中 A 和 B 有八个位点不同，模型输入却完全一样。", "Swap Pb and Bi and compare energies. A and B differ at eight sites, yet the models receive identical inputs.")}</p></a>
        <a href="benchmark.html">{glances.ranking()}
        <h3>{tx("一次正确的排序，19.13% 的概率", "A correct ranking with 19.13% probability")}</h3>
        <p>{tx("按均值，Au 略高于 Pd。比较六种可能的顺序，再检查 865 条测试记录的误差和区间。", "Au leads Pd by a hair. Inspect all six orders, then compare errors and intervals on 865 test rows.")}</p></a>
      </div>
    </section>
    <section id="projects" class="wrap directory"><div class="section-title"><h2>{tx("四个研究项目", "Four research projects")}</h2></div>{rows}</section>
    <section class="feature"><div class="wrap feature-grid"><div><h2>{tx("一次命中之后，<br>谁的转变温度最高？", "After one hit, which sample ranks first?")}</h2>
    <p>{tx("实测 Au 最高，四通道回归器却把 Rh 排在第一。三个预测都靠近常数均值，模型还分不开同族成员。", "Au is highest in the lab, yet the four-channel regressor puts Rh first. All three predictions sit near the constant mean, so the model barely separates the family.")}</p>
    {link("gp-tc.html#s07", tx("查看同族实验 →", "Explore the family →"), "smallink")}</div>{picture("family", tx("实测按 Au、Pd、Rh 递减，模型次序不同。", "Experiment ranks Au above Pd above Rh. The model differs."))}</div></section>
    <div class="wrap closing"><h2>{tx("下一步从哪里查起？", "What changed upstream?")}</h2><p>{tx("提交、出版物和待验证的问题分开记录。最近核查于 2026 年 12 月 31 日。", "Check code revisions, primary sources and open questions. Last reviewed 31 December 2026.")}</p>{link("tracking.html", tx("查看跟进记录 →", "Open the tracker →"), "textbutton")}</div>'''
    )
    shell("index", title, desc, main, data("ptpb3bi"))


def article(key):
    overall = key == "overview"
    study = key in interactive.LABS
    file = ("README" + tx("", ".en") + ".md") if overall else f"reports/{lang}/{key}.md"
    md = (root / file).read_text()
    title = md.splitlines()[0][2:]
    if not overall:
        title = re.split(r"｜| \| ", title, maxsplit=1)[-1]
    # The overview opens with the issue line, whatever links and images precede it.
    paragraphs = md.split("\n\n")
    lead = tx("**第二期", "**Issue 02")
    start = next(i for i, p in enumerate(paragraphs) if p.startswith(lead)) if overall else 2
    intro = paragraphs[start].removeprefix("> ")
    if overall:
        source = md[md.index('<a id="discovery"') :]
        source = re.sub(r'<a id="([^"]+)"></a>\n', r"", source)
    else:
        source = md[md.index("## 01 ") :]
    toc = []

    def heading(m):
        n, s = m.groups()
        toc.append((n, s))
        return "## " + n + " " + s + " {#s" + n + "}"

    source = re.sub(r"^## (\d\d) (.+)$", heading, source, flags=re.MULTILINE)

    def rewrite(m):
        path = m[1]
        if path.startswith(web):
            x = path[len(web) :].removeprefix("en/")
            return "](" + (("index.html" + x) if x.startswith("#") else x) + ")"
        if path.startswith(("http", "#")):
            return m[0]
        path = path.removeprefix("../../")
        if path.startswith("docs/assets/"):
            return "](" + prefix + path[5:] + ")"
        if path.endswith(".md") and Path(path).stem in [*projects, *interactive.LABS]:
            return "](" + Path(path).stem + ".html)"
        if path.endswith("/"):
            return "](" + git + "/tree/main/" + path + ")"
        return "](" + git + "/blob/main/" + path + ")"

    source = re.sub(r"\]\(([^)]+)\)", rewrite, source)
    source = re.sub(
        r'((?:src|srcset)=")(?:\.\./\.\./)?docs/assets/', lambda m: m[1] + prefix + "assets/", source
    )
    source = re.sub(r"(?<=\d) (K|Å|eV)(?![A-Za-z])", r" \1", source)
    intro = re.sub(r"(?<=\d) (K|Å|eV)(?![A-Za-z])", r" \1", intro)
    body = tablewrap(render_md(source))
    body = re.sub(
        r'(<math [^>]*display="block".*?</math>)',
        lambda m: (
            '<span class="equation" tabindex="0" role="region" aria-label="'
            + tx("公式，可横向滚动", "Equation, scroll horizontally")
            + '">'
            + m[1]
            + "</span>"
        ),
        body,
        flags=re.DOTALL,
    )
    body = re.sub(
        r'(<h2 id="(s\d\d)">.*?)</h2>',
        lambda m: (
            f'{m[1]} <a class="anchor" href="#{m[2]}" aria-label="'
            + tx("本节链接", "Link to this section")
            + '">#</a></h2>'
        ),
        body,
        flags=re.DOTALL,
    )
    contents = "".join(
        link("#s" + n, "<i>" + n + "</i> " + e(s.split("｜")[0] if overall else s))
        for n, s in toc
    )
    head, label = "", f"<h1>{e(title)}</h1>"
    if overall:
        tag = tx("研究总报告", "Full study")
        finding = next(p for p in paragraphs if p.startswith(tx("**本期发现", "**This issue")))
        extra = (
            '<img class="wide-figure" src="'
            + asset(tx("cover-zh.svg", "cover.svg"))
            + '" alt="PtPb₃Bi · 2.93 / 2.98 / 2.934 K">'
            + render_md(finding)
        )
        inputs = {}
    elif study:
        tag = tx("方法与结果", "Methods and results")
        label, extra = "", ""
        head = interactive.banner(key, title, tx)
        if key == "benchmark":
            head += interactive.benchmark(tx)
            inputs = data("benchmark")
        else:
            head += interactive.ordering(tx)
            energy = data("pd-energy")
            for rows in energy["relaxations"].values():
                for row in rows:
                    row.pop("fractional")
            inputs = {
                "cell": data("pd-cell"),
                "gp": data("pd-predictions"),
                "summary": data("pd-summary"),
                "energy": energy,
            }
    else:
        tag = projects[key][0]
        extra, inputs = lab(key)
    order = ["overview", *stems, *interactive.LABS, "tracking"]
    nk = order[order.index(key) + 1]
    nextname = projects[nk][0] if nk in projects else tx("研究跟进", "Tracking")
    if nk == "ordering":
        nextname = tx("原子排布", "Site ordering")
    if nk == "benchmark":
        nextname = tx("模型对照", "Model comparison")
    main = (
        head
        + f'''<div class="wrap article-grid" id="report"><aside><div class="stick"><div class="eyebrow">{tx("本页目录", "On this page")}</div><nav aria-label="{tx("目录", "Contents")}">{contents}</nav>{link(git + "/blob/main/" + file, tx("阅读 Markdown ↗", "View Markdown ↗"), "smallink")}</div></aside>
    <article><div class="article-top"><div class="tag">{tag}</div><span>{date}</span></div>{label}<div class="summary">{render_md(intro)}</div>
    <details class="mobiletoc"><summary>{tx("展开目录", "Contents")}</summary>{contents}</details>
    {extra}<div class="prose">{body}</div>
    <div class="next">{link("index.html#projects", tx("← 四个项目", "← Projects"))}{link(nk + ".html", tx("下一篇　", "Next　") + nextname + " →")}</div></article></div>'''
    )
    shell(key, title, re.sub(r"[\[\]*]", "", intro)[:155], main, inputs)


def tracker():
    headline = tx("研究跟进与文献", "Updates and sources")
    rows = "".join(
        f'''<tr><td>{link("https://github.com/" + p["repo"], e(p["repo"]))}</td><td>{p["branch"]}</td><td>{link("https://github.com/" + p["repo"] + "/tree/" + p["sha"], p["sha"][:9])}</td><td data-repo="{e(p["repo"])}">{tx("未查询", "Unchecked")}</td></tr>'''
        for p in pins.values()
    )
    refs = "".join(
        f'<li data-ref><a href="{e(u)}"><b>{e(name)}</b><span>{e(a)}　/　{e(v)}</span></a></li>'
        for (a, name, u, v) in lib.values()
    )
    q = tx(
        "检索题名、期刊、作者、DOI 或 arXiv 编号",
        "Search by title, journal, author, DOI or arXiv ID",
    )
    checks = reviewed["checks"]
    same = sum(r["status"] == "same" for r in checks)
    status = tx(
        f"快照中 {len(checks)} 项有 {same} 项匹配。此按钮只按需查询代码版本。",
        f"{same} of {len(checks)} snapshot checks matched. The button checks code on request.",
    )
    group = tx("项目版本", "Repository versions")
    main = f"""<section class="wrap tracker"><div class="tag">{tx("核查于", "Checked")} {date}</div><h1>{headline}</h1>
    <p class="intro">{tx("下表左侧是报告采用的版本。点击查询会从 GitHub 读取当前默认分支和提交。只有人工核实后，变化才会写进研究报告。", "The report uses the pinned versions below. Check GitHub for current default branches and commits. Changes enter the reports after review.")}</p>
    <div class="labtop"><h2>{group}</h2><button id="refresh" class="enhanced textbutton">{tx("检查上游更新", "Check upstream")}</button></div>
    <p id="status" role="status">{status}</p>
    {tablewrap(f"<table><thead><tr><th>GitHub</th><th>{tx("分支", "Branch")}</th><th>{tx("已审阅", "Reviewed")}</th><th>{tx("当前", "Current")}</th></tr></thead><tbody>{rows}</tbody></table>")}
    <p>{link(git + "/blob/main/TRACKING.md", tx("跟进日志 ↗", "Dated log ↗"))}　{link(git + "/blob/main/scripts/check_updates.py", tx("检查数据集与论文修订 ↗", "Check datasets and preprints ↗"))}　{details(snapshot.stem)}</p>
    <h2>{tx("跟进 02　排列原子与排列材料", "Follow-up 02. Ranking and site order")}</h2>
    <p>{tx("两套 GP 给同族成员排出了不同顺序。对 Pd 的 12,870 种排布，单独替换直方图或对称性，再用三套 Nequix 权重核对能量与力。", "Two GPs rank the family differently. Inspect 12,870 Pd arrangements, vary the two input blocks and compare three Nequix checkpoints.")}</p>
    <p>{link("ordering.html", tx("原子排布 →", "Site ordering →"))}　{link("benchmark.html", tx("模型对照 →", "Model comparison →"))}</p>
    <h2>{tx("跟进 01　多晶样品的三个温度", "Follow-up 01. Three temperatures in one polycrystalline study")}</h2>
    <p>{tx("电阻、磁化与比热给出的三个中心值相差 0.12 K。比较模型时，先固定判据。", "Resistivity, magnetization and heat capacity give central estimates spanning 0.12 K. Predefine the criterion before evaluating the model.")} {link("overview.html#s01", tx("对照原始数据 →", "See the comparison →"))}</p>
    <h2>{tx("下一轮的三个问题", "Three open questions")}</h2>
    <ol class="questions"><li>{tx("先按原型和日期冻结外部样本，10 K 分段还能维持覆盖率吗？", "Will temperature-band coverage persist on a prototype and time holdout?")}</li><li>{tx("能否从衍射数据检验 Pd 样品的局域占位，并核实 SrNiO₂ 晶相与 Pt–Pb2 重数？", "Can diffraction resolve Pd site order, the SrNiO₂ phase and the Pt–Pb2 multiplicity?")}</li><li>{tx("同一设置的 DFT 力和声子能否支持势模型给出的排序？", "Do matched DFT forces and phonons support the potential models?")}</li></ol>
    <div class="labtop" id="sources"><h2>{tx("文献与资料", "Sources")}</h2><span id="refcount" role="status">{len(lib)} / {len(lib)}</span></div>
    <label class="enhanced search">{q}<input type="search" id="query" placeholder="PtPb₃Bi, PFT, Graphlet…"></label><ul class="refs">{refs}</ul></section>"""
    shell(
        "tracking",
        headline,
        tx("代码版本、原文与跟进问题", "Revisions, references and open questions."),
        main,
        pins,
    )


if __name__ == "__main__":
    (docs / "assets").mkdir(parents=True, exist_ok=True)
    (docs / ".nojekyll").touch()
    (docs / "assets" / "mark.svg").write_text(
        icon()
        .replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ')
        .replace("currentColor", "#00846f")
    )
    figures()
    bibliography()
    for lang in ("zh", "en"):
        prefix = "" if lang == "zh" else "../"
        out = docs if lang == "zh" else docs / "en"
        out.mkdir(exist_ok=True)
        home()
        for page in ["overview", *stems, *interactive.LABS]:
            article(page)
        tracker()
    print("Built", len(list(docs.rglob("*.html"))), "pages.")
