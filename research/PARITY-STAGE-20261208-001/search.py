"""One (class, n) cell of the exact search, with a symmetry clause, verification and growth orders.

Classes: odd (the allowed words on S = {0,1,2,3} are the odd words), even (the even words), and two controls: threematch
(the odd words and all-equal, the class of 1,075 native sets) and b394 (all but 0000, 0011, 1100, 1111).
Symmetry: the names outside S are interchangeable, so a used outside name may be required to come before an unused one
(name j + 1 in a knot implies name j in a knot); this keeps a solution whenever one exists.
A found stage is checked by the archived reader (`growth.faithful`) and the kinds tool, against the advisor's three pair
rules (odd: the pairs of S knotted with one outside name are none, one, the three through one name, or all six, and if one
name has all six no other has any; even: an outside name is knotted with at most one pair of S), and for an order the pair
law can grow one write at a time (`orders.py`). If it has no order, up to BLOCK further stages are found by blocking each.
Run from the repository root:
  .venv/bin/python -B research/PARITY-STAGE-20261208-001/search.py CLASS N OUT [--block 20]
"""
from itertools import combinations, product
from pathlib import Path
import argparse
import json
import sys
import time

from pysat.solvers import Cadical195

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'research/KINDS-UP-20261208-001'))
import parity_sat as P   # noqa: E402
from orders import grown_orders, growth   # noqa: E402
import kinds as K   # noqa: E402

WORDS = [''.join(map(str, w)) for w in product((0, 1), repeat=4)]
CLASSES = {
    'odd': [w for w in WORDS if w.count('1') % 2 == 1],
    'even': [w for w in WORDS if w.count('1') % 2 == 0],
    'threematch': [w for w in WORDS if w.count('1') % 2 == 1 or w in ('0000', '1111')],
    'b394': [w for w in WORDS if w not in ('0000', '0011', '1100', '1111')],
}


def symmetry(k, n, top):
    cl = []
    used = {}
    for j in range(4, n):
        top += 1; used[j] = top
        cl.append([-used[j]] + [k[t] for t in k if j in t])
    for j in range(4, n - 1):
        for t in k:
            if j + 1 in t:
                cl.append([-k[t], used[j]])
    return cl


def rules(stage, cls):
    S = (0, 1, 2, 3)
    pairs = [p for p in combinations(S, 2)]
    held = {}
    for t in stage:
        out = [v for v in t if v not in S]
        ins = tuple(v for v in t if v in S)
        if len(out) == 1 and len(ins) == 2:
            held.setdefault(out[0], set()).add(ins)
    bad = []
    for h, ps in held.items():
        if cls == 'odd':
            three = any(ps == {p for p in pairs if s in p} for s in S)
            if not (len(ps) in (0, 1, 6) or three):
                bad.append([h, sorted(ps)])
        if cls == 'even' and len(ps) > 1:
            bad.append([h, sorted(ps)])
    if cls == 'odd':
        full = [h for h, ps in held.items() if len(ps) == 6]
        if full and any(h not in full or len(full) > 1 for h in held):
            bad.append(['all-six with others', full])
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cls'); ap.add_argument('n', type=int); ap.add_argument('out'); ap.add_argument('--block', type=int, default=20)
    a = ap.parse_args()
    t0 = time.time()
    cl, k = P.build(a.n, CLASSES[a.cls])
    top = max(abs(x) for c in cl for x in c)
    cl += symmetry(k, a.n, top)
    res = {'class': a.cls, 'n': a.n, 'clauses': len(cl), 'stages': []}
    s = Cadical195(bootstrap_with=cl)
    ok = s.solve()
    res['sat'] = ok
    res['first_solve_seconds'] = round(time.time() - t0, 2)
    while ok and len(res['stages']) <= a.block:
        m = set(l for l in s.get_model() if l > 0)
        stage = sorted(t for t, v in k.items() if v in m)
        st = K.Stage(stage); miss = st.missing([0, 1, 2, 3]); st.close()
        rec = {'knots': [list(t) for t in stage], 'names': len({v for t in stage for v in t}),
               'faithful': growth.faithful(stage), 'missing_on_S': miss,
               'class_ok': sorted(miss) == sorted(w for w in WORDS if w not in CLASSES[a.cls]),
               'rule_breaks': rules(stage, a.cls) if a.cls in ('odd', 'even') else None}
        orders = grown_orders(stage, limit=1)
        rec['order'] = orders[0] if orders else None
        res['stages'].append(rec)
        if orders or a.cls in ('threematch', 'b394'):
            break
        s.add_clause([-k[t] if t in stage else k[t] for t in k])   # block this exact stage
        ok = s.solve()
    s.delete()
    res['seconds'] = round(time.time() - t0, 2)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, indent=1) + '\n')
    print(a.cls, a.n, 'sat' if res['sat'] else 'unsat', res['first_solve_seconds'], 's;',
          [(r['names'], r['faithful'], r['class_ok'], bool(r['order'])) for r in res['stages']])


if __name__ == '__main__':
    main()
