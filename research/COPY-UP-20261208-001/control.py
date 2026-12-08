"""Controls for the copy study, through the same reading code.

1. B394's supplied example (proof.md, "Sharpness of the two-slot projection argument"): knots (r,s,m), (c,u,v), (z,w,p),
   the supplied relation "(r = s and c = y) implies z = w = 1 - r" as clauses, the mark M = (z,w,m), then (c,u,h), (c,h,k)
   and the closing (h,k,y). Expected: the target (r,s,h,k) goes from 16 words to 12 at the closing, class (0, 2); removing M,
   or separately (r,s,m), restores all four words; reimposing Q = (r,s,z,w)'s 14 words alone removes them; removing the
   closing restores them.
2. The advisor's one-value stage: (a,c,p), (t,p,q), (b,q,d), (t,c,p'), (a,p',q'), (t,q',d), then the write (a,b,t).
   Reported: whether it is faithful, what (a,b,c,d) misses before and after the write, and Part A's carriers.
Run from the repository root:
  .venv/bin/python -B research/COPY-UP-20261208-001/control.py
"""
from itertools import product
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import copyup as C   # noqa: E402


def example():
    r, s, c, y, z, w, m, u, v, p, h, k = range(12)
    knots = [(r, s, m), (c, u, v), (z, w, p)]
    # (r = s and c = y) implies z = w = 1 - r, for each sign of r and of c
    rel = []
    for rv, cv in product((0, 1), repeat=2):
        prem = [-C.lit(r, rv), -C.lit(s, rv), -C.lit(c, cv), -C.lit(y, cv)]
        rel.append(prem + [C.lit(z, 1 - rv)]); rel.append(prem + [C.lit(w, 1 - rv)])
    M = (z, w, m); w1, w2, w3 = (c, u, h), (c, h, k), (h, k, y)
    T = [r, s, h, k]; Q = [r, s, z, w]
    out = {}
    s0 = C.solver(knots + [M, w1, w2], rel); out['before_closing'] = C.missing(s0, T); s0.delete()
    F = knots + [M, w1, w2, w3]
    s1 = C.solver(F, rel); tm = C.missing(s1, T); out['after_closing'] = tm; out['class'] = list(C.signed(tm)); s1.delete()
    for lab, drop in (('delete_M', M), ('delete_rsm', (r, s, m)), ('delete_closing', w3)):
        G = [x for x in F if x != drop]
        sg = C.solver(G, rel); out[lab + '_restores_all'] = not C.missing(sg, T); sg.delete()
    sq = C.solver(knots + [M], rel); qm = C.missing(sq, Q); sq.delete()
    G = [x for x in F if x not in (M, (r, s, m))]
    sg = C.solver(G, rel + C.forbid(Q, qm)); out['reimpose_Q_alone_removes'] = sorted(C.missing(sg, T)) == sorted(tm); sg.delete()
    out['Q_missing'] = qm
    return out


def one_value():
    a, b, c, d, t, p, q, p2, q2 = range(9)
    P = [(a, c, p), (t, p, q), (b, q, d), (t, c, p2), (a, p2, q2), (t, q2, d)]
    write = (a, b, t)
    out = {'faithful_before': C.growth.faithful([tuple(sorted(x)) for x in P]),
           'faithful_after': C.growth.faithful([tuple(sorted(x)) for x in P + [write]])}
    S = [a, b, c, d]
    s0 = C.solver(P); out['set_missing_before'] = C.missing(s0, S); s0.delete()
    s1 = C.solver(P + [write]); out['set_missing_after'] = C.missing(s1, S); out['parts_free_after'] = C.parts_free(s1, S); s1.delete()
    row = {'pair': [a, b], 'third': t, 'set': S}
    try:
        out['part_a'] = C.part_a(P, row)
    except AssertionError as e:
        out['part_a'] = f'premise fails: {e}'
    return out


if __name__ == '__main__':
    res = {'b394_example': example(), 'one_value_stage': one_value()}
    (HERE / 'controls.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1))
