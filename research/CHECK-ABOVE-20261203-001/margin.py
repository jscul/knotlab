"""margin.py: how close the check runs to its edge.  CHECK-ABOVE-20261203-001.

Along a stored run's birth order, count for each of P6's 126 states its lifts left (lower states with those readings
that break no knot held; all 4^9 lifts listed, `above.Bounded` with k = 9), and record after every birth the fewest
lifts any state has, how many states have at most 4, and the lifts with every block constant still alive.  Read beside
the run's first dead prefix (`dead.py`).  The advisor's prediction (3 December 2026): several states are down to one or
two lifts just before the first dead prefix.
Usage: margin.py FILE.json FILE_dead.json [RUNS]"""
import sys, json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import above as A, grow as G
sys.argv = _argv

if __name__ == '__main__':
    gfile, dfile = sys.argv[1], sys.argv[2]; runs = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    dead = {r['run']: r for r in json.load(open(dfile))}
    b = A.Bounded(A.P6, 2, G.ALL, 9); const = np.zeros(len(b.codes), bool)
    for i in range(len(b.S)):                                   # the first code of each state is its constant lift
        const[np.nonzero(b.owner == i)[0][0]] = True
    out = []
    for r in json.load(open(gfile))['rows'][:runs]:
        K = [tuple(k) for k in r['knots list']]; b.alive[:] = True; b.missing(K[:1]); trace = []
        for j in range(1, len(K)):
            b.admits(K[:j], [K[j]])
            left = np.bincount(b.owner[b.alive], minlength=len(b.S))
            trace.append({'size': j + 1, 'fewest lifts': int(left.min()), 'states with at most 4': int((left <= 4).sum()),
                          'constant lifts alive': int((b.alive & const).sum())})
        d = dead.get(r['run'], {}).get('first dead prefix')
        row = {'run': r['run'], 'stop': r['stop'], 'first dead prefix': d, 'trace': trace}
        at = [t for t in trace if d and t['size'] == d]
        print(r['run'], r['stop'], 'dead at', d, 'then', at[0] if at else None,
              'fewest lifts at 20/40/60:', [t['fewest lifts'] for t in trace if t['size'] in (20, 40, 60)], flush=True)
        out.append(row)
    Path(gfile.replace('.json', '_margin.json')).write_text(json.dumps(out, indent=1))


def last_lifts(gfile, dfile, runs=2):
    """the advisor's test of the planted-states link (3 December 2026): at the first dead prefix, how many blocks are not
    constant in the states with one lift left, and how many of the 729 knots break none of those last lifts, against
    729 * 0.75^m (m such states)"""
    dead = {r['run']: r for r in json.load(open(dfile))}
    b = A.Bounded(A.P6, 2, G.ALL, 9); out = []
    for r in json.load(open(gfile))['rows'][:runs]:
        d = dead.get(r['run'], {}).get('first dead prefix')
        if not d:
            continue
        K = [tuple(k) for k in r['knots list']][:d]; b.alive[:] = True; b.missing(K)
        left = np.bincount(b.owner[b.alive], minlength=len(b.S))
        one = [i for i in range(len(b.S)) if left[i] == 1]
        codes = [int(b.codes[np.nonzero(b.alive & (b.owner == i))[0][0]]) for i in one]
        nonconst = []
        for i, c in zip(one, codes):
            base = sum((7 << (3 * j)) for j, v in enumerate(b.S[i]) if v)
            diff = c ^ base
            nonconst.append(sum(1 for j in range(9) if (diff >> (3 * j)) & 7))
        spare = 0
        for t in G.ALL:
            ok = True
            for c in codes:
                x, y, z = ((c >> v) & 1 for v in t)
                if x == y == z:
                    ok = False; break
            spare += ok
        row = {'run': r['run'], 'first dead prefix': d, 'states with one lift left': len(one),
               'blocks not constant in those lifts': sorted(nonconst), 'knots breaking none of them': spare,
               '729 * 0.75^m': round(729 * 0.75 ** len(one), 1),
               'admissible knots at the first dead prefix (dead.py)': None}
        out.append(row); print(row, flush=True)
    return out
