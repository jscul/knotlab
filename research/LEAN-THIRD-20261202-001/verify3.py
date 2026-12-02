"""verify3.py: full checks of a grown three-layer stage from third3.py.  LEAN-THIRD-20261202-001.
Every prefix of the order through the registered gate (read_law_sat); pair legality; the top's words; the crossing
triples bound at each layer; every reading in a bound crossing triple; laws needed at the top.
Usage: verify3.py FILE"""
import sys, json, itertools, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
import tower, order2, third

d = json.load(open(HERE / sys.argv[1]))
laws, n = tower.stage(3)
order = d['order']; sub = sorted(order)
t0 = time.time()
out = {'file': sys.argv[1], 'laws': len(order), 'distinctions held': len({x for i in order for x in laws[i]})}
seq, _ = tower.relabel(laws, order)
out['illegal steps'] = len(tower.legal_steps(seq))
fails = [k for k in range(1, len(order) + 1) if not order2.registered([laws[i] for i in order[:k]])]
out['prefixes failing the registered gate'] = fails
R = third.Reader(laws, 3)
act = [R.sel[i] for i in sub]
out['top words'] = [''.join(map(str, w)) for w in itertools.product((0, 1), repeat=3)
                    if R.s.solve(assumptions=act + [t if b else -t for t, b in zip(R.top, w)])]
by = {}
covered = set()
for li, t in R.cross:
    b = R.bound(sub, t)
    by.setdefault(li, [0, 0]); by[li][0] += b; by[li][1] += 1
    if b:
        covered |= set(t)
out['crossing triples bound, by layer'] = {str(k): '%d of %d' % tuple(v) for k, v in by.items()}
need = {x for L in R.layers[1:-1] for x in L}
out['readings in a bound crossing triple'] = '%d of %d' % (len(need & covered), len(need))
out['laws needed at the top'] = sum(not R.bound([j for j in sub if j != i], R.top) for i in sub)
out['seconds'] = round(time.time() - t0, 1)
print(json.dumps(out, indent=1))
json.dump(out, open(HERE / ('out/verify3_' + Path(sys.argv[1]).stem + '.json'), 'w'), indent=1)
