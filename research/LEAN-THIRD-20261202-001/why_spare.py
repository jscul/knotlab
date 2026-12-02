"""why_spare.py: for a shed stage (minimize.py output), why each law spare at the top could not be shed: it alone holds
a distinction, the rest forces it, a middle reading would leave every bound crossing triple, or the rest would come
apart (no shared pairs).  LEAN-THIRD-20261202-001.  Usage: why_spare.py out/min_*.json"""
import sys, json
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
import third3, peelorder
laws, G, R = third3.laws, third3.G, third3.R
d = json.load(open(sys.argv[1])); K = d['kept']
held = Counter(x for i in K for x in laws[i])
adj = {i: {j for j in K if j != i and len(set(laws[i]) & set(laws[j])) == 2} for i in K}
why = Counter(); spare = []
for t in K:
    rest = [i for i in K if i != t]
    if not R.bound(rest, R.top):
        continue
    spare.append(t)
    reasons = []
    if any(held[x] == 1 for x in laws[t]): reasons.append('sole holder of a distinction')
    if G.implied(rest, t): reasons.append('forced by the rest')
    if not R.ok(rest, 'joint'): reasons.append('a middle reading leaves every bound crossing')
    if not peelorder.connected(rest, adj): reasons.append('rest comes apart')
    why[' + '.join(reasons) or 'none'] += 1
out = {'file': sys.argv[1], 'laws': len(K), 'spare at the top': len(spare), 'why it stays': dict(why)}
print(json.dumps(out))
