"""Exact spin correlations for two weights on legal eight-place histories."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from math import prod
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001" / "replay"))
from diagram import Diagram


WEIGHTS = (0, 1, 3, 5, 7, 8)
SEED = tuple(range(1, 9))
ROWS = tuple(row for row in product((0, 1), repeat=8) if sum(row) in WEIGHTS)


def spin(bit):
    return 1 - 2 * bit


@cache
def local(hidden_count, hidden_weight):
    """Count literal visible completions and the first two spin moments."""
    shown = 8 - hidden_count
    allowed = tuple(row for row in product((0, 1), repeat=shown) if hidden_weight + sum(row) in WEIGHTS)
    return (len(allowed), sum(spin(w[0]) for w in allowed) if shown >= 1 else None,
            sum(spin(w[0]) * spin(w[1]) for w in allowed) if shown >= 2 else None)


def arrangement():
    # Both orders end with the same physical table. X has one visible name
    # after three singles of the early order and zero after the fourth.
    second = (1, 2, *range(9, 15))
    x = (3, 9, *range(15, 21))
    singles = [(a, b, *range(21 + 6 * i, 27 + 6 * i))
               for i, (a, b) in enumerate(zip(range(15, 19), (4, 5, 10, 11)))]
    double = (19, 20, *range(45, 51))
    return {"early_double": [SEED, second, x, double, *singles],
            "late_double": [SEED, second, x, *singles, double]}


def check_legal(rows):
    d = Diagram()
    current = d.weight(rows[0], WEIGHTS)
    seen = set(rows[0])
    live = seen.copy()
    for row in rows[1:]:
        assert set(row[:2]) <= live and not seen.intersection(row[2:])
        record = d.both(current, d.weight(row, WEIGHTS))
        current = d.hide(d.hide(record, row[0]), row[1])
        live = (live - set(row[:2])) | set(row[2:])
        seen.update(row)
        assert current not in (0, 1) and all(d.hide(current, n) == 1 for n in live)
        small = Diagram()
        current = d.copy_to(current, small)
        d = small


def scopes(rows):
    occurrences = defaultdict(list)
    for i, row in enumerate(rows):
        for n in row:
            occurrences[n].append(i)
    assert all(len(v) in (1, 2) for v in occurrences.values())
    shown = {n: indexes[0] for n, indexes in occurrences.items() if len(indexes) == 1}
    hidden = [tuple(v) for v in occurrences.values() if len(v) == 2]
    return shown, hidden


def full_counts(rows):
    shown, hidden = scopes(rows)
    size = len(rows)
    exterior = Counter(shown.values())
    pairs = [(a, b) for a in range(size) for b in range(a, size)
             if exterior[a] and exterior[b] and (a != b or exterior[a] >= 2)]
    m = [0] * size
    pattern_counts = Counter()
    for k in range(1 << len(hidden)):
        if k:
            i = (k & -k).bit_length() - 1
            delta = 1 if (k ^ (k >> 1)) >> i & 1 else -1
            for a in hidden[i]:
                m[a] += delta
        pattern_counts[tuple(m)] += 1
    total = 0
    numerators = Counter()
    for pattern, multiplicity in pattern_counts.items():
        moments = [local(8 - exterior[k], w) for k, w in enumerate(pattern)]
        total_here = prod(v[0] for v in moments) * multiplicity
        if not total_here:
            continue
        total += total_here
        for a, b in pairs:
            ca, pa, qa = moments[a]
            cb, pb, _ = moments[b]
            numerators[a, b] += (total_here // ca * qa if a == b else total_here // (ca * cb) * pa * pb)
    full = {(min(a, b), max(a, b)): Fraction(numerators[min(a, b), max(a, b)], total)
            for a, b in pairs}
    return {tuple(sorted((a, b))): full[tuple(sorted((shown[a], shown[b])))] for a, b in combinations(shown, 2)}, total


def successive(rows):
    def pair(a, b):
        return rho[tuple(sorted((a, b)))] if a != b else 1

    rho = {(a, b): Fraction(sum(spin(r[a - 1]) * spin(r[b - 1]) for r in ROWS), len(ROWS))
           for a, b in combinations(SEED, 2)}
    for row in rows[1:]:
        a, b = row[:2]
        placed = set(n for key in rho for n in key)
        for u, v in product(row[2:], placed):
            rho[tuple(sorted((u, v)))] = (pair(a, v) + pair(b, v)) / 66
        for u, v in combinations(sorted(row[2:]), 2):
            rho[u, v] = (1 + pair(a, b)) / 66
    return rho


def literal_two(rows):
    """Check both moment recurrences and the third weighting at two knots."""
    n = len(rows[-1])
    assert n == 8
    extension = {bits: [r[2:] for r in ROWS if r[:2] == bits] for bits in product((0, 1), repeat=2)}
    for (a, b), fresh in extension.items():
        one = Fraction(sum(spin(r[0]) for r in fresh), len(fresh))
        two = Fraction(sum(spin(r[0]) * spin(r[1]) for r in fresh), len(fresh))
        assert one == Fraction(spin(a) + spin(b), 66) and two == Fraction(1 + spin(a) * spin(b), 66)
    shown, _ = scopes(rows)
    pairs = [tuple(sorted(p)) for p in combinations(shown, 2)]
    equal_full = Counter()
    equal_seq = Counter()
    visible = set()
    total = 0
    for seed in ROWS:
        fresh = extension[seed[:2]]
        weight = Fraction(1, len(ROWS) * len(fresh))
        for extra in fresh:
            full = (None, *seed, *extra)
            visible.add(tuple(full[i] for i in shown))
            total += 1
            for a, b in pairs:
                s = spin(full[a]) * spin(full[b])
                equal_full[a, b] += s
                equal_seq[a, b] += s * weight
    expected_full, count = full_counts(rows)
    assert count == total and expected_full == {p: Fraction(equal_full[p], total) for p in pairs}
    expected_seq = successive(rows)
    assert all(equal_seq[p] == expected_seq[p] for p in pairs)
    pos = {n: i for i, n in enumerate(shown)}
    distinct = {(a, b): Fraction(sum(spin(r[pos[a]]) * spin(r[pos[b]]) for r in visible), len(visible)) for a, b in pairs}
    return {"literal_full_assignments": total, "distinct_allowed_visible_words": len(visible),
            "distinct_uniform_correlation": summarize(rows, distinct)}


def summarize(rows, corr):
    shown, _ = scopes(rows)
    types = defaultdict(list)
    for a, b in combinations(shown, 2):
        i, j = shown[a], shown[b]
        key = "same" if i == j else str(len(set(rows[i]) & set(rows[j])))
        types[key].append(corr[tuple(sorted((a, b)))])
    return {k: {"pairs": len(v), "min": str(min(v)), "max": str(max(v)),
                "min_decimal": float(min(v)), "max_decimal": float(max(v))} for k, v in sorted(types.items())}


def census(pilot):
    histories = arrangement()
    assert set(histories["early_double"]) == set(histories["late_double"])
    all_full = {}
    all_successive = {}
    saved = {}
    for label, rows in histories.items():
        if pilot:
            rows = rows[:3]
        check_legal(rows)
        saved[label] = []
        for n in range(1, len(rows) + 1):
            prefix = rows[:n]
            shown, _ = scopes(prefix)
            exposed = Counter(shown.values())
            corr, count = full_counts(prefix)
            seq = successive(prefix)
            assert all(v > Fraction(6, 1000) if shown[a] == shown[b] else abs(v) < Fraction(16, 10000)
                       for (a, b), v in corr.items())
            for a, b in combinations(shown, 2):
                i, j = shown[a], shown[b]
                shared = len(set(prefix[i]) & set(prefix[j]))
                v = seq[tuple(sorted((a, b)))]
                if i == j:
                    assert v > Fraction(6, 1000)
                else:
                    assert Fraction(2 * shared, 10000) <= v < Fraction(1 + 2 * shared, 10000)
            saved[label].append({"knots": n, "visible_by_holder_in_birth_order": [exposed[i] for i in range(n)],
                                 "physical_assignments": count, "full": summarize(prefix, corr), "successive": summarize(prefix, seq)})
        all_full[label] = corr
        all_successive[label] = {p: seq[p] for p in corr}
    assert all_full["early_double"] == all_full["late_double"]
    order_changes = [p for p in all_successive["early_double"]
                     if all_successive["early_double"][p] != all_successive["late_double"][p]]
    data = {"histories": saved, "same_final_full_correlations": True, "changed_final_successive_pairs": len(order_changes),
            "literal_two_knot": literal_two(histories["early_double"][:2]),
            "local_moments_with_zero_or_one_visible": {str(i): [local(i, h) for h in range(i + 1)] for i in (7, 8)}}
    if order_changes:
        a = min(order_changes)
        data["order_change_witness"] = {"pair": a, "early": str(all_successive["early_double"][a]),
                                        "late": str(all_successive["late_double"][a])}
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    options = parser.parse_args()
    print(json.dumps(census(options.pilot), indent=2))
