#!/usr/bin/env python3
"""Exact named and origin-record prices from the eight-name seed."""

import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from functools import cached_property, lru_cache
from itertools import combinations_with_replacement, product
import json
from math import comb, prod
from pathlib import Path
import sys


PREDECESSOR = Path(__file__).resolve().parents[2] / "FREE-PERMISSION-20261215-001" / "census"
sys.path.insert(0, str(PREDECESSOR))
from check import Named, Table, old_support


TAPE = ((1, 2), (3, 9), (4, 10))
INITIAL_GROUPS = ((5, 6, 7, 8), (11, 12, 13, 14), tuple(range(15, 21)), tuple(range(21, 27)))
RECEIVERS = ((15, 16), (17, 18))
SOURCE_ISSUES = (tuple(range(39, 45)), tuple(range(45, 51)))


def shift(row, changes):
    copy = list(row)
    for index, delta in changes:
        copy[index] += delta
    return tuple(copy)


def weight_exteriors(source, payer_pairs):
    marked = tuple(source.axis[n] for pair in payer_pairs for n in pair)
    sizes = tuple(len(g) - marked.count(k) for k, g in enumerate(source.groups))
    fillings = [tuple(zip(marked, (b for value in fill for b in (value, value))))
                for fill in product((0, 1), repeat=len(payer_pairs))]
    return sum(prod(comb(s, w) for s, w in zip(sizes, row))
               for row in product(*(range(s + 1) for s in sizes))
               if all(shift(row, fill) in source.table.missing for fill in fillings))


def swapped_word(source, pair):
    """A literal missing word that is admitted after swapping, or None."""
    i, j = (source.axis[n] for n in pair)
    if i == j:
        return None
    sizes = source.table.sizes
    for row in sorted(source.table.missing):
        for delta in (-1, 1):
            candidate = shift(row, ((i, delta), (j, -delta)))
            if not (0 <= candidate[i] <= sizes[i] and 0 <= candidate[j] <= sizes[j]):
                continue
            if candidate in source.table.missing:
                continue
            before_bits = tuple(int(d == -1) for d in (delta, -delta))
            fixed = dict(zip(pair, before_bits))
            ones = []
            for group, weight in zip(source.groups, row):
                n_fixed = sum(fixed.get(n, 0) for n in group)
                ones.extend(n for n in group if fixed.get(n, 0))
                ones.extend([n for n in group if n not in fixed][:weight - n_fixed])
            return sorted(ones)
    return None


@dataclass(frozen=True)
class Menu:
    groups: tuple
    degrees: tuple
    offers: tuple

    @cached_property
    def eligible(self):
        return sum(len(g) for g, d in zip(self.groups, self.degrees) if d)

    @cached_property
    def axes(self):
        return {name: i for i, group in enumerate(self.groups) for name in group}

    @cached_property
    def chances(self):
        return {(i, j): ((Fraction(1, self.degrees[i]) + Fraction(1, self.degrees[j]))
                         / self.eligible, slots) for i, j, slots in self.offers}

    def record(self, pair, origin=None):
        axes = tuple(sorted(self.axes[n] for n in pair))
        if origin is None:
            rate, match = self.chances.get(axes, (Fraction(), 0))
            slots = int(bool(match))
            raw_aliases = int(bool(match))
        else:
            labels, tokens = origin
            # Each living birth group has one origin. No previously chosen
            # payer name is a condition of this match.
            assert all(len({labels.get(n) for n in group}) == 1 for group in self.groups if group)
            matches = [(a, b) for a, b in self.chances
                       if sorted((labels.get(self.groups[a][0], -1),
                                  labels.get(self.groups[b][0], -1))) == list(tokens)]
            assert matches == ([axes] if axes in self.chances else [])
            rate, slots = self.chances.get(axes, (Fraction(), 0))
            raw_aliases = len(matches)
        histogram = Counter()
        for names, degree in zip(self.groups, self.degrees):
            if names:
                histogram[degree] += len(names)
        return rate * slots, dict(
            pair=pair, eligible=self.eligible,
            partners=[self.degrees[i] for i in axes],
            offered_named=sum(m for _, _, m in self.offers),
            degree_histogram=dict(sorted(histogram.items())),
            matching_alias_types=raw_aliases, matching_slots=slots,
            price=str(rate * slots), stop=str(Fraction(int(not self.eligible))),
        )


def make_menu(groups, offered):
    sizes = tuple(map(len, groups))
    degree = [0] * len(groups)
    offers = []
    for i, j in combinations_with_replacement(range(len(groups)), 2):
        slots = comb(sizes[i], 2) if i == j else sizes[i] * sizes[j]
        if not slots or not offered(i, j):
            continue
        offers.append((i, j, slots))
        degree[i] += sizes[j] - (i == j)
        if i != j:
            degree[j] += sizes[i]
    menu = Menu(groups, tuple(degree), tuple(offers))
    assert sum(n * d for n, d in zip(sizes, degree)) == 2 * sum(m for _, _, m in offers)
    assert sum(rate * slots for rate, slots in menu.chances.values()) == bool(menu.eligible)
    return menu


def direct_menu(state):
    return make_menu(state.groups, lambda i, j: any(old_support(state.table, i, j)))


@lru_cache(maxsize=128)
def one_flip(before, after, index):
    return any(shift(row, ((index, sign),)) in after.missing
               for row in before.missing for sign in (-1, 1))


@dataclass(frozen=True)
class Factorization:
    outside: tuple
    sectors: frozenset
    families: tuple

    @cached_property
    def groups(self):
        return self.outside + self.families[0][0].groups + self.families[1][0].groups

    @cached_property
    def roles(self):
        return (tuple((-1, i) for i in range(len(self.outside))) +
                tuple((f, i) for f, states in enumerate(self.families)
                      for i in range(len(states[0].groups))))

    @cached_property
    def menu(self):
        n = len(self.outside)
        outside_table = Table(tuple(map(len, self.outside)) + (1, 1), self.sectors)

        def offered(i, j):
            a, x = self.roles[i]
            b, y = self.roles[j]
            if a == b == -1:
                return any(old_support(outside_table, x, y))
            if a == b:
                return any(any(old_support(self.families[a][bit].table, x, y))
                           for bit in {sector[n + a] for sector in self.sectors})
            for sector in self.sectors:
                changes = []
                for family, role in ((a, x), (b, y)):
                    if family < 0:
                        continue
                    axis = n + family
                    bit = sector[axis]
                    local = self.families[family]
                    if not one_flip(local[bit].table, local[1 - bit].table, role):
                        break
                    changes.append((axis, 1 - 2 * bit))
                else:
                    exteriors = (((x, -1),), ((x, 1),)) if a < 0 else ((),)
                    if any(shift(sector, changes + list(outside)) in self.sectors
                           for outside in exteriors):
                        return True
            return False

        return make_menu(self.groups, offered)

    def as_literal(self):
        rows = frozenset(s[:-2] + left + right for s in self.sectors
                         for left, right in product(self.families[0][s[-2]].table.missing,
                                                    self.families[1][s[-1]].table.missing))
        return Named(self.groups, Table(tuple(map(len, self.groups)), rows))

    def spend(self, family, pair, first):
        families = list(self.families)
        families[family] = tuple(table.payment(pair, first) for table in families[family])
        relevant = tuple(bool(table.table.missing) for table in families[family])
        available = frozenset(row for row in self.sectors if relevant[row[len(self.outside) + family]])
        return Factorization(self.outside, available, tuple(families))


def factor(literal):
    assert literal.groups[-2:] == SOURCE_ISSUES
    sectors = frozenset(row[:-2] + (row[-2] % 2, row[-1] % 2) for row in literal.table.missing)
    families = tuple(tuple(Named((issue,), Table((6,), frozenset(
        (w,) for w in range(1, 6) if w % 2 == bit))) for bit in (0, 1)) for issue in SOURCE_ISSUES)
    result = Factorization(literal.groups[:-2], sectors, families)
    assert result.as_literal() == literal
    assert result.menu == direct_menu(literal)
    return result


def named_payment(state, pair, first):
    price, receipt = direct_menu(state).record(pair)
    assert price
    after = state.payment(pair, first)
    assert after.table.missing
    return after, receipt


def start():
    state = Named((tuple(range(1, 9)),), Table((8,), frozenset((w,) for w in (2, 4, 6))))
    receipt = []
    for k, payer in enumerate(TAPE):
        state, record = named_payment(state, payer, 9 + 6 * k)
        receipt.append(record)
    expected = frozenset(row for row in product(range(1, 4), range(1, 4), range(1, 6), range(1, 6))
                         if sum(row) % 2)
    assert state.groups == INITIAL_GROUPS and state.table.missing == expected
    return state, receipt


def prepare(state, arm, order):
    choice = dict(X=(5, 19 if arm[0] == "C" else 21), Y=(11, 20 if arm[1] == "C" else 22))
    test_name = dict(X=15, Y=17)
    receipts = {}
    question = {}
    choices_price = Fraction(1)
    for k, label in enumerate(order):
        payer_pair = choice[label]
        mark = (payer_pair[1], test_name[label])
        comparison = swapped_word(state, mark)
        question[label] = dict(marked=mark, preserving=comparison is None,
                               missing_before_only_ones=comparison,
                               payer_swap_preserving=swapped_word(state, payer_pair) is None)
        assert (comparison is None) == (arm["XY".index(label)] == "C")
        state, receipt = named_payment(state, payer_pair, 27 + 6 * k)
        receipts[label] = receipt
        choices_price *= Fraction(receipt["price"])
    post_choice_groups = state.groups
    mixed = tuple(range(1, len(g)) for g in post_choice_groups)
    assert state.table.missing == frozenset(row for row in product(*mixed) if sum(row) % 2)
    assert all(n in state.axis for pair in RECEIVERS for n in pair)
    companions = [n for n in (19, 20) if n in state.axis]
    counts = [weight_exteriors(state, pairlist) for pairlist in
              ((RECEIVERS[0],), (RECEIVERS[1],), RECEIVERS)]
    assert all(counts[:2])
    assert bool(counts[2]) == (len(companions) == 2)
    pay_receipts = []
    receivers_price = Fraction(1)
    for payer, issue in zip(RECEIVERS, SOURCE_ISSUES):
        state, receipt = named_payment(state, payer, issue[0])
        pay_receipts.append(receipt)
        receivers_price *= Fraction(receipt["price"])
    result = factor(state)
    sector_count = Counter(str(s[-2:]) for s in result.sectors)
    assert bool(sector_count["(1, 1)"]) == bool(counts[2])
    return result, dict(order=order, question=question, earlier_receipts=receipts,
                        receivers=pay_receipts, complete_equal_exteriors=counts,
                        post_choice_groups=post_choice_groups, companions=companions,
                        sector_count=dict(sorted(sector_count.items())),
                        from_20_choices_price=str(choices_price), receivers_price=str(receivers_price),
                        from_20_named_price=str(choices_price * receivers_price))


def test_tape(family, first, mode="full"):
    source = SOURCE_ISSUES[family]
    e, f, g, h = (first + 6 * k for k in range(4))
    prefix = ((family, source[:2], e), (family, source[2:4], f), (family, (source[4], e), g))
    pair = (source[5], e + 1 if mode == "replace" else f)
    return prefix if mode == "withhold" else prefix + ((family, pair, h),)


def price_record(state, tape, *, literal_prefix=0):
    origin = {n: f for f, g in enumerate(SOURCE_ISSUES) for n in g}
    receipts = []
    running = Fraction(1)
    alternatives = Fraction()
    stops = Fraction()
    for k, (family, pair, first) in enumerate(tape):
        if k < literal_prefix:
            assert direct_menu(state.as_literal()) == state.menu
        token_pair = tuple(sorted(origin[n] for n in pair))
        rate, receipt = state.menu.record(pair, origin=(origin, token_pair))
        after = state.spend(family, pair, first)
        assert bool(rate) == bool(after.sectors)
        receipt.update(prefix=str(running), source_tokens=token_pair, issue=first,
                       before_sectors=len(state.sectors), after_sectors=len(after.sectors))
        receipts.append(receipt)
        if not state.menu.eligible:
            stops += running
        else:
            alternatives += running * (1 - rate)
        running *= rate
        if not rate:
            assert k == len(tape) - 1
            break
        origin.update((n, k + 2) for n in range(first, first + 6))
        state = after
    assert running + alternatives + stops == 1
    return dict(price=str(running), stopped=str(stops), other_draw=str(alternatives), steps=receipts)


def verify_producer_match(a, b):
    """Same roles on the two orderings, swapping only the X and Y issues."""
    mapping = (0, 1, 2, 3, 5, 4)
    assert all(tuple(map(len, a.outside))[i] == tuple(map(len, b.outside))[j]
               for i, j in enumerate(mapping))
    assert {tuple(row[i] for i in mapping) + row[-2:] for row in a.sectors} == b.sectors
    assert a.families == b.families


def verify_alias_counts(records, joint):
    # Independent count by available unspent slots for each prescribed origin.
    block = [comb(6, 2), comb(4, 2), 2 * 6, 6]
    expected = dict(first_only=block, second_only=block,
                    both=block + block[:3] + [block[-1] * joint],
                    withhold=block[:3] + block,
                    replace=block[:3] + [5] + block)
    for name, record in records.items():
        assert [step["matching_slots"] for step in record["steps"]] == expected[name]


def run(pilot):
    state, opening = start()
    result = dict(opening=opening, arms={})
    seed_price = prod(Fraction(r["price"]) for r in opening)
    result["seed_to_opening"] = str(seed_price)
    if pilot:
        prepared, previous = prepare(state, "CC", "XY")
        return dict(opening=opening, preparation=previous,
                    first_two=price_record(prepared, test_tape(0, 51)[:2], literal_prefix=2))
    for arm in ("CC", "CO", "OC", "OO"):
        checked = []
        for order in ("XY", "YX"):
            ready, prior = prepare(state, arm, order)
            c, u = test_tape(0, 51), test_tape(1, 75)
            records = dict(
                first_only=price_record(ready, c, literal_prefix=1),
                second_only=price_record(ready, test_tape(1, 51), literal_prefix=1),
                both=price_record(ready, c + u),
                withhold=price_record(ready, c[:3] + test_tape(1, 69)),
                replace=price_record(ready, test_tape(0, 51, "replace") + u),
            )
            assert all(Fraction(records[name]["price"]) for name in
                       ("first_only", "second_only", "withhold", "replace"))
            assert bool(Fraction(records["both"]["price"])) == (arm == "OO")
            assert all(Fraction(r["steps"][-1]["prefix"]) > 0 for r in records.values())
            assert records["both"]["steps"][-1]["pair"] == (50, 81)
            assert records["both"]["steps"][-1]["eligible"] > 0
            assert all(records["both"]["steps"][-1]["partners"])
            assert all(not Fraction(r["stopped"]) for r in records.values())
            earlier_issues = set(range(27, 39))
            assert all(not earlier_issues.intersection(step["pair"])
                       for record in records.values() for step in record["steps"])
            verify_alias_counts(records, arm == "OO")
            common = Fraction(prior["from_20_named_price"])
            result["arms"][arm + "-" + order] = dict(
                preparation=prior, records=records,
                from_seed_named_and_both=str(seed_price * common * Fraction(records["both"]["price"])),
            )
            checked.append(ready)
        verify_producer_match(*checked)
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--pilot", action="store_true")
    mode = cli.parse_args()
    print(json.dumps(run(mode.pilot), indent=2) if mode.pilot
          else json.dumps(run(mode.pilot), separators=(",", ":")))
