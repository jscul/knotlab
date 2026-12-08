"""Run complete.py's census (method X or D) on every Part 2 stage in jobs.txt, one stage at a time, and compare each
stage's kept sets with the authors' out/*.json. Writes one file per stage under referee-R1/census_<method>/ and a summary.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/SIXTEEN-TWELVE-20261208-001/referee-R1/run_all.py X
"""
from pathlib import Path
import json
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ref_common import ROOT, load_tape, load_history   # noqa: E402
from complete import census   # noqa: E402  (the referee's own module)

HERE = Path(__file__).resolve().parent
STUDY = ROOT / 'research/SIXTEEN-TWELVE-20261208-001'


def main():
    method = sys.argv[1]
    order = sys.argv[2] if len(sys.argv) > 2 else 'asis'
    outdir = HERE / f'census_{method}'
    outdir.mkdir(exist_ok=True)
    jobs = [l.split() for l in (STUDY / 'jobs.txt').read_text().splitlines() if l.strip()]
    if order == 'small-first':
        jobs.sort(key=lambda j: (0 if 'l94' in j[0] else 1 if 'c0.5' in j[0] else 2))
    summary = []
    for tape, births, out in jobs:
        name = Path(out).name
        dest = outdir / name
        if dest.exists():
            res = json.loads(dest.read_text())
        else:
            base, upper = load_history(tape) if tape.endswith('.json.gz') else load_tape(tape)[1:]
            t0 = time.time()
            rows_x, rows_d, stats = census(base, upper, int(births), method, None)
            res = {'tape': tape, 'births': int(births), 'stats': stats, 'seconds': round(time.time() - t0, 1),
                   'kept': [{k: r[k] for k in ('birth', 'write', 'set', 'missing_after', 'class')} for r in (rows_x if method == 'X' else rows_d) if r.get('kept', True)],
                   'x_not_kept': [r for r in rows_x if not r['kept']]}
            dest.write_text(json.dumps(res, indent=1) + '\n')
        theirs = json.loads((ROOT / out).read_text())
        tk = {(r['birth'], tuple(r['set'])): (tuple(r['missing_after']), tuple(r['signed_class'])) for r in theirs['falls'] if r['kept']}
        mk = {(r['birth'], tuple(r['set'])): (tuple(r['missing_after']), tuple(r['class'])) for r in res['kept']}
        row = {'stage': name, 'old_writes': res['stats']['old_writes'], 'theirs_old_writes': theirs['stats']['old_writes'],
               'mine': len(mk), 'theirs': len(tk), 'only_mine': sorted(set(mk) - set(tk)), 'only_theirs': sorted(set(tk) - set(mk)),
               'differ': sorted(k for k in set(mk) & set(tk) if mk[k] != tk[k]), 'x_not_kept': len(res.get('x_not_kept', [])),
               'seconds': res['seconds']}
        summary.append(row)
        print(row, flush=True)
        (HERE / f'census_{method}_summary.json').write_text(json.dumps(summary, indent=1) + '\n')
    tot = {k: sum(r[k] for r in summary) for k in ('mine', 'theirs', 'old_writes', 'theirs_old_writes')}
    tot['stages_disagreeing'] = [r['stage'] for r in summary if r['only_mine'] or r['only_theirs'] or r['differ']]
    print('TOTAL', tot)


if __name__ == '__main__':
    main()
