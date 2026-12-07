"""Issue literal, signed and paid dispositions for the entire fixed 652-edge list."""

from collections import Counter
from pathlib import Path

from tail_source import BASE_SHA, OLD_N, OUT, ROOT, SIGNED, bind, exact_sources, file_sha, object_sha, read, save


PAID_REF = ROOT / 'research/FIFTH-JOIN-TAIL-20261206-001/paid/suffix_binding.json'
LEDGER = OUT / 'terminal_ledger.json.gz'
SUMMARY = OUT / 'summary.json'


def constant_word(state, knot):
    a, b, c = knot
    bit = (state >> a) & 1
    return ((state >> b) & 1) == bit == ((state >> c) & 1)


def check_originals(base, witnesses, pins, omitted=None):
    names = {v for knot in base for v in knot}
    state, complement = (int(v, 16) for v in witnesses)
    universe = (1 << (1 + max(names))) - 1
    assert state <= universe and complement == state ^ universe
    for sign, word in enumerate((state, complement)):
        assert all((word >> v) & 1 == (b ^ sign) for v, b in pins)
        assert all(constant_word(word, knot) == (i == omitted) for i, knot in enumerate(base))


def signed_control(base, table, signed):
    all_indices = []
    for row in signed:
        lp, rp = (table['fourth_reads'][str(k)] for k in row['fourth_indices'])
        pins = row['original_pins']
        check_originals(base, row['complete_originals_hex'], pins)
        a_words = pins + lp['signed']['A_context_pins'] + [[v, b ^ row['relative_parent_complement']]
                                                           for v, b in rp['signed']['A_context_pins']]
        check_originals(base, row['A_context_originals_hex'], a_words)
        cuts = row['lower_cut_full_originals_hex']
        assert len(cuts) == len(row['literal_cuts']) == 32 and [c['index'] for c in cuts] == row['literal_cuts']
        assert set(lp['physical_lower_cuts']).isdisjoint(rp['physical_lower_cuts'])
        for c in cuts:
            check_originals(base, c['words'], pins, c['index'])
        all_indices.append(row['position'])
    return {'source_signed_positions_rechecked': all_indices, 'whole_lower_witnesses_rechecked': 68 * len(signed)}


def right_controls(base, bank, table):
    proof = read(PAID_REF)
    assert file_sha(SIGNED) == proof['signed_source_sha256'] and proof['physical_lower_sha256'] == BASE_SHA
    old = proof['immutable_eight_denials']
    original = ROOT / old['path']
    assert file_sha(original) == old['sha256'] and old['role_id'] == 4064 and proof['additional_payments'] == 0
    checks = {}
    for key, group in table['parent_groups'].items():
        if not group['right']:
            continue
        row = table['fourth_reads'][key]
        fail = row['failed_pre_top_criteria']
        if fail == ['part_outputs_aligned']:
            x = row['shared']
            controls = [bank['roles'][i]['proof'] for i in row['ordered_role_ids']]
            signs = [dict(r['signed_original_pins'])[x] for r in controls]
            exact_outputs = [r['signed_output_values'][0][0] for r in controls]
            assert signs == [0, 1] and exact_outputs == [0, 0]
            evidence = {'first_failure': fail[0], 'this_fourth_shared_name': x, 'local_sharing_values': signs,
                        'local_output_values': exact_outputs, 'aligned_output_values_under_first_sign': [0, 1]}
        elif fail == ['earlier_A_intact_context']:
            earlier = dict(row['signed']['A_context_pins'])
            after = dict(row['signed']['nominated_original_pins'])
            triple = base[293]
            assert triple == (101, 131, 239) and tuple(earlier[v] for v in triple) == (0, 0, 0)
            assert tuple(after.get(v) for v in triple) == (0, None, 0)
            evidence = {'first_failure': fail[0], 'omitted_word_cannot_occur_before_its_replacement': [131, 0],
                        'physical_lower_knot_index_zero_based': 293, 'physical_lower_knot': triple,
                        'excluded_words': ['000', '111']}
        else:
            assert int(key) == proof['common_right_index'] == 22603 and not fail
            assert row['ordered_role_ids'] == proof['ordered_two_physical_roles'] and proof['right_context_matches_original_literal_deep_equality']
            assert group['signed_right'] == proof['all_68_original_positions']
            inherited, = table['inherited_prerequisite_receipts']
            ref = read(ROOT / inherited['reference']['path'])
            assert file_sha(ROOT / inherited['reference']['path']) == inherited['reference']['sha256']
            assert inherited['fourth_index'] == 22603 and object_sha(row) == ref['right_fourth_sha256']
            assert [k['raw_rank'] for k in ref['used_paid_slots']] == [1, 5, 6, 7, 9, 12, 13, 14]
            evidence = {'first_failure': 'inherited_exact_earlier_paid_refusal',
                        'common_fourth_bound': inherited['reference'], 'specialist_binding': bind(PAID_REF),
                        'actual_paid_status': 'no_parent_in_unchanged_eight_slot_bound',
                        'actual_nested_output_payer': proof['failure_summary']['both_actual_output_payers'],
                        'actual_latest_unwritten_gap': ref['unwritten_ternary'], 'missing_words': ref['missing_after_last_write']}
        checks[key] = {'right_fourth_index': int(key), 'physical_role_ids': row['ordered_role_ids'],
                       'raw_right_rows': len(group['right']), 'signed_right_rows': len(group['signed_right']),
                       'raw_positions': group['right'], 'signed_positions': group['signed_right']} | evidence
    assert len(checks) == 6 and sum(g['raw_right_rows'] for g in checks.values()) == 652
    return checks


def main():
    assert not LEDGER.exists() and not SUMMARY.exists()
    base, bank, old, _ = exact_sources()
    table = read(SIGNED)
    all_rows = table['tail_rows']
    signed = [row for row in all_rows if not row['failed']]
    assert [r['position'] for r in all_rows] == list(range(OLD_N + 1, 4749))
    assert [r['position'] for r in signed] == table['flagged_signed_positions'] and not table['unflagged_signed_positions']
    assert len(signed) == 68 and all(r['fourth_indices'][1] == 22603 and r['shared'] == [16, 1] for r in signed)
    old_pass = [row for row in old['fifth_signed'] if not row['failed']]
    assert len(old_pass) == 270 and all(r['fourth_indices'][1] == 22603 and r['shared'] == [16, 1] for r in old_pass)
    control = signed_control(base, table, signed)
    right = right_controls(base, bank, table)
    by_parent, rows = {}, []
    for key, group in table['parent_groups'].items():
        if int(key) == 22603:
            status = 'inherited_exact_earlier_paid_refusal'
        elif group['own_source_failures']:
            status = 'own_source_refused'
        elif group['signed_left']:
            assert not group['signed_right']
            status = 'own_source_passed_only_required_with_a_refused_right_parent'
        else:
            assert not group['signed_right']
            status = 'own_source_passed_every_containing_row_refused_at_source'
        by_parent[key] = group | {'terminal_stage_for_this_docket': status, 'new_actual_payments': 0}
    flags = Counter()
    only_signed = Counter()
    for row, forecast in zip(all_rows, table['source_pair_flags_by_row'], strict=True):
        assert row['position'] == forecast['position']
        assert not forecast['all_cross_pairs_on_declared_origins_apart_from_x'] and not forecast['also_shared_declared_originals']
        assert any(forecast['x_in_named_original_feeders_by_side']) and not any(forecast['x_in_possible_A_lower_output_donors_by_side'])
        positive = [k for k, yes in forecast['flags'].items() if yes]
        flags.update(positive)
        l, r = row['fourth_indices']
        parent_grade = [table['fourth_reads'][str(k)]['failed_pre_top_criteria'] for k in (l, r)]
        if row['failed']:
            outcome = 'signed_source_refusal'
            assert any(parent_grade)
        else:
            outcome = 'right_parent_inherited_exact_eight_slot_refusal'
            only_signed.update(positive)
        rows.append({'position': row['position'], 'fourth_indices': [l, r], 'shared': row['shared'], 'outcome': outcome,
                     'per_side_own_source_failures': parent_grade, 'all_source_failure_reasons': row['failed'],
                     'flags': positive, 'actual_fifth_payer': 'unobserved', 'paid_comparison_opened': False})
    ledger = {'signed_source': bind(SIGNED), 'specialist_paid_binding': bind(PAID_REF),
              'right_dispositions': right, 'all_parent_dispositions': by_parent, 'all_row_dispositions': rows,
              'independently_rechecked_native_originals': control}
    save(LEDGER, ledger)
    totals = {'raw_tail_rows': len(rows), 'right_physical_source_ids': len(right),
              'all_distinct_physical_parent_sources': len(by_parent), 'unflagged_signed_tail_rows': 0,
              'signed_suffix_pairs_with_same_exact_right_refusal': len(signed), 'paid_parent_searches_new': 0,
              'actual_receiving_fifth_offers_tested': 0, 'source_or_paid_outcome': Counter(p['outcome'] for p in rows),
              'per_parent_status': Counter(x['terminal_stage_for_this_docket'] for x in by_parent.values()),
              'flags_all_rows': flags, 'flags_signed_rows': only_signed,
              'right_table': {k: {n: v for n, v in r.items() if n not in ('raw_positions', 'signed_positions')} for k, r in right.items()},
              'base_sha256': BASE_SHA, 'signed_source': bind(SIGNED), 'terminal_ledger': bind(LEDGER),
              'closed_route_order_signed_results': {'route_rows': 4748, 'signed_prefix': len(old_pass), 'signed_suffix': len(signed),
                                                   'all_signed_identical_right_refusal': len(old_pass) + len(signed)},
              'scientific_scope': 'fixed 640-distinction source bank, two-way route-qualified order and unchanged paid grammar'}
    save(SUMMARY, totals)
    print(LEDGER, file_sha(LEDGER), SUMMARY, file_sha(SUMMARY), flush=True)


if __name__ == '__main__':
    main()
