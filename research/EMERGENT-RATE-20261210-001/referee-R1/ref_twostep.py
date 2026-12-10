"""Referee R1: what held pins only leave out. From the stored reads, kind events and forced-parity events under the
sampled pins at two steps (both names >= N/16), scaled by the sampling fraction, against the held-pin relations."""
from pathlib import Path
import json
ROOT = Path(__file__).resolve().parents[3]
LK = ROOT / 'research/LATE-KINDS-20261209-001'
for arm in 'AWDT':
    agg = {}
    for p in sorted(LK.glob(f'out/read_big_{arm}_*.json')):
        d = json.loads(p.read_text())
        for N, r in d['reads'].items():
            a = agg.setdefault(N, dict(held_rel=0, two_kev=0, two_fp=0, two_read=0, two_pins=0, est_kev=0.0, est_fp=0.0, hist_with=0, n=0))
            kev = sum(t[5] for k, t in r['tally'].items() if k.startswith('held'))
            tk = sum(t[5] for k, t in r['tally'].items() if k.startswith('two_step'))
            tf = sum(t[3] for k, t in r['tally'].items() if k.startswith('two_step'))
            reads = sum(t[0] for k, t in r['tally'].items() if k.startswith('two_step')) // 2
            assert reads == r['two_step_read'], (reads, r['two_step_read'])
            f = r['two_step_pins'] / r['two_step_read'] if r['two_step_read'] else 0
            a['held_rel'] += kev; a['two_kev'] += tk; a['two_fp'] += tf; a['two_read'] += r['two_step_read']
            a['two_pins'] += r['two_step_pins']; a['est_kev'] += tk * f; a['est_fp'] += tf * f; a['hist_with'] += tk > 0; a['n'] += 1
    print('==', arm)
    for N in ('150', '300', '600', '1200'):
        a = agg[N]; n = a['n']
        print(N, 'held relations/hist %.2f' % (a['held_rel'] / n), '| two-step pins (>=N/16)/hist %.0f read %.0f' % (a['two_pins'] / n, a['two_read'] / n),
              '| two-step kind events seen/hist %.3f, scaled %.2f, hist with any %d' % (a['two_kev'] / n, a['est_kev'] / n, a['hist_with']),
              '| two-step forced parities scaled/hist %.1f' % (a['est_fp'] / n))
