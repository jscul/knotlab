"""cadence.py: is the gate's stop on the crossings a stop of the cadence?  CHECK-ABOVE-20261203-001.

In a crossing-first run that ends stuck, take the stage just before its first knot off the crossings' blocks: there
every knot left on a crossing's blocks is refused by the gate read after one birth.  Read every pair of them added
together (the gate read after two births), and every triple when no pair passes: does some batch pass the gate, and does
some passing batch bind a crossing not bound before?
Usage: cadence.py FILE.json [RUNS]"""
import sys, json, itertools
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import above as A, grow as G
sys.argv = _argv
CB = {tuple(sorted(u)) for u in A.P6}

if __name__ == '__main__':
    f = sys.argv[1]; runs = int(sys.argv[2]) if len(sys.argv) > 2 else 10; out = []
    for r in json.load(open(f))['rows']:
        if r['stop'] != 'stuck' or len(out) >= runs:
            continue
        K = [tuple(k) for k in r['knots list']]
        j = next((i for i, t in enumerate(K) if A.blocks_of(t) not in CB), len(K))
        K0 = K[:j]; held = set(K0)
        R = [t for t in G.ALL if A.blocks_of(t) in CB and t not in held]
        singles = [t for t in R if G.gate_fast(K0 + [t])]
        ab = A.Above(A.P6, 2, G.ALL); b0 = ab.bound(K0)
        pairs = [(s, t) for s, t in itertools.combinations(R, 2) if G.gate_fast(K0 + [s, t])]
        pair_binds = sum(ab.bound(K0 + list(p)) > b0 for p in pairs)
        row = {'run': r['run'], 'stage': len(K0), 'crossings bound': b0, 'crossing knots left': len(R),
               'singles passing': len(singles), 'pairs passing': len(pairs), 'passing pairs binding more': pair_binds}
        if not pairs and len(R) <= 40:
            trip = [p for p in itertools.combinations(R, 3) if G.gate_fast(K0 + list(p))]
            row['triples passing'] = len(trip)
        out.append(row); print(row, flush=True)
    Path(f.replace('.json', '_cadence.json')).write_text(json.dumps(out, indent=1))
