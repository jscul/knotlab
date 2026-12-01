"""Rank and independently read a balanced sample from the omitted departures."""

import argparse
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
from itertools import chain
import json
import os
from pathlib import Path
import resource
import sys
from time import perf_counter

import networkx as nx

from replay_growth import grow, iter_saved


HERE = Path(__file__).resolve().parent
STARTS = (1565, 1751, 1754, 1804, 1866, 1868, 1991, 3244)
BANDS = ((1, 5), (6, 8), (9, 10), (11, 12))
SALT = 'every-take-omitted-r1-20261201'


def emit(record):
    print(json.dumps(record, sort_keys=True), flush=True)


def rank(start, departure):
    take, alternative = departure
    return sha256(f'{SALT}/{start}/{take}/{alternative}'.encode('ascii')).digest()


def meeting_pattern(stage):
    pattern = nx.Graph()
    pattern.add_nodes_from(range(stage.n_distinctions), side='distinction')
    for row_index, row in enumerate(stage.rows):
        knot = stage.n_distinctions + row_index
        pattern.add_node(knot, side='knot')
        pattern.add_edges_from((knot, distinction) for distinction in row)
    return pattern


def remember(seen, stage, departure):
    pattern = meeting_pattern(stage)
    digest = nx.weisfeiler_lehman_graph_hash(pattern, node_attr='side', iterations=6)
    for earlier, other in seen[digest]:
        if nx.vf2pp_is_isomorphic(pattern, other, node_label='side'):
            return True, earlier
    seen[digest].append((departure, pattern))
    return False, None


def plan(quota):
    started = perf_counter()
    newest = {start: grow(start) for start in STARTS}
    seen = {start: defaultdict(list) for start in STARTS}
    controls = []
    ordered = {}
    population = {}
    for start, growth in newest.items():
        stage = growth.stages[12]
        assert not remember(seen[start], stage, None)[0]
        controls.append({'start': start, 'stage_hash': stage.stage_hash,
                         'knots': len(stage.rows), 'distinctions': stage.n_distinctions})
        bands = {}
        for index, (lo, hi) in enumerate(BANDS):
            candidates = [
                (take_index, alt)
                for take_index, take in enumerate(growth.takes)
                if lo <= take.round <= hi
                for alt in range(len(take.candidates) - 1)
            ]
            bands[index] = sorted(candidates, key=lambda departure: rank(start, departure))
        ordered[start] = bands
        population[start] = [len(bands[i]) for i in range(len(BANDS))]

    selected = []
    skipped = []
    positions = Counter()
    for layer in range(quota):
        for band in range(len(BANDS)):
            for start in STARTS:
                cell = (start, band)
                candidates = ordered[start][band]
                while positions[cell] < len(candidates):
                    departure = candidates[positions[cell]]
                    positions[cell] += 1
                    growth = grow(start, mode='DEV', deviation=departure)
                    take = growth.takes[departure[0]]
                    assert (take.candidates, take.round) == (
                        newest[start].takes[departure[0]].candidates,
                        newest[start].takes[departure[0]].round,
                    )
                    stage = growth.stages.get(12)
                    record = {
                        'start': start, 'departure': departure, 'round_of_departure': take.round,
                        'departure_kind': take.kind, 'band': band, 'layer': layer,
                        'rank_in_band': positions[cell], 'growth_outcome': growth.outcome,
                        'rounds_done': max(growth.stages),
                        'stage_hash': stage.stage_hash if stage is not None else None,
                        'knots': len(stage.rows) if stage is not None else None,
                        'distinctions': stage.n_distinctions if stage is not None else None,
                    }
                    if stage is not None:
                        duplicate, earlier = remember(seen[start], stage, departure)
                        if duplicate:
                            skipped.append({**record, 'same_as': earlier})
                            continue
                    selected.append(record)
                    break
    return {
        'salt': SALT, 'bands': BANDS, 'quota_per_band': quota, 'controls': controls,
        'candidate_counts_per_band': population, 'selected': selected, 'isomorphic_skips': skipped,
        'selection_seconds': perf_counter() - started,
    }


def archive_controls():
    path = HERE.parent / 'out' / 'check_newest.jsonl.gz'
    with gzip.open(path, 'rt') as handle:
        return {
            record['start']: next(row for row in record['rounds'] if row['round'] == 12)
            for record in map(json.loads, handle)
            if record['start'] in STARTS
        }


def read(record, controls):
    from crossing import stage_crossings
    from lower import read_stage

    started = perf_counter()
    start = record['start']
    departure = record.get('departure')
    growth = grow(start) if departure is None else grow(start, mode='DEV', deviation=departure)
    stage = growth.stages.get(12)
    if stage is None:
        return {**record, 'status': 'unread: growth stopped', 'seconds': perf_counter() - started}
    assert stage.stage_hash == record['stage_hash'], record
    before_lower = perf_counter()
    lower = read_stage(stage.rows, stage.n_start)
    before_crossing = perf_counter()
    crossing = stage_crossings(lower['triples'])
    finished = perf_counter()
    assert lower['sign_pairs'] == crossing['sign_pairs'], (record, lower['sign_pairs'], crossing['sign_pairs'])
    assert len(lower['sign_blocks']) == crossing['sign_blocks'], record
    result = {
        **record, 'status': 'read', 'rows': stage.rows,
        'knots': len(stage.rows), 'distinctions': stage.n_distinctions, 'most holders': stage.most_holders,
        'triples': len(lower['triples']),
        'with a birth needed': sum(any(knot >= stage.n_start for knot in needed) for needed in lower['needed']),
        'pairs sharing two blocks': lower['share_two'], 'sign pairs': lower['sign_pairs'],
        'sign-bearing blocks': len(lower['sign_blocks']),
        'two disjoint sign-bearing blocks': bool(crossing['disjoint_sign_block_pairs']),
        'most compatible': crossing['max_through_sign'], 'binding sets': crossing['binding_sets'],
        'compatible counts by size': crossing['by_size'],
        'compatible counts with two realized sign blocks': crossing['by_size_with_two_realized_sign_blocks'],
        'sign pairs extending to three': crossing['sign_pairs_extending_to_three'],
        'compatible sets of four without a sign': crossing['four_without_sign'],
        'binding example': crossing['binding_example'],
        'peak_rss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        'seconds': finished - started, 'lower_seconds': before_crossing - before_lower,
        'crossing_seconds': finished - before_crossing,
    }
    if departure is None:
        archived = controls[start]
        fields = ('knots', 'distinctions', 'most holders', 'triples', 'with a birth needed', 'pairs sharing two blocks',
                  'sign pairs', 'sign-bearing blocks', 'two disjoint sign-bearing blocks', 'most compatible',
                  'binding sets')
        result['control_differences'] = {
            field: [archived[field], result[field]] for field in fields if archived[field] != result[field]
        }
        if archived['stage hash'] != stage.stage_hash:
            result['control_differences']['stage hash'] = [archived['stage hash'], stage.stage_hash]
    return result


def summarize(sample, results):
    controls = [row for row in results if 'departure' not in row]
    results = [row for row in results if 'departure' in row]
    selected = {(row['start'], tuple(row['departure'])) for row in sample['selected']}
    completed = {(row['start'], tuple(row['departure'])) for row in results}
    assert completed <= selected and len(completed) == len(results)

    def counts(rows):
        read_rows = [row for row in rows if row['status'] == 'read']
        return {
            'returned': len(rows), 'read_round_12': len(read_rows),
            'unread': dict(Counter(row['status'] for row in rows if row['status'] != 'read')),
            'birth_needed': sum(row['with a birth needed'] > 0 for row in read_rows),
            'sign_positive': sum(row['sign pairs'] > 0 for row in read_rows),
            'sign_pair_counts': sorted({row['sign pairs'] for row in read_rows}),
            'two_disjoint_sign_bearing_blocks': sum(row['two disjoint sign-bearing blocks'] for row in read_rows),
            'families_realizing_sign_pairs_on_distinct_blocks': sum(
                sum(row['compatible counts with two realized sign blocks'].values()) for row in read_rows
            ),
            'stages_realizing_sign_pairs_on_distinct_blocks': sum(
                bool(row['compatible counts with two realized sign blocks']) for row in read_rows
            ),
            'max_through_sign_frequencies': dict(Counter(row['most compatible'] for row in read_rows)),
            'four_through_sign': sum(row['most compatible'] >= 4 for row in read_rows),
            'four_without_sign': sum(row['compatible sets of four without a sign'] for row in read_rows),
            'binding': sum(row['binding sets'] > 0 for row in read_rows),
            'summed_seconds': sum(row['seconds'] for row in rows),
            'lower_seconds': sum(row['lower_seconds'] for row in read_rows),
            'crossing_seconds': sum(row['crossing_seconds'] for row in read_rows),
            'largest_stage_seconds': max((row['seconds'] for row in rows), default=0),
            'peak_rss_kib': max((row.get('peak_rss_kib', 0) for row in read_rows), default=0),
        }

    by_start = {}
    for start, population in sample['candidate_counts_per_band'].items():
        n = int(start)
        by_start[start] = {'candidate_count': sum(population), **counts([row for row in results if row['start'] == n])}
    return {
        'departures': counts(results), 'controls': counts(controls), 'by_start': by_start,
        'archived_controls_disagreements': {row['start']: row['control_differences'] for row in controls
                                            if row.get('control_differences')},
        'planned_departures_with_no_result': len(selected - completed),
        'outside_prepared_sample': sum(map(sum, sample['candidate_counts_per_band'].values())) - len(selected),
    }


def case_key(record):
    suffix = ':'.join(map(str, record['departure'])) if 'departure' in record else 'control'
    return f"{record['start']}:{suffix}"


def distinctness(sample):
    started = perf_counter()
    seen = defaultdict(list)
    generated = Counter()
    repeats = []
    for row in sample['controls'] + sample['selected']:
        start = row['start']
        departure = row.get('departure')
        growth = grow(start) if departure is None else grow(start, mode='DEV', deviation=departure)
        stage = growth.stages.get(12)
        if stage is None:
            assert row['stage_hash'] is None
            continue
        assert stage.stage_hash == row['stage_hash']
        generated['control' if departure is None else 'departure'] += 1
        key = case_key(row)
        repeated, earlier = remember(seen, stage, key)
        if repeated:
            repeats.append([key, earlier])

    archived_counts = Counter()
    matches = []
    for row in iter_saved(('DEV',)):
        matches_round = [r for r in row.get('rounds', ()) if r['round'] == 12 and 'sign pairs' in r]
        if not matches_round:
            continue
        stage_record, = matches_round
        archived_counts['read'] += 1
        stage = grow(row['start'], mode='DEV', deviation=row['deviation']).stages[12]
        assert stage.stage_hash == stage_record['stage hash']
        pattern = meeting_pattern(stage)
        digest = nx.weisfeiler_lehman_graph_hash(pattern, node_attr='side', iterations=6)
        for key, other in seen.get(digest, ()):
            if nx.vf2pp_is_isomorphic(pattern, other, node_label='side'):
                matches.append([key, row['start'], row['history']])
    return {'newest_controls': generated['control'], 'selected_departures_at_round_12': generated['departure'],
            'archived_dev_round_12_reads': archived_counts['read'], 'repeats_within_plan': repeats,
            'matches_to_archived_round_12_reads': matches, 'seconds': perf_counter() - started}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='mode', required=True)
    planning = commands.add_parser('plan')
    planning.add_argument('--quota', type=int, choices=range(1, 4), required=True)
    reading = commands.add_parser('read')
    reading.add_argument('plan', type=Path)
    reading.add_argument('--pilot', action='store_true')
    reading.add_argument('--quota', type=int, choices=range(1, 4))
    reading.add_argument('--departures-only', action='store_true')
    reading.add_argument('--controls-only', action='store_true')
    reading.add_argument('--start', action='append', type=int, choices=STARTS)
    reading.add_argument('--case')
    reading.add_argument('--skip-case', action='append', default=[])
    reading.add_argument('--list', action='store_true')
    summary = commands.add_parser('summarize')
    summary.add_argument('plan', type=Path)
    summary.add_argument('results', type=Path, nargs='+')
    distinct = commands.add_parser('distinct')
    distinct.add_argument('plan', type=Path)
    args = parser.parse_args()
    if args.mode == 'plan':
        emit(plan(args.quota))
        return
    sample = json.loads(args.plan.read_text())
    if args.mode == 'distinct':
        print(json.dumps(distinctness(sample), indent=2, sort_keys=True))
        return
    if args.mode == 'summarize':
        results = chain.from_iterable(path.read_text().splitlines() for path in args.results)
        print(json.dumps(summarize(sample, list(map(json.loads, results))), indent=2, sort_keys=True))
        return
    controls = archive_controls()
    quota = args.quota or sample['quota_per_band']
    if quota > sample['quota_per_band']:
        parser.error('requested quota exceeds the prepared sample')
    if args.departures_only and args.controls_only:
        parser.error('choose at most one of --departures-only and --controls-only')
    jobs = [] if args.controls_only else [record for record in sample['selected'] if record['layer'] < quota]
    if not args.departures_only:
        jobs = sample['controls'] + jobs
    if args.start:
        jobs = [record for record in jobs if record['start'] in args.start]
    if args.skip_case:
        jobs = [record for record in jobs if case_key(record) not in args.skip_case]
    if args.pilot:
        pilot_starts = {1565, 1751, 1804}
        jobs = [
            rec for rec in jobs
            if rec['start'] in pilot_starts and ('band' not in rec or rec['band'] == 3 and rec['layer'] == 0)
        ]
    if args.case is not None:
        jobs = [record for record in jobs if case_key(record) == args.case]
        if len(jobs) != 1:
            parser.error('one case key must match the prepared sample')
    if args.list:
        print('\n'.join(map(case_key, jobs)))
        return
    print(f'reader pid={os.getpid()}, planned evaluations={len(jobs)}', file=sys.stderr, flush=True)
    for record in jobs:
        emit(read(record, controls))


if __name__ == '__main__':
    main()
