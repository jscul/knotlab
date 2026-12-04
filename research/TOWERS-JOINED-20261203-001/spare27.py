"""spare27.py: which tower laws the upper holding makes spare at 27 towers, and the S6 tie.  TOWERS-JOINED-20261203-001.
Usage: spare27.py OUT.json"""
import sys, json, itertools
from pathlib import Path
from collections import Counter
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import joined as jn
import among as am
import takeup as tk

out = {}
# (1) one S6^2 tower with its C top held through its own pairs: the gate, and the tie
laws1, births1, _, _, outs1, groups1, _, _ = jn.build(9, 'S6', 'P6')
S = laws1[0] + births1[0]
V, T = am.compact(S); r = tk.Reader(V, T).read()
names = sorted({x for t in S for x in t})
out['one S6^2 tower with the 19 births: gate'] = am.faithful(S)
out['its tied pairs'] = [[names[a], names[b]] for a, b in r['ties']] if r['allowed'] else None
first = next((i for i in range(1, len(births1[0]) + 1) if not am.faithful(laws1[0] + births1[0][:i])), None)
out['first refused birth'] = first
# (2) 27 P6 towers: tower laws needed at the upper top with and without the upper holding, by tower
laws, births, upper, uhold, outs, groups, O, k = jn.build(27, 'P6', 'P6')
TL = [x for L in laws for x in L]; HB = [x for B in births for x in B]
knots = TL + HB + upper + uhold
nT, nH, nU = len(TL), len(HB), len(upper)
V = max(x for t in knots for x in t) + 1
sel = [V + 1 + i for i in range(len(knots))]; cl = am.clauses(knots, sel); nxt = [sel[-1] + 1]
def maj(a, b, c):
    o = nxt[0]; nxt[0] += 1
    for x, y in itertools.combinations((a, b, c), 2):
        cl.append([-x, -y, o]); cl.append([x, y, -o])
    return o
def reduce(l):
    while len(l) > 1:
        l = [maj(*l[3 * i:3 * i + 3]) for i in range(len(l) // 3)]
    return l[0]
ctop = [reduce([x + 1 for x in g[2]]) for g in groups]
utop = [reduce(ctop[g * 9:(g + 1) * 9]) for g in range(3)]
s = Solver(name='g4', bootstrap_with=cl)
def bound(act):
    return not (s.solve(assumptions=act + [-x for x in utop]) or s.solve(assumptions=act + utop))
full = list(sel); noh = sel[:nT + nH + nU]
for name, act in (('with the upper holding', full), ('without it', noh)):
    spare = [i for i in range(nT) if bound([x for j, x in enumerate(act) if j != i])]
    out['spare tower laws at the upper top, ' + name] = len(spare)
    out['spare by tower (upper slot), ' + name] = dict(Counter(i // 36 for i in spare))
json.dump(out, open(HERE / sys.argv[1], 'w'), indent=1)
print(json.dumps(out))
