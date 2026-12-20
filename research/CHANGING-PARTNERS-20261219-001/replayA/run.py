"""Exact named controls and a reached common continuation at the class stop."""

import argparse
import json
import sys
import time
from collections import Counter
from fractions import Fraction
from functools import cache, reduce
from itertools import combinations
from operator import xor
from pathlib import Path
from random import Random


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "KEEP-BOTH-20261219-001/replayA"))
from literal_parts import (
    Factor, StateParts, count, ledger, project, require, resources,
    seed_check_and_state, witness, words,
)
from replay import read


def pay_both(actual, rival, pair, label, trace):
    actual_step, rival_step = [], []
    first = require(actual, pair, actual_step, label)
    second = require(rival, pair, rival_step, label)
    assert first == second
    trace.append({"actual": actual_step[0], "rival": rival_step[0]})
    return first


def trial(state, pair):
    steps = []
    state.copy().birth(pair, steps, "trial")
    return steps[0]


def use_odd(state, issue):
    copied, steps = state.copy(), []
    return {"pays": read(copied, issue, steps), "steps": steps}


def opposite_controls():
    def pair(a, sign):
        return Factor.found(words.node(a+1, words.node(a, 1-sign, sign), words.node(a, sign, 1-sign)))

    actual = StateParts((pair(1, 1), pair(3, 1)), 5)
    rival = StateParts((pair(1, 0), pair(3, 0)), 5)
    original = [ledger(start) for start in (actual, rival)]
    trace = []
    v, w = [pay_both(actual, rival, p, "prepared pair", trace) for p in ((1, 2), (3, 4))]
    after_two = [ledger(start) for start in (actual, rival)]
    assert not words.intersect(actual.at(v[0]).root, rival.at(v[0]).root)
    assert not words.intersect(actual.at(w[0]).root, rival.at(w[0]).root)
    tests = [use_odd(start, v) for start in (actual, rival)]
    for p in (v[:2], w[:2]):
        pay_both(actual, rival, p, "prepared common suffix", trace)
    after_four = [ledger(start) for start in (actual, rival)]
    assert overlap(actual, rival) == 0
    assert not tests[0]["pays"] and tests[1]["pays"]
    return {"original": original, "trace": trace, "after_two": after_two, "after_four": after_four,
            "intersection_after_two": 0, "intersection_after_four": 0, "odd_trial": tests}


def reached_start():
    initial, twelve = seed_check_and_state()
    trace = []
    require(initial, (1, 2), trace, "seed birth")
    x = require(initial, (3, 4), trace, "double from seed remainder")
    y = require(initial, (9, 10), trace, "double from initial six")
    for six in (x, y):
        assert read(initial, six, trace)
    actual, rival = initial.copy(), initial.copy()
    starts = []
    for state, pairs in ((actual, ((5, 11), (6, 12))), (rival, ((5, 6), (11, 12)))):
        branch = []
        for pair in pairs:
            require(state, pair, branch, "split test")
        starts.append(branch)
    assert actual.live() == rival.live()
    return actual, rival, {"twelve": twelve, "prefix": trace, "branches": starts,
                            "menus": [ledger(s) for s in (actual, rival)]}


def overlap(actual, rival):
    """Count the literal intersection, joining only factors with shared names."""
    @cache
    def multiply(a, b):
        if not a or not b:
            return 0
        if a == 1 or b == 1:
            return max(a, b)
        if words.nodes[a][0] < words.nodes[b][0]:
            return multiply(b, a)
        n, l, r = words.nodes[a]
        assert n > words.nodes[b][0]
        return words.node(n, multiply(l, b), multiply(r, b))

    assert actual.live() == rival.live()
    pending = set(actual.live())
    common = 1
    while pending:
        combined = {min(pending)}
        while True:
            left = [f for f in actual.factors if combined & f.names]
            right = [f for f in rival.factors if combined & f.names]
            expanded = set().union(*(f.names for f in left+right))
            if expanded == combined:
                break
            combined = expanded
        roots = []
        for factors in (left, right):
            root = 1
            for f in factors:
                root = multiply(root, f.root)
            roots.append(root)
        common *= count(words.intersect(*roots))
        pending -= combined
    multiply.cache_clear()
    return common


def distribution(state, groups):
    """Count the literal missing words at every joint parity profile."""
    slot = {n: 1<<i for i, group in enumerate(groups) for n in group}
    assert set(slot) == state.live() and len(slot) == sum(map(len, groups))
    whole = {0: 1}
    for factor in state.factors:
        @cache
        def profiles(root):
            if root < 2:
                return {0: 1} if root else {}
            name, zero, one = words.nodes[root]
            row = Counter(profiles(zero))
            row.update({k^slot[name]: v for k, v in profiles(one).items()})
            return row

        joint = Counter()
        for a, x in whole.items():
            for b, y in profiles(factor.root).items():
                joint[a^b] += x*y
        whole = joint
        profiles.cache_clear()
    assert sum(whole.values()) == state.missing()
    return whole


def binary_elimination(forms):
    basis = {}
    consistent = True
    for form in forms:
        while form >> 1 and (pivot := form.bit_length()) in basis:
            form ^= basis[pivot]
        if form >> 1:
            basis[form.bit_length()] = form
        elif form == 1:
            consistent = False
    return len(basis), consistent


def restore(actual, initial_states, lineage, trace):
    ones = set().union(*(witness(f.root) for f in actual.factors))
    forms = {n: int(n in ones) for n in actual.live()}
    for i, receipt in reversed(list(enumerate(trace, 1))):
        step = receipt["actual"]
        issue = [forms.pop(n) for n in step["issued"]]
        assert all(not binary_elimination([expr^bit for expr in issue])[1] for bit in (0, 1))
        a, b = step["pair"]
        forms[a] = 1<<i
        forms[b] = forms[a] ^ 1 ^ reduce(xor, issue)
    groups = sorted(sorted(group) for group in lineage.old.values())
    assert set(forms) == initial_states[0].live()
    assert all(len(g)%2 == 0 for g in groups)
    charges = [reduce(xor, [forms[n] for n in group]) for group in groups]
    assert all(charge < 2 for charge in charges)
    expected_dimension = len(forms)-len(groups)
    assert binary_elimination([value & ~1 for value in forms.values()])[0] == expected_dimension
    chosen = sum(v<<i for i, v in enumerate(charges))
    size = 1<<expected_dimension
    compatible = []
    for state in initial_states:
        rows = distribution(state, groups)
        assert rows[chosen] == size
        complete = sorted(k for k, v in rows.items() if v == size)
        compatible.append(complete)
    return {"terminal_witness_ones": sorted(ones), "old_groups": groups, "charges": charges,
            "profile": chosen, "affine_dimension": expected_dimension, "words_in_product": size,
            "all_old_profiles_containing_product": compatible, "mixed_guards_checked": len(trace)}


def menu_delta(a, b):
    left = {n: f.names for f in a.factors for n in f.names}
    right = {n: f.names for f in b.factors for n in f.names}
    assert left.keys() == right.keys()
    verdicts = Counter()
    samples = {}
    for x, y in combinations(sorted(left), 2):
        offered = y in left[x], y in right[x]
        if not any(offered):
            continue
        if all(offered):
            key = "shared_price" if len(left[x]) == len(right[x]) else "different_price"
        else:
            key = "actual_only" if offered[0] else "rival_only"
        verdicts[key] += 1
        if key not in samples:
            samples[key] = [trial(c, (x, y)) for c in (a, b)]
    return {"pair_counts": verdicts, "samples": samples}


class Lineage:
    def __init__(self, state):
        self.old = {n: frozenset({n}) for n in state.live()}
        self.now = {n: n for n in state.live()}
        self.births = Counter()

    def after(self, pair, issue):
        a, b = [self.now.pop(n) for n in pair]
        first, second = sorted((a, b))
        if first != second:
            self.old[first] |= self.old.pop(second)
            self.births[first] += self.births.pop(second, 0)
            self.now = {n: first if k == second else k for n, k in self.now.items()}
        self.now.update((n, first) for n in issue)
        self.births[first] += 1

    def inside(self, factor):
        return Counter(self.now[n] for n in factor.names)

    def deficit_and_price(self, state):
        families = {k: k for k in self.old}
        crossing = Fraction(0)
        for factor in state.factors:
            counts = self.inside(factor)
            merge = {families[k] for k in counts}
            target = min(merge)
            families = {k: target if v in merge else v for k, v in families.items()}
            n = len(factor.names)
            crossing += Fraction(sum(c*(n-c) for c in counts.values()), n-1)
        deficit = len(self.old)-len(set(families.values()))
        eligible = len(self.now)
        price = crossing/eligible
        assert (not deficit) == (not price)
        if deficit:
            assert price >= Fraction(deficit+1, eligible)
        return {"deficit": deficit, "merge_price": str(price), "classes": len(self.old), "eligible": eligible}

    def next_merge(self, actual, random=None):
        if random is not None:
            candidates = [tuple(pair) for f in actual.factors for pair in combinations(sorted(f.names), 2)
                          if self.now[pair[0]] != self.now[pair[1]]]
            return random.choice(candidates)
        for factor in sorted(actual.factors, key=lambda f: (len(f.names), min(f.names))):
            if len(self.inside(factor)) < 2:
                continue
            names = sorted(factor.names)
            for a in names:
                for b in names:
                    if self.now[a] != self.now[b]:
                        return a, b
        raise AssertionError("positive deficit with no pair")


def at_cut(actual, rival):
    remainders = ((7, 8), (13, 14))
    issue_start = actual.fresh-12
    retained = [p[0] for p in remainders] + [issue_start, issue_start+6]
    result = {"remainders": [list(p) for p in remainders], "words": [s.missing() for s in (actual, rival)],
              "intersection": overlap(actual, rival)}
    result["remainders_projection"] = [sorted(project(s, remainders)[0]) for s in (actual, rival)]
    result["trials"] = [[trial(s, pair) for s in (actual, rival)] for pair in
                        (*remainders, *combinations(retained, 2))]
    return result


def reached(maximum=None, order="first"):
    actual, rival, cut = reached_start()
    cut["comparison"] = at_cut(actual, rival)
    cut["delta"] = menu_delta(actual, rival)
    starts = actual.copy(), rival.copy()
    old = actual.live()
    ancestry = Lineage(actual)
    trace = []
    initial = ancestry.deficit_and_price(actual)
    status = initial
    first_equal = None
    opened = actual.fresh-12
    preset = []
    random = None
    if order.startswith("cross"):
        preset = [(7, 8), (13, 14)] + [(opened+i, opened+6+i) for i in range(int(order[-1]))]
    if order.startswith("seed"):
        random = Random(int(order[4:]))
    while status["deficit"] and (maximum is None or len(trace) < maximum):
        payers = preset.pop(0) if preset else ancestry.next_merge(actual, random)
        fresh = pay_both(actual, rival, payers, "merge classes", trace)
        ancestry.after(payers, fresh)
        new_status = ancestry.deficit_and_price(actual)
        assert new_status["deficit"] < status["deficit"]
        trace[-1]["stopping"] = new_status
        status = new_status
        if first_equal is None and {f.root for f in actual.factors} == {f.root for f in rival.factors}:
            first_equal = len(trace)
    row = {"cut": cut, "initial": initial, "trace": trace, "order": order,
           "menus": [ledger(s) for s in (actual, rival)], "intersection": overlap(actual, rival),
           "unspent_old": sorted(old & actual.live()), "stopping": status, "delta": menu_delta(actual, rival),
           "first_literal_equality": first_equal}
    if not status["deficit"]:
        row["restoration"] = restore(actual, starts, ancestry, trace)
        past = []
        for i in range(4):
            group = min((sorted(f.names) for f in actual.factors), key=lambda g: (len(g), g))
            pair = group[:2]
            issue = pay_both(actual, rival, pair, "after first stop", past)
            ancestry.after(pair, issue)
            assert not ancestry.deficit_and_price(actual)["deficit"]
        row["past_stop"] = {"trace": past, "menus": [ledger(s) for s in (actual, rival)],
                            "intersection": overlap(actual, rival), "delta": menu_delta(actual, rival)}
    return row


def swapped_reached():
    actual, _, prefix = reached_start()
    odd = next(f for f in actual.factors if len(f.names) == 22 and f.even_odd[1])
    prep = []
    z = require(actual, (7, 8), prep, "make an independent even six")
    a = require(actual, z[:2], prep, "even-six double")
    b = require(actual, (z[2], a[0]), prep, "grow even component 1")
    c = require(actual, (b[0], a[1]), prep, "grow even component 2")
    d = require(actual, (c[0], b[1]), prep, "grow even component 3")
    even = actual.at(d[0])
    assert len(even.names) == len(odd.names) == 22 and not even.even_odd[1]
    names = sorted(zip(sorted(even.names), sorted(odd.names)))
    mapping = dict(names + [(b, a) for a, b in names])

    @cache
    def rename(root):
        if root < 2:
            return root
        name, zero, one = words.nodes[root]
        return words.node(mapping.get(name, name), rename(zero), rename(one))

    rival = StateParts(tuple(Factor.found(rename(f.root)) for f in actual.factors), actual.fresh)
    initial = [ledger(s) for s in (actual, rival)]
    assert not overlap(actual, rival)
    lineage = Lineage(actual)
    trace = []
    while (status := lineage.deficit_and_price(actual))["deficit"]:
        pair = lineage.next_merge(actual)
        if not trial(rival, pair)["issued"]:
            refusal = [trial(s, pair) for s in (actual, rival)]
            break
        fresh = pay_both(actual, rival, pair, "matched after swapping whole parts", trace)
        lineage.after(pair, fresh)
    else:
        refusal = None
    return {"old_prefix": prefix, "extra_prep": prep, "role_swap": names, "old_menus": initial,
            "initial_intersection": 0, "ending_intersection": overlap(actual, rival),
            "common_trace": trace, "stopping_before_refusal": status, "first_refusal": refusal}


def partitions(names):
    if not names:
        yield ()
    else:
        first, *rest = names
        for count in range(1, len(names), 2):
            for block in combinations(rest, count):
                earlier = (first,)+block
                left = tuple(n for n in rest if n not in block)
                for tail in partitions(left):
                    yield (earlier,)+tail


def widths(remaining, maximum):
    if not remaining:
        yield ()
    else:
        for size in range(2, min(remaining, maximum)+1, 2):
            for tail in widths(remaining-size, size):
                yield (size,)+tail


def panels(names, rng):
    if len(names) == 8:
        return list(partitions(names))
    rows = set()
    for pattern in widths(len(names), len(names)):
        for repetition in range(6):
            order = list(names)
            if repetition:
                rng.shuffle(order)
            row = []
            for size in pattern:
                row.append(tuple(sorted(order[:size])))
                order = order[size:]
            rows.add(tuple(sorted(row)))
    return sorted(rows)


def invariant_score(state, n, rng):
    names = tuple(sorted(state.live()))
    counts = Counter()
    failures = []
    for blocks in panels(names, rng):
        counts["partitions"] += 1
        counts["questions"] += 1<<len(blocks)
        size = 1<<(len(names)-len(blocks))
        valid = [mask for mask, count in distribution(state, blocks).items() if count == size]
        minima = {}
        all_bits = (1<<len(blocks))-1
        for profile in valid:
            remaining = all_bits ^ profile
            restriction = remaining
            while True:
                minima[restriction] = min(profile.bit_count(), minima.get(restriction, len(names)))
                if not restriction:
                    break
                restriction = (restriction-1) & remaining
        counts["feasible_questions"] += len(minima)
        failures.extend({"blocks": blocks, "required_even": mask, "minimum": m}
                        for mask, m in minima.items() if m != n+2)
    return {"names": names, "births": n, "expected_minimum": n+2, "counts": counts,
            "counterexamples": failures}


def invariant_check(maximum):
    seed, _ = seed_check_and_state()
    rng = Random(5161408)
    result = [{"prefix": [], **invariant_score(seed, 0, rng)}]
    for route in (((1, 2), (3, 9), (4, 10)), ((1, 2), (3, 4), (9, 10))):
        state = seed.copy()
        trace = []
        for i, pair in enumerate(route[:maximum], 1):
            require(state, pair, trace, "small invariant panel")
            if i == 1 and route[1] == (3, 4):
                continue
            result.append({"prefix": trace.copy(), **invariant_score(state, i, rng)})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("prepared", "reached", "swapped", "invariant"))
    parser.add_argument("--prefix", type=int)
    parser.add_argument("--order", default="first", choices=("first", "cross2", "cross3", "cross4", "seed1", "seed2"))
    args = parser.parse_args()
    began = time.monotonic()
    if args.mode == "prepared":
        result = opposite_controls()
    elif args.mode == "reached":
        result = reached(args.prefix, args.order)
    elif args.mode == "swapped":
        result = swapped_reached()
    else:
        result = {"panels": invariant_check(3 if args.prefix is None else args.prefix)}
    result["resources"] = resources(began)
    print(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
