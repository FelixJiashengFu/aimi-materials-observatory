"""On-demand read-only comparison. Exit 1 for changes, 2 for an incomplete check."""

import argparse
import concurrent.futures
import datetime
import json
import re
import sys
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parents[1]
pins = json.loads((root / "evidence/sources.json").read_text())
api = "https://api.github.com/"


def read(url, as_json=True):
    request = urllib.request.Request(
        url, headers={"User-Agent": "Lattice-Evidence/1.0 (public research snapshot)"}
    )
    with urllib.request.urlopen(request, timeout=25) as response:
        data = response.read()
    return json.loads(data) if as_json else data.decode("utf8")


def repo_info(repo):
    r = read(api + "repos/" + repo)
    commit = read(api + "repos/" + repo + "/commits/" + r["default_branch"])
    return r["default_branch"] + " " + commit["sha"]


def org():
    rows = read(api + "orgs/ai-materials-institute/repos?per_page=100")
    return ",".join(sorted(r["name"] for r in rows if not r["private"]))


def arxiv(arx):
    html = read("https://arxiv.org/abs/" + arx, False)
    versions = re.findall(re.escape(arx) + r"v(\d+)", html)
    if not versions:
        raise ValueError("Cannot determine version")
    return "v" + str(max(map(int, versions)))


def snapshot():
    for row in pins.values():
        yield (
            row["repo"],
            row["branch"] + " " + row["sha"],
            lambda r=row: repo_info(r["repo"]),
        )
    yield (
        "AI-MI public repositories",
        ",".join(sorted(k for k in pins if k != "nequix-parent")),
        org,
    )
    yield (
        "Graphlet-MP latest Zenodo",
        "20532978",
        lambda: str(
            read("https://zenodo.org/api/records/20532978/versions/latest")["id"]
        ),
    )
    yield (
        "SuperCon extraction main",
        "b5e3e12d2354540dfc88d859c2cf105afcfb53f7",
        lambda: read(
            "https://huggingface.co/api/datasets/kilian-group/supercon-extraction"
        )["sha"],
    )
    library = json.loads((root / "evidence/library.json").read_text())
    for _, _, url, _ in library.values():
        if not url.startswith("https://arxiv.org/abs/"):
            continue
        version = re.fullmatch(
            r"https://arxiv.org/abs/([0-9]{4}\.[0-9]{4,5})v([0-9]+)", url
        )
        if not version:
            raise ValueError(f"Pin an arXiv version before tracking {url}")
        arx, v = version.groups()
        yield "arXiv " + arx, "v" + str(v), lambda x=arx: arxiv(x)


def run(job):
    key, old, fn = job
    try:
        current = fn()
        return {
            "source": key,
            "status": "same" if current == old else "review",
            "baseline": old,
            "current": current,
        }
    except (ValueError, KeyError, OSError, TypeError, IndexError) as e:
        return {"source": key, "status": "unknown", "baseline": old, "detail": str(e)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(run, snapshot()))
    date = datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds")
    if args.json:
        print(json.dumps({"checked_utc": date, "checks": rows}, indent=2))
    else:
        print(date)
        for row in rows:
            print(
                row["status"].upper(),
                row["source"],
                row.get("current", row.get("detail")),
            )
            if row["status"] == "review":
                print("   previously", row["baseline"])
    return max({"same": 0, "review": 1, "unknown": 2}[r["status"]] for r in rows)


if __name__ == "__main__":
    sys.exit(main())
