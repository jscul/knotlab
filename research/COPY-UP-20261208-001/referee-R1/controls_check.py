"""Referee R1: own encodings of the two pre-freeze controls and the row counts (389, 111).

1. B394's supplied example (proof.md, "Sharpness of the two-slot projection argument with a supplied old relation"),
   own clauses, every check the proof states, including reimposing Q "in either cut" separately and with both cuts.
2. The advisor's one-value stage: faithfulness before and after the write (archived reader), and Part A by own code.
3. Counts of 0 -> 2 rows by kind from the 16-to-12 study's exact rerun (input data), with the tied pair's being held
   decided on my own stage rebuild.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/COPY-UP-20261208-001/referee-R1/controls_check.py
"""
from collections import Counter
from itertools import product
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rcheck as R  # noqa: E402  (the referee's own module)


def example():
    r, s, c, y, z, w, m, u, v, p, h, k = range(12)
    knots = [(r, s, m), (c, u, v), (z, w, p)]
    rel = []
    for rv, cv in product((0, 1), repeat=2):
        prem = [-(r + 1) if rv else (r + 1), -(s + 1) if rv else (s + 1), -(c + 1) if cv else (c + 1), -(y + 1) if cv else (y + 1)]
        rel.append(prem + [(z + 1) if 1 - rv else -(z + 1)])
        rel.append(prem + [(w + 1) if 1 - rv else -(w + 1)])
    M = tuple(sorted((z, w, m))); rsm = (r, s, m)
    w1, w2, w3 = tuple(sorted((c, u, h))), tuple(sorted((c, h, k))), tuple(sorted((h, k, y)))
    T = [r, s, h, k]; Q = [r, s, z, w]; old = [r, s, c, y]
    out = {}
    out['Q_before_M'] = R.miss(knots, Q, rel)
    out['Q_after_M'] = R.miss(knots + [M], Q, rel)
    out['old_reading_rscy_before_M'] = R.miss(knots, old, rel)
    out['old_reading_rscy_after_M'] = R.miss(knots + [M], old, rel)
    out['target_after_w1'] = R.miss(knots + [M, w1], T, rel)
    out['target_before_closing'] = R.miss(knots + [M, w1, w2], T, rel)
    F = knots + [M, w1, w2, w3]
    sF = R.Sat(F, rel); tm = sF.missing(T); out['target_after_closing'] = tm; out['target_parts_free'] = sF.free(T); sF.close()
    out['class'] = R.target_class(tm)
    qm = out['Q_after_M']; fq = R.forbid_clauses(Q, qm)
    G_M = [x for x in F if x != M]; G_rsm = [x for x in F if x != rsm]; G_both = [x for x in F if x not in (M, rsm)]
    out['delete_M_restores_all'] = R.miss(G_M, T, rel) == []
    out['delete_rsm_restores_all'] = R.miss(G_rsm, T, rel) == []
    out['reimpose_Q_cut_M'] = R.miss(G_M, T, rel + fq) == tm
    out['reimpose_Q_cut_rsm'] = R.miss(G_rsm, T, rel + fq) == tm
    out['reimpose_Q_both_cuts'] = R.miss(G_both, T, rel + fq) == tm
    out['delete_closing_restores_all'] = R.miss([x for x in F if x != w3], T, rel) == []
    # without the supplied relation nothing happens
    out['target_without_relation'] = R.miss(F, T)
    return out


def one_value():
    a, b, c, d, t, p, q, p2, q2 = range(9)
    P = [tuple(sorted(x)) for x in [(a, c, p), (t, p, q), (b, q, d), (t, c, p2), (a, p2, q2), (t, q2, d)]]
    write = (a, b, t)
    out = {'faithful_before': R.growth.faithful(P), 'faithful_after': R.growth.faithful(P + [write])}
    S = [a, b, c, d]
    out['set_before'] = R.miss(P, S); out['set_after'] = R.miss(P + [write], S)
    car = R.carriers(P, a, b, c, d, t)
    out['carriers'] = {f'{al}{v}': lst for (al, v), (prem, lst) in car.items()}
    out['premise'] = {f'{al}{v}': prem for (al, v), (prem, lst) in car.items()}
    return out


def counts():
    C = Counter(); per = {}
    for name in sorted(R.STAGES):
        rows = [r for r in R.rows_of(name) if r['pairs_before'] == 0 and r['pairs_after'] == 2]
        if not rows:
            continue
        base, upper = R.load(name)
        for row in rows:
            cls = R.target_class(row['missing_after'])
            a, b = row['pair']; c, d = [v for v in row['set'] if v not in (a, b)]
            P = base + upper[:row['birth']]
            held = any(c in k and d in k for k in P)
            kind = 'one-one' if cls == (1, 1) else ('(0,2) held' if held else '(0,2) unheld') if cls == (0, 2) else str(cls)
            C[kind] += 1; per.setdefault(name, Counter())[kind] += 1
    return dict(C), {k: dict(v) for k, v in per.items()}


if __name__ == '__main__':
    res = {'example': example(), 'one_value': one_value(), 'counts': counts()}
    (HERE / 'controls_check.json').write_text(json.dumps(res, indent=1, default=str) + '\n')
    print(json.dumps({k: v for k, v in res.items() if k != 'counts'}, indent=1, default=str))
    print(json.dumps(res['counts'][0]))
