"""Build an offline folder whose project-source links open local files. Never copy local/."""

import argparse
import re
import shutil
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
REPOSITORY = "https://github.com/FelixJiashengFu/aimi-materials-observatory/"
OWN_LINK = re.compile(
    r'href="' + re.escape(REPOSITORY) + r'(?:blob|tree)/main/([^"]+)"'
)


def export(dest):
    dest = dest.resolve()
    if dest == DOCS or dest.is_relative_to(DOCS):
        raise ValueError("Choose a destination outside docs.")
    dest.mkdir(parents=True, exist_ok=False)
    sources = dest / "source"
    for folder, extensions in {
        "": {".md", ".cff"},
        "experiments": {".md", ".py", ".txt"},
        "reports": {".md"},
        "scripts": {".py"},
        "evidence": {".md", ".json"},
        "site": {".md", ".cjs", ".typ"},
    }.items():
        source = ROOT / folder
        paths = source.rglob("*") if folder == "reports" else source.iterdir()
        for p in paths:
            if (
                not p.is_file()
                or p.is_symlink()
                or p.suffix not in extensions
                or p.name.startswith(".")
            ):
                continue
            if not folder and p.name not in (
                "README.md",
                "README.en.md",
                "REFERENCES.md",
                "TRACKING.md",
                "CITATION.cff",
            ):
                continue
            new = sources / p.relative_to(ROOT)
            new.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, new)

    def local(match):
        path = unquote(match[1])
        if path.startswith("docs/"):
            return 'href="' + prefix + path[5:] + '"'
        target = (sources / path).resolve()
        if target.is_dir():
            target /= "README.md"
        if not target.is_relative_to(sources) or not target.is_file():
            raise FileNotFoundError(target)
        return f'href="{prefix}source/{target.relative_to(sources).as_posix()}"'

    (dest / ".nojekyll").touch()
    count = 0
    for p in DOCS.rglob("*"):
        if not p.is_file() or p.is_symlink() or p.name.startswith("."):
            continue
        rel = p.relative_to(DOCS)
        out = dest / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        if p.suffix == ".html":
            prefix = "../" * (len(rel.parts) - 1)
            html, total = OWN_LINK.subn(local, p.read_text())
            out.write_text(html)
            count += total
        elif p.suffix in {".css", ".js", ".svg", ".png"}:
            shutil.copyfile(p, out)
    print(f"Prepared {count} local source links in {dest}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destination", type=Path)
    export(cli.parse_args().destination)
