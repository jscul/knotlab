"""Examples of menu separations among the variant's histories (equal labelled hank data, different menus), through
DEPTH births: which pairs are legal in one history and not in the other, and the d of each such pair."""
import sys, os, json
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.setrecursionlimit(100000)
import variant as vt
from systems import hank_data
from sep_hist_lib import classes
from grow import knot_graph, all_dist, set_dist

DEPTH = int(sys.argv[1]) if len(sys.argv) > 1 else 4
groups = defaultdict(list)


def visit(s):
    adj, single = s.menu()
    live = sorted(s.live)
    L = len(live)
    deg = sum(bin(adj[v]).count('1') for v in live)
    if deg < L * (L - 1):
        key = hank_data(s.births + 1, {nm: tuple(h) for nm, h in s.holders.items()}, s.live)
        groups[key].append((s.pairs, {v: adj[v] for v in live}, {v: tuple(s.holders[v]) for v in live}, s))
    if s.births == DEPTH:
        return
    cl = classes(s)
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
# a menu separation needs two histories with equal data; one of them may have a complete menu, so re-check every group
# among all states: rebuild the complete-menu members by a second pass
print(json.dumps(dict(incomplete_states=sum(len(g) for g in groups.values()), groups=len(groups))), flush=True)
for key, g in groups.items():
    for pairs, adj, hold, s in g[:1]:
        live = sorted(adj)
        R = s.births + 1
        dist = all_dist(knot_graph(s.holders, R))
        bad = [(x, y, hold[x], hold[y], set_dist(dist, hold[x], hold[y])) for x in live for y in live
               if x < y and not adj[x] >> y & 1]
        print(json.dumps(dict(pairs=pairs, illegal=len(bad), illegal_by_holders=sorted({(b[2], b[3], b[4]) for b in bad}),
                              spent={nm: h for nm, h in s.holders.items() if nm not in s.live})), flush=True)
