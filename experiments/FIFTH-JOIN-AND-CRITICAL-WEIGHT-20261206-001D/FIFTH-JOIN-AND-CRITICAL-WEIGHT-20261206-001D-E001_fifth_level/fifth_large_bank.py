"""Bound the real older role catalogue before sampling structurally eligible ranks."""

from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import replace
from hashlib import sha256
from itertools import product
from random import Random
from time import perf_counter

from fourth_archive import FirstJoin, PlainCohorts, PlainParentFeasibility, Section, TICKET, pair_donors, short_rows, variants_on
from earlier import Limits, OriginalScreen, certificate, signed_context, signed_lower
from screen_supply import Parent, flags, holds_pair, joined_masks, raw_blocks, source_index


SOURCE_PER_SIGN = 8
CUT_PAIRS_PER_SOURCE = 8
PARENT_COUNT = 24_000
PARENT_VISITS = 400_000
SIGNED_NOMINAL_DRAWS = 250_000
SIGNED_BIN_DRAWS = 256


def first_joins(board, public_pairs):
    choices, initial = short_rows(board, pair_donors(board.base), public_pairs, FirstJoin, holds_pair)
    counts, kept, opened = Counter(initial), [], Counter()
    counts['candidate_two_feeder_identities'] = len(choices)
    for row in choices:
        if opened[row.signs] == SOURCE_PER_SIGN:
            counts['outside_two_feeder_quota'] += 1
            continue
        opened[row.signs] += 1
        counts['outside_own_cut_pair_quota'] += len(row.cuts) - min(len(row.cuts), CUT_PAIRS_PER_SOURCE)
        kept.append(replace(row, cuts=row.cuts[:CUT_PAIRS_PER_SOURCE]))
    counts['kept_two_feeder_identities'] = len(kept)
    counts['kept_two_feeder_cut_assignments'] = sum(len(r.cuts) for r in kept)
    return tuple(kept), dict(counts)


def older_parents(board, sources, *, max_visits=PARENT_VISITS, max_parents=PARENT_COUNT):
    cuts_by_payer, signs = pair_donors(board.base), source_index(sources)
    original = PlainParentFeasibility(board)
    counts, parents = Counter(), []
    eligible = 0
    exhausted = True
    for i, a in enumerate(sources):
        following = sorted(j for j in set.union(*(signs[token] for token in a.signs)) if j > i)
        eligible += len(following)
        if not exhausted:
            continue
        for j in following:
            if counts['raw_pairs_visited'] == max_visits or len(parents) == max_parents:
                exhausted = False
                break
            counts['raw_pairs_visited'] += 1
            b = sources[j]
            if len(set(a.public) & set(b.public)) != 1:
                continue
            public, measured = frozenset(a.public + b.public), set(a.measured + b.measured)
            if len(measured) not in (3, 4) or measured & public:
                continue
            common = flags((*a.signs, *b.signs, *((m, 1) for m in sorted(measured))))
            feeds = a.feeds + b.feeds
            hidden = {v for _, v in feeds}
            if common is None or hidden & dict(common).keys():
                continue
            counts['compatible_before_literal_query'] += 1
            if original.witness(common) is None:
                continue
            counts['intact_original_word'] += 1
            checks = tuple(flags((*common, (h, 0), (feeds[k ^ 1][1], 1))) for k, (_, h) in enumerate(feeds))
            found = 0
            for ca, cb in product(a.cuts, b.cuts):
                cuts = (*ca, *cb)
                if len(set(cuts)) != 4 or any(not holds_pair(cuts_by_payer, pay, c) for pay, c in product(feeds, cuts)):
                    continue
                if not all(original.witness(word, cut) for word, cut in zip(checks, cuts, strict=True)):
                    continue
                if found == 8 or len(parents) == max_parents:
                    counts['additional_valid_cut_assignment_after_local_or_global_cap'] += 1
                    break
                footprint = frozenset(set(dict(common)) | hidden | {v for cut in cuts for v in board.base[cut]})
                parents.append(Parent((a, b), common, public, cuts, footprint))
                found += 1
            counts['four_cause_histories'] += found
    assert len(parents) <= max_parents
    return tuple(parents), dict(counts) | {'raw_two_source_universe': eligible,
                                           'raw_two_source_pairs_outside_visit': eligible-counts['raw_pairs_visited'],
                                           'raw_pair_menu_exhausted': exhausted}


def select_bit(mask, index):
    """Return the physical bit position of the selected rank in this block."""
    offset = 0
    while mask.bit_length() > 32:
        split = mask.bit_length() // 2
        low = mask & ((1 << split) - 1)
        in_low = low.bit_count()
        if index < in_low:
            mask = low
        else:
            index -= in_low
            offset += split
            mask >>= split
    for _ in range(index):
        mask &= mask-1
    assert mask
    return offset + (mask & -mask).bit_length()-1


def sampled_ranks(frame, totals, nominal_limit, bin_limit):
    keys, starts, n = sorted(totals), {}, 0
    for key in keys:
        starts[key] = n
        n += totals[key]
    weight, first = defaultdict(Counter), {}
    digest = sha256()

    def append(phase, rank):
        first.setdefault(rank, sum(positions.values()) + 1)
        positions[phase] += 1
        weight[rank][phase] += 1
        digest.update(rank.to_bytes(8, 'little'))

    def generator(part):
        return Random(int.from_bytes(sha256(f'{TICKET}|large-bank|{frame}|{part}'.encode('ascii')).digest(), 'big'))

    positions = Counter()
    if n:
        source = generator('nominal')
        for _ in range(nominal_limit):
            append('nominal', source.randrange(n))
    for shared, sign in keys:
        p = (shared, sign)
        rng, count = generator(f'public|{shared},{sign}'), totals[p]
        local = range(count) if count <= bin_limit else (rng.randrange(count) for _ in range(bin_limit))
        for k in local:
            append('public', starts[p]+k)
    return starts, weight, first, digest.hexdigest(), positions


def read_structural_bank(layer, parents, *, nominal_limit=SIGNED_NOMINAL_DRAWS, bin_limit=SIGNED_BIN_DRAWS):
    start = perf_counter()
    variants = variants_on(parents)
    mask = joined_masks(parents, variants)
    totals, raw = Counter(), Counter()
    for x, _, options in raw_blocks(parents, variants, mask, raw):
        totals[x] += options.bit_count()
    starts, requests, first, dig, requested_counts = sampled_ranks(layer.name, totals, nominal_limit, bin_limit)
    target_ranks, cursor = sorted(requests), 0
    next_ranks = dict(starts)
    output, counts = {}, defaultdict(Counter)
    with Section(layer.rows) as board, PlainCohorts(board) as literal, OriginalScreen(layer.rows, Limits()) as projection:
        for shared, i, choices in raw_blocks(parents, variants, mask):
            low = next_ranks[shared]
            high = low+choices.bit_count()
            next_ranks[shared] = high
            if cursor == len(target_ranks):
                break
            end = bisect_left(target_ranks, high, lo=cursor)
            for rank in target_ranks[cursor:end]:
                assert rank >= low
                j = select_bit(choices, rank-low)
                left, right = variants[i], variants[j]
                assert i < j and set(left.names) & set(right.names) == {shared[0]}
                a, b = parents[left.parent], parents[right.parent]
                assert not set(a.cuts) & set(b.cuts)
                pins = dict(left.pins) | dict(right.pins)
                zeros, ones = (sum(1 << n for n,b in pins.items() if b == bit) for bit in (0, 1))
                hidden = (tuple(h for leaf in side.leaves for _, h in leaf.feeds) for side in (a, b))
                h1, h2 = hidden
                sides = (left, a, h1), (right, b, h2)
                status = signed_lower(literal, sides, zeros, ones)
                for phase, copies in requests[rank].items():
                    counts[phase]['slots'] += copies
                    counts[phase][status] += copies
                if status != 'signed_eight':
                    continue
                exact = projection.check(zeros | ones)
                for phase, copies in requests[rank].items():
                    counts[phase]['individual_original_'+exact['status']] += copies
                if exact['status'] == 'full':
                    kind = ''.join(sorted((left.family, right.family)))
                    signed = certificate(first[rank], kind, shared, i, j, zeros, ones, variants, parents, literal, layer.name, layer.n)
                    signed['original_projection'] = exact
                    signed['A_old_context_both_signs_live'] = signed_context(literal, sides, zeros, ones)
                    assert (i, j) not in output
                    output[i, j] = {'proof': signed, 'first_structural_rank': rank, 'slot_multiplicity': requests[rank]}
            cursor = end
    assert cursor == len(target_ranks)
    assert all(counts[p]['slots'] == requested_counts[p] for p in requested_counts)
    return {'weighting': 'uniform structural ranks and separate signed public bins', 'counters': counts,
            'rank_digest_little_endian_uint64_each_draw': dig, 'exact_structural_supply': raw,
            'signed_public_group_sizes': [[x, y, totals[x, y]] for x, y in sorted(totals)],
            'unweighted_distinct_nominal_ranks_read': len(target_ranks), 'known_sources': len(parents),
            'variants': len(variants), 'seconds': perf_counter()-start}, [output[k] for k in sorted(output)]
