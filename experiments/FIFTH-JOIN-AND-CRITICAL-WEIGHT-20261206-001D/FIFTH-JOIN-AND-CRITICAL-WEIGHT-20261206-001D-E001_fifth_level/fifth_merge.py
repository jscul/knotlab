"""Merge only identical literal 8-cause spellings across the bounded 1,280 banks."""

from argparse import ArgumentParser
from collections import Counter
from itertools import product
import json
from pathlib import Path
from time import perf_counter

from fifth_growth import OUT as GROWTH
from fifth_large_sources import PLAN
from fifth_source import OLD_W, PAID_LIMIT, admissions, screen_bank
from fourth_archive import DirectedCosts, RESULTS, ROOT, file_sha, object_sha, read, save


MERGED = RESULTS / 'sources/w100-s00-n1280-merged-bank.json.gz'
FRAME_RECEIPT = RESULTS / 'native_1280_source_run/results.jsonl'


def physical_role(row):
    proof = row['proof']
    farms = []
    for parent in proof['parents']:
        # Preserve all literal identities, ordering and signs. Parent IDs are local to a bank.
        pieces = ('family', 'replaced_original', 'original_pins', 'old_original_pins', 'first_joins')
        farms.append(tuple(parent[k] for k in pieces))
    return object_sha((proof['shared_public'], proof['relative_sign'], proof['signed_original_pins'], farms))


def merge(native):
    ledger = {r['case']: r for line in FRAME_RECEIPT.read_text().splitlines() if (r := json.loads(line))}
    captured, combined, modes = {}, [], []
    order = read(PLAN)['opened_frames']
    for frame in order:
        launch = ledger.get(frame['frame'])
        if not launch or launch['status'] != 'ok':
            modes.append({'frame': frame['frame'], 'runner_status': launch['status'] if launch else 'unresolved_at_service_stop'})
            continue
        record = launch['result']
        store = ROOT / record['bank']
        bank = read(store)
        assert file_sha(store) == record['bank_sha256'] and bank['base_sha256'] == native['base_sha256']
        assert bank['base'] == native['base'] and len(bank['roles']) == record['physical_8_cause_roles']
        mode = {'frame': frame['frame'], 'runner_status': 'ok', 'bank': record['bank'], 'bank_sha256': record['bank_sha256'],
                'physics': len(bank['roles']), 'new_alias_offsets': []}
        for local, role in enumerate(bank['roles']):
            identity = physical_role(role)
            if identity not in captured:
                captured[identity] = len(combined)
                combined.append(role)
            mode['new_alias_offsets'].append(captured[identity])
        modes.append(mode)
    return {'roster_id': 'w100-s00-n1280-merged', 'base': native['base'], 'n': 1280, 'base_sha256': native['base_sha256'],
            'source_receipt': {'same_seed': str(GROWTH.relative_to(ROOT)), 'seed_sha256': file_sha(GROWTH),
                               'plan_sha256': file_sha(PLAN), 'source_frames': modes},
            'counts': {'distinct_literal_8_cause_roles': len(combined)}, 'roles': combined}


def W_candidates(topology, native):
    old = read(OLD_W)['verified']
    w_axes = {v for v in old['proposal']['axes'] if v<320}
    w_cuts = {i for i,_ in old['raw']['interventions'].values() if i is not None}
    table = read(topology)
    assert table['base_sha256'] == native['base_sha256']
    geo = DirectedCosts(tuple(map(tuple, native['base'])))
    d = geo.distances
    cnt, top = Counter(), []
    for i, row in enumerate(table['fourth_role_spellings']):
        own = set(row['axes'])
        joint = w_axes & own
        if len(joint) != 1:
            continue
        cnt['one_measured_original'] += 1
        if w_cuts & set(row['actual_cut_indices']):
            continue
        cnt['distinct32'] += 1
        x, = joint
        l = all(d[u,v] == d[u,x]+d[x,v] for u,v in product(w_axes-{x}, own-{x}))
        r = all(d[v,u] == d[v,x]+d[x,u] for u,v in product(w_axes-{x}, own-{x}))
        cnt['weak_forward'] += l
        cnt['weak_reverse'] += r
        cnt['both'] += l and r
        if l and r:
            receipt = geo.score(x, tuple(sorted(w_axes)), tuple(sorted(own)))
            assert receipt['all_cross_pairs_some_cheapest_through_x']
            top.append((i,x,row['role_ids'],receipt['all_cross_pairs_every_cheapest_through_x']))
    return {'receipts': {'fourth_bank': file_sha(topology), 'paid_W': file_sha(OLD_W), 'growth': file_sha(GROWTH)},
            'ledger': cnt, 'both': sorted(top, key=lambda v: (not v[3], v[1], v[2])), 'only_a_proposed_port': True}


def main():
    parse = ArgumentParser(description=__doc__)
    flag = parse.add_mutually_exclusive_group(required=True)
    flag.add_argument('--merge', action='store_true')
    flag.add_argument('--W-at-640', action='store_true')
    args = parse.parse_args()
    start = perf_counter()
    if args.W_at_640:
        frame = RESULTS / 'sources/w100-s00-n640-C-topology.json.gz'
        native = read(GROWTH)['checkpoints']['640']
        check = W_candidates(frame, native)
        issued = read(RESULTS / 'sources/w100-s00-n640-W-geometry.json')
        assert check['ledger'] == issued['ledger'] and not check['both'] and not issued['both']
        print('Reproduced the sealed 640 W follow-through', check['ledger'], flush=True)
        return
    state = read(FRAME_RECEIPT.parent / 'state.json')
    assert state['final'] or state.get('error'), 'All source frames must reach a terminal disposition before merging'
    native = read(GROWTH)['checkpoints']['1280']
    if not MERGED.exists():
        common = merge(native)
        save(MERGED, common)
    else:
        common = read(MERGED)
    sources = []
    for m in common['source_receipt']['source_frames']:
        if m['runner_status'] != 'ok':
            continue
        bank = ROOT / m['bank']
        name = RESULTS / 'sources' / f'{m["frame"]}-topology.json.gz'
        result = read(name) if name.exists() else screen_bank(bank, name, new=True)
        sources.append({'name': m['frame'], 'sha256': file_sha(name), 'fourth': result['fourth_geometry'],
                        'fifth': result['fifth_geometry'], 'signed': result['fifth_signed_counts']})
    merged_path = RESULTS / 'sources/w100-s00-n1280-merged-topology.json.gz'
    scored = read(merged_path) if merged_path.exists() else screen_bank(MERGED, merged_path, new=True)
    anchored = W_candidates(merged_path, native)
    w_receipt = RESULTS / 'sources/w100-s00-n1280-W-geometry.json'
    if not w_receipt.exists():
        save(w_receipt, anchored)
    raw_paid = list(admissions(scored, merged_path))
    answer = {'future_paid_cases': raw_paid[:PAID_LIMIT], 'outside_paid_cap': max(len(raw_paid)-PAID_LIMIT,0),
              'individual_bank_boundaries': sources, 'W_route': {'sha256': file_sha(w_receipt), 'openings': len(anchored['both'])},
              'merged': {'topology_sha256': file_sha(merged_path), 'bank_sha256': file_sha(MERGED),
                         'old_eight_roles': scored['old_eight_roles'], 'fourth': scored['fourth_geometry'],
                         'fifth': scored['fifth_geometry'], 'signed': scored['fifth_signed_counts']},
              'seconds': perf_counter()-start}
    path = RESULTS / 'native_1280_merged_paid.json'
    assert not path.exists()
    save(path, answer)
    print(path, file_sha(path), answer['merged'], len(answer['future_paid_cases']), flush=True)


if __name__ == '__main__':
    main()
