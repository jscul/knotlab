"""Second pass, P6, P8, P9, P10 (second and third runs) and P11 (ticket F,
entry B543), independent code. Exact rationals throughout.
Usage: foundation_secondpass.py <out.json>
"""
import sys, json, itertools
from fractions import Fraction
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from foundation_law import *
from foundation_subspaces import all_subspaces, orbits, from_mask, span, generated
from foundation_pairs import A, T2 as EXACTLY_TWO, price_of
from foundation_count import private_tables
from foundation_seeds6 import seed_words, PAIRS6
from foundation_seedcert import set_partitions


def p6_three_doubles():
    rows = {}
    pairs = [(1, 2), (3, 4), (5, 6), (7, 8)]
    for tri in itertools.permutations(pairs, 3):
        st = seed_state(8, A)
        p = Fraction(1)
        for a, b in tri:
            p *= price_of(st, a, b)
            st = pay(st, a, b, 6)
        pcs = private_tables(8, st.history, st.names)
        d = sum(1 for pc in pcs if pc['G'][0].any() and pc['G'][1].any())
        rows[str(tri)] = dict(price=fr(p), least=min_weight(st), excess=min_weight(st) - 2 - 3, d=d)
    total = sum((Fraction(v['price']) for v in rows.values()), Fraction(0))
    return dict(rows=rows, ordered_triples=len(rows), total=fr(total),
                all_least_7=all(v['least'] == 7 for v in rows.values()))


def lonely_seed_names(st):
    lp = legal_pairs(st)
    partners = {st.names[i] for p in lp for i in p}
    return [n for n in st.names if n <= 6 and n not in partners]


def p8_cycle():
    H = {3, 6, 12, 24, 48, 33, 60, 57, 51, 39, 15, 30}
    assert H == seed_words(sum(1 << PAIRS6.index(tuple(sorted((i, (i + 1) % 6)))) for i in range(6)))
    st0 = seed_state(6, lambda x: x in H)
    E = [x for x in range(64) if bin(x).count('1') % 2 == 0]
    allowed_even = [x for x in E if x not in H]
    is_subspace = len(span(allowed_even)) == len(allowed_even)
    out = dict(missing=len(H), allowed_even=len(allowed_even), allowed_even_is_subspace=is_subspace,
               seed_offers=len(legal_pairs(st0)), first=[])
    for q in (4, 6):
        for i, j in [(a, b) for a in range(1, 7) for b in range(a + 1, 7)]:
            st = pay(st0, i, j, q)
            out['first'].append(dict(q=q, pair=[i, j], missing=count_missing(st),
                                     unpaid_without_partner=lonely_seed_names(st)))
    out['all_four_partnerless'] = all(len(r['unpaid_without_partner']) == 4 for r in out['first'])
    return out


def is_product(H, m):
    """Is the table a product over some partition of the names into two
    nonempty groups (its projections multiplied back)?"""
    for k in range(1, 1 << (m - 1)):
        A_ = [i for i in range(m) if (k >> i) & 1]
        B_ = [i for i in range(m) if not (k >> i) & 1]
        ma = sum(1 << i for i in A_)
        PA = {x & ma for x in H}
        PB = {x & ~ma & ((1 << m) - 1) for x in H}
        if len(PA) * len(PB) == len(H):
            return True
    return False


def p9_k33():
    g = 0
    for a in range(3):
        for b in range(3, 6):
            g |= 1 << PAIRS6.index((a, b))
    H = seed_words(g)
    st0 = seed_state(6, lambda x: x in H)
    E = [x for x in range(64) if bin(x).count('1') % 2 == 0]
    allowed_even = [x for x in E if x not in H]
    lp = [tuple(sorted((st0.names[i], st0.names[j]))) for i, j in legal_pairs(st0)]
    return dict(graph=g, missing=len(H), allowed_even=len(allowed_even),
                allowed_even_is_subspace=len(span(allowed_even)) == len(allowed_even),
                seed_offers=lp, seed_is_product=is_product(H, 6))


def p10_columns():
    """Column statements at the seed (h = 2) on every partition and every
    setting of zero locks on even cells, for every class representative L
    on six and eight names."""
    res = []
    for m in (6, 8):
        parts = list(set_partitions(list(range(m))))
        for k, o in enumerate(orbits(m, all_subspaces(m))):
            mask = min(o)
            Ls = set(from_mask(mask))
            miss = [x for x in range(1 << m) if bin(x).count('1') % 2 == 0 and x not in Ls]
            missset = set(miss)
            S = dict(partitions=0, live_settings=0, ones=0, zeros=0, unique=0, pair=0)
            for P in parts:
                S['partitions'] += 1
                c = len(P)
                masks = [sum(1 << i for i in C) for C in P]
                sig = {}
                for x in range(1 << m):
                    s = 0
                    for j, mk in enumerate(masks):
                        s |= (bin(x & mk).count('1') & 1) << j
                    sig.setdefault(s, []).append(x)
                viable = [a for a, ws in sig.items() if all(w in missset for w in ws)]
                even = [j for j in range(c) if len(P[j]) % 2 == 0]
                for rr in range(len(even) + 1):
                    for lock in itertools.combinations(even, rr):
                        lm = sum(1 << j for j in lock)
                        V = [a for a in viable if a & lm == 0]
                        if not V:
                            continue
                        S['live_settings'] += 1
                        d = c - len(lock)
                        ok_ones = all(bin(a).count('1') >= 2 for a in V)
                        ok_zeros = all(sum(1 for j in range(c) if ((a >> j) & 1) != len(P[j]) % 2) >= 2 for a in V)
                        unl = sum(1 << j for j in range(c)) & ~lm
                        ok_unique = (d != 2) or (len(V) == 1 and V[0] == unl)
                        Vs = set(V)
                        ok_pair = (d <= 2) or all(any((a ^ b) in [(1 << i) | (1 << j) for i in range(c) for j in range(i + 1, c)] for b in Vs) for a in V)
                        S['ones'] += not ok_ones
                        S['zeros'] += not ok_zeros
                        S['unique'] += not ok_unique
                        S['pair'] += not ok_pair
            res.append(dict(m=m, rep=k, generated=generated(mask, m), dimL=len(Ls).bit_length() - 1,
                            failures=dict(ones=S['ones'], zeros=S['zeros'], unique=S['unique'], pair=S['pair']),
                            partitions=S['partitions'], live_settings=S['live_settings']))
            print(res[-1], flush=True)
    return res


def p10_tenlock():
    pairs = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9)]

    def pv(x):
        return tuple(((x >> a) ^ (x >> b)) & 1 for a, b in pairs)
    Lset = {x for x in range(1 << 10) if pv(x) in ((0, 0, 0, 0, 0), (0, 1, 1, 1, 1))}
    Kset = {x for x in range(1 << 10) if pv(x) == (0, 0, 0, 0, 0)}
    assert len(span(list(Lset))) == len(Lset) and 1023 in Lset
    Lw2 = [x for x in Lset if bin(x).count('1') == 2]
    assert span(Lw2 + [1023]) == Kset
    hist = [(1, 2), (11, 12), (13, 15)]
    sL = seed_state(10, lambda x: bin(x).count('1') % 2 == 0 and x not in Lset)
    sK = seed_state(10, lambda x: bin(x).count('1') % 2 == 0 and x not in Kset)
    for a, b in hist:
        sL, sK = pay(sL, a, b, 4), pay(sK, a, b, 4)
    out, parts = decoder(sL, 5)
    pcs = private_tables(10, sL.history, sL.names)
    locked = [pc['inputs'] for pc in pcs if pc['G'][0].any() and not pc['G'][1].any()]
    # L* = L + two-name words inside pieces; K* = span(weight-two words of L*, all-ones)
    Pg = []
    for pc in pcs:
        inp = pc['inputs']
        Pg += [(1 << (inp[0] - 1)) | (1 << (x - 1)) for x in inp[1:]]
    Ls_ = span(list(Lset) + Pg)
    Ks_ = span([x for x in Ls_ if bin(x).count('1') == 2] + [1023])
    lockmasks = [sum(1 << (i - 1) for i in c) for c in locked]
    Y = [x for x in Ls_ if all(bin(x & lm).count('1') % 2 == 0 for lm in lockmasks)]
    criterion_exact = all(x in Ks_ for x in Y)
    return dict(missing_from_L=count_missing(sL), missing_from_Kstar=count_missing(sK),
                Kstar_is_pair_space=Ks_ == Kset, Lstar_equals_L=Ls_ == Lset,
                locked_pieces=locked, decoder_output=int(out.sum()),
                decoder_equals_Kstar_table=bool(np.array_equal(out, sK.T)),
                decoder_exact=bool(np.array_equal(out, sL.T)), retained=len(parts),
                criterion_predicts_exact=criterion_exact)


def p11_some_sign_one_then_lock():
    st = seed_state(8, EXACTLY_TWO)
    st = pay(st, 1, 2, 4)
    pcs = private_tables(8, st.history, st.names)
    # is the piece {1,2} at sign one in some missing word? (some missing word has odd sum on 1,2 in its fillings)
    p12 = [pc for pc in pcs if pc['inputs'] == [1, 2]][0]
    # a missing word with the piece part in G1: product of G1 on {1,2} with singletons fixed
    sign1_used = False
    idx = np.arange(1 << st.N, dtype=np.int64)
    pos = [st.pos(n) for n in p12['names']]
    sub = np.zeros(len(idx), dtype=np.int64)
    for k, ps in enumerate(pos):
        sub |= ((idx >> ps) & 1) << k
    sign1_used = bool(np.any(st.T & p12['G'][1][sub] & ~p12['G'][0][sub]))
    st2 = pay(pay(st, 9, 10, 4), 11, 13, 4)
    pcs2 = private_tables(8, st2.history, st2.names)
    p12b = [pc for pc in pcs2 if pc['inputs'] == [1, 2]][0]
    return dict(after_12_sign_one_in_some_missing_word=sign1_used,
                after_12_signs=[bool(p12['G'][0].any()), bool(p12['G'][1].any())],
                after_lock_signs=[bool(p12b['G'][0].any()), bool(p12b['G'][1].any())],
                after_lock_missing=count_missing(st2))


def main():
    R = {}
    R['P6_three_doubles_on_T2'] = p6_three_doubles()
    print('P6', {k: v for k, v in R['P6_three_doubles_on_T2'].items() if k != 'rows'})
    R['P8_cycle_seed'] = p8_cycle()
    print('P8', {k: v for k, v in R['P8_cycle_seed'].items() if k != 'first'}, R['P8_cycle_seed']['first'][:3])
    R['P9_k33_seed'] = p9_k33()
    print('P9', R['P9_k33_seed'])
    R['P10_ten_name_lock'] = p10_tenlock()
    print('P10 ten', R['P10_ten_name_lock'])
    R['P11'] = p11_some_sign_one_then_lock()
    print('P11', R['P11'])
    R['P10_columns'] = p10_columns()
    json.dump(R, open(sys.argv[1], 'w'), indent=1, default=str)


if __name__ == '__main__':
    main()
