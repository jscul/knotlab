"""Referee R1, claim 5: the archived depth-two writes under my own test.

Sources from control_sources.json (extract_control.py). Parts are the frozen reader's credits along each archived tape
(the reader run as a black box, as the study defines parts); everything else is my own code (rtest, rlib.gate).
At each archived depth-two write (47/10, 139/10, 139/20) the stage is the base plus the births before it; I enumerate
every pair of live parts and every legal third (as in enumerate_cp) and report whether the archived write is ready.
"""
from collections import Counter
from itertools import combinations
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path('/home/jscul/p-vs-np-contact-first')
sys.path.insert(0, str(HERE))
from rtest import Stage, make_part, joined, thirds, ready_test, lit  # noqa: E402

sys.path.insert(0, str(ROOT / 'research/ONE-HISTORY-DEPTH-20261207-001/reader'))
from growing import Growing  # noqa: E402  (black box: supplies the parts)

CASES = {'47': (10,), '139': (10, 20)}


def main():
    src = json.loads((HERE / 'control_sources.json').read_text())
    report = []
    for key, at in CASES.items():
        n0 = int(key)
        base = [tuple(k) for k in src[key]['base']]
        tape = [tuple(sorted((*p, z))) for p, z, f in src[key]['tape']]
        reader = Growing(base, n0)
        closings = []
        for i, k in enumerate(tape, 1):
            if i in at:
                st = Stage(base, tape[:i - 1], bank=256)
                parts = [make_part(e) for e in closings]
                live = [p for p in parts if st.allowed([lit(o, b) for o, b in p['S']])]
                tally, ready = Counter(parts=len(parts), live_parts=len(live)), {}
                target = None
                for P, Q in combinations(live, 2):
                    tally['pairs'] += 1
                    reason, J = joined(st, P, Q)
                    if reason:
                        tally[reason] += 1
                        continue
                    tally['compatible_pairs'] += 1
                    for g in thirds(st, P, Q, n0):
                        res = ready_test(st, P, Q, J, g)
                        tally[res['fail'] or 'READY'] += 1
                        if res.get('ready'):
                            ready.setdefault(res['write'], []).append((P['birth'], Q['birth']))
                        if res['write'] == k:
                            target = {x: res.get(x) for x in ('allowed_before', 'lost_after', 'prime',
                                                              'panel_full_before', 'panel_exact_after', 'cp', 'cq',
                                                              'causes_ok', 'gate', 'fail', 'ready')}
                            target['parts'] = (P['birth'], Q['birth'])
                            target['word'] = res['word']
                report.append({'n': n0, 'birth': i, 'write': k, 'legal': st.legal(k), 'archived_write': target,
                               'ready_writes': len(ready), 'ready_records': sum(len(v) for v in ready.values()),
                               'tally': dict(tally)})
                print(json.dumps(report[-1], default=list), flush=True)
                st.delete()
            out = reader.write(k, max(k) == reader.n)
            if out is not None and out['credited']:
                ev = dict(out)
                ev['after_prefix'] = i
                closings.append(ev)
                if i in at:
                    report[-1]['reader_credit'] = {'credited': True, 'depth': out['depth']}
    ok = all(r['archived_write'] and r['archived_write']['ready'] for r in report)
    (HERE / 'control_check.json').write_text(json.dumps({'all_ready': ok, 'cases': report}, indent=1, default=list) + '\n')
    print('all archived depth-two writes ready under my test' if ok else 'NOT ALL READY', flush=True)


if __name__ == '__main__':
    main()
