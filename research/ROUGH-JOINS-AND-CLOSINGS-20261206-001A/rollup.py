"""Join the fixed signed frames, named refusals and paid verdicts without new search."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import sys

from lower_frames import B_ART, D_ART, HERE, ROOT, file_sha, object_sha, read, save
from role_inventory import cache_path, load_inventory
from screen_join import RankFrame


ORIGINAL_CODE = ROOT / 'experiments/SIXTEEN-CAUSES-20261206-001A/SIXTEEN-CAUSES-20261206-001A-E001_sixteen_roles'
DENSE_OLD_ROLLUP = D_ART / 'sample_distance_summary.json'

previous_path = sys.path[:]
try:
    sys.path.insert(0, str(ORIGINAL_CODE))
    from original_projection import OriginalScreen, mask
finally:
    sys.path[:] = previous_path

from sample_distance_frame import OldSteps


def receipt(path):
    return {'path': str(path.resolve().relative_to(ROOT)), 'sha256': file_sha(path)}


def opposite_demands_control():
    missing = []
    for word in product(range(2), repeat=4):
        a, b, c, d = word
        if not any(len({a, b, h}) == 2 and len({c, d, h}) == 2 for h in range(2)):
            missing.append(''.join(map(str, word)))
    assert missing == ['0011', '1100']
    return {'observed_word_count': 16, 'missing_on_two_NAE_knots_sharing_one_hidden_name': missing}


def pool_details(doc, path):
    main = doc['primary_older_word_screen']
    rows = main['signed_rows']
    detail = main['original_panels']
    family = Counter()
    by_steps = defaultdict(Counter)
    direct = {}
    recipes = Counter()
    steps = OldSteps(doc['base'], doc['n'])
    roles = cache_path(doc['roster_id'])
    assert doc['role_cache_sha256'] == file_sha(roles)
    inv = load_inventory(roles)
    rank_frame = RankFrame(inv.parents, inv.variants)
    with OriginalScreen(doc['base']) as native:
        for panel_id, panel in enumerate(detail):
            axes = tuple(panel['axes'])
            simple = native.simpler(mask(axes))
            if simple is not None:
                method, pins, lower = simple
                assert panel['status'] == 'missing'
                direct[panel_id] = native.reject(axes, method, pins, lower)
            else:
                direct[panel_id] = panel if panel['status'] == 'full' else panel | {'cause': 'other_implied_original_loss'}
    for rank, nominal, shared, i, j, f, panel, context in rows:
        family[f] += 1
        entry = direct[panel]
        reason = entry.get('cause', 'original_full')
        recipes[reason] += 1
        left, right = (rank_frame.hidden[rank_frame.parent_ids[ind]] for ind in (i, j))
        near = steps.minimum(left, right)
        d = 'unreachable' if near is None else str(near)
        by_steps[d]['signed'] += 1
        by_steps[d]['blocked'] += entry['status'] == 'missing'
        by_steps[d]['older_A_live'] += bool(context)
    return {'screen': receipt(path), 'signed_by_family': dict(family), 'old_word_counts_by_literal_certificate': dict(recipes),
            'old_word_counts_by_minimum_hidden_steps': dict(by_steps),
            'two_row_refusal_examples': [dict(direct[i], measured_axes=detail[i]['axes']) for i in sorted(direct)
                                         if direct[i].get('cause') == 'opposite_demands_on_hidden_original'][:8]}


def win_summary(row, doc):
    hit, = row['results']
    scored = hit['top']['winner']
    measured = scored['proposal']['axes']
    truth = scored['raw']['table']
    raw = scored['raw']
    assert scored['paid']['passes'] and scored['independent']['passes']
    assert raw['relative_parent_signs_aligned'] and raw['width_above_both_parent_readings']
    assert raw['measured_grown_same_original'] and all(not e for e in truth['maximal_proper_missing_words'])
    lower = [v[0] for v in raw['interventions'].values() if v[0] is not None]
    parents = [v[1] for v in raw['interventions'].values() if v[1] is not None]
    assert len(set(lower)) == 8 and len(set(parents)) == 2
    independent = scored['independent']
    assert all(sign['distinct_fixed_original_four_to_three']['passes'] and
               sign['distinct_fixed_original_four_to_three']['complete_original'] != sign['original']
               for sign in raw['signs'])
    assert all(len(u['word']) == len(measured) for u in raw['signs'])
    assert len(scored['paid']['final_forks']) == 11 and len(scored['paid']['earlier_forks']) == 10
    assert len(scored['paid']['nested_forks']) == 20
    panel, = [x for x in doc['passing_candidates'] if x['case_id'] == hit['case_id']]
    hs = tuple(tuple(f['hidden'] for s in p['first_joins'] for f in s['feeds']) for p in panel['parents'])
    geometry = OldSteps(doc['base'], doc['n'])
    return {'case_id': hit['case_id'], 'family': hit['family'], 'upper_knots': len(scored['proposal']['tape']),
            'parent_widths': [len(p['axes']) for p in scored['proposal']['parents']], 'width': len(measured),
            'measured': measured, 'table_before': truth['before_count'], 'table_after': truth['after_count'],
            'lost_words': truth['newly_excluded'], 'eight_original_knots': [doc['base'][i] for i in lower],
            'parent_closing_births': parents, 'all_fixed_original_four_to_three': all(
                sign['distinct_fixed_original_four_to_three']['passes'] for sign in raw['signs']),
            'hidden_names': hs, 'min_hidden_steps': geometry.minimum(*hs),
            'min_hidden_steps_without_public_original': geometry.minimum(*hs, panel['shared_public'][0]),
            'verified_top_matched_forks': 41, 'top_decoded_comparisons': scored['paid']['decoded_table_comparisons'],
            'independent_solver': independent['solver'],
            'independent_signed_checks': independent['independent_signed_checks']}


def native_row(path):
    doc = read(path)
    main = doc['primary_older_word_screen']
    paid = HERE / 'paid' / doc['roster_id'] / 'summary.json'
    context = None
    if paid.exists():
        result = read(paid)
        assert result['source']['sha256'] == file_sha(path)
        trials = result['trials']
        assert len(trials) == result['evaluated']
        assert result['evaluated'] + result.get('unopened_within_fixed_panel_list', 0) == result['fixed_panel_count']
        assert result['fixed_panel_count'] == min(8, result['paid_eligible_panels'])
        checked_winners = []
        for trial in trials:
            trial_path = HERE / trial['path']
            binding = receipt(trial_path)
            assert binding['sha256'] == trial['scientific_sha256']
            if trial['paid_top']:
                checked_winners.append(win_summary(read(trial_path), doc) | {'receipt': binding})
        assert result['closed_paid_positives'] == len(checked_winners)
        context = {'paid_eligible_panels': result['paid_eligible_panels'],
                   'first_eight_or_fewer': result['fixed_panel_count'],
                   'tested': result['evaluated'], 'paid_positives': result['closed_paid_positives'],
                   'outside_fixed_slots': result['paid_admissions_outside_fixed_eight'],
                   'summed_paid_panel_seconds': sum(x['seconds'] for x in trials),
                   'outcomes': dict(Counter(x['outcome'] for x in trials)),
                   'receipt': receipt(paid),
                   'checked_winners': checked_winners}
    return {'roster_id': doc['roster_id'], 'n': doc['n'], 'base_knots': len(doc['base']),
            'base_sha256': object_sha(doc['base']), 'source': doc['source_receipt'],
            'public_pairs': doc['public_frame']['opened_count'], 'structural_counts': doc['counts'],
            'first_join_counts': doc['source_counts'], 'parent_counts': doc['parent_counts'],
            'variants': doc['variant_counts_by_family'], 'nominal_draws': main['draw_slots_run'],
            'screen_seconds': doc['elapsed_seconds'], 'signed_draw_seed': main.get('nominal_rank_seed'),
            'nominal_ranks_sha256_le_u64': main.get('nominal_ranks_sha256_le_u64'),
            'signed_counts': main['counters'], 'older_word_sample': main['fraction_blocked'],
            'bounds_for_blocked_fraction': main['clopper_pearson_95_conditional'],
            'blocked_detail': pool_details(doc, path), 'paid': context}


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--partial', action='store_true')
    cli.add_argument('--output', type=Path)
    a = cli.parse_args()
    native, unavailable = [], []
    for n in (47, 80, 81):
        for stream in range(4):
            p = HERE / 'screens' / f'rough-{stream:02d}-{n}.json.gz'
            if p.exists():
                native.append(native_row(p))
            else:
                unavailable.append(p.name)
    p47 = HERE / 'screens/dense-47.json.gz'
    dense = {'dense_47': native_row(p47) if p47.exists() else None}
    prior_sample = read(DENSE_OLD_ROLLUP)
    prior_paid = D_ART / 'paid_native/rollup.json.gz'
    archived_paid = read(prior_paid)
    for n, option, file in ((80, 2, 'full_finished_2.json.gz'), (81, 0, 'full_finished_0.json.gz')):
        source, = [row for row in prior_sample['samples'] if row['roster_id'] == f'stream-{option}-thinned']
        archived = B_ART / file
        counts = read(archived)
        assert counts['n'] == n and counts['public_pair_frame']['mode'] == 'full'
        summary = archived_paid['counts_by_disposition'][source['roster_id']]
        assert sum(summary.values()) == source['full_distinct_handoffs']
        dense[f'dense_{n}'] = {'published_unchanged_frame': source, 'structural': counts['counts'],
                               'base_knots': len(counts['base']), 'base_sha256': counts['base_sha256'],
                               'structural_receipt': receipt(archived),
                               'all_original_full_physical_roles': source['full_distinct_handoffs'],
                               'paid_by_disposition': summary, 'paid_archive_receipt': receipt(prior_paid)}
    literal = {}
    for n in (47, 80, 81):
        p = HERE / 'literal' / f'{n}.json.gz'
        original_control = HERE / 'literal' / f'{n}-dense-calibration.json.gz'
        r = read(p)
        literal[n] = {'counts': r['counts'], 'actual_literal_cases': r['candidate_by_target_count'],
                      'literal_receipt': receipt(p), 'paid_positive_replay': receipt(original_control)}
    unfinished_paid = [r['roster_id'] for r in native if r['paid'] is None
                       or r['paid']['tested'] != r['paid']['first_eight_or_fewer']]
    native_sums = {}
    for size in (47, 80, 81):
        sized = [record for record in native if record['n'] == size]
        observed = Counter()
        structural = Counter()
        older = Counter()
        paid_counts = Counter()
        for row in sized:
            observed.update(row['signed_counts'])
            structural.update(row['structural_counts'])
            older.update(row['blocked_detail']['old_word_counts_by_literal_certificate'])
            if row['paid'] is not None:
                q = row['paid']
                paid_counts.update({k: q[k] for k in ('paid_eligible_panels', 'first_eight_or_fewer',
                                                        'tested', 'paid_positives', 'outside_fixed_slots')})
        native_sums[size] = {'cells_with_recorded_screen': len(sized),
                             'nominal_draws': sum(r['nominal_draws'] for r in sized),
                             'structural_counts_across_cells': dict(structural),
                             'counts_across_actual_signed_observations': dict(observed),
                             'older_word_certificates': dict(older), 'paid_slots': dict(paid_counts)}
    if not a.partial:
        assert not unavailable and not unfinished_paid and dense['dense_47'] is not None
        dense_paid = dense['dense_47']['paid']
        assert dense_paid and dense_paid['tested'] == dense_paid['first_eight_or_fewer']
    res = {'native': native, 'by_size_native': native_sums, 'dense': dense, 'literal': literal,
           'native_unopened_screens': unavailable, 'native_unfinished_paid': unfinished_paid,
           'all_eligible_native_fixed_slots_actually_tested': not unavailable and not unfinished_paid,
           'two_older_knots_sharing_hidden_original_control': opposite_demands_control(),
           'original_rough_feeder_and_dense_47_chronology_controls': receipt(HERE / 'calibration.json')}
    p = a.output or HERE / ('partial_rollup.json' if a.partial else 'rollup.json')
    save(p, res)
    print(p, file_sha(p), 'screens', len(native), 'pending paid', unfinished_paid, 'pending screen', unavailable)


if __name__ == '__main__':
    main()
