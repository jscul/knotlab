"""Independent recomputation of further numbers stated by the authors
(ticket F, entry B543); run after the blind replay. Imports only the
independent foundation_* modules.
Usage: foundation_compare.py <out.json>
"""
import sys, json, itertools
from fractions import Fraction
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from foundation_law import *
from foundation_subspaces import all_subspaces, orbits, from_mask, generated, span, permute_word
from foundation_pairs import T24, T2, A, C, price_of, offers
from foundation_formula import pieces_of
from foundation_count import private_tables


def aut_group(m, Ls):
    out = []
    for perm in itertools.permutations(range(m)):
        if all(permute_word(x, perm) in Ls for x in Ls):
            out.append(perm)
    return out


def first_payment_orbits(m):
    rows = []
    for k, o in enumerate(orbits(m, all_subspaces(m))):
        mask = min(o)
        L = from_mask(mask)
        Ls = set(L)
        G = aut_group(m, Ls)
        st = seed_state(m, lambda x: bin(x).count('1') % 2 == 0 and x not in Ls)
        lp = [tuple(sorted(p)) for p in legal_pairs(st)]
        seen = set()
        reps = []
        for p in lp:
            if p in seen:
                continue
            orb = {tuple(sorted((g[p[0]], g[p[1]]))) for g in G}
            seen |= orb
            reps.append(p)
        res = {}
        for q in (4, 6):
            ex = 0
            for (i, j) in reps:
                s1 = pay(st, i + 1, j + 1, q)
                out, _ = decoder(s1, 3)
                ex += bool(np.array_equal(out, s1.T))
            res[q] = ex
        rows.append(dict(rep=k, generated=generated(mask, m), aut=len(G),
                         pair_orbits=len(reps), exact_q4=res[4], exact_q6=res[6]))
    return rows


def count_even_partitions(n, h):
    """Number of partitions of n names into h nonempty classes of even size."""
    from functools import lru_cache

    @lru_cache(None)
    def f(n, h):
        # first name's class has size 2s (choose 2s-1 companions)
        if n == 0:
            return 1 if h == 0 else 0
        if h == 0:
            return 0
        tot = 0
        from math import comb
        for s in range(2, n + 1, 2):
            tot += comb(n - 1, s - 1) * f(n - s, h - 1)
        return tot
    return f(n, h)


def run_seq(f, seq, q):
    st = seed_state(8, f)
    for a, b in seq:
        st = pay(st, a, b, q)
    return st


def main():
    R = {}
    R['first_payment_orbits'] = {m: first_payment_orbits(m) for m in (4, 6, 8)}
    for m, rows in R['first_payment_orbits'].items():
        print(m, 'pair orbits', sum(r['pair_orbits'] for r in rows),
              'non-generated', sum(r['pair_orbits'] for r in rows if not r['generated']),
              'exact q4', sum(r['exact_q4'] for r in rows if not r['generated']),
              'exact q6', sum(r['exact_q6'] for r in rows if not r['generated']))
    # cut one on the four-pair tables at 4, 6, 8 fresh names
    cut = {}
    for q in (4, 6, 8):
        for first in ((1, 2), (1, 3)):
            row = {}
            for nm, f in (('T24', T24), ('T2', T2)):
                st = run_seq(f, [first], q)
                pc = popcount_table(st.N)
                h = min_weight(st)
                out, parts = decoder(st, h)
                row[nm] = dict(missing=count_missing(st), least_words=int((st.T & (pc == h)).sum()),
                               offers=len(legal_pairs(st)), decoder_out=int(out.sum()),
                               exact=bool(np.array_equal(out, st.T)))
            cut[f"q{q}_{first}"] = row
            print(q, first, row)
    R['cut_one'] = cut
    # four fresh names: later failures and the lock
    q4 = {}
    for seq in ([(1, 2), (9, 10)], [(1, 2), (3, 4)], [(1, 2), (9, 10), (11, 13)]):
        st = run_seq(T2, seq, 4)
        st0 = run_seq(T24, seq, 4)
        h = 2 + len(seq)
        out, parts = decoder(st, h)
        q4[str(seq)] = dict(missing=count_missing(st), missing_T24=count_missing(st0),
                            tables_equal=bool(np.array_equal(st.T, st0.T)),
                            decoder_out=int(out.sum()), exact=bool(np.array_equal(out, st.T)),
                            retained=len(parts), all_even_partitions=count_even_partitions(st.N, h))
        print(seq, q4[str(seq)])
    R['four_fresh'] = q4
    # the reader: menus, least words and inclusion at every step; the lock on {1,2}
    reader = [(1, 2), (9, 10), (11, 12), (13, 15), (14, 21)]
    s0, s1 = seed_state(8, T24), seed_state(8, T2)
    rows = []
    for a, b in reader:
        same_menu = offers(s0) == offers(s1)
        nmenu = len(offers(s0))
        s0, s1 = pay(s0, a, b, 6), pay(s1, a, b, 6)
        pc = popcount_table(s0.N)
        h = min_weight(s0)
        rows.append(dict(pair=[a, b], menus_equal_before=same_menu, offers_before=nmenu,
                         least_T24=int((s0.T & (pc == h)).sum()), least_T2=int((s1.T & (pc == h)).sum()),
                         least_equal=bool(np.array_equal(s0.T & (pc == h), s1.T & (pc == h))),
                         T2_inside_T24=bool(np.all(s0.T | ~s1.T))))
        print(rows[-1], flush=True)
    R['reader_steps'] = rows
    # private signs of the pieces after the reader (independent private tables)
    pcs = private_tables(8, s1.history, s1.names)
    R['reader_pieces'] = [dict(inputs=p['inputs'], sign0=bool(p['G'][0].any()), sign1=bool(p['G'][1].any())) for p in pcs]
    del s0, s1
    print(R['reader_pieces'])
    # the arbitrary control: step data and least weights
    stA, stC = seed_state(8, A), seed_state(8, C)
    steps = []
    for a, b in [(1, 2), (3, 4), (5, 6), (7, 8)]:
        row = {}
        for nm, st in (('A', stA), ('C', stC)):
            pr, deg, e = pair_prices(st)
            i, j = sorted((st.pos(a), st.pos(b)))
            row[nm] = dict(eligible=e, offers=len(pr), partners=[deg[i], deg[j]], price=fr(pr[(i, j)]))
        stA, stC = pay(stA, a, b, 6), pay(stC, a, b, 6)
        row['minw_after'] = [min_weight(stA), min_weight(stC)]
        steps.append(row)
        print(row)
    R['control_steps'] = steps
    pcsA = private_tables(8, stA.history, stA.names)
    R['control_pieces'] = [dict(inputs=p['inputs'], sign0=bool(p['G'][0].any()), sign1=bool(p['G'][1].any())) for p in pcsA]
    print(R['control_pieces'])
    # tables after other orders of the four doubles: still four separate mixed even sixes
    me, mo = mixed_tables(6)
    prod = me
    for _ in range(3):
        prod = (me[:, None] & prod[None, :]).reshape(-1)
    okall = True
    for perm in itertools.permutations([(1, 2), (3, 4), (5, 6), (7, 8)]):
        st = seed_state(8, A)
        for a, b in perm:
            st = pay(st, a, b, 6)
        okall &= bool(np.array_equal(st.T, prod))
    R['control_all_orders_four_sixes'] = okall
    print('all orders give four mixed even sixes', okall)
    # six-name seed outside the class (authors' Proposition C2), four fresh names
    def six(x):
        p = [((x >> a) ^ (x >> b)) & 1 for a, b in ((0, 1), (2, 3), (4, 5))]
        return p == [1, 1, 0]
    st = seed_state(6, six)
    stc = seed_state(6, lambda x: bin(x).count('1') % 2 == 0 and x not in (0, 63))
    seqC2 = [(1, 2), (3, 4), (5, 6)]
    info = dict(missing=count_missing(st), minw=min_weight(st), offers=len(legal_pairs(st)))
    for a, b in seqC2:
        info.setdefault('prices', []).append(fr(price_of(st, a, b)))
        st, stc = pay(st, a, b, 4), pay(stc, a, b, 4)
    iss = {n: t for t, (_, issue) in enumerate(st.history) for n in issue}
    lp = legal_pairs(st)
    info['cross_offers_after_pairs'] = sum(1 for i, j in lp if iss[st.names[i]] != iss[st.names[j]])
    info['pieces_after_pairs'] = [dict(inputs=p['inputs'], sign0=bool(p['G'][0].any()), sign1=bool(p['G'][1].any()))
                                  for p in private_tables(6, st.history, st.names)]
    for a, b in [(15, 16), (17, 19)]:
        info.setdefault('private_prices', []).append(fr(price_of(st, a, b)))
        st, stc = pay(st, a, b, 4), pay(stc, a, b, 4)
    info['pieces_after_lock'] = [dict(inputs=p['inputs'], sign0=bool(p['G'][0].any()), sign1=bool(p['G'][1].any()))
                                 for p in private_tables(6, st.history, st.names)]
    info['equals_nonconstant_even_rival'] = bool(np.array_equal(st.T, stc.T))
    R['six_name_seed'] = info
    print(info)
    json.dump(R, open(sys.argv[1], 'w'), indent=1, default=str)


if __name__ == '__main__':
    main()
