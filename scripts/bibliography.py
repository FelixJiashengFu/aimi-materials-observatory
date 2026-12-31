"""Render a human-readable source index from the web library."""

import json
from pathlib import Path

base = Path(__file__).resolve().parents[1]


def build():
    lib = json.loads((base / "evidence/library.json").read_text())
    pins = json.loads((base / "evidence/sources.json").read_text())
    date = max((base / "evidence").glob("updates-????-??-??.json")).stem[8:]
    refs = [
        "# 文献、数据、代码 / References, data and code",
        "",
        "[中文总览](README.md) · [English](README.en.md) · [在线检索 / Search](https://felixjiashengfu.github.io/aimi-materials-observatory/tracking.html)",
        "",
        f"{date}　｜　正式论文、补充表和代码快照分开列出。正文链接指向支持相应主张的原文或代码行。",
        "",
        "Journal articles, supplements and code snapshots are listed separately. Follow inline links for the supporting section or implementation.",
        "",
        "## 代码 / Source snapshots",
        "",
        "| Repository | Branch | Commit | Date at origin |",
        "|---|---|---|---|",
    ]
    for p in pins.values():
        url = "https://github.com/" + p["repo"]
        refs.append(
            f"| [{p['repo']}]({url}) | `{p['branch']}` | [`{p['sha'][:12]}`]({url}/tree/{p['sha']}) | {p['date'][:10]} |"
        )
    refs += ["", "## 原始文献与独立对照 / Primary and comparative sources", ""]
    for a, t, u, v in lib.values():
        refs += ["- **" + a + "**  [" + t + "](" + u + "). " + v + "."]
    refs += [
        "",
        "审稿回复用于追溯研究顺序。实测数值引用原始文章，坐标注明表号。外部预印本按方法线索引用。",
        "",
        "Peer review documents chronology. Measurements come from the original studies and coordinates from the indicated tables. External preprints are leads for further work.",
        "",
    ]
    (base / "REFERENCES.md").write_text("\n".join(refs))


if __name__ == "__main__":
    build()
