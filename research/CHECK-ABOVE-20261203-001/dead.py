"""dead.py: where growth checked from above can no longer finish.  CHECK-ABOVE-20261203-001.

A stage K that realises every state of P6 is **dead from above** when no stage F containing K is finished.  Certificate
(exact): let C be the knots t of the 729 (one distinction in each group) with K + t still realising every state.  A
finished F containing K realises every state, so each of its knots t has K + t realising every state (fewer knots realise
more), so F lies inside K + C; binding a crossing only gets easier with more knots, so if K + C leaves a crossing
unbound, no such F exists.  This ignores the gate, the proposal rule, the order and the cadence: it is about the check
from above alone.  (If K + C binds every crossing the certificate is silent; K may still be dead.)
Deadness passes to every larger stage, so along a recorded birth order the first dead prefix is found by halving.
Usage: dead.py FILE.json [FILE.json ...]"""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import above as A, grow as G
sys.argv = _argv
CB = {tuple(sorted(u)) for u in A.P6}


def certificate(K):
    """(dead by the certificate, admissible knots C, crossings K + C binds)"""
    return A.certificate(K, G.ALL)


def first_dead(order):
    lo, hi = 1, len(order)
    if not certificate(order)[0]:
        return None
    while lo < hi:
        mid = (lo + hi) // 2
        if certificate(order[:mid])[0]:
            hi = mid
        else:
            lo = mid + 1
    return lo


if __name__ == '__main__':
    for f in sys.argv[1:]:
        d = json.load(open(f)); out = []
        for r in d['rows']:
            K = [tuple(k) for k in r['knots list']]
            if r['stop'] == 'finished':
                out.append({'run': r['run'], 'stop': 'finished'}); continue
            dead, nC, b = certificate(K)
            row = {'run': r['run'], 'stop': r['stop'], 'knots': len(K), 'dead by the certificate': dead,
                   'admissible knots': nC, 'crossings bound with all of them': b}
            if dead:
                j = first_dead(K)
                row['first dead prefix'] = j
                row['off the crossings in it'] = sum(A.blocks_of(t) not in CB for t in K[:j])
                row['crossings bound in it'] = A.Above(A.P6, 2, G.ALL).bound(K[:j])
            out.append(row); print(f.split('/')[-1], row, flush=True)
        Path(f.replace('.json', '_dead.json')).write_text(json.dumps(out, indent=1))
