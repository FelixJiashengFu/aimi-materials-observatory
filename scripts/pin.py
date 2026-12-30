"""Record the public source snapshots. Review upstream changes before updating the pinned set."""

import json
import subprocess
import sys
from pathlib import Path

base = Path(sys.argv[1])
sources = {}
for key in ("sci-llm", "GraphletDatabase", "GP-Tc", "nequix", "nequix-parent"):
    path = base / key

    def git(*args, path=path):
        return subprocess.check_output(
            ["git", "-C", str(path), *args], text=True
        ).strip()

    slug = (
        "atomicarchitects/nequix"
        if key == "nequix-parent"
        else "ai-materials-institute/" + key
    )
    if (
        git("remote", "get-url", "upstream").removesuffix(".git")
        != "https://github.com/" + slug
    ):
        raise SystemExit("Unexpected source for " + key)
    if git("status", "--porcelain", "--untracked-files=no"):
        raise SystemExit("Modified upstream files in " + key)
    sources[key] = {
        "repo": slug,
        "branch": git("branch", "--show-current"),
        "sha": git("rev-parse", "HEAD"),
        "date": git("log", "-1", "--format=%cI"),
    }
print(json.dumps(sources, indent=2))
