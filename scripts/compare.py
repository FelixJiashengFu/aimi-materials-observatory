"""Compare a fresh run to the committed numerical archive, with tolerances for array backends."""

import json
import math
import sys
from pathlib import Path

gold = Path(__file__).resolve().parents[1] / "evidence"
current = Path(sys.argv[1])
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


for key in [
    "zenodo",
    "scoring",
    "graphlets",
    "ptpb3bi",
    "gp",
    "classification",
    "nequix",
    "nequix-parent",
    "forces",
]:
    name = key + ".json"
    check(
        json.loads((gold / name).read_text()),
        json.loads((current / name).read_text()),
        key,
        1e-3 if key in ["nequix", "nequix-parent", "forces"] else 1e-6,
    )
print("Changed fields:", len(fail), *fail[:30])
sys.exit(bool(fail))
