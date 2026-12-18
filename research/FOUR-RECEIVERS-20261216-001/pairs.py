"""The first prediction and the challenges added before the freeze, on four fixed pairs of eight names.

Run: cd /home/jscul/p-vs-np-contact-first && prlimit --as=8589934592 .venv/bin/python -B \
     research/FOUR-RECEIVERS-20261216-001/pairs.py > research/FOUR-RECEIVERS-20261216-001/pairs.json

Names 1..8, pairs {1,2},{3,4},{5,6},{7,8}. Issue j (j = 1, 2, ...) takes the next q names,
so with q = 6 the first issue is 9..14, the second 15..20, and so on.
Tables (missing words):
  T0  two or four odd pairs            T1  exactly two odd pairs
  T2  weight two or six, or all four pairs odd (the arbitrary supplied start)
  T3  every nonconstant even word
"""
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
import json, os, subprocess, sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from diagrams import Diagrams, State, seed_state, pieces_signs

PAIRS = [(1, 2), (3, 4), (5, 6), (7, 8)]
Q6 = 6


def bit(w, name):
    return (w >> (name - 1)) & 1


def odd_pairs(w):
    return sum(bit(w, a) ^ bit(w, b) for a, b in PAIRS)


def table(kind):
    out = set()
    for w in range(256):
        a, k = odd_pairs(w), bin(w).count('1')
        if [a in (2, 4), a == 2, k in (2, 6) or a == 4, k in (2, 4, 6)][kind]:
            out.add(w)
    return out


# ---------------------------------------------------------------- explicit words (cross-check)
def explicit_pay(names, H, a, b, W):
    """names: sorted list; H: set of ints (bit i for names[i]). Returns new names and table."""
    ia, ib = names.index(a), names.index(b)
    rest = [v for v in names if v not in (a, b)]
    new = rest + list(W)
    q = len(W)
    def proj(w):
        return sum(((w >> names.index(v)) & 1) << j for j, v in enumerate(rest))
    fill = {}
    for w in H:
        p = ((w >> ia) & 1, (w >> ib) & 1)
        fill.setdefault(proj(w), set()).add(p)
    out = set()
    for s, ps in fill.items():
        for y in range(1, (1 << q) - 1):
            par = (bin(y).count('1') + 1) % 2
            need = {p for p in product((0, 1), repeat=2) if (p[0] + p[1]) % 2 == par}
            if need <= ps:
                out.add(s | (y << len(rest)))
    return new, out


def explicit_menu(names, H):
    partners = {v: set() for v in names}
    for i, j in combinations(range(len(names)), 2):
        t = (1 << i) | (1 << j)
        if any(w ^ t in H for w in H):
            partners[names[i]].add(names[j])
            partners[names[j]].add(names[i])
    return partners


def explicit_price(partners, a, b):
    e = [v for v in partners if partners[v]]
    if b not in partners[a]:
        return Q(0)
    return (Q(1, len(partners[a])) + Q(1, len(partners[b]))) / len(e)


# ---------------------------------------------------------------- the seed decoder (h = 2)
def seed_decoder(H, m=8):
    least = {w for w in H if bin(w).count('1') == 2}
    out = set()
    full = (1 << m) - 1
    for A in range(1, full):
        if A & 1 == 0 or bin(A).count('1') % 2:
            continue   # each unordered split once (the class holding name 1), both sides even
        B = full ^ A
        if bin(B).count('1') == 0:
            continue
        D = {(1 << i) | (1 << j) for i in range(m) if A >> i & 1 for j in range(m) if B >> j & 1}
        if D <= least:
            out |= {w for w in range(full + 1) if bin(w & A).count('1') % 2 and bin(w & B).count('1') % 2}
    return out


def span(words):
    S = {0}
    for x in words:
        if x not in S:
            S |= {x ^ v for v in S}
    return S


def class_reading(H, m=8):
    full = (1 << m) - 1
    E = {w for w in range(full + 1) if bin(w).count('1') % 2 == 0}
    allowed_even = E - H
    in_class = H <= E and span(allowed_even) == allowed_even and full in allowed_even and allowed_even != E
    K = span([w for w in allowed_even if bin(w).count('1') == 2] + [full]) if in_class else None
    return dict(all_missing_even=H <= E, in_class=in_class,
                L_dimension=(len(allowed_even).bit_length() - 1) if in_class else None,
                L_generated_by_weight_two_and_all_ones=(K == allowed_even) if in_class else None)


def canonical(H, m=8):
    names = list('abcdefgh'[:m])
    cnf = '; '.join(' '.join(('~' if bit(w, i + 1) else '') + x for i, x in enumerate(names)) for w in sorted(H))
    call = [sys.executable, '-B', '-m', 'knotlab', 'check', '--cnf', cnf, '--loops', *names[:-1],
            '--contact', names[-1], '--json']
    root = Path(__file__).resolve().parents[2]
    p = subprocess.run(call, env={**os.environ, 'PYTHONPATH': str(root / 'tools')}, capture_output=True, text=True,
                       cwd=root)
    d = json.loads(p.stdout)
    allowed = {''.join(str(bit(w, i + 1)) for i in range(m)) for w in range(1 << m)} - \
              {''.join(str(bit(w, i + 1)) for i in range(m)) for w in H}
    assert set(d['allowed']) == allowed
    return {k: d[k] for k in ['binding', 'invisible_in_parts', 'coexistence', 'is_knot']}


# ---------------------------------------------------------------- traces with the diagrams
def trace(D, st, record, q=Q6):
    rows = []
    price = Q(1)
    for a, b in record:
        partners, eligible = st.menu()
        offers = sum(len(v) for v in partners.values()) // 2
        p = st.price(a, b, (partners, eligible))
        lw, lc = st.least()
        rows.append(dict(pair=[a, b], price=str(p), eligible=len(eligible), offers=offers,
                         partners=[len(partners[a]), len(partners[b])], least_weight_before=lw))
        price *= p
        if not p:
            return st, dict(rows=rows, price='0', refused_at=[a, b])
        st, W = st.pay(a, b, q)
    return st, dict(rows=rows, price=str(price))


def seeds_part():
    out = {}
    Hs = [table(k) for k in range(4)]
    for k, H in enumerate(Hs):
        least = sorted(w for w in H if bin(w).count('1') == 2)
        partners = explicit_menu(list(range(1, 9)), H)
        offers = sorted([a, b] for a in partners for b in partners[a] if a < b)
        dec = seed_decoder(H)
        out['T%d' % k] = dict(missing=len(H), least_weight=min(bin(w).count('1') for w in H),
                              least_words=len(least), offers=len(offers),
                              decoder_size=len(dec), decoder_rebuilds=dec == H,
                              complement_closed=H == {255 ^ w for w in H},
                              full_one_letter_erasure=all(w ^ (1 << i) not in H for w in H for i in range(8)),
                              canonical=canonical(H), **class_reading(H))
        out['T%d' % k]['_least'] = least
        out['T%d' % k]['_offers'] = offers
        out['T%d' % k]['_decoder'] = dec
    cmp = {}
    for a, b in [(0, 1), (2, 3)]:
        A, B = out['T%d' % a], out['T%d' % b]
        cmp['T%d-T%d' % (a, b)] = dict(same_least_words=A['_least'] == B['_least'],
                                       same_offers=A['_offers'] == B['_offers'],
                                       same_table=Hs[a] == Hs[b],
                                       difference=sorted(Hs[a] ^ Hs[b]),
                                       difference_words=len(Hs[a] ^ Hs[b]),
                                       containment='T%d inside T%d' % (b, a) if Hs[b] <= Hs[a] else
                                       ('T%d inside T%d' % (a, b) if Hs[a] <= Hs[b] else 'neither'))
    # the decoder returns T0 on T1 and T3 on T2
    cmp['decoder_on_T1_equals_T0'] = out['T1']['_decoder'] == Hs[0]
    cmp['decoder_on_T2_equals_T3'] = out['T2']['_decoder'] == Hs[3]
    # the difference T0 minus T1 is exactly the sixteen words with every pair odd
    cmp['T0_minus_T1_is_all_pairs_odd'] = (Hs[0] - Hs[1]) == {w for w in range(256) if odd_pairs(w) == 4}
    for k in range(4):
        for key in ('_least', '_offers', '_decoder'):
            out['T%d' % k].pop(key)
    return Hs, out, cmp


def discriminator(Hs):
    """Chance that both payers of the second draw belong to the issue of the first draw,
    over every first draw, with six fresh names. Computed with explicit words and with the
    diagrams separately."""
    res = {}
    names = list(range(1, 9))
    for k in (0, 1):
        H = Hs[k]
        partners = explicit_menu(names, H)
        total = Q(0)
        rows = []
        D = Diagrams()
        st0 = seed_state(D, 8, H)
        p0, e0 = st0.menu()
        for a, b in combinations(names, 2):
            p1 = explicit_price(partners, a, b)
            assert p1 == st0.price(a, b, (p0, e0))
            if not p1:
                continue
            W = list(range(9, 9 + Q6))
            n1, H1 = explicit_pay(names, H, a, b, W)
            part1 = explicit_menu(n1, H1)
            st1, W1 = st0.pay(a, b, Q6)
            assert W1 == W and st1.size() == len(H1)
            m1 = st1.menu()
            assert {v: set(s) for v, s in m1[0].items()} == part1
            inside = sum((explicit_price(part1, u, v) for u, v in combinations(W, 2)), Q(0))
            assert all(v in part1[u] for u, v in combinations(W, 2))   # every pair inside the issue is legal
            stop = not any(part1.values())
            total += p1 * inside
            kind = 'within a pair' if (a, b) in PAIRS else 'between pairs'
            rows.append(dict(first=[a, b], kind=kind, first_price=str(p1), stop=stop,
                             eligible=sum(1 for v in part1 if part1[v]),
                             offers=sum(len(s) for s in part1.values()) // 2,
                             issue_partners=[len(part1[v]) for v in W],
                             chance_second_inside_issue=str(inside)))
        by_kind = {}
        for r in rows:
            key = (r['kind'], r['eligible'], r['offers'], tuple(r['issue_partners']), r['chance_second_inside_issue'])
            by_kind[str(key)] = by_kind.get(str(key), 0) + 1
        res['T%d' % k] = dict(chance=str(total), first_draws=len(rows), kinds=by_kind,
                              stops=sum(r['stop'] for r in rows))
    res['differ'] = res['T0']['chance'] != res['T1']['chance']
    return res


def separation(Hs):
    out = {}
    for k in (0, 1):
        D = Diagrams()
        st = seed_state(D, 8, Hs[k])
        _, rec = trace(D, st, [(5, 7), (1, 6)])
        out['T%d' % k] = rec
        # explicit cross-check of the two prices
        names = list(range(1, 9))
        part = explicit_menu(names, Hs[k])
        p1 = explicit_price(part, 5, 7)
        n1, H1 = explicit_pay(names, Hs[k], 5, 7, list(range(9, 15)))
        p2 = explicit_price(explicit_menu(n1, H1), 1, 6)
        assert str(p1 * p2) == rec['price']
        # after the third-fourth cross: is the number of odd pairs among the first two fixed?
        ia, ib, ic, id_ = (n1.index(v) for v in (1, 2, 3, 4))
        firsts = {((w >> ia) & 1) ^ ((w >> ib) & 1) for w in H1}, {((w >> ic) & 1) ^ ((w >> id_) & 1) for w in H1}
        sums = {(((w >> ia) & 1) ^ ((w >> ib) & 1)) + (((w >> ic) & 1) ^ ((w >> id_) & 1)) for w in H1}
        rec['after_cross_odd_count_of_first_two_pairs'] = sorted(sums)
        rec['after_cross_missing'] = len(H1)
    return out


def erasure(Hs):
    record = [(1, 2), (9, 10), (11, 12), (13, 15), (14, 21)]
    D = Diagrams()
    s0 = seed_state(D, 8, Hs[0])
    s1 = seed_state(D, 8, Hs[1])
    steps = []
    p0 = p1 = Q(1)
    for j, (a, b) in enumerate(record):
        m0, m1 = s0.menu(), s1.menu()
        q0, q1 = s0.price(a, b, m0), s1.price(a, b, m1)
        same_menu = {v: set(x) for v, x in m0[0].items()} == {v: set(x) for v, x in m1[0].items()}
        p0 *= q0
        p1 *= q1
        s0, _ = s0.pay(a, b, Q6)
        s1, _ = s1.pay(a, b, Q6)
        assert s0.names == s1.names
        steps.append(dict(pair=[a, b], price_T0=str(q0), price_T1=str(q1), same_menu_before=same_menu,
                          eligible=len(m0[1]), offers=sum(len(x) for x in m0[0].values()) // 2,
                          living_after=len(s0.names), least_after_T0=list(s0.least()),
                          least_after_T1=list(s1.least()), missing_after_T0=s0.size(),
                          missing_after_T1=s1.size(), same_table_after=s0.f == s1.f,
                          T1_inside_T0=D.AND(s0.f, s1.f) == s1.f))
    signs = pieces_signs(D, list(range(1, 9)), record, Q6)
    return dict(record=record, steps=steps, price_T0=str(p0), price_T1=str(p1),
                pieces={str(k): v for k, v in signs.items()},
                flexible=sum(all(v) for v in signs.values()))


def control(Hs):
    record = [(1, 2), (3, 4), (5, 6), (7, 8)]
    D = Diagrams()
    out = {}
    states = {}
    for k in (2, 3):
        st = seed_state(D, 8, Hs[k])
        last, rec = trace(D, st, record)
        states[k] = last
        out['T%d' % k] = rec
    # explicit cross-check of the four prices on T2
    names = list(range(1, 9))
    H = Hs[2]
    price = Q(1)
    for j, (a, b) in enumerate(record):
        part = explicit_menu(names, H)
        price *= explicit_price(part, a, b)
        if j < 3:
            names, H = explicit_pay(names, H, a, b, list(range(9 + 6 * j, 15 + 6 * j)))
    assert str(price) == out['T2']['price']
    s2, s3 = states[2], states[3]
    issues = [list(range(9 + 6 * j, 15 + 6 * j)) for j in range(4)]
    prod_even = 1
    for W in issues:
        prod_even = D.AND(prod_even, D.even_mixed(W))
    out['T2_is_four_separate_mixed_even_sixes'] = s2.f == prod_even
    partners, eligible = s2.menu()
    def issue_of(v):
        return (v - 9) // 6
    out['T2_final_offers'] = sum(len(x) for x in partners.values()) // 2
    out['T2_final_offers_all_inside_one_six'] = all(issue_of(u) == issue_of(v) for u in partners for v in partners[u])
    out['T2_final_least'] = list(s2.least())
    out['T3_final_least'] = list(s3.least())
    out['T2_inside_T3'] = D.AND(s2.f, s3.f) == s2.f
    out['tables_differ'] = s2.f != s3.f
    # the rival supports two opposite and two equal initial pairs on the same record
    alt = D.AND(D.AND(D.even_mixed(issues[0]), D.even_mixed(issues[1])), D.AND(D.odd(issues[2]), D.odd(issues[3])))
    out['T3_contains_two_opposite_two_equal_product'] = D.AND(alt, s3.f) == alt
    out['T2_misses_that_product'] = D.AND(alt, s2.f) == 0
    # T3's table is exactly the union over its viable pair tuples (even, nonzero) of the sign products
    union = 0
    for alpha in product((0, 1), repeat=4):
        if sum(alpha) % 2 or not any(alpha):
            continue
        g = 1
        for W, t in zip(issues, alpha):
            g = D.AND(g, D.even_mixed(W) if t else D.odd(W))
        union = D.OR(union, g)
    out['T3_is_union_over_its_seven_viable_tuples'] = union == s3.f
    signs = pieces_signs(D, list(range(1, 9)), record, Q6)
    out['pieces'] = {str(k): v for k, v in signs.items()}
    out['flexible'] = sum(all(v) for v in signs.values())
    # every offer at the end is internal to one six, on both arms? (record the rival's)
    p3, e3 = s3.menu()
    out['T3_final_offers'] = sum(len(x) for x in p3.values()) // 2
    out['T3_final_cross_offers'] = sum(1 for u in p3 for v in p3[u] if u < v and issue_of(u) != issue_of(v))
    # only the all-opposite tuple is viable for T2 on the four pair cells at the seed
    viable = []
    for alpha in product((0, 1), repeat=4):
        cube = {w for w in range(256) if all((bit(w, a) ^ bit(w, b)) == t for (a, b), t in zip(PAIRS, alpha))}
        if cube <= Hs[2]:
            viable.append(''.join(map(str, alpha)))
    out['T2_viable_pair_tuples'] = viable
    # the same four doubles in any of the 24 orders (arrival by any order of these four payments)
    from itertools import permutations
    any_order = Q(0)
    for order in permutations(record):
        st = seed_state(D, 8, Hs[2])
        p = Q(1)
        for a, b in order:
            p *= st.price(a, b)
            if not p:
                break
            st, _ = st.pay(a, b, Q6)
        any_order += p
    out['T2_four_doubles_any_order'] = str(any_order)
    least_seq = {}
    for k in (2, 3):
        st = seed_state(D, 8, Hs[k])
        seq = [st.least()[0]]
        for a, b in record:
            st, _ = st.pay(a, b, Q6)
            seq.append(st.least()[0])
        least_seq['T%d' % k] = seq
    out['least_weight_after_each_double'] = least_seq
    viable3 = []
    for alpha in product((0, 1), repeat=4):
        cube = {w for w in range(256) if all((bit(w, a) ^ bit(w, b)) == t for (a, b), t in zip(PAIRS, alpha))}
        if cube <= Hs[3]:
            viable3.append(''.join(map(str, alpha)))
    out['T3_viable_pair_tuples'] = viable3
    return out


def cut_one_reading(Hs):
    """Least words, offers and tables of T0 and T1 after one first payment of each kind."""
    out = {}
    for q in (4, 6, 8):
        for a, b in [(1, 2), (1, 3)]:
            row = {}
            for k in (0, 1):
                names, H = explicit_pay(list(range(1, 9)), Hs[k], a, b, list(range(9, 9 + q)))
                least = {w for w in H if bin(w).count('1') == 3}
                part = explicit_menu(names, H)
                row['T%d' % k] = dict(missing=len(H), least_words=len(least),
                                      offers=sum(len(x) for x in part.values()) // 2,
                                      least_weight=min(bin(w).count('1') for w in H))
                row['_%d' % k] = (least, part, H)
            row['same_least_words'] = row['_0'][0] == row['_1'][0]
            row['same_offers'] = row['_0'][1] == row['_1'][1]
            row['same_table'] = row['_0'][2] == row['_1'][2]
            row.pop('_0'); row.pop('_1')
            out['q=%d first %s' % (q, [a, b])] = row
    return out


def run():
    Hs, seeds, comparison = seeds_part()
    return dict(seeds=seeds, comparison=comparison, cut_one=cut_one_reading(Hs),
                discriminator=discriminator(Hs), separation=separation(Hs),
                erasure=erasure(Hs), control=control(Hs))


if __name__ == '__main__':
    print(json.dumps(run(), indent=1, sort_keys=True))
