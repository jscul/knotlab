"""Check the saved spare knot for each placement and labelling with a fresh, unguarded formula."""

import argparse
import json
from itertools import combinations
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver

from construction import build, s2


HERE = Path(__file__).resolve().parent


def majority_constraints():
    level = list(range(1, 82))
    clauses = []
    next_var = 82
    while len(level) > 3:
        parents = []
        for pos in range(0, len(level), 3):
            for x, y in combinations(level[pos:pos + 3], 2):
                clauses.extend([[-x, -y, next_var], [x, y, -next_var]])
            parents.append(next_var)
            next_var += 1
        level = parents
    return clauses + [[-x] for x in level]


def verify(groups, sample):
    plain = build("sub3")[0]
    base = majority_constraints()
    start = perf_counter()
    count = 0
    for group in groups:
        root = tuple(group["placement"])
        fixed = [t for t in plain if tuple(x // 3 for x in t) != root]
        rows = group["rows"][:1] if sample else group["rows"]
        for row in rows:
            chosen = set(fixed)
            chosen.update(tuple(3 * member + int(slot) for member, slot in zip(root, w)) for w in row["label"])
            assert len(chosen) == 289
            chosen.remove(tuple(row["spare knot"]))
            formula = base.copy()
            for t in chosen:
                formula.extend([[x + 1 for x in t], [-x - 1 for x in t]])
            with Solver(name="g4", bootstrap_with=formula) as solver:
                assert not solver.solve()
            count += 1
    return {"classes checked": count, "seconds": round(perf_counter() - start, 5)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    result = json.loads((HERE / "label_counts.json").read_text())
    groups = result["placements"]
    assert set(s2()) == {tuple(t) for g in groups for t in g["equivalent placements"]}
    pilot = verify(groups, True)
    estimate = round(pilot["seconds"] * result["classes tested"] / pilot["classes checked"], 2)
    if args.pilot:
        print(pilot, estimate)
    else:
        checked = verify(groups, False)
        assert checked["classes checked"] == result["classes tested"]
        receipt = {"pilot": pilot, "estimated seconds": estimate, "full check": checked,
                   "individual labelled placements represented": 48 * result["within each placement"]["distinct labels"]}
        (HERE / "label_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
        print(checked)
