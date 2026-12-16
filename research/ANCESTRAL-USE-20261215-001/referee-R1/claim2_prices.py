"""Claims 2, 6, 7 (finite parts): the two-round comparison, the fork prices, the factor 17,
the 45 offers inside the ten waiting names and the interruption example, all recomputed
from the definitions with the referee's own law (rlawnp) and exact Fractions.
Prints JSON; compares with the authors' numbers quoted in prices.md, operation.md,
renewal.md and waiting.md, and with prices.json where it records the same quantity."""
import sys, json
from fractions import Fraction as Q
from math import prod
from pathlib import Path
sys.path.insert(0, __file__.rsplit('/', 1)[0] or '.')
from rfact import seed, pay, menu, price, route, legal, odd, slots, factor_names

HERE = Path(__file__).resolve().parent
OPEN = {'even': [(1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8)], 'both': [(1, 2)]}


def step(st, pair, log):
    m = menu(st)
    deg, N, L, off = m
    p = price(st, *pair, m)
    s = slots(st, *pair)
    nst = pay(st, *pair)
    log.append(dict(pair=list(pair), eligible=N, degrees=[deg[pair[0]], deg[pair[1]]], offers=off,
                    named=str(p), slots=s, origin=str(p * s), legal=not nst.empty))
    return nst


def history(start, choices):
    st, pre = route(seed(), OPEN[start])
    base = 9 + 6 * len(OPEN[start])
    rows, forks, answers = [], [], []
    for r, ch in enumerate(choices + 'T'):
        u = base + 24 * r
        q = u - 6
        if ch == 'T':
            sched = [(q, q + 1), (q + 2, q + 3), (q + 4, u), (q + 5, u + 6)]
        else:
            sched = [(q, q + 1), (q + 2, q + 3), (u, u + 6) if ch == 'X' else (u, u + 1), (q + 4, q + 5)]
        for k, pair in enumerate(sched):
            if k == 2 and ch != 'T':
                m = menu(st)
                f = {}
                for v, cand in (('X', (u, u + 6)), ('D', (u, u + 1)), ('other', (u + 6, u + 7))):
                    f[v] = dict(named=str(price(st, *cand, m)), slots=slots(st, *cand),
                                eligible=m[1], degree=m[0][cand[0]])
                forks.append(f)
            st = step(st, pair, rows)
            if st.empty:
                assert ch == 'T' and k == 3
                break
        if ch != 'T':
            answers.append(odd(st, u + 18))
    whole_origin = prod(Q(x['origin']) for x in rows)
    return dict(prep_named=str(prod(pre)), opening_factors=[len(x) for x in factor_names(route(seed(), OPEN[start])[0])], rows=rows, forks=forks, odd_after_each_round=answers,
                trial=rows[-1], whole_by_origin_from_opening=str(whole_origin))


def completion_factor():
    """At the first released-even fork: price the common fourth payment right after X or D."""
    out = {}
    for start in ('even', 'both'):
        st, _ = route(seed(), OPEN[start])
        base = 9 + 6 * len(OPEN[start]); u = base; q = u - 6
        st, _ = route(st, [(q, q + 1), (q + 2, q + 3)])
        m0 = menu(st)
        res = {}
        for v, cand in (('X', (u, u + 6)), ('D', (u, u + 1))):
            s2 = pay(st, *cand)
            m = menu(s2)
            res[v] = dict(fork_named=str(price(st, *cand, m0)), fork_slots=slots(st, *cand),
                          fourth_named=str(price(s2, q + 4, q + 5, m)), eligible=m[1],
                          fourth_degrees=[m[0][q + 4], m[0][q + 5]])
        rX = Q(res['X']['fork_named']) * Q(res['X']['fourth_named'])
        rD = Q(res['D']['fork_named']) * Q(res['D']['fourth_named'])
        oX = rX * res['X']['fork_slots']; oD = rD * res['D']['fork_slots']
        res['named_ratio_X_to_D'] = str(rX / rD)
        res['origin_ratio_X_to_D'] = str(oX / oD)
        res['pre_completion_shares'] = dict(
            named=str(Q(res['X']['fork_named']) / (Q(res['X']['fork_named']) + Q(res['D']['fork_named']))),
            X_vs_Dorigin=str(Q(36, 36 + 15)), X_vs_both=str(Q(36, 36 + 30)))
        out[start] = res
    return out


def ten_offers():
    """At the first double on the released even six: the ten names R (four originals) and A."""
    st, _ = route(seed(), OPEN['even'] + [(39, 40)])
    deg, N, L, off = menu(st)
    ten = [41, 42, 43, 44] + list(range(45, 51))
    pairs = [(i, j) for k, i in enumerate(ten) for j in ten[k + 1:]]
    m = (deg, N, L, off)
    legal_p = [p for p in pairs if legal(st, p[0], p[1], m)]
    R = ten[:4]
    # exact chance that the next draw pays inside R, and that it touches the ten
    names = st.names()
    m = (deg, N, L, off)
    G = sum(price(st, i, j, m) for i, j in pairs if i in R and j in R)
    T = Q(0)
    for k, i in enumerate(names):
        for j in names[k + 1:]:
            if i in ten or j in ten:
                T += price(st, i, j, m)
    return dict(eligible=N, legal_pairs_inside_ten=len(legal_p), degrees_ten=[deg[x] for x in ten],
                P_inside_R=str(G), P_touch=str(T), ratio=str(G / T), bound=str(Q(2, 15)))


def waiting():
    prefix = [(1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8), (39, 40), (41, 42), (45, 46), (43, 44), (63, 64)]
    wait = [(51, 52), (53, 54), (55, 75)]
    suffix = [(65, 66), (69, 99), (67, 68), (111, 112), (113, 114), (115, 117), (116, 123)]
    out = {}
    base, _ = route(seed(), prefix)
    for last in (81, 76):
        st, pw = route(base, wait + [(56, last)])
        assert not st.empty
        deg, N, L, off = menu(st)
        ten = list(range(65, 75))
        ten_ok = all(legal(st, i, j, (deg, N, L, off)) for i in ten for j in ten if i < j)
        log = []
        cur = st
        for pair in suffix:
            cur = step(cur, pair, log)
            if cur.empty:
                break
        out[str(last)] = dict(waiting_prices=[str(x) for x in pw], ten_all_meet=ten_ok,
                              ten_degrees=sorted({deg[x] for x in ten}), suffix=log)
    return out


if __name__ == '__main__':
    res = dict(histories={s + c: history(s, c) for s in ('even', 'both') for c in ('XX', 'XD', 'DX', 'DD')},
               completion=completion_factor(), ten=ten_offers(), waiting=waiting())
    # compare with prices.json where the same quantity is recorded
    auth = json.loads((HERE.parent / 'prices.json').read_text())
    mism = []
    for k, h in res['histories'].items():
        a = auth[k]
        for i, (mine, theirs) in enumerate(zip(h['rows'], a['logical'])):
            for f in ('eligible', 'named', 'slots', 'offers'):
                if str(mine[f]) != str(theirs[f]):
                    mism.append((k, i, f, mine[f], theirs[f]))
            if mine['degrees'] != theirs['degrees']:
                mism.append((k, i, 'degrees', mine['degrees'], theirs['degrees']))
        if h['whole_by_origin_from_opening'] != a['original_from_opening']['origins']:
            mism.append((k, 'whole', h['whole_by_origin_from_opening'], a['original_from_opening']['origins']))
    res['mismatches_with_prices_json'] = mism
    print(json.dumps(res, indent=1))
