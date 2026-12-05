"""Check the observed four-name relations at the native CLI and compare the enrolled source with two real laws."""
from functools import lru_cache
import gzip
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import sys

from pysat.solvers import Glucose4

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EVIDENCE = ROOT / "artifacts" / HERE.name / (HERE.name + "-E001_fresh_growth")
WORDS = tuple(map("".join, product("01", repeat=4)))


def read(p):
    data = p.read_bytes()
    return json.loads(gzip.decompress(data) if p.suffix == ".gz" else data)


def allowed(laws, names):
    clauses = [[sign * (v + 1) for v in k] for k in laws for sign in (1, -1)]
    with Glucose4(bootstrap_with=clauses) as solver:
        return [w for w in WORDS if solver.solve(assumptions=[
            (v + 1) if letter == "1" else -(v + 1) for v, letter in zip(names, w, strict=True)])]


@lru_cache(maxsize=None)
def native(names, missing, contact):
    cnf = "; ".join(" ".join(("-" if b == "1" else "") + f"v{v}" for v, b in zip(names, w, strict=True))
                    for w in missing)
    loops = [f"v{x}" for x in names if x != contact]
    result = subprocess.run([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf, "--loops", *loops,
                             "--contact", f"v{contact}", "--erasure", "forgetting", "--json"],
                            capture_output=True, text=True, check=True, cwd=ROOT,
                            env={**os.environ, "PYTHONPATH": str(ROOT / "tools")})
    return json.loads(result.stdout)


def main():
    rows = []
    for group in range(8):
        start = read(EVIDENCE / "donors" / f"group-{group}.json")["base"]
        history = read(EVIDENCE / "later" / f"group-{group}.json")["births"]
        summary = read(EVIDENCE / "summary" / f"group-{group}.json")
        source = summary["source"]
        q = tuple(source["quartet"])
        a = allowed(start + history[:source["source_birth"]], q)
        missing = tuple(w for w in WORDS if w not in a)
        assert len(a) == 14 and list(missing) == source["old_excluded"]
        small = allowed([source["source_knot"], source["starting_knot"]], q)
        rows.append({"role": "source", "group": group, "names": q, "contact": q[-1], "missing": missing,
                     "native": native(q, missing, q[-1]), "M_and_D_alone": small,
                     "source_matches_M_and_D_alone": small == a})
        for item in summary["uses"]:
            use = item["use"]
            axes = tuple(use["axes"])
            birth = use["birth"]
            before = allowed(start + history[:birth - 1], axes)
            after = allowed(start + history[:birth], axes)
            excluded = tuple(w for w in WORDS if w not in after)
            assert before == list(WORDS) and list(excluded) == [use["word"], use["complement"]]
            rows.append({"role": "later", "group": group, "birth": birth, "names": axes,
                         "contact": use["holder"], "paid": item["paid"], "missing": excluded,
                         "native": native(axes, excluded, use["holder"])})
    for row in rows:
        check = row["native"]
        native_order = [int(v[1:]) for v in check["variables"]]
        ordered = {("".join(w[native_order.index(v)] for v in row["names"])) for w in check["allowed"]}
        assert check["is_knot"] and ordered == set(WORDS) - set(row["missing"]), check
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
