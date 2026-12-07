"""Same-source bounded recovery for a named resource-capped full cell."""

from resource import RUSAGE_SELF, getrusage
from pathlib import Path
from time import perf_counter
from unittest.mock import patch

from directed_cost import DirectedCosts
from earlier import ARTIFACTS, FirstJoin, Lower, Section, file_sha, holds_pair, pair_donors, parents_on, read, save, variants_on
from job import lower_input, paths
from pair_bank import score_pairs
from plain_cohorts import PlainCohorts, PlainParentFeasibility
from role_bank import read_bank
from screen_catalogue import first_source_rows


CFG = ARTIFACTS / 'recovery_plan.json'
active_plan = CFG


def setup(params):
    global active_plan
    name = params.get('plan', CFG.name)
    assert Path(name).name == name
    active_plan = ARTIFACTS / name


def cases():
    for row in read(active_plan)['ordered_cells']:
        yield row['cell'], row


def run(case, payload):
    began = perf_counter()
    known = lower_input(payload['weight'], payload['size'])
    assert known.name == payload['original_cell']
    b, p = paths(known.name)
    if payload['phase'] == 'finish_exact_bank':
        assert file_sha(b) == payload['exact_bank_sha256'] and not p.exists()
        bank_artifact = read(b)
        geometry = DirectedCosts(known.rows)
        result = score_pairs(geometry, known, bank_artifact['roles'])
        assert bank_artifact['base_sha256'] == known.source['base_sha256']
        save(p, known.document() | {'bank_artifact_sha256': file_sha(b), **result})
        return {'phase': payload['phase'], 'original_cell': known.name, 'absolute_same_frame': True,
                'bank_sha256': file_sha(b), 'pairs_sha256': file_sha(p), 'fixed_paid_positions': result['fixed_upper_search_positions'],
                'seconds': perf_counter() - began}

    assert payload['phase'] == 'smaller_physical_subframe' and case == known.name + '-r64'
    layer = Lower(case, known.n, known.rows, known.physical_names, known.source)
    geometry = DirectedCosts(layer.rows)
    H = len(geometry.pairs)
    slots = min(64, H)
    ranks = tuple(((2 * k + 1) * H) // (2 * slots) for k in range(slots))
    chosen = tuple(geometry.pairs[r] for r in ranks)
    with Section(layer.rows) as board:
        kept, source_counts = first_source_rows(board, pair_donors(layer.rows), chosen, FirstJoin, holds_pair)
        parents, old_counts = parents_on(PlainParentFeasibility(board), kept)
    variants = variants_on(parents)
    with patch('role_bank.Cohorts', PlainCohorts):
        bank, roles = read_bank(layer, parents, variants, nominal=250_000, per_bin=256)
    del parents, variants
    b, p = paths(case)
    assert not b.exists() and not p.exists()
    count = {'all_held_payers': H, 'opened_payer_ranks': ranks, 'outside_payers': H - slots,
             'retained_first_sources': len(kept), 'earlier_source_counts': source_counts, 'parent_counts': old_counts}
    save(b, layer.document() | {'recovery_as_bounded_subframe': count, 'bank': bank, 'roles': roles})
    results = score_pairs(geometry, layer, roles)
    save(p, layer.document() | {'bank_artifact_sha256': file_sha(b), **results})
    return {'phase': payload['phase'], 'original_cell': known.name, 'absolute_same_frame': False, 'coverage': count,
            'bank_sha256': file_sha(b), 'pairs_sha256': file_sha(p), 'inner_counts': bank['counters'],
            'within_bank_pairs': results['exact_within_bank_structural_count'], 'outer_outcomes': results['outcomes'],
            'fixed_paid_positions': results['fixed_upper_search_positions'], 'seconds': perf_counter() - began,
            'peak_rss_kib': getrusage(RUSAGE_SELF).ru_maxrss}
