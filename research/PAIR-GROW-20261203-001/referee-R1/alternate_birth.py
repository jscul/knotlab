"""Check a single off-crossing offer just before the last birth of a saved height-three layer."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent


def clauses(knots):
    for k in knots:
        yield [x + 1 for x in k]
        yield [-x - 1 for x in k]


def gate(knots, count):
    # The three group constants realise every mixed word on a three-group triple.
    # Any one group can vary freely when the other two take opposite constants.
    # It remains to exhibit 000 on every unwritten three-group triple (111 by complement).
    proposed = itertools.product(range(27), range(27, 54), range(54, 81))
    held = set(knots)
    unwritten = set(itertools.islice((k for k in proposed if k not in held), count))
    remaining = set(unwritten)
    calls = 0
    with Solver(bootstrap_with=list(clauses(knots))) as solver:
        while remaining:
            t = min(remaining)
            calls += 1
            if not solver.solve(assumptions=[-x-1 for x in t]):
                return {"pass": False, "implied_unwritten": t, "calls": calls}
            model = solver.get_model()
            assert len(model) >= 81
            remaining = {k for k in remaining if any(model[x] > 0 for x in k)}
    return {"pass": True, "unwritten_tested": len(unwritten), "calls": calls}


def unbound(knots, parent):
    # Complement symmetry lets us ask for all three majorities equal to zero.
    equal = [[-(3*b+i+1), -(3*b+j+1)] for b in parent for i,j in itertools.combinations(range(3), 2)]
    with Solver(bootstrap_with=list(clauses(knots)) + equal) as solver:
        return solver.solve()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    then = perf_counter()
    path = HERE.parent / "out/h3_h2_P6_r0_pair_s_k0_R20_11_r0_pair_s_k0_R20_21.json"
    d = json.loads(path.read_text())
    order = [tuple(k) for k in d["rows"][0]["knots list"]]
    u = set(map(tuple, d["layers"]["2"]))
    unit = list(map(tuple, d["units"][-1]))
    assert unit == [(8, 17, 19)] and order[-1] == (26, 51, 57)
    prefix = order[:-1]
    results = []
    for t in itertools.product(range(24, 27), range(51, 54), range(60, 63)):
        parent = tuple(x // 3 for x in t)
        assert parent not in u and parent[:2] == unit[0][:2]
        with Solver(bootstrap_with=list(clauses(u))) as solver:
            assert solver.solve(assumptions=[-x - 1 for x in parent])
            model = solver.get_model()
            upper_example = [int(model[i] > 0) for i in range(27)]
        lift = [v for v in upper_example for _ in range(3)]
        assert all(lift[x] == 0 for x in t)
        lift[t[1]] = 1
        assert all(len({lift[x] for x in k}) == 2 for k in order + [t])
        assert [int(sum(lift[i:i+3]) >= 2) for i in range(0, 81, 3)] == upper_example
        # If these 3 upper bits read alike, flip only t[1] in the constant lift.
        # Every old knot with that bit has another bit under one of the 3 equal blocks.
        # The flip cannot make an old knot all equal. The majority in the block is preserved.
        incident = [k for k in order if t[1] in k]
        guards = sorted({tuple(x//3 for x in k) for k in incident})
        assert all(any(x != t[1] and x//3 in parent for x in k) for k in incident)
        assert all(tuple(x//3 for x in k) in u for k in order)
        after = prefix + [t]
        record = {"example_requiring_nonconstant_lift": upper_example, "offer": t, "upper_blocks": parent, "flipped_distinction_if_alike": t[1],
                  "upper_knots_using_this_distinction": guards,
                  "parent_before_offer_unbound": unbound(prefix, unit[0]),
                  "parent_after_offer_unbound": unbound(after, unit[0])}
        assert record["parent_before_offer_unbound"]
        count = 200 if args.pilot else None
        first = gate(after, count)
        record["after_offer_gate"] = first
        if first["pass"]:
            final = after + [order[-1]] if record["parent_after_offer_unbound"] else after
            record["final_grown_knots"] = len(final)
            record["final_unit_bound"] = not unbound(final, unit[0])
            record["final_gate"] = gate(final, count) if len(final) > len(after) else first
        results.append(record)
        if args.pilot or (first["pass"] and record["final_gate"]["pass"] and record["final_unit_bound"]):
            break
    data = {"source": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "run": 0, "unchanged_retained_births": len(prefix),
            "old_final_birth": order[-1], "trials": results, "seconds": perf_counter()-then,
            "pilot": args.pilot}
    if not args.pilot:
        (HERE / "alternate_birth.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps(data))


if __name__ == "__main__":
    main()
