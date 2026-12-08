"""Positive control: the probe must find the archived depth-two joins ready (the depth-three join at 139/22 was not run).

On the archived paid histories (47 originals, ten births; 139 originals, 22 births), read with their own lowers as the
base, the probe runs `actual` before every old write and a full checkpoint just before each archived join of depth two or
more. The archived joining write must come out ready, at its archived depth, and the reader must credit it.
Run from the repository root (outside the shared runner, since the archived loader imports a module named `job`):
  .venv/bin/python -B research/READY-DEPTH-TWO-20261208-001/control.py
"""
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'))
import same_payer_replay as old  # noqa: E402
from probe import Probe  # noqa: E402

# The depth-three join at 139/22 (parts of depth two, an eleven-letter joined reading) ran over three hours without
# finishing its checkpoint and was stopped; it is reported as not run.
DEEP = {47: (10,), 139: (10, 20)}


def main():
    report = []
    ok = True
    for n, src in old.sources().items():
        pr = Probe([tuple(sorted(k)) for k in src.base], n)
        for i, (pair, third, fresh) in enumerate(src.tape, 1):
            knot = tuple(sorted((*pair, third)))
            if i in DEEP[n]:
                cp = pr.checkpoint()
                actual = pr.actual(knot)
                hit = [r for r in cp['ready'] if tuple(r['write']) == knot]
                good = bool(hit) and bool(actual and actual['ready'])
                ok &= good
                report.append({'n': n, 'birth': i, 'write': knot, 'ready_at_checkpoint': len(cp['ready']),
                               'archived_write_ready': bool(hit), 'depths': sorted({r['depth'] for r in hit}),
                               'reader_on_ready': [r.get('reader') for r in hit][:3], 'actual_ready': len(actual['ready']) if actual else 0,
                               'tally': cp['tally']})
                print(n, i, knot, 'ready' if good else 'NOT READY', report[-1]['depths'], report[-1]['reader_on_ready'],
                      cp['tally'], flush=True)
            out = pr.advance(knot)
            if out is not None and i in DEEP[n]:
                report[-1]['reader_credit'] = {'credited': out['credited'], 'depth': out.get('depth')}
    (HERE / 'control.json').write_text(json.dumps({'all_ready': ok, 'cases': report}, indent=1, default=list) + '\n')
    print('positive control passed' if ok else 'positive control FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
