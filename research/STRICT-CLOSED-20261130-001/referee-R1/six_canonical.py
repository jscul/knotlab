"""Check the six distinct strict readings in the closed all-three-place census."""

import argparse
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations
import json
from pathlib import Path
import resource
from time import perf_counter

from knotlab.cli import main as knotlab


HERE = Path(__file__).resolve().parent
OUTPUT_NAMES = "ABC"


def cnf(knots, blocks):
    clauses = []
    for knot in knots:
        clauses.extend(" ".join(f"{sign}d{name}" for name in knot) for sign in ("", "~"))
    for name, block in zip(OUTPUT_NAMES, blocks, strict=True):
        for x, y in combinations(block, 2):
            clauses.extend((f"~d{x} ~d{y} {name}", f"d{x} d{y} ~{name}"))
    return "; ".join(clauses)


def check(knots, blocks):
    columns = {}
    allowed = cnf(knots, blocks)
    for contact in OUTPUT_NAMES:
        stream = StringIO()
        args = ["check", "--cnf", allowed, "--loops", *(name for name in OUTPUT_NAMES if name != contact),
                "--contact", contact, "--witnesses", *(f"d{i}" for i in range(9)), "--json"]
        with redirect_stdout(stream):
            code = knotlab(args)
        result = json.loads(stream.getvalue())
        assert code == 0 and result["is_knot"]
        columns[contact] = {key: result[key] for key in ("binding", "loss_on_erasure", "coexistence", "is_knot")}
    return {"knots": knots, "blocks": blocks, "checks by contact": columns}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    started = perf_counter()
    counted = json.loads((HERE / "six_counts.json").read_text())
    candidates = [(row["knots"], partition["blocks"]) for row in counted["S2 closed six-knot classes"]
                  for partition in row["strict partition rows"] if partition["bound"]]
    assert len(candidates) == 6
    if args.pilot:
        candidates = candidates[:1]
    rows = [check(knots, blocks) for knots, blocks in candidates]
    output = {"pilot": args.pilot, "readings checked": len(rows), "rows": rows,
              "wall seconds": round(perf_counter() - started, 5),
              "maximum RSS KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    path = HERE / ("six_canonical_pilot.json" if args.pilot else "six_canonical.json")
    path.write_text(json.dumps(output, indent=2) + "\n")
    print(f'{path}  {output["wall seconds"]} seconds, {output["maximum RSS KiB"]} KiB')


if __name__ == "__main__":
    main()
