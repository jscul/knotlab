"""Reconstruct the complete old offer order and grade its previously withheld tail."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter

from tail_flags import flags_by_grade, read_flags

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HOME = HERE.parent.name
OUT = ROOT / 'artifacts' / HOME / HERE.name
D = 'FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001D'
D_FAMILY = f'{D}-E001_fifth_level'
OLD_CODE = ROOT / 'experiments' / D / D_FAMILY

sys.path.insert(0, str(OLD_CODE))
try:
    import fifth_routes as routes
    import fifth_source as source
    from fourth_archive import DirectedCosts, PlainCohorts, Section, base_payers, file_sha, object_sha, read, save
finally:
    sys.path.pop(0)

OLD_TOPOLOGY = ROOT / 'artifacts' / D / D_FAMILY / 'sources/w100-s00-n640-C-topology.json.gz'
OLD_TOPOLOGY_SHA = '7246198002b85d62a73184c4b9918832ace7c38f06d70b45a585e2d8e9f796ff'
BANK_SHA = '99fea1afef03149c5c605eb7335ba119e2b1ab6093f9105e06b756b8ef0226de'
BASE_SHA = '073d47e1c3580bfd9c4b479e85071672e2e9f763ca4973007d2d18b5017af5fa'
OLD_N = 4096
TOTAL_N = 4748
ORDER = OUT / 'order.json.gz'
SIGNED = OUT / 'signed.json.gz'


def normal(data):
    return json.loads(json.dumps(data))


def canonical_sha(data):
    return sha256(json.dumps(data, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def bind(path):
    return {'path': str(path.relative_to(ROOT)), 'sha256': file_sha(path)}


def exact_sources():
    assert file_sha(OLD_TOPOLOGY) == OLD_TOPOLOGY_SHA
    predecessor = read(OLD_TOPOLOGY)
    bank_path = ROOT / predecessor['original_bank']['file']
    assert file_sha(bank_path) == predecessor['original_bank']['sha256'] == BANK_SHA
    bank = read(bank_path)
    base = tuple(map(tuple, bank['base']))
    assert object_sha(base) == predecessor['base_sha256'] == bank['base_sha256'] == BASE_SHA
    assert bank['n'] == predecessor['n'] == 640 and len(base) == 811 and len(bank['roles']) == 4096
    assert predecessor['known_fourth_role_ids'] is None and len(predecessor['fifth_signed']) == OLD_N
    return base, bank, predecessor, bank_path


def fourths_from_issued(predecessor):
    for row in predecessor['fourth_role_spellings']:
        yield (routes.Panel(tuple(row['role_ids']), routes.bits(row['axes']), routes.bits(row['actual_cut_indices'])),
               row['shared'], row['route_priority'])


def order_rows(fifth):
    return [{'position': pos, 'pairing_order_group': kind, 'shared_original': shared, 'fourth_indices': [left, right]}
            for pos, (kind, (shared, left, right)) in enumerate(fifth, 1)]


def issued_ids(predecessor):
    return [{'position': row['position'], 'pairing_order_group': row['pairing_order_group'],
             'shared_original': row['shared'][0], 'fourth_indices': row['fourth_indices']}
            for row in predecessor['fifth_signed']]


def grades(base, bank, fourths, ids):
    typed, reads, results = {}, {}, []
    n, payers = bank['n'], base_payers(base)
    with Section(base) as section, PlainCohorts(section) as originals:
        for row in ids:
            sides = []
            for k in row['fourth_indices']:
                if k not in reads:
                    reads[k] = source.grade_fourth(fourths[k], bank, typed, originals, payers)
                sides.append(reads[k])
            score = source.grade_fifth(*sides, row['shared_original'], originals, payers, n)
            results.append(score | {k: row[k] for k in ('position', 'pairing_order_group', 'fourth_indices')})
    return reads, results


def replay_order(dest):
    begun = perf_counter()
    base, bank, issued, bank_path = exact_sources()
    physical_roles = routes.outer_panels(bank['roles'])
    geometry = DirectedCosts(base)
    lower_counts, first = routes.candidates(geometry, physical_roles, limit=30_000)
    fourths = routes.materialize_fourths(physical_roles, first)
    assert fourths == list(fourths_from_issued(issued)) and lower_counts == issued['fourth_geometry']
    higher_counts, fifth = routes.candidates(geometry, [r[0] for r in fourths])
    identities = order_rows(fifth)
    prefix, tail = identities[:OLD_N], identities[OLD_N:]
    assert len(fourths) == 22_876 and len(identities) == TOTAL_N and len(tail) == issued['fifth_routes_outside_signed_cap'] == 652
    assert higher_counts == issued['fifth_geometry'] and prefix == issued_ids(issued)
    geometry_seconds = perf_counter() - begun
    reads, scores = grades(base, bank, fourths, prefix)
    assert normal(reads) == issued['fourth_signed_reads'] and normal(scores) == issued['fifth_signed']
    full = {'base_sha256': BASE_SHA, 'source_bank': bind(bank_path), 'previous_prefix': bind(OLD_TOPOLOGY),
            'entire_offer_order_sha256': canonical_sha(identities), 'sealed_prefix_order_sha256': canonical_sha(prefix),
            'sealed_prefix_signed_sha256': canonical_sha(scores), 'tail_order_sha256': canonical_sha(tail),
            'prefix_route_identities_and_all_prior_grades_match': True, 'prefix_length': len(prefix),
            'fourth_role_count': len(fourths), 'complete_routes': len(identities), 'raw_tail_route_rows': tail,
            'raw_tail_distinct_right_ids': len({r['fourth_indices'][1] for r in tail}),
            'raw_tail_distinct_left_ids': len({r['fourth_indices'][0] for r in tail}),
            'raw_tail_distinct_parent_ids': len({v for r in tail for v in r['fourth_indices']}),
            'new_tail_grades_computed': 0, 'geometry_seconds': geometry_seconds,
            'archived_signed_replay_seconds': perf_counter()-begun-geometry_seconds}
    assert not dest.exists()
    save(dest, full)
    return full


def parent_sources(bank, fourths, reads, rows):
    all_positions = {}
    for row in rows:
        for side, i in zip(('left', 'right'), row['fourth_indices'], strict=True):
            slots = all_positions.setdefault(i, {'left': [], 'right': [], 'signed_left': [], 'signed_right': []})
            slots[side].append(row['position'])
            if not row['failed']:
                slots['signed_' + side].append(row['position'])
    providers = {}
    for i, slots in all_positions.items():
        parent = reads[i]
        panel, measured_shared, route_priority = fourths[i]
        signature = {'same_measured_rule_only': parent['originals']['axes'],
                     'original_signs': parent['signed']['nominated_original_pins']}
        source_types = [canonical_sha(bank['roles'][index]['proof']) for index in panel.identity]
        physical = {'base_sha256': BASE_SHA, 'ordered_role_ids': panel.identity, 'ordered_role_proof_sha256': source_types,
                    'literal_cut_order': parent['physical_lower_cuts'], 'shared_original': measured_shared,
                    'signed_and_funding_context': parent['signed'], 'route_priority': route_priority}
        eligible = sorted(slots['signed_left'] + slots['signed_right'])
        providers[i] = {'fourth_index': i, 'fourth_input_object_sha256': object_sha(parent),
                        'physical_prerequisite_sha256': canonical_sha(physical),
                        'observational_signature_sha256': canonical_sha(signature),
                        'ordered_role_ids': panel.identity, 'ordered_inner_proof_sha256': source_types,
                        'own_source_failures': parent['failed_pre_top_criteria'],
                        'first_signed_position': eligible[0] if eligible else None} | slots
    distinct = {group['physical_prerequisite_sha256'] for group in providers.values()}
    assert len(distinct) == len(providers)
    return providers


def inherited_common(prior, groups, reads):
    common = OLD_TOPOLOGY.parents[1] / 'accelerated/common_right_bound.json.gz'
    assert file_sha(common) == '0a91a8a370727047aafba2b5b7c37188429ce87dc1be4fc655d9cbb5ee02052c'
    ref = read(common)
    k = ref['right_fourth_index']
    if k not in groups:
        return []
    assert object_sha(reads[k]) == ref['right_fourth_sha256']
    assert normal(reads[k]) == prior['fourth_signed_reads'][str(k)]
    return [{'fourth_index': k, 'literal_input_matching': True, 'reference': bind(common),
             'physical_prerequisite_sha256': groups[k]['physical_prerequisite_sha256']}]


def archived_introductions(prior):
    archived = {}
    old_summary = OLD_TOPOLOGY.parents[1] / 'summary.json'
    assert file_sha(old_summary) == 'b24f8f781ad5d7b4afe758dee0cac25914b5912a7b3ab49295835e2bb843f986'
    for item in read(old_summary)['actual_fourth_parent_dispositions']:
        path = ROOT / item['file']['path']
        assert item['actually_paid'] and file_sha(path) == item['file']['sha256']
        old_position = int(item['case'].rsplit('-', 1)[-1])
        k = prior['fifth_signed'][old_position - 1]['fourth_indices'][0]
        body = read(path)
        assert body['bound_real_role'] == prior['fourth_signed_reads'][str(k)]
        proposal = body['scientific_result']['verified']['proposal']
        birth, = [(at, payer) for at, (payer, v, fresh) in enumerate(proposal['tape'], 1) if fresh and v == proposal['third']]
        archived[k] = {'witness': bind(path), 'output_intro_birth': birth[0], 'output_intro_payer': birth[1]}
    return archived


def grade_tail(order_path, dest):
    start = perf_counter()
    base, bank, predecessor, bank_path = exact_sources()
    order = read(order_path)
    assert order['source_bank'] == bind(bank_path) and order['previous_prefix'] == bind(OLD_TOPOLOGY)
    ids = order['raw_tail_route_rows']
    assert canonical_sha(ids) == order['tail_order_sha256']
    assert [row['position'] for row in ids] == list(range(OLD_N + 1, TOTAL_N + 1))
    assert canonical_sha(issued_ids(predecessor) + ids) == order['entire_offer_order_sha256']
    fourths = list(fourths_from_issued(predecessor))
    reads, checked = grades(base, bank, fourths, ids)
    for k, verified in reads.items():
        if str(k) in predecessor['fourth_signed_reads']:
            assert normal(verified) == predecessor['fourth_signed_reads'][str(k)]
    groups = parent_sources(bank, fourths, reads, checked)
    placements = read_flags(base, bank, fourths, checked, archived_introductions(predecessor))
    passed = [r for r in checked if not r['failed']]
    marked = {f['position'] for f in placements if any(f['flags'].values())}
    unflagged = [r for r in passed if r['position'] not in marked]
    flagged = [r for r in passed if r['position'] in marked]
    demanded = list(dict.fromkeys(k for row in unflagged + flagged for k in reversed(row['fourth_indices'])))
    summary = {'all_tail_route_rows': len(checked), 'first_failure': Counter(r['failed'][0] for r in checked if r['failed']),
               'all_failures': Counter(f for row in checked for f in row['failed']), 'signed_pair_rows': len(passed),
               'right_physical_groups_before_signed': sum(bool(p['right']) for p in groups.values()),
               'right_physical_groups_after_signed': sum(bool(p['signed_right']) for p in groups.values()),
               'distinct_signed_parent_prerequisites_both_roles': len(demanded),
               'raw_signature_groups': len({g['observational_signature_sha256'] for g in groups.values()}),
               'unflagged_signed_rows': len(unflagged), 'flagged_signed_rows': len(flagged),
               'rows_with_possible_or_declared_original_payer_risk': len(marked)}
    assert len(checked) == 652 and len(groups) == order['raw_tail_distinct_parent_ids']
    assert summary['right_physical_groups_before_signed'] == order['raw_tail_distinct_right_ids']
    body = {'source_bank': bind(bank_path), 'previous_prefix': bind(OLD_TOPOLOGY),
            'source_order': bind(order_path), 'base_sha256': BASE_SHA, 'summary': summary,
            'fourth_reads': reads, 'parent_groups': groups, 'parent_demand_first_reference_right_then_left': demanded,
            'unflagged_signed_positions': [r['position'] for r in unflagged],
            'flagged_signed_positions': [r['position'] for r in flagged],
            'inherited_prerequisite_receipts': inherited_common(predecessor, groups, reads),
            'source_pair_flags_by_row': placements, 'flags_by_grade': flags_by_grade(checked, placements),
            'tail_rows': checked, 'seconds': perf_counter() - start}
    assert not dest.exists()
    save(dest, body)
    return body


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('phase', choices=('order', 'signed'))
    cli.add_argument('--order-file', type=Path, default=ORDER)
    cli.add_argument('--output', type=Path)
    args = cli.parse_args()
    path = args.output or (ORDER if args.phase == 'order' else SIGNED)
    if args.phase == 'order':
        data = replay_order(path)
        keys = ('prefix_length', 'complete_routes', 'raw_tail_distinct_right_ids', 'raw_tail_distinct_left_ids',
                'raw_tail_distinct_parent_ids', 'tail_order_sha256', 'geometry_seconds', 'archived_signed_replay_seconds')
        print({k: data[k] for k in keys})
    else:
        data = grade_tail(args.order_file.resolve(), path)
        print(data['summary'], 'seconds', data['seconds'])
    print(path, file_sha(path), flush=True)


if __name__ == '__main__':
    main()
