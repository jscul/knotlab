"""Prepare the fixed 1,280-name public-pair order and run its bounded banks."""

from argparse import ArgumentParser
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from fifth_growth import OUT as GROWTH
from fifth_large_bank import first_joins, older_parents, read_structural_bank
from fifth_source import OLD_W
from fourth_archive import DirectedCosts, RESULTS, ROOT, Section, file_sha, object_sha, read, save
from lower_frames import Lower, rough_lower


PLAN = RESULTS / 'native_1280_source_plan.json'


def along(start, pairs, source, maximum):
    return sorted(pairs, key=lambda p: (max(int(source[start, v]+source[v, start]) for v in p), p))[:maximum]


def source_plans(base, old_axes):
    geometry = DirectedCosts(base)
    cost, n = geometry.distances, geometry.n
    centers = tuple(((2*k+1)*n)//64 for k in range(32))
    general = tuple(sorted({p for x in centers for p in along(x, geometry.pairs, cost, 8)}))
    original = {'frame': 'w100-s00-n1280-general', 'type': 'general_connected', 'center_names': centers,
                'payers': general, 'possible_held_payers': len(geometry.pairs), 'diverged_from_W': False}
    lines = []
    for x in sorted(old_axes):
        private = tuple(i for i in old_axes if i != x)
        forward, backward = set(range(n)), set(range(n))
        for u in private:
            forward.intersection_update(v for v in range(n) if cost[u,v] == cost[u,x]+cost[x,v])
            backward.intersection_update(v for v in range(n) if cost[v,u] == cost[v,x]+cost[x,u])
        endpoints = (forward & backward) - set(private)
        eligible = tuple(p for p in geometry.pairs if set(p) <= endpoints)
        lines.append({'frame': f'w100-s00-n1280-via{x:04d}', 'type': 'W_other_source', 'shared_with_W': x,
                      'eligible_original_count': len(endpoints), 'private_forward': len(forward-set(private)-{x}),
                      'private_reverse': len(backward-set(private)-{x}), 'available_original_payers': len(eligible),
                      'payers': tuple(along(x, eligible, cost, 64))})
    lines.sort(key=lambda r: (-r['available_original_payers'], r['shared_with_W']))
    return {'total_held_pairs': len(geometry.pairs), 'original_W_axes': old_axes, 'all_W_shared_locations': lines,
            'opened_frames': [original, *(row for row in lines if row['payers'])][:5]}


def bind():
    raw = read(GROWTH)['checkpoints']['1280']
    witness = read(OLD_W)['verified']['proposal']
    base = tuple(map(tuple, raw['base']))
    assert object_sha(base) == raw['base_sha256']
    result = source_plans(base, tuple(v for v in witness['axes'] if v < 320))
    report = {'same_native_growth_sha256': file_sha(GROWTH), 'base_sha256': raw['base_sha256'],
              'W_sha256': file_sha(OLD_W), **result}
    assert not PLAN.exists()
    save(PLAN, report)
    print(PLAN, file_sha(PLAN), [(x['frame'], len(x['payers'])) for x in report['opened_frames']], flush=True)


def cases():
    plan = read(PLAN)
    for raw in plan['opened_frames']:
        yield raw['frame'], {'frame': raw, 'plan': file_sha(PLAN), 'growth': plan['same_native_growth_sha256']}


def build(layer, pairs, *, nominal=250_000, per_bin=256):
    start = perf_counter()
    with Section(layer.rows) as board:
        first, leaves = first_joins(board, pairs)
        parents, older = older_parents(board, first)
    above = perf_counter()
    bank, higher = read_structural_bank(layer, parents, nominal_limit=nominal, bin_limit=per_bin)
    return layer.document() | {'bounds': {'earlier': leaves, 'older': older}, 'bank': bank, 'roles': higher,
                               'phase_seconds': {'sources_and_parent_build': above-start, 'eight_cause_bank': perf_counter()-above}}


def run(case, payload):
    assert file_sha(PLAN) == payload['plan'] and file_sha(GROWTH) == payload['growth']
    raw = read(GROWTH)['checkpoints']['1280']
    frame = payload['frame']
    assert frame['frame'] == case
    base = tuple(map(tuple, raw['base']))
    assert object_sha(base) == raw['base_sha256']
    receipt = {'native_growth': str(GROWTH.relative_to(ROOT)), 'native_growth_sha256': payload['growth'],
               'fixed_payers': frame['payers'], 'plan_sha256': payload['plan'], 'frame': frame,
               'actual_lower_knot_count': len(base)}
    layer = Lower(case, raw['names'], base, tuple(range(raw['names'])), receipt)
    answer = build(layer, tuple(map(tuple, frame['payers'])))
    output = RESULTS / 'sources' / f'{case}-bank.json.gz'
    assert not output.exists()
    save(output, answer)
    return {'bank': str(output.relative_to(ROOT)), 'bank_sha256': file_sha(output), 'phase_seconds': answer['phase_seconds'],
            'bounds': answer['bounds'], 'banks': answer['bank']['counters'], 'physical_8_cause_roles': len(answer['roles']),
            'peak_kib': getrusage(RUSAGE_SELF).ru_maxrss}


def timing_control():
    begin = perf_counter()
    old = rough_lower(15, 640)
    graph = DirectedCosts(old.rows)
    pairs = tuple(sorted({p for x in range(19, 100, 23) for p in along(x, graph.pairs, graph.distances, 8)}))
    got = build(old, pairs, nominal=4_096, per_bin=32)
    result = {'timing_only_historical_other_tape': old.source, 'pairs': len(pairs),
              'parents_tested_for_price': got['bounds']['older'].get('four_cause_histories', 0),
              'elapsed_seconds': perf_counter()-begin, 'stages': got['phase_seconds'], 'peak_kib': getrusage(RUSAGE_SELF).ru_maxrss}
    path = RESULTS / 'calibration/connected_frame_timing.json'
    save(path, result)
    print(path, file_sha(path), result, flush=True)


def main():
    p = ArgumentParser(description=__doc__)
    action = p.add_mutually_exclusive_group(required=True)
    action.add_argument('--plan', action='store_true')
    action.add_argument('--calibrate', action='store_true')
    args = p.parse_args()
    if args.calibrate:
        timing_control()
    else:
        bind()


if __name__ == '__main__':
    main()
