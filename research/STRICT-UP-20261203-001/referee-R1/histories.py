"""Audit saved birth orders, unit stops and a legal thinning to each recorded list.

The last unsuccessful attempt of a stuck unit is discarded by the generator.
Only the retained unit births are available for an ordered replay.
"""
import argparse
import itertools
import json
import time
from pathlib import Path
from pysat.solvers import Solver
from reachability import clauses_for_knot, units_of

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"


def faithful_final(solver, knots):
    # Mixed words on triples with one member per group follow from group
    # constants. Give one group arbitrary bits and the other two opposite
    # constants for triples meeting fewer groups, pairs and single bits.
    # Thus only 000 on unwritten cross-group triples can be missing.
    known = set(knots)
    for a, b in itertools.product(range(27), range(27, 54)):
        fixed = [-a-1, -b-1]
        test = {c for c in range(54, 81) if (a, b, c) not in known}
        while test:
            c = min(test)
            assert solver.solve(assumptions=fixed + [-c-1]), (a, b, c)
            model = solver.get_model()
            test = {d for d in test if d < len(model) and model[d] > 0}
            assert c not in test


def majority_solver(knots):
    # Only the first block majority is needed at a unit stop.
    clauses = []
    for block in range(27):
        maj = 82 + block
        for u, v in itertools.combinations(range(3*block + 1, 3*block + 4), 2):
            clauses.extend(([-u, -v, maj], [u, v, -maj]))
    switch = list(range(109, 109 + len(knots)))
    for k, s in zip(knots, switch):
        clauses.extend(clauses_for_knot(k, s))
    return Solver(bootstrap_with=clauses)


def check(record, row):
    upper = set(map(tuple, record["layers"]["2"]))
    units = units_of(upper)
    assert units == [[tuple(k) for k in u] for u in record["units"]]
    knots = list(map(tuple, row["knots list"]))
    assert len(knots) == len(set(knots))
    assert all(0 <= a < 27 <= b < 54 <= c < 81 for a, b, c in knots)
    with Solver() as s:
        for t in knots:
            # A forced later written knot would still be forced immediately
            # before its birth. This rules it out at *every* earlier prefix.
            assert s.solve(assumptions=[-d-1 for d in t])
            for clause in clauses_for_knot(t):
                s.add_clause(clause)
        faithful_final(s, knots)
    assert row["grown"]["gate"]
    before_end = 0
    failed = []
    completed = 0
    thinned = []
    above_clauses = [cl for u in upper for cl in clauses_for_knot(u)]
    with majority_solver(knots) as s, Solver(bootstrap_with=above_clauses) as up:
        switch = list(range(109, 109 + len(knots)))
        for ui, log in enumerate(row["units"]):
            unit = units[ui]
            assert log["unit"] == ui and log["crossings"] == len(unit)
            if not log["done"]:
                assert log["attempts"] == 20 and ui == len(row["units"])-1
                failed.append(len(unit))
                continue
            assert 1 <= log["attempts"] <= 20
            completed += 1
            allowed_pairs = {(a,b) for a,b,c in unit}
            end = before_end + log["knots"]
            for knot in knots[before_end:end]:
                blocks = tuple(d//3 for d in knot)
                assert blocks[:2] in allowed_pairs
                if record["argv"][1] == "k0" and blocks not in upper:
                    assert not up.solve(assumptions=[d+1 for d in blocks])
            eq = [[82+d for d in t] for t in unit]
            if end > before_end:
                assert any(s.solve(assumptions=switch[:end-1] + q) for q in eq)
            assert all(not s.solve(assumptions=switch[:end] + q) for q in eq)
            before_end = end
        assert before_end == len(knots)
        assert row["finished"] == (len(units) == completed)
        if row["finished"]:
            keep = set(map(tuple, row["thinned list"]))
            assert keep <= set(knots)
            # The final target binds all crossings. All supersets bind them too.
            assert all(not s.solve(assumptions=[z for z,t in zip(switch, knots) if t in keep]
                                            + [82+d for d in u]) for u in upper)
            active = set(range(len(knots)))
            waiting = [i for i,k in enumerate(knots) if k not in keep]
            while waiting:
                accepted = []
                for i in waiting:
                    rest = [switch[j] for j in active if j != i]
                    if s.solve(assumptions=rest + [-d-1 for d in knots[i]]):
                        accepted.append(i)
                        thinned.append(i)
                        active.remove(i)
                assert accepted, "no legal thinning to the saved list"
                waiting = [i for i in waiting if i in active]
    return {"run": row["run"], "finished": row["finished"], "retained_births": len(knots),
            "completed_units": completed, "stopped_unit_sizes": failed,
            "legal_deletion_order_zero_based": thinned}


def main(pilot):
    start = time.perf_counter()
    runs = []
    for p in sorted(OUT.glob("h3_*.json")):
        record = json.loads(p.read_text())
        for row in record["rows"]:
            runs.append({"file": p.name, **check(record, row)})
            if pilot:
                break
        if pilot:
            break
    seconds = round(time.perf_counter()-start, 3)
    if not pilot:
        (HERE / "histories.json").write_text(json.dumps({"rows": runs, "seconds": seconds},
                                                       separators=(",", ":")) + "\n")
    print(len(runs), "rows,", sum(r["retained_births"] for r in runs), "prefixes,", seconds, "seconds")


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--pilot", action="store_true")
    main(args.parse_args().pilot)
