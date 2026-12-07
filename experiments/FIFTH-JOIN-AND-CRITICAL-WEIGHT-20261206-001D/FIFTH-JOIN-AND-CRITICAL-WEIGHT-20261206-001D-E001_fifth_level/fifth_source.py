"""Keep separate exact physical supply, signed feasibility, and the paid docket."""

from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from time import perf_counter

from fifth_routes import candidates, materialize_fourths, outer_panels, positions
from fourth_archive import (DirectedCosts, PREVIOUS, RESULTS, ROOT, PlainCohorts, Section, base_payers,
                            file_sha, object_sha, prepare, read, save, signed_tests)


SAVED = ('w100-n320', 'w100-n160', 'w374-n160', 'w374-n320', 'w800-n160-r64', 'w100-n640-r64',
         'w374-n640-r64', 'w800-n320-r64', 'w800-n640-r64')
OLD_W = PREVIOUS / 'paid_aligned/w100-n320/0009.json.gz'
SIGNED_LIMIT = 4_096
PAID_LIMIT = 4


def grade_fourth(item, role_bank, typed, original, payers):
    panel, shared, route = item
    i, j = panel.identity
    if not (i in typed and j in typed):
        for k in (i, j):
            typed.setdefault(k, prepare(role_bank['roles'][k]))
    a, b = typed[i], typed[j]
    graded = signed_tests(original, payers, a, b, 1 << shared, full=True)
    failed, menus = [], ('part_outputs_aligned', 'signed_original_intact', 'earlier_A_intact_context')
    failed.extend(name for name in menus if not graded[name])
    if graded['signed_lower_returns'] != 16:
        failed.append('own_sixteen_signed_returns')
    if graded['unpaid_original_payers']:
        failed.append('own_retained_original_payers')
    signed = [tuple(x) for x in graded['nominated_original_pins']]
    assert tuple(sorted(v for v, _ in signed)) == tuple(positions(panel.measured))
    bits = role_bank['roles'][i]['proof']['signed_output_values'][0]
    assert bits in ([0, 0], (0, 0)), 'Normalize the actual older output convention'
    # Both later parent closes force the complement at their own measured output.
    # This is the nominated source prediction. Paid tapes independently decide it.
    return {'ordered_role_ids': (i, j), 'position': None, 'shared': shared,
            'stratum': 'every_cheapest_both_ways' if route in (0, 2) else 'some_cheapest_both_ways_only',
            'originals': {'axes': tuple(positions(panel.measured)), 'status': 'full', 'method': 'full_panels_glued_by_two_way_cost'},
            'signed': graded, 'predicted_fourth_output_value': bits[0], 'failed_pre_top_criteria': tuple(failed),
            'physical_lower_cuts': tuple(positions(panel.lower_cuts))}


def grade_fifth(left, right, shared, original, payers, n):
    combined = dict(left['signed']['nominated_original_pins'])
    other = dict(right['signed']['nominated_original_pins'])
    assert set(combined) & set(other) == {shared}
    flip = combined[shared] ^ other[shared]
    combined.update((v, b ^ flip) for v, b in other.items())
    pins = tuple(sorted(combined.items()))
    ones = sum(1 << v for v, b in pins if b)
    zeros = sum(1 << v for v, b in pins if not b)
    cuts = tuple(sorted(set(left['physical_lower_cuts']) | set(right['physical_lower_cuts'])))
    assert len(cuts) == 32
    output_signs = (left['predicted_fourth_output_value'], right['predicted_fourth_output_value'] ^ flip)
    failed = []
    if left['failed_pre_top_criteria'] or right['failed_pre_top_criteria']:
        failed.append('one_proposed_fourth_fails_its_own_signed_or_funding_test')
    if output_signs[0] != output_signs[1]:
        failed.append('nominated_fourth_outputs_opposite')
    all_root_payers = sorted({tuple(p['pair']) for s in (left, right) for p in s['signed']['specific_original_payers']})
    absent_payers = [(p, payers[p][0]) for p in all_root_payers if len(payers[p]) == 1 and payers[p][0] in cuts]
    if absent_payers:
        failed.append('real_original_payer_lost_in_crossed_cut')
    replacements = [s['signed']['A_context_pins'] for s in (left, right)]
    a_zeros, a_ones = zeros, ones
    if all(r is not None for r in replacements):
        for lab, row in enumerate(replacements):
            for v, bit in row:
                if bit ^ (flip if lab else 0):
                    a_ones |= 1 << v
                else:
                    a_zeros |= 1 << v
    else:
        failed.append('earlier_A_context_inconsistent')
    intact = original.model(zeros, ones)
    live_earlier = original.model(a_zeros, a_ones)
    if not intact:
        failed.append('nominated_signed_original_absent')
    if live_earlier is None and 'earlier_A_context_inconsistent' not in failed:
        failed.append('combined_earlier_A_context_absent')
    refused_cuts = [i for i in cuts if not original.release(zeros, ones, i)]
    if refused_cuts:
        failed.append('lower_omission_lacks_same_measured_word_violating_only_this_knot')
    result = {'shared': (shared, combined[shared]), 'original_pins': pins, 'literal_cuts': cuts,
              'predicted_outputs': output_signs, 'relative_parent_complement': flip, 'failed': failed,
              'retained_payers_missing': absent_payers, 'failed_cuts': refused_cuts}
    if not failed:
        def signed(state):
            return [state, hex(int(state, 16) ^ ((1 << n) - 1))]
        result['complete_originals_hex'] = signed(intact)
        result['A_context_originals_hex'] = signed(live_earlier)
        result['lower_cut_full_originals_hex'] = [{'index': i, 'words': signed(original.model(zeros, ones, i))} for i in cuts]
    return result


def screen_bank(path, output, *, known=None, new=False):
    tick = perf_counter()
    doc = read(path)
    base, n = tuple(map(tuple, doc['base'])), doc['n']
    assert object_sha(base) == doc['base_sha256']
    geometry = DirectedCosts(base)
    role_rows = outer_panels(doc['roles'])
    raw, selected = candidates(geometry, role_rows, limit=30_000 if new else None)
    fourths = materialize_fourths(role_rows, selected)
    proposed = [record[0] for record in fourths]
    top, available = candidates(geometry, proposed, limit=SIGNED_LIMIT, anchor=known)
    if known is not None:
        assert any(p.identity == known for p in proposed)
    counts, signed_rows, fourth_evidence = Counter(), [], {}
    payers, typed = base_payers(base), {}
    with Section(base) as board, PlainCohorts(board) as original:
        for rank, (kind, (x, i, j)) in enumerate(available, 1):
            sides = []
            for k in (i, j):
                if k not in fourth_evidence:
                    fourth_evidence[k] = grade_fourth(fourths[k], doc, typed, original, payers)
                sides.append(fourth_evidence[k])
            screened = grade_fifth(*sides, x, original, payers, n)
            counts['scored'] += 1
            counts.update(screened['failed'])
            if not screened['failed']:
                counts['signed_and_original_payers'] += 1
            signed_rows.append(screened | {'position': rank, 'pairing_order_group': kind, 'fourth_indices': (i, j)})
    certificate = {'base_sha256': doc['base_sha256'], 'n': n, 'original_bank': {'file': str(path.relative_to(ROOT)), 'sha256': file_sha(path)},
                   'old_eight_roles': len(role_rows), 'known_fourth_role_ids': known, 'fourth_geometry': raw,
                   'fourth_roles_outside_fixed_prefix': raw['both_directions']-len(fourths),
                   'fourth_role_spellings': [{'role_ids': p.identity, 'axes': tuple(positions(p.measured)),
                                              'actual_cut_indices': tuple(positions(p.lower_cuts)), 'shared': x,
                                              'route_priority': order} for p, x, order in fourths],
                   'fifth_geometry': top, 'fifth_routes_outside_signed_cap': top['both_directions']-len(available),
                   'fourth_individual_signed_count': sum(not item['failed_pre_top_criteria'] for item in fourth_evidence.values()),
                   'fourth_signed_reads': fourth_evidence, 'fifth_signed_counts': counts, 'fifth_signed': signed_rows,
                   'seconds': perf_counter()-tick}
    save(output, certificate)
    return certificate


def admissions(certificate, path):
    bank = certificate['original_bank']
    scoring = {'file': str(path.relative_to(ROOT)), 'sha256': file_sha(path)}
    for raw in certificate['fifth_signed']:
        if not raw['failed']:
            yield {'case': f'{path.stem.split(".")[0]}-{raw["position"]:04d}',
                   'bank': bank, 'source': scoring, 'signed_position': raw['position']}


def run_saved():
    w = read(OLD_W)
    anchor = tuple(w['conditional_route_row']['ordered_role_ids'])
    ready, cases = [], []
    for layer in SAVED:
        bank = PREVIOUS / 'sources' / f'{layer}-bank.json.gz'
        out = RESULTS / 'sources' / f'{layer}-topology.json.gz'
        valid = read(out) if out.exists() else screen_bank(bank, out, known=anchor if layer == 'w100-n320' else None)
        assert valid['original_bank']['sha256'] == file_sha(bank)
        ready.append({'frame': layer, 'path': str(out.relative_to(ROOT)), 'sha256': file_sha(out),
                      'fourth_geometry': valid['fourth_geometry'], 'fifth_geometry': valid['fifth_geometry'],
                      'fourth_signed_parents_when_reached': valid['fourth_individual_signed_count'],
                      'signed_counts': valid['fifth_signed_counts'], 'seconds': valid['seconds']})
        cases.extend(admissions(valid, out))
        print(layer, 'fourth routes', valid['fourth_geometry']['both_directions'], 'fifth routes',
              valid['fifth_geometry']['both_directions'], 'signed', valid['fifth_signed_counts'], flush=True)
    result = {'old_fully_paid_W_sha256': file_sha(OLD_W), 'frames': ready,
              'future_paid_cases': cases[:PAID_LIMIT], 'outside_paid_cap': max(len(cases)-PAID_LIMIT, 0)}
    path = RESULTS / 'saved_paid.json'
    save(path, result)
    return result


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--saved', action='store_true')
    cli.add_argument('--bank', type=Path)
    cli.add_argument('--output', type=Path)
    options = cli.parse_args()
    if options.saved:
        assert not options.bank and not options.output
        run_saved()
    else:
        assert options.bank and options.output
        score = screen_bank(options.bank, options.output, new=True)
        only = list(admissions(score, options.output))
        path = RESULTS / f'{options.output.stem.split(".")[0]}_paid.json'
        save(path, {'future_paid_cases': only[:PAID_LIMIT], 'outside_paid_cap': max(len(only)-PAID_LIMIT, 0)})


if __name__ == '__main__':
    main()
