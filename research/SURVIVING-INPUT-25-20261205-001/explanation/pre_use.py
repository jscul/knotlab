"""Enumerate the sealed real stage through 24 without appending any offer."""
from collections import defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from pysat.solvers import Glucose4


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / "artifacts/IMMEDIATE-JOINT-23-20261204-001/IMMEDIATE-JOINT-23-20261204-001-E001_one_birth/comparisons/0001-rank-1206/actual.json"
SOURCE_SHA = "953647a8bd56a78c02e753ec886cdc3eac477cf14d5c1ba1e8afa601def8ac7d"
Q = (3, 22, 28, 24)
FORBIDDEN = ("0001", "1110")
HOLDERS = (27, 29, 30)
ORIGINAL_MASK = (1 << 27) - 1


def word(state, names):
    return "".join(str(state >> i & 1) for i in names)


def clauses(laws):
    return [[sign * (v + 1) for v in law] for law in laws for sign in (1, -1)]


def checked_model(solver, laws):
    state = sum(1 << (v - 1) for v in solver.get_model() if v > 0)
    assert all(len(set(word(state, law))) == 2 for law in laws)
    return state


def raw_states(laws):
    rows = []
    with Glucose4(bootstrap_with=clauses(laws)) as solver:
        while solver.solve():
            model = solver.get_model()
            assert len(model) == 31
            rows.append(checked_model(solver, laws))
            solver.add_clause([-v for v in model])
    assert len(rows) == len(set(rows))
    return sorted(rows)


def check_product_at_every_input(laws, states):
    assert all(sum(v >= 27 for v in law) <= 1 for law in laws)
    groups = defaultdict(set)
    for state in states:
        groups[state & ORIGINAL_MASK].add(state >> 27)
    for configurations in groups.values():
        signs = [{(m >> i) & 1 for m in configurations} for i in range(4)]
        coordinates = {sum(b << i for i, b in enumerate(values)) for values in product(*signs)}
        assert configurations == coordinates


def cut_signs(laws):
    """Read physical holder signs only at either previously forbidden quartet word."""
    result = {}
    with Glucose4(bootstrap_with=clauses(laws)) as solver:
        for f, holder in product(FORBIDDEN, HOLDERS):
            for sign in "01":
                names, values = Q + (holder,), f + sign
                pins = [(v + 1) * (1 if b == "1" else -1) for v, b in zip(names, values, strict=True)]
                if solver.solve(assumptions=pins):
                    state = checked_model(solver, laws)
                    assert word(state, names) == values
                    result.setdefault(f, {}).setdefault(str(holder), {})[sign] = hex(state)
    return result


def sector(states, dropped_index, forbidden):
    """Group all surviving models of the retained triple by exact original word."""
    kept = tuple(v for i, v in enumerate(Q) if i != dropped_index)
    values = forbidden[:dropped_index] + forbidden[dropped_index + 1:]
    groups = defaultdict(list)
    for state in states:
        if word(state, kept) == values:
            assert word(state, Q)[dropped_index] != forbidden[dropped_index]
            groups[state & ORIGINAL_MASK].append(state)
    counts = {}
    for h in HOLDERS:
        counts_at_input = {"0": 0, "1": 0, "01": 0}
        solo = 0
        witness = None
        for orig, group in sorted(groups.items()):
            by_h = [[state for state in group if state >> h & 1 == b] for b in (0, 1)]
            mask = "".join(str(b) for b in (0, 1) if by_h[b])
            counts_at_input[mask] += 1
            if mask == "01":
                dist, zero, one = min(((a ^ b).bit_count(), a, b) for a in by_h[0] for b in by_h[1])
                solo += dist == 1
                trial = (dist, orig, zero, one)
                if witness is None or trial < witness:
                    witness = trial
        tests = {"original_input_counts_by_allowed_holder_values": counts_at_input,
                 "both_values_with_no_other_changed_name": solo}
        if witness:
            dist, orig, zero, one = witness
            tests["example"] = {"original_hex": hex(orig), "holder_zero_state": hex(zero),
                                "holder_one_state": hex(one), "changed_names": [
                                    i for i in range(31) if ((zero ^ one) >> i) & 1]}
        counts[str(h)] = tests
    return {"retained_names": kept, "retained_values": values, "original_input_count": len(groups),
            "physical_state_count": sum(map(len, groups.values())), "holder_readings": counts}


def main():
    source_file = SOURCE.read_bytes()
    assert sha256(source_file).hexdigest() == SOURCE_SHA
    archive = json.loads(source_file)
    base, births = archive["base"], archive["births"]
    assert len(base) == 32 and len(births) == 24 and (base[13], births[23]) == ([3,14,22], [5,22,28])
    assert set(v for law in base for v in law) == set(range(27))
    actual = raw_states(base + births)
    check_product_at_every_input(base + births, actual)
    assert {word(s, Q) for s in actual} == {"".join(w) for w in product("01", repeat=4)} - set(FORBIDDEN)
    cuts = {"omit24": cut_signs(base + births[:-1]), "omit13": cut_signs(base[:13] + base[14:] + births)}
    for arm, removed in (("omit24", births[23]), ("omit13", base[13])):
        for holders in cuts[arm].values():
            for signs in holders.values():
                for state in signs.values():
                    assert len(set(word(int(state, 16), removed))) == 1
    scopes = {}
    for i, j in enumerate(Q):
        scopes[str(j)] = {f: sector(actual, i, f) for f in FORBIDDEN}
        for h in HOLDERS:
            first = scopes[str(j)][FORBIDDEN[0]]["holder_readings"][str(h)]
            second = scopes[str(j)][FORBIDDEN[1]]["holder_readings"][str(h)]
            a = first["original_input_counts_by_allowed_holder_values"]
            b = second["original_input_counts_by_allowed_holder_values"]
            assert (a["0"], a["1"], a["01"]) == (b["1"], b["0"], b["01"])
            assert first["both_values_with_no_other_changed_name"] == second["both_values_with_no_other_changed_name"]
    receipt = {"source_stage_sha256": SOURCE_SHA, "last_birth": 24, "whole_stage_complete_state_count": len(actual),
               "whole_stage_complete_original_input_count": len({s & ORIGINAL_MASK for s in actual}),
               "older_quartet_order": Q, "at_original_input_and_retained_values_by_dropped_name": scopes,
               "physical_cut_witnesses_before_any_new_offer_at_forbidden_original_quartet": cuts,
               "scope": "Each repeated original input is exactly the same 27-bit word. Each prospective use must "
                        "still keep its opposite holder value on that original and the same retained triple. No "
                        "new offer is read. Under lower deletion every restored assignment violates the removed "
                        "starting knot on original names (3,14,22), so its original assignment cannot occur intact."}
    payload = json.dumps(receipt, indent=2) + "\n"
    target = HERE / "pre_use.json"
    if target.exists():
        assert target.read_text() == payload
    else:
        target.write_text(payload)
    print(sha256(payload.encode()).hexdigest())


if __name__ == "__main__":
    main()
