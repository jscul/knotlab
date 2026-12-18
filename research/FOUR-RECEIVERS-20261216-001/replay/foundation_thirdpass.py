"""Third pass (ticket F, entry B543): the numbers that are new in the revised
minimum.md, pairs.md and outside.json, recomputed with the independent
foundation_* modules (nothing imported from the authors' code). Exact
rationals for every probability.

Parts (each prints and is saved under its key):
  root     the third piece of the six-name three-pair seed, walked under the
           authors' reduction (living names of one birth exchanged, no merging
           of identical tables) and under mine (literal twins and identical
           tables); first locks by case; and, free of any reduction, the exact
           chance under the frozen draw restricted to the piece's own payments
           that the first lock within k private payments comes through each case
  private_q4, private_q6, private_q6_two  the Lemma 4 table under the authors' reduction
  nine     the eighteen-word seed walk under the authors' reduction
  six      first depth of an unpaid partnerless name, per class, both in the
           order of a depth-first walk and as the least depth
  classes  the three-pair seed against the 66 class seeds after each pair payment
  ten      the ten-name witness word
  three    the two tapes of Proposition C2 step 4: prices, rival equality
  twelve   every legal second payment after each first payment
Usage: foundation_thirdpass.py <out.json> [parts...]
"""
import sys, json, time, itertools
from fractions import Fraction
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from foundation_law import *
from foundation_law import _search
from foundation_sixname import analyse, start as six_start
from foundation_count import private_tables
from foundation_seeds6 import graph_classes, seed_words, PAIRS6
from foundation_subspaces import all_subspaces, from_mask, span


def group_reps(names, group, legal):
    """Representatives of legal pairs up to exchanging names of one group:
    returns {type: (a, b, count)}; count = number of legal pairs of that type."""
    reps = {}
    for a, b in legal:
        ga, gb = group[a], group[b]
        k = (min(ga, gb, key=str), max(ga, gb, key=str)) if ga != gb else (ga, ga)
        if k not in reps:
            reps[k] = [a, b, 0]
        reps[k][2] += 1
    return reps


# ------------------------------------------------------------------ root
def root_walk(q, max_living, weigh=True):
    g0, g1 = six_start(q)
    W = list(g0.history[0][1])
    out = dict(q=q, max_living=max_living, states=0, locked=0, criterion_agrees=0, unlocked=0,
               unlocked_with_joining_offer=0, first_locks={}, configurations={})
    prob = {}          # case -> exact chance of first lock through it, within the walk
    unlocked_mass = [Fraction(0)]

    def visit(a0, a1, group, P, parent_lost):
        inf = analyse(a0, a1, W, q)
        out['states'] += 1
        key = 'o=%d e1=%d' % (inf['o'], inf['e1'])
        out['configurations'][key] = out['configurations'].get(key, 0) + 1
        out['criterion_agrees'] += inf['criterion_ok']
        lost = inf['locked']
        out['locked'] += lost
        if lost and not parent_lost:
            out['first_locks'][key] = out['first_locks'].get(key, 0) + 1
            prob[key] = prob.get(key, Fraction(0)) + P
        if not lost:
            out['unlocked'] += 1
            out['unlocked_with_joining_offer'] += inf['every_two_flexible_joined']
        if a0.N + q - 2 > max_living:
            if not lost and not parent_lost:
                unlocked_mass[0] += P
            return
        if lost:
            # the first lock is what is counted; descendants still counted as states
            pass
        lp = legal_pairs(a0)
        pr, deg, e = pair_prices(a0, lp)
        legal = [(a0.names[i], a0.names[j]) for i, j in lp]
        price = {(a0.names[i], a0.names[j]): p for (i, j), p in pr.items()}
        reps = group_reps(a0.names, group, legal)
        for k, (a, b, cnt) in reps.items():
            n0, n1 = pay(a0, a, b, q), pay(a1, a, b, q)
            g = dict(group)
            for w in n0.history[-1][1]:
                g[w] = len(n0.history)
            visit(n0, n1, g, P * cnt * price[(a, b)], lost or parent_lost)

    visit(g0, g1, {w: 0 for w in W}, Fraction(1), False)
    out['first_lock_chance_within_walk'] = {k: fr(v) for k, v in prob.items()}
    out['chance_no_lock_within_walk'] = fr(unlocked_mass[0])
    return out


# ------------------------------------------------------------------ private (Lemma 4 table)
def private_walk(u, q, max_living):
    pc = popcount_table(u).astype(np.int64)
    s0 = State(list(range(1, u + 1)), pc % 2 == 0, [], u + 1)
    s1 = State(list(range(1, u + 1)), pc % 2 == 1, [], u + 1)
    out = dict(u=u, q=q, max_living=max_living, records=0, piece_states=0, both_signs=0,
               fact_a_fail=0, fact_b_fail=0, fact_c_fail=0, fact_c_pairs=0, least_weight_fail=0)

    def find(o, v):
        while o[v] != v:
            v = o[v]
        return v

    def visit(a0, a1, group, owner, s):
        out['records'] += 1
        N = a0.N
        roots = {find(owner, v) for v in range(1, u + 1)}
        if len(roots) == 1 and s > 0:
            out['piece_states'] += 1
            idx = np.arange(1 << N, dtype=np.int64)
            G = a0.T | a1.T
            sig = [bool(a0.T.any()), bool(a1.T.any())]
            out['fact_a_fail'] += sig[1] and not sig[0]
            ch = [bool(np.any(G & G[idx ^ (1 << i)])) for i in range(N)]
            if all(sig):
                out['both_signs'] += 1
                out['fact_b_fail'] += not any(ch)
            for i in range(N):
                for j in range(i + 1, N):
                    t = (1 << i) | (1 << j)
                    if np.any(a0.T & a0.T[idx ^ t]) or np.any(a1.T & a1.T[idx ^ t]):
                        out['fact_c_pairs'] += 1
                        if ch[i] != ch[j]:
                            out['fact_c_fail'] += 1
            pcn = popcount_table(N)
            for t, T in ((0, a0.T), (1, a1.T)):
                if T.any() and int(pcn[T].min()) != s + t:
                    out['least_weight_fail'] += 1
        if N + q - 2 > max_living:
            return
        legal = sorted(set((a0.names[i], a0.names[j]) for i, j in legal_pairs(a0)) |
                       set((a1.names[i], a1.names[j]) for i, j in legal_pairs(a1)))
        for k, (a, b, cnt) in group_reps(a0.names, group, legal).items():
            n0, n1 = pay(a0, a, b, q), pay(a1, a, b, q)
            if not (n0.T.any() or n1.T.any()):
                continue
            g = dict(group)
            for w in n0.history[-1][1]:
                g[w] = len(n0.history)
            o = dict(owner)
            ra, rb = find(o, a), find(o, b)
            o[ra] = rb
            for w in n0.history[-1][1]:
                o[w] = rb
            visit(n0, n1, g, o, s + 1)

    visit(s0, s1, {v: 0 for v in range(1, u + 1)}, {v: v for v in range(1, u + 1)}, 0)
    return out


# ------------------------------------------------------------------ nine
def nine_walk(max_living=14):
    A_, B_ = (1, 2, 3), (4, 5, 6)
    base = {(1 << (i - 1)) | (1 << (j - 1)) for i in A_ for j in B_}
    words = base | {63 ^ w for w in base}
    out = dict(missing=len(words), states=0, partnerless_unpaid=0, product_states=0, all_paid=0,
               structures={}, viable_counts={})
    for q in (4, 6):
        def visit(st, group):
            out['states'] += 1
            lp = legal_pairs(st)
            partners = {st.names[i] for p in lp for i in p}
            unpaid = [v for v in st.names if v <= 6]
            if any(v not in partners for v in unpaid):
                out['partnerless_unpaid'] += 1
            N = st.N
            mU = sum(1 << st.pos(v) for v in unpaid)
            mR = ((1 << N) - 1) ^ mU
            wds = np.nonzero(st.T)[0]
            if mU and mR:
                ok = len(wds) == len(np.unique(wds & mU)) * len(np.unique(wds & mR))
            else:
                ok = True
            out['product_states'] += bool(ok)
            if not unpaid:
                out['all_paid'] += 1
                pcs = private_tables(6, st.history, st.names)
                key = str(sorted(len(p['inputs']) for p in pcs))
                out['structures'][key] = out['structures'].get(key, 0) + 1
                avail = [[t for t in (0, 1) if p['G'][t].any()] for p in pcs]
                cnt = 0
                for combo in itertools.product(*avail):
                    if all(x in words for x in range(64)
                           if all(sum((x >> (i - 1)) & 1 for i in p['inputs']) % 2 == t for p, t in zip(pcs, combo))):
                        cnt += 1
                out['viable_counts'][str(cnt)] = out['viable_counts'].get(str(cnt), 0) + 1
            if N + q - 2 > max_living:
                return
            legal = [(st.names[i], st.names[j]) for i, j in lp]
            for k, (a, b, c) in group_reps(st.names, group, legal).items():
                n = pay(st, a, b, q)
                g = dict(group)
                for w in n.history[-1][1]:
                    g[w] = len(n.history)
                visit(n, g)
        visit(seed_state(6, lambda x: x in words), {v: ('o', v) for v in range(1, 7)})
    return out


# ------------------------------------------------------------------ six
def six_first_depths(max_payments=4, q=4):
    reps, sizes = graph_classes()
    rows = []
    for g in reps:
        H = seed_words(g)
        allowed = [x for x in range(64) if bin(x).count('1') % 2 == 0 and x not in H]
        in_class = len(span(allowed)) == len(allowed)
        dfs = dict(depth=None)
        least = [None]

        def lonely(st):
            lp = legal_pairs(st)
            partners = {st.names[i] for p in lp for i in p}
            return any(v not in partners for v in st.names if v <= 6), lp

        def visit(st, group, depth):
            if dfs['depth'] is not None:
                return
            bad, lp = lonely(st)
            if bad:
                dfs['depth'] = depth
                return
            if depth == max_payments:
                return
            legal = [(st.names[i], st.names[j]) for i, j in lp]
            for k, (a, b, c) in sorted(group_reps(st.names, group, legal).items(), key=lambda kv: (kv[1][0], kv[1][1])):
                n = pay(st, a, b, q)
                gg = dict(group)
                for w in n.history[-1][1]:
                    gg[w] = depth + 1
                visit(n, gg, depth + 1)
        st0 = seed_state(6, lambda x: x in H)
        visit(st0, {v: ('o', v) for v in range(1, 7)}, 0)
        # least depth, breadth first
        level = [(st0, {v: ('o', v) for v in range(1, 7)})]
        for depth in range(max_payments + 1):
            nxt = []
            for st, group in level:
                bad, lp = lonely(st)
                if bad:
                    least[0] = depth
                    break
                if depth < max_payments:
                    legal = [(st.names[i], st.names[j]) for i, j in lp]
                    for k, (a, b, c) in group_reps(st.names, group, legal).items():
                        n = pay(st, a, b, q)
                        gg = dict(group)
                        for w in n.history[-1][1]:
                            gg[w] = depth + 1
                        nxt.append((n, gg))
            if least[0] is not None:
                break
            level = nxt
        rows.append(dict(graph=g, in_class=in_class, dfs_depth=dfs['depth'], least_depth=least[0]))
    passing = [r for r in rows if r['dfs_depth'] is None]
    cnt = lambda key: {str(d): sum(1 for r in rows if r[key] == d) for d in sorted({r[key] for r in rows if r[key] is not None})}
    return dict(classes=len(rows), failing=len(rows) - len(passing), passing=len(passing),
                passing_in_class=sum(r['in_class'] for r in passing), class_seeds=sum(r['in_class'] for r in rows),
                dfs_depth_counts=cnt('dfs_depth'), least_depth_counts=cnt('least_depth'),
                passing_graphs=[r['graph'] for r in passing])


# ------------------------------------------------------------------ classes
def classes_compare():
    def p110(x):
        b = [(x >> i) & 1 for i in range(6)]
        return b[0] != b[1] and b[2] != b[3] and b[4] == b[5]
    base = seed_state(6, p110)
    targets = {pr: pay(base, *pr, 4) for pr in [(1, 2), (3, 4), (5, 6)]}
    compared = equal = 0
    for mask in all_subspaces(6):
        Ls = set(from_mask(mask))
        st = seed_state(6, lambda x: bin(x).count('1') % 2 == 0 and x not in Ls)
        for pr, T in targets.items():
            s2 = pay(st, *pr, 4)
            if not s2.T.any():
                continue
            compared += 1
            equal += bool(np.array_equal(s2.T, T.T))
    return dict(class_seeds=len(all_subspaces(6)), compared=compared, equal=equal)


# ------------------------------------------------------------------ ten
def ten_witness():
    pairs = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9)]
    pv = lambda x: tuple(((x >> a) ^ (x >> b)) & 1 for a, b in pairs)
    Lset = {x for x in range(1 << 10) if pv(x) in ((0, 0, 0, 0, 0), (0, 1, 1, 1, 1))}
    Kset = {x for x in range(1 << 10) if pv(x) == (0, 0, 0, 0, 0)}
    sL = seed_state(10, lambda x: bin(x).count('1') % 2 == 0 and x not in Lset)
    sK = seed_state(10, lambda x: bin(x).count('1') % 2 == 0 and x not in Kset)
    for a, b in [(1, 2), (11, 12), (13, 15)]:
        sL, sK = pay(sL, a, b, 4), pay(sK, a, b, 4)
    classes = [[3, 4], [5, 6, 7, 8, 9, 10], [14, 18, 21, 22], [16, 17], [19, 20]]
    cls = [[sL.pos(n) for n in c] for c in classes]
    covered = sorted(i for c in cls for i in c) == list(range(sL.N))
    pcN = popcount_table(sL.N)
    trans = [0]
    for c in cls:
        trans = [x | (1 << i) for x in trans for i in c]
    all_least = all(sL.T[x] and pcN[x] == 5 for x in trans)
    F = odd_per_class_words(tuple(tuple(c) for c in cls))
    extra = [int(x) for x in F if not sL.T[x]]
    w7 = [x for x in extra if pcN[x] == 7]
    return dict(missing=count_missing(sL), Kstar_table=count_missing(sK), classes_cover_all=covered,
                classes_even=all(len(c) % 2 == 0 for c in classes), one_per_class_all_least=all_least,
                odd_per_class_words=len(F), of_them_not_missing=len(extra), not_missing_weight_7=len(w7),
                least_weight=min_weight(sL), not_missing_in_Kstar_table=all(sK.T[x] for x in extra))


# ------------------------------------------------------------------ three
def three_tapes():
    def p110(x):
        b = [(x >> i) & 1 for i in range(6)]
        return b[0] != b[1] and b[2] != b[3] and b[4] == b[5]
    out = {}
    for tape in ([(15, 16), (17, 19)], [(15, 16), (17, 18), (19, 23)]):
        s = seed_state(6, p110)
        r = seed_state(6, lambda x: bin(x).count('1') in (2, 4))
        prices = []
        signs = []
        for a, b in [(1, 2), (3, 4), (5, 6)] + tape:
            prices.append(fr(price_of_pair(s, a, b)))
            s, r = pay(s, a, b, 4), pay(r, a, b, 4)
            p3 = [p for p in private_tables(6, s.history, s.names) if p['inputs'] == [5, 6]]
            if p3:
                signs.append([bool(p3[0]['G'][0].any()), bool(p3[0]['G'][1].any())])
        out[str(tape)] = dict(prices=prices, pair_three_signs_after_each_step=signs,
                              equal_to_nonconstant_even=bool(np.array_equal(s.T, r.T)))
    return out


def price_of_pair(st, a, b):
    pr, deg, e = pair_prices(st)
    i, j = sorted((st.pos(a), st.pos(b)))
    return pr.get((i, j), Fraction(0))


# ------------------------------------------------------------------ twelve
def twelve_seconds():
    H = {3, 6, 12, 24, 48, 33, 60, 57, 51, 39, 15, 30}
    st0 = seed_state(6, lambda x: x in H)
    rows = []
    for q in (4, 6):
        for a, b in itertools.combinations(range(1, 7), 2):
            st = pay(st0, a, b, q)
            unpaid = [v for v in st.names if v <= 6]
            lp = legal_pairs(st)
            ok = True
            for i, j in lp:
                s2 = pay(st, st.names[i], st.names[j], q)
                lp2 = legal_pairs(s2)
                partners = {s2.names[k] for p in lp2 for k in p}
                ok &= all(v not in partners for v in unpaid if v in s2.names)
            rows.append(dict(q=q, first=[a, b], second_payments=len(lp), still_partnerless=ok))
    return dict(all_still_partnerless=all(r['still_partnerless'] for r in rows),
                second_payment_counts=sorted({r['second_payments'] for r in rows}), rows=len(rows))


PARTS = dict(
    root=lambda: [root_walk(4, 16), root_walk(6, 22)],
    private_q4=lambda: [private_walk(u, q, ml) for u, q, ml in [(2, 4, 16), (3, 4, 15), (4, 4, 16)]],
    private_q6=lambda: [private_walk(u, q, ml) for u, q, ml in [(3, 6, 15), (4, 6, 16)]],
    private_q6_two=lambda: [private_walk(2, 6, 22)],
    nine=nine_walk, six=six_first_depths, classes=classes_compare, ten=ten_witness,
    three=three_tapes, twelve=twelve_seconds)

if __name__ == '__main__':
    out = sys.argv[1]
    parts = sys.argv[2:] or list(PARTS)
    try:
        R = json.load(open(out))
    except Exception:
        R = {}
    for p in parts:
        t = time.time()
        R[p] = PARTS[p]()
        R[p + '_seconds'] = round(time.time() - t, 1)
        print(p, json.dumps(R[p], default=str)[:1500], R[p + '_seconds'], flush=True)
        json.dump(R, open(out, 'w'), indent=1, default=str)
