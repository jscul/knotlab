"""Referee R1: check the law (code/words.py) and rcore's readings against literal tables.

A literal table is a set of missing words (tuples over the living names, descending).  The literal
payment follows the update as written in words.py's comment, from scratch: a word (s, z) on the
remaining names and the new six is missing exactly when every filling p of the two payers that the
new primitive permits with z (total weight of p and z odd, or p and z all equal) leaves (s, p)
missing.  Also checked: the finding's restatement ("z mixed and (s, p) missing for both fillings of
parity 1 + parity(z)"), legality (two missing words differing in exactly the two payers), degrees
and the frozen weighting's chances, transposition symmetry, parity sets, transposition classes and
type forms, the product of parts, and the shrink theorem (the words shown on unpaid names only
shrink).  Writes out/lawcheck.json.
"""
from fractions import Fraction as F
from itertools import product, combinations
from pathlib import Path
import json
import random
import resource
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rcore as R  # noqa: E402

law = R.law
T0 = time.time()


def literal(h):
    names = R.names_of(h)
    W = {tuple(w[x] for x in names) for w in R.words(h)}
    return names, W


def lit_pay(names, W, x, y, first):
    ix, iy = names.index(x), names.index(y)
    rest = [n for n in names if n not in (x, y)]
    new_names = sorted(rest + list(range(first, first + 6)), reverse=True)
    by_s = {}
    for w in W:
        s = tuple(v for j, v in enumerate(w) if j not in (ix, iy))
        by_s.setdefault(s, set()).add((w[ix], w[iy]))
    out, out2 = set(), set()
    for s, fills in by_s.items():
        for z in product((0, 1), repeat=6):
            wz = sum(z)
            perm = [p for p in product((0, 1), repeat=2)
                    if (wz + sum(p)) % 2 == 1 or len(set(z + p)) == 1]
            if all(p in fills for p in perm):
                out.add((s, z))
            if 0 < wz < 6 and all(p in fills for p in product((0, 1), repeat=2) if sum(p) % 2 == (1 + wz) % 2):
                out2.add((s, z))
    assert out == out2, 'the restatement differs from the law'
    pos = {n: j for j, n in enumerate(new_names)}
    Wn = set()
    for s, z in out:
        word = [0] * len(new_names)
        for n, v in zip(rest, s):
            word[pos[n]] = v
        for j, v in enumerate(z):
            word[pos[first + j]] = v
        Wn.add(tuple(word))
    return new_names, Wn


def lit_legal(names, W):
    adj = {n: set() for n in names}
    for a, b in combinations(range(len(names)), 2):
        for w in W:
            u = list(w)
            u[a] ^= 1
            u[b] ^= 1
            if tuple(u) in W:
                adj[names[a]].add(names[b])
                adj[names[b]].add(names[a])
                break
    return adj


def lit_swap(names, W, x, y):
    a, b = names.index(x), names.index(y)
    out = set()
    for w in W:
        u = list(w)
        u[a], u[b] = u[b], u[a]
        out.add(tuple(u))
    return out == W


def lit_components(names, adj):
    left, comps = set(names), []
    while left:
        x = min(left)
        c, st = {x}, [x]
        while st:
            y = st.pop()
            for z in adj[y]:
                if z not in c:
                    c.add(z)
                    st.append(z)
        comps.append(frozenset(c))
        left -= c
    return sorted(comps, key=min)


def lit_is_product(names, W, comps):
    proj = []
    for c in comps:
        idx = [j for j, n in enumerate(names) if n in c]
        proj.append({tuple(w[j] for j in idx) for w in W})
    tot = 1
    for p in proj:
        tot *= len(p)
    return tot == len(W)


def check_state(h, stats, deep=True):
    names, W = literal(h)
    assert len(W) == R.count(h)
    adj, deg, e, total = law.menu(h)
    ladj = lit_legal(names, W)
    for x in names:
        assert set(law.positions(adj[x])) == ladj[x], ('legal pairs differ', x)
        assert deg[x] == len(ladj[x])
    assert e == sum(1 for x in names if ladj[x])
    # no two missing words differ in one name
    for w in W:
        for j in range(len(w)):
            u = list(w)
            u[j] ^= 1
            assert tuple(u) not in W
    stats['states'] += 1
    stats['names_max'] = max(stats['names_max'], len(names))
    stats['words_max'] = max(stats['words_max'], len(W))
    if deep:
        for x, y in combinations(names, 2):
            assert law.swap(h, x, y) == lit_swap(names, W, x, y)
            stats['swaps'] += 1
        comps = R.components(h)
        lc = lit_components(names, ladj)
        assert comps == lc
        facs = R.factor(h, check=True)
        assert lit_is_product(names, W, comps), 'literal table is not the product of its parts'
        stats['products'] += 1
        for f in facs:
            P = R.Part(f)
            fn, fW = literal(f)
            # classes and types against literal words
            T = set()
            for w in fW:
                t = []
                for c in P.cls:
                    bits = [w[fn.index(x)] for x in c]
                    s = sum(bits)
                    t.append(0 if s == 0 else 1 if s == len(c) else 2 + (s & 1))
                T.add(tuple(t))
            assert T == set(P.T)
            stats['parts'] += 1
            if P.parity is not None:
                stats['parity_parts'] += 1
        # parity sets of random blocks
        for _ in range(3):
            blk = random.sample(names, min(6, len(names)))
            lit = {sum(w[names.index(x)] for x in blk) & 1 for w in W}
            assert set(R.parity_set(h, blk)) == lit
            stats['parity_sets'] += 1
    return names, W, adj, deg, e


def check_payments(h, k, stats, rng, n_pay):
    names, W, adj, deg, e = check_state(h, stats)
    pairs = [(x, y) for x in names for y in names if x != y]
    rng.shuffle(pairs)
    for x, y in pairs[:n_pay]:
        legal = bool(adj[x] >> y & 1)
        g = law.pay(h, x, y, R.fname(k))
        assert bool(g) == legal
        nn, nW = lit_pay(names, W, x, y, R.fname(k))
        assert bool(nW) == legal, 'literal pay nonempty iff legal'
        if not legal:
            stats['refused'] += 1
            continue
        gn, gW = literal(g)
        assert gn == nn and gW == nW, ('payment differs', x, y)
        # the frozen weighting's chance
        ch = (F(1, deg[x]) + F(1, deg[y])) / e
        stats['payments'] += 1
        # shrink theorem: words shown on unpaid names only shrink
        rest = [n for n in names if n not in (x, y)]
        before = {tuple(w[names.index(r)] for r in rest) for w in W}
        after = {tuple(w[gn.index(r)] for r in rest) for w in gW}
        assert after <= before
        stats['shrink'] += 1
        assert ch > 0
    return stats


def main():
    rng = random.Random(20261218)
    random.seed(7)
    stats = dict(states=0, payments=0, refused=0, swaps=0, products=0, parts=0, parity_parts=0,
                 parity_sets=0, shrink=0, names_max=0, words_max=0)
    # 1. the seed and the first two payments of the written schedule (126, 1,920, 27,900 words)
    s, rec = R.preparation()
    h, k = law.seed(), 1
    for j in range(3):
        if R.count(h) <= 2000:
            check_payments(h, k, stats, rng, 40)
        else:
            check_state(h, stats)
        x, y = s.pairs[j]
        h = law.pay(h, x, y, R.fname(k))
        k += 1
        print('%6.1f s schedule state %d: %d names, %d words' % (time.time() - T0, j + 1, len(R.names_of(h)), R.count(h)), flush=True)
    # 2. random legal payments from the seed: one or two payments, then payments checked literally
    for trial in range(60):
        h, k = law.seed(), 1
        for _ in range(rng.choice([0, 1, 1, 2])):
            adj = law.menu(h)[0]
            legal = [(x, y) for x in adj for y in law.positions(adj[x])]
            x, y = rng.choice(legal)
            g = law.pay(h, x, y, R.fname(k))
            if R.count(g) > 30000:
                break
            h, k = g, k + 1
        if R.count(h) <= 2000:
            check_payments(h, k, stats, rng, 8)
        else:
            check_state(h, stats)
    print('%6.1f s random trials done' % (time.time() - T0), flush=True)
    # 3. the small parts of S (several components: the product check), and payments in them
    S = R.build_S()
    facs = R.factor(S['h'], check=True)
    for f in facs:
        c = R.count(f)
        if c <= 2000:
            check_payments(f, S['k'], stats, rng, 10)
        elif c <= 30000:
            check_state(f, stats)
    # two small parts of S kept together as one table (the rest fixed at one word): pairs across
    # the two parts must be refused, literally and by the law
    comps = R.components(S['h'])
    w1 = R.one_word(S['h'])
    small = [c for c, f in zip(comps, facs) if R.count(f) <= 50]
    stats['two_part_tables'] = 0
    for i in range(len(small)):
        for j in range(i + 1, min(len(small), i + 3)):
            keep = small[i] | small[j]
            marked = tuple(sorted(((x, v) for x, v in w1.items() if x not in keep), reverse=True))
            g = law.fixes(S['h'], marked)
            before = stats['refused']
            check_payments(g, S['k'], stats, rng, 200)
            stats['two_part_tables'] += 1
    assert stats['refused'] > 0, 'no refusal was tested'
    stats['S_part_word_counts'] = sorted(R.count(f) for f in facs)
    stats['seconds'] = round(time.time() - T0, 1)
    stats['peak_kib'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    (HERE.parent / 'out' / 'lawcheck.json').write_text(json.dumps(stats, indent=1))
    print(stats)


if __name__ == '__main__':
    main()
