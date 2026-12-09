"""Does the knot law reappear one level up? Three copies of a four-name parity stage laid on one knot's pairs.

A parity stage (PARITY-ATTACH's 16) holds the even class on S = {0, 1, 2, 3} and holds exactly two complementary pairs of S;
laid on a held pair (p, q) of a stage through one of them (its entrance), it copies the distinction p xor q onto two fresh
names (the other pair). Given a knot K = (u1, u2, u3) and a name r with every (ui, r) held, three copies laid on (u1, r),
(u2, r), (u3, r) give six fresh names whose three copied distinctions are ui xor r; K not-all-equal makes them not all equal.
So the six names should miss exactly the 16 words whose three distinctions are all equal, with every five-name part free:
the knot law, a law on pair-choices, carried by legal writes onto three disjoint pairs (with K deleted the six names should
be full). A control: a triple that is not a knot gives the six names every word. (First step: copies on K's own three pairs give distinctions summing to 0 with
exactly two set: 24 allowed words.)
Every write goes through the archived gate one at a time (the whole stage faithful after it) and pays a held pair.
Run from the repository root:
  .venv/bin/python -B research/LIFT-KNOT-20261209-001/lift.py BASE.json OUT [--stages all|first] [--mode seen|own]
BASE.json: {"knots": [...], "K": [u1, u2, u3], "r": r} (r ignored for --mode own).
"""
from itertools import combinations, product
from pathlib import Path
import argparse
import json
import random
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth   # noqa: E402
sys.path.insert(0, str(ROOT / 'research/PINNED-PARITY-20261209-001'))
import pinned as PP   # noqa: E402
from pysat.solvers import Cadical195   # noqa: E402

sys.path.insert(0, str(ROOT / 'research/PARITY-ATTACH-20261209-001'))
from attach import incidence_ok   # noqa: E402
ATT = json.loads((ROOT / 'research/PARITY-ATTACH-20261209-001/out/attach_all.json').read_text())
STAGES = {s['name']: [tuple(k) for k in s['knots']] for s in json.loads((ROOT / 'research/PARITY-ATTACH-20261209-001/out/stages.json').read_text())}


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def missing(knots, S):
    s = Cadical195()
    for t in knots:
        s.add_clause([v + 1 for v in t]); s.add_clause([-(v + 1) for v in t])
    out = [''.join(map(str, w)) for w in product((0, 1), repeat=len(S)) if not s.solve(assumptions=[lit(v, b) for v, b in zip(S, w)])]
    s.delete()
    return out


def forced(knots):
    Q = PP.Pinned(knots, random.Random(5)); V = Q.forced_space([], __import__('collections').Counter())
    basis = {}
    for v in V:
        PP.insert(v, basis)
    out = sorted(sorted(Q.names[i] for i in range(Q.n) if v >> i & 1) for v in basis.values())
    Q.close()
    return out


def lay(stage, order, entrance, onto, nxt):
    """Lay one copy (its attachable order on `entrance`) onto the held pair `onto`; every write through the gate."""
    m = {entrance[0]: onto[0], entrance[1]: onto[1]}
    held = {frozenset(p) for k in stage for p in combinations(k, 2)}
    for j, k in enumerate(order):
        for v in k:
            if v not in m:
                m[v] = nxt; nxt += 1
        t = tuple(sorted(m[v] for v in k))
        new = [v for v in t if all(v not in kk for kk in stage)]
        pays = any(frozenset(p) in held for p in combinations(t, 2) if not set(p) & set(new))
        stage.append(t)
        if not pays or len(new) > 1 or not growth.faithful(stage):
            m['failed_write'] = j
            return None, nxt, m
        held |= {frozenset(p) for p in combinations(t, 2)}
    return stage, nxt, m


def run(base, K, r, name, entrance, mode):
    S = [0, 1, 2, 3]
    far = [v for v in S if v not in entrance]
    order = next(e['order'] for a in ATT if a['name'] == name for e in a['entrance_pairs'] if e['pair'] == sorted(entrance))
    order = [tuple(k) for k in order]
    stage = [tuple(sorted(k)) for k in base]
    nxt = max(v for k in stage for v in k) + 1
    pairs = [(u, r) for u in K] if mode == 'seen' else [(K[0], K[1]), (K[0], K[2]), (K[1], K[2])]
    fars = []
    inc = [incidence_ok(stage, p[0], p[1]) for p in pairs]
    base_faithful = growth.faithful(stage)
    for p in pairs:
        stage, nxt, m = lay(stage, order, sorted(entrance), p, nxt)
        if stage is None:
            return {'stage': name, 'entrance': entrance, 'mode': mode, 'grown': False, 'failed_on': list(p),
                    'failed_write': m.get('failed_write'), 'incidence_ok': inc, 'base_faithful': base_faithful}
        fars.append((m[far[0]], m[far[1]]))
    F = [v for f in fars for v in f]
    miss = missing(stage, F)
    expect = sorted(''.join(map(str, w)) for w in product((0, 1), repeat=6)
                    if len({w[2 * i] ^ w[2 * i + 1] for i in range(3)}) == 1) if mode == 'seen' else None
    allowed_d = sorted({tuple(int(w[2 * i]) ^ int(w[2 * i + 1]) for i in range(3)) for w in
                        (''.join(map(str, x)) for x in product((0, 1), repeat=6)) if w not in set(miss)})
    parts = [len(missing(stage, [v for v in F if v != u])) for u in F]
    kt = tuple(sorted(K))
    without_K = [k for k in stage if k != kt]
    return {'incidence_ok': inc, 'base_faithful': base_faithful,
            'without_K_missing': len(missing(without_K, F)) if kt in stage else None,'stage': name, 'entrance': entrance, 'mode': mode, 'grown': True, 'knots': len(stage),
            'names': len({v for k in stage for v in k}), 'faithful': growth.faithful(stage), 'far_names': F,
            'missing': len(miss), 'missing_is_all_equal_distinctions': (sorted(miss) == expect) if expect else None,
            'allowed_distinction_patterns': allowed_d, 'five_name_parts_missing': parts,
            'forced_parities': forced(stage)}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('base'); ap.add_argument('out'); ap.add_argument('--stages', default='all')
    ap.add_argument('--mode', default='seen')
    a = ap.parse_args()
    b = json.loads(Path(a.base).read_text())
    names = list(STAGES) if a.stages == 'all' else [next(iter(STAGES))]
    res = []
    for n in names:
        S = [0, 1, 2, 3]
        held = [p for p in combinations(S, 2) if any(set(p) <= set(k) for k in STAGES[n])]
        for e in held:
            r = run(b['knots'], b['K'], b.get('r'), n, list(e), a.mode)
            res.append(r)
            print(n, e, a.mode, {k: r.get(k) for k in ('grown', 'faithful', 'missing', 'missing_is_all_equal_distinctions', 'allowed_distinction_patterns', 'five_name_parts_missing')}, len(r.get('forced_parities', [])), flush=True)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps({'base': b, 'mode': a.mode, 'results': res}, indent=1) + '\n')


if __name__ == '__main__':
    main()
