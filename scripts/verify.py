"""Offline integrity checks for the scientific snapshot, links, bilingual structure and assets."""

import json
import math
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

base = Path(__file__).resolve().parents[1]
docs = base / "docs"
gh = "https://github.com/FelixJiashengFu/aimi-materials-observatory/"
web = "https://felixjiashengfu.github.io/aimi-materials-observatory/"


def read(n):
    return json.loads((base / "evidence" / f"{n}.json").read_text())


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.urls = []
        self.ids = set()
        self.math = 0
        self.titles = 0
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "h1":
            self.titles += 1
        if tag == "math":
            self.math += 1
        if "id" in attrs:
            key = attrs["id"]
            assert key not in self.ids, key
            self.ids.add(key)
        for a in ("href", "src"):
            if a in attrs:
                self.urls.append(attrs[a])


def check_evidence():
    scoring = read("scoring")
    assert [x["score"] for x in scoring["synthetic_csv_no_sources"]] == [
        2,
        2,
        1,
        2,
        0,
        0,
        2,
        1,
    ]
    assert (scoring["distinct_refno"], scoring["properties"]) == (1329, 31761)
    assert read("zenodo")["matched"] == 149082 and read("zenodo")["unpaired"] == 0
    g = read("graphlets")
    assert g["shape"] == [8, 79, 20, 2] and len(g["extra"]) == 12
    assert [g["channels"][i] for i in g["local_indices"]] == g["selected"]
    assert g["kernel_max_abs"] < 1e-8 and g["cdf_max_abs"] < 1e-8
    assert all(g["by_crystal"][k]["changed_vs_Si"] == 0 for k in ["Si_2x", "Si_shift"])
    p = read("ptpb3bi")
    assert (
        len(p["sites"]) == 20
        and len(p["neighbors"]) == 9
        and abs(p["volume_A3"] - 535.90) < 0.01
    )
    assert sum(abs(x["d_A"] - 2.94884) < 0.0001 for x in p["neighbors"]) == 2
    d = read("gp")
    r = d["report"]
    assert r["all"]["n"] == 865 and r["all"]["coverage_counts"]["95"] == 621
    assert r["prediction_above_10K"]["coverage_counts"]["95"] == 174
    assert abs(d["pt"][3]["mean_K"] - 2.933893) < 0.0001
    assert abs(d["family"]["span_K"] - 0.105597) < 0.0001
    assert d["upstream_check"]["max_mean_K"] < 1e-6
    c = read("classification")
    assert c["upstream_check"]["max_probability_delta"] < 1e-6
    assert (
        sum(
            a["score"] > 0.75 for a in c["pt"] if a["element"].startswith("Pd_ordered_")
        )
        == 7
    )
    for row in c["thresholds"]:
        assert sum(row[a] for a in ["tp", "tn", "fp", "fn"]) == c["test"]
    n = read("nequix")["models"]
    for k, v in n.items():
        other = read("nequix-parent")["models"][k]
        assert v["weights_sha256"] == other["weights_sha256"]
        assert abs(v["ad_eV_A2"] - other["ad_eV_A2"]) < 1e-4
        assert read("forces")[k]["net_force_eV_A"] < 1e-4
        for s in v["steps"]:
            assert math.isclose((s["Fminus"] - s["Fplus"]) / (2 * s["h_A"]), s["fd"])
    plate = read("criteria")["records"][1:]
    assert len(plate) == 3
    assert math.isclose(max(r["K"] for r in plate) - min(r["K"] for r in plate), 0.12)
    assert len(read("sources")) == 5 and len(read("library")) == 27


def check_site():
    pages = {p: Page(p) for p in docs.rglob("*.html")}
    assert len(pages) == 14
    checks = 0

    def visit(file, url):
        nonlocal checks
        url = unquote(url)
        if url.startswith(web):
            url = url[len(web) :]
            file = docs / "index.html"
        elif url.startswith((gh + "blob/main/", gh + "tree/main/")):
            url = url.split("/main/", 1)[1]
            file = base / "README.md"
        u = urlparse(url)
        if u.scheme:
            assert u.scheme == "https", url
            return
        target = (file.parent / u.path).resolve() if u.path else file
        if target.is_dir() and target.is_relative_to(docs):
            target = target / "index.html"
        assert target.is_relative_to(base) and target.exists(), (file, target)
        if u.fragment:
            if target.suffix == ".html":
                assert u.fragment in pages[target].ids, (file, url)
            elif target.suffix == ".md":
                assert 'id="' + u.fragment + '"' in target.read_text(), (file, url)
        checks += 1

    for f, doc in pages.items():
        assert doc.titles == 1, f
        for href in doc.urls:
            visit(f, href)
    files = list((base / "reports" / "zh").glob("*.md"))
    assert len(files) == 4
    for f in files + [base / "README.md"]:
        en = base / "README.en.md" if f.parent == base else base / "reports/en" / f.name
        zh = f.read_text()
        eng = en.read_text()
        for pattern in [
            r"^## (\d\d) ",
            r"\$\$(.*?)\$\$",
            r"\]\((https://(?:doi.org|arxiv.org|static-content.springer.com|github.com/ai-materials-institute|github.com/atomicarchitects)/[^)]+)\)",
        ]:
            assert sorted(re.findall(pattern, zh, re.MULTILINE | re.DOTALL)) == sorted(
                re.findall(pattern, eng, re.MULTILINE | re.DOTALL)
            ), (f, pattern)
        name = "overview" if f.parent == base else f.stem
        for sub in ["", "en"]:
            page = pages[docs / sub / f"{name}.html"]
            assert page.math == zh.count("$$") // 2
            assert all(
                ("s" + n) in page.ids
                for n in re.findall(r"^## (\d\d) ", zh, re.MULTILINE)
            )
    for f in [
        base / "README.md",
        base / "README.en.md",
        base / "TRACKING.md",
        base / "REFERENCES.md",
        base / "site/README.md",
        base / "experiments/README.md",
        *list((base / "reports").glob("*/*.md")),
    ]:
        for url in re.findall(r"\]\(([^)]+)\)", f.read_text()):
            visit(f, url)
    print(
        f"{len(pages)} pages, {checks} local links and targets, {sum(p.math for p in pages.values())} equations."
    )


if __name__ == "__main__":
    check_evidence()
    check_site()
    print("Scientific snapshot and language parity checks passed.")
