"""Compare literal Boolean updates to parity formulas for arbitrary fixed exterior words."""

import argparse
from itertools import product
import json
from pathlib import Path
from time import perf_counter

from replay import Decisions, Stage, apply, six, truth


S, U, V, Z, X = (six(i) for i in (3, 9, 15, 21, 27))
E = (1, 2)
T = S[4:]
WATCH = (T[0], U[2])
OPTIONS = ("cross", "U_double", "V_double", "omit")


def any_of(d, a, b):
    return d.negate(d.conjoin(d.negate(a), d.negate(b)))


def all_of(d, *nodes):
    result = 1
    for node in nodes:
        result = d.conjoin(result, node)
    return result


def parity(d, names, p):
    return truth(d, names, range(p, len(names) + 1, 2))


def mixed(d, group):
    return truth(d, group, range(1, len(group)))


def selected_total(d, names, masks, offset=0):
    """At each fixed exterior word e, impose parity(names)+offset in B(e)."""
    local = []
    for mask in masks:
        allowed_weights = [k for k in range(len(names) + 1) if mask & (1 << (k % 2 ^ offset))]
        local.append(truth(d, names, allowed_weights))
    for n in reversed(E):
        local = [d.node(n, a, b) for a, b in zip(local[::2], local[1::2], strict=True)]
    return local[0]


def at_exterior(d, missing, bits):
    for n, bit in zip(E, bits, strict=True):
        missing = d.branches_at(missing, n)[bit]
    return missing


def expected_tail(d, masks, branch, redemption):
    """Independently write the remaining mixed-group and parity conditions."""
    watched = X if redemption else T
    guard_unneeded = parity(d, X, 0) if redemption else mixed(d, T)
    if branch == "cross":
        remnants = U[1:] + V[1:] + Z
        outside = all_of(d, mixed(d, U[1:]), mixed(d, V[1:]), mixed(d, Z))
        equal_input_allowed = parity(d, remnants, 0)
        before_offset = 1
    elif branch == "omit":
        remnants = U + V
        outside = d.conjoin(mixed(d, U), mixed(d, V))
        equal_input_allowed = d.negate(d.conjoin(parity(d, U, 1), parity(d, V, 1)))
        before_offset = 0
    else:
        doubled, intact = (U, V) if branch == "U_double" else (V, U)
        rem = doubled[2:]
        remnants = rem + intact + Z
        outside = all_of(d, mixed(d, intact), mixed(d, Z), any_of(d, mixed(d, rem), parity(d, Z, 0)))
        equal_input_allowed = d.negate(d.conjoin(parity(d, rem + Z, 0), parity(d, intact, 1)))
        before_offset = 1
    response = mixed(d, X) if redemption else 1
    return all_of(d, outside, response, any_of(d, guard_unneeded, equal_input_allowed),
                  selected_total(d, watched + remnants, masks, before_offset ^ redemption))


def verify(masks):
    d = Decisions()
    initial_missing = d.conjoin(mixed(d, S), selected_total(d, S, masks))
    initial = Stage((), E + S, d.negate(initial_missing))
    one = apply(d, initial, S[:2], U)
    first_result = all_of(d, mixed(d, U), any_of(d, mixed(d, S[2:]), parity(d, U, 0)),
                          selected_total(d, S[2:] + U, masks, 1))
    assert d.negate(one.allowed) == first_result
    two = apply(d, one, S[2:4], V)
    assert d.negate(two.allowed) == expected_tail(d, masks, "omit", False)
    details = {}
    for branch in OPTIONS:
        pairs = {"cross": (U[0], V[0]), "U_double": U[:2], "V_double": V[:2]}
        three = two if branch == "omit" else apply(d, two, pairs[branch], Z)
        assert d.negate(three.allowed) == expected_tail(d, masks, branch, False), (masks, branch, 3)
        four = apply(d, three, T, X)
        assert d.negate(four.allowed) == expected_tail(d, masks, branch, True), (masks, branch, 4)
        observed = []
        for exterior, mask in zip(product((0, 1), repeat=len(E)), masks, strict=True):
            states = [at_exterior(d, d.negate(stage.allowed), exterior) for stage in (two, three, four)]
            before, after = (d.shares_word_after_flip(state, WATCH) for state in states[:2])
            parities = tuple(p for p in (0, 1) if d.conjoin(states[2], parity(d, X, p)))
            assert before == bool(mask)
            assert after == (bool(mask & 2) if branch == "cross" else bool(mask))
            want = () if not mask else (0,) if branch == "cross" and mask == 1 else (0, 1)
            assert parities == want
            observed.append((before, after, parities))
        details[branch] = observed
    return details, len(d.nodes)


def both_parities_counterexample():
    """The reachable-state hypothesis matters when the new six is constant."""
    d = Decisions()
    initial = Stage((), E + S, d.negate(mixed(d, S)))
    one = apply(d, initial, S[:2], U)
    expected = all_of(d, mixed(d, U), any_of(d, mixed(d, S[2:]), parity(d, U, 0)),
                      selected_total(d, S[2:] + U, (3, 3, 3, 3), 1))
    letters = {**dict.fromkeys(E, 0), **dict(zip(S[2:], (0, 0, 1, 1), strict=True)), **dict.fromkeys(U, 0)}
    literal = d.negate(one.allowed)
    for n, b in sorted(letters.items()):
        literal = d.branches_at(literal, n)[b]
        expected = d.branches_at(expected, n)[b]
    assert literal == 1 and expected == 0
    return {"fixed_exterior": "00", "formal_input_parities_at_fixed_word": (0, 1), "old_survivors": "0011",
            "new_six": "000000", "literal_missing": True, "mixed_six_formula_missing": False,
            "outside_reachable_fixed_parity_hypothesis": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", type=int, default=0)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    start = perf_counter()
    maximum = 0
    examples = {}
    maps = list(product(range(3), repeat=2 ** len(E)))
    if args.pilot:
        maps = [(1, 1, 1, 1), (0, 1, 2, 0), *maps][:args.pilot]
    for masks in maps:
        details, nodes = verify(masks)
        maximum = max(maximum, nodes)
        if masks == (0, 1, 2, 0):
            examples["sector_table"] = details
    result = {"maps_checked": len(maps), "exterior_words_per_map": 2 ** len(E),
              "routes_per_map": len(OPTIONS), "pointwise_histories": len(maps) * 2 ** len(E) * len(OPTIONS),
              "maximum_diagram_nodes": maximum, "masks": {0: (), 1: (0,), 2: (1,)},
              "exterior_word_order": list(product((0, 1), repeat=len(E))),
              "both_parities_formal_counterexample": both_parities_counterexample(), **examples}
    print(f"{len(maps)} exterior maps, {maximum} peak nodes, {perf_counter() - start:.3f} s")
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")
