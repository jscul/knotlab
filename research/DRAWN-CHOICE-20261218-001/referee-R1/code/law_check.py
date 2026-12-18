"""Referee R1: check the law module words.py against literal tables of missing words.

The literal law (from the records' definition, FOUR-RECEIVERS turnover.md, "The law"): the seed
misses the words on names 1..8 with two, four or six ones.  A payment of living x, y issues six
fresh names; (s, z) is missing afterwards exactly when z is mixed and (s, p) was missing for both
fillings p of (x, y) of parity 1 + parity(z); it is legal when some word is missing afterwards.

Words are kept literally as integers (bit k = the k-th living name in increasing order).
Compared with words.py: the whole set of missing words; for every pair, legality by the literal
update for every pair at states with at most 16 names, and at larger states by the literal update
on 12 drawn pairs plus, for every pair, the criterion "two missing words differ exactly at x, y"
(equivalent to a nonempty update, since mixed sixes of both parities exist); the degrees and the
eligible count.  States: the seed, every pair paid at the seed, the actual preparation's first
three payments, and 6 random legal routes of 3 payments (seed 20261218).
Writes referee-R1/out/law_check.json.
"""
from itertools import combinations, product
import json
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402

law = core.law
OUT = Path(__file__).resolve().parent.parent / 'out' / 'law_check.json'
MIXED6 = [z for z in range(64) if 0 < bin(z).count('1') < 6]
T0 = time.time()


def lit_seed():
    names = list(range(1, 9))
    W = {w for w in range(256) if bin(w).count('1') in (2, 4, 6)}
    return names, W


def lit_pay(names, W, x, y, first):
    """Literal update.  Returns the new names (increasing) and the new word set."""
    ix, iy = names.index(x), names.index(y)
    rest = [n for k, n in enumerate(names) if k not in (ix, iy)]
    keep = [k for k in range(len(names)) if k not in (ix, iy)]
    fill = {}
    for w in W:
        sk = 0
        for j, k in enumerate(keep):
            sk |= ((w >> k) & 1) << j
        fill.setdefault(sk, set()).add(((w >> ix) & 1, (w >> iy) & 1))
    P = {0: {(0, 1), (1, 0)}, 1: {(0, 0), (1, 1)}}
    W2 = set()
    r = len(rest)
    for sk, f in fill.items():
        for z in MIXED6:
            if P[bin(z).count('1') % 2] <= f:
                W2.add(sk | (z << r))     # fresh names are larger than every living name
    return rest + list(range(first, first + 6)), W2


def diagram_words(h, names):
    pos = {n: k for k, n in enumerate(names)}
    out = set()
    st = [(h, 0)]
    while st:
        n, acc = st.pop()
        if n == 0:
            continue
        if n == 1:
            out.add(acc)
            continue
        i, a, b = law.nodes[n]
        st.append((a, acc))
        st.append((b, acc | (1 << pos[i])))
    return out


def lit_legal_all(names, W, full):
    legal = {}
    for x, y in combinations(names, 2):
        if full:
            legal[(x, y)] = bool(lit_pay(names, W, x, y, 10 ** 6)[1])
        else:
            m = (1 << names.index(x)) | (1 << names.index(y))
            legal[(x, y)] = any((w ^ m) in W for w in W)
    return legal


def compare(h, names, W, tag, res, rng):
    full = len(names) <= 16
    ok_words = diagram_words(h, names) == W
    adj, deg, e, total = law.menu(h)
    legal = lit_legal_all(names, W, full)
    ok_legal = all(bool(adj[x] >> y & 1) == v for (x, y), v in legal.items())
    ldeg = {n: sum(legal[tuple(sorted((n, m)))] for m in names if m != n) for n in names}
    ok_deg = all(deg[n] == ldeg[n] for n in names) and e == sum(ldeg[n] > 0 for n in names)
    ok_sample = True
    if not full:
        for x, y in rng.sample(list(legal), 12):
            n2, W2 = lit_pay(names, W, x, y, 10 ** 6)
            ok_sample &= bool(W2) == legal[(x, y)]
    res.append(dict(state=tag, names=len(names), missing=len(W), words_equal=ok_words,
                    legality_equal=ok_legal and ok_sample, legality_by_full_update=full, degrees_equal=ok_deg,
                    legal_pairs=sum(legal.values()), seconds=round(time.time() - T0, 1)))
    print(res[-1], flush=True)


def advance(names, W, h, x, y, first):
    n2, W2 = lit_pay(names, W, x, y, first)
    h2 = law.pay(h, x, y, first)
    return n2, W2, h2


def main():
    rng = random.Random(20261218)
    res = []
    names, W = lit_seed()
    h = law.seed()
    compare(h, names, W, 'seed', res, rng)
    every = []
    for (x, y) in combinations(names, 2):
        n2, W2, h2 = advance(names, W, h, x, y, 9)
        every.append(bool(h2) == bool(W2) and (not W2 or diagram_words(h2, n2) == W2))
    res.append(dict(state='every pair paid at the seed', pairs=len(every), words_equal=all(every)))
    sched = json.loads((core.ROOT / 'research/FOUR-RECEIVERS-20261216-001/collect.json').read_text())['history 1']['schedule']
    nm, Wl, hh = names, W, h
    for st in sched[:3]:
        nm, Wl, hh = advance(nm, Wl, hh, st['pair'][0], st['pair'][1], st['first'])
        compare(hh, nm, Wl, 'preparation after birth %d' % st['birth'], res, rng)
    for r in range(6):
        nm, Wl, hh, first = names, W, h, 9
        for step in range(3):
            adj = law.menu(hh)[0]
            pairs = [(x, y) for x, y in combinations(nm, 2) if adj[x] >> y & 1]
            x, y = rng.choice(pairs)
            nm, Wl, hh = advance(nm, Wl, hh, x, y, first)
            first += 6
            compare(hh, nm, Wl, 'random route %d after %d payments' % (r, step + 1), res, rng)
    allok = all(v for row in res for k, v in row.items() if k.endswith('equal'))
    out = dict(all_equal=allok, rows=res, seconds=round(time.time() - T0, 1))
    OUT.write_text(json.dumps(out, indent=1))
    print('all equal:', allok, 'states:', len(res), 'largest:', max(r.get('missing', 0) for r in res))


if __name__ == '__main__':
    main()
