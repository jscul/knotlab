"""Claims 5 (paid test), 6 and 7 and the stated small controls, recomputed from the
definitions with exact rational arithmetic. Each part prints one JSON line.

  tape      the paid test for a common pair product, on every pair of whole openings with
            six names (and eight names where the size allows), constant and changing sizes
  nested    weight four versus weights two, four and six on eight names
  unbal     the unbalanced eight-name comparison of controls.md
  quartet   the common balanced quartet control of controls.md / review
  diffh     referee example: different h, positive overlap under a convergent schedule
  sameh     referee example: equal h, no common pair product, positive overlap under a
            convergent schedule
  isolated  the twelve-name supplied control with an inactive eight-name factor
  arith     the 120-name arithmetic and the varying-size pricing of the review
Usage: python limits.py PART [PART ...]   (no argument: all but 'varying')
"""
import sys, json, itertools, math
from fractions import Fraction as Fr
import numpy as np
import law
from futures import Record, whole_openings, orbit, key, common_Q, permute


def emit(name, obj):
    print(json.dumps(dict(part=name, **obj), default=str), flush=True)
    RESULTS[name] = obj


RESULTS = {}


# ---------------------------------------------------------------- paid test (claim 5)
def tape_population(N, h, Qw, schedule):
    sizes = list(schedule)
    first = sizes[:N // 2]
    pop = N + sum(q - 2 for q in first)
    j = N // 2
    opp = set(map(tuple, Qw['opposite']))
    for i, pair in enumerate(Qw['matching']):
        if tuple(pair) in opp:
            continue
        w = first[i]
        for _ in range(w - 2):
            pop += sizes[j] - 2
            j += 1
    return pop


def run_tape(S, R, N, h, Qw, schedule):
    """Apply the stated tape: pay every matched pair, then for each designated equal pair
    of issue size w, pay two of its issue names, then each further issue name (up to w-1
    of them) with one slot of the immediately preceding issue."""
    rec = Record(S, N, h, {0: R})
    sizes = iter(schedule)
    issue_of_pair = {}
    legal_all = True
    for (a, b) in Qw['matching']:
        q = next(sizes)
        pa, pb = rec.pos.index(a), rec.pos.index(b)
        before = rec.next_id
        rec.pay(pa, pb, q)
        issue_of_pair[(a, b)] = list(range(before, before + q))
        if not rec.T.any():
            legal_all = False
    opp = set(map(tuple, Qw['opposite']))
    for pair in Qw['matching']:
        if tuple(pair) in opp:
            continue
        Y = issue_of_pair[tuple(pair)]
        w = len(Y)
        q = next(sizes)
        before = rec.next_id
        rec.pay(rec.pos.index(Y[0]), rec.pos.index(Y[1]), q)
        prev = list(range(before, before + q))
        if not rec.T.any():
            legal_all = False
        for i in range(2, w - 1):
            q = next(sizes)
            before = rec.next_id
            rec.pay(rec.pos.index(Y[i]), rec.pos.index(prev[0]), q)
            prev = list(range(before, before + q))
            if not rec.T.any():
                legal_all = False
    return rec, legal_all


def part_tape(Nlist=(6, 8), schedules=None):
    out = dict(cases=0, fail=0, details=[])
    for N in Nlist:
        reps = whole_openings(N)
        byh = {}
        for r in reps:
            byh.setdefault(r['h'], []).append(r)
        for h, rs in sorted(byh.items()):
            length_eq = N // 2 - h
            if N == 8 and length_eq > 1:
                continue      # tables would exceed 2**22 entries; not run
            tables = {}
            for r in rs:
                for U in orbit(r['T'], N):
                    tables.setdefault(key(U), U)
            tl = list(tables.values())
            for r in rs:
                S = r['T']
                for j, R in enumerate(tl):
                    Qw = common_Q(S, R, N, h)
                    if Qw is None:
                        continue
                    for sched_name, sched in (schedules or {'4': [4] * 40, '6': [6] * 40,
                                                             '4,6,4,..': [4, 6] * 20}).items():
                        if tape_population(N, h, Qw, sched) > 22:
                            out['not_run_too_large'] = out.get('not_run_too_large', 0) + 1
                            kk = f'N{N} h{h} sizes {sched_name}'
                            out.setdefault('not_run_by', {}).setdefault(kk, 0)
                            out['not_run_by'][kk] += 1
                            continue
                        rec, legal_all = run_tape(S, R, N, h, Qw, sched)
                        ok = legal_all and rec.T.any() and 0 in rec.R and bool((rec.R[0] == rec.T).all()) \
                            and rec.d() == h
                        out['cases'] += 1
                        kk = f'N{N} h{h} sizes {sched_name}'
                        out.setdefault('by', {}).setdefault(kk, 0)
                        out['by'][kk] += 1
                        if not ok:
                            out['fail'] += 1
                            out['details'].append(dict(N=N, h=h, origin=str(r['origin']), rival=j,
                                                       sched=sched_name, legal=legal_all, d=rec.d(),
                                                       rival_alive=0 in rec.R))
    # converse: a word in S and not in R lies in a pair product Q of S whose tape R refuses
    conv = dict(cases=0, fail=0)
    for N in (6,):
        reps = whole_openings(N)
        byh = {}
        for r in reps:
            byh.setdefault(r['h'], []).append(r)
        for h, rs in byh.items():
            tables = {}
            for r in rs:
                for U in orbit(r['T'], N):
                    tables.setdefault(key(U), U)
            tl = list(tables.values())
            for r in rs:
                S = r['T']
                for R in tl:
                    diff = S & ~R
                    if not diff.any():
                        continue
                    x = int(np.nonzero(diff)[0][0])
                    Qw = pair_product_through(S, N, h, x)
                    conv['cases'] += 1
                    if Qw is None:
                        conv['fail'] += 1
                        continue
                    if tape_population(N, h, Qw, [4] * 40) > 22:
                        conv['not_run_too_large'] = conv.get('not_run_too_large', 0) + 1
                        continue
                    rec, legal_all = run_tape(S, R, N, h, Qw, [4] * 40)
                    if not (legal_all and rec.T.any() and 0 not in rec.R):
                        conv['fail'] += 1
    out['converse'] = conv
    emit('tape', out)


def pair_product_through(S, N, h, x):
    idx = np.arange(1 << N)

    def matchings(rest):
        if not rest:
            yield []
            return
        a = rest[0]
        for i in range(1, len(rest)):
            for m in matchings(rest[1:i] + rest[i + 1:]):
                yield [(a, rest[i])] + m
    for M in matchings(list(range(N))):
        opp = [j for j, (a, b) in enumerate(M) if ((x >> a) ^ (x >> b)) & 1]
        if len(opp) != h:
            continue
        Q = np.ones(1 << N, dtype=bool)
        for j, (a, b) in enumerate(M):
            diff = ((idx >> a) ^ (idx >> b)) & 1
            Q &= (diff == 1) if j in opp else (diff == 0)
        if not (Q & ~S).any():
            return dict(matching=M, opposite=[M[j] for j in opp])
    return None


# ---------------------------------------------------------------- nested (claim 6)
def part_nested(depth=3):
    A = law.seed(8, 4)
    B = law.seed(8, 2)
    contained = bool((A & ~B).sum() == 0)
    # every record on A up to depth (sizes 4) is legal on B; records explored on A only
    from exhaust12 import class_pairs
    stack = [(A, B, 8, ['s'] * 8, 0)]
    recs = 0
    bad = 0
    while stack:
        TA, TB, n, cls, r = stack.pop()
        recs += 1
        if (TA & ~TB).any() or not TB.any():
            bad += 1
        if r >= depth:
            continue
        offA = set(law.offers(TA, n))
        for a, b in class_pairs(cls):
            if (min(a, b), max(a, b)) in offA:
                A2, n2 = law.pay(TA, n, a, b, 4)
                B2, _ = law.pay(TB, n, a, b, 4)
                stack.append((A2, B2, n2, [c for i, c in enumerate(cls) if i not in (a, b)] + [('i', r + 1)] * 4, r + 1))
    emit('nested', dict(contained=contained, records=recs, records_refused_by_looser=bad,
                        h_strict=law.min_weight(A, 8), h_loose=law.min_weight(B, 8),
                        note='class-symmetric records of the stricter seed; containment checked at each'))


# ---------------------------------------------------------------- unbalanced (controls.md)
def part_unbal():
    res = {}
    for name, (H, n) in dict(weight4=(law.seed(8, 4), 8),
                             lower=(law.pay(law.seed(6, 1), 6, 0, 1, 4))).items():
        prices = []
        h = law.min_weight(H, n)
        for j in range(3):
            a, b = 0, 4 - j        # A_{j+1} and B_{j+1} after the earlier removals
            off = law.offers(H, n)
            prices.append(law.pair_prob(off, n, a, b))
            H2, n2 = law.pay(H, n, a, b, 4)
            if not H2.any():
                prices.append('refused at this step')
                break
            H, n = H2, n2
        res[name] = dict(h=h, prices=[str(p) for p in prices])
    p = [Fr(x) for x in res['weight4']['prices'][:3]]
    res['weight4']['product'] = str(p[0] * p[1] * p[2])
    emit('unbal', res)


# ---------------------------------------------------------------- inside-service helpers
def inside_service(S, R, n, inside, depth, label):
    """S and R on the same n positions, positions in `inside` forming a common factor.
    Follow every record serviced only inside (and its descendants) to `depth` with sizes 4;
    at each, compare exact prices of the inside pair on both sides, check that no pair
    across inside/outside is legal on either side, that every name is eligible on both,
    and compute the exact chance that the next draw stays inside on each side."""
    from exhaust12 import class_pairs
    stack = [(S, R, n, list(range(n)), set(inside), 0)]
    out = dict(records=0, price_mismatch=0, cross_legal=0, not_eligible=0, inside_chance_mismatch=0,
               tables_equal=0, inside_chances=set())
    while stack:
        TS, TR, n, ids, ins, r = stack.pop()
        out['records'] += 1
        if (TS == TR).all():
            out['tables_equal'] += 1
        offS, offR = law.offers(TS, n), law.offers(TR, n)
        inpos = [i for i in range(n) if ids[i] in ins]
        for T, off in ((TS, offS), (TR, offR)):
            d = law.partner_counts(off, n)
            if not all(d):
                out['not_eligible'] += 1
            for a, b in off:
                if (a in inpos) != (b in inpos):
                    out['cross_legal'] += 1
        e_S = sum(1 for x in law.partner_counts(offS, n) if x)
        e_R = sum(1 for x in law.partner_counts(offR, n) if x)
        stayS = Fr(len(inpos), e_S)
        stayR = Fr(len(inpos), e_R)
        if stayS != stayR:
            out['inside_chance_mismatch'] += 1
        out['inside_chances'].add(str(stayS))
        if r >= depth:
            continue
        inoff = [(a, b) for a, b in offS if a in inpos and b in inpos]
        for a, b in inoff:
            if law.pair_prob(offS, n, a, b) != law.pair_prob(offR, n, a, b):
                out['price_mismatch'] += 1
        # class symmetry inside: fresh names of one issue
        seen = set()
        for a, b in inoff:
            S2, n2 = law.pay(TS, n, a, b, 4)
            R2, _ = law.pay(TR, n, a, b, 4)
            k = (key(S2), key(R2))
            if k in seen:
                continue
            seen.add(k)
            newids = list(range(max(ids) + 1, max(ids) + 5))
            ids2 = [x for i, x in enumerate(ids) if i not in (a, b)] + newids
            stack.append((S2, R2, n2, ids2, ins | set(newids), r + 1))
    out['inside_chances'] = sorted(out['inside_chances'])
    out['label'] = label
    return out


def convergent_product(b, N0, terms=60):
    """Lower bound on prod_j (1 - b/N_j) for q_j = 2**(j+3): exact over `terms` factors,
    tail bounded by exp(-sum b/N_j / (1 - b/N_terms)) (log(1-x) >= -x/(1-x))."""
    N = N0
    prod = Fr(1)
    Ns = []
    for j in range(terms):
        Ns.append(N)
        prod *= Fr(N - b, N)
        N += 2 ** (j + 3) - 2
    # tail: N_j >= 2**(j+2) for j >= terms, so sum_{j>=terms} b/N_j <= b * 2**-(terms+1)
    x = b / N
    tail_sum = b * 2.0 ** (-(terms + 1))
    tail_factor = math.exp(-tail_sum / (1 - x))
    return float(prod) * tail_factor, float(prod), Ns[:6]


# ---------------------------------------------------------------- quartet control
def part_quartet():
    T0 = law.seed(4, 2)
    off0 = law.offers(T0, 4)
    p0 = law.pair_prob(off0, 4, 0, 1)
    T1, n1 = law.pay(T0, 4, 0, 1, 4)      # positions: old 3,4 at 0,1; fresh 5..8 at 2..5
    off1 = law.offers(T1, n1)
    pS, pR = law.pair_prob(off1, n1, 0, 1), law.pair_prob(off1, n1, 2, 3)
    S, n = law.pay(T1, n1, 0, 1, 4)        # S positions: 5,6,7,8 | 9..12
    R, _ = law.pay(T1, n1, 2, 3, 4)        # R positions: 3,4,7,8 | 9..12
    # matching: S's 5,6 -> R's 3,4, 7,8 fixed, 9..12 fixed  => position identity
    hS, hR = law.min_weight(S, n), law.min_weight(R, n)
    sizes = (int(S.sum()), int(R.sum()))
    offers = (len(law.offers(S, n)), len(law.offers(R, n)))
    pair57 = (law.legal(S, n, 0, 2), law.legal(R, n, 0, 2))
    cq = common_Q(S, R, n, hS)
    ins = inside_service(S, R, n, inside=[4, 5, 6, 7], depth=2, label='common quartet')
    # d along inside records: the four exterior singletons stay flexible
    rec = Record(S, n, hS, {0: R})
    rec.pay(4, 5, 4)
    rec.pay(rec.pos.index(6), rec.pos.index(7), 4)
    emit('quartet', dict(first_price=str(p0), second_prices=[str(pS), str(pR)],
                         preparations=[str(p0 * pS), str(p0 * pR)], h=[hS, hR], words=sizes,
                         offers=offers, pair_5_7_legal=pair57, common_Q=cq is not None,
                         inside=ins, d_after_two_inside=rec.d(), equal_after=bool((rec.R[0] == rec.T).all()),
                         stay_forever_lower_bound_q2j=convergent_product(4, 8)[0]))


# ---------------------------------------------------------------- referee examples
def part_diffh():
    # S: seed(4,2), pay (0,1) issuing six -> EB2 x ME6; pay the EB2 pair issuing four
    T, n = law.pay(law.seed(4, 2), 4, 0, 1, 6)
    S, n = law.pay(T, n, 0, 1, 4)          # ME6 on 0..5, ME4 on 6..9
    # R: seed(8,4), pay (0,1) issuing four -> EB6 on 0..5, ME4 on 6..9
    R, nR = law.pay(law.seed(8, 4), 8, 0, 1, 4)
    assert n == nR == 10
    idx = np.arange(1 << 10)
    pc = law.popcount(10).astype(int)
    lo = idx & 63
    hi = idx >> 6
    pclo, pchi = pc[lo], pc[hi]
    ME6 = (pclo % 2 == 0) & (lo != 0) & (lo != 63)
    EB6 = pclo == 3
    ME4 = (pchi % 2 == 0) & (hi != 0) & (hi != 15)
    shape = dict(S_is_ME6xME4=bool((S == (ME6 & ME4)).all()), R_is_EB6xME4=bool((R == (EB6 & ME4)).all()))
    hS, hR = law.min_weight(S, 10), law.min_weight(R, 10)
    erasure = (law.one_letter_erasure(S, 10), law.one_letter_erasure(R, 10))
    ins = inside_service(S, R, 10, inside=[6, 7, 8, 9], depth=3, label='diff h')
    lb = convergent_product(6, 10)
    emit('diffh', dict(shape=shape, h=[hS, hR], erasure=erasure, inside=ins,
                       stay_inside_forever_lower_bound=lb[0], first_factors_N=lb[2]))


def part_sameh():
    # X = EB2(0,1) x EB4(2..5); Y = X relabelled by the swap 1<->2; common ME4 on 6..9.
    T, n = law.pay(law.seed(4, 2), 4, 0, 1, 4)       # EB2(0,1) x EB4(2..5)
    T, n = law.pay(T, n, 2, 3, 4)                    # EB2(0,1) x EB2(2,3) x EB4(4..7)
    # pay the pair (2,3) so that EB2(0,1) x EB4(2..5) x ME4(6..9)
    S, n = law.pay(T, n, 2, 3, 4)
    assert n == 10
    perm = list(range(10)); perm[1], perm[2] = 2, 1
    R = permute(S, 10, perm)
    hS, hR = law.min_weight(S, 10), law.min_weight(R, 10)
    cq = common_Q(S, R, 10, hS)
    ins = inside_service(S, R, 10, inside=[6, 7, 8, 9], depth=3, label='same h no common Q')
    lb = convergent_product(6, 10)
    emit('sameh', dict(h=[hS, hR], common_Q=cq, words=[int(S.sum()), int(R.sum()), int((S & R).sum())],
                       inside=ins, stay_inside_forever_lower_bound=lb[0]))


# ---------------------------------------------------------------- isolated control
def part_isolated():
    n = 12
    idx = np.arange(1 << n)
    act = idx & 15
    rest = idx >> 4
    pc = law.popcount(n).astype(int)
    odd4 = (pc[act] % 2) == 1
    Z1 = (rest == 0) | (rest == 255)
    # rest bits are names 4..11; 00001111 on names 4..11 as written left to right
    w1 = sum(1 << (4 + i) for i in range(4, 8)) >> 4     # names 8..11 ones
    w2 = sum(1 << (4 + i) for i in range(0, 4)) >> 4     # names 4..7 ones
    Z2 = Z1 | (rest == w1) | (rest == w2)
    A, B = odd4 & Z1, odd4 & Z2
    res = {}
    for name, T in (('first', A), ('second', B)):
        off = law.offers(T, n)
        d = law.partner_counts(off, n)
        res[name] = dict(missing=int(T.sum()), K1=bool(T.any()), K3=bool((~T).any()),
                         K2_full_one_letter_erasures=law.one_letter_erasure(T, n),
                         h=law.min_weight(T, n), eligible=[i for i in range(n) if d[i]],
                         offers=len(off))
    pcA = pc
    minA = set(np.nonzero(A & (pcA == 1))[0].tolist())
    minB = set(np.nonzero(B & (pcA == 1))[0].tolist())
    res['same_minimum_words'] = minA == minB
    res['minimum_words'] = len(minA)
    # identical prices for every pair, as the inactive factor offers nothing
    offA, offB = law.offers(A, n), law.offers(B, n)
    res['same_offers_and_prices'] = offA == offB and all(
        law.pair_prob(offA, n, a, b) == law.pair_prob(offB, n, a, b) for a, b in offA)
    emit('isolated', res)


# ---------------------------------------------------------------- arithmetic
def part_arith():
    N0 = 8 + 28 * 4
    h = 2 + 28
    b = N0 - 6
    lb = convergent_product(b, N0)
    emit('arith', dict(N0=N0, h=h, exterior=b, local=N0 - 26, N0_gt_b=N0 > b,
                       stay_inside_forever_lower_bound=lb[0], first_factors=lb[2],
                       N_over_2_minus_h=N0 // 2 - h,
                       population_example=dict(one_issue_of_six=4 + 4, two_issues_of_four=4 + 2 + 2,
                                               h=[1 + 1, 1 + 2])))


def part_varying():
    """Review: m=6, k=2, pay (1,2),(3,4),(5,6),(11,12),(13,25),(14,29),(15,35) issuing
    4,6,8,4,6,4,8; names numbered from 1 in order of birth."""
    plan = [((1, 2), 4), ((3, 4), 6), ((5, 6), 8), ((11, 12), 4), ((13, 25), 6), ((14, 29), 4), ((15, 35), 8)]
    out = {}
    for k in (2, 3):
        T = law.seed(6, k)
        n = 6
        ids = [1, 2, 3, 4, 5, 6]
        nxt = 7
        charges = []
        for step, ((u, v), q) in enumerate(plan):
            a, b = ids.index(u), ids.index(v)
            if step < len(plan) - 1 or True:
                off = law.offers(T, n)
                d = law.partner_counts(off, n)
                charges.append(dict(N=n, pairs_legal=len(off), all_pairs=n * (n - 1) // 2,
                                    charge=str(law.pair_prob(off, n, a, b))))
            if step == len(plan) - 1:
                E0, E1 = law.pair_parts(T, n, a, b)
                charges[-1]['last_legal'] = bool(E0.any() or E1.any())
                break
            T, n = law.pay(T, n, a, b, q)
            if not T.any():
                charges.append('refused')
                break
            ids = [x for x in ids if x not in (u, v)] + list(range(nxt, nxt + q))
            nxt += q
        prod = Fr(1)
        for c in charges:
            if isinstance(c, dict):
                prod *= Fr(c['charge'])
        out[str(k)] = dict(charges=charges, product=str(prod))
    # the lock: private run of the piece {3,4} from both signs
    names = [3, 4]
    hist = [((3, 4), 6, list(range(11, 17))), ((11, 12), 4, list(range(25, 29))),
            ((13, 25), 6, list(range(29, 35))), ((14, 29), 4, list(range(35, 39))),
            ((15, 35), 8, list(range(39, 47)))]
    signs = []
    for t in (0, 1):
        P = law.parity_class(2, t)
        nm = list(names)
        for (u, v), q, new in hist:
            P, _ = law.pay(P, len(nm), nm.index(u), nm.index(v), q)
            nm = [x for x in nm if x not in (u, v)] + new
        signs.append(bool(P.any()))
    out['piece_3_4_private_signs_available'] = signs
    emit('varying', out)


PARTS = dict(tape=part_tape, nested=part_nested, unbal=part_unbal, quartet=part_quartet, diffh=part_diffh,
             sameh=part_sameh, isolated=part_isolated, arith=part_arith, varying=part_varying)

if __name__ == '__main__':
    names = sys.argv[1:] or [p for p in PARTS if p != 'varying']
    for p in names:
        PARTS[p]()
    tag = '_'.join(names)
    json.dump(RESULTS, open(f'limits_{tag}.json', 'w'), indent=1, default=str)
