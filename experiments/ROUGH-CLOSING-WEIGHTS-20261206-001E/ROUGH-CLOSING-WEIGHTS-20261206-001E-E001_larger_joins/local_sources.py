"""Enumerate the archived signed role order using exact short-cycle pruning."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations, product
from time import perf_counter

import numpy as np
from pysat.solvers import Cadical195

from directed_cost import DirectedCosts
from earlier import (
    FirstJoin, ParentFeasibility, Section, canonical, holds_pair, pair_donors,
    parents_on, proper_first_word, variants_on,
)


def literals(pins):
    return [v + 1 if bit else -(v + 1) for v, bit in pins]


def first_sources(base, distances):
    """An absent mixed four-word has a short cyclic support or a written triple."""
    donors = pair_donors(base)
    inventory = sorted(donors)
    first, second = np.asarray(inventory, dtype=np.int32).T
    d = distances
    centres = {pub: tuple(sorted(set(base[c]) - set(pub))[0] for c in donors[pub]) for pub in inventory}
    available = set(inventory)
    sources, counts = [], Counter()
    with Section(base) as guarded, Cadical195(bootstrap_with=[literals(zip(r, (bit,) * 3))
                                                              for r in base for bit in (0, 1)]) as intact:
        slots = {value: i for i, value in enumerate(guarded.guards)}
        t = ParentFeasibility(guarded)

        @lru_cache(maxsize=65536)
        def permits(pins, cut=None):
            if pins is None:
                return False
            return bool(t.witness(pins, cut)) if cut is not None else intact.solve(assumptions=literals(pins))

        @lru_cache(maxsize=65536)
        def releasable(pins):
            assert pins is not None and not permits(pins)
            assert not guarded.board.solve(assumptions=[*guarded.guards, *literals(pins)])
            return tuple(sorted(slots[a] for a in guarded.board.get_core() if a in slots))

        for p, q in inventory:
            public = p, q
            # Fix p as the first position of every four-name directed cycle.
            shortest = np.full(len(inventory), 7, dtype=np.int32)
            for a, b, c in permutations((q, first, second)):
                np.minimum(shortest, d[p, a] + d[a, b] + d[b, c] + d[c, p], out=shortest)
            close = (shortest <= 6) & (first != p) & (first != q) & (second != p) & (second != q)
            selected = {inventory[int(index)] for index in np.flatnonzero(close)}
            counts['held_feeders_on_short_cycles'] += len(selected)
            # A written (p,q,h) can already block h=0 under p=q=0.
            direct = {row for h in centres[public] for row in available if h in row and not set(row) & {p, q}}
            explicit = {pair for row in selected for pair in permutations(row)}
            direct_or_explicit = sorted(explicit | {pair for row in direct for pair in permutations(row)})
            for bits in product((0, 1), repeat=2):
                signs = tuple(zip(public, bits, strict=True))
                directed = direct_or_explicit if bits == (0, 0) else sorted(explicit)
                forced = {}
                for m, h in directed:
                    minus = canonical((*signs, (m, 1), (h, 0)))
                    plus = canonical((*signs, (m, 1), (h, 1)))
                    if permits(minus) or not permits(plus):
                        continue
                    cuts = tuple(c for c in releasable(minus) if holds_pair(donors, (m, h), c) and permits(minus, c))
                    if cuts:
                        forced[m, h] = cuts
                for one, two in combinations(forced, 2):
                    if set(one) & set(two):
                        continue
                    before = canonical((*signs, (one[0], 1), (two[0], 1)))
                    if not permits(before):
                        continue
                    counts['two_forced_feeders'] += 1
                    feeds = one, two
                    if not proper_first_word(permits, public, feeds):
                        continue
                    counts['proper_source_reading'] += 1
                    separate = []
                    for own, other in ((one, two), (two, one)):
                        want = canonical((*before, (own[1], 0), (other[1], 1)))
                        bypass = canonical((*signs, (other[0], 1), (other[1], 0)))
                        separate.append(tuple(c for c in forced[own] if holds_pair(donors, other, c)
                                              and permits(want, c) and not permits(bypass, c)))
                    cuts = tuple((i, j) for i, j in product(*separate) if i != j)
                    if cuts:
                        sources.append(FirstJoin(public, signs, feeds, cuts))
                        counts['two_crossed_lower_cuts'] += 1
                        counts['source_cut_assignments'] += len(cuts)
        counts['held_public_pairs_opened'] = len(inventory)
        counts['first_source_distinct_sat_queries'] = permits.cache_info().misses
        counts['literal_omission_core_queries'] = releasable.cache_info().misses
    return tuple(sources), dict(counts)


def inventory(rows):
    start = perf_counter()
    radius = DirectedCosts(rows)
    t = perf_counter()
    sources, counts = first_sources(rows, radius.distances)
    u = perf_counter()
    with Section(rows) as board:
        assert board.witness(()) is not None
        parents, details = parents_on(ParentFeasibility(board), sources)
    variants = variants_on(parents)
    return radius, sources, parents, variants, counts | details | {
        'seconds_directed_costs': t - start, 'seconds_exact_source_rows': u - t,
        'seconds_older_parents_and_variants': perf_counter() - u,
    }
