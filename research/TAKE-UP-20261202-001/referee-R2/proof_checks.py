"""Finite checks for the closure, pair-order, and start qualifications in the proof."""

import argparse
import json
from collections import Counter
from itertools import combinations, islice, permutations, product
from math import comb, factorial
from time import perf_counter


T7 = ((0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7), (2, 4, 7), (2, 4, 8), (2, 5, 8))
K222 = tuple(product(range(2), range(2, 4), range(4, 6)))


class Assignments:
    """One integer stores the member indicators of a set of binary assignments."""

    def __init__(self, size):
        self.full = (1 << (2**size)) - 1
        self.words = {}
        one = [sum(1 << row for row in range(2**size) if row & (1 << v)) for v in range(size)]
        for width in (2, 3):
            for names in combinations(range(size), width):
                words = []
                for code in range(2**width):
                    mask = self.full
                    for index, v in enumerate(names):
                        mask &= one[v] if code & (1 << index) else self.full ^ one[v]
                    words.append(mask)
                self.words[names] = words

    def nae(self, names):
        words = self.words[names]
        return self.full ^ (words[0] | words[-1])


def check_missing_shapes():
    tables = Assignments(3)
    counts = Counter()
    for missing_pairs in range(16):
        missing = {w for i in range(4) if missing_pairs & (1 << i) for w in (i, 7 - i)}
        rows = sum(1 << w for w in range(8) if w not in missing)
        if all(rows & word for t, words in tables.words.items() if len(t) == 2 for word in words):
            counts[len(missing)] += 1
            assert len(missing) in (0, 2)
    assert counts == {0: 1, 2: 4}
    return {"complement-closed three-place relations": 16, "with all pairs free, by missing words": counts}


def check_subsets(pattern, pilot):
    size = max(max(t) for t in pattern) + 1
    tables = Assignments(size)
    by_law = [tables.nae(t) for t in pattern]
    index = {t: i for i, t in enumerate(pattern)}
    all_laws = (1 << len(pattern)) - 1
    rows = [tables.full]
    closed = []
    close = []
    implied_extras = absent_pair_examples = 0
    for mask in range(all_laws + 1):
        if mask:
            last = mask & -mask
            rows.append(rows[mask ^ last] & by_law[last.bit_length() - 1])
        allowed = rows[mask]
        held = [t for i, t in enumerate(pattern) if mask & (1 << i)]
        distinct = sorted({v for t in held for v in t})
        held_pairs = {p for t in held for p in combinations(t, 2)}
        assert allowed and all(allowed & word for p in combinations(distinct, 2) for word in tables.words[p])
        completed = mask
        for t in combinations(distinct, 3):
            missing = tuple(i for i, word in enumerate(tables.words[t]) if not allowed & word)
            if missing:
                assert missing == (0, 7) and t in index
                if t not in held:
                    assert all(p in held_pairs for p in combinations(t, 2))
                    implied_extras += 1
                completed |= 1 << index[t]
            elif t in index and any(p not in held_pairs for p in combinations(t, 2)):
                absent_pair_examples += 1
        close.append(completed)
        if completed == mask:
            closed.append(mask)
    for mask, completed in enumerate(close):
        assert rows[mask] == rows[completed] and close[completed] == completed

    neighbours = [sum(1 << j for j, u in enumerate(pattern) if len(set(t) & set(u)) == 2) for t in pattern]
    order_limit = 100 if pilot else factorial(len(pattern))
    legal = laying_events = 0
    laying_counts = Counter()
    for order in islice(permutations(range(len(pattern))), order_limit):
        offered = held = 1 << order[0]
        total_laid = 0
        for i in order[1:]:
            if not offered & neighbours[i]:
                break
            offered |= 1 << i
            if held & (1 << i):
                continue
            assert held & neighbours[i]
            proposed = held | (1 << i)
            held = close[proposed]
            total_laid += (held ^ proposed).bit_count()
        else:
            assert held == all_laws
            legal += 1
            laying_events += total_laid
            laying_counts[total_laid] += 1
    result = {
        "laws": len(pattern), "subsets checked": len(close), "closed subsets": len(closed),
        "allowed states on full stage": rows[-1].bit_count(),
        "closed subsets by number held": Counter(m.bit_count() for m in closed),
        "extra implied laws across all subsets": implied_extras,
        "missing target laws with held distinctions and an absent pair checked free": absent_pair_examples,
        "complete orders tested": order_limit, "pair orders tested, all reached full stage": legal,
        "pair orders by implied knots laid": laying_counts, "implied knots across these orders": laying_events,
    }
    if pattern == K222:
        accepted = (0, 1, 2, 3, 4)
        prefix = 0
        for i in accepted:
            assert not prefix or prefix & neighbours[i]
            prefix |= 1 << i
            assert close[prefix] == prefix
        assert all(rows[prefix] != rows[prefix ^ (1 << i)] for i in accepted)
        proposal = 7
        proposed = prefix | (1 << proposal)
        assert prefix & neighbours[proposal]
        extras = [i for i in range(8) if (close[proposed] ^ proposed) & (1 << i)]
        assert extras == [5, 6]
        result["same attempted proposal at a stage with all laws needed for its states"] = {
            "accepted birth sequence including founder": [pattern[i] for i in accepted],
            "next attempted birth": pattern[proposal],
            "unbounded rule lays; refusing rule rejects this proposal": [pattern[i] for i in extras],
        }
    return result


def check_three_group_pairs():
    # For 2,2,2, the preceding predicate can be checked for each explicitly missing pair,
    # including a target on distinctions not yet held. The full assignment is the certificate.
    counts = Counter()
    for law_mask in range(1 << len(K222)):
        held = [t for i, t in enumerate(K222) if law_mask & (1 << i)]
        for t in K222:
            for p in combinations(t, 2):
                if any(set(p) <= set(u) for u in held):
                    continue
                other_group = next(v // 2 for v in t if v not in p)
                zero = set(p) | {2 * other_group, 2 * other_group + 1}
                assert set(t) <= zero
                assert all(0 < len(zero & set(u)) < 3 for u in held)
                counts[len(held)] += 1
    return {"checked missing-pair witnesses": sum(counts.values()), "by laws held": counts}


def check_copy_order():
    # A height-two distinction is its group plus its two digits in that group.
    laws = [tuple((g, first[g], last[g]) for g in range(3)) for first, last in product(T7, repeat=2)]
    copy = {i for i in range(len(laws)) if i % 7 == 0}
    outside = set(range(len(laws))) - copy
    first = 3  # the word (0, 3) in the enumeration of pairs of T7 laws
    largest_overlap = max(len(set(laws[first]) & set(laws[i])) for i in copy)
    assert largest_overlap == 0
    order = [first]
    for i in order:
        for j in sorted(outside - set(order)):
            if len(set(laws[i]) & set(laws[j])) == 2:
                order.append(j)
    assert set(order) == outside
    return {"laws in copy": len(copy), "first word as T7 law indices": [0, 3],
            "largest overlap of first law with a copy law": largest_overlap,
            "laws reached in a pair order on the complement alone": len(order),
            "order as T7 law-index words": [divmod(i, 7) for i in order]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="use the first 100 complete orders per pattern")
    args = parser.parse_args()
    started = perf_counter()
    result = {
        "order coverage": "pilot prefix" if args.pilot else "all labelled permutations of both patterns",
        "missing-word shapes": check_missing_shapes(),
        "seven-law pattern": check_subsets(T7, args.pilot),
        "complete two-by-two-by-two pattern": check_subsets(K222, args.pilot),
        "three-group missing-pair certificates": check_three_group_pairs(),
        "copy-start order with an illegal first birth": check_copy_order(),
    }
    for size, row in ((9, result["seven-law pattern"]), (6, result["complete two-by-two-by-two pattern"])):
        row["full-stage pairs checked"] = comb(size, 2)
        row["full-stage triples checked"] = comb(size, 3)
    result["elapsed seconds"] = round(perf_counter() - started, 4)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
