"""Offline integrity checks for the scientific snapshot, links, bilingual structure and assets."""

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

from validate_studies import verify_benchmark, verify_ordering, verify_sources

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
        for a in ("href", "src", "srcset"):
            if a in attrs:
                self.urls.append(attrs[a])
        if attrs.get("property") == "og:image":
            self.urls.append(attrs["content"])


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
    assert len(read("sources")) == 5 and len(read("library")) >= 31
    assert len({r[2] for r in read("library").values()}) == len(read("library"))
    verify_benchmark()
    verify_ordering()
    verify_sources()


def check_site():
    pages = {p: Page(p) for p in docs.rglob("*.html")}
    names = {
        "index",
        "overview",
        "tracking",
        "gp-tc",
        "nequix",
        "graphlet-database",
        "sci-llm",
        "benchmark",
        "ordering",
    }
    assert set(pages) == {
        docs / lang / (name + ".html") for name in names for lang in ["", "en"]
    }
    for name in ("benchmark", "ordering"):
        embedded = []
        for sub in ("", "en"):
            content = (docs / sub / f"{name}.html").read_text()
            payload = re.search(
                r'<script id="evidence" type="application/json">(.*?)</script>',
                content,
                re.DOTALL,
            )
            embedded.append(json.loads(payload[1]))
        assert embedded[0] == embedded[1]
        if name == "benchmark":
            assert embedded[0] == read("benchmark")
        else:
            for key, stem in [
                ("summary", "pd-summary"),
                ("cell", "pd-cell"),
                ("gp", "pd-predictions"),
            ]:
                assert embedded[0][key] == read(stem)
            assert embedded[0]["energy"]["rows"] == read("pd-energy")["rows"]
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
    assert {f.stem for f in files} == names - {"index", "overview", "tracking"}
    assert {f.name for f in files} == {
        f.name for f in (base / "reports/en").glob("*.md")
    }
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
        if f.stem in {"benchmark", "ordering"}:

            def numbers(markdown):
                return [
                    re.findall(r"[−+]?\d+(?:,\d{3})*(?:\.\d+)?%?", row)
                    for row in markdown.splitlines()
                    if row.startswith("|")
                ]

            assert numbers(zh) == numbers(eng), (f, "table numbers")
        name = "overview" if f.parent == base else f.stem
        for sub in ["", "en"]:
            page = pages[docs / sub / f"{name}.html"]
            assert page.math == zh.count("$$") // 2, (name, sub, page.math, "MathML")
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
        base / "evidence/README.md",
        *list((base / "reports").glob("*/*.md")),
    ]:
        text = f.read_text()
        for url in re.findall(r"\]\(([^)]+)\)", text) + re.findall(r'(?:href|src|srcset)="([^"]+)"', text):
            visit(f, url)
    print(
        f"{len(pages)} pages, {checks} local links and targets, {sum(p.math for p in pages.values())} equations."
    )


def rebuild():
    """Rebuild without copying generated HTML, illustrations, or any local input trees."""
    with tempfile.TemporaryDirectory() as tmp:
        test = Path(tmp)
        for folder in ["scripts", "reports", "evidence"]:
            shutil.copytree(
                base / folder,
                test / folder,
                ignore=shutil.ignore_patterns("__pycache__", "._*"),
            )
        for source in base.glob("README*.md"):
            shutil.copy2(source, test / source.name)
        assets = test / "docs/assets"
        assets.mkdir(parents=True)
        for source in (docs / "assets").iterdir():
            if source.suffix in [".css", ".js", ".png"] and not source.name.startswith("."):
                shutil.copy2(source, assets / source.name)
        subprocess.run([sys.executable, "scripts/build_site.py"], cwd=test, check=True)

        def tree(root):
            return {
                p.relative_to(root): p.read_bytes()
                for p in root.rglob("*")
                if p.is_file() and not p.name.startswith("._") and p.name != ".DS_Store"
            }

        expected, actual = tree(docs), tree(test / "docs")
        changed = sorted(
            k
            for k in expected.keys() | actual.keys()
            if expected.get(k) != actual.get(k)
        )
        if (base / "REFERENCES.md").read_bytes() != (
            test / "REFERENCES.md"
        ).read_bytes():
            changed.append(Path("REFERENCES.md"))
        assert not changed, f"Stale generated files: {changed}"
        print(
            "Clean rebuild matches the published tree and bibliography byte for byte."
        )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so that validation assertions execute.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--rebuild",
        action="store_true",
        help="Also compare a clean build using Pandoc.",
    )
    args = parser.parse_args()
    check_evidence()
    check_site()
    if args.rebuild:
        rebuild()
    print("Scientific snapshot and language parity checks passed.")
