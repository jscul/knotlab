"""Referee R1 spot checks (own code): the worked case's knot pairs and d; name pairs on F's own histories through four
births at caps 3 and 4 (the study's 39,094 and 48,167); under W0, whether the table depends on every available name at
all 2,112 states.  usage: python -B r1_spot.py OUT.json
"""
import sys, os, json
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *

O = {1, 3, 5, 7}; W0 = {0, 1, 3, 5, 7, 8}
res = {}
for h in ([(1, 2), (3, 4), (1, 3), (2, 4)], [(1, 2), (3, 1), (4, 2), (3, 4)]):
    s = replay(h)
    m, _ = Table(s, O).flip_menu()
    av = s.classes(True)
    g = knot_graph(s)
    kp = sorted({(av[i][0][0], av[j][0][0]) for (i, j), (f, _) in m.items()
                 if f and len(av[i][0]) == 1 and len(av[j][0]) == 1 and av[i][0] != av[j][0]})
    res[str(h)] = dict(knot_pairs_across=kp, d=[dist(g, [a], [b]) for a, b in kp], missing=Table(s, O).missing_count())
for cap in (3, 4):
    tot = Counter()

    def visit(s):
        tot['states'] += 1
        tot['name pairs'] += len(s.live) * (len(s.live) - 1) // 2
        if len(s.pairs) == 4:
            return
        m, _ = Table(s, O).flip_menu()
        for x, y in canonical_children(s, lambda i, j: m[(i, j)][0]):
            visit(s.copy().birth(x, y))
    visit(St(cap))
    res[f'own histories cap {cap}'] = dict(tot)
states = []


def visit_w0(s):
    states.append(s)
    if len(s.pairs) == 4:
        return
    m, _ = Table(s, W0).flip_menu(want_l1=True)
    for x, y in canonical_children(s, lambda i, j: m[(i, j)][1]):
        visit_w0(s.copy().birth(x, y))


visit_w0(St(3))
dep_all = 0
for s in states:
    t = Table(s, W0)
    dep_all += all(t.depends(i) for i in range(len(t.av)))
res['W0: states where the table depends on every available name'] = [dep_all, len(states)]
json.dump(res, open(sys.argv[1], 'w'), indent=1)
print(json.dumps(res, indent=1))
