"""Evaluate the fixed first eight full signed depth-three panels on one lower."""

from argparse import ArgumentParser
from functools import lru_cache
from pathlib import Path
import sys
from time import perf_counter

from lower_frames import D_FAMILY, HERE, ROOT, file_sha, read, save


OLD_EPIC = 'GROWN-LOWER-SUPPLY-20261206-001'
PAID_C = ROOT / 'experiments' / f'{OLD_EPIC}C' / f'{OLD_EPIC}C-E001_paid_top'
PAID_D = ROOT / 'experiments' / f'{OLD_EPIC}D' / D_FAMILY
LIMIT = 8

old_path = sys.path[:]
try:
    sys.path[:0] = (str(PAID_C), str(PAID_D))
    import readout
    import search as old_search
    from paid_order import replay_ordered
    from paid_prefix import PrefixChecks
finally:
    sys.path[:] = old_path


def paid_one(document, panel, source_binding):
    base = tuple(map(tuple, document['base']))
    previous_prefix, previous_table = old_search.cheap_roles, readout.exact_table
    prefix = PrefixChecks(base)
    tables = lru_cache(maxsize=1280)(previous_table)
    old_search.cheap_roles = prefix
    readout.exact_table = tables
    try:
        data = {**document, 'passing_candidates': [panel]}
        answer = replay_ordered(data, {'frozen_signed_screen': source_binding})
        answer['exact_prefix_cache'] = prefix.prefix.cache_info()._asdict()
        answer['exact_table_cache'] = tables.cache_info()._asdict()
        return answer
    finally:
        old_search.cheap_roles = previous_prefix
        readout.exact_table = previous_table
        prefix.prefix.cache_clear()
        tables.cache_clear()


def eligible_roster(path):
    screen = read(path)
    admitted = list(old_search.rank_panels(screen['passing_candidates']))
    viable = [x for x in admitted if x['A_old_context_both_signs_live']]
    return screen, admitted, viable


def evaluate(path, output, *, single=None, assemble=False):
    t0 = perf_counter()
    screen, full, viable = eligible_roster(path)
    docket = viable[:LIMIT]
    binding = {'path': str(path.relative_to(ROOT)), 'sha256': file_sha(path)}
    fixed = [{'position': i, 'case_id': row['case_id'], 'family': row['family'],
              'rank': row['rank'], 'variant_indices': row['physical_variant_indices']}
             for i, row in enumerate(docket, 1)]
    if single is None:
        save(output / 'docket.json', {'source': binding, 'count_individual_full_measurements': len(full),
                                      'count_preexisting_A_signs_refused': len(full) - len(viable),
                                      'count_paid_eligible_before_bound': len(viable), 'fixed_panel_order': fixed,
                                      'unopened_paid_eligible': len(viable) - len(docket)})
    else:
        admitted = read(output / 'docket.json')
        assert admitted['source'] == binding
        assert admitted['fixed_panel_order'][single - 1]['case_id'] == fixed[single - 1]['case_id']

    trials = []
    for cell, panel in zip(fixed, docket, strict=True):
        if single is not None and cell['position'] != single:
            continue
        partial = output / f'{cell["position"]:02d}.json.gz'
        if partial.exists():
            row = read(partial)
            assert row['input_bindings']['frozen_signed_screen'] == binding
        elif assemble:
            continue
        else:
            row = paid_one(screen, panel, binding)
            save(partial, row)
        scored, = row['results']
        assert panel['case_id'] == scored['case_id']
        paid = row['paid_top']
        terminal = scored['outcome']
        # A limit at either parent search or final search is a budget result.
        # Necessary original/payer refusals never need a top enumeration.
        limits = [side for side in scored.get('parent_sides', ()) if not side['menu_complete']]
        top = scored.get('top', {})
        top_budget = bool(any(top.get('counts', {}).get(k, 0)
                              for k in ('raw_cap_before_menu_end', 'raw_positive_after_paid_cap')))
        trial = cell | {'paid_top': paid, 'outcome': terminal,
                        'at_least_one_parent_budget_hit': bool(limits) and not paid,
                        'top_budget_hit': top_budget, 'scientific_sha256': file_sha(partial),
                        'path': str(partial.relative_to(HERE)), 'seconds': row['elapsed_seconds']}
        trials.append(trial)
        print(screen['roster_id'], cell['position'], terminal, row['elapsed_seconds'], flush=True)
    if single is not None:
        return
    result = {'source': binding, 'roster_id': screen['roster_id'], 'n': screen['n'],
              'full_individual_panels': len(full), 'paid_eligible_panels': len(viable),
              'no_earlier_sign_on_one_parent': len(full) - len(viable),
              'fixed_panel_count': len(docket), 'evaluated': len(trials), 'trials': trials,
              'unopened_within_fixed_panel_list': len(docket) - len(trials),
              'closed_paid_positives': sum(x['paid_top'] for x in trials),
              'paid_admissions_outside_fixed_eight': len(viable) - len(docket),
              'elapsed_seconds': perf_counter() - t0}
    save(output / 'summary.json', result)


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--roster', required=True)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument('--panel', type=int, choices=range(1, LIMIT + 1))
    mode.add_argument('--assemble', action='store_true')
    a = cli.parse_args()
    path = HERE / 'screens' / f'{a.roster}.json.gz'
    assert a.roster == Path(a.roster).name
    evaluate(path, HERE / 'paid' / a.roster, single=a.panel, assemble=a.assemble)


if __name__ == '__main__':
    main()
