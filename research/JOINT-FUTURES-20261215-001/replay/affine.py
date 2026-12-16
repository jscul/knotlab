#!/usr/bin/env python3
"""Exact affine completion check and matched-origin search through a fixed cut."""

import argparse
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations_with_replacement
import json
from math import comb


CONTROL = ((1, 2), (3, 4), (5, 6), (7, 13), (8, 14), (9, 15), (10, 11))
FOUR = {
    "four_copy": ((1, 2), (3, 4), (7, 13), (5, 6)),
    "four_positive": ((1, 2), (3, 4), (7, 8), (5, 6)),
}


def names(birth):
    return range(6 * birth + 1, 6 * birth + 7)


def birth(name):
    return (name - 1) // 6


def residual(tape):
    lived = set(names(0))
    for j, pair in enumerate(tape, 1):
        assert len(set(pair)) == 2 and set(pair) <= lived
        lived.difference_update(pair)
        lived.update(names(j))
    return tuple(tuple(n for n in names(j) if n in lived) for j in range(len(tape) + 1))


def xor_many(values):
    out = 0
    for v in values:
        out ^= v
    return out


def eliminate_hidden(forms, value, hidden, constant):
    """Equations on survivor parities for the consumed slots to equal value."""
    basis, conditions = {}, []
    for form in forms:
        row = form ^ (constant if value else 0)
        while row & hidden:
            p = (row & hidden).bit_length()
            if p not in basis:
                basis[p] = row
                break
            row ^= basis[p]
        else:
            if row:
                conditions.append(row)
    return tuple(conditions)


@dataclass(frozen=True)
class Exclusion:
    birth: int
    survivors: int
    if_zero: tuple
    if_one: tuple

    def admits_mixing(self, assignment):
        def forbidden_constant(equations):
            return all((row & assignment).bit_count() % 2 == 0 for row in equations)

        if self.survivors == 0:
            return not forbidden_constant(self.if_zero) and not forbidden_constant(self.if_one)
        parity = bool(assignment & (1 << self.birth))
        if self.survivors == 1:
            return not forbidden_constant(self.if_one if parity else self.if_zero)
        return parity or not forbidden_constant(self.if_zero) or not forbidden_constant(self.if_one)


def calculate(tape):
    """Return attainable final parities for b=0 and b=1, even on a refusal."""
    k = len(tape)
    live = residual(tape)
    hidden = ((1 << k) - 1) << (k + 1)
    one = 1 << (2 * k + 1)
    consumed = {}

    # After fixing the living words, reverse payments with a new free input
    # orientation at each. Only each birth's surviving parity is needed here.
    def total(i):
        return (1 << i) ^ xor_many(consumed[n] for n in names(i) if n in consumed)

    for j in range(k, 0, -1):
        a, b = tape[j - 1]
        orientation = 1 << (k + j)
        consumed[a] = orientation
        consumed[b] = orientation ^ one ^ total(j)
    assert total(0) == (((1 << (k + 1)) - 1) | (one if k % 2 else 0))

    excludes = []
    for i, slots in enumerate(live):
        if len(slots) >= 3:
            # A mixed survivor word of either parity is then available.
            continue
        old = tuple(consumed[n] for n in names(i) if n in consumed)
        excludes.append(Exclusion(i, len(slots),
                                  eliminate_hidden(old, 0, hidden, one),
                                  eliminate_hidden(old, 1, hidden, one)))
    live_bits = sum(1 << i for i, slots in enumerate(live) if slots)
    result = [set(), set()]
    word = live_bits
    while True:
        if all(test.admits_mixing(word | one) for test in excludes):
            entrance = (word.bit_count() + k) % 2
            result[entrance].add((word >> k) & 1)
        if not word:
            break
        word = (word - 1) & live_bits
    return tuple(tuple(sorted(t)) for t in result)


def weights(parities):
    return tuple(tuple(w for w in range(1, 6) if w % 2 in t) for t in parities)


def alternatives(tape):
    """Every fixed-suffix one-partner change, grouped by unused slot's birth."""
    left = residual(tape)
    terminal = {n for g in left for n in g}
    live = set(names(0))
    for step, pair in enumerate(tape[:-1]):
        for same, spent in (pair, pair[::-1]):
            if birth(spent) == 0:
                continue
            candidates = sorted(terminal & live)
            for j in sorted({birth(n) for n in candidates if birth(n) != 0}):
                choices = [n for n in candidates if birth(n) == j]
                alt = tuple(sorted((same, choices[0])))
                rival = tape[:step] + (alt,) + tape[step + 1:]
                assert not residual(rival)[0]
                yield step + 1, (same, spent, choices[0]), len(choices), rival
        live.difference_update(pair)
        live.update(names(step + 1))


def controls():
    output = {}
    for label, tape in (("seven", CONTROL), *FOUR.items()):
        before = [calculate(tape[:j]) for j in range(1, len(tape) + 1)]
        assert all(all(v) for v in before)
        expected = {"seven": ((0,), (0,)), "four_copy": ((0,), (0, 1)), "four_positive": ((0, 1), (0, 1))}
        assert before[-1] == expected[label]
        output[label] = dict(tape=tape, prefix_parities=before, final_weights=weights(before[-1]))
    output["seven"]["alternatives"] = [
        dict(changed_at=j, common_and_partners=triplet, slots=count, tape=alt, final_weights=weights(calculate(alt)))
        for j, triplet, count, alt in alternatives(CONTROL)
    ]
    return output


def next_roles(sizes):
    for a, b in combinations_with_replacement(range(len(sizes)), 2):
        slots = comb(sizes[a], 2) if a == b else sizes[a] * sizes[b]
        if slots:
            child = list(sizes)
            child[a] -= 1
            child[b] -= 1
            yield (a, b), tuple(child) + (6,), slots


@lru_cache(maxsize=None)
def turnover_coverage(sizes, remaining):
    if sizes[0] > 2 * remaining:
        return 0, 0
    if not remaining:
        return 1, 1
    grouped = named = 0
    for _, new, slots in next_roles(sizes):
        g, n = turnover_coverage(new[:1] + tuple(sorted(new[1:])), remaining - 1)
        grouped += g
        named += slots * n
    return grouped, named


def still_can_clear(sizes, remaining):
    available_fresh_payments = 2 * remaining - sizes[0]
    if available_fresh_payments < 0:
        return False
    # If a previous issue has two or more survivors, all its hidden
    # orientations can be made mixed by holding those survivors opposite.
    possible_old_issue = sizes[1:] and min(sizes[1:]) <= 1 + available_fresh_payments
    possible_future_issue = available_fresh_payments >= 5 and remaining >= 4
    return possible_old_issue or possible_future_issue


def candidate_tapes(sizes, remaining, tape=(), multiplier=1):
    if not still_can_clear(sizes, remaining):
        return
    if not remaining:
        assert not sizes[0] and min(sizes[1:]) <= 1
        yield tape, multiplier
        return
    for pair, new, slots in next_roles(sizes):
        yield from candidate_tapes(new, remaining - 1, tape + (pair,), multiplier * slots)


def physical(tape):
    groups = [list(names(0))]
    named = []
    for a, b in tape:
        named.append(tuple(sorted((groups[a].pop(0), groups[b].pop(0)))))
        groups.append(list(names(len(groups))))
    return tuple(named)


def census(length):
    grouped, named = turnover_coverage((6,), length)
    count = dict(length=length, structural_origin_tapes=grouped, structural_named_tapes=named,
                 thin_issue_origin_tapes=0, thin_issue_named_tapes=0,
                 clear_origin_tapes=0, clear_named_tapes=0,
                 matched_options_grouped=0, matched_options_named=0,
                 same_origin_options_grouped=0, same_origin_options_named=0,
                 different_origin_tape_options=0, different_origin_tape_options_legal_both=0,
                 copy_clear_matches_grouped=0, copy_clear_matches_named=0,
                 copy_clear_distinct_origin_tape_pairs=0, matches=[], witness=None)
    for role_tape, multiplicity in candidate_tapes((6,), length):
        count["thin_issue_origin_tapes"] += 1
        count["thin_issue_named_tapes"] += multiplicity
        tape = physical(role_tape)
        if calculate(tape) != ((0,), (0,)):
            continue
        count["clear_origin_tapes"] += 1
        count["clear_named_tapes"] += multiplicity
        distinct = {}
        for step, triplet, slots, rival in alternatives(tape):
            count["matched_options_grouped"] += 1
            count["matched_options_named"] += slots * multiplicity
            if birth(triplet[1]) == birth(triplet[2]):
                count["same_origin_options_grouped"] += 1
                count["same_origin_options_named"] += slots * multiplicity
                continue
            origins = tuple(tuple(sorted(map(birth, pair))) for pair in rival)
            first = origins not in distinct
            if first:
                reading = calculate(rival)
                distinct[origins] = reading
                count["different_origin_tape_options"] += 1
                count["different_origin_tape_options_legal_both"] += int(all(reading))
            if distinct[origins] != ((0,), (0, 1)):
                continue
            count["copy_clear_matches_grouped"] += 1
            count["copy_clear_matches_named"] += slots * multiplicity
            count["copy_clear_distinct_origin_tape_pairs"] += int(first)
            if first:
                count["matches"].append(dict(clear=tape, copy=rival, changed_at=step,
                                             common_and_partners=triplet))
            if count["witness"] is None:
                paths = {label: dict(tape=t, prefixes=[weights(calculate(t[:k])) for k in range(1, length + 1)])
                         for label, t in (("clear", tape), ("copy", rival))}
                assert all(all(all(r) for r in p["prefixes"]) for p in paths.values())
                count["witness"] = dict(changed_at=step, common_and_partners=triplet, **paths)
    return count


def run(cut):
    out = dict(controls=controls(), search=[])
    for k in range(1, cut + 1):
        data = census(k)
        out["search"].append(data)
        if data["witness"] is not None:
            break
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cut", type=int, choices=range(1, 8), default=7, nargs="?")
    args = parser.parse_args()
    print(json.dumps(run(args.cut), indent=2))
