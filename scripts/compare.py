"""Compare a fresh run to the committed numerical archive, with tolerances for array backends."""

import argparse
import json
import math
from pathlib import Path

gold = Path(__file__).resolve().parents[1] / "evidence"

fail = []


def check(a, b, path, tol):
    if isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys():
        for key in a:
            check(a[key], b[key], path + "/" + key, tol)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for j, (x, y) in enumerate(zip(a, b)):
            check(x, y, path + "/" + str(j), tol)
    elif isinstance(a, float) and isinstance(b, (float, int)):
        if not math.isclose(a, b, abs_tol=tol, rel_tol=tol):
            fail.append(path)
    elif a != b:
        fail.append(path)


baseline = [
    "zenodo",
    "scoring",
    "graphlets",
    "ptpb3bi",
    "gp",
    "classification",
    "nequix",
    "nequix-parent",
    "forces",
]
studies = ["benchmark", "pd-cell", "pd-energy", "pd-predictions", "pd-summary"]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("current", type=Path)
parser.add_argument(
    "--only",
    nargs="+",
    choices=baseline + studies,
    help="Restrict to the named JSON outputs.",
)
args = parser.parse_args()
current = args.current
suite = (
    baseline + studies
    if any((current / f"{k}.json").exists() for k in studies)
    else baseline
)
for key in args.only or suite:
    name = key + ".json"
    check(
        json.loads((gold / name).read_text()),
        json.loads((current / name).read_text()),
        key,
        1e-3 if key in ["nequix", "nequix-parent", "forces", "pd-energy"] else 1e-6,
    )
print("Changed fields:", len(fail), *fail[:30])
raise SystemExit(bool(fail))
