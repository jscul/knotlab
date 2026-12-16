"""Claims 3 and 4: the converse (exact ancestors and the cost m-2), the bound m+2 for one fresh
name, the m=2 case, full turnover for m>=4, the symmetry sentence and the six-name
counterexample, by enumeration of small binary rules.  Own code from the definitions.

Model.  A relation is given by its missing set H (words as bit tuples over the living
names).  A rule is an allowed set on (x1, x2, y1..yq).  Paying the names at positions i, j
(i to input slot 1, j to slot 2) gives the missing set {(s, y): every x with (x, y) allowed
has (s with x at i, j) missing}.  Legal when that set is nonempty and at least three names
live afterwards.  Fresh names inherit the union of the payers' ancestor sets.
Full one-letter erasures (K2): no two missing words differ at exactly one place.
"""
import sys, json, time, random
from itertools import product, combinations


def k2(H):
    for w in H:
        for k in range(len(w)):
            v = list(w); v[k] ^= 1
            if tuple(v) in H:
                return False
    return True


def sections(rule, q):
    """B_y: allowed input pairs at each fresh word y."""
    B = {}
    for y in product((0, 1), repeat=q):
        B[y] = frozenset(x for x in product((0, 1), repeat=2) if x + y in rule)
    return B


C0 = frozenset({(0, 0), (1, 1)})
C1 = frozenset({(0, 1), (1, 0)})


def cond2(B, q):
    for y in B:
        for i in range(q):
            z = list(y); z[i] ^= 1; z = tuple(z)
            if B[y] in (C0, C1) and B[z] in (C0, C1):
                return True
    return False


def pay(H, n, i, j, B, q):
    rest = [k for k in range(n) if k not in (i, j)]
    out = set()
    for s in product((0, 1), repeat=n - 2):
        base = [0] * n
        for k, v in zip(rest, s):
            base[k] = v
        for y, sec in B.items():
            ok = True
            for x in sec:
                base[i], base[j] = x
                if tuple(base) not in H:
                    ok = False
                    break
            if ok:
                out.add(s + y)
    return frozenset(out)


def cond1(H, n, M):
    """Some setting of the names outside M has an entire parity class on M missing."""
    M = list(M)
    rest = [k for k in range(n) if k not in M]
    for e in product((0, 1), repeat=len(rest)):
        for h in (0, 1):
            good = True
            for xm in product((0, 1), repeat=len(M)):
                if sum(xm) % 2 != h:
                    continue
                w = [0] * n
                for k, v in zip(rest, e):
                    w[k] = v
                for k, v in zip(M, xm):
                    w[k] = v
                if tuple(w) not in H:
                    good = False
                    break
            if good:
                return True
    return False


def min_cost(H0, n0, M, B, q, maxprep, want_turnover=False):
    """Least number of preparatory payments before a legal payment whose payers' ancestor
    union is exactly M (positions at the start).  Breadth first, censored at maxprep.
    Returns (cost or None, turnover_possible_at_min)."""
    M = frozenset(M)
    start = (H0, tuple(frozenset([k]) for k in range(n0)))
    level = {start}
    seen = {start}
    for depth in range(maxprep + 1):
        found = False
        turnover = False
        nxt = set()
        for H, anc in level:
            n = len(anc)
            if n - 2 + q < 3:
                continue
            for i, j in combinations(range(n), 2):
                newH = None
                if anc[i] | anc[j] == M:
                    newH = pay(H, n, i, j, B, q)
                    if newH:
                        found = True
                        if len(anc[i]) > 1 and len(anc[j]) > 1:
                            turnover = True  # both final payers are fresh: every mark spent
                if depth < maxprep:
                    if newH is None:
                        newH = pay(H, n, i, j, B, q)
                    if newH:
                        rest = [k for k in range(n) if k not in (i, j)]
                        a = anc[i] | anc[j]
                        st = (newH, tuple(anc[k] for k in rest) + (a,) * q)
                        if st not in seen:
                            seen.add(st)
                            nxt.add(st)
        if found:
            return depth, turnover
        level = nxt
        if not level:
            return None, False
    return None, False


def all_rules(q):
    """Every rule on 2 + q letters with full one-letter erasures and a nonempty missing set."""
    words = list(product((0, 1), repeat=2 + q))
    rules = []
    for mask in range(1, 1 << len(words)):
        miss = [w for k, w in enumerate(words) if mask >> k & 1]
        Ms = set(miss)
        if not k2(Ms):
            continue
        rules.append(frozenset(w for w in words if w not in Ms))
    return rules


def class_start(n, M, h, e, extra=()):
    """Prepared start: the entire parity class h on M at the setting e of the others,
    plus optional extra missing words."""
    rest = [k for k in range(n) if k not in M]
    H = set()
    for xm in product((0, 1), repeat=len(M)):
        if sum(xm) % 2 != h:
            continue
        w = [0] * n
        for k, v in zip(rest, e):
            w[k] = v
        for k, v in zip(M, xm):
            w[k] = v
        H.add(tuple(w))
    H |= set(extra)
    return frozenset(H)


def test_cost(q, rules, starts, maxextra, report):
    """For each rule and prepared start: predicted cost m-2 (or 0 for m=2 when directly
    payable) when the conditions hold, no route (censored) otherwise."""
    for R in rules:
        B = sections(R, q)
        c2 = cond2(B, q)
        for (H, n, M) in starts:
            m = len(M)
            assert k2(H)
            c1 = cond1(H, n, M)
            c3 = (n >= m + 2) if q == 1 else True
            if m == 2:
                direct = bool(pay(H, n, M[0], M[1], B, q)) and n - 2 + q >= 3
                pred = 0 if direct else None
            else:
                pred = (m - 2) if (c1 and c2 and c3) else None
            cost, turn = min_cost(H, n, M, B, q, (m - 2) + maxextra if pred is None else m - 2)
            key = 'agree' if cost == pred else 'DISAGREE'
            report[key] = report.get(key, 0) + 1
            bk = 'm%d c1=%d c2=%d c3=%d pred=%s cost=%s' % (m, c1, c2, c3, pred, cost)
            report.setdefault('breakdown', {})
            report['breakdown'][bk] = report['breakdown'].get(bk, 0) + 1
            if pred is not None and m >= 4:
                report['turnover_at_min'] = report.get('turnover_at_min', 0) + (1 if turn else 0)
                report['m4_cases'] = report.get('m4_cases', 0) + 1
            if cost != pred and len(report.setdefault('examples', [])) < 5:
                report['examples'].append(dict(q=q, rule_missing=sorted(set(product((0, 1), repeat=2 + q)) - R),
                                               n=n, M=M, H=sorted(H), c1=c1, c2=c2, c3=c3, pred=pred, cost=cost))


def symmetric_rules(qmax):
    """Fully symmetric rules: missing weight sets F with no two consecutive weights."""
    res = []
    for q in range(1, qmax + 1):
        L = q + 2
        for mask in range(1, 1 << (L + 1)):
            F = [w for w in range(L + 1) if mask >> w & 1]
            if any(w + 1 in F for w in F):
                continue
            rule = frozenset(x for x in product((0, 1), repeat=L) if sum(x) not in F)
            B = sections(rule, q)
            H = frozenset(x for x in product((0, 1), repeat=L) if sum(x) in F)
            n = L
            can_pay = (n - 2 + q >= 3) and any(pay(H, n, 0, 1, B, q) for _ in [0])
            res.append(dict(q=q, F=F, seed_can_pay=bool(can_pay), cond2=cond2(B, q),
                            classes=sorted({('C0' if B[y] == C0 else 'C1') for y in B if B[y] in (C0, C1)})))
    return res


def six_name():
    """The homogeneous counterexample: allowed iff parity(y)=1 or parity(x)=y1, q=4."""
    q = 4
    words = list(product((0, 1), repeat=6))
    R = frozenset(w for w in words if sum(w[2:]) % 2 == 1 or (w[0] + w[1]) % 2 == w[2])
    H = frozenset(w for w in words if w not in R)
    B = sections(R, q)
    out = {}
    out['rule_k2'] = k2(H)
    out['seed_K1_K2_K3'] = bool(H) and k2(H) and bool(R)
    out['classes_occurring'] = sorted({('C0' if B[y] == C0 else 'C1') for y in B if B[y] in (C0, C1)})
    out['cond2_neighbouring_classes'] = cond2(B, q)
    # triple y2,y3,y4 = positions 3,4,5 at (x1,x2,y1) = (0,1,0)
    sec = {w[3:] for w in H if w[:3] == (0, 1, 0)}
    out['triple_section_is_even_class'] = sec == {t for t in product((0, 1), repeat=3) if sum(t) % 2 == 0}
    out['triple_pairs_can_pay'] = {str(p): bool(pay(H, 6, p[0], p[1], B, q)) for p in combinations((3, 4, 5), 2)}
    # censored search for a payment with exactly the ancestors {3,4,5}
    cost, _ = min_cost(H, 6, (3, 4, 5), B, q, 3)
    out['exact_triple_route_within_3_preparatory'] = cost
    # indefinite supply: repeatedly pay slots two and three of the newest issue
    n, cur = 6, H
    lens = []
    pos = (3, 4)  # first payment: y2, y3
    for step in range(5):
        cur2 = pay(cur, n, pos[0], pos[1], B, q)
        if not cur2:
            lens.append(0)
            break
        cur = cur2
        n = n - 2 + q
        assert k2(cur)
        lens.append(len(cur))
        pos = (n - q + 1, n - q + 2)  # slots two and three of the newest issue
    out['chain_missing_counts'] = lens
    # the authors' displayed equations after spending y2,y3
    after = pay(H, 6, 3, 4, B, q)
    # positions: x1,x2,y1,y4, v1..v4
    eq = {w for w in product((0, 1), repeat=8)
          if (w[0] + w[1]) % 2 == 1 + w[2] - 2 * ((1 + w[2]) // 2) and sum(w[4:]) % 2 == 0 and w[4] == (w[2] + w[3]) % 2}
    eq = {w for w in product((0, 1), repeat=8)
          if (w[0] + w[1]) % 2 == (1 + w[2]) % 2 and sum(w[4:]) % 2 == 0 and w[4] == (w[2] + w[3]) % 2}
    out['after_first_matches_display'] = set(after) == eq
    out['counts_16_32_64'] = [len(H), len(after), lens[1] if len(lens) > 1 else None]
    return out


def five_name_live():
    """The three-fresh-bit live rule as its own seed: no complete class on three names,
    on the seed and on later cuts (censored at depth 3)."""
    q = 3
    words = list(product((0, 1), repeat=5))
    # even y: B_y = C_{y1}; odd y: all inputs.  Missing iff parity(y)=0 and parity(x)=1+y1.
    H = frozenset(w for w in words if sum(w[2:]) % 2 == 0 and (w[0] + w[1]) % 2 == (1 + w[2]) % 2)
    R = frozenset(w for w in words if w not in H)
    B = sections(R, q)
    level = [(H, 5)]
    found = []
    for depth in range(4):
        nxt = []
        for Hc, n in level:
            for M in combinations(range(n), 3):
                if cond1(Hc, n, M):
                    found.append((depth, n, M))
            if depth < 3:
                for i, j in combinations(range(n), 2):
                    h2 = pay(Hc, n, i, j, B, q)
                    if h2:
                        nxt.append((h2, n + 1))
        # deduplicate
        level = list({(h, n) for h, n in nxt})[:400]
    return dict(complete_triple_found=found[:5], count=len(found), seed_rule_k2=k2(H))


if __name__ == '__main__':
    t = time.time()
    out = {}
    # q = 1: every rule; starts with N = m+1 and m+2, m = 3, 4, plus m = 2
    r1 = all_rules(1)
    rep1 = {}
    starts = []
    for m in (2, 3, 4):
        for n in (m + 1, m + 2):
            M = tuple(range(m))
            for h in (0, 1):
                for e in product((0, 1), repeat=n - m):
                    starts.append((class_start(n, M, h, e), n, M))
    test_cost(1, r1, starts, 1, rep1)
    out['q1'] = dict(rules=len(r1), starts=len(starts), **rep1)
    # q = 2: every rule; starts with n = 5 (m = 2, 3) and n = 5 (m = 4), h and e varied,
    # plus a start with an extra missing word tying the class to another setting
    r2 = all_rules(2)
    rep2 = {}
    starts2 = []
    for m in (2, 3, 4):
        n = 5
        M = tuple(range(m))
        for h in (0, 1):
            e = (0,) * (n - m)
            starts2.append((class_start(n, M, h, e), n, M))
        # extra words at another exterior, kept K2 (opposite class there)
        if n - m >= 1:
            e1 = (1,) * (n - m)
            H = class_start(n, M, 0, (0,) * (n - m)) | class_start(n, M, 1, e1) if n - m >= 2 else None
            if H is not None and k2(H):
                starts2.append((H, n, M))
    # a start without the class: only part of a parity class on the triple
    Hpart = frozenset({(0, 0, 0, 0, 0), (1, 1, 0, 0, 0), (1, 0, 1, 0, 0)})
    starts2.append((Hpart, 5, (0, 1, 2)))
    test_cost(2, r2, starts2, 2, rep2)
    out['q2'] = dict(rules=len(r2), starts=len(starts2), **rep2)
    # random K2 starts on five names, every triple marked, a seeded sample of rules
    rng = random.Random(20261216)
    rstarts = []
    words5 = list(product((0, 1), repeat=5))
    while len(rstarts) < 30:
        H = set()
        for w in rng.sample(words5, rng.randint(3, 10)):
            v = H | {w}
            if k2(v):
                H = v
        H = frozenset(H)
        for M in combinations(range(5), 3):
            rstarts.append((H, 5, M))
    sample_rules = rng.sample(r2, 120)
    rep3 = {}
    test_cost(2, sample_rules, rstarts[:90], 1, rep3)
    out['q2_random_starts'] = dict(rules=len(sample_rules), starts=90, seed=20261216, **rep3)
    rep4 = {}
    rstarts1 = []
    words6 = list(product((0, 1), repeat=6))
    while len(rstarts1) < 60:
        H = set()
        for w in rng.sample(words6, rng.randint(3, 14)):
            v = H | {w}
            if k2(v):
                H = v
        H = frozenset(H)
        for M in combinations(range(6), 3):
            if len(rstarts1) < 60:
                rstarts1.append((H, 6, M))
    test_cost(1, r1, rstarts1, 1, rep4)
    out['q1_random_starts'] = dict(rules=len(r1), starts=len(rstarts1), seed=20261216, **rep4)
    # rules realizing both complete classes (isolated or neighbouring), starts with the class
    # on a marked triple tied to random further missing words (kept K2)
    both = [R for R in r2 if len({B for B in sections(R, 2).values() if B in (C0, C1)}) == 2]
    out['q2_rules_with_both_classes'] = dict(total=len(both), neighbouring=sum(cond2(sections(R, 2), 2) for R in both))
    tstarts = []
    for n in (5, 6):
        words = list(product((0, 1), repeat=n))
        k = 0
        while k < 12:
            M = (0, 1, 2)
            H = set(class_start(n, M, rng.randint(0, 1), tuple(rng.randint(0, 1) for _ in range(n - 3))))
            for w in rng.sample(words, 2 * n):
                v = H | {w}
                if k2(v):
                    H = v
            tstarts.append((frozenset(H), n, M))
            k += 1
    rep5 = {}
    test_cost(2, both, tstarts, 2, rep5)
    out['q2_both_classes_tied_starts'] = dict(rules=len(both), starts=len(tstarts), seed=20261216, **rep5)
    out['symmetric'] = symmetric_rules(6)
    out['symmetric_summary'] = dict(
        total=len(out['symmetric']),
        payable=sum(1 for s in out['symmetric'] if s['seed_can_pay']),
        payable_without_cond2=sum(1 for s in out['symmetric'] if s['seed_can_pay'] and not s['cond2']),
        only_one_class_and_no_cond2=sum(1 for s in out['symmetric'] if len(s['classes']) == 1 and not s['cond2']))
    out['six_name'] = six_name()
    out['five_name_live'] = five_name_live()
    out['seconds'] = round(time.time() - t, 1)
    print(json.dumps(out, indent=1, default=str))
