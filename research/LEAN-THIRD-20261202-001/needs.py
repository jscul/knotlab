"""needs.py: for a grown stage, which laws are needed and for what: the top, a crossing triple bound in the stage (by
layer), or nothing (a law whose removal leaves the top and every bound crossing triple bound).  A339's layered reading
asks the second-layer crossings alone to bind the top and every law to be needed for some crossing; the strict reading
also asks every law to be needed at the top.  LEAN-THIRD-20261202-001.
Usage: needs.py FILE [KEY]   (FILE holds 'order' or a list under 'runs'; KEY = index of the run)"""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
import third3
laws, R = third3.laws, third3.R
d = json.load(open(HERE / sys.argv[1]))
if len(sys.argv) > 2:
    d = d['runs'][int(sys.argv[2])]
K = sorted(d['order'])
bound = [(li, t) for li, t in R.cross if R.bound(K, t)]
need = {'top': 0, 'a first-layer crossing only': 0, 'a second-layer crossing, with the top preserved': 0, 'nothing': 0}
per = []
for i in K:
    rest = [j for j in K if j != i]
    top = not R.bound(rest, R.top)
    c1 = any(not R.bound(rest, t) for li, t in bound if li == 1)
    c2 = any(not R.bound(rest, t) for li, t in bound if li == 2)
    per.append((i, top, c1, c2))
    if top: need['top'] += 1
    elif c2: need['a second-layer crossing, with the top preserved'] += 1   # it may also affect a first crossing
    elif c1: need['a first-layer crossing only'] += 1
    else: need['nothing'] += 1
out = {'file': sys.argv[1:], 'laws': len(K), 'crossings bound': {'1': sum(li == 1 for li, _ in bound), '2': sum(li == 2 for li, _ in bound)},
       'each law needed for': need}
print(json.dumps(out))
