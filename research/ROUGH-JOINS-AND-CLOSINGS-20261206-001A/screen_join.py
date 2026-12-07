"""Measure older-word losses on the fixed, signed eight-cause role population."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from random import Random
from struct import Struct
import sys
from time import perf_counter

from lower_frames import D_FAMILY, HERE, ROOT, dense_lower, file_sha, rough_lower, save
from role_inventory import PREVIOUS_CODE, build_roles, cache_path, load_inventory, save_inventory


TRIALS = 8_000_000
EXACT_RAW_LIMIT = 200_000
FAMILY_ORDER = ('CC', 'AC', 'AA')
CURRENT = 'ROUGH-JOINS-AND-CLOSINGS-20261206-001A'
PREVIOUS_D = 'GROWN-LOWER-SUPPLY-20261206-001D'

startup_path = sys.path[:]
try:
    sys.path[:0] = (str(PREVIOUS_CODE), str(ROOT / 'experiments' / PREVIOUS_D / D_FAMILY))
    from grouped_roles import Cohorts, certificate
    from sample_distance_frame import RankFrame
    from sample_distance_panel import ProjectionCatalogue, signed_context, signed_lower
    from sample_distance_stats import interval
    from screen_counts import structural_counts
    from screen_projection import OriginalProjection
    from screen_supply import Section, indices, joined_masks, raw_blocks
    from screen_validate import check_positive
finally:
    sys.path[:] = startup_path


def nominal_token(size):
    if size in (80, 81):
        old_stream = 2 if size == 80 else 0
        return f'{PREVIOUS_D}|older-words-nominal-ranks-v1|{old_stream}|thinned'
    return f'{CURRENT}|older-words-nominal-ranks-v1|47'


def exact_entries(inv):
    masks = joined_masks(inv.parents, inv.variants)
    rank = 0
    for family in FAMILY_ORDER:
        for shared, left, right_options in raw_blocks(inv.parents, inv.variants, masks, ordered_kind=family):
            for right in indices(right_options):
                rank += 1
                yield rank, None, shared, left, right


def sampled_entries(frame, token, tally, progress_hash):
    seed = int.from_bytes(sha256(token.encode('ascii')).digest(), 'big')
    rng = Random(seed)
    pack = Struct('<Q').pack
    assert frame.total < 1 << 64
    segment = bytearray()
    for draw in range(1, TRIALS + 1):
        rank = rng.randrange(frame.total)
        segment.extend(pack(rank))
        if len(segment) >= 65536:
            progress_hash.update(segment)
            segment.clear()
        shared, left, right = frame.unrank(rank)
        x = frame.shape_masks[frame.shape_ids[left]][0]
        y = frame.shape_masks[frame.shape_ids[right]][0]
        if x & y != 1 << shared[0]:
            tally['wrong_measured_overlap'] += 1
            continue
        if frame.cuts[frame.parent_ids[left]] & frame.cuts[frame.parent_ids[right]]:
            tally['repeated_lower_cause'] += 1
            continue
        yield draw, rank, shared, left, right
    progress_hash.update(segment)


def period(inv, board, raw_count, frame, *, exact):
    counters, older_kinds = Counter(), Counter()
    cohorts = Cohorts(board)
    nominal_reads = Counter()
    order_hash = sha256()
    token = None if exact else nominal_token(inv.provenance['n'])
    if not raw_count:
        return {'coverage': 'exact_empty_structural_frame', 'draw_slots_run': 0, 'counters': {},
                'older_word_causes': {}, 'original_panels': [], 'signed_rows': [], 'full_physical_rows': [],
                'fraction_blocked': None, 'clopper_pearson_95_conditional': None}, ()
    ordered = exact_entries(inv) if exact else sampled_entries(frame, token, nominal_reads, order_hash)
    signed_rows = []
    full_rows = {}
    t0 = perf_counter()
    with OriginalProjection(board.base) as projector, ProjectionCatalogue(projector, board.base) as projections:
        for rank, nominal, shared, i, j in ordered:
            counters['aligned_eight_distinct'] += 1
            vl, vr = inv.variants[i], inv.variants[j]
            pl, pr = frame.parent_ids[i], frame.parent_ids[j]
            lm, lz, lo = frame.shape_masks[frame.shape_ids[i]]
            rm, rz, ro = frame.shape_masks[frame.shape_ids[j]]
            zero, one = lz | rz, lo | ro
            assert lm & rm == 1 << shared[0] and not (frame.cuts[pl] & frame.cuts[pr])
            jobs = ((vl, inv.parents[pl], frame.hidden[pl]), (vr, inv.parents[pr], frame.hidden[pr]))
            grade = signed_lower(cohorts, jobs, zero, one)
            counters[grade] += 1
            if grade != 'signed_eight':
                continue
            panel_id, projection = projections.check(lm | rm)
            old_A_live = signed_context(cohorts, jobs, zero, one)
            counters['old_A_context_live'] += int(old_A_live)
            counters[projection['status']] += 1
            older_kinds[projection.get('cause', 'original_panel_full')] += 1
            family = ''.join(sorted((vl.family, vr.family)))
            signed_rows.append([rank, nominal, shared, i, j, family, panel_id, old_A_live])
            if projection['status'] == 'full' and (i, j) not in full_rows:
                candidate = certificate(rank, family, shared, i, j, zero, one, inv.variants, inv.parents, cohorts,
                                        inv.provenance['roster_id'], inv.provenance['n'])
                candidate |= {'A_old_context_both_signs_live': old_A_live, 'original_projection_index': panel_id,
                              'original_projection': projection, 'nominal_rank': nominal}
                checked = dict(inv.provenance)
                check_positive(checked, candidate)
                full_rows[i, j] = candidate
        n = counters['signed_eight']
        assert counters['aligned_eight_distinct'] == n + counters['no_intact_original'] + counters['some_cut_failed']
        assert n == counters['missing'] + counters['full']
        if exact:
            assert counters['aligned_eight_distinct'] == raw_count
        else:
            assert sum(nominal_reads.values()) + counters['aligned_eight_distinct'] == TRIALS
        study = {'coverage': 'complete_structural_rank_census' if exact else 'uniform_nominal_ranks_with_replacement',
                 'draw_slots_run': 0 if exact else TRIALS, 'observed_proposals_without_one_overlap_or_eight_cuts': nominal_reads,
                 'nominal_rank_seed': token, 'nominal_ranks_sha256_le_u64': None if exact else order_hash.hexdigest(),
                 'same_seed_algorithm_as_dense_ancestor': not exact and inv.provenance['n'] in (80, 81),
                 'counters': dict(counters), 'older_word_causes': dict(older_kinds),
                 'signed_row_columns': ['order', 'nominal_rank', 'shared_public_token', 'first_variant',
                                        'second_variant', 'parent_families', 'original_projection', 'older_A_live'],
                 'signed_rows': signed_rows, 'original_panels': projections.rows,
                 'full_physical_rows': list(full_rows.values()),
                 'fraction_blocked': [counters['missing'], n] if n else None,
                 'clopper_pearson_95_conditional': interval(counters['missing'], n, 0.05) if n and not exact else None,
                 'seconds': perf_counter() - t0}
    return study, tuple(full_rows.values())


def screen(lower, inv):
    init = perf_counter()
    structural = Counter()
    structural_counts(inv.parents, inv.variants, structural)
    frame = RankFrame(inv.parents, inv.variants)
    assert frame.total == structural['public_group_comparisons']
    time_structure = perf_counter() - init
    print(lower.name, 'structural', structural['raw_eight_distinct'], 'nominal', frame.total,
          'phase seconds', round(time_structure, 3), flush=True)
    exact = frame.total <= EXACT_RAW_LIMIT
    with Section(lower.rows) as board:
        main, ranked = period(inv, board, structural['raw_eight_distinct'], frame, exact=exact)
        if exact and lower.n == 80:
            if main['counters'].get('signed_eight', 0):
                old80, _ = period(inv, board, structural['raw_eight_distinct'], frame, exact=False)
            else:
                old80 = {'coverage': 'exact_signed_zero_makes_fixed_bank_empty', 'draw_slots_run': 0,
                         'full_physical_rows': [], 'planned_draw_slots': TRIALS}
        else:
            old80 = None
    return inv.provenance | {'counts': dict(structural), 'structural_seconds': time_structure,
                             'exact_nominal_limit': EXACT_RAW_LIMIT, 'nominal_draw_limit': TRIALS,
                             'primary_older_word_screen': main, 'matched_80_extra_nominal_bank': old80,
                             'passing_candidates': ranked, 'elapsed_seconds': perf_counter() - init}


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--rough', type=int, choices=range(4))
    cli.add_argument('--size', type=int, choices=(47, 80, 81), required=True)
    a = cli.parse_args()
    lower = dense_lower(a.size) if a.rough is None else rough_lower(a.rough, a.size)
    roles = cache_path(lower.name)
    if roles.exists():
        inv = load_inventory(roles, lower)
    else:
        inv = build_roles(lower)
        save_inventory(inv, roles)
    result = screen(lower, inv)
    output = HERE / 'screens' / f'{lower.name}.json.gz'
    result['role_cache_sha256'] = file_sha(roles)
    save(output, result)
    print(lower.name, result['primary_older_word_screen']['counters'], output, file_sha(output), result['elapsed_seconds'])


if __name__ == '__main__':
    main()
