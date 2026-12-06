"""Enumerate signed first sources over a recorded subset of held public pairs."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations, product


def literal(name, bit):
    return (name + 1) if bit else -(name + 1)


def canonical(values):
    result = {}
    for name, bit in values:
        if name in result and result[name] != bit:
            return None
        result[name] = bit
    return tuple(sorted(result.items()))


def presence(board):
    @lru_cache(maxsize=32768)
    def permits(pins, omitted=None):
        if pins is None:
            return False
        on = board.guards if omitted is None else tuple(-g if i == omitted else g for i, g in enumerate(board.guards))
        return board.board.solve(assumptions=[*on, *(literal(v, b) for v, b in pins)])
    return permits


def proper_first_word(permits, public, feeds):
    """At a fixed original input the branch output can equal any payer input."""
    axes = (*public, *(m for m, _ in feeds))
    contributors = tuple(v for pair in feeds for v in pair)
    allowed = set()
    for tail in product((0, 1), repeat=3):
        word = (0, *tail)
        pinned = canonical(zip(axes, word, strict=True))
        if not permits(pinned):
            return False
        for b in (0, 1):
            if any(permits(canonical((*pinned, (v, b)))) for v in contributors):
                result = (*word, b)
                allowed.add(result)
                allowed.add(tuple(1-x for x in result))
    return len(allowed) < 32 and all(len({w[:i] + w[i+1:] for w in allowed}) == 16 for i in range(5))


def first_source_rows(board, donors, public_pairs, first_join, holds_pair):
    """Keep all distinct crossed-cut assignments for each proper first read."""
    permits = presence(board)
    catalogue, counts = [], Counter()
    for public in public_pairs:
        directed = sorted(p for pair in donors if not set(pair) & set(public) for p in permutations(pair))
        for bits in product((0, 1), repeat=2):
            signs = tuple(zip(public, bits, strict=True))
            force = {}
            for m, h in directed:
                minus = canonical((*signs, (m, 1), (h, 0)))
                plus = canonical((*signs, (m, 1), (h, 1)))
                if permits(minus) or not permits(plus):
                    continue
                cuts = tuple(c for c in range(len(board.base)) if holds_pair(donors, (m, h), c) and permits(minus, c))
                if cuts:
                    force[m, h] = cuts
            for one, two in combinations(force, 2):
                if set(one) & set(two):
                    continue
                before = canonical((*signs, (one[0], 1), (two[0], 1)))
                if not permits(before):
                    continue
                counts["two_forced_feeders"] += 1
                feeds = (one, two)
                if not proper_first_word(permits, public, feeds):
                    continue
                counts["proper_source_reading"] += 1
                separate_cuts = []
                for own, other in ((one, two), (two, one)):
                    want = canonical((*before, (own[1], 0), (other[1], 1)))
                    bypass = canonical((*signs, (other[0], 1), (other[1], 0)))
                    separate_cuts.append(tuple(c for c in force[own] if holds_pair(donors, other, c) and permits(want, c) and not permits(bypass, c)))
                assignments = tuple((i, j) for i, j in product(*separate_cuts) if i != j)
                if assignments:
                    catalogue.append(first_join(public, signs, feeds, assignments))
                    counts["two_crossed_lower_cuts"] += 1
                    counts["source_cut_assignments"] += len(assignments)
    counts["held_public_pairs_opened"] = len(public_pairs)
    counts["first_source_distinct_sat_queries"] = permits.cache_info().misses
    return tuple(catalogue), dict(counts)


def public_window(held, n, *, prefix=None, full_public=False):
    if n < 60 or full_public:
        ranks = tuple(range(len(held)))
        mode = "full"
    else:
        cells = min(32, len(held))
        ranks = tuple(((2*k + 1) * len(held)) // (2*cells) for k in range(cells))
        mode = "32_evenly_spread_held_public_pair_ranks"
    declared = len(ranks)
    if prefix is not None:
        ranks = ranks[:prefix]
    return {"mode": mode, "held_count": len(held), "declared_count": declared, "opened_count": len(ranks),
            "ranks_zero_based": ranks, "pairs": tuple(held[i] for i in ranks),
            "unopened_within_declared": declared - len(ranks), "outside_declared_frame": len(held) - declared}
