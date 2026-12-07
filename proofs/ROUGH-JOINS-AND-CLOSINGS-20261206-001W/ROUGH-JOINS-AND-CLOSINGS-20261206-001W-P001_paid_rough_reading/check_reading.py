"""Check K1–K3 on the projections of the actual paid parent and top histories."""

import argparse
import hashlib
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REFEREE = ROOT / "research/ROUGH-JOINS-AND-CLOSINGS-20261206-001/referee"
sys.path.insert(0, str(REFEREE))
from native_paid import DEFAULT, bind, signed


def classify(names, present):
    words = ["".join(bits) for bits in product("01", repeat=len(names))]
    assert len(words) == len(present)
    missing = [word for word, allowed in zip(words, present, strict=True) if not allowed]
    clauses = [
        " ".join(("~" if bit == "1" else "") + name for name, bit in zip(names, word, strict=True))
        for word in missing
    ]
    # The tautology also spells out the completely open before-birth relation.
    cnf = "; ".join(clauses) if clauses else f"{names[0]} ~{names[0]}"
    args = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf, "--loops",
            *names[:-1], "--contact", names[-1], "--erasure", "forgetting", "--json"]
    report = json.loads(subprocess.check_output(args, env={**os.environ, "PYTHONPATH": str(ROOT / "tools")}))
    allowed = {w for w, accepted in zip(words, present, strict=True) if accepted}
    assert set(report.pop("allowed")) == allowed
    assert report["is_knot"] == bool(missing)
    return {**report, "allowed_count": len(allowed), "missing": missing,
            "truth_table_sha256": hashlib.sha256(bytes(present)).hexdigest()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    options = parser.parse_args()
    _, lower, jobs = bind(DEFAULT)
    results = {}
    for label, tape, axes, *_ in jobs[:1] if options.pilot else jobs:
        names = [f"d{v}" for v in axes]
        written = lower + signed.laws(tape)
        results[label] = {phase: classify(names, signed.project(stage, axes))
                          for phase, stage in (("before", written[:-1]), ("after", written))}
        assert not results[label]["before"]["missing"]
        assert len(results[label]["after"]["missing"]) == 2
        assert results[label]["after"]["minimum_width"] == len(axes)
    if options.pilot:
        print({k: v["after"]["minimum_width"] for k, v in results.items()})
    else:
        (HERE / "knot_checks.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
