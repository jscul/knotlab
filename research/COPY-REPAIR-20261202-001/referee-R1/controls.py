"""Check repair opportunities, the copy-only endpoint, and the founder comparison."""

import argparse
from collections import Counter
from functools import cache
from itertools import combinations, permutations, product
import json
from pathlib import Path
import random
import resource
from time import perf_counter

from pysat.solvers import Solver
from replay_rule import binding, cover_class, run, slot_pattern


HERE = Path(__file__).resolve().parent
SLOTS = range(3)
POOL = tuple(product(SLOTS, repeat=3))
FOUNDER = (0, 0, 0)
PERMS = tuple(permutations(SLOTS))


def projected_reading(stage):
    """Read the two-round stage, named by group, first slot and second slot."""
    clauses = []
    for p, inner in stage.items():
        for q in inner:
            law = [1 + g * 9 + 3 * p[g] + q[g] for g in SLOTS]
            clauses.extend((law, [-v for v in law]))
    def majority(inputs, out):
        for a, b in combinations(inputs, 2):
            clauses.extend(([-a, -b, out], [a, b, -out]))
    for i in range(9):
        majority(range(1 + 3*i, 4 + 3*i), 28 + i)
    for g in SLOTS:
        majority(range(28 + 3*g, 31 + 3*g), 37 + g)
    with Solver(bootstrap_with=clauses) as s:
        def bound(outputs):
            return not s.solve(assumptions=[-x for x in outputs])
        crossings = sum(bound([28 + 3*g + p[g] for g in SLOTS]) for p in stage)
        return {"top bound": bound([37, 38, 39]), "bound crossings": crossings,
                "all crossings bound": crossings == len(stage)}


def named_forms(cover):
    return {frozenset(tuple(maps[g][row[p[g]]] for g in SLOTS) for row in cover)
            for p in PERMS for maps in product(PERMS, repeat=3)}


def as_slots(laws):
    return {tuple(x[g] - 3*g for g in SLOTS) for x in laws}


def without_repair(start, four_classes):
    # At round two all first-cover knots have the same read cover. Each one
    # writes its own blocks. Removing its retained offers restores its copy.
    given = set(slot_pattern(start))
    reference = None
    for arm in ("A", "B"):
        result = run(start, arm, 2, 1, trace=True)
        assert result["rounds"][0]["repairs"] == 0
        p0 = result["per-parent"][0][0]
        # The knot order at round one is the order of births. Recover its
        # law's group slots from the named first cover and birth connectivity.
        ordered = list(slot_pattern(start))
        names = {g: (g, 0) for g in SLOTS}
        reverse = {gs: i for i, gs in names.items()}
        for row in ordered:
            for group, slot in enumerate(row):
                if (group, slot) not in reverse:
                    reverse[group, slot] = len(names)
                    names[len(names)] = (group, slot)
        assert tuple(sorted(ordered)) == tuple(sorted(slot_pattern(p0["laid"])))
        stage = {}
        for parent in result["per-parent"][1]:
            p = tuple(slot for _, slot in sorted(names[x] for x in parent["parent"]))
            initial = as_slots(parent["laid"]) - as_slots(parent["repair kept"])
            assert initial <= given and p in initial
            stage[p] = initial
        assert set(stage) == given
        if reference is not None:
            assert stage == reference
        reference = stage
    counts = {"parents with a missing copy": 0, "possible in arm A before offers and gate": 0,
              "possible by adding outside the read cover": 0,
              "eligible arm B parents that triggered over ten seeds": 0}
    possible = set()
    for parent, copy in stage.items():
        if copy == given:
            continue
        counts["parents with a missing copy"] += 1
        # A refusal is never reoffered. A next offer may add only outside
        # the read cover, and arm A keeps at most one such law.
        candidates = [form for form in four_classes if form & given == copy and form - copy]
        counts["possible in arm A before offers and gate"] += any(len(form - copy) == 1 for form in candidates)
        counts["possible by adding outside the read cover"] += bool(candidates)
        if candidates:
            possible.add(parent)
    if possible:
        for seed in range(1, 11):
            traced = run(start, "B", 2, seed, trace=True)["per-parent"][1]
            for item in traced:
                p = tuple(slot for _, slot in sorted(names[x] for x in item["parent"]))
                assert as_slots(item["laid"]) - as_slots(item["repair kept"]) == stage[p]
                if p in possible and item["repair stop"] != "not triggered":
                    counts["eligible arm B parents that triggered over ten seeds"] += 1
    # An intact copy of a bound start itself binds the crossing, so it cannot
    # trigger arm B before any offers on its blocks.
    return {"start": start, "parents": len(stage), **dict(counts), **projected_reading(stage)}


def hit_classes(old, table):
    full_powers = json.loads((old / "referee-R1/coverage.json").read_text())["representatives"]["strict"]
    by_class = {tuple(map(tuple, row["class"])): i for i, row in enumerate(table["class table"])}
    powers = {row["class"]: row["whole square if built"] for row in full_powers}
    hits = Counter()
    continuations = json.loads((HERE / "replay_round3.json").read_text())
    for hit in continuations["totals"]["round-2 new least covers tracked into round 3"]:
        start = hit["run"][0]
        if start.startswith("cls:"):
            canonical = cover_class(tuple(sorted(as_slots(hit["cover"]))))
            i = by_class[canonical]
            assert i != int(start[4:])
            hits[i] += 1
    return [{"prior founder class": i, "round-2 occurrences": hits[i], "whole second layer if told": powers[i]}
            for i in sorted(hits)]


# The founder has at most nine distinctions. Enumerate the finite relation
# on them directly as an independent birth check for the two offer schedules.
STATES = (1 << 512) - 1
@cache
def condition(triple, val):
    out = 0
    for state in range(512):
        if all((state >> var & 1) == bit for var, bit in zip(triple, val)):
            out |= 1 << state
    return out

def founder_gate(laws):
    named = {tuple(3*g + q[g] for g in SLOTS) for q in laws}
    states = STATES
    for law in named:
        states &= ~(condition(law, (1, 1, 1)) | condition(law, (0, 0, 0)))
    # Test the actual projections, including unheld slots which are free.
    for t in combinations(range(9), 3):
        for bits in product(range(2), repeat=3):
            expected = t not in named or len(set(bits)) > 1
            if bool(states & condition(t, bits)) != expected:
                return False
    return True


def founder(seed, rescan):
    laws = {FOUNDER}
    todo = [q for q in POOL if q != FOUNDER]
    random.Random(seed).shuffle(todo)
    while todo and not binding(tuple(sorted(laws)))[0]:
        def meets(q):
            return any(any(t[g] == q[g] for g in SLOTS) for t in laws)
        if rescan:
            index = next((i for i, q in enumerate(todo) if meets(q)), None)
            if index is None:
                break
        else:
            index = 0
        q = todo.pop(index)
        if meets(q) and founder_gate(laws | {q}):
            laws.add(q)
    return tuple(sorted(laws))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    begin = perf_counter()
    archive = HERE.parent / "out"
    old = HERE.parents[1] / "COPY-COVER-20261202-001"
    table = json.loads((old / "out/firstcover_bound_2000.json").read_text())
    four = set().union(*(named_forms(slot_pattern(code)) for code in ("F5", "P6", "S6", "C7")))
    assert len(four) == 1080
    checks = {}
    for group in ("least8", "spare30"):
        group_rows = json.loads((archive / f"batch_{group}_A_r2_s10.json").read_text())["runs"]
        starts = [x["start"] for x in group_rows if x["seed"] == 1]
        if args.pilot:
            # Exercise one candidate-bearing start in each original group.
            starts = [s for s in starts if s in ("cls:106", "cls:234")]
        checks[group] = [without_repair(s, four) for s in starts]
    founder_rows = json.loads((archive / "batch_founder_B_r2_s10.json").read_text())["runs"]
    by_seed = {row["seed"]: row for row in table["runs"]}
    paired = []
    for row in founder_rows[:1 if args.pilot else len(founder_rows)]:
        seed = row["seed"]
        single = founder(seed, False)
        rescan = founder(seed, True)
        assert tuple(map(tuple, row["first cover laid (slots)"])) == single
        expected = by_seed[seed]
        assert cover_class(rescan) == tuple(map(tuple, expected["class"]))
        paired.append({"seed": seed, "same named laws": single == rescan, "same class": cover_class(single) == cover_class(rescan),
                       "one-pass size": len(single), "rescan size": len(rescan),
                       "one-pass least": binding(single)[1], "rescan least": binding(rescan)[1]})
    totals = {group: {k: sum(row[k] for row in rows) for k in rows[0] if k != "start"}
              for group, rows in checks.items()}
    report = {"copy-only controls by start": checks, "totals by group": totals, "founder comparisons": paired,
              "earlier class results for the thirteen round-two hits": hit_classes(old, table),
              "weighting": "One row per distinct told start. Both arms agree before repairs in round two. Eligibility ignores the gate and the order of offers.",
              "elapsed seconds": perf_counter()-begin, "peak RSS KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    if args.pilot:
        print(json.dumps({"pilot seconds": report["elapsed seconds"], "peak RSS KiB": report["peak RSS KiB"]}))
    else:
        (HERE / "controls.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(totals))

if __name__ == "__main__":
    main()
