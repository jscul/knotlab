"""Independent parity-sector counts and literal checks for two-arm tags."""

import argparse
import importlib.util
import json
import random
from functools import cache
from itertools import count, product
from math import isqrt, prod
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "COMBINE-CHOICES-20261212-001/parity_replay/check.py"
SPEC = importlib.util.spec_from_file_location("parity_comparison", SOURCE)
P = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(P)
R = P.R


@cache
def sectors(size, height):
    """Count final words by effective old parity and whether old mixing is forced."""
    counts = {}
    if height == 0:
        for word in product((0, 1), repeat=size):
            key = (sum(word) % 2, len(set(word)) == 2)
            counts[key] = counts.get(key, 0) + 1
    else:
        assert size in (2, 4, 6)
        child_weights = mixed_terminal(height-1)
        for parities in product((0, 1), repeat=size//2):
            orientations = [((0, 0), (1, 1)) if p else ((0, 1), (1, 0)) for p in parities]
            rows = tuple(sum(pairs, ()) for pairs in product(*orientations))
            old_parity = sum(rows[0]) % 2
            assert all(sum(row) % 2 == old_parity for row in rows)
            forced_mixed = all(len(set(row)) == 2 for row in rows)
            key = (old_parity, forced_mixed)
            counts[key] = counts.get(key, 0) + prod(child_weights[p] for p in parities)
    return counts


@cache
def mixed_terminal(height):
    return tuple(sectors(6, height)[p, True] for p in (0, 1))


@cache
def arm(depth, h):
    if depth == 0:
        return mixed_terminal(h)
    totals = [0, 0]
    for (old_tail, mixed), ways in sectors(4, h).items():
        for q, suffix in enumerate(arm(depth-1, h)):
            if mixed or q == 0:
                totals[old_tail ^ 1 ^ q] += ways*suffix
    return tuple(totals)


@cache
def measure(d, e, h):
    total = 0
    for (root, mixed), ways in sectors(2, h).items():
        for x, y in product((0, 1), repeat=2):
            if root ^ x ^ y == 0 and (mixed or x == 0 or y == 0):
                total += ways*arm(d, h)[x]*arm(e, h)[y]
    return (14+4*(d+e))*3**h, total


def lengths(i, side):
    m = isqrt(i-1)+1
    s = 12*m+12
    d = 2*(i-(m-1)**2-1)+1+side
    assert 1 <= d <= 4*m-2 and d < s-d
    return d, s-d


def decode(observation):
    """Recover a scheduled tag using just size and exact projected word count."""
    width, size_of_missing = observation
    h = 0
    while width % 3 == 0:
        width //= 3
        h += 1
    s, residue = divmod(width-14, 4)
    m, leftover = divmod(s-12, 12)
    assert residue == leftover == 0 and m >= 1
    lo, hi = 1, 4*m-2
    while lo <= hi:
        d = (lo+hi)//2
        _, trial = measure(d, s-d, h)
        if size_of_missing == trial:
            i = (m-1)**2+1+(d-1)//2
            return i, (d-1) % 2, h
        if size_of_missing > trial:
            hi = d-1
        else:
            lo = d+1
    raise AssertionError("No scheduled length division has this count")


def arithmetic(pilot):
    h_limit, s_limit, i_limit = (1, 6, 4) if pilot else (3, 48, 64)
    comparisons = 0
    for h in range(h_limit+1):
        for s in range(2, s_limit+1):
            masses = [measure(d, s-d, h)[1] for d in range(s//2+1)]
            assert all(a > b for a, b in zip(masses, masses[1:]))
            assert all(measure(d, s-d, h) == measure(s-d, d, h) for d in range(s//2+1))
            comparisons += len(masses)-1

    hidden = {}
    for h in range(h_limit+1):
        for i in range(1, i_limit+1):
            for side in (0, 1):
                observation = measure(*lengths(i, side), h)
                assert observation not in hidden
                hidden[observation] = i, side, h
    observations = list(hidden)
    random.Random(441).shuffle(observations)
    for observed in observations:
        assert decode(observed) == hidden[observed]
    return {"maximum_height": h_limit, "maximum_general_length_sum": s_limit,
            "strict_consecutive_count_comparisons": comparisons,
            "maximum_scheduled_occasion": i_limit, "unlabelled_tags_decoded": len(observations),
            "largest_integer_bits": max(mass.bit_length() for _, mass in observations)}


def install(state, root, d, e, fresh):
    def double(at, pair, name):
        born = R.step(name, pair, next(fresh))
        child, _ = R.write(at, born)
        return child, born.output

    state, x = double(state, root[2:4], "start first arm")
    state, y = double(state, root[4:6], "start second arm")
    groups = [root[:2]]
    for start, depth in ((x, d), (y, e)):
        latest = start
        for _ in range(depth):
            groups.append(latest[:2] + latest[4:])
            state, latest = double(state, latest[2:4], "grow terminal")
        groups.append(latest)
    return state, groups


def whole_turn(state, groups, fresh):
    next_groups = []
    for group in groups:
        for i in range(0, len(group), 2):
            step = R.step("complete turn", group[i:i+2], next(fresh))
            state, _ = R.write(state, step)
            next_groups.append(step.output)
    old = {n for group in groups for n in group}
    assert old.isdisjoint(state.live)
    return state, next_groups


def physical_observation(state, groups):
    names = set().union(*map(set, groups))
    d, missing = R.missing_diagram(state)
    local, h = R.FIRST.project(d, missing, names)
    rest, exterior = R.FIRST.project(d, missing, state.live - names)
    assert d.both(local.copy_to(h, d), rest.copy_to(exterior, d)) == missing
    pivot = min(names)
    assert all(R.POLICY.joint(local, h, [(pivot, n)]) for n in names - {pivot})
    return len(names), local.count(h, names)


def separated_controls(pilot):
    opening, _ = R.opening()
    out = []
    for d, e in ((1, 1),) if pilot else ((0, 2), (1, 1), (1, 3), (2, 2)):
        names = count(100, 6)
        state, groups = install(opening, R.fresh(39), d, e, names)
        for h in range(1 if pilot else 2):
            if h:
                state, groups = whole_turn(state, groups, names)
            observation = physical_observation(state, groups)
            assert observation == measure(d, e, h)
            out.append({"lengths": [d, e], "height": h, "part_width": observation[0],
                        "whole_missing_word_count": observation[1]})
    return out


def raw_control():
    state, resources, _ = P.opening(0)
    plan = P.make_plan(resources, 1)
    state, _ = P.consecutive(state, plan.pre)
    pairs = ((1, 3), (2, 2))
    roles = []
    for v, (d, e) in enumerate(pairs):
        state, groups = install(state, plan.pre[10+v].output, d, e, count(5000+1000*v, 6))
        roles.append(groups)

    reports = []
    for x in (0, 1):
        paid, proposal = P.choose(state, plan.input_pair, x, free=True)
        disabled = physical_observation(paid, roles[1-x])
        assert disabled == measure(*pairs[1-x], 0)

        d, h = R.missing_diagram(paid)
        reader = R.FIRST.READER
        parts = reader.components(paid.live, reader.meeting_pairs(d, h, paid.live))
        active = set().union(*map(set, roles[x]))
        larger, = [part for part in parts if active <= set(part)]
        assert len(larger) > len(active)

        after, receipts = P.copy_values(paid, plan, 0, x, reverse_check=False)
        assert physical_observation(after, roles[1-x]) == disabled
        assert all(n not in after.live for n in roles[x][0])
        reports.append({"raw_value": x, "offers": proposal["observed"], "detached_side": 1-x,
                        "width_and_mass": disabled, "active_part_size_before_both_uses": len(larger),
                        "actual_deliveries": [r["paid"] for r in receipts[1::2]]})
    return reports


def suffix_check():
    def tagged(ones):
        observations = []
        for i in range(1, 17):
            # First cleanup immediately, then successive dates 2i+2.
            h = ((16+2)//(i+2)).bit_length()
            observations.append(measure(*lengths(i, int(i not in ones)), h))
        return observations

    left, right = tagged({10, 11}), tagged({12, 13})
    assert sorted(w for w, _ in left) == sorted(w for w, _ in right)
    assert set(left) != set(right)
    recovered = []
    for seq in (left, right):
        seen = {i: 1-side for i, side, _ in map(decode, reversed(seq))}
        recovered.append([i for i in sorted(seen) if seen[i]])
    assert recovered == [[10, 11], [12, 13]]

    def reports(ones):
        r = [0]
        for i in range(1, 23):
            returned = r[(i-2)//2] if i >= 4 and i % 2 == 0 else 0
            r.append(r[-1] ^ int(i in ones) ^ returned)
        return r

    tails = [reports(ones)[17:] for ones in recovered]
    assert tails == [[0, 0, 0, 0, 0, 1], [0, 0, 0, 0, 0, 0]]
    return {"width_multisets_equal": True, "width_and_count_multisets_equal": False,
            "recovered_raw_one_positions": recovered, "relative_zero_future_reports": tails,
            "first_different_future_report": 22}


def run(pilot):
    result = {"exact_arithmetic": arithmetic(pilot), "physical_isolated_controls": separated_controls(pilot)}
    if not pilot:
        result.update(raw_choice_controls=raw_control(), sixteen_suffix=suffix_check())
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
