"""Freeze recovery only on resource failures or unopened cells after source termination."""

from argparse import ArgumentParser
import json
from pathlib import Path
from subprocess import run

from earlier import ARTIFACTS, file_sha, read, save
from job import cases, paths
from recovery_job import CFG


def main():
    specification = tuple(cases())
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--cell', action='append', choices=[k for k, _ in specification], default=[])
    parser.add_argument('--plan', default=CFG.name)
    parser.add_argument('--ended-unit', action='store_true')
    args = parser.parse_args()
    assert Path(args.plan).name == args.plan
    output = ARTIFACTS / args.plan
    ledger = ARTIFACTS / 'source_run/results.jsonl'
    received = {r['case']: r for line in ledger.read_text().splitlines() if (r := json.loads(line))}
    app = read(ARTIFACTS / 'source_run/state.json')
    final = app['final']
    if not final and args.ended_unit:
        service = run(['systemctl', '--user', 'show', app['unit'] + '.service', '-p', 'ActiveState', '--value'],
                      check=False, capture_output=True, text=True)
        final = service.stdout.strip() in ('inactive', 'failed')
    values = []
    for cell, (w, n) in specification:
        if args.cell and cell not in args.cell:
            continue
        old = received.get(cell)
        if old and old['status'] == 'ok':
            continue
        if old is None:
            assert final, 'An unopened case can still run under the current source service'
        else:
            assert old['status'] in ('timeout', 'memory', 'crashed'), 'Diagnose implementation defects before changing any source'
        b, p = paths(cell)
        fixed = file_sha(b) if b.exists() else None
        if p.exists():
            assert fixed is not None and read(p)['bank_artifact_sha256'] == fixed
            continue
        chosen = 'finish_exact_bank' if fixed else 'smaller_physical_subframe'
        values.append({'cell': cell if fixed else cell + '-r64', 'original_cell': cell, 'weight': w, 'size': n,
                       'phase': chosen, 'exact_bank_sha256': fixed, 'original_status': old['status'] if old else 'unrun'})
    assert values and not output.exists()
    save(output, {'ordered_cells': values, 'same_physical_lower_guaranteed': True,
                  'original_ledger_sha256_at_freeze': file_sha(ledger)})
    print(output, file_sha(output), values, flush=True)


if __name__ == '__main__':
    main()
