"""Exact bounds and reachable menus for overlapping complete replacements."""

import argparse
import importlib.util
import json
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from math import comb
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "WHICH-CHOICE-20261212-001/combination/replay.py"
SPEC = importlib.util.spec_from_file_location("physical_replacement", SOURCE)
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)


def arithmetic():
    independent_second = Q(6, 45) + Q(15, 45) * (6 + 45 * Q(97, 153)) / 91
    two_extras_second = Q(5, 9) * (6 + 15 * Q(3, 5) + 13) / 66
    four_extras_second = Q(5, 13) * Q(3, 5)
    p_cases = (independent_second, two_extras_second, four_extras_second)
    assert independent_second == Q(6029, 23205) and max(p_cases) < Q(13, 50)
    assert max(1 - Q(4*(n-4), comb(n, 2)) for n in (16, 18)) == Q(97, 153)
    assert min(Q(4*(n-4), comb(n, 2)) for n in (14, 16)) == Q(2, 5)

    f_first = ((15 + 6 * Q(31, 91)) / 45, Q(21, 65))
    assert f_first[0] == Q(517, 1365) and max(f_first) < Q(19, 50)

    def g(z):
        return Q(16 + comb(6+z, 2), comb(14+z, 2))

    # Check the derivative numerator by polynomial multiplication, in ascending order.
    def multiply(a, b):
        coeffs = [0] * (len(a) + len(b) - 1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                coeffs[i+j] += x*y
        return coeffs

    nd = multiply((11, 2), (182, 27, 1))
    dn = multiply((27, 2), (62, 11, 1))
    derivative = [a-b for a, b in zip(nd, dn)]
    assert derivative == [328, 240, 16, 0]
    assert g(2) == Q(44, 120) and g(10) == Q(136, 276)
    f_second = (Q(15*27 + 6*31, 45*91), Q(21, 65)*g(2), Q(21, 85)*g(10), Q(21, 165))
    assert f_second[0] == Q(197, 1365) and max(f_second) < Q(29, 200)
    loose_two_extras = (15*Q(3, 7) + 6*Q(1, 2)) / 65
    assert loose_two_extras - Q(29, 200) == Q(1, 18200)

    matrix = ((Q(13, 25), Q(1)), (Q(29, 100), Q(19, 50)))
    v, contraction = (Q(1), Q(19, 40)), Q(199, 200)
    image = tuple(sum(m*x for m, x in zip(row, v)) for row in matrix)
    gaps = tuple(contraction*x - y for x, y in zip(v, image))
    assert image == (Q(199, 200), Q(941, 2000)) and gaps == (0, Q(17, 8000))

    return {"P_second_prefix_cases": dict(zip(("no_extras", "two_extras", "four_or_more"), map(str, p_cases))),
            "F_first_prefix_cases": dict(zip(("no_extras", "two_or_more"), map(str, f_first))),
            "F_second_prefix_cases": dict(zip(("no_extras", "two_extras", "four_to_ten", "twelve_or_more"), map(str, f_second))),
            "g_derivative_numerator_ascending": derivative,
            "coarser_two_extra_bound_exceeding_target": str(loose_two_extras),
            "matrix_image": list(map(str, image)), "contraction_slack": list(map(str, gaps))}


def regular_menu(state):
    d, h = R.missing_diagram(state)
    read = R.FIRST.READER
    allowed = read.meeting_pairs(d, h, state.live)
    parts = read.components(state.live, allowed)
    assert set().union(*map(set, parts)) == state.live
    assert all(len(part) >= 2 and len(part) % 2 == 0 for part in parts)
    assert allowed == {pair for part in parts for pair in combinations(part, 2)}
    return d, h, allowed, parts


def section(state, marked, protecting=()):
    d, h, allowed, parts = regular_menu(state)
    union = set().union(*map(set, marked))
    component, = [set(part) for part in parts if union <= set(part)]
    touches = [pair for pair in allowed if set(pair) & union]
    local = [pair for pair in allowed if set(pair) <= component]
    assert len(touches) == comb(len(union), 2) + len(union)*(len(component)-len(union))

    # Under both laws the actual probabilities of all pairs in this menu agree
    # after conditioning on its service, or on any of these specified touches.
    degree = Counter(x for pair in allowed for x in pair)
    first_name = {pair: sum(Q(1, degree[x]) for x in pair) / len(state.live) for pair in local}
    uniform_pair = {pair: Q(1, len(allowed)) for pair in local}
    for probabilities in (first_name, uniform_pair):
        for keys in (local, touches):
            total = sum(probabilities[p] for p in keys)
            assert all(probabilities[p]/total == Q(1, len(keys)) for p in keys)

    # A protected group can be used internally or left entirely untouched.
    safe = {pair for pair in local if not any(len(set(pair) & set(g)) == 1 for g in protecting)}
    core, projected = R.FIRST.project(d, h, union)
    all_mixed = core.all(core.weight(g, range(1, len(g))) for g in marked)
    available_parities = [p for p in (0, 1) if core.both(projected, core.parity(union, p))]
    for value in available_parities:
        desired = core.both(all_mixed, core.parity(union, value))
        assert not core.both(desired, core.negate(projected))
    return {"part_size": len(component), "additional_names": len(component)-len(union), "touching_pairs": len(touches),
            "safe_touching_pairs": len(safe.intersection(touches)), "next_local_pairs": len(local),
            "safe_next_local_pairs": len(safe),
            "admitted_mixed_core_parities": available_parities}


def double(state, names, first):
    birth = R.step("internal double", names[:2], first)
    child, _ = R.write(state, birth)
    return child, names[2:], birth.output


def physical(lone, pilot):
    seed, _ = R.opening() if lone else R.opening(((1, 2),))
    original = R.fresh(39 if lone else 9)
    initial = section(seed, (original,), (original,))
    assert initial["part_size"] == (6 if lone else 12)

    first, remainder, u = double(seed, original, 100)
    ten = section(first, (remainder, u), (remainder, u))
    assert ten["part_size"] == (10 if lone else 16)
    assert ten["safe_next_local_pairs"] == (21 if lone else 36)
    if pilot:
        return {"original": initial, "after_first": ten}

    child_first, a, v = double(first, u, 110)
    after_u = section(child_first, (remainder, a, v), (remainder, a))
    parent_first, r2, v2 = double(first, remainder, 110)
    after_r = section(parent_first, (r2, u, v2), (r2, u))
    assert after_u["part_size"] == after_r["part_size"] == (14 if lone else 20)
    assert after_u["safe_next_local_pairs"] == (27 if lone else 78)
    assert after_r["safe_next_local_pairs"] == (31 if lone else 82)
    connected, receipt = R.attempt(parent_first, R.step("join a surviving parent name to U", (r2[0], u[0]), 120))
    assert connected is not None

    result = {"original": initial, "after_first": ten, "child_acts_first": after_u,
              "parent_acts_first": after_r, "surviving_parent_pair_attachment": receipt}
    if lone:
        cases = Counter()
        for pair in combinations(a + v, 2):
            child, _ = R.write(child_first, R.step("avoid the original four", pair, 120))
            _, _, allowed, parts = regular_menu(child)
            component, = [part for part in parts if set(remainder) <= set(part)]
            assert len(component) in (16, 18)
            bad = sum(len(set(p) & set(remainder)) == 1 for p in allowed if set(p) <= set(component))
            assert bad == 4*(len(component)-4)
            old_a_names = len(set(pair) & set(a))
            cases[old_a_names, len(component)] += 1
        assert sum(cases.values()) == 45
        assert [sum(n for (k, _), n in cases.items() if k == i) for i in range(3)] == [15, 24, 6]
        result["all_draws_avoiding_original_four_from_fourteen"] = [
            {"used_child_four_names": k, "remaining_parent_part_size": size, "count": number}
            for (k, size), number in sorted(cases.items())]
        _, _, allowed, _ = regular_menu(first)
        spectator = min(pair for pair in allowed if not set(pair) & set(remainder + u))
        after_spectator, _ = R.write(first, R.step("act in a separate part", spectator, 130))
        assert section(after_spectator, (remainder, u), (remainder, u)) == ten
        result["separate_draw_preserves_all_marked_counts"] = spectator
    else:
        # Both extra births are in the marked component, but use neither mark.
        after_one, old_four, newborn = double(first, tuple(range(3, 9)), 130)
        cross = R.step("cross on the exterior", (old_four[0], newborn[0]), 140)
        after_two, _ = R.write(after_one, cross)
        waits = [section(s, (remainder, u), (remainder, u)) for s in (after_one, after_two)]
        assert [r["part_size"] for r in waits] == [20, 24]
        assert [r["touching_pairs"] for r in waits] == [145, 185]
        assert all(r["safe_touching_pairs"] == 21 for r in waits)
        assert all(r["admitted_mixed_core_parities"] == [0, 1] for r in waits)
        result["same_part_births_without_touching_either_mark"] = waits
    return result


def run(pilot):
    results = {"exact_arithmetic": arithmetic(), "isolated_six": physical(True, pilot)}
    if not pilot:
        results["six_with_six_outside_names"] = physical(False, False)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
