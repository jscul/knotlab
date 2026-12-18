"""Checks added after the independent check and the advisor's answer (minimum.md, sections 4 and 6).

Run: cd /home/jscul/p-vs-np-contact-first && prlimit --as=8589934592 .venv/bin/python -B \
     research/FOUR-RECEIVERS-20261216-001/outside.py > research/FOUR-RECEIVERS-20261216-001/outside.json
(pilot: add --pilot)

Parts:
  private   the three facts about private signs, by direct computation of good words, on every
            private record of a piece (up to exchanging living names of one birth) within the
            stated range: (a) sign one available implies sign zero available; (b) a piece with
            both signs has a changeable name; (c) every internal offered partner of a changeable
            name is changeable; and (d) the least weight of the good words of sign t is s + t.
  three     the six-name three-pair seed: the stored lock tape and the advisor's counter-tape,
            with the cells merged into the root of pair three at each.
  control   the supplied start T2: the first three draws as three distinct pair payments.
  twelve    the twelve-word seed on six names (two or four consecutive names modulo six).
  nine      the eighteen-word seed (one name of {1,2,3} and one of {4,5,6}, and complements).
  classes   the three-pair seed after one pair payment against every class seed after one payment.
  ten       ten names in five pairs: a lock that does not restore exactness.
"""
from fractions import Fraction as Q
from itertools import combinations, permutations, product
from pathlib import Path
import json, sys, time
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
PILOT = '--pilot' in sys.argv
import minimum as M                       # explicit tables: pay, seed_array, pc, legal_pairs, ...
from diagrams import Diagrams, seed_state, pieces_signs


def bits(x):
    return bin(x).count('1')


# --------------------------------------------------------------------------- explicit helpers
def menu(names, S):
    N = len(names)
    idx = np.arange(1 << N, dtype=np.int64)
    partners = {v: set() for v in names}
    for i, j in combinations(range(N), 2):
        if (S & S[idx ^ ((1 << i) | (1 << j))]).any():
            partners[names[i]].add(names[j])
            partners[names[j]].add(names[i])
    return partners


def price(partners, a, b):
    e = [v for v in partners if partners[v]]
    if b not in partners[a]:
        return Q(0)
    return (Q(1, len(partners[a])) + Q(1, len(partners[b]))) / len(e)


def least(S, N):
    p = M.pc(np.arange(1 << N, dtype=np.int64))
    return int(p[S].min()) if S.any() else None


def from_words(m, words):
    S = np.zeros(1 << m, dtype=bool)
    S[np.array(sorted(words), dtype=np.int64)] = True
    return S


def run(m, S0, record, q):
    names = list(range(1, m + 1))
    S = S0.copy()
    for a, b in record:
        names, S, W = M.pay(names, S, a, b, q)
    return names, S


# --------------------------------------------------------------------------- part: private facts
def private_part(u, q, max_living):
    """Every private record of a piece with u opening names, up to exchanging living names of one
    birth group (opening names form one group), extended while some sign is alive. Checks run at
    every state whose opening names form one piece."""
    out = dict(u=u, q=q, max_living=max_living, records=0, piece_states=0, both_signs=0,
               fact_a=0, fact_b=0, fact_c_pairs=0, fact_c=0, least_weight=0, failures=[])
    opening = list(range(1, u + 1))
    X = [np.array([bits(w) % 2 == t for w in range(1 << u)], dtype=bool) for t in (0, 1)]

    def visit(names, G, group, owner, s):
        # names: living names; G: [G0, G1] arrays; group: name -> birth group; owner: union-find
        out['records'] += 1
        roots = {find(owner, v) for v in opening}
        N = len(names)
        if len(roots) == 1 and s > 0:
            out['piece_states'] += 1
            idx = np.arange(1 << N, dtype=np.int64)
            p = M.pc(idx)
            sig = [bool(G[0].any()), bool(G[1].any())]
            ok_a = (not sig[1]) or sig[0]
            out['fact_a'] += ok_a
            Gu = G[0] | G[1]
            change = [bool((Gu & Gu[idx ^ (1 << i)]).any()) for i in range(N)]
            if all(sig):
                out['both_signs'] += 1
                ok_b = any(change)
                out['fact_b'] += ok_b
            else:
                ok_b = True
            ok_c = True
            for i, j in combinations(range(N), 2):
                t = (1 << i) | (1 << j)
                if (G[0] & G[0][idx ^ t]).any() or (G[1] & G[1][idx ^ t]).any():
                    out['fact_c_pairs'] += 1
                    if change[i] != change[j]:
                        ok_c = False
            out['fact_c'] += ok_c
            ok_d = all(int(p[G[t]].min()) == s + t for t in (0, 1) if sig[t])
            out['least_weight'] += ok_d
            if not (ok_a and ok_b and ok_c and ok_d):
                out['failures'].append(dict(record=rec[:], a=ok_a, b=ok_b, c=ok_c, d=ok_d))
        if N + q - 2 > max_living:
            return
        groups = sorted({group[v] for v in names})
        for g1, g2 in [(x, y) for x in groups for y in groups if x <= y]:
            mem1 = [v for v in names if group[v] == g1]
            mem2 = [v for v in names if group[v] == g2]
            if g1 == g2:
                if len(mem1) < 2:
                    continue
                a, b = mem1[0], mem1[1]
            else:
                a, b = mem1[0], mem2[0]
            new_names, G0, W = M.pay(names, G[0], a, b, q)
            _, G1, _ = M.pay(names, G[1], a, b, q)
            if not (G0.any() or G1.any()):
                continue
            g = dict(group)
            gid = max(group.values()) + 1
            for w in W:
                g[w] = gid
            o = dict(owner)
            ra, rb = find(o, a), find(o, b)
            o[ra] = rb
            for w in W:
                o[w] = rb
            rec.append((a, b))
            visit(new_names, [G0, G1], g, o, s + 1)
            rec.pop()

    rec = []
    visit(list(opening), X, {v: 0 for v in opening}, {v: v for v in opening}, 0)
    return out


def find(owner, v):
    while owner[v] != v:
        v = owner[v]
    return v


# --------------------------------------------------------------------------- reverse merges
def reverse_steps(m, history):
    """history: list of (a, b, W). Returns, for each payment from the last to the first, the
    merged cells: names, size parity, achievable labels, inside or not (enumerated)."""
    living = set(range(1, m + 1))
    for a, b, W in history:
        living = (living - {a, b}) | set(W)
    cells = [dict(names={v}, lam={0, 1}) for v in sorted(living)]
    steps = []
    for a, b, W in reversed(history):
        Wset = set(W)
        touched = [c for c in cells if c['names'] & Wset]
        others = [c for c in cells if not (c['names'] & Wset)]
        inside = [c['names'] <= Wset for c in touched]
        lam = set()
        for choice in product(*[sorted(c['lam']) for c in touched]):
            ins = [(choice[i], len(touched[i]['names']) % 2) for i in range(len(touched)) if inside[i]]
            if not ins or all(l == 0 for l, _ in ins) or all(l == z for l, z in ins):
                continue
            lam.add((1 + sum(choice)) % 2)
        steps.append(dict(pair=[a, b], issue=list(W),
                          merged=[dict(names=sorted(c['names']), size=len(c['names']), labels=sorted(c['lam']),
                                       inside=inside[i]) for i, c in enumerate(touched)],
                          result=sorted(lam)))
        names = (set().union(*[c['names'] for c in touched]) - Wset) | {a, b}
        cells = others + [dict(names=names, lam=lam)]
    return steps


def lemma3_case(merged):
    inside = [c for c in merged if c['inside']]
    o = sum(1 for c in inside if c['size'] % 2 == 1)
    e1 = sum(1 for c in inside if c['size'] % 2 == 0 and c['labels'] == [0, 1])
    free_outside = any((not c['inside']) and c['labels'] == [0, 1] for c in merged)
    return dict(odd_inside=o, even_inside_both=e1, outside_with_both=free_outside)


# --------------------------------------------------------------------------- part: three pairs
def three_part():
    def P110(x):
        b = [(x >> i) & 1 for i in range(6)]
        return b[0] != b[1] and b[2] != b[3] and b[4] == b[5]
    H = {x for x in range(64) if P110(x)}
    rival = {x for x in range(64) if bits(x) in (2, 4)}
    out = {}
    for label, tape in [('stored tape (15,16),(17,19)', [(15, 16), (17, 19)]),
                        ('counter-tape (15,16),(17,18),(19,23)', [(15, 16), (17, 18), (19, 23)])]:
        D = Diagrams()
        s, r = seed_state(D, 6, H), seed_state(D, 6, rival)
        record = [(1, 2), (3, 4), (5, 6)] + tape
        prices = []
        hist = []
        for a, b in record:
            pm = s.menu()
            prices.append(str(s.price(a, b, pm)))
            s, W = s.pay(a, b, 4)
            r, _ = r.pay(a, b, 4)
            hist.append((a, b, W))
        signs = pieces_signs(D, list(range(1, 7)), record, 4)
        steps = reverse_steps(6, hist)
        root = [st for st in steps if st['pair'] == [5, 6]][0]
        # signs of pair three after each prefix of the tape
        prefix_signs = []
        for k in range(len(tape) + 1):
            sg = pieces_signs(D, list(range(1, 7)), record[:3 + k], 4)
            prefix_signs.append(sg[(5, 6)])
        out[label] = dict(record=record, prices=prices, pair_three_signs_by_prefix=prefix_signs,
                          signs={str(k): v for k, v in signs.items()},
                          flexible=sum(all(v) for v in signs.values()),
                          equal_to_rival=s.f == r.f,
                          merged_into_pair_three_root=root['merged'], root_labels=root['result'],
                          case=lemma3_case(root['merged']),
                          names_of_issue_15_18_living=[v for v in (15, 16, 17, 18) if v in s.names])
    return out


# --------------------------------------------------------------------------- part: control T2
def control_part():
    PAIRS = [(1, 2), (3, 4), (5, 6), (7, 8)]
    def odd_pairs(w):
        return sum(((w >> (a - 1)) & 1) ^ ((w >> (b - 1)) & 1) for a, b in PAIRS)
    T2 = {w for w in range(256) if bits(w) in (2, 6) or odd_pairs(w) == 4}
    S0 = from_words(8, T2)
    total = Q(0)
    rows = []
    for triple in permutations(PAIRS, 3):
        names, S = list(range(1, 9)), S0.copy()
        p = Q(1)
        for a, b in triple:
            p *= price(menu(names, S), a, b)
            names, S, W = M.pay(names, S, a, b, 6)
        part = menu(names, S)
        rest = [v for v in range(1, 9) if v in names]
        rows.append(dict(order=[list(t) for t in triple], price=str(p), least=least(S, len(names)),
                         unpaid=rest, unpaid_partners={str(v): sorted(part[v]) for v in rest}))
        total += p
    return dict(first_three_draws_three_distinct_pairs=str(total), orders=len(rows),
                prices=sorted({r['price'] for r in rows}), least_after=sorted({r['least'] for r in rows}),
                unpaid_partner_sets=sorted({json.dumps(r['unpaid_partners'], sort_keys=True) for r in rows})[:2],
                excess_after=sorted({r['least'] - (2 + 3) for r in rows}))


# --------------------------------------------------------------------------- part: twelve-word seed
def twelve_part():
    words = {3, 6, 12, 24, 48, 33, 60, 57, 51, 39, 15, 30}
    S0 = from_words(6, words)
    E = [x for x in range(64) if bits(x) % 2 == 0]
    out = dict(words=sorted(words), missing=len(words), complement_closed=words == {63 ^ w for w in words},
               all_even=all(bits(w) % 2 == 0 for w in words), least=min(bits(w) for w in words),
               allowed_even=len([x for x in E if x not in words]))
    part = menu(list(range(1, 7)), S0)
    out['seed_offers'] = sum(len(v) for v in part.values()) // 2
    out['seed_eligible'] = sum(1 for v in part if part[v])
    firsts = []
    for q in (4, 6):
        for a, b in combinations(range(1, 7), 2):
            names, S, W = M.pay(list(range(1, 7)), S0, a, b, q)
            pm = menu(names, S)
            unpaid = [v for v in range(1, 7) if v in names]
            row = dict(q=q, first=[a, b], missing=int(S.sum()),
                       unpaid_partnerless=all(not pm[v] for v in unpaid))
            # every legal second payment keeps them partnerless
            seconds = [(x, y) for x in pm for y in pm[x] if x < y]
            keep = True
            for x, y in seconds:
                n2, S2, _ = M.pay(names, S, x, y, q)
                if S2.any():
                    p2 = menu(n2, S2)
                    keep &= all(not p2[v] for v in unpaid if v in n2)
            row['second_payments'] = len(seconds)
            row['still_partnerless_after_every_second'] = keep
            firsts.append(row)
    out['first_payments'] = firsts
    out['sizes'] = {'q=%d %s' % (r['q'], r['first']): r['missing'] for r in firsts if r['first'] in ([1, 2], [1, 3], [1, 4])}
    out['all_firsts_leave_unpaid_partnerless'] = all(r['unpaid_partnerless'] and r['still_partnerless_after_every_second'] for r in firsts)
    return out


# --------------------------------------------------------------------------- part: nine-word seed
def nine_part(max_living):
    A, B = (1, 2, 3), (4, 5, 6)
    base = {(1 << (i - 1)) | (1 << (j - 1)) for i in A for j in B}
    words = base | {63 ^ w for w in base}
    S0 = from_words(6, words)
    E = [x for x in range(64) if bits(x) % 2 == 0]
    out = dict(missing=len(words), least=min(bits(w) for w in words), allowed_even=len([x for x in E if x not in words]),
               complement_closed=words == {63 ^ w for w in words})
    # not a product over any split of the six names into two nonempty parts
    prod_splits = []
    for mask in range(1, 63):
        if not (mask & 1):
            continue
        X = {w & mask for w in words}
        Y = {w & (63 ^ mask) for w in words}
        if {x | y for x in X for y in Y} == words:
            prod_splits.append(mask)
    out['product_splits'] = prod_splits
    part = menu(list(range(1, 7)), S0)
    out['seed_offers'] = sorted([a, b] for a in part for b in part[a] if a < b)
    stats = dict(states=0, all_paid_states=0, partnerless_unpaid=0, structures={}, viable_counts={})
    for q in (4, 6):
        def visit(names, S, group, owner, depth):
            stats['states'] += 1
            pm = menu(names, S)
            unpaid = [v for v in range(1, 7) if v in names]
            if any(not pm[v] for v in unpaid):
                stats['partnerless_unpaid'] += 1
            # is the table the product of its projection on the unpaid opening names and its
            # projection on the other living names?
            maskU = sum(1 << names.index(v) for v in unpaid)
            maskR = ((1 << len(names)) - 1) ^ maskU
            wds = np.nonzero(S)[0]
            if maskU and maskR:
                prod_ok = len(wds) == len(np.unique(wds & maskU)) * len(np.unique(wds & maskR))
            else:
                prod_ok = True
            stats['product_states'] = stats.get('product_states', 0) + prod_ok
            if not unpaid:
                stats['all_paid_states'] += 1
                pieces = {}
                for v in range(1, 7):
                    pieces.setdefault(find(owner, v), []).append(v)
                pcs = sorted(sorted(v) for v in pieces.values())
                key = str(sorted(len(p) for p in pcs))
                stats['structures'][key] = stats['structures'].get(key, 0) + 1
                # viable tuples: seed product inside the seed table, and every sign available
                D = Diagrams()
                signs = pieces_signs(D, list(range(1, 7)), rec, q)
                count = 0
                for alpha in product((0, 1), repeat=len(pcs)):
                    cube = [w for w in range(64) if all(bits(w & sum(1 << (u - 1) for u in pc_)) % 2 == t
                                                        for pc_, t in zip(pcs, alpha))]
                    if all(w in words for w in cube) and all(signs[tuple(pc_)][t] for pc_, t in zip(pcs, alpha)):
                        count += 1
                stats['viable_counts'][str(count)] = stats['viable_counts'].get(str(count), 0) + 1
            if len(names) + q - 2 > max_living:
                return
            seen = set()
            for x in names:
                for y in sorted(pm[x]):
                    if y <= x:
                        continue
                    key = tuple(sorted((group[x], group[y]))) if (group[x] != 'o' and group[y] != 'o') else None
                    # issue names of one birth are interchangeable; opening names are not
                    kx = group[x] if group[x] != 'o' else ('o', x)
                    ky = group[y] if group[y] != 'o' else ('o', y)
                    k = tuple(sorted((kx, ky), key=str))
                    if k in seen:
                        continue
                    seen.add(k)
                    n2, S2, W = M.pay(names, S, x, y, q)
                    g = dict(group)
                    gid = depth + 1
                    for w in W:
                        g[w] = gid
                    o = dict(owner)
                    rx, ry = find(o, x), find(o, y)
                    o[rx] = ry
                    for w in W:
                        o[w] = ry
                    rec.append((x, y))
                    visit(n2, S2, g, o, depth + 1)
                    rec.pop()
        rec = []
        visit(list(range(1, 7)), S0, {v: 'o' for v in range(1, 7)}, {v: v for v in range(1, 7)}, 0)
    out['walk'] = stats
    return out


# --------------------------------------------------------------------------- part: class seeds
def classes_part():
    def P110(x):
        b = [(x >> i) & 1 for i in range(6)]
        return b[0] != b[1] and b[2] != b[3] and b[4] == b[5]
    H = from_words(6, {x for x in range(64) if P110(x)})
    targets = {}
    for a, b in [(1, 2), (3, 4), (5, 6)]:
        names, S, _ = M.pay(list(range(1, 7)), H, a, b, 4)
        targets[(a, b)] = S
    matches = 0
    compared = 0
    for L in M.subspaces(6):
        S0 = M.seed_array(6, L)
        for a, b in combinations(range(1, 7), 2):
            names, S, _ = M.pay(list(range(1, 7)), S0, a, b, 4)
            if not S.any():
                continue
            for (c, d), T in targets.items():
                if (a, b) == (c, d):
                    compared += 1
                    matches += bool((S == T).all())
    return dict(class_seeds=len(M.subspaces(6)), compared=compared, equal_tables=matches)


# --------------------------------------------------------------------------- part: ten names
def ten_part():
    m = 10
    blocks = [(1, 2), (3, 4), (5, 6), (7, 8), (9, 10)]
    masks = [sum(1 << (u - 1) for u in B) for B in blocks]
    L = frozenset(x for x in range(1 << m)
                  if all(bits(x & k) % 2 == 0 for k in masks)
                  or (bits(x & masks[0]) % 2 == 0 and all(bits(x & k) % 2 == 1 for k in masks[1:])))
    record = [(1, 2), (11, 12), (13, 15)]
    q = 4
    names = list(range(1, m + 1))
    S = M.seed_array(m, L)
    hist = []
    for a, b in record:
        names, S, W = M.pay(names, S, a, b, q)
        hist.append((a, b, W))
    pred = M.prediction(m, L, hist)
    nm = list(range(1, m + 1))
    T = M.seed_array(m, pred['Kstar'])
    for a, b, W in hist:
        nm, T, _ = M.pay(nm, T, a, b, q)
    out = dict(L_dim=len(L).bit_length() - 1, L_is_hull=L == M.hull(L, m), record=record,
               missing=int(S.sum()), Kstar_table=int(T.sum()), locked_cells=pred['locked'],
               seed_cells=pred['cells'], predicted_exact=pred['exact'], Lstar_is_hull=pred['Lstar'] == pred['Kstar'])
    # a direct witness that the decoder is not exact, without enumerating partitions: a word of
    # the K* table outside S, its column classes for the K* seed, and the check that every
    # one-per-class word is a least word of S while the word itself is not missing.
    out['witness'] = witness(m, hist, pred['Kstar'], S, T, names)
    return out


def witness(m, hist, Kstar, S, T, names):
    N = len(names)
    pos = {v: i for i, v in enumerate(names)}
    idx = np.arange(1 << N, dtype=np.int64)
    p = M.pc(idx)
    cand = np.nonzero(T & ~S)[0]
    if len(cand) == 0:
        return None
    z = int(cand[np.argmin(p[cand])])
    # reverse cells from single current names, with I(C) (current names) and s(C)
    cells = [dict(names={v}, I={v}, s=0) for v in names]
    eqs = []   # each equation: (set of current names, right side)
    def label(c):
        return (c['s'] + sum((z >> pos[v]) & 1 for v in c['I'])) % 2
    for a, b, W in reversed(hist):
        Wset = set(W)
        touched = [c for c in cells if c['names'] & Wset]
        others = [c for c in cells if not (c['names'] & Wset)]
        inside = [c for c in touched if c['names'] <= Wset]
        ev = [c for c in inside if len(c['names']) % 2 == 0 and label(c) == 1]
        if ev:
            c = ev[0]
            eqs.append((set(c['I']), (1 + c['s']) % 2))
        else:
            od1 = [c for c in inside if len(c['names']) % 2 == 1 and label(c) == 1]
            od0 = [c for c in inside if len(c['names']) % 2 == 1 and label(c) == 0]
            c, d = od1[0], od0[0]
            eqs.append((set(c['I']) | set(d['I']), (1 + c['s'] + d['s']) % 2))
        new = dict(names=(set().union(*[c['names'] for c in touched]) - Wset) | {a, b},
                   I=set().union(*[c['I'] for c in touched]), s=1 + sum(c['s'] for c in touched))
        cells = others + [new]
    # seed: total equation and one separation for K*
    eqs.append((set(names), len(hist) % 2))
    Kperp = [y for y in range(1 << m) if all(bits(y & x) % 2 == 0 for x in Kstar)]
    seedmask = [sum(1 << (u - 1) for u in c['names']) for c in cells]
    sep = None
    for J in range(1, 1 << len(cells)):
        A = sum(seedmask[i] for i in range(len(cells)) if J >> i & 1)
        if A in Kperp and sum(label(cells[i]) for i in range(len(cells)) if J >> i & 1) % 2 == 1:
            sep = J
            break
    Jc = [cells[i] for i in range(len(cells)) if sep >> i & 1]
    eqs.append((set().union(*[c['I'] for c in Jc]), (1 + sum(c['s'] for c in Jc)) % 2))
    # column classes
    cols = {}
    for v in names:
        key = tuple(int(v in e) for e, _ in eqs)
        cols.setdefault(key, []).append(v)
    classes = sorted(cols.values())
    h = 2 + len(hist)
    least_ok = all(bool(S[sum(1 << pos[v] for v in t)]) and len(t) == h for t in product(*classes))
    z_odd = all(sum((z >> pos[v]) & 1 for v in c) % 2 == 1 for c in classes)
    return dict(word_weight=int(p[z]), word_missing=bool(S[z]), classes=classes, class_count=len(classes),
                classes_even=all(len(c) % 2 == 0 for c in classes), one_per_class_words_all_least=least_ok,
                word_odd_on_every_class=z_odd)


# --------------------------------------------------------------------------- part: root merge
def cells_with_I(m, hist):
    """Seed cells of a history (opening names 1..m) with their current names I and labels."""
    living = list(range(1, m + 1))
    for a, b, W in hist:
        living = [v for v in living if v not in (a, b)] + list(W)
    cells = [dict(names={v}, I={v}, lam={0, 1}) for v in living]
    for a, b, W in reversed(hist):
        Wset = set(W)
        touched = [c for c in cells if c['names'] & Wset]
        others = [c for c in cells if not (c['names'] & Wset)]
        inside = [c['names'] <= Wset for c in touched]
        lam = set()
        for choice in product(*[sorted(c['lam']) for c in touched]):
            ins = [(choice[i], len(touched[i]['names']) % 2) for i in range(len(touched)) if inside[i]]
            if not ins or all(l == 0 for l, _ in ins) or all(l == z for l, z in ins):
                continue
            lam.add((1 + sum(choice)) % 2)
        cells = others + [dict(names=(set().union(*[c['names'] for c in touched]) - Wset) | {a, b},
                               I=set().union(*[c['I'] for c in touched]), lam=lam)]
    return cells


def root_part(q, max_living):
    """Pair three's issue W (here names 1..q) after paying the pair: the actual factor is the odd
    words on W (sign zero), the other sign is the mixed even words on W. On every private record
    of W (up to exchanging living names of one birth), extended while the actual factor is not
    empty: the other sign is lost exactly when the cells merged into the root form one of
    Lemma 3's two locking configurations (no odd cell and one even cell with both labels, or no
    even cell with both labels and two odd cells); otherwise a pair joining two of those cells
    is offered in the actual factor."""
    out = dict(q=q, max_living=max_living, states=0, locked=0, criterion_agrees=0, unlocked=0,
               unlocked_with_joining_offer=0, configurations={}, first_locks={}, failures=[])
    W = list(range(1, q + 1))
    F0 = np.array([bits(w) % 2 == 1 for w in range(1 << q)], dtype=bool)
    F1 = np.array([bits(w) % 2 == 0 and 0 < bits(w) < q for w in range(1 << q)], dtype=bool)

    def visit(names, A, B, group, hist, parent_lost=False):
        out['states'] += 1
        cells = cells_with_I(q, hist)
        o = sum(1 for c in cells if len(c['names']) % 2 == 1)
        e1 = sum(1 for c in cells if len(c['names']) % 2 == 0 and c['lam'] == {0, 1})
        locking = (o == 0 and e1 == 1) or (o == 2 and e1 == 0)
        lost = not B.any()
        key = 'o=%d e1=%d' % (o, e1)
        out['configurations'][key] = out['configurations'].get(key, 0) + 1
        out['criterion_agrees'] += (lost == locking)
        out['locked'] += lost
        if lost and not parent_lost:
            out['first_locks'][key] = out['first_locks'].get(key, 0) + 1
        if lost != locking:
            out['failures'].append(dict(record=[[a, b] for a, b, _ in hist], o=o, e1=e1, lost=lost))
        if not lost:
            out['unlocked'] += 1
            N = len(names)
            idx = np.arange(1 << N, dtype=np.int64)
            cell_of = {v: i for i, c in enumerate(cells) for v in c['I']}
            joined = False
            for i, j in combinations(range(N), 2):
                if cell_of[names[i]] != cell_of[names[j]] and (A & A[idx ^ ((1 << i) | (1 << j))]).any():
                    joined = True
                    break
            out['unlocked_with_joining_offer'] += joined
            if not joined:
                out['failures'].append(dict(record=[[a, b] for a, b, _ in hist], no_joining_offer=True))
        if len(names) + q - 2 > max_living:
            return
        groups = sorted({group[v] for v in names})
        for g1, g2 in [(x, y) for x in groups for y in groups if x <= y]:
            m1 = [v for v in names if group[v] == g1]
            m2 = [v for v in names if group[v] == g2]
            if g1 == g2:
                if len(m1) < 2:
                    continue
                a, b = m1[0], m1[1]
            else:
                a, b = m1[0], m2[0]
            n2, A2, Wn = M.pay(names, A, a, b, q)
            if not A2.any():
                continue          # illegal in the actual factor
            _, B2, _ = M.pay(names, B, a, b, q)
            g = dict(group)
            gid = max(group.values()) + 1
            for w in Wn:
                g[w] = gid
            visit(n2, A2, B2, g, hist + [(a, b, Wn)], lost)

    visit(list(W), F0, F1, {v: 0 for v in W}, [])
    return out


# --------------------------------------------------------------------------- part: six-name classes
def six_part(max_payments, q=4):
    """Every seed of even words on six names, closed under complementing every letter, of least
    weight two: a nonempty set T of weight-two words with their complements. One seed per class
    under permutations of the names. For each class, walk every legal record up to max_payments
    payments (issue names of one birth exchanged, opening names kept distinct) and stop at the first
    state where an unpaid opening name has no partner."""
    edges = [(i, j) for i in range(6) for j in range(i + 1, 6)]
    eidx = {e: k for k, e in enumerate(edges)}
    perms = list(permutations(range(6)))
    pm = np.array([[eidx[tuple(sorted((g[i], g[j])))] for (i, j) in edges] for g in perms], dtype=np.int64)
    masks = np.arange(1, 1 << 15, dtype=np.int64)
    best = masks.copy()
    for row in pm:
        img = np.zeros_like(masks)
        for k in range(15):
            img |= ((masks >> k) & 1) << row[k]
        best = np.minimum(best, img)
    reps = sorted(set(int(b) for b in best))
    full = 63
    E = [x for x in range(64) if bits(x) % 2 == 0]
    rows = []
    for rmask in reps:
        T = {(1 << edges[k][0]) | (1 << edges[k][1]) for k in range(15) if rmask >> k & 1}
        words = T | {full ^ w for w in T}
        allowed = [x for x in E if x not in words]
        aset = set(allowed)
        in_class = all((x ^ y) in aset for x in allowed for y in allowed) and full in aset and len(allowed) < len(E)
        S0 = from_words(6, words)
        found = dict(depth=None, states=0)
        def visit(names, S, group, depth):
            if found['depth'] is not None:
                return
            found['states'] += 1
            part = menu(names, S)
            unpaid = [v for v in range(1, 7) if v in names]
            if any(not part[v] for v in unpaid):
                found['depth'] = depth
                return
            if depth == max_payments:
                return
            seen = set()
            for x in names:
                for y in sorted(part[x]):
                    if y <= x:
                        continue
                    kx = group[x] if group[x] != 'o' else ('o', x)
                    ky = group[y] if group[y] != 'o' else ('o', y)
                    k = tuple(sorted((kx, ky), key=str))
                    if k in seen:
                        continue
                    seen.add(k)
                    n2, S2, W = M.pay(names, S, x, y, q)
                    g = dict(group)
                    for w in W:
                        g[w] = depth + 1
                    visit(n2, S2, g, depth + 1)
        visit(list(range(1, 7)), S0, {v: 'o' for v in range(1, 7)}, 0)
        rows.append(dict(missing_two_name_words=sorted(T), in_class=in_class, partnerless_at_depth=found['depth'],
                         states=found['states']))
    passing = [r for r in rows if r['partnerless_at_depth'] is None]
    return dict(classes=len(rows), q=q, max_payments=max_payments,
                classes_reaching_a_partnerless_unpaid_name=len(rows) - len(passing),
                classes_never_reaching_one_in_range=len(passing),
                of_which_in_class=sum(r['in_class'] for r in passing),
                class_seeds=sum(r['in_class'] for r in rows),
                passing=[dict(words=r['missing_two_name_words'], in_class=r['in_class'], states=r['states']) for r in passing],
                depth_counts={str(d): sum(1 for r in rows if r['partnerless_at_depth'] == d)
                              for d in sorted({r['partnerless_at_depth'] for r in rows if r['partnerless_at_depth'] is not None})})


# --------------------------------------------------------------------------- driver
def main():
    t0 = time.time()
    res = {}
    priv = []
    ranges = [(2, 4, 12), (3, 4, 11), (4, 4, 12)] if PILOT else \
             [(2, 4, 16), (3, 4, 15), (4, 4, 16), (2, 6, 22), (3, 6, 15), (4, 6, 16)]
    for u, q, cap in ranges:
        t = time.time()
        r = private_part(u, q, cap)
        r['seconds'] = round(time.time() - t, 1)
        priv.append(r)
    res['private'] = priv
    res['three'] = three_part()
    res['control'] = control_part()
    res['twelve'] = twelve_part()
    res['nine'] = nine_part(12 if PILOT else 14)
    res['root'] = [root_part(4, 10 if PILOT else 16), root_part(6, 12 if PILOT else 22)]
    res['six'] = six_part(2 if PILOT else 4)
    res['classes'] = classes_part()
    res['ten'] = ten_part()
    res['seconds'] = round(time.time() - t0, 1)
    json.dump(res, sys.stdout, indent=1, sort_keys=True, default=str)


if __name__ == '__main__':
    main()
