"""layered_check.py: do the bound crossing triples alone bind the layer above?  LEAN-THIRD-20261202-001.
For a grown three-layer stage: treat the 27 first-layer readings as free, impose only not-all-equal on the stage's bound
first-layer crossing triples, and ask whether every second-layer crossing triple the stage binds is then bound (its
three majorities never all equal), and whether the top is.  Then the same one layer up: the 9 second-layer readings
free, not-all-equal on the bound second-layer crossings only, is the top bound?  Usage: layered_check.py FILE"""
import sys, json, itertools
from pathlib import Path
from pysat.solvers import Solver
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / 'research/PAIR-TOWER-20261202-001'))
import third3
laws, R = third3.laws, third3.R
d = json.load(open(HERE / sys.argv[1])); K = sorted(d['kept'] if isinstance(d.get('kept'), list) else d['order'])
L1, L2 = R.layers[1], R.layers[2]
c1 = [t for li, t in R.cross if li == 1 and R.bound(K, t)]
c2 = [t for li, t in R.cross if li == 2 and R.bound(K, t)]


def nae(cl, t):
    cl.append(list(t)); cl.append([-x for x in t])


def maj(cl, a, b, c, o):
    for x, y in itertools.combinations((a, b, c), 2):
        cl.append([-x, -y, o]); cl.append([x, y, -o])


def check(stack, trips, targets):
    """stack: the reading variables of a layer and of each layer above it, in order (majorities built between them);
    trips: bound crossing triples imposed; targets: triples asked to be bound"""
    cl = []
    for t in trips:
        nae(cl, t)
    for free, above in zip(stack, stack[1:]):
        for i, o in enumerate(above):
            maj(cl, *free[3 * i:3 * i + 3], o)
    s = Solver(name='g4', bootstrap_with=cl)
    return [not s.solve(assumptions=[-x for x in t]) and not s.solve(assumptions=list(t)) for t in targets]


# the layer variables of the Reader are reused as plain SAT variables (no raw laws in these checks)
up1 = check([L1, L2, list(R.top)], c1, c2 + [R.top])
up2 = check([L2, list(R.top)], c2, [R.top])
out = {'file': sys.argv[1], 'laws': len(K), 'bound first-layer crossings': len(c1), 'bound second-layer crossings': len(c2),
       'second-layer crossings bound by the first-layer crossings alone': '%d of %d' % (sum(up1[:-1]), len(c2)),
       'top bound by the first-layer crossings alone': up1[-1],
       'top bound by the second-layer crossings alone': up2[0]}
print(json.dumps(out))
