"""Scope of the stopping, weighting and cadence controls. Run from any directory."""
import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
import json
from pathlib import Path
import time

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
CROSS = {(i, i + 3, 6 + j) for i in range(3) for j in (i, (i + 1) % 3)}
POOL = list(product(range(9), range(9, 18), range(18, 27)))
FOUR = [(0, 12, 18), (0, 13, 19), (1, 12, 19), (1, 13, 18)]


def blocks(t):
    return tuple(x // 3 for x in t)


def clause_pair(t):
    pos = [x + 1 for x in t]
    return [pos, [-lit for lit in pos]]


def bound(knots):
    """At least two zeroes in each of three blocks violates an upper knot, up to complement."""
    n = 0
    for cross in CROSS:
        clauses = [cl for t in knots for cl in clause_pair(t)]
        for block in cross:
            clauses.extend([-a - 1, -b - 1] for a, b in combinations(range(block * 3, block * 3 + 3), 2))
        with Solver(bootstrap_with=clauses) as sat:
            n += not sat.solve()
    return n


def upper_words():
    return [s for s in product(range(2), repeat=9)
            if all(len({s[a], s[b], s[c]}) > 1 for a, b, c in CROSS)]


def lost_together():
    involved = (0, 4, 6)
    local = []
    for diff in product(range(-1, 3), repeat=3):
        # For a common zero majority, diff is the optional one changed member.
        def ok(t):
            values = [d == v % 3 for v, d in zip(t, diff)]
            return len(set(values)) > 1
        local.append([ok(t) for t in FOUR])
    assert not any(all(row) for row in local)
    words = [s for s in upper_words() if len({s[i] for i in involved}) == 1]
    return {"ordered knots": FOUR, "upper states with these three readings alike": len(words),
            "lifts of each such state before fourth birth": sum(all(r[:3]) for r in local) * 4**6,
            "after fourth birth": 0}


def audit_cadence(knots):
    idx = next((i for i, t in enumerate(knots) if blocks(t) not in CROSS), len(knots))
    stage = knots[:idx]
    remaining = [t for t in POOL if t not in stage]
    singles = [t for t in remaining if blocks(t) in CROSS]
    failures = {}
    # Any word on one or two groups extends: choose the other groups opposite, or
    # extend the singleton's group constantly and give the third its opposite.
    # On all three groups unequal words extend by whole-group constants.
    # Thus the only possible gate failure is an unheld pool knot forced by the stage.
    for t in singles:
        clauses = [c for u in [*stage, t] for c in clause_pair(u)]
        with Solver(bootstrap_with=clauses) as sat:
            failures[t] = [u for u in remaining if u != t and
                           not sat.solve(assumptions=[-v - 1 for v in u])]
    assert all(failures.values())
    # A gate failure persists when a second knot is added unless that second knot
    # accounts for every missing relation. In that case adding it changes no states.
    pairs = {(t, u) for t in singles for u in failures[t]
             if t < u and u in singles and failures[t] == [u] and failures[u] == [t]}
    b = bound(stage)
    return {"stage": len(stage), "crossings bound": b, "crossing knots left": len(singles),
            "singles passing": 0, "pairs passing": len(pairs),
            "passing pairs binding more": sum(bound([*stage, *p]) > b for p in pairs)}


def state_dependent_check():
    # Build the finite set of bounded lifts as masks, one bit per allowed
    # reading and placement. Each row has its own 28 placements (zero or one change).
    words = upper_words()
    allowed = {}
    for t in POOL:
        masks = []
        for s in words:
            word = [s[v // 3] for v in t]
            bits = 0
            for flip in range(-1, 27):
                if len({value ^ (v == flip) for value, v in zip(word, t)}) > 1:
                    bits |= 1 << (flip + 1)
            masks.append(bits)
        allowed[t] = masks
    source = "grow_any_all_k1_c1_qu_f_r_411.json"
    row = json.loads((OUT / source).read_text())["rows"][0]
    trace = list(map(tuple, row["knots list"]))
    masks = list(allowed[trace[0]])
    initial = masks.copy()
    for size, t in enumerate(trace[1:], 2):
        masks = [x & y for x, y in zip(masks, allowed[t])]
        assert all(masks)
        for candidate in POOL:
            if candidate in trace[:size]:
                continue
            surviving = [x & y for x, y in zip(masks, allowed[candidate])]
            if not all(surviving) and all(x & y for x, y in zip(initial, allowed[candidate])):
                return {"k": 1, "file": source, "row": row["run"], "founder": trace[0],
                        "accepted prefix": trace[:size], "same offered knot": candidate,
                        "states lost beside founder": 0,
                        "states lost after prefix": surviving.count(0),
                        "one lost upper word": words[surviving.index(0)]}
    raise ValueError("no change of verdict")


def controls():
    by_rule = defaultdict(Counter)
    all_groups = Counter()
    for src in sorted(OUT.glob("grow_*.json")):
        data = json.loads(src.read_text())
        if not isinstance(data, dict) or "argv" not in data:
            continue
        birth, _, gate, cadence, q, *_ = data["argv"]
        for r in data["rows"]:
            all_groups["runs"] += 1
            done = r["stop"] in ("bound", "finished")
            all_groups["bound at growth stop"] += done
            if not done:
                continue
            label = "control" if gate == "gateonly" else "checked"
            counts = by_rule[label]
            counts["bound"] += 1
            for state in ["grown", "thinned"]:
                counts[state + " strict"] += r[state]["strict"]
                counts[state + " exactly P6"] += r[state]["states of P6 not realised"] == 0
                counts[state + " minimum off-crossing count positive"] += r[state]["off the crossings"] > 0
                if state == "thinned" and r[state]["strict"]:
                    counts["strict thinnings holding off-crossing knots"] += r[state]["off the crossings"] > 0
            if q == "0" and gate == "gate":
                c = by_rule["crossing-first " + birth]
                c["finished"] += 1
                c["finished before any off-crossing birth"] += r["grown"]["off the crossings"] == 0
                c["finished with a refusal from above"] += r["refused"].get("above", 0) > 0
            if gate == "gateonly":
                c = by_rule["gate alone, q=" + q]
                c["bound"] += 1
                for state in ("grown", "thinned"):
                    c[state + " losing states"] += r[state]["states of P6 not realised"] > 0
                    c[state + " loss total"] += r[state]["states of P6 not realised"]
                if r["grown"]["states of P6 not realised"]:
                    c["highest grown loss"] = max(c["highest grown loss"], r["grown"]["states of P6 not realised"])
    return {**all_groups, "by rule": dict(by_rule)}


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--pilot", action="store_true")
    cfg = args.parse_args()
    cadence_source = "grow_any_all_gate_c1_q0_f_r_203"
    raw = json.loads((OUT / (cadence_source + ".json")).read_text())["rows"]
    ref = json.loads((OUT / (cadence_source + "_cadence.json")).read_text())
    start = time.perf_counter()
    work = ref[:1] if cfg.pilot else ref
    checks = []
    for reference in work:
        i = reference["run"]
        calc = {"run": i, **audit_cadence([tuple(t) for t in raw[i]["knots list"]])}
        assert calc == reference
        checks.append(calc)
    out = {"cadence": checks, "four-knot witness": lost_together(), "scope": controls(),
           "stage dependence": state_dependent_check()}
    out["seconds"] = round(time.perf_counter() - start, 3)
    if not cfg.pilot:
        (HERE / "control_counts.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
