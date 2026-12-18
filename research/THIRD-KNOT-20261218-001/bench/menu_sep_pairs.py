"""The menu separations among the variant's four-birth histories: equal labelled hank data, different menus."""
import sys, os, json
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.setrecursionlimit(100000)
import variant as vt
from systems import hank_data
from sep_hist_lib import classes

groups = defaultdict(list)


def visit(s):
    adj, _ = s.menu()
    if s.births == 4:
        key = hank_data(5, {nm: tuple(h) for nm, h in s.holders.items()}, s.live)
        live = sorted(s.live)
        groups[key].append((s.pairs, tuple(adj[v] for v in live), live,
                            {nm: h for nm, h in s.holders.items() if nm not in s.live}))
        return
    for i, (ha, na) in enumerate(classes(s)):
        for hb, nb in classes(s)[i:]:
            if ha == hb:
                if len(na) < 2:
                    continue
                x, y = na[0], na[1]
            else:
                x, y = na[0], nb[0]
            if adj[x] >> y & 1:
                visit(s.copy().birth(x, y))


visit(vt.State(cap=3))
for key, g in groups.items():
    if len({m for _, m, _, _ in g}) > 1:
        out = []
        for pairs, m, live, spent in g:
            ill = sum(1 for i, x in enumerate(live) for y in live[i + 1:] if not m[i] >> y & 1)
            out.append(dict(pairs=pairs, illegal_pairs=ill, spent=spent))
        print(json.dumps(out))
