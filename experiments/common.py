import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PINS = json.loads((ROOT / "evidence/sources.json").read_text())


def checkout(key):
    path = (Path(sys.argv[1]) / key).resolve()
    head = subprocess.check_output(
        ["git", "-C", str(path), "rev-parse", "HEAD"], text=True
    ).strip()
    if head != PINS[key]["sha"]:
        raise RuntimeError(f"{key} expected {PINS[key]['sha']}, found {head}")
    subprocess.run(["git", "-C", str(path), "diff", "--quiet", "HEAD"], check=True)
    return path


def emit(data):
    print(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False))
