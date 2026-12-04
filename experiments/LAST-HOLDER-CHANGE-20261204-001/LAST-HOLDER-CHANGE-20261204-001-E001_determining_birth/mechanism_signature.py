"""Short original-input signatures for the losing holder and the exact role of birth 336."""

from itertools import combinations, product
import json
from math import comb

from pysat.solvers import Solver

from mechanism import EXPECTED_SOURCE, HOLDER, OUT, PORTS, SOURCE, sha256, valid, word


def clauses(laws):
    return [[sign * (v + 1) for v in t] for t in laws for sign in (1, -1)]


def model(solver, stage):
    state = sum(1 << (lit - 1) for lit in solver.get_model() if lit > 0)
    assert all(valid(state, t) for t in stage)
    return state


def pins(names, common):
    return [(i + 1) if common[i] else -(i + 1) for i in names]


def projection(solver, names, fixed=()):
    allowed = []
    for w in product((0, 1), repeat=len(names)):
        if solver.solve(assumptions=[*fixed, *(i + 1 if b else -i - 1 for i, b in zip(names, w))]):
            allowed.append("".join(map(str, w)))
    return allowed


def shortest(pre, post, common):
    # Each counterstate honors a whole subset of the 24 normalized original literals.
    # Its sub-subsets cannot by themselves reject holder 1. SAT resolves all others.
    matches = {}
    counts = []
    upper = []
    with Solver(name="cadical195", bootstrap_with=clauses(post)) as solver:
        for size in range(5):
            positives = []
            considered = 0
            for names in combinations(sorted(common), size):
                considered += 1
                subset = sum(1 << i for i in names)
                if any(subset & covered == subset for covered in matches):
                    continue
                if not solver.solve(assumptions=[HOLDER + 1, *pins(names, common)]):
                    positives.append(names)
                    continue
                state = model(solver, post)
                assert (state >> HOLDER) & 1
                covered = sum(1 << i for i, b in common.items() if (state >> i) & 1 == b)
                assert subset & covered == subset
                matches[covered] = hex(state)
            assert considered == comb(len(common), size)
            counts.append({"pinned_originals": size, "all_subsets": considered, "excluding_wrong_holder": len(positives)})
            if positives:
                assert size == 4
                upper = positives
    assert len(upper) == 8
    with Solver(name="m22", bootstrap_with=clauses(pre)) as before:
        shortest_rows = []
        for names in upper:
            fixed = [HOLDER + 1, *pins(names, common)]
            ports = projection(before, PORTS, fixed)
            assert ports == ["000"]
            assert before.solve(assumptions=fixed)
            shortest_rows.append({"original_names": names, "values": [common[i] for i in names],
                                  "wrong_holder": 1, "possible_old_port_words": ports,
                                  "old_state_hex": hex(model(before, pre))})
    return {"minimum_cardinality": 4, "counts": counts, "all_shortest_patterns": shortest_rows,
            "boundary": "conjunctions of old original literals fixed on every normalized ambiguous input; holder 1 specified separately",
            "counterstates_after_364": [{"matched_common_literal_names": [i for i in common if covered & (1 << i)],
                                         "full_state_hex": state} for covered, state in matches.items()]}


def readiness_identity(stage):
    ids = (67, 81, 336)
    laws = [stage[31 + b] for b in ids]
    assert laws == [(4, 23, 40), (10, 23, 52), (40, 52, 123)]
    external = (4, 10, 123, 40)
    expected = ["0100", "1011"]
    rows = []
    for dropped in (None, 0, 1, 2):
        active = [t for i, t in enumerate(laws) if i != dropped]
        with Solver(name="m22", bootstrap_with=clauses(active)) as solver:
            allowed = projection(solver, external)
        excluded = sorted({"".join(w) for w in product("01", repeat=4)} - set(allowed))
        assert excluded == (expected if dropped is None else [])
        rows.append({"omitted_birth": ids[dropped] if dropped is not None else None, "excluded_words": excluded})
    return {"births": ids, "support_order": external, "forgotten": [23, 52], "laws": laws,
            "replays": rows, "rule": "4=123=40 differing from 10 is impossible"}


def main():
    raw = SOURCE.read_bytes()
    assert sha256(raw).hexdigest() == EXPECTED_SOURCE
    data = json.loads(raw)
    stage = [tuple(sorted(t)) for t in data["base"] + data["births"][:364]]
    old, after = stage[:-1], stage
    mechanism = json.loads((OUT / "mechanism.json").read_text())
    common = {int(i): b for i, b in mechanism["old_original_coordinates_fixed_by_normalized_ambiguity"].items()}
    assert len(common) == 24 and mechanism["source_sha256"] == EXPECTED_SOURCE
    smallest = shortest(old, after, common)
    representative = (4, 7, 15, 17, HOLDER)
    tables = []
    universe = {"".join(w) for w in product("01", repeat=len(representative))}
    for prefix in (old, after):
        with Solver(name="m22", bootstrap_with=clauses(prefix)) as solver:
            table = projection(solver, representative)
        shadows = [len({w[:i] + w[i + 1:] for w in table}) for i in range(5)]
        assert shadows == [16] * 5
        tables.append({"stage_knots": len(prefix), "allowed_word_count": len(table),
                       "excluded_words": sorted(universe - set(table)), "erasure_counts": shadows})
    newly_excluded = sorted(set(tables[1]["excluded_words"]) - set(tables[0]["excluded_words"]))
    assert newly_excluded == ["01101", "10010"]
    report = {"source_sha256": EXPECTED_SOURCE, "under_ambiguous_input_normalized_to_original_1_equal_zero": common,
              "smallest_sufficient_wrong_arm_input_pattern": smallest,
              "representative_projection": {"name_order": representative, "before_after": tables,
                   "removed_words": newly_excluded, "interpretation": "Birth 364 strengthens an existing five-place bond by excluding holder=7=15 opposite to 4=17."},
              "birth_336_four_place_rule": readiness_identity(after)}
    (OUT / "signature.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"smallest": smallest["minimum_cardinality"], "alternatives": len(smallest["all_shortest_patterns"]),
                      "newly_excluded": newly_excluded}))


if __name__ == "__main__":
    main()
