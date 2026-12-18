"""Which of THIRD-KNOT's 2,112 states can the flip menu itself reach?  F's own histories through four births (by holder
classes, lowest names, legal under S), compared as sets of unordered pair sequences with the E1 states where I1 and I2
hold.  usage: KNOT_W=1,3,5,7 python -B reach_check.py out/e1_equiv_odd.jsonl
"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flip as F
from grow_flip import Shape

norm = lambda ps: tuple(tuple(sorted(p)) for p in ps)
reach = set()


def visit(s, pairs):
    reach.add(norm(pairs))
    if s.births == 4:
        return
    code = F.Code(s.births + 1, s.holders, s.live)
    adj = code.menu()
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
            if y in adj[x]:
                t = Shape(3)
                for a, b in pairs + [(x, y)]:
                    t.birth(a, b)
                visit(t, pairs + [(x, y)])


visit(Shape(3), [])
e1 = [json.loads(l) for l in open(sys.argv[1])]
e1 = [r for r in e1 if not r.get('summary')]
inv = {norm(r['pairs']) for r in e1 if r['I1'] and r['I2']}
far_inv = sum(1 for r in e1 if r['I1'] and r['I2'] and any(int(k) >= 1 for k in r['F_pairs_by_d']))
allst = {norm(r['pairs']) for r in e1}
print(json.dumps(dict(reached_by_F=len(reach), E1_states_with_I1_I2=len(inv), equal_sets=reach == inv,
                      reached_in_E1=len(reach & allst), I1_I2_states_with_far_pairs=far_inv)))
