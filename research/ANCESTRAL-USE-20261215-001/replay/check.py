#!/usr/bin/env python3
"""Independent exact parity-kernel replay of the common output and its use."""

import argparse
from dataclasses import dataclass
from fractions import Fraction
from functools import cached_property
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations_with_replacement, product
from math import comb, prod
import json
from pathlib import Path
import sys


SOURCE = Path(__file__).resolve().parents[2] / "FAMILY-RESTRICTION-20261215-001" / "census" / "census.py"
SPEC = spec_from_file_location("prior_local_literal_projection", SOURCE)
LOCAL = module_from_spec(SPEC)
sys.modules[SPEC.name] = LOCAL
SPEC.loader.exec_module(LOCAL)

NEGATIVE = ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8))
SEED = (tuple(range(1, 9)),)
ALTERNATIVES = ("cross", "within")


def named_birth(name):
    return 0 if name <= 8 else 1 + (name - 9) // 6


def initial_six(parity):
    return frozenset((w,) for w in range(1, 6) if w % 2 == parity)


@dataclass(frozen=True)
class Factor:
    parity_variables: tuple
    groups: tuple
    rows: dict

    @cached_property
    def roles(self):
        return {n: i for i, group in enumerate(self.groups) for n in group}

    @cached_property
    def sizes(self):
        return tuple(map(len, self.groups))

    def table(self, values):
        return self.rows.get(tuple(values[k] for k in self.parity_variables), frozenset())

    def payment(self, pair, first):
        axes = tuple(sorted(self.roles[n] for n in pair))
        rows = {key: LOCAL.project(self.sizes, table, axes) for key, table in self.rows.items()}
        groups = tuple(tuple(n for n in g if n not in pair) for g in self.groups)
        after = Factor(self.parity_variables, groups + (tuple(range(first, first + 6)),), rows)
        return after


def accepts_flip(before, after, sizes, axes):
    if not axes:
        return not before.isdisjoint(after)
    if len(axes) == 2 and axes[0] == axes[1]:
        i = axes[0]
        if any(0 < r[i] < sizes[i] and r in after for r in before):
            return True
        changes = (((i, -2),), ((i, 2),))
    else:
        changes = tuple(tuple(zip(axes, signs)) for signs in product((-1, 1), repeat=len(axes)))
    for row in before:
        for change in changes:
            new = list(row)
            for axis, delta in change:
                new[axis] += delta
            if tuple(new) in after:
                return True
    return False


@dataclass(frozen=True)
class State:
    factors: tuple
    variables: int

    @cached_property
    def sectors(self):
        return tuple(q for q in product((0, 1), repeat=self.variables)
                     if all(f.table(q) for f in self.factors))

    @cached_property
    def names(self):
        return {n: (i, j) for i, factor in enumerate(self.factors)
                for j, group in enumerate(factor.groups) for n in group}

    @cached_property
    def eligible_groups(self):
        return tuple((i, j) for i, f in enumerate(self.factors) for j, group in enumerate(f.groups) if group)

    @cached_property
    def menu(self):
        cached = {}

        def can_change(f, axes, a, b):
            piece = self.factors[f]
            old = tuple(a[k] for k in piece.parity_variables)
            new = tuple(b[k] for k in piece.parity_variables)
            key = f, axes, old, new
            if key not in cached:
                cached[key] = accepts_flip(piece.rows[old], piece.rows[new], piece.sizes, axes)
            return cached[key]

        legal = set()
        for x, y in combinations_with_replacement(self.eligible_groups, 2):
            fx, i = x
            fy, j = y
            if x == y and self.factors[fx].sizes[i] < 2:
                continue
            modified = tuple(tuple(axis for piece, axis in (x, y) if piece == f)
                             for f in range(len(self.factors)))
            if any(all(can_change(f, marks, p, q) for f, marks in enumerate(modified))
                   for p, q in combinations_with_replacement(self.sectors, 2)):
                legal.add((x, y))
        names = tuple(sorted(self.names))
        return {a: tuple(b for b in names if a != b and tuple(sorted((self.names[a], self.names[b]))) in legal)
                for a in names}

    def pay(self, pair, first):
        i = self.names[pair[0]][0]
        assert self.names[pair[1]][0] == i
        factor = self.factors[i].payment(pair, first)
        return State(self.factors[:i] + (factor,) + self.factors[i + 1:], self.variables)

    def conditional_words(self, part):
        """Count the union of parity-indexed product projections exactly."""
        addresses = {self.names[n] for n in part}
        projections = []
        parities = set()
        for values in self.sectors:
            key = []
            sums = {0}
            for f, piece in enumerate(self.factors):
                i = tuple(j for j in range(len(piece.groups)) if (f, j) in addresses)
                assert all(set(piece.groups[j]) <= part for j in i)
                sizes = tuple(piece.sizes[j] for j in i)
                rows = frozenset(tuple(row[j] for j in i) for row in piece.table(values))
                key.append((sizes, rows))
                sums = {p ^ (sum(row) % 2) for p in sums for row in rows}
            key = tuple(key)
            if key not in projections:
                projections.append(key)
            parities |= sums
        count = 0
        for mask in range(1, 1 << len(projections)):
            selected = [projection for i, projection in enumerate(projections) if mask & (1 << i)]
            component = []
            for parts in zip(*selected, strict=True):
                sizes = parts[0][0]
                rows = frozenset.intersection(*(r for _, r in parts))
                component.append(sum(prod(comb(s, w) for s, w in zip(sizes, row, strict=True)) for row in rows))
            count += (1 if len(selected) % 2 else -1) * prod(component)
        return count, sorted(parities)

    @cached_property
    def permanent_parts(self):
        remaining = set(self.names)
        parts = []
        for name, partners in self.menu.items():
            if name not in remaining:
                continue
            members = {name, *partners}
            assert members <= remaining
            assert all(set(self.menu[n]) == members - {n} for n in members)
            remaining -= members
            words, parity = self.conditional_words(members)
            assert len(parity) == 1
            parts.append(dict(names=sorted(members), parity=parity[0], words=words))
        count, _ = self.conditional_words(set(self.names))
        assert prod(p["words"] for p in parts) == count
        return parts

    def prices(self, pair):
        a, b = pair
        n = sum(bool(ns) for ns in self.menu.values())
        degrees = tuple(len(self.menu[p]) for p in pair)
        legal = [(x, y) for x, ys in self.menu.items() for y in ys if x < y]
        def rate(x, y):
            return (Fraction(1, len(self.menu[x])) + Fraction(1, len(self.menu[y]))) / n
        histogram = {}
        weighted = Fraction()
        aliases, origin_price = 0, Fraction()
        origin = tuple(sorted(map(named_birth, pair)))
        for x, y in legal:
            w = rate(x, y)
            weighted += w
            if tuple(sorted(map(named_birth, (x, y)))) == origin:
                aliases += 1
                origin_price += w
        for ys in self.menu.values():
            histogram[len(ys)] = histogram.get(len(ys), 0) + 1
        assert weighted == bool(n)
        named_price = rate(a, b) if b in self.menu[a] else Fraction()
        assert origin_price == aliases * named_price
        return dict(pair=pair, birth_pair=origin, named=str(named_price), origin=str(origin_price),
                    slots=aliases, eligible=n, degrees=degrees, all_offers=len(legal),
                    histogram=histogram, stop=str(int(not n)))

    def freeze_issue(self):
        active = self.factors[-1]
        assert active.parity_variables == (self.variables - 1,)
        new = {}
        for b, c in product((0, 1), repeat=2):
            old = active.rows[(b,)]
            projected = frozenset(row[:-1] for row in old if row[-1] % 2 == c)
            reconstructed = {rest + word for rest in projected for word in initial_six(c)}
            assert reconstructed == {row for row in old if row[-1] % 2 == c}
            new[b, c] = projected
        tail = Factor((self.variables - 1, self.variables), active.groups[:-1], new)
        child = Factor((self.variables,), (active.groups[-1],), {(b,): initial_six(b) for b in (0, 1)})
        return State(self.factors[:-1] + (tail, child), self.variables + 1)


def pivot_opening(before, names):
    source, = before.factors
    axis = source.roles[names[0]]
    assert source.groups[axis] == names
    exterior = tuple(g for k, g in enumerate(source.groups) if k != axis)
    table = source.rows[()]
    sections = {(b,): frozenset(row[:axis] + row[axis + 1:] for row in table if row[axis] % 2 == b)
                for b in (0, 1)}
    substitute = {row[:axis] + (w,) + row[axis:] for (b,), ext in sections.items()
                  for row in ext for w, in initial_six(b)}
    assert substitute == table
    old = Factor((0,), exterior, sections)
    active = Factor((0,), (names,), {(b,): initial_six(b) for b in (0, 1)})
    after = State((old, active), 1)
    assert before.menu == after.menu
    return after


def pay(state, pair, next_name):
    record = state.prices(pair)
    assert record["stop"] == "0"
    record["issued_start"] = next_name
    record["parts"] = state.permanent_parts
    result = state.pay(pair, next_name)
    assert bool(result.sectors) == bool(Fraction(record["named"]))
    return result, record


def opening(label):
    seed = State((Factor((), SEED, {(): frozenset((w,) for w in (2, 4, 6))}),), 0)
    tape = NEGATIVE if label == "released_even" else NEGATIVE[:1]
    rows = []
    for k, pair in enumerate(tape):
        seed, record = pay(seed, pair, 9 + 6 * k)
        assert seed.sectors
        rows.append(record)
    first = 39 if label == "released_even" else 9
    six = tuple(range(first, first + 6))
    ready = pivot_opening(seed, six)
    assert set(q[-1] for q in ready.sectors) == ({0} if label == "released_even" else {0, 1})
    return ready, six, 9 + 6 * len(tape), rows


def fork(state, first, second):
    choices = {"cross": state.prices((first, second)),
               "within_first": state.prices((first, first + 1)),
               "within_second": state.prices((second, second + 1))}
    assert [v["slots"] for v in choices.values()] == [36, 15, 15]
    for table in state.factors[-1].rows.values():
        assert {row[:-2] + (row[-1], row[-2]) for row in table} == table
    assert len({v["named"] for v in choices.values()}) == 1
    named = Fraction(choices["cross"]["named"])
    cross = Fraction(choices["cross"]["origin"])
    within = Fraction(choices["within_first"]["origin"])
    alternative = Fraction(choices["within_second"]["origin"])
    assert cross / (cross + within) == Fraction(12, 17)
    assert cross / (cross + within + alternative) == Fraction(6, 11)
    assert named / (named + Fraction(choices["within_first"]["named"])) == Fraction(1, 2)
    return dict(choices=choices, conditional_cross_among_two_named="1/2",
                conditional_cross_among_two_origins="12/17",
                conditional_cross_among_all_three_origins="6/11")


def verify_kernel(active, choice):
    """Check each whole section against its four-payment formula."""
    indices = [k for k, group in enumerate(active.groups) if group]
    sizes = tuple(active.sizes[k] for k in indices)
    assert sizes == ((5, 5, 6, 6) if choice == "cross" else (4, 6, 6, 6))
    for (b,), rows in active.rows.items():
        current = {tuple(row[k] for k in indices) for row in rows}
        expected = set()
        for a, e, c, out in product(*(range(n + 1) for n in sizes)):
            if (a + e + c + out) % 2 != b or not (0 < e < sizes[1] and 0 < c < 6 and 0 < out < 6):
                continue
            if choice == "cross":
                valid = 0 < a < 5 and (b or out % 2 == 0)
            else:
                valid = (0 < a < 4 or c % 2 == 0) and (b or out % 2 == 0 or e % 2 == 0)
            if valid:
                expected.add((a, e, c, out))
        assert current == expected


def round_once(state, source, first, choice):
    layer = []
    alternatives = None
    selected = (first, first + 6 if choice == "cross" else first + 1)
    for j, pair in enumerate((source[:2], source[2:4], selected, source[4:])):
        if j == 2:
            alternatives = fork(state, first, first + 6)
        state, record = pay(state, pair, first + 6 * j)
        assert state.sectors
        layer.append(record)
    verify_kernel(state.factors[-1], choice)
    state = state.freeze_issue()
    local_support = {str(b): sorted(c for c in (0, 1) if state.factors[-2].rows[b, c]) for b in (0, 1)}
    assert local_support == ({"0": [0], "1": [0, 1]} if choice == "cross" else {"0": [0, 1], "1": [0, 1]})
    return state, dict(steps=layer, choice=choice, fork=alternatives, local_support=local_support,
                       output_parities=sorted({q[-1] for q in state.sectors}))


def records(ready, source, next_name, opening_receipt, choices):
    state = ready
    rounds = []
    for choice in choices:
        state, segment = round_once(state, source, next_name, choice)
        rounds.append(segment)
        source = tuple(range(next_name + 18, next_name + 24))
        next_name += 24
    end = []
    predicted = 1 in rounds[-1]["output_parities"]
    for k, pair in enumerate((source[:2], source[2:4], (source[4], next_name), (source[5], next_name + 6))):
        assert all(n in state.names for n in pair)
        state, rec = pay(state, pair, next_name + 6 * k)
        end.append(rec)
        assert bool(Fraction(rec["named"])) == (k < 3 or predicted)
    assert all(end[-1]["degrees"])
    actual = [r for span in rounds for r in span["steps"]] + end
    prefix, departed = {k: Fraction(1) for k in ("named", "origin")}, {k: Fraction() for k in ("named", "origin")}
    for rec in actual:
        for field in prefix:
            next_rate = Fraction(rec[field])
            rec[f"{field}_prefix_from_opening"] = str(prefix[field])
            departed[field] += prefix[field] * (1 - next_rate)
            prefix[field] *= next_rate
    assert all(prefix[k] + departed[k] == 1 for k in prefix)
    seed_named = prod(Fraction(r["named"]) for r in opening_receipt)
    return dict(rounds=rounds, observer=end, origin_and_named={k: str(v) for k, v in prefix.items()},
                departures={k: str(v) for k, v in departed.items()},
                from_seed_named_preparation={k: str(seed_named * v) for k, v in prefix.items()})


def run(pilot):
    result = {}
    for label in (("released_even",) if pilot else ("released_even", "coupled_positive")):
        state, source, first, tape = opening(label)
        paths = (("cross", "within"),) if pilot else product(ALTERNATIVES, repeat=2)
        report = dict(source=source, seed_steps=tape, opening_parts=state.permanent_parts, paths={})
        for choices in paths:
            report["paths"]["/".join(choices)] = records(state, source, first, tape, choices)
        result[label] = report
    return result


if __name__ == "__main__":
    parse = argparse.ArgumentParser()
    parse.add_argument("--pilot", action="store_true")
    args = parse.parse_args()
    print(json.dumps(run(args.pilot), indent=2 if args.pilot else None))
