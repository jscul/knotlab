"""Read the descendants under rule B of the twelve recorded height-two parts."""

import argparse
import json
from pathlib import Path
from time import perf_counter

from construction import build, combine, s2
from part_extensions import extensions
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "HELD-TIE-20261203-001/referee-R1/parts_counts.json"


def carried_parts():
    source = json.loads(SOURCE.read_text())
    copies = [tuple(t) for t in source["copy bit order (group names at height one)"]]
    upper = s2()
    joins = [t for t in upper if (t[0] // 3) != (t[1] - 9) // 3]
    family = source["all joining placements with a nonempty proper union of the six copies"]
    for row in family["unrestricted directed parts"]:
        bases = {c for i, c in enumerate(copies) if row["copy mask"] & (1 << i)}
        parents = {t for t in upper if tuple(x // 3 for x in t) in bases}
        parents.update(t for i, t in enumerate(joins) if row["joining mask"] & (1 << i))
        assert len(parents) == row["knots"]
        yield row, {combine(t, w, 2, 2) for t in parents for w in upper}


def test_part(knots, row, part):
    rest = sorted(knots - part)
    start = perf_counter()
    restricted, steps, ones = extensions(sorted(part), rest)
    if restricted:
        ones = set(ones)
        distinguished = {x for t in part for x in t}
        assert ones <= distinguished
        assert all(len({x in ones for x in t}) == 2 for t in part)
        # Verify the saved complete local state against the full stage.
        clauses = []
        for t in knots:
            clauses.extend([[x + 1 for x in t], [-x - 1 for x in t]])
        with Solver(name="m22", bootstrap_with=clauses) as solver:
            assert not solver.solve(assumptions=[x + 1 if x in ones else -x - 1 for x in distinguished])
    return {"upper copy mask": row["copy mask"], "upper joining mask": row["joining mask"],
            "upper knots": row["knots"], "descendants": len(part), "restricted": restricted,
            "part distinctions at one": sorted(ones) if restricted else None,
            "trials": steps, "seconds": round(perf_counter() - start, 6)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    all_parts = list(carried_parts())
    knots = set(build("B4")[0])
    pilots = [test_part(knots, *next((r, p) for r, p in all_parts if r["knots"] == n)) for n in (16, 18, 20)]
    estimate = sum(sum(row["knots"] == r["upper knots"] for row, _ in all_parts) * r["seconds"] for r in pilots)
    if args.pilot:
        print([(p["upper knots"], p["restricted"], p["seconds"]) for p in pilots], estimate)
    else:
        results = [test_part(knots, r, p) for r, p in all_parts]
        out = {"source": str(SOURCE.relative_to(HERE.parents[2])), "pilot": pilots,
               "estimated total seconds": estimate, "rows": results}
        (HERE / "carried_counts.json").write_text(json.dumps(out, indent=2) + "\n")
        print([(p["upper knots"], p["restricted"]) for p in results])
