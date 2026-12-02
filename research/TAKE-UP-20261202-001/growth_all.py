"""growth_all.py: every seed's history under each rule, without readings (growth alone is cheap).  TAKE-UP-20261202-001.

For each closing bias and each of PAIR-TOWER's 300 seeds: the history under the refusing rule, the laying rule, the
laying rule with born knots alone offering pairs, and the second form; the gate's verdicts per proposal, stalls, the
implied knots laid and the birth of the first, and whether each history equals the refusing rule's and the laying
rule's.  These counts cover the whole sample; the readings (`rates_job.py`) are slower and cover a prefix.
Usage: growth_all.py"""
import sys, json, time
from pathlib import Path
from collections import Counter
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import rates
sys.argv = _argv

ARMS = [('refuse', 'all'), ('take', 'all'), ('take', 'born'), ('take1', 'all')]

if __name__ == '__main__':
    t0 = time.time()
    rows = []
    for b in (0.3, 0.6, 0.9):
        for r in range(300):
            seed = 20261202 + 1000 * int(10 * b) + r
            row = {'b': b, 'run': r}
            final = {}
            for rule, pairs in ARMS:
                st, stalled, ev, reasons, checks = rates.grow(rule, pairs, b, 49, seed)
                key = f'{rule}-{pairs}'
                final[key] = st[max(st)][0]
                row[key] = {'births': max(st), 'stalled': stalled, 'implied knots': sum(ev),
                            'most at one birth': max(ev, default=0),
                            'first implied knot at birth': next((k + 2 for k, e in enumerate(ev) if e), None),
                            'verdicts': dict(reasons), 'checks': dict(checks)}
            for key in final:
                row[key]['same history as refuse'] = final[key] == final['refuse-all']
                row[key]['same history as take-all'] = final[key] == final['take-all']
            rows.append(row)
    out = {}
    for b in (0.3, 0.6, 0.9):
        R = [x for x in rows if x['b'] == b]
        out[str(b)] = {}
        for rule, pairs in ARMS:
            key = f'{rule}-{pairs}'
            v = Counter(); ch = Counter()
            for x in R:
                v.update(x[key]['verdicts']); ch.update(x[key]['checks'])
            out[str(b)][key] = {
                'runs': len(R), 'stalled before 49 births': sum(x[key]['stalled'] for x in R),
                'runs laying an implied knot': sum(x[key]['implied knots'] > 0 for x in R),
                'implied knots': sum(x[key]['implied knots'] for x in R),
                'most at one birth': max(x[key]['most at one birth'] for x in R),
                'same history as the refusing rule': sum(x[key]['same history as refuse'] for x in R),
                'same history as the laying rule': sum(x[key]['same history as take-all'] for x in R),
                'verdicts': dict(v), 'implied-knot checks': dict(ch)}
    out['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(out, indent=1))
    json.dump({'summary': out, 'runs': rows}, open(HERE / 'out/growth_all.json', 'w'))
