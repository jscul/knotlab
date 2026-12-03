"""rethin.py: the thinning order as a scaffold.  CHECK-ABOVE-20261203-001.

Every finished (or, for the control, bound) grown stage in the given outputs is thinned again newest first and in five
more seeded orders (`grow.thin`), and each result is read (`grow.read`): is strictness after thinning about the grown
stage or about the order?
Usage: rethin.py OUT.json FILE.json [FILE.json ...]   (OUT.json is written in out/: rethin_crossing_first.json for the
crossing-first arms, rethin_bounded.json for the bounded check)"""
import sys, json, random, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import above as A, grow as G
sys.argv = _argv

if __name__ == '__main__':
    out = []; name = sys.argv[1]
    for f in sys.argv[2:]:
        d = json.load(open(f)); gate = d['argv'][2] != 'none'
        for r in d['rows']:
            if r['stop'] not in ('finished', 'bound'):
                continue
            K = [tuple(k) for k in r['knots list']]; ab = A.Above(A.P6, 2, G.ALL)
            res = []
            for order, seed in [('n', 0)] + [('r', s) for s in range(1, 6)]:
                T = G.thin(ab, K, random.Random(seed), order, gate); rd = G.read(ab, T, gate)
                res.append({'order': order, 'seed': seed, 'knots': rd['knots'], 'strict': rd['strict'],
                            'needed at the top': rd['knots needed at the top'],
                            'needed for the layer': rd['knots needed for the layer'],
                            'off the crossings': rd['off the crossings'], 'states lost': rd['states of P6 not realised'],
                            'cover classes': rd['cover classes'], 'list': T})
            row = {'file': Path(f).name, 'run': r['run'], 'grown knots': len(K),
                   'strict in': sum(x['strict'] for x in res), 'of': len(res), 'thinnings': res}
            out.append(row)
            print(row['file'], r['run'], len(K), 'strict in', row['strict in'], 'of', len(res),
                  [x['knots'] for x in res], flush=True)
    (HERE / 'out' / name).write_text(json.dumps(out, indent=1))
