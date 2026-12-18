"""(E2): the exact flip menu F, name for name, on listed states under the rule in KNOT_W (W0 by default), each state
replayed in a fresh diagram store (vt.reset) so that memory stays bounded.
usage: python -B flip_states.py STATES.jsonl [FIRST LAST]  > out/...
"""
import sys, os, json, time
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flip as F
vt = F.vt

states = [json.loads(l) for l in open(sys.argv[1])]
states = [r for r in states if not r.get('summary')]
if len(sys.argv) > 3:
    states = states[int(sys.argv[2]):int(sys.argv[3])]
tab = defaultdict(int)
t0 = time.time()
for st in states:
    vt.reset()
    s = vt.State(cap=3)
    for x, y in st['pairs']:
        s.birth(x, y)
    live = sorted(s.live)
    ex, dep = F.exact_menu(s.h, live)
    legal = sorted((x, y) for x in live for y in ex[x] if x < y)
    b = s.births
    tab[(b, 'states')] += 1
    tab[(b, 'F nonempty')] += bool(legal)
    tab[(b, 'F pairs')] += len(legal)
    tab[(b, 'name pairs')] += len(live) * (len(live) - 1) // 2
    tab[(b, 'names on which the table depends')] += sum(dep.values())
    tab[(b, 'names')] += len(live)
    print(json.dumps(dict(births=b, pairs=st['pairs'], names=len(live), F_pairs=len(legal), F_legal=legal[:50],
                          depends=sum(dep.values()))), flush=True)
print(json.dumps(dict(summary=True, rule=sorted(vt.W), seconds=round(time.time() - t0, 1),
                      table={f'{k[0]} births: {k[1]}': v for k, v in sorted(tab.items())})), flush=True)
