"""Combine the disjoint stage lists and check every matching direct-read count."""
import argparse
import json
from collections import Counter
from pathlib import Path

from actual_top import DATA, HERE, rows, stage_key


def json_file(name):
    return json.loads((HERE/name).read_text())


def combine_stages(prefix):
    a = json_file(prefix+'_archive.json')
    b = json_file(prefix+'_wide.json')
    table = {tuple(row['key']): row for row in a['rows'] + b['rows']}
    assert len(table) == len(a['rows']) + len(b['rows'])
    return table


def sum_by(table, method):
    counts = Counter()
    for row in table.values():
        counts.update(row['counts'][method])
    return counts


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--inventory', type=Path)
    args = p.parse_args()
    raw = {stage_key(r): r['stage'] for r in rows(DATA/'later_stages.jsonl.gz')}
    within = combine_stages('actual_all_within')
    images = combine_stages('actual_all_images')
    sign = combine_stages('actual_rosters')
    samples = combine_stages('actual_all_varied')
    assert raw.keys() == within.keys() == images.keys() == samples.keys()
    counter = Counter()
    per_form = {}
    signs_by_round = {}
    for k in within:
        count = within[k]['counts'].get('three_disjoint_triples', 0)
        assert count == images[k]['groupings'] == images[k].get('all_eight', 0)
        assert not images[k].get('missing')
        counter['three_disjoint_triples'] += count
        counter['stages_having_three_disjoint_triples'] += bool(count)
        counter['stages_with_27_names'] += within[k]['names'] >= 27
        counter['stages_with_27_participating_names'] += within[k]['participating_names'] >= 27
        counter['one_state_for_every_participating_roster'] += 'one_state_excludes_all_participating_rosters' in within[k]
        f = per_form.setdefault(k[0], Counter())
        f['stages'] += 1
        f['with_disjoint_triples'] += bool(count)
        f['three_disjoint_triples'] += count
        if k in sign:
            groups = sign[k]['counts']['regroup_three_disjoint_triples']
            assert groups.get('rosters',0) == count
            assert groups.get('groupings',0) == 280*count
            assert 'unequal_only' not in groups
            f['sign_stages'] += 1
            s = signs_by_round.setdefault(k[0], {}).setdefault(k[2], Counter())
            s['stages'] += 1
            s['disjoint_triple_groupings'] += count
            s['all_regroupings'] += 280*count
    methods = ('no_seed','one_strict_triple','sign_pair')
    equal_trials = {name: sum_by(samples, name) for name in methods}
    for row in samples.values():
        assert not row['unequal_only_groupings']
    for row in sign.values():
        assert not row['unequal_only_groupings']
    exhausted = [{'key': k, 'rosters': row['counts']['participating_blocks'].get('rosters',0)} for k, row in sorted(sign.items()) if not row['counts']['participating_blocks'].get('reached_roster_limit_before_exhaustion', 0)]
    control = json_file('actual_control.json')['other_route']
    verify = json_file('actual_verify.json')
    assert verify['control']['matching_positive_groupings'] == control['counts']['actual_six']
    exact_source = '1,288 archived listings and the 116 previously omitted listings read independently'
    if args.inventory:
        n_rows = 0
        checked_sign = set()
        def canonical(hits):
            return {tuple(sorted(tuple(sorted(b)) for b in t)) for t in hits}
        # Compare stage by stage to bound the retained inventory in memory.
        # The narrow archive is separated into eight interleaved files.
        from hashlib import sha256
        def digest(hits):
            return sha256(json.dumps(sorted(canonical(hits)), separators=(',',':')).encode()).hexdigest()
        digests = {}
        for path in sorted((DATA/'later').glob('*.gz')):
            for r in rows(path):
                digests[stage_key(r)] = digest(h['blocks'] for h in r['hits'])
        for r in rows(HERE/'recount_wide.jsonl.gz'):
            k = stage_key(r)
            assert k not in digests
            digests[k] = digest(r['triples'])
        for r in rows(args.inventory):
            k = stage_key(r)
            assert digests.pop(k) == digest(r['triples'])
            if r['sign_pairs']:
                checked_sign.add(k)
            n_rows += 1
        assert not digests and n_rows == len(within) and checked_sign == sign.keys()
        exact_source += '. The set of strict triples on every stage and all 81 sign-stage keys match the completed independent inventory.'
    out = {'stage_count': len(within), 'source': exact_source, 'sign_stage_count': len(sign), 'within': counter, 'by_form': per_form, 'by_sign_round': signs_by_round, 'sign_stage_regroup': sum_by(sign,'regroup_three_disjoint_triples'), 'participating': sum_by(sign,'participating_blocks'), 'participating_exhausted': exhausted, 'sampling': equal_trials, 'control_middle_words': len(control['middle_words']), 'control_280': control['counts'], 'control_hits_local': sum(bool(h['local_comparisons']) for h in control['hits']), 'control_needed_law_count_by_hit': Counter(h['needed_laws'] for h in control['hits']), 'integrated_control': verify['control']['counts'], 'exact_cover_crosscheck': verify['exact_participating'], 'sample_grouping_examinations': sum(v.get('groupings',0) for v in equal_trials.values()), 'all_groupings_of_disjoint_triples_take_all_eight_words': True}
    first_round = json_file('actual_round8.json')
    exact = [r for r in first_round['rows'] if 'counts' in r]
    assert {tuple(r['key']) for r in first_round['rows']} == {k for k in sign if k[0] == 'MN' and k[2] == 8}
    assert all(not row['unequal_only_groupings'] for row in exact)
    out['round_eight_participating'] = {
        'stages': len(first_round['rows']), 'complete': len(exact),
        'cap': first_round['cap'], 'complete_rosters': sum(r['counts'].get('rosters',0) for r in exact),
        'complete_groupings': sum(r['counts'].get('groupings',0) for r in exact),
    }
    args.out.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k: out[k] for k in ('stage_count','within','sign_stage_regroup','participating_exhausted','sample_grouping_examinations','control_needed_law_count_by_hit')},indent=2))


if __name__ == '__main__':
    main()
