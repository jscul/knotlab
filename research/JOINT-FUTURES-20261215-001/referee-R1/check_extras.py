"""Smaller checks.
(a) q = 3: legality (K1-K3 of the definitional successor) equals the two-word criterion
    on every admissible table on 3, 4, 5 names (the q = 3 prices use that criterion).
(b) Two names: is the hypothesis 'at least three names' used?  Answers versus executable
    sequences on all admissible tables on two names, q = 4 and 6, to depth 5 and 4.
(c) The bypass of seven.md: on the clearing history, the untouched sibling 19-24 keeps an
    odd word exactly at the odd entrance.
(d) Origin prices of the positive copying record from the seed: each named price times
    the number of name pairs with the same pair of origins."""
import json, sys, time
from fractions import Fraction as Fr
from itertools import combinations
from math import comb
import numpy as np
import rlaw, lang, blaw
import check_claim1 as c1

def a_q3():
    out = []
    for N in (3, 4, 5):
        tabs = rlaw.k2_tables(N)
        Hb = np.array([[(h >> w) & 1 for w in range(1 << N)] for h in tabs], dtype=bool)
        IN = rlaw.incoming(3)
        same = tot = 0
        for ia, ib in combinations(range(N), 2):
            new = c1.batch_pay(Hb, N, ia, ib, IN)
            k2ok = c1.batch_k2(new, N + 1)
            legal = np.any(new, axis=1) & k2ok & ~np.all(new, axis=1)
            Hs = Hb[:, rlaw.old_index(N, ia, ib)]
            two = np.any((Hs[:, :, 0, 0] & Hs[:, :, 1, 1]) | (Hs[:, :, 0, 1] & Hs[:, :, 1, 0]), axis=1)
            same += int(np.sum(legal == two)); tot += len(tabs)
        out.append(dict(N=N, agree=same, total=tot))
    return out

def b_two_names():
    out = []
    tabs = rlaw.k2_tables(2)
    QB = rlaw.QuestionBank(2)
    Hb = np.array([[(h >> w) & 1 for w in range(4)] for h in tabs], dtype=bool)
    Q = QB.evaluate(Hb)
    for q, d in ((4, 5), (6, 4)):
        L = np.array([lang.language(Hb[k], 2, q, d, definitional=True) for k in range(len(tabs))])
        viol = 0
        for i in range(len(tabs)):
            for j in range(len(tabs)):
                qs = not np.any(Q[i] & ~Q[j]); ls = not np.any(L[i] & ~L[j])
                if qs and not ls:
                    viol += 1
        distinctQ = len({Q[k].tobytes() for k in range(len(tabs))})
        distinctL = len({L[k].tobytes() for k in range(len(tabs))})
        out.append(dict(q=q, depth=d, tables=len(tabs), answer_classes=distinctQ, sequence_set_classes=distinctL,
                        answers_included_sequences_not=viol))
    return out

def c_bypass():
    law = blaw.Law(6)
    B = law.B
    names = list(range(1, 7))
    ent = {0: law.from_words(names, [w for w in range(64) if bin(w).count('1') % 2 == 0 and w not in (0, 63)]),
           1: law.from_words(names, [w for w in range(64) if bin(w).count('1') % 2 == 1])}
    tapes = dict(clear=[(1, 2), (3, 4), (5, 6), (7, 8), (9, 13), (10, 25), (11, 12)],
                 copy=[(1, 2), (3, 4), (5, 6), (7, 8), (13, 19), (10, 25), (11, 12)],
                 control=[(1, 2), (3, 4), (5, 6), (7, 13), (8, 14), (9, 15), (10, 11)])
    out = {}
    for name, t in tapes.items():
        for v in (0, 1):
            r = blaw.Run(law, names, ent[v], 7)
            assert all(r.step(*p) for p in t)
            C = [x for x in range(19, 25)]
            intact = all(x in r.names for x in C)
            odd_C = intact and B.AND(r.f, B.parity(C, 1)) != 0
            out[f'{name}_v{v}'] = dict(C_intact=intact, C_odd_word=odd_C)
    return out

def d_origin_prices(prices_file):
    rec = json.load(open(prices_file))['positive-copy']
    # origins: 0 = seed 1-8; issue k = 8+6(k-1)+1 .. 8+6k
    def origin(x):
        return 0 if x <= 8 else (x - 9) // 6 + 1
    living = set(range(1, 9))
    steps = [dict(pair=(1, 2), named='1/28')] + [dict(pair=tuple(s['pair']), named=s['named']) for s in rec['steps']]
    total = Fr(1); rows = []
    nxt = 9
    for s in steps:
        a, b = s['pair']
        oa, ob = origin(a), origin(b)
        avail = lambda o: sum(1 for x in living if origin(x) == o)
        slots = comb(avail(oa), 2) if oa == ob else avail(oa) * avail(ob)
        p = Fr(s['named']) * slots
        rows.append([list(s['pair']), s['named'], slots, str(p)])
        total *= p
        living -= {a, b}
        living |= set(range(nxt, nxt + 6)); nxt += 6
    return dict(rows=rows, origin_record_from_seed=str(total))

if __name__ == '__main__':
    t0 = time.time()
    out = dict(q3_legality=a_q3(), two_names=b_two_names(), bypass=c_bypass(),
               origin_prices=d_origin_prices('prices.json'))
    out['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(out, indent=1, default=str))
