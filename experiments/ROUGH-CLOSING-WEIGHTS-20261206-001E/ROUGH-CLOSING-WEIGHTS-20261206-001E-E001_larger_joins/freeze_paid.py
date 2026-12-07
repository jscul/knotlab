"""Bind the paid order to the finished lower dockets and any unavailable cells."""

from argparse import ArgumentParser
import json
from subprocess import run

from earlier import ARTIFACTS, file_sha, read, save
from job import cases, paths
from pair_bank import STRATA
from paid_job import PLAN


def build(*, ended_unit=False):
    results = ARTIFACTS / 'source_run/results.jsonl'
    source = {r['case']: r for line in results.read_text().splitlines() if (r := json.loads(line))}
    state = read(ARTIFACTS / 'source_run/state.json')
    terminal = state.get('final') or len(source) == len(tuple(cases()))
    if not terminal and ended_unit:
        live = run(['systemctl', '--user', 'show', state['unit'] + '.service', '-p', 'ActiveState', '--value'],
                   text=True, capture_output=True, check=False)
        assert live.stdout.strip() in ('inactive', 'failed'), 'The source service can still issue a preempting case'
        terminal = True
    assert terminal, 'Source stage may still change priority'
    available, unavailable, dockets = {}, [], {}
    for cell, _ in cases():
        r = source.get(cell)
        if not r or r['status'] != 'ok':
            unavailable.append({'cell': cell, 'run_disposition': r['status'] if r else 'unrun',
                                'reason': r.get('error') if r else 'source_service_terminated_before_cell'})
            continue
        b, p = paths(cell)
        result = read(p)
        receipts = {'bank_sha256': file_sha(b), 'docket_sha256': file_sha(p)}
        assert result['bank_artifact_sha256'] == receipts['bank_sha256'] == r['result']['bank_sha256']
        assert receipts['docket_sha256'] == r['result']['pairs_sha256']
        rows = tuple(result['docket'][rank - 1] for rank in result['fixed_upper_search_positions'])
        available[cell] = rows
        dockets[cell] = {'bound': receipts, 'nominees': len(rows), 'base_sha256': result['base_sha256']}
    nominees = []
    for grade in STRATA:
        for cell, rows in available.items():
            for row in rows:
                if row['stratum'] != grade:
                    continue
                p = row['position']
                nominees.append({'case': f'{cell}-{p:04d}', 'cell': cell, 'position': p, 'stratum': grade,
                                 'binding': dockets[cell]['bound']})
    return {'source_ledger_sha256': file_sha(results), 'available_dockets': dockets, 'unavailable_source_cells': unavailable,
            'relative_order_of_missing_cells_unresolved': bool(unavailable), 'ordered_available_paid_rows': nominees}


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--ended-unit', action='store_true')
    plan = build(ended_unit=cli.parse_args().ended_unit)
    if PLAN.exists():
        assert read(PLAN) == plan, 'The paid docket has already been bound'
    else:
        save(PLAN, plan)
    print(PLAN, file_sha(PLAN), 'nominations', len(plan['ordered_available_paid_rows']),
          'unavailable source cells', len(plan['unavailable_source_cells']), flush=True)


if __name__ == '__main__':
    main()
