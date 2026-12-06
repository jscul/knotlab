"""Check the just-written ternary relation with all other physical names forgotten."""
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]


def check(rows, row):
    names = set("".join(rows))
    clauses = []
    for knot in rows:
        clauses.extend([" ".join(knot), " ".join("~" + name for name in knot)])
    process = subprocess.run([sys.executable, "-B", "-m", "knotlab", "check",
                              "--cnf", "; ".join(clauses), "--loops", *row[:2],
                              "--contact", row[2], "--witnesses", *sorted(names - set(row)), "--json"],
                             cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "tools")},
                             check=True, capture_output=True, text=True)
    out = json.loads(process.stdout)
    assert out["is_knot"] and len(out["allowed"]) == 6 and out["loss_on_erasure"]
    return {"written": row, "stage": len(rows), "allowed": out["allowed"], "is_knot": out["is_knot"]}


if __name__ == "__main__":
    histories = [("ABC", "ACD", "ABF", "BFG", "BCE", "BEH", "BGH"),
                 ("ABC", "BCE", "ABF", "AFG", "ACD", "ADH", "AGH")]
    print(json.dumps([[check(rows[:i + 1], row) for i, row in enumerate(rows)]
                      for rows in histories], indent=2))
