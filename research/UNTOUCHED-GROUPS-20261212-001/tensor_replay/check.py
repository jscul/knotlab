"""Count old missing-word projections and two-flip orbits in the physical control."""

import argparse
from dataclasses import dataclass
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from math import comb, prod
from pathlib import Path


RESEARCH = Path(__file__).resolve().parents[2]
SOURCE = RESEARCH / "CHOOSING-PARTNERS-20261212-001" / "replay" / "check.py"
spec = spec_from_file_location("physical_replay_for_tensor_comparison", SOURCE)
literal = module_from_spec(spec)
spec.loader.exec_module(literal)
archive = literal.WRITER

PREFIX = ((39, 40), (41, 42), (45, 46))
TRIGGER, LAST_DOUBLE = (43, 47), (43, 44)
GROUPS = ((43, 44), tuple(range(47, 51)), tuple(range(51, 57)), tuple(range(57, 63)))
GROUP_OF = {name: i for i, group in enumerate(GROUPS) for name in group}
SIZES = tuple(map(len, GROUPS))
PAIR_WORDS = tuple(product((0, 1), repeat=2))
FRESH_WORD_COUNTS = (32, 30)  # By parity of the old spent pair.
EXTERIOR_ONES = ({14, 20, 26, 32, 37, 38}, {20, 25, 26, 31, 32, 37, 38})


@dataclass(frozen=True)
class Counts:
    missing: int
    without_spent: int
    without_watched: int
    spent_fibres: tuple[int, int]
    complete_orbits: tuple[int, int]

    def successor(self):
        missing = sum(n * w for n, w in zip(self.spent_fibres, FRESH_WORD_COUNTS, strict=True))
        fibres = sum(n * w for n, w in zip(self.complete_orbits, FRESH_WORD_COUNTS, strict=True))
        return {"missing_words": missing, "projection_forgetting_watched": missing - fibres,
                "watched_two_completion_fibres": fibres}

    def summary(self):
        a, b = self.missing - self.without_spent, self.missing - self.without_watched
        assert a == sum(self.spent_fibres)
        small, big = sorted((a, b))
        lower = max(0, (2 * big + small - self.missing + 1) // 2)
        upper = small // 2
        joint = sum(self.complete_orbits)
        assert lower <= joint <= upper
        verdict = "survives" if lower else "cannot_survive" if not upper else "undetermined"
        return {"m": self.missing, "projection_forgetting_spent": self.without_spent,
                "projection_forgetting_watched": self.without_watched, "a": a, "b": b,
                "spent_fibres_by_spent_parity": self.spent_fibres,
                "complete_orbits_by_spent_parity": self.complete_orbits,
                "complete_orbits": joint, "orbit_bounds": (lower, upper),
                "bounds_only_verdict": verdict, "after": self.successor()}


def is_missing(totals, entrance):
    u, r, b, d = totals
    return (0 < b < 6 and 0 < d < 6 and (0 < r < 4 or d % 2 == 0)
            and (u + r + b + d) % 2 == 1 - entrance
            and (entrance == 1 or u == 1 or b % 2 == 0))


@cache
def compressed(entrance, owners):
    """Keep marked bits separate and count all other letters by group weight."""
    unmarked = tuple(size - owners.count(i) for i, size in enumerate(SIZES))
    shifts = []
    for spent_bits in PAIR_WORDS:
        row = []
        for watched_bits in PAIR_WORDS:
            bits = spent_bits + watched_bits
            row.append(tuple(sum(bit for owner, bit in zip(owners, bits) if owner == i)
                             for i in range(len(SIZES))))
        shifts.append(row)

    words = without_spent = without_watched = 0
    fibres = [0, 0]
    orbits = [0, 0]
    for weights in product(*(range(n + 1) for n in unmarked)):
        multiplicity = prod(comb(n, w) for n, w in zip(unmarked, weights, strict=True))
        table = [[is_missing(tuple(x + y for x, y in zip(weights, delta)), entrance) for delta in row]
                 for row in shifts]
        words += multiplicity * sum(map(sum, table))
        without_spent += multiplicity * sum(map(any, zip(*table)))
        without_watched += multiplicity * sum(map(any, table))
        for i_parity in (0, 1):
            complete = tuple(lo and hi for lo, hi in zip(table[i_parity], table[i_parity ^ 3]))
            fibres[i_parity] += multiplicity * sum(complete)
            orbits[i_parity] += multiplicity * sum(complete[j] and complete[j ^ 3] for j in (0, 1))
    return Counts(words, without_spent, without_watched, tuple(fibres), tuple(orbits))


def mix_exteriors(entries):
    return Counts(
        sum(n * c.missing for n, c in entries),
        sum(n * c.without_spent for n, c in entries),
        sum(n * c.without_watched for n, c in entries),
        tuple(sum(n * c.spent_fibres[p] for n, c in entries) for p in (0, 1)),
        tuple(sum(n * c.complete_orbits[p] for n, c in entries) for p in (0, 1)),
    )


def projected(tape, pins):
    diagram = archive.Diagram()
    missing = diagram.negate(tape.dd.copy_to(tape.allowed, diagram))
    missing = archive.fixed(diagram, missing, pins)
    return diagram, missing, tape.live - pins.keys()


def parity_contexts(tape, original_six):
    """Recover the old exteriors by fixing every one of the 64 Q words."""
    diagram, root, live = projected(tape, {})
    roots = {p: set() for p in (0, 1)}
    for word in product((0, 1), repeat=6):
        outside = archive.fixed(diagram, root, dict(zip(original_six, word, strict=True)))
        if 0 < sum(word) < 6:
            roots[sum(word) % 2].add(outside)
        else:
            assert outside == 0
    assert all(len(rows) == 1 for rows in roots.values())
    even, odd = (next(iter(roots[p])) for p in (0, 1))
    assert diagram.both(even, odd) == 0
    exterior = live - set(original_six)
    return tuple(diagram.count(row, exterior) for row in (even, odd))


def pair_roots(diagram, root, pair):
    return tuple(archive.fixed(diagram, root, dict(zip(pair, word, strict=True))) for word in PAIR_WORDS)


def forget(diagram, root, pair):
    return diagram.hide(diagram.hide(root, pair[0]), pair[1])


def literal_counts(before, spent, watched):
    diagram, root, live = before
    unspent = live - set(spent)
    unwatched = live - set(watched)
    rest = unspent - set(watched)
    m = diagram.count(root, live)
    without_spent = diagram.count(forget(diagram, root, spent), unspent)
    without_watched = diagram.count(forget(diagram, root, watched), unwatched)
    rows = pair_roots(diagram, root, spent)
    complete = tuple(diagram.both(rows[p], rows[p ^ 3]) for p in (0, 1))
    fibres = tuple(diagram.count(row, unspent) for row in complete)
    orbits = []
    for row in complete:
        by_watched = pair_roots(diagram, row, watched)
        orbits.append(sum(diagram.count(diagram.both(by_watched[p], by_watched[p ^ 3]), rest)
                          for p in (0, 1)))
    return Counts(m, without_spent, without_watched, fibres, tuple(orbits))


def literal_successor(after, watched):
    diagram, root, live = after
    m = diagram.count(root, live)
    image = forget(diagram, root, watched)
    projection = diagram.count(image, live - set(watched))
    return {"missing_words": m, "projection_forgetting_watched": projection,
            "watched_two_completion_fibres": m - projection}


def point(diagram, word):
    node = 1
    for name in sorted(word, reverse=True):
        node = diagram.node(name, 0, node) if word[name] else diagram.node(name, node, 0)
    return node


def matched_marginals(before):
    """Change two old rows while preserving both entire individual projections."""
    diagram, root, live = before
    spent = TRIGGER
    watched = (51, 57)
    added_ones = {48, 52, 58}
    removed_ones = {49, 52, 58, *spent, *watched}
    added = {name: int(name in added_ones) for name in live}
    removed = {name: int(name in removed_ones) for name in live}
    assert sum(added.values()) % 2 == sum(removed.values()) % 2 == 1
    assert not diagram.evaluate(root, added) and diagram.evaluate(root, removed)
    retained = diagram.both(root, diagram.negate(point(diagram, removed)))
    changed = diagram.either(retained, point(diagram, added))
    assert all(forget(diagram, root, pair) == forget(diagram, changed, pair) for pair in (spent, watched))
    original = literal_counts(before, spent, watched)
    modified = literal_counts((diagram, changed, live), spent, watched)
    assert original.complete_orbits == (0, 0) and modified.complete_orbits == (1, 0)
    assert modified == Counts(original.missing, original.without_spent, original.without_watched,
                              original.spent_fibres, (1, 0))
    return {"spent_pair": spent, "watched_pair": watched, "added_word_ones": sorted(added_ones),
            "removed_word_ones": sorted(removed_ones), "identical_projection_sets": True,
            "original_complete_orbits": sum(original.complete_orbits), "modified": modified.summary()}


def check(pilot):
    arms = archive.initial()
    _, original_six, _ = archive.first_round(arms)
    assert original_six == tuple(range(39, 45))
    exterior = arms[0].live - set(original_six)
    contexts = [parity_contexts(tape, original_six) for tape in arms]
    assert contexts[0][0] and not contexts[0][1] and all(contexts[1])
    pins = [{name: int(name in ones) for name in exterior} for ones in EXTERIOR_ONES]
    for i, tape in enumerate(arms):
        for entrance, setting in enumerate(pins):
            diagram, missing, live = projected(tape, setting)
            assert live == set(original_six)
            assert diagram.count(missing, live) == (30, 32)[entrance] * bool(contexts[i][entrance])
        for pair in PREFIX:
            literal.advance(tape, pair, "three-write prefix")
        assert tape.live - exterior == GROUP_OF.keys()

    watched_pairs = tuple(product(GROUPS[2], GROUPS[3]))
    spent_pairs = (TRIGGER, LAST_DOUBLE)
    if pilot:
        watched_pairs, spent_pairs = watched_pairs[:1], spent_pairs[:1]
    calibrations = []
    for spent in spent_pairs:
        after = [tape.copy() for tape in arms]
        assert all(literal.advance(tape, spent, "measured fourth write") == tuple(range(63, 69))
                   for tape in after)
        before_all = [projected(tape, {}) for tape in arms]
        after_all = [projected(tape, {}) for tape in after]
        fixed = [[(projected(tape, p), projected(successor, p)) for p in pins]
                 for tape, successor in zip(arms, after, strict=True)]
        for watched in watched_pairs:
            owners = tuple(GROUP_OF[name] for name in (*spent, *watched))
            expected = [compressed(p, owners) for p in (0, 1)]
            whole = [mix_exteriors(list(zip(multiplicity, expected, strict=True))) for multiplicity in contexts]
            for i, readings in enumerate(fixed):
                assert literal_counts(before_all[i], spent, watched) == whole[i]
                assert literal_successor(after_all[i], watched) == whole[i].successor()
                for entrance, (before, post) in enumerate(readings):
                    calculated = expected[entrance] if contexts[i][entrance] else Counts(0, 0, 0, (0, 0), (0, 0))
                    assert literal_counts(before, spent, watched) == calculated
                    assert literal_successor(post, watched) == calculated.successor()
            observed = [tuple(row.successor()["watched_two_completion_fibres"] > 0 for row in expected),
                        tuple(row.successor()["watched_two_completion_fibres"] > 0 for row in whole)]
            assert all(row.missing > row.without_watched for row in expected)
            assert observed == [(spent != TRIGGER, True)] * 2
            per_pair = {"by_entrance_even_odd": [row.summary() for row in expected],
                        "by_preparation_crosses_doubles": [row.summary() for row in whole]}
            if watched == watched_pairs[0]:
                first = per_pair
            assert per_pair == first
        calibrations.append({"spent_pair": spent, **first})
    result = {"prefix_writes": PREFIX, "monitored_groups": GROUPS[2:], "monitored_pairs_checked": watched_pairs,
              "same_fixed_exterior_ones_even_odd": [sorted(values) for values in EXTERIOR_ONES],
              "supporting_exterior_counts_by_preparation_and_entrance": dict(zip(archive.ARM_NAMES, contexts)),
              "comparisons": calibrations}
    if not pilot:
        result["nonphysical_same_projections_control"] = matched_marginals(projected(arms[0], pins[0]))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(check(parser.parse_args().pilot), indent=2))
