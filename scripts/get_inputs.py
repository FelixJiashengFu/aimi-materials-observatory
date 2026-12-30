"""Fetch checked-out sources, public experimental metadata and the Graphlet-MP listing."""

import hashlib
import json
import subprocess
import urllib.request
from pathlib import Path

base = Path(__file__).resolve().parents[1]
local = base / "local"
local.mkdir(exist_ok=True)
for name, info in json.loads((base / "evidence/sources.json").read_text()).items():
    dest = local / name
    if not dest.exists():
        subprocess.run(["git", "init", "-q", str(dest)], check=True)
        subprocess.run(
            [
                "git",
                "-C",
                str(dest),
                "remote",
                "add",
                "upstream",
                "https://github.com/" + info["repo"] + ".git",
            ],
            check=True,
        )
    rev = subprocess.run(
        ["git", "-C", str(dest), "rev-parse", "--verify", "HEAD"],
        text=True,
        capture_output=True,
        check=False,
    )
    if rev.returncode == 0 and rev.stdout.strip() != info["sha"]:
        raise SystemExit("Preserving existing checkout at " + str(dest))
    if rev.returncode:
        subprocess.run(
            ["git", "-C", str(dest), "fetch", "--depth=1", "upstream", info["sha"]],
            check=True,
        )
        subprocess.run(
            ["git", "-C", str(dest), "checkout", "--detach", info["sha"]], check=True
        )
    print(name, info["sha"][:12])

files = [
    (
        "manifest.tsv",
        "https://zenodo.org/records/20532978/files/MANIFEST.tsv?download=1",
        "647e1ff949194f3a369267f18fe9360bd493dad3f9850452eeb52b13d6e017cd",
    ),
    (
        "supercon.parquet",
        "https://huggingface.co/datasets/kilian-group/supercon-extraction/resolve/b5e3e12d2354540dfc88d859c2cf105afcfb53f7/data/full-00000-of-00001.parquet",
        "01a426e75c4f4e5056d615030f6282bb6b1988190777aada78ec6368f6edb7c0",
    ),
]
for name, url, checksum in files:
    p = local / name
    if p.exists():
        data = p.read_bytes()
    else:
        with urllib.request.urlopen(url, timeout=120) as r:
            data = r.read()
    if hashlib.sha256(data).hexdigest() != checksum:
        raise ValueError("Digest mismatch for " + name)
    if not p.exists():
        with p.open("xb") as f:
            f.write(data)
    print(name, checksum)
