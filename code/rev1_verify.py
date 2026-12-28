"""Compare the summary files of a fresh run (results/rev1) with the reference run (results/rev1_reference).
Numbers must agree to a relative tolerance of 1e-6; text and lists of labels must be identical."""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NEW, REF = ROOT / "results" / "rev1", ROOT / "results" / "rev1_reference"


def leaves(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from leaves(v, f"{path}/{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, o


bad = total = 0
for f in sorted(REF.glob("*.json")):
    a, b = dict(leaves(json.load(open(f)))), dict(leaves(json.load(open(NEW / f.name))))
    for k in sorted(set(a) | set(b)):
        total += 1
        x, y = a.get(k), b.get(k)
        same = (isinstance(x, (int, float)) and isinstance(y, (int, float)) and not isinstance(x, bool)
                and ((math.isnan(x) and math.isnan(y)) or math.isclose(x, y, rel_tol=1e-6, abs_tol=1e-9))) or x == y
        if not same:
            bad += 1
            if bad <= 25:
                print(f"DIFFERS {f.name}{k}: reference {x!r}, this run {y!r}")
print(f"{total - bad} of {total} values agree with the reference run" + ("" if bad == 0 else f"; {bad} differ"))
sys.exit(0 if bad == 0 else 1)
