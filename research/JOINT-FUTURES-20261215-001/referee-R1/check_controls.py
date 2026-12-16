"""Claims 3 and 6, recomputed: the prepared controls of controls.md and products.md, the
boundary laws (q = 2, q = 3, pure odd, enlarged constant sections) and the grown
interchange on the eight-name seed.  Exact fractions throughout."""
import json, sys, time
from fractions import Fraction as Fr
from itertools import combinations, product
from math import comb
import numpy as np
import rlaw, lang, blaw

def words_to_int(ws):
    h = 0
    for s in ws:
        h |= 1 << sum(int(c) << k for k, c in enumerate(s))
    return h

def answers(h, N):
    QB = rlaw.QuestionBank(N)
    H = rlaw.int_to_arr(h, N)[None, :]
    return QB, QB.evaluate(H)[0]

def free_draw_two(h, N, q, event):
    """Exact probability, under uniform eligible name then uniform legal partner, of
    event(first_pair, second_pair) over the first two payments (stop counts as no)."""
    law = blaw.Law(q)
    names = list(range(1, N + 1))
    f0 = law.from_words(names, [w for w in range(1 << N) if (h >> w) & 1])
    r0 = blaw.Run(law, names, f0, N + 1)
    m0 = r0.menu()
    tot = Fr(0)
    for p in m0:
        pr, *_ = r0.price(*p, menu=m0)
        r1 = r0.copy(); r1.step(*p)
        m1 = r1.menu()
        for p2 in m1:
            pr2, *_ = r1.price(*p2, menu=m1)
            if event(p, p2):
                tot += pr * pr2
    return tot

def simultaneity():
    H4 = words_to_int(['0000', '1100', '0011', '1111'])
    H3 = words_to_int(['0000', '1100', '0011'])
    QB, a = answers(H4, 4)
    _, b = answers(H3, 4)
    diff = [QB.qs[i] for i in range(len(QB.qs)) if a[i] != b[i]]
    single_agree = all(a[i] == b[i] for i in range(len(QB.qs)) if len(QB.qs[i]) <= 1)
    out = dict(questions=len(QB.qs), true_complete=int(a.sum()), true_three=int(b.sum()),
               differences=len(diff), all_differences_two_groups=all(len(x) == 2 for x in diff),
               single_groups_agree=single_agree)
    for q in (4, 6):
        ev = lambda p, p2: min(p2) > 4
        out[f'both_second_payers_from_first_issue_q{q}'] = [str(free_draw_two(H4, 4, q, ev)),
                                                            str(free_draw_two(H3, 4, q, ev))]
        out[f'formula_q_over_q_plus_2_q{q}'] = str(Fr(q, q + 2))
    return out

def record_prices(law, names, f, seq):
    r = blaw.Run(law, names, f, max(names) + 1)
    steps = []
    for a, b in seq:
        m = r.menu()
        pr, e, deg, offers = r.price(a, b, menu=m)
        steps.append(str(pr))
        if pr == 0:
            break
        r.step(a, b)
    total = Fr(1)
    for s in steps:
        total *= Fr(s)
    return steps, str(total)

def parity_controls():
    E = words_to_int([format(k, '04b') for k in range(16) if bin(k).count('1') % 2 == 0])
    O = words_to_int([format(k, '04b') for k in range(16) if bin(k).count('1') % 2 == 1])
    QB, a = answers(E, 4)
    _, b = answers(O, 4)
    free_only = [i for i, qq in enumerate(QB.qs) if all(r == 0 for m, r in qq)]
    out = dict(true_even=int(a.sum()), true_odd=int(b.sum()),
               free_questions_all_true_both=bool(all(a[i] and b[i] for i in free_only)),
               failing_at_odd=[[[[i + 1 for i in range(4) if (m >> i) & 1], r] for m, r in QB.qs[i]]
                               for i in range(len(QB.qs)) if not b[i]])
    authors = {4: [(1, 2), (3, 5), (4, 6), (7, 8), (9, 10), (13, 14), (11, 12), (15, 16), (21, 29), (25, 33)],
               6: [(1, 2), (3, 5), (4, 6), (7, 8), (11, 12), (17, 18), (9, 10), (13, 14), (19, 20), (23, 41),
                   (15, 16), (21, 22), (29, 47), (35, 53), (65, 77), (71, 83)]}
    for q, seq in authors.items():
        law = blaw.Law(q)
        names = [1, 2, 3, 4]
        fE = law.from_words(names, [w for w in range(16) if (E >> w) & 1])
        fO = law.from_words(names, [w for w in range(16) if (O >> w) & 1])
        out[f'tape_q{q}_even'] = record_prices(law, names, fE, seq)
        out[f'tape_q{q}_odd'] = record_prices(law, names, fO, seq)
    # does a shorter sequence already separate them?  exhaustive to depth 4 (q = 4)
    LE = lang.language(rlaw.int_to_arr(E, 4), 4, 4, 4)
    LO = lang.language(rlaw.int_to_arr(O, 4), 4, 4, 4)
    out['q4_depth4_languages_equal'] = bool(np.array_equal(LE, LO))
    return out

def isolation():
    A = words_to_int(['000000', '110000'])
    B = words_to_int(['000000', '110000', '001111'])
    QB, a = answers(A, 6)
    _, b = answers(B, 6)
    out = dict(questions=len(QB.qs), answers_equal=bool(np.array_equal(a, b)))
    for q in (4,):
        LA = lang.language(rlaw.int_to_arr(A, 6), 6, q, 3)
        LB = lang.language(rlaw.int_to_arr(B, 6), 6, q, 3)
        out[f'languages_equal_depth3_q{q}'] = bool(np.array_equal(LA, LB))
        out['menu'] = lang.menu if False else rlaw.menu_fast(list(range(1, 7)), rlaw.int_to_arr(A, 6))
        IN = rlaw.incoming(q)
        _, sA = rlaw.pay(list(range(1, 7)), rlaw.int_to_arr(A, 6), 1, 2, list(range(7, 7 + q)), IN)
        _, sB = rlaw.pay(list(range(1, 7)), rlaw.int_to_arr(B, 6), 1, 2, list(range(7, 7 + q)), IN)
        out['successors_identical'] = bool(np.array_equal(sA, sB))
    return out

def q2():
    A = words_to_int(['010', '100'])
    B = words_to_int(['010'])
    IN = rlaw.incoming(2)
    out = {}
    for name, h in (('two_words', A), ('one_word', B)):
        H = rlaw.int_to_arr(h, 3)
        legal = []
        for a, b in combinations(range(1, 4), 2):
            nn, nH = rlaw.pay([1, 2, 3], H, a, b, [4, 5], IN)
            if rlaw.knot_ok(nH, len(nn)):
                legal.append((a, b))
        out[name + '_menu_q2'] = legal
    QB, a = answers(A, 3)
    _, b = answers(B, 3)
    out['questions_differing'] = [[[[i + 1 for i in range(3) if (m >> i) & 1], r] for m, r in QB.qs[i]]
                                  for i in range(len(QB.qs)) if a[i] != b[i]]
    # the general q = 2 statement on four names, all tables, depth 3: executable sequences
    # are exactly sequences of disjoint original pairs whose product of EVEN classes is
    # missing at one setting of the remaining originals.
    viol = 0; checked = 0
    for h in rlaw.k2_tables(4):
        H = rlaw.int_to_arr(h, 4)
        L = lang.language(H, 4, 2, 3, IN, definitional=True)
        off, total = lang.offsets(4, 2, 3)
        for g in range(total):
            seq = lang.decode(g, 4, 2, 3)
            names_used = [x for p in seq for x in p]
            pred = all(x <= 4 for x in names_used) and len(set(names_used)) == len(names_used)
            if pred and seq:
                rest = [i for i in range(1, 5) if i not in names_used]
                ok = False
                for r in product((0, 1), repeat=len(rest)):
                    need = True
                    for fills in product(((0, 0), (1, 1)), repeat=len(seq)):
                        bits = dict(zip(rest, r))
                        for (x, y), (u, v) in zip(seq, fills):
                            bits[x] = u; bits[y] = v
                        w = sum(bits[i] << (i - 1) for i in range(1, 5))
                        if not (h >> w) & 1:
                            need = False; break
                    if need:
                        ok = True; break
                pred = ok
            elif not seq:
                pred = True
            checked += 1
            viol += int(pred != bool(L[g]))
    out['q2_four_names_depth3_checked'] = checked
    out['q2_four_names_depth3_violations'] = viol
    return out

def q3():
    out = {}
    law = blaw.Law(3)
    names = [1, 2, 3]
    seq = [(1, 2), (3, 4), (5, 6), (7, 8), (9, 13)]
    for h in (0, 1):
        W = [w for w in range(8) if bin(w).count('1') % 2 == h]
        f = law.from_words(names, W)
        out[f'parity_{h}'] = record_prices(law, names, f, seq)
    E = words_to_int([format(k, '03b') for k in range(8) if bin(k).count('1') % 2 == 0])
    O = words_to_int([format(k, '03b') for k in range(8) if bin(k).count('1') % 2 == 1])
    _, a = answers(E, 3)
    _, b = answers(O, 3)
    out['registered_answers_equal'] = bool(np.array_equal(a, b))
    return out

def pure_odd_and_enlarged():
    out = {}
    E = rlaw.int_to_arr(words_to_int([format(k, '04b') for k in range(16) if bin(k).count('1') % 2 == 0]), 4)
    O = rlaw.int_to_arr(words_to_int([format(k, '04b') for k in range(16) if bin(k).count('1') % 2 == 1]), 4)
    for q in (4, 6):
        IN = rlaw.incoming(q, 'pure_odd')
        d = 4 if q == 4 else 3
        LE = lang.language(E, 4, q, d, IN, definitional=True)
        LO = lang.language(O, 4, q, d, IN, definitional=True)
        out[f'pure_odd_q{q}_depth{d}_equal'] = bool(np.array_equal(LE, LO))
        out[f'pure_odd_q{q}_depth{d}_all_valid_sequences_executable'] = bool(LE.all())
    # enlarged constant sections: identical one-step updates on every admissible table
    for N in (3, 4, 5):
        tabs = rlaw.k2_tables(N)
        Hb = np.array([[(h >> w) & 1 for w in range(1 << N)] for h in tabs], dtype=bool)
        for q in (4, 6):
            A = rlaw.incoming(q, 'main'); B = rlaw.incoming(q, 'enlarged')
            same = 0; tot = 0
            for ia, ib in combinations(range(N), 2):
                import check_claim1 as c1
                x = c1.batch_pay(Hb, N, ia, ib, A); y = c1.batch_pay(Hb, N, ia, ib, B)
                same += int(np.sum(np.all(x == y, axis=1))); tot += len(tabs)
            out[f'enlarged_same_update_N{N}_q{q}'] = [same, tot]
        # the enlarged incoming table itself: missing words all even, so it has full erasures
    for q in (4, 6):
        B = rlaw.incoming(q, 'enlarged')
        miss = ~B.reshape(4, -1)
        ok = True
        for pa, pb in product((0, 1), repeat=2):
            for y in range(1 << q):
                if miss[pa * 2 + pb, y] and (pa + pb + bin(y).count('1')) % 2:
                    ok = False
        out[f'enlarged_table_missing_all_even_q{q}'] = ok
    return out

if __name__ == '__main__':
    t0 = time.time()
    out = dict(simultaneity=simultaneity(), parity=parity_controls(), isolation=isolation(),
               q2=q2(), q3=q3(), pure_odd_and_enlarged=pure_odd_and_enlarged())
    out['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(out, indent=1, default=str))
