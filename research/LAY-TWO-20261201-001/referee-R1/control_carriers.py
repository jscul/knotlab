"""Solve the three named controls and the archived and completed carrier examples."""
import argparse
from collections import defaultdict
import json
from itertools import combinations
from pathlib import Path
from time import monotonic

from z3 import And, If, Implies, Int, Or, Solver, Sum

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parents[1] / "OUTSIDE-TAKE-20261201-001"
FORMS = {"MO": 0, "MN": 0, "MC": 0, "M1": 1, "N1": 1}


def total(bits):
    return Sum([If(bit, 1, 0) for bit in bits]) if bits else 0


def classify(laws, floor, census=True, mode="out", max_round=None, outside_limit=None):
    """Choose the first two holders of each distinction directly, with explicit rounds.

    An outside holder may be chosen separately per role. The second may be born after
    the reading if only the first holder is present. No completion by outside laws
    under a growth rule is asserted.
    """
    solver = Solver()
    solver.set(timeout=30000)
    laws = [set(law) for law in laws]
    holders = defaultdict(list)
    for k, law in enumerate(laws):
        for x in law:
            holders[x].append(k)
    rounds = [Int(f"r{k}") for k in range(len(laws))]
    first, second = {}, {}
    for r in rounds:
        solver.add(r >= 0)
        if max_round is not None:
            solver.add(r <= max_round)
    for x, users in holders.items():
        f, s = first[x], second[x] = Int(f"f{x}"), Int(f"s{x}")
        rf, rs = Int(f"birth_f{x}"), Int(f"birth_s{x}")
        # -1 denotes an outside holder. -2 is a still-loose distinction at the reading.
        fchoices = list(users) + ([-1] if mode == "out" else [])
        schoices = fchoices + ([-2] if len(users) == 1 else [])
        solver.add(Or([f == i for i in fchoices]), Or([s == i for i in schoices]))
        solver.add(rf >= 0, Or(And(rf == 0, rs == 0), rs == rf + 1))
        for i in users:
            solver.add(Implies(f == i, And(rf == rounds[i], s != i)))
            solver.add(Implies(s == i, rs == rounds[i]))
            solver.add(Implies(And(f != i, s != i), rounds[i] > rs))
        if len(users) == 1:
            (i,) = users
            solver.add(Implies(s == -2, And(f == i, *[rounds[i] >= r for r in rounds])))
    parent = {}
    for k, law in enumerate(laws):
        nreceive = total([second[x] == k for x in law])
        ntake = total([And(first[x] != k, second[x] != k) for x in law])
        nfresh = total([first[x] == k for x in law])
        solver.add(If(rounds[k] == 0, ntake == 0, And(
            nreceive >= 1, ntake <= 1,
            nfresh == If(3 - nreceive - ntake >= floor, 3 - nreceive - ntake, floor))))
        for i, other in enumerate(laws):
            if k == i or not law & other:
                continue
            gives = [And(second[x] == k, first[x] == i) for x in law & other]
            parent[k, i] = And(rounds[k] > 0, Or(gives))
            solver.add(Implies(rounds[k] > 0, total(gives) <= 1))
            solver.add(Implies(parent[k, i], And([Or(first[x] == k, second[x] == k) for x in law & other])))
        if census:
            known_loose = [And(first[x] == k,
                               Or([And(second[x] == j, rounds[j] > 0) for j in holders[x] if j != k]))
                           for x in law]
            solver.add(Implies(rounds[k] == 0, total(known_loose) <= 2))
    if census:
        solver.add(total([r == 0 for r in rounds]) <= 5)
        for k, j in combinations(range(len(laws)), 2):
            if len(laws[k] & laws[j]) > 2:
                solver.add(Or(rounds[k] > 0, rounds[j] > 0))
    if outside_limit is not None:
        solver.add(total([v == -1 for v in (*first.values(), *second.values())]) <= outside_limit)
    if mode == "whole":
        if census:
            solver.add(total([Or([rounds[i] == 0 for i in users]) for users in holders.values()]) <= 12)
        for k, law in enumerate(laws):
            candidates = {}
            for x, users in holders.items():
                twice_before = Or([And(second[x] == j, rounds[j] < rounds[k]) for j in users])
                no_parent_holds = And([~parent[k, j] for j in users if (k, j) in parent])
                possible = []
                for w in users:
                    meets_parents = And([~gives for (child, j), gives in parent.items()
                                         if child == k and not laws[w] & laws[j]])
                    possible.append(And(rounds[w] < rounds[k], meets_parents))
                candidates[x] = And(twice_before, no_parent_holds, Or(possible))
            takes = [And(first[x] != k, second[x] != k) for x in law]
            for x, take in zip(law, takes):
                solver.add(Implies(take, candidates[x]))
            solver.add(Implies(And(rounds[k] > 0, Or(list(candidates.values()))), Or(takes)))
    return str(solver.check())


def paired(level):
    laws = [(0, 1, 2), (1, 3, 4), (0, 3, 5), (0, 4, 6)]
    for t in range(2, level + 1):
        laws.extend([(2*t+1, 2*t, 2*t+3), (2*t+2, 2*t-1, 2*t+4)])
    return laws


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    args = ap.parse_args()
    data = json.loads((PREVIOUS / "referee-R1/kind_counts.json").read_text())
    catalog = data["catalog"]
    forms = data["recount"]["all"]["by_form"]
    control_rows = json.loads((HERE.parent / "out/controls_kinds.json").read_text())
    archived_input = json.loads((PREVIOUS / "out/carrier_kinds.json").read_text())
    expected = [{"form": form, "laws": len(row["example"]["laws"]), "named": row["named"],
                 "occurrences": row["occurrences"], "result": "sat"}
                for form, obj in archived_input.items() for row in obj["rows"]]
    assert expected == control_rows
    result = {"named": [], "paired": [], "carrier_examples": {}, "raw_controls_exact_match": len(expected)}
    for form, data_rows in forms.items():
        archive = {x["shape"] for x in data["archived_lists"][form]["kinds_by_starts"]}
        tested = []
        for row in data_rows["kinds_by_starts"]:
            shape = row["shape"]
            tick = monotonic()
            outcome = classify(row["example"]["laws"], FORMS[form], max_round=40)
            tested.append({"shape": shape, "was_archived": shape in archive, "status": outcome})
            if args.pilot:
                print(form, len(row["example"]["laws"]), outcome, round(monotonic()-tick, 3), flush=True)
                break
        result["carrier_examples"][form] = tested
    if not args.pilot:
        for shape in ("1", "2", "3"):
            for floor in (0, 1):
                for census in (True, False):
                    for mode in ("out", "whole"):
                        result["named"].append({"name": catalog[shape]["name"] or shape,
                            "floor": floor, "census": census, "mode": mode,
                            "result": classify(catalog[shape]["laws"], floor, census=census, mode=mode)})
        for level in (4, 8, 12):
            for floor in (0, 1):
                result["paired"].append({"level": level, "floor": floor, "zero_outside":
                    classify(paired(level), floor, max_round=40, outside_limit=0),
                    "at_most_one_outside": classify(paired(level), floor, max_round=40, outside_limit=1)})
        (HERE / "control_carriers.json").write_text(json.dumps(result, indent=2)+"\n")
        print("Named and pattern rows",result["named"],result["paired"])
        print("Completed panel", {f: len(v) for f,v in result["carrier_examples"].items()})


if __name__ == "__main__":
    main()
