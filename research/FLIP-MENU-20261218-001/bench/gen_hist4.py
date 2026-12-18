"""(E2) and the state list for (E1): THIRD-KNOT's enumeration of the variant's histories through DEPTH births under the
rule in KNOT_W (W0 by default) and the law's menu L1 (one history per choice of holder classes, lowest names, L1-legal),
as in ../../THIRD-KNOT-20261218-001/bench/parity_code.py.  At every state: the exact flip menu F under that rule, name
for name.  Writes one JSON line per state (births, pairs, names, F's legal pairs) and a summary.
With --list-only, F is not computed (the single pass grew past 2.8 GB in 53 s at depth four; F is then computed per
state from a fresh diagram store by flip_states.py).
usage: python -B gen_hist4.py [DEPTH] [--list-only]
"""
import sys, os, json, time
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flip as F
vt = F.vt

DEPTH = int(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else 4
LIST_ONLY = '--list-only' in sys.argv
tab = defaultdict(int)
t0 = time.time()


def visit(s):
    live = sorted(s.live)
    if LIST_ONLY:
        tab[(s.births, 'states')] += 1
        print(json.dumps(dict(births=s.births, pairs=s.pairs, names=len(live))), flush=True)
        ex = None
    else:
        ex, dep = F.exact_menu(s.h, live)
    if ex is None:
        pass
    else:
        _record(s, live, ex, dep)
    if s.births == DEPTH:
        return
    _children(s)


def _record(s, live, ex, dep):
    legal = sorted((x, y) for x in live for y in ex[x] if x < y)
    tab[(s.births, 'states')] += 1
    tab[(s.births, 'F nonempty')] += bool(legal)
    tab[(s.births, 'F pairs')] += len(legal)
    tab[(s.births, 'names on which the table depends')] += sum(dep.values())
    tab[(s.births, 'names')] += len(live)
    print(json.dumps(dict(births=s.births, pairs=s.pairs, names=len(live), F_pairs=len(legal), F_legal=legal[:50],
                          depends=sum(dep.values()))), flush=True)


def _children(s):
    adj, _ = s.menu()                      # L1, the law's menu, decides which histories are followed
    cl = F.holder_classes(s.holders, s.live)
    for i in range(len(cl)):
        for j in range(i, len(cl)):
            na, nb = cl[i][1], cl[j][1]
            if i == j:
                if len(na) < 2:
                    continue
                x, y = na[0], na[1]
            else:
                x, y = na[0], nb[0]
            if adj[x] >> y & 1:
                visit(s.copy().birth(x, y))


visit(vt.State(cap=3))
print(json.dumps(dict(summary=True, rule=sorted(vt.W), depth=DEPTH, seconds=round(time.time() - t0, 1),
                      table={f'{k[0]} births: {k[1]}': v for k, v in sorted(tab.items())})), flush=True)
