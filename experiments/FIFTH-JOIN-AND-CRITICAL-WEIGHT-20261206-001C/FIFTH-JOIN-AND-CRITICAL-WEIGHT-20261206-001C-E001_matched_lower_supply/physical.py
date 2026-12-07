"""One physical source and rank policy for all closing weights."""

from bisect import bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, permutations, product, zip_longest
from pathlib import Path
from random import Random
from time import perf_counter
import sys

import numpy as np


FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
TICKET = FAMILY.parent.name
OUT = ROOT / 'artifacts' / TICKET / FAMILY.name
ARCH = 'ROUGH-CLOSING-WEIGHTS-20261206-001E'
PREVIOUS = ROOT / 'experiments' / ARCH / (ARCH + '-E001_larger_joins')
sys.path.insert(0, str(PREVIOUS))
from earlier import (FirstJoin, Limits, Lower, OriginalScreen, Section, canonical, certificate, file_sha,
                     holds_pair, names, object_sha, pair_donors, parents_on, proper_first_word,
                     read, save, signed_context, signed_lower, variants_on)
from directed_cost import DirectedCosts
from job import INDEX, PREFIXES
from plain_cohorts import PlainCohorts
from lower_frames import audit
from panel_cycles import CyclicReading

FEEDERS_PER_KIND = 12
FIRST_TRIALS = 12
PARENTS_PER_WEDGE = 10


def rng(*key):
    return Random(int.from_bytes(sha256('|'.join(map(str, (TICKET, *key))).encode()).digest(), 'big'))


def choose(values, take, *key):
    items = list(values)
    if len(items) <= take:
        return items
    return [items[i] for i in sorted(rng(*key).sample(range(len(items)), take))]


class IntactWords:
    """The height difference constraints for a specified bit word on an intact rough lower."""
    def __init__(self, geometry):
        self.distances = geometry.distances.tolist()
        self.color = geometry.tags
        self.permits = lru_cache(maxsize=131072)(self._permits)

    def _permits(self, pins):
        axes = [v for v, _ in pins]
        residues = [self.color[v] + 3 * ((self.color[v] & 1) ^ b) for v, b in pins]
        weights = [[(self.distances[a][b] - r_b + r_a) // 6 for b, r_b in zip(axes, residues)]
                   for a, r_a in zip(axes, residues)]
        dist = [0] * len(axes)
        for _ in axes:
            changed = False
            for i, row in enumerate(weights):
                for j, w in enumerate(row):
                    if dist[i] + w < dist[j]:
                        dist[j] = dist[i] + w
                        changed = True
            if not changed:
                return True
        return not axes


def lower(weight, tape, n):
    path = PREFIXES / f'w{weight:03d}_s{tape:02d}.json.gz'
    idx, = (r for r in read(INDEX) if r['file'] == path.name)
    assert idx['compressed_sha256'] == file_sha(path)
    original = read(path)
    rows = tuple(map(tuple, original['knots']))
    assert (original['weight_hundredths'], original['seed_id']) == (weight, tape)
    assert object_sha(rows) == idx['knots_sha256'] == original['knots_sha256']
    end = next(i for i, row in enumerate(rows, 1) if row[-1] == n - 1)
    rows = rows[:end]
    assert set(v for row in rows for v in row) == set(range(n))
    checked = audit(rows)
    checked.pop('offered_knots')
    source = {'path': str(path.relative_to(ROOT)), 'sha256': idx['compressed_sha256'],
              'seed': original['seed_integer'], 'tape': tape, 'weight_hundredths': weight,
              'first_attainment_knots': end, 'base_sha256': object_sha(rows), 'lower_check': checked}
    return Lower(f'w{weight:03d}-s{tape:02d}-n{n}', n, rows, tuple(range(n)), source)


def source_rows(rows, geometry, public_limit=None):
    """Full held-pair inventory; bounded feeders, first-source trials and literal cuts."""
    d = geometry.distances
    donors = pair_donors(rows)
    held = tuple(sorted(donors))
    first, second = np.asarray(held, dtype=np.int32).T
    adjoining = defaultdict(set)
    for a, b in held:
        adjoining[a].add(b)
        adjoining[b].add(a)
    public_frame = held if public_limit is None else held[:public_limit]
    counts = Counter(held_public_available=len(held), held_public_read=len(public_frame))
    result = []
    intact_words = IntactWords(geometry)
    with Section(rows) as guarded, PlainCohorts(guarded) as plain:
        @lru_cache(maxsize=131072)
        def permits(pins, omitted=None):
            if pins is None:
                return False
            if omitted is None:
                return intact_words.permits(pins)
            literals = [v+1 if sign else -v-1 for v, sign in pins]
            sat = plain.for_cut(omitted)
            return sat.solve(assumptions=literals)

        for public in public_frame:
            p, q = public
            hidden = {next(v for v in rows[c] if v not in public): c for c in donors[public]}
            direct = {(m, h) for h in hidden for m in adjoining[h] if m not in public}
            best = np.full(len(held), 7, dtype=np.int32)
            for a, b, c in permutations((q, first, second)):
                np.minimum(best, d[p, a] + d[a, b] + d[b, c] + d[c, p], out=best)
            near = (best <= 6) & (first != p) & (first != q) & (second != p) & (second != q)
            indirect = {pair for i in np.flatnonzero(near) for pair in permutations(held[i])} - direct
            counts['potential_direct_feeders'] += len(direct)
            counts['potential_other_short_feeders'] += len(indirect)
            proposed = [(pair, True) for pair in choose(sorted(direct), FEEDERS_PER_KIND, 'direct', *public)]
            proposed += [(pair, False) for pair in choose(sorted(indirect), FEEDERS_PER_KIND, 'indirect', *public)]
            signs = ((p, 0), (q, 0))
            forced = {}
            for (m, h), is_direct in proposed:
                counts['direct_feeder_trials' if is_direct else 'other_short_feeder_trials'] += 1
                minus = canonical((*signs, (m, 1), (h, 0)))
                plus = canonical((*signs, (m, 1), (h, 1)))
                if (not is_direct and permits(minus)) or not permits(plus):
                    continue
                if is_direct:
                    possible = [hidden[h]]
                else:
                    # This finite source menu tests every physical knot holding
                    # at least two of the four named feeder/public distinctions.
                    possible = sorted({k for pair in combinations(sorted((p, q, m, h)), 2)
                                       for k in donors.get(pair, ())})
                cuts = tuple(k for k in possible if holds_pair(donors, (m, h), k) and permits(minus, k))
                if cuts:
                    forced[m, h] = cuts
            strata = defaultdict(list)
            for a, b in combinations(sorted(forced), 2):
                if not set(a) & set(b):
                    strata[int(a in direct) + int(b in direct)].append((a, b))
            # Match a physical trial budget, alternating double-direct, mixed and neither.
            buckets = [rng('feed-pair', k, *public).sample(strata[k], min(len(strata[k]), FIRST_TRIALS))
                       for k in (2, 1, 0)]
            offered = [x for level in zip_longest(*buckets) for x in level if x is not None][:FIRST_TRIALS]
            counts['compatible_first_pairs_before_quota'] += sum(map(len, strata.values()))
            for a, b in offered:
                counts['first_source_trials'] += 1
                before = canonical((*signs, (a[0], 1), (b[0], 1)))
                if not permits(before) or not proper_first_word(permits, public, (a, b)):
                    continue
                choices = []
                for own, other in ((a, b), (b, a)):
                    target = canonical((*before, (own[1], 0), (other[1], 1)))
                    bypass = canonical((*signs, (other[0], 1), (other[1], 0)))
                    choices.append([k for k in forced[own] if holds_pair(donors, other, k) and
                                    permits(target, k) and not permits(bypass, k)])
                legal = [(i, j) for i, j in product(*choices) if i != j]
                if legal:
                    selected = choose(legal, 1, 'two-cuts', *public, *a, *b)
                    result.append(FirstJoin(public, signs, (a, b), tuple(selected)))
                    counts['paid_source_cut_assignments_before_quota'] += len(legal)
            counts['intact_or_omission_queries_cached'] = permits.cache_info().misses
    counts['distinct_first_sources'] = len(result)
    return result, counts


class Presence:
    def __init__(self, rows, plain):
        self.base = rows
        self.plain = plain

    def witness(self, conditions, cut=None):
        if conditions is None:
            return None
        solver = self.plain.solver if cut is None else self.plain.for_cut(cut)
        return True if solver.solve(assumptions=[v+1 if b else -v-1 for v, b in conditions]) else None


def four_parents(rows, leaves):
    at = defaultdict(list)
    for leaf in leaves:
        for v in leaf.public:
            at[v].append(leaf)
    counts = Counter()
    parents = []
    with Section(rows) as guard, PlainCohorts(guard) as plain:
        board = Presence(rows, plain)
        for x, group in sorted(at.items()):
            pool, stats = parents_on(board, group)
            counts.update(stats)
            by_wedge = defaultdict(list)
            for item in pool:
                wedge = tuple(sorted(leaf.public for leaf in item.leaves))
                assert set(wedge[0]) & set(wedge[1]) == {x}
                by_wedge[wedge].append(item)
            for wedge, options in sorted(by_wedge.items()):
                parents.extend(choose(options, PARENTS_PER_WEDGE, 'four', *wedge[0], *wedge[1]))
            counts['public_wedges_with_four_roles'] += len(by_wedge)
    counts['distinct_kept_four_roles'] = len(parents)
    return tuple(parents), variants_on(parents), counts


def physical_frame(parents, variants):
    """Unrank exactly the slots with one shared signed public and eight different cuts."""
    public_bins = defaultdict(list)
    v_shape, v_one = [], []
    for i, v in enumerate(variants):
        v_shape.append(sum(1 << n for n, _ in v.pins))
        v_one.append(sum(1 << n for n, bit in v.pins if bit))
        for name, bit in v.pins:
            if name in parents[v.parent].public:
                public_bins[name, bit].append(i)
    groups = []
    ends, bins = [], []
    total = 0
    counts = Counter()
    for key, group in sorted(public_bins.items()):
        x, _ = key
        by_name, by_cut = defaultdict(int), defaultdict(int)
        for k, i in enumerate(group):
            bit = 1 << k
            for n in names(v_shape[i] ^ (1 << x)):
                by_name[n] |= bit
            for cut in parents[variants[i].parent].cuts:
                by_cut[cut] |= bit
        chunk_start = total
        remaining = (1 << len(group)) - 1
        for k, i in enumerate(group):
            remaining ^= 1 << k
            eligible = remaining
            for n in names(v_shape[i] ^ (1 << x)):
                eligible &= ~by_name[n]
            one = eligible.bit_count()
            counts['single_shared_signed_public'] += one
            if not one:
                continue
            for cut in parents[variants[i].parent].cuts:
                eligible &= ~by_cut[cut]
            if eligible:
                total += eligible.bit_count()
                groups.append((key, i, group, eligible))
                ends.append(total)
        counts['nominal_within_public'] += len(group) * (len(group)-1) // 2
        if total > chunk_start:
            bins.append((key, chunk_start, total))
    counts['eight_distinct_structural'] = total
    return groups, ends, bins, v_shape, v_one, counts


def bin_permutation(lo, hi, generator):
    """Lazy uniform ordering of one bin, using storage only for visited positions."""
    size = hi - lo
    swapped = {}
    while size:
        slot = generator.randrange(size)
        value = swapped.get(slot, slot)
        size -= 1
        if slot != size:
            swapped[slot] = swapped.get(size, size)
        swapped.pop(size, None)
        yield lo + value


def sample_ranks(bins, total, quota, identity):
    """One fixed per-roster budget; half uniform and half balanced over active publics."""
    counts = Counter()
    take = min(total, quota)
    if total <= quota:
        order = {pos: pos + 1 for pos in range(total)}
        counts['exhausted_full_physical_frame'] = 1
        counts['exhaustive_slots'] = total
    else:
        globally = rng('eight-uniform', identity).sample(range(total), take // 2)
        order = {pos: i for i, pos in enumerate(globally, 1)}
        counts['all_rank_slots'] = len(order)
        shuffled = rng('eight-bins', identity).sample(bins, len(bins))
        streams = [bin_permutation(lo, hi, rng('eight-public', identity, key)) for key, lo, hi in shuffled]
        while len(order) < take:
            still_live = []
            for stream in streams:
                for pos in stream:
                    if pos not in order:
                        order[pos] = len(order) + 1
                        still_live.append(stream)
                        break
                if len(order) == take:
                    break
            streams = still_live
            assert streams or len(order) == take
        counts['balanced_public_rank_slots'] = take - len(globally)
    counts['distinct_inner_ranks'] = len(order)
    return order, counts


def structural_bank(board, parents, variants, geometry, *, quota=262144, max_roles=4096, identity=''):
    found = []
    started = perf_counter()
    groups, ends, bins, shapes, ones, counts = physical_frame(parents, variants)
    order, rank_counts = sample_ranks(bins, counts['eight_distinct_structural'], quota, identity)
    counts.update(rank_counts)
    rank_digest = sha256()
    for rank in order:
        rank_digest.update(rank.to_bytes(8, 'little'))
    counts['chosen_ranks_sha256_le_u64'] = rank_digest.hexdigest()
    by_chunk = defaultdict(list)
    for rank, position in order.items():
        k = bisect_right(ends, rank)
        by_chunk[k].append((rank - (ends[k-1] if k else 0), position, rank))
    jobs = []
    for chunk, samples in sorted(by_chunk.items()):
        key, left, group, permitted = groups[chunk]
        loc = tuple(names(permitted))
        for local, position, rank in samples:
            jobs.append((position, rank, key, left, group[loc[local]]))
    jobs.sort()
    del by_chunk, order, groups, ends
    assert len(jobs) == counts['distinct_inner_ranks']
    frame_seconds = perf_counter() - started
    hidden = [tuple(h for leaf in p.leaves for m, h in leaf.feeds) for p in parents]
    exact = CyclicReading(geometry.distances)
    with Section(board.rows) as guard, PlainCohorts(guard) as cohort:
        for position, rank, key, left, right in jobs:
            axes = shapes[left] | shapes[right]
            one = ones[left] | ones[right]
            zero = axes ^ one
            pair = [(variants[i], parents[variants[i].parent], hidden[variants[i].parent]) for i in (left, right)]
            status = signed_lower(cohort, pair, zero, one)
            counts[status] += 1
            if status != 'signed_eight':
                continue
            reading = exact.check(axes)
            counts['individual_' + reading['status']] += 1
            if reading['status'] != 'full':
                continue
            found.append((position, rank, key, left, right, zero, one))
        chosen = choose(found, max_roles, 'retained-roles', identity)
        result = []
        for position, rank, key, left, right, zero, one in chosen:
            pair = [(variants[i], parents[variants[i].parent], hidden[variants[i].parent]) for i in (left, right)]
            label = ''.join(sorted(p[0].family for p in pair))
            proof = certificate(position, label, key, left, right, zero, one, variants, parents, cohort, board.name, board.n)
            proof['original_projection'] = exact.check(zero | one)
            proof['A_old_context_both_signs_live'] = signed_context(cohort, pair, zero, one)
            result.append({'proof': proof, 'matched_structural_rank': rank})
    counts['distinct_retained_eight_roles'] = len(result)
    counts['distinct_whole_original_panels'] = len(exact.cache)
    counts['distinct_full_original_panels'] = sum(x['status'] == 'full' for x in exact.cache.values())
    return counts, sorted(result, key=lambda r: r['proof']['physical_variant_indices']), frame_seconds
