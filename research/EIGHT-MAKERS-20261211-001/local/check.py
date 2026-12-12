#!/usr/bin/env python3
"""Exact local projections and offer weights for the frozen eight-name comparison."""

import argparse
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, combinations_with_replacement, product
import json
from pathlib import Path


FRESH_WORDS = range(64)
FRESH_PARITY = tuple(word.bit_count() % 2 for word in FRESH_WORDS)


@cache
def full(width):
    return (1 << (1 << width)) - 1


@cache
def ones(width, place):
    half = 1 << place
    block = ((1 << half) - 1) << half
    span = 2 * half
    while span < (1 << width):
        block |= block << span
        span *= 2
    return block


def column(names, name, fixed):
    for variable, letter in fixed:
        if variable == name:
            return full(len(names)) if letter else 0
    return ones(len(names), names.index(name))


@cache
def mix(names, group, fixed=()):
    some_zero = some_one = 0
    for name in group:
        mask = column(names, name, fixed)
        some_one |= mask
        some_zero |= full(len(names)) ^ mask
    return some_zero & some_one


@cache
def parity_mask(names, group, parity, fixed=()):
    odd = 0
    for name in group:
        odd ^= column(names, name, fixed)
    return odd if parity else full(len(names)) ^ odd


@cache
def bad_columns(names, bad, fixed):
    pieces = []
    for word in range(1 << len(bad)):
        allowed = full(len(names))
        for index, name in enumerate(bad):
            bit = column(names, name, fixed)
            allowed &= bit if word >> index & 1 else full(len(names)) ^ bit
        pieces.append(allowed)
    return pieces


def bad_mask(names, bad, table, fixed=()):
    return sum(piece for word, piece in enumerate(bad_columns(names, bad, fixed)) if table >> word & 1)


def partition(sizes, bad_size):
    chunks = []
    stop = 0
    for size in (*sizes, bad_size):
        chunks.append(tuple(range(stop, stop + size)))
        stop += size
    return tuple(chunks[:-1]), chunks[-1]


def bits(x, y, value):
    return ((x, value & 1), (y, value >> 1))


def primitive(weight):
    return weight % 2 == 1 or weight in (0, 8)


PHYSICAL_INPUTS = tuple(tuple(pair for pair in range(4) if primitive(pair.bit_count() + fresh.bit_count()))
                        for fresh in FRESH_WORDS)


def literal_project(n, old_slices):
    """Keep a word missing iff no physically allowed input assignment extends it."""
    result = []
    for completions in PHYSICAL_INPUTS:
        failed = full(n)
        for value in completions:
            failed &= old_slices[value]
        result.append(failed)
    return tuple(result)


def old_condition(names, groups, bad, table, h, fixed=(), special=False):
    constrained = bad_mask(names, bad, table, fixed)
    constrained &= parity_mask(names, tuple(sorted((*names, *(name for name, _ in fixed)))), h, fixed)
    if special:
        u, r = groups
        return constrained & mix(names, u, fixed) & (mix(names, r, fixed) | parity_mask(names, u, 0, fixed))
    for group in groups:
        constrained &= mix(names, group, fixed)
    return constrained


def literal_step(groups, bad, table, h, pair, special=False):
    width = sum(map(len, groups)) + len(bad)
    names = tuple(name for name in range(width) if name not in pair)
    old_slices = [old_condition(names, groups, bad, table, h, bits(*pair, value), special)
                  for value in range(4)]
    return names, literal_project(len(names), old_slices)


def kept(group, pair):
    return tuple(name for name in group if name not in pair)


def two_bad(names, bad, table, pair, fresh_parity):
    first = 1 - fresh_parity
    return bad_mask(names, bad, table, bits(*pair, first)) & bad_mask(names, bad, table, bits(*pair, first ^ 3))


def one_bad(names, bad, table, name):
    return bad_mask(names, bad, table, ((name, 0),)) & bad_mask(names, bad, table, ((name, 1),))


def expand_fresh(even, odd):
    return tuple(0 if fresh in (0, 63) else (odd if FRESH_PARITY[fresh] else even) for fresh in FRESH_WORDS)


def generic_prediction(names, groups, bad, table, h, pair, mode):
    eaten_bad = tuple(name for name in pair if name in bad)
    condition = one_bad(names, bad, table, eaten_bad[0]) if len(eaten_bad) == 1 else 0
    if not eaten_bad:
        condition = bad_mask(names, bad, table)
    within_remainder = None
    common = full(len(names))
    for group in groups:
        part = kept(group, pair)
        if len(group) - len(part) == 2:
            within_remainder = mix(names, part)
        else:
            common &= mix(names, part)
    variants = []
    for f in (0, 1):
        remaining = common & parity_mask(names, names, h ^ 1 ^ f)
        remaining &= two_bad(names, bad, table, pair, f) if mode == "outside" else condition
        if within_remainder is not None and f:
            remaining &= within_remainder
        variants.append(remaining)
    return expand_fresh(*variants)


def special_prediction(names, groups, bad, table, h, pair, mode, wrong=None):
    u, r = groups
    u_left = kept(u, pair)
    r_left = kept(r, pair)
    z_names = tuple(name for name in pair if name in bad)
    condition = one_bad(names, bad, table, z_names[0]) if len(z_names) == 1 else 0
    if not z_names:
        condition = bad_mask(names, bad, table)
    variants = []
    for f in (0, 1):
        result = parity_mask(names, names, h ^ 1 ^ f)
        result &= two_bad(names, bad, table, pair, f) if mode == "outside" else condition
        if mode == "U-R":
            result &= mix(names, u_left)
            if wrong == "always mixed triple":
                result &= mix(names, r_left)
            elif wrong != "ignore triple whenever constant":
                result &= mix(names, r_left) | parity_mask(names, bad, h)
        elif mode == "U-z":
            result &= mix(names, u_left) & mix(names, r)
        elif mode in ("R-z", "outside"):
            result &= mix(names, u) & (mix(names, r_left) | parity_mask(names, u, 0))
        elif mode == "inside U":
            result &= mix(names, r) | parity_mask(names, u_left, 1 ^ f)
            if f:
                result &= mix(names, u_left)
        else:
            assert mode == "inside R"
            result &= mix(names, u)
            if f:
                result &= mix(names, r_left) | parity_mask(names, u, 0)
        variants.append(result)
    return expand_fresh(*variants)


def flippable(table, size):
    return {i for i in range(size) if any(table >> word & table >> (word ^ (1 << i)) & 1
                                          for word in range(1 << size))}


def outside_pairs(table, size):
    return {(i, j) for i, j in combinations(range(size), 2)
            if any(table >> word & table >> (word ^ (1 << i) ^ (1 << j)) & 1 for word in range(1 << size))}


def word_str(word, width):
    return "".join(str(word >> place & 1) for place in range(width))


def want_word(names, correct, wrong):
    for fresh in FRESH_WORDS:
        difference = correct[fresh] ^ wrong[fresh]
        if difference:
            first = difference & -difference
            return {"survivor_names": names, "survivor_word": word_str(first.bit_length() - 1, len(names)),
                    "fresh_word": word_str(fresh, 6), "literally_missing": bool(correct[fresh] & first),
                    "wrong_prediction_missing": bool(wrong[fresh] & first)}
    return None


def flip_mask(mask, size, index):
    column_mask = ones(size, index)
    return ((mask & column_mask) >> (1 << index)) | ((mask & (full(size) ^ column_mask)) << (1 << index))


def generic_checks(max_bad):
    cases = Counter()
    empty = Counter()
    exact_splits = Counter()
    witnesses = {}
    for size in range(max_bad + 1):
        trials = []
        for extra in ((), (3,)):
            for first, second in combinations_with_replacement(range(3, 7), 2):
                groups, bad = partition((first, second, *extra), size)
                trials.append((groups, bad, (groups[0][0], groups[1][0]), "cross groups"))
            for first in range(3, 7):
                groups, bad = partition((first, *extra), size)
                trials.append((groups, bad, groups[0][:2], "within group"))
                trials.extend((groups, bad, (groups[0][0], name), "group-z") for name in bad)
        for sizes in ((), (3,), (6,), (3, 6)):
            groups, bad = partition(sizes, size)
            trials.extend((groups, bad, pair, "outside") for pair in combinations(bad, 2))
        for table in range(1 << (1 << size)):
            for h in (0, 1):
                for groups, bad, pair, mode in trials:
                    names, literal = literal_step(groups, bad, table, h, pair)
                    predicted = generic_prediction(names, groups, bad, table, h, pair, mode)
                    assert literal == predicted, (groups, bad, table, h, pair, mode)
                    cases[mode] += 1
                    empty[mode] += not any(literal)
                    if any(literal) and mode in ("cross groups", "group-z"):
                        separated = [kept(group, pair) for group in groups if len(group) == 3 and len(kept(group, pair)) == 2]
                        for split in separated:
                            equal = parity_mask(names, split, 0)
                            first, second = [names.index(name) for name in split]
                            for mask in literal:
                                assert not mask & equal
                                assert mask == flip_mask(flip_mask(mask, len(names), first), len(names), second)
                        if separated:
                            exact_splits[len(separated)] += 1
                    if mode == "within group" and "reject all constant residues" not in witnesses:
                        constant_removed = tuple(mask & mix(names, kept(groups[0], pair)) for mask in predicted)
                        quote = want_word(names, literal, constant_removed)
                        if quote:
                            witnesses["reject all constant residues"] = {"groups": groups, "bad": bad, "predicate": table,
                                                                          "parity": h, "pair": pair, **quote}
    return {"local_word_set_checks": dict(cases), "empty_trial_projections": dict(empty),
            "exact_splits_by_number_of_released_pairs": dict(exact_splits), "counter_controls": witnesses}


def literal_menu(old, size):
    once = [flip_mask(old, size, index) for index in range(size)]
    return {pair for pair in combinations(range(size), 2) if old & flip_mask(once[pair[0]], size, pair[1])}


def weighted(menu, touch, favorable):
    degree = Counter(name for pair in menu for name in pair)
    if not touch:
        return None
    pair_probability = Fraction(len(favorable), len(touch))
    mass = lambda edges: sum((Fraction(1, degree[x]) + Fraction(1, degree[y]) for x, y in edges), Fraction(0))
    return pair_probability, mass(favorable) / mass(touch)


def special_checks(max_bad):
    checks = Counter()
    sharp = {}
    minima = [Fraction(1), Fraction(1)]
    witnesses = {}
    prior_for_same_m = {}
    tested = 0
    for size in range(max_bad + 1):
        groups, bad = partition((6, 4), size)
        u, r = groups
        chosen = [(u[:2], "inside U"), (r[:2], "inside R"), ((u[0], r[0]), "U-R")]
        chosen.extend(((u[0], name), "U-z") for name in bad)
        chosen.extend(((r[0], name), "R-z") for name in bad)
        chosen.extend((pair, "outside") for pair in combinations(bad, 2))
        for table in range(1 << (1 << size)):
            singles = {bad[i] for i in flippable(table, size)}
            double = {(bad[i], bad[j]) for i, j in outside_pairs(table, size)}
            if size == 2 and table == 9:
                assert not singles and len(double) == 1
                witnesses["bad marginals do not give single flips"] = {"bad_names": bad, "B_words": ["00", "11"]}
            for h in (0, 1):
                for pair, mode in chosen:
                    names, literal = literal_step(groups, bad, table, h, pair, special=True)
                    predicted = special_prediction(names, groups, bad, table, h, pair, mode)
                    assert literal == predicted, (size, table, h, pair, mode)
                    checks[mode] += 1
                    if mode == "U-R":
                        for wrong in ("always mixed triple", "ignore triple whenever constant"):
                            if wrong in witnesses:
                                continue
                            example = want_word(names, literal, special_prediction(names, groups, bad, table, h, pair, mode, wrong))
                            if example:
                                witnesses[wrong] = {"bad_names": bad, "predicate": table, "parity": h, "pair": pair, **example}
                if not table:
                    continue
                names = tuple(range(10 + size))
                actual = literal_menu(old_condition(names, groups, bad, table, h, special=True), len(names))
                assert actual == set(combinations(range(10), 2)) | set(product(range(10), singles)) | double
                touching = {pair for pair in actual if pair[0] < 10}
                favor = {(first, second) for first, second in touching if first in u and second not in u}
                direct_pair, direct_name = weighted(actual, touching, favor)
                degree = Counter(name for pair in actual for name in pair)
                count = len(singles)
                reciprocal = sum((Fraction(1, degree[name]) for name in singles), Fraction(0))
                predicted_pair = Fraction(24 + 6 * count, 45 + 10 * count)
                predicted_name = Fraction(3, 5) - Fraction(3, 5 * (9 + count)) / (1 + reciprocal)
                assert (direct_pair, direct_name) == (predicted_pair, predicted_name)
                tested += 1
                evidence = {"bad_width": size, "B_words": [word_str(word, size) for word in range(1 << size) if table >> word & 1],
                            "parity": h, "single_flip_names": sorted(singles), "degrees": sorted(degree.items()),
                            "pair_first": str(direct_pair), "name_first": str(direct_name)}
                for idx, probability in enumerate((direct_pair, direct_name)):
                    if probability < minima[idx]:
                        minima[idx] = probability
                        sharp[("pair_first", "name_first")[idx]] = evidence
                if direct_pair != direct_name and "equal choices do not mean equal weights" not in witnesses:
                    witnesses["equal choices do not mean equal weights"] = evidence
                old = prior_for_same_m.setdefault(count, evidence)
                if evidence["name_first"] != old["name_first"] and "m alone does not fix name-first" not in witnesses:
                    witnesses["m alone does not fix name-first"] = [old, evidence]
    assert minima == [Fraction(8, 15), Fraction(8, 15)]
    return {"local_word_set_checks": dict(checks), "full_literal_menus": tested, "sharp_minima": sharp,
            "counter_controls": witnesses}


def tracked_weight_controls(max_bad):
    checked = 0
    sharp = {}
    for width in range(max_bad + 1):
        for count in (1, 2, 3):
            for sizes in combinations_with_replacement(range(3, 7), count):
                groups, bad = partition(sizes, width)
                group_names = sum(sizes)
                for table in range(1, 1 << (1 << width)):
                    singles = {bad[i] for i in flippable(table, width)}
                    outside = {(bad[i], bad[j]) for i, j in outside_pairs(table, width)}
                    touching = set(combinations(range(group_names), 2)) | set(product(range(group_names), singles))
                    menu = touching | outside
                    within = {pair for group in groups for pair in combinations(group, 2)}
                    measured_pair, measured_name = weighted(menu, touching, within)
                    degree = Counter(variable for pair in menu for variable in pair)
                    recips = sum((Fraction(1, degree[z]) for z in singles), Fraction(0))
                    g, m, internal = group_names, len(singles), len(within)
                    pair = Fraction(internal, g * (g - 1) // 2 + g * m)
                    name = Fraction(2 * internal, g * (g - 1 + m)) / (1 + recips)
                    assert (measured_pair, measured_name) == (pair, name)
                    assert pair <= Fraction(5, g - 1 + 2 * m)
                    assert name <= Fraction(5, g - 1 + m)
                    checked += 1
                    if width == 0 and count == 2 and sizes == (6, 6):
                        sharp = {"sizes": sizes, "flippable_bad_names": m,
                                 "pair_first_unfavorable": str(pair), "name_first_unfavorable": str(name)}
    return {"weighted_menu_checks": checked, "sharp_examples_both_weightings": sharp}


def direct_control():
    groups, bad = partition((3,), 2)
    pair, table, h = (0, 3), 11, 1
    names, masks = literal_step(groups, bad, table, h, pair)
    for survivor in product((0, 1), repeat=len(names)):
        observed = sum(letter << i for i, letter in enumerate(survivor))
        letters = dict(zip(names, survivor, strict=True))
        for fresh in FRESH_WORDS:
            exists = False
            for inputs in range(4):
                letters.update(bits(*pair, inputs))
                old_bad = sum(letters[name] << i for i, name in enumerate(bad))
                mixed_old = len({letters[name] for name in groups[0]}) == 2
                old_missing = mixed_old and sum(letters.values()) % 2 == h and table >> old_bad & 1
                if not old_missing and primitive(inputs.bit_count() + fresh.bit_count()):
                    exists = True
            assert bool(masks[fresh] >> observed & 1) == (not exists)
    return {"word_choices": (1 << len(names)) * 64, "input_assignments_per_choice": 4}


def restart_controls():
    """Recover a mixed six and a new arbitrary predicate from any small parity hole set."""
    counts = Counter()
    for width in (2, 3, 4):
        for h in (0, 1):
            alternatives = [word for word in range(1 << width) if word.bit_count() % 2 == h]
            for table in range(1 << len(alternatives)):
                old = {word for index, word in enumerate(alternatives) if table >> index & 1}
                surviving_width = width - 2
                slices = tuple(sum(1 << (word >> 2) for word in old if word % 4 == inputs) for inputs in range(4))
                literal = literal_project(surviving_width, slices)
                bad = 0
                for survivor in range(1 << surviving_width):
                    parity = h ^ (survivor.bit_count() % 2)
                    first = survivor << 2 | parity
                    if first in old and first ^ 3 in old:
                        bad |= 1 << survivor
                names = tuple(range(surviving_width))
                by_parity = [bad & parity_mask(names, names, h ^ 1 ^ f) for f in (0, 1)]
                assert literal == expand_fresh(*by_parity)
                counts[width] += 1
    return dict(counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-bad", type=int, choices=range(4), default=3)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = {"max_bad_names": args.max_bad, "direct_control": direct_control(),
            "generic": generic_checks(args.max_bad), "special": special_checks(args.max_bad),
            "tracked_weights": tracked_weight_controls(args.max_bad), "arbitrary_restart_checks": restart_controls()}
    if args.output:
        args.output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    else:
        print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
