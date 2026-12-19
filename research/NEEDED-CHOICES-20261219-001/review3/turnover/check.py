"""Exact small counts for replacement, split groups, and parity restoration."""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
import json
import resource
import sys
from time import perf_counter


def parity(w):
    return w.bit_count() % 2


def mixed(w, mask):
    return w & mask not in (0, mask)


def names_mask(names):
    return sum(1 << n for n in names)


def history(n, pairs):
    available = set(range(n))
    past = []
    components = [{i} for i in range(n)]
    for i, (a, b) in enumerate(pairs):
        assert a != b and {a, b} <= available
        issue = set(range(n + 6*i, n + 6*(i+1)))
        both = [c for c in components if a in c or b in c]
        components = [c for c in components if c not in both] + [issue.union(*both)]
        available = (available - {a, b}) | issue
        past.append((a, b, names_mask(issue)))
    cuts = []
    for c in components:
        old = names_mask(c & set(range(n)))
        live = names_mask(c & available)
        writes = sum(a in c for a, _, _ in past)
        cuts.append((old, live, writes))
    return past, sorted(available), cuts


def predecessors(current, past, physical):
    stage = {current}
    for a, b, group in reversed(past):
        prior = set()
        for state in stage:
            if physical and not mixed(state, group):
                return set()
            bit = 1 ^ parity(state & group)
            rest = state & ~group
            prior.add(rest | (bit << b))
            prior.add(rest | (1 << a) | ((1 ^ bit) << b))
        stage = prior
    return stage


def pack(word, names):
    return sum(((word >> i) & 1) << j for i, j in enumerate(names))


def restoration(n, pairs):
    past, available, cuts = history(n, pairs)
    if len(available) <= 12:
        current = {pack(w, available) for w in range(2**len(available))}
    else:
        current = set()
        full = names_mask(available)
        for signs in product((0, 1), repeat=len(cuts)):
            base = sum((live & -live) * bit for (_, live, _), bit in zip(cuts, signs))
            current.update((base, base ^ full))
            for a, b in combinations(available, 2):
                current.add(base ^ (1 << a) ^ (1 << b))
    for w in current:
        expect = {u for u in range(2**n)
                  if all((parity(u & old) ^ parity(w & live) ^ (count % 2)) == 0
                         for old, live, count in cuts)}
        assert predecessors(w, past, False) == expect
    return dict(opening=n, length=len(pairs), final_names=len(available),
                components=[c[0].bit_count() for c in cuts], current_words_checked=len(current))


def subset_trial():
    mask = 63
    old = {w for w in range(4096) if parity(w) and mixed(w, mask) and mixed(w, mask << 6)}
    sizes = [len(old)]
    current = old
    for j in range(5):
        f = (1 << j) | (1 << (6 + j))
        current = {w for w in current if w ^ f in current}
        sizes.append(len(current))
        if j == 3:
            assert current == {w for w in old if mixed(w, 48) and mixed(w, 48 << 6)}
    assert not current
    return sizes


def physical(opening, n, pairs):
    past, living, _ = history(n, pairs)
    result = set()
    for w in range(2**len(living)):
        current = pack(w, living)
        old = predecessors(current, past, True)
        if old and old <= opening:
            result.add(w)
    return result


def controls():
    initial = {1, 2}
    one = physical(initial, 2, [(0, 1)])
    assert one == {x for x in range(64) if mixed(x, 63) and not parity(x)}
    two = physical(initial, 2, [(0, 1), (2, 3)])
    splits = [3 << j for j in (0, 2, 4, 6, 8)]
    split_ref = {w for w in range(1024) if all(mixed(w, m) for m in splits)}
    assert len(two) == 432 and len(split_ref) == 32 and split_ref < two
    unused_source = {w for w in range(16) if mixed(w, 7) and not parity(w)}
    unused = physical(unused_source, 4, [(0, 1)])
    assert unused == {w for w in range(256)
                      if mixed(w, 3) and mixed(w, 252) and not parity(w & 252)}
    return dict(separate_even_six=len(one), second_draw=len(two),
                surviving_in_split_reference=len(split_ref & two), split_reference=len(split_ref),
                excluded_by_split_reference=len(two - split_ref), one_unspent_in_triple=len(unused))


def merged_counts(s):
    sign = [parity(w) for w in range(64)]
    all_bits = (1 << (6*s)) - 1
    counts = Counter()
    for w in range(1 << (6*s)):
        vector = sum(sign[(w >> (6*i)) & 63] << i for i in range(s))
        counts[vector] += 1
    out = {}
    for exterior, holes in [('empty', (0, all_bits)), ('zero', (0,)),
                            ('one', (all_bits,)), ('mixed', ())]:
        temp = counts.copy()
        for w in holes:
            vector = sum(sign[(w >> (6*i)) & 63] << i for i in range(s))
            temp[vector] -= 1
        least = Fraction(min(temp.values()), sum(temp.values()))
        assert least >= Fraction(15, 31)**s
        out[exterior] = str(least)
    return out


def fixed_exterior():
    results = {}
    for s in (0, 1):
        words = [x for x in range(1, 63) if parity(x) == s]
        row = {}
        for k in range(1, 7):
            blocked = 0
            for subset in combinations(range(6), k):
                mask = names_mask(subset)
                for letter in (0, mask):
                    if not any((w & mask) == letter for w in words):
                        blocked += 1
            if k <= 4:
                assert blocked == 0
            row[k] = blocked
        results[s] = row
    rate = (Fraction(31,30)**3) * (1 - Fraction(15,31)**3)
    assert rate == Fraction(3302,3375) < 1
    actual = {w for w in range(4096) if all(mixed(w, m) and not parity(w & m)
                                             for m in (63, 63 << 6))}
    parts = dict(intact=[63, 63 << 6], merged=[4095], split_fives=[31, 31 << 6],
                 exchanged_last=[31 | (1 << 11), (31 << 6) | (1 << 5)])
    density = {}
    for name, masks in parts.items():
        ref = {w for w in range(4096) if not parity(w) and all(mixed(w, m) for m in masks)}
        assert actual <= ref
        density[name] = str(Fraction(len(actual), len(ref)))
    return dict(impossible_constant_restrictions=results, envelope_rate=str(rate),
                two_even_issues_in_containing_references=density)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    options = parser.parse_args()
    limit = 1024**3
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
    start = perf_counter()
    cases = [(2, [(0, 1)]), (2, [(0, 1), (2, 3)])]
    if not options.pilot:
        cases += [(4, [(0, 1), (2, 3)]), (4, [(0, 1), (2, 3), (4, 10)]),
                  (5, [(0, 1), (2, 5), (3, 11), (6, 12)]),
                  (6, [(0, 1), (2, 3), (4, 5), (6, 12), (18, 24), (7, 13)])]
    largest = 1 if options.pilot else 3
    out = dict(restorations=[restoration(n, p) for n, p in cases],
               repeated_cross=subset_trial(), controls=controls(),
               merged={s: merged_counts(s) for s in range(1, largest + 1)},
               split_envelope=fixed_exterior())
    print(json.dumps(out, indent=2))
    print(f'{perf_counter() - start:.4f} seconds; peak RSS {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss} KiB',
          file=sys.stderr)
