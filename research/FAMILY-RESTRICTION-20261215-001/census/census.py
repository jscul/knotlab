#!/usr/bin/env python3
"""Exact local tapes, with a shared named suffix at both entrance parities."""

import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations_with_replacement, product
import json
from math import prod
from pathlib import Path
import sys


START = tuple(range(1, 7))
EVEN = (2, 4)
ODD = (1, 3, 5)
MIXED = (1, 2, 3, 4, 5)
ORDINARY = ((1, 2), (3, 7), (4, 13), (5, 6))
SUBSTITUTE = ((1, 2), (3, 4), (5, 6), (7, 13))


def primitive(weight):
    return weight % 2 == 1 or weight in (0, 8)


@lru_cache(maxsize=512)
def project(sizes, rows, marks):
    """Retain a word if a hidden filling satisfies both old relation and primitive."""
    if not rows:
        return frozenset()
    i, j = marks
    remaining = list(sizes)
    remaining[i] -= 1
    remaining[j] -= 1
    missing = set()
    for word in product(*(range(s + 1) for s in remaining)):
        completions = []
        for a, b in product((0, 1), repeat=2):
            old = list(word)
            old[i] += a
            old[j] += b
            if tuple(old) not in rows:
                completions.append(a + b)
        for fresh in range(7):
            if not any(primitive(fresh + count) for count in completions):
                missing.add(word + (fresh,))
    return frozenset(missing)


def expanded_check():
    """Compare the first projected table with the named word calculation."""
    for entrance, weights in enumerate((EVEN, ODD)):
        projected = project((6,), frozenset((w,) for w in weights), (0, 0))
        for word in product((0, 1), repeat=10):
            remainder, issue = sum(word[:4]), sum(word[4:])
            possible = False
            for a, b in product((0, 1), repeat=2):
                possible |= (remainder + a + b) not in weights and primitive(issue + a + b)
            assert ((remainder, issue) in projected) == (not possible)
        assert all(sum(row) % 2 == 1 - entrance for row in projected)


@dataclass(frozen=True)
class Binding:
    groups: tuple
    parity_tables: tuple

    @property
    def keys(self):
        return {name: i for i, group in enumerate(self.groups) for name in group}

    @property
    def sizes(self):
        return tuple(map(len, self.groups))

    @property
    def entrance_support(self):
        return tuple(bool(t) for t in self.parity_tables)

    @property
    def readings(self):
        return tuple(tuple(sorted({row[-1] for row in data})) for data in self.parity_tables)

    @property
    def replaced(self):
        return not self.groups[0]

    def spend(self, pair):
        addresses = self.keys
        a, b = pair
        assert a != b
        kinds = tuple(sorted((addresses[a], addresses[b])))
        tables = tuple(project(self.sizes, data, kinds) for data in self.parity_tables)
        groups = tuple(tuple(n for n in g if n not in pair) for g in self.groups)
        first = 1 + 6 * len(self.groups)
        child = Binding(groups + (tuple(range(first, first + 6)),), tables)
        for entrance, data in enumerate(tables):
            assert all(sum(row) % 2 == (entrance + len(self.groups)) % 2 and row[-1] in MIXED for row in data)
        return child


SEED = Binding((START,), (frozenset((w,) for w in EVEN), frozenset((w,) for w in ODD)))


def representative(groups, roles):
    free = [list(g) for g in groups]
    aliases = 1
    names = []
    for i in roles:
        aliases *= len(free[i])
        if not aliases:
            return (), 0
        names.append(free[i].pop(0))
    return tuple(names), aliases


def pairs(groups):
    for kind in combinations_with_replacement(range(len(groups)), 2):
        names, ways = representative(groups, kind)
        if ways:
            yield tuple(sorted(names)), ways // (2 if kind[0] == kind[1] else 1)


def common(left, right):
    assert len(left.groups) == len(right.groups)
    return tuple(tuple(n for n in a if n in b) for a, b in zip(left.groups, right.groups, strict=True))


def pair_state(tape):
    state = SEED
    for pair in tape:
        state = state.spend(pair)
        assert all(state.entrance_support)
    return state


def controls():
    expanded_check()
    standard = pair_state(ORDINARY).readings
    substitute = pair_state(SUBSTITUTE).readings
    assert standard == (EVEN, MIXED)
    assert substitute == (MIXED, MIXED)
    return dict(ordinary=dict(tape=ORDINARY, weights=standard),
                substitute=dict(tape=SUBSTITUTE, weights=substitute))


@dataclass(frozen=True)
class Path:
    state: Binding
    tape: tuple
    aliases: int


def next_layer(layer):
    following = []
    for path in layer:
        for pair, slots in pairs(path.state.groups):
            after = path.state.spend(pair)
            if any(after.entrance_support):
                following.append(Path(after, path.tape + (pair,), path.aliases * slots))
    return following


def signature(readings):
    value = {(): "empty", EVEN: "even", ODD: "odd", MIXED: "mixed"}
    return "/".join(value.get(weights, str(weights)) for weights in readings)


def singles(layer):
    named = Counter()
    grouped = Counter()
    final = Counter()
    odd_reports = Counter()
    for path in layer:
        support = path.state.entrance_support
        reading = path.state.readings
        categories = ["some_entrance"] + [k for k, ok in zip(("even_entrance", "odd_entrance"), support) if ok]
        if all(support):
            categories.append("both_entrances")
            final[signature(reading)] += path.aliases
            if path.state.replaced:
                categories.append("replacement")
            if reading == (EVEN, MIXED):
                categories.append("copy")
            if reading == (EVEN, EVEN):
                categories.append("suppression")
        if reading[1] == EVEN:
            categories.append("even_output_at_odd_entrance")
        if support[1]:
            odd_reports[signature(((), reading[1])).split("/")[1]] += path.aliases
        for label in categories:
            named[label] += path.aliases
            grouped[label] += 1
    for k in ("replacement", "copy", "suppression", "even_output_at_odd_entrance"):
        named.setdefault(k, 0)
        grouped.setdefault(k, 0)
    return dict(named=dict(named), grouped=dict(grouped), final_both_entrances=dict(sorted(final.items())),
                final_at_odd_entrance=dict(sorted(odd_reports.items())))


def fork(prefix):
    for roles in product(range(len(prefix.state.groups)), repeat=3):
        names, ways = representative(prefix.state.groups, roles)
        if not ways:
            continue
        same, x, y = names
        left_names, right_names = tuple(sorted((same, x))), tuple(sorted((same, y)))
        left, right = prefix.state.spend(left_names), prefix.state.spend(right_names)
        if all(left.entrance_support) and all(right.entrance_support):
            yield (Path(left, prefix.tape + (left_names,), prefix.aliases * ways),
                   Path(right, prefix.tape + (right_names,), prefix.aliases * ways),
                   (same, x, y))


def suffix(left, right, remaining):
    if not remaining:
        yield left, right
        return
    for pair, ways in pairs(common(left.state, right.state)):
        a, b = left.state.spend(pair), right.state.spend(pair)
        if not (all(a.entrance_support) and all(b.entrance_support)):
            continue
        yield from suffix(Path(a, left.tape + (pair,), left.aliases * ways),
                          Path(b, right.tape + (pair,), right.aliases * ways), remaining - 1)


def comparisons(layers, depth):
    total, grouped = Counter(), Counter()
    by_step = []
    changed_readouts = Counter()
    near = None
    for prior in range(depth - 1):
        record = Counter()
        for path in layers[prior]:
            for left, right, roles in fork(path):
                for a, b in suffix(left, right, depth - prior - 1):
                    assert a.aliases == b.aliases
                    assert a.tape[:prior] == b.tape[:prior] and a.tape[prior + 1:] == b.tape[prior + 1:]
                    assert set(a.tape[prior]) & set(b.tape[prior]) == {roles[0]}
                    _, x, y = roles
                    assert x in b.state.keys and y in a.state.keys
                    replace = a.state.replaced and b.state.replaced
                    assert not (replace and (x in START or y in START))
                    ar, br = a.state.readings, b.state.readings
                    categories = ["all"]
                    if replace:
                        categories.append("complete_replacement")
                    if a.state.replaced or b.state.replaced:
                        categories.append("replacement_on_at_least_one")
                    if x in START or y in START:
                        categories.append("changed_partner_old")
                    if ar != br:
                        categories.append("unequal_readouts")
                        changed_readouts[signature(ar) + "→" + signature(br)] += a.aliases
                        if replace:
                            categories.append("unequal_and_replaced")
                            if near is None and ar == (EVEN, MIXED) and br == (MIXED, MIXED):
                                near = dict(copy=a.tape, making_positive=b.tape, old_and_changed=roles,
                                            fork_step=prior + 1, weights=(ar, br))
                    match = ar == (EVEN, MIXED) and br == (EVEN, EVEN)
                    if match:
                        categories.append("copy_vs_suppression")
                    for label in categories:
                        total[label] += a.aliases
                        record[label] += a.aliases
                        grouped[label] += 1
                    if match and replace:
                        witness = dict(copy=a.tape, suppression=b.tape, fork_step=prior + 1,
                                       common_and_partners=roles, both_paid_slots=a.aliases)
                        return dict(named=total, grouped=grouped, by_fork=by_step + [record],
                                    unequal_readouts=changed_readouts, complete=False, witness=witness)
        by_step.append(record)
    assert total["all"] % 2 == 0 and total["complete_replacement"] % 2 == 0
    for k in ("all", "complete_replacement", "copy_vs_suppression", "unequal_readouts", "unequal_and_replaced"):
        total.setdefault(k, 0)
        grouped.setdefault(k, 0)
    return dict(named=total, grouped=grouped, by_fork=by_step, unequal_readouts=changed_readouts,
                complete=True, near_miss=near)


def verify_reached(witness):
    """Verify a qualifying local tape in each of the registered reached states."""
    path = Path(__file__).resolve().parents[2] / "COMBINE-AGAIN-20261215-001" / "census" / "reuse.py"
    spec = spec_from_file_location("combine_again_witness_replay", path)
    reuse = module_from_spec(spec)
    sys.modules[spec.name] = reuse
    spec.loader.exec_module(reuse)

    initial, opening = reuse.A.start()
    initial_price = prod(Fraction(r["named"]) for r in opening)
    checked = {}
    for arm in ("CC", "OO"):
        prepared, early, _ = reuse.original(initial, arm)
        after_q, q_prices = reuse.price_steps(prepared, reuse.STANDARD_TEST, 51)
        to_52 = initial_price * prod(Fraction(r["named"]) for r in early) * Fraction(q_prices["named"])
        labels = {}
        for mode in ("copy", "suppression"):
            tape = tuple(tuple(n + (44 if n <= 6 else 68) for n in pair) for pair in witness[mode])
            after, path_price = reuse.price_steps(after_q, tape, 75)
            assert not set(reuse.P).intersection(after.addresses)
            last = 75 + 6 * (len(tape) - 1)
            issue = tuple(range(last, last + 6))
            next_name = last + 6
            transfer = ((issue[0], issue[1]), (issue[2], next_name),
                        (issue[3], next_name + 6), (issue[4], issue[5]))
            continued, transfer_price = reuse.price_steps(after, transfer, next_name)
            fresh = tuple(range(next_name + 18, next_name + 24))
            reading = reuse.solo(continued, fresh, next_name + 24)
            expected = [0, 1] if arm == "OO" and mode == "copy" else [0]
            assert after.response(issue) == reading["parities"] == expected
            named_through_transfer = to_52 * Fraction(path_price["named"]) * Fraction(transfer_price["named"])
            labels[mode] = dict(named_tape=tape, path=path_price, transferred=transfer_price, solo=reading,
                                named_seed_through_transfer=str(named_through_transfer))
        assert labels["copy"]["solo"]["last_pair"] == labels["suppression"]["solo"]["last_pair"]
        checked[arm] = labels
    return checked


def run(end):
    result = dict(controls=controls(), cuts=[])
    layers = [[Path(SEED, (), 1)]]
    for depth in range(1, end + 1):
        layer = next_layer(layers[-1])
        layers.append(layer)
        count_paths = singles(layer)
        matched = comparisons(layers, depth)
        result["cuts"].append(dict(depth=depth, paths=count_paths, comparisons=matched))
        if "witness" in matched:
            result["witness_replay"] = verify_reached(matched["witness"])
            break
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("end", type=int, choices=range(1, 5), nargs="?", default=4)
    args = parser.parse_args()
    print(json.dumps(run(args.end), indent=2))
