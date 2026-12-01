"""bindcheck.py: every carrier enumerate4.py reads binds the top: no allowed state has top word 000 or 111, and each of
the six unequal top words is allowed (z3 on the 27 read distinctions; read distinctions no law holds are free)."""
import sys, json, itertools, z3
from pathlib import Path
HERE = Path(__file__).resolve().parent
import enumerate4 as E
mini = json.load(open(HERE / 'out/minimal.json'))
classes = [c for c in mini['classes'] if c['size'] <= 6]
maj = lambda a, b, c: z3.Or(z3.And(a, b), z3.And(a, c), z3.And(b, c))
x = [z3.Bool('x%d' % i) for i in range(27)]
mid = [maj(x[3 * b], x[3 * b + 1], x[3 * b + 2]) for b in range(9)]
top = [maj(mid[3 * g], mid[3 * g + 1], mid[3 * g + 2]) for g in range(3)]
out = {}
for ci, c in enumerate(classes):
    T = [(a, 3 + b, 6 + cc) for a, b, cc in c['representative']]
    n = bad = 0
    for laws, choice, par in E.carriers_for(T):
        n += 1
        s = z3.Solver()
        for a, b, cc in laws:
            s.add(z3.Not(z3.And(x[a] == x[b], x[b] == x[cc])))
        ok = True
        for w in itertools.product((False, True), repeat=3):
            s.push(); s.add(*[top[g] == w[g] for g in range(3)])
            r = str(s.check())
            s.pop()
            if r != ('sat' if len(set(w)) > 1 else 'unsat'):      # an undecided check counts as a failure
                ok = False
        bad += not ok
    out[ci] = {'size': c['size'], 'carriers': n, 'not exactly the six unequal top words': bad}
    print(ci, out[ci], flush=True)
json.dump(out, open(HERE / 'out/bindcheck.json', 'w'), indent=1)
