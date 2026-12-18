"""Eight-name pair comparison and the arbitrary-start control (ticket F,
entry B543), independent code. Issue size six throughout.

Names 1..8, fixed pairs {1,2},{3,4},{5,6},{7,8}.
  T24 : even words with two or four odd pairs missing.
  T2  : even words with exactly two odd pairs missing.
  A   : words of weight two or six, and the sixteen words opposite in every
        pair, missing (outside the class).
  C   : every nonconstant even word missing (the class with L = {0, 1}).
Usage: foundation_pairs.py <out.json> [--big]   (--big runs the 28-name cut)
"""
import sys, json, time
from fractions import Fraction
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from foundation_law import *

PAIRS = [(0, 1), (2, 3), (4, 5), (6, 7)]


def npairs_odd(x):
    return sum(((x >> a) ^ (x >> b)) & 1 for a, b in PAIRS)


def wt(x):
    return bin(x).count('1')


def T24(x):
    return wt(x) % 2 == 0 and npairs_odd(x) in (2, 4)


def T2(x):
    return wt(x) % 2 == 0 and npairs_odd(x) == 2


def A(x):
    return wt(x) in (2, 6) or npairs_odd(x) == 4


def C(x):
    return wt(x) % 2 == 0 and wt(x) not in (0, 8)


def offers(st):
    lp = legal_pairs(st)
    return sorted(tuple(sorted((st.names[i], st.names[j]))) for i, j in lp)


def price_of(st, a, b):
    pr, deg, e = pair_prices(st)
    i, j = sorted((st.pos(a), st.pos(b)))
    return pr.get((i, j), Fraction(0))


def seq_price(st, seq, q=6, check_each=None):
    p = Fraction(1)
    steps = []
    for a, b in seq:
        pa = price_of(st, a, b)
        steps.append(fr(pa))
        p *= pa
        if pa == 0:
            return Fraction(0), steps, st
        st = pay(st, a, b, q)
    return p, steps, st


def record_chance(seed):
    """Chance, under the free draw, that both payers of draw two belong to
    the issue of draw one; per first payment and in total."""
    st = seed
    pr, deg, e = pair_prices(st)
    per = {}
    total = Fraction(0)
    for (i, j), p1 in pr.items():
        a, b = st.names[i], st.names[j]
        st1 = pay(st, a, b, 6)
        issue = set(st1.history[-1][1])
        pr2, _, _ = pair_prices(st1)
        c = sum((p2 for (k, l), p2 in pr2.items()
                 if st1.names[k] in issue and st1.names[l] in issue), Fraction(0))
        per[f"{a},{b}"] = fr(c)
        total += p1 * c
    return per, total


def main():
    out = sys.argv[1]
    big = '--big' in sys.argv
    R = {}
    seeds = {k: seed_state(8, f) for k, f in dict(T24=T24, T2=T2, A=A, C=C).items()}
    pc8 = popcount_table(8)
    for k, st in seeds.items():
        mw = min_weight(st)
        least = sorted(int(x) for x in np.nonzero(st.T & (pc8 == mw))[0])
        R[k] = dict(missing=count_missing(st), least_weight=mw,
                    least_words=len(least), least_set_hash=hash(tuple(least)),
                    offers=len(offers(st)))
    R['T24_T2_same_least'] = bool(np.array_equal(seeds['T24'].T & (pc8 == 2), seeds['T2'].T & (pc8 == 2)))
    R['T24_T2_same_offers'] = offers(seeds['T24']) == offers(seeds['T2'])
    R['A_C_same_least'] = bool(np.array_equal(seeds['A'].T & (pc8 == 2), seeds['C'].T & (pc8 == 2)))
    R['A_C_same_offers'] = offers(seeds['A']) == offers(seeds['C'])

    # the record: both payers of draw two inside the issue of draw one
    for k in ('T24', 'T2'):
        per, total = record_chance(seeds[k])
        cross = [Fraction(v) for kk, v in per.items()
                 if (int(kk.split(',')[0]) - 1) // 2 != (int(kk.split(',')[1]) - 1) // 2]
        within = [Fraction(v) for kk, v in per.items()
                  if (int(kk.split(',')[0]) - 1) // 2 == (int(kk.split(',')[1]) - 1) // 2]
        R[f'record_{k}'] = dict(per_first=per, total=fr(total),
                                cross_values=sorted(set(map(fr, cross))),
                                within_values=sorted(set(map(fr, within))))

    # third-fourth cross, then one member of the first pair with the survivor of the third
    for k in ('T24', 'T2'):
        res = {}
        for c1 in ((5, 7), (5, 8), (6, 7), (6, 8)):
            surv3 = ({5, 6} - set(c1)).pop()
            for a in (1, 2):
                p, steps, _ = seq_price(seeds[k], [c1, (a, surv3)])
                res[f"{c1}->({a},{surv3})"] = dict(price=fr(p), steps=steps)
        R[f'cross34_{k}'] = res

    # paying one whole pair, then the four-payment odd reader on its issue
    reader = [(1, 2), (9, 10), (11, 12), (13, 15), (14, 21)]
    if big:
        sts = {k: seeds[k] for k in ('T24', 'T2')}
        prices = {k: Fraction(1) for k in sts}
        steps = {k: [] for k in sts}
        rows = []
        for t, (a, b) in enumerate(reader):
            for k in sts:
                pa = price_of(sts[k], a, b)
                steps[k].append(fr(pa))
                prices[k] *= pa
                sts[k] = pay(sts[k], a, b, 6)
            eq = bool(np.array_equal(sts['T24'].T, sts['T2'].T))
            rows.append(dict(after=t + 1, N=sts['T24'].N, equal=eq,
                             missing_T24=count_missing(sts['T24']),
                             missing_T2=count_missing(sts['T2']),
                             minw_T24=min_weight(sts['T24']), minw_T2=min_weight(sts['T2'])))
            print(rows[-1], flush=True)
        R['whole_pair_reader'] = dict(sequence=reader, cuts=rows,
                                      price_T24=fr(prices['T24']), price_T2=fr(prices['T2']),
                                      steps_T24=steps['T24'], steps_T2=steps['T2'])
        del sts

    # arbitrary start: four doubles
    doubles = [(1, 2), (3, 4), (5, 6), (7, 8)]
    for k in ('A', 'C'):
        p, steps, stf = seq_price(seeds[k], doubles)
        info = dict(price=fr(p), steps=steps)
        if p:
            info['N'] = stf.N
            info['missing'] = count_missing(stf)
            info['minw'] = min_weight(stf)
            # product of four separate mixed even sixes?
            me, mo = mixed_tables(6)
            prod = me
            for _ in range(3):
                prod = (me[:, None] & prod[None, :]).reshape(-1)
            info['equals_four_mixed_even_sixes'] = bool(np.array_equal(stf.T, prod))
            lp = legal_pairs(stf)
            iss = {n: t for t, (_, issue) in enumerate(stf.history) for n in issue}
            info['offers'] = len(lp)
            info['cross_offers'] = sum(1 for i, j in lp if iss[stf.names[i]] != iss[stf.names[j]])
        R[f'four_doubles_{k}'] = info
    # all orders of the four doubles on A
    orders = {}
    for perm in itertools.permutations(doubles):
        p, steps, _ = seq_price(seeds['A'], list(perm))
        orders[str(perm)] = fr(p)
    R['four_doubles_A_all_orders'] = orders
    R['four_doubles_A_sum_over_orders'] = fr(sum((Fraction(v) for v in orders.values()), Fraction(0)))
    json.dump(R, open(out, 'w'), indent=1, default=str)
    print(json.dumps({k: v for k, v in R.items() if not k.startswith('record')}, indent=1, default=str)[:6000])
    for k in ('T24', 'T2'):
        r = R[f'record_{k}']
        print(k, 'record total', r['total'], 'cross', r['cross_values'], 'within', r['within_values'])


if __name__ == '__main__':
    main()
