"""Read only the published directory listing. Do not unpack the 3 GB archive."""

import hashlib
import re
import sys
from collections import Counter
from pathlib import Path

from common import emit

m = Path(sys.argv[1])
assert hashlib.md5(m.read_bytes()).hexdigest() == "60241cc1201cfc25e3eb118fdf2ce46f"
ids = {"graphlet": set(), "histogram": set()}
counts = Counter()
sizes = Counter()
support = []
with m.open() as f:
    for line in f:
        name, n, checksum = line.rstrip().split("\t")
        assert re.fullmatch("[a-f0-9]{64}", checksum) and int(n) > 0
        match = re.fullmatch(
            r"Graphlet_Database/(Graphlets|Graphlet_Histograms)/(mp-\d+)_graphlet(_histogram)?\.json",
            name,
        )
        if not match:
            support.append(name)
            continue
        directory, mp, has_hist = match.groups()
        key = "histogram" if has_hist else "graphlet"
        assert (directory == "Graphlets") == (key == "graphlet")
        ids[key].add(mp)
        counts[key] += 1
        sizes[key] += int(n)
emit(
    {
        "doi": "10.5281/zenodo.20532978",
        "manifest_sha256": hashlib.sha256(m.read_bytes()).hexdigest(),
        "counts": dict(counts),
        "unique": {k: len(s) for k, s in ids.items()},
        "uncompressed_bytes": dict(sizes),
        "matched": len(ids["graphlet"] & ids["histogram"]),
        "unpaired": len(ids["graphlet"] ^ ids["histogram"]),
        "support": support,
    }
)
