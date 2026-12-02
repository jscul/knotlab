"""rates_job.py: the shared runner's job for rates.py (one case = one run).  TAKE-UP-20261202-001.

Before its first implied knot a history of the laying rule (either form, either source of pairs) is the refusing rule's
history with the same seed, which PAIR-TOWER read with the same readers.  So a run with no implied knot is checked
against PAIR-TOWER's stored final stage and takes PAIR-TOWER's stored readings (marked so); only a run with an implied
knot is read here, with all its knots and with its born knots only.  The first 65 cases of the earlier full-reading
job (`out/run_rates_take_v1`) are the check of that shortcut: the 64 without an implied knot gave PAIR-TOWER's stage
and readings exactly.
Params: rule (take, take1, refuse), pairs (all, born), cap (births), runs (per bias), biases (comma list)."""
import sys, time, json, glob
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
P = {}
PT = {}


def setup(params):
    P.update(rule=params.get('rule', 'take'), pairs=params.get('pairs', 'all'), cap=int(params.get('cap', '49')),
             runs=int(params.get('runs', '300')), biases=[float(x) for x in params.get('biases', '0.3,0.6,0.9').split(',')])
    for f in glob.glob(str(ROOT / 'research/PAIR-TOWER-20261202-001/out/rates_b*_*.json')):
        for r in json.load(open(f)):
            PT[(r['b'], r['run'])] = {'final stage': r['final stage'], 'rows': r['rows'], 'stalled': r['stalled']}


def cases():
    for r in range(P['runs']):
        for b in P['biases']:
            yield f"{P['rule']}-{P['pairs']}-b{b}-r{r}", {'b': b, 'run': r}


def run(case_id, payload):
    import rates
    from collections import Counter
    b, r = payload['b'], payload['run']
    t0 = time.time()
    stages, stalled, events, reasons, checks = rates.grow(P['rule'], P['pairs'], b, P['cap'], 20261202 + 1000 * int(10 * b) + r)
    final = stages[max(stages)][0]
    first = next((k + 2 for k, e in enumerate(events) if e), None)          # birth number (founder = 1)
    rec = {'rule': P['rule'], 'pairs from': P['pairs'], 'b': b, 'run': r, 'births': max(stages),
           'knots': len(final), 'stalled': stalled, 'first implied knot at birth': first,
           'births laying k implied knots': {str(k): v for k, v in Counter(events).items()}, 'gate verdicts': dict(reasons),
           'implied-knot checks': dict(checks), 'final stage': final, 'final born': stages[max(stages)][1]}
    pt = PT.get((b, r))
    if first is None and pt is not None:
        rec['same history as PAIR-TOWER (final stage equal)'] = [list(t) for t in final] == pt['final stage']
        rec['readings'] = 'PAIR-TOWER (same history)' if rec['same history as PAIR-TOWER (final stage equal)'] else 'read here'
    else:
        rec['readings'] = 'read here'
    rows = []
    if rec['readings'] == 'read here':
        for k in sorted(stages):
            knots, born = stages[k]
            row = {'births': k, 'all knots': rates.read(knots)}
            if len(knots) != len(born):
                row['born knots only'] = rates.read(born)
            rows.append(row)
    else:
        rows = [{'births': x['knots'], 'all knots': x} for x in pt['rows']]
    rec['rows'] = rows
    rec['seconds'] = round(time.time() - t0, 1)
    return rec
