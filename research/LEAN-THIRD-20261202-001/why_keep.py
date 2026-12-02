"""why_keep.py: for a stage shed in 'keep' mode (minimize.py), the laws needed for no kept crossing nor the top, and
why each stays: it alone holds a distinction, the rest forces it, or the rest would come apart.  LEAN-THIRD-20261202-001.
Usage: why_keep.py out/min_*_keep_*.json"""
import sys, json
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
import third3, peelorder
laws, G, R = third3.laws, third3.G, third3.R
d = json.load(open(HERE / sys.argv[1])); K = d['kept']
keep = [t for _, t in R.cross if R.bound(K, t)] + [R.top]
held = Counter(x for i in K for x in laws[i])
adj = {i: {j for j in K if j != i and len(set(laws[i]) & set(laws[j])) == 2} for i in K}
why = Counter(); idle = []
for t in K:
    rest = [i for i in K if i != t]
    if not all(R.bound(rest, x) for x in keep):
        continue
    idle.append(t)
    r = []
    if any(held[x] == 1 for x in laws[t]): r.append('sole holder of a distinction')
    if G.implied(rest, t): r.append('forced by the rest')
    if not peelorder.connected(rest, adj): r.append('rest comes apart')
    why[' + '.join(r) or 'none'] += 1
print(json.dumps({'file': sys.argv[1], 'laws': len(K), 'needed for nothing': len(idle), 'why it stays': dict(why),
                  'their words': [third3.core.words[i] for i in idle]}))
