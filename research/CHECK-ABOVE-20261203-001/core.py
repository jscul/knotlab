"""core.py: the least dead parts of dead stages.  CHECK-ABOVE-20261203-001.

For a stuck run, take its first dead prefix (`dead.py`) and drop knots one at a time, in the order newest first, while
the rest stays dead by the certificate; what is left is a dead part none of whose knots can be dropped alone (a least
dead part under one order, not a least in size).  Each is read: its knots, which lie on a crossing's blocks, and the
crossings no stage containing it can bind (those K + C leaves unbound).
Usage: core.py FILE_dead.json FILE.json [RUNS]"""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import above as A, grow as G, dead as D
sys.argv = _argv


def unbindable(K):
    ab = A.Above(A.P6, 2, G.ALL); held = set(K)
    C = [t for t in G.ALL if t not in held and ab.admits(list(K), [t])]
    act = ab.act(list(K) + C)
    return [u for u in A.P6 if not ab.tw.bound(ab.tw.lits(1, u), act)], len(C)


def core(K):
    K = list(K); i = len(K) - 1
    while i >= 0:
        R = K[:i] + K[i + 1:]
        c = A.certificate(R, G.ALL)
        if c and c[0]:
            K = R
        i -= 1
    return K


if __name__ == '__main__':
    dfile, gfile = sys.argv[1], sys.argv[2]; runs = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    dead = {r['run']: r for r in json.load(open(dfile))}
    out = []
    for r in json.load(open(gfile))['rows']:
        d = dead.get(r['run'])
        if not d or not d.get('first dead prefix') or len(out) >= runs:
            continue
        K = [tuple(k) for k in r['knots list']][:d['first dead prefix']]
        c = core(K); un, nC = unbindable(c)
        row = {'run': r['run'], 'dead prefix': len(K), 'least dead part': c,
               'on a crossing': [A.blocks_of(t) in D.CB for t in c], 'blocks': [A.blocks_of(t) for t in c],
               'crossings never bound': un, 'admissible knots': nC}
        out.append(row); print(row, flush=True)
    Path(gfile.replace('.json', '_core.json')).write_text(json.dumps(out, indent=1))
