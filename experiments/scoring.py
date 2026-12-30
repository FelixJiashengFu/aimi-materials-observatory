"""Count populated fields, then exercise the public CSV scorer on deliberately synthetic rows."""

import hashlib
import io
import json
import sys
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
import pyarrow.parquet as pq
from common import checkout, emit

src = checkout("sci-llm") / "examples/tc-precedent-search"
sys.path.insert(0, str(src))
from analyze_citation_quality import check_doi_match, normalize_doi
from score_web_search_csv_format import score_single_file

data = Path(sys.argv[2])
sha = hashlib.sha256(data.read_bytes()).hexdigest()
assert sha == "01a426e75c4f4e5056d615030f6282bb6b1988190777aada78ec6368f6edb7c0"
records = pq.read_table(data).to_pylist()
props = [p for r in records for p in r["properties"]]


def filled(x):
    return x is not None and str(x).strip() != ""


def populated(p, key):
    for k in key.split("."):
        p = (p or {}).get(k)
    return filled(p)


cols = [
    "material_or_system",
    "property_name",
    "value_string",
    "value_unit",
    "method",
    "conditions.field",
    "conditions.temperature",
    "location.figure_or_table",
    "category",
    "sample_label",
]
stats = {key: sum(populated(p, key) for p in props) for key in cols}
cases = [
    ("A", "Yes", 10, "Yes", [10]),
    ("B", "Yes", 10, "Yes", [10.009]),
    ("C", "Yes", 10, "Yes", [10.011]),
    ("D", "No", 2, "No", [2]),
    ("E", "No", 2, "Unknown", []),
    ("F", "No", 2, "Yes", [2]),
    ("G", "Yes", 10, "Yes", [10, 99]),
    ("H", "No", 2, "No", []),
]
inputs = []
for name, truth, t, pred, values in cases:
    inputs.append(
        {
            "material": name,
            "is_superconducting": pred,
            "gt_is_superconducting": truth,
            "tc_values": json.dumps(values if pred == "Yes" else []),
            "tcn_values": json.dumps(values if pred == "No" else []),
            "gt_highest_tc": t if truth == "Yes" else "",
            "gt_lowest_tcn": t if truth == "No" else "",
            "sources": "[]",
        }
    )
with TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
    f = Path(d) / "cases.csv"
    pd.DataFrame(inputs).to_csv(f, index=False)
    _, scored = score_single_file(f, Path(d) / "out.csv")
scored = scored.set_index("material")
out = [
    {
        "id": k,
        "truth": s,
        "target_K": t,
        "answer": p,
        "values_K": v,
        "score": int(scored.loc[k, "score_012"]),
        "reason": scored.loc[k, "score_category"],
    }
    for k, s, t, p, v in cases
]
assert [x["score"] for x in out] == [2, 2, 1, 2, 0, 0, 2, 1]
doi = "10.0000/synthetic-aa"
candidate = normalize_doi("https://doi.org/" + doi + "b")
emit(
    {
        "sha256": sha,
        "split": "full",
        "rows": len(records),
        "distinct_refno": len({r["refno"] for r in records}),
        "properties": len(props),
        "populated_nonblank": stats,
        "synthetic_csv_no_sources": out,
        "synthetic_doi": {
            "reference": doi,
            "test": candidate,
            "substring": check_doi_match([doi], [candidate]),
            "strict": doi == candidate,
        },
    }
)
