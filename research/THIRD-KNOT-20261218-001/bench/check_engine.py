"""Engine checks (not evidence): variant.py against the law's own words.py, and against the count-vector engine.

1. CAP = 2: on every law history through DEPTH births (one per sequence of issuing knots, lowest names taken, legal by
   words.py's menu) the table is words.py's table (same reduced diagram) and the menu is words.py's menu.
2. CAP = 3 on the same histories (no name is taken twice): projecting the two-holder names out of the variant's table
   gives the law's table.
3. CAP = 3 on variant histories (legal by the L1 menu) through VDEPTH births: the table equals the count-vector engine's
   (systems.py) in its number of missing words and at sampled words.
usage: python -B check_engine.py [DEPTH] [VDEPTH] [VSAMPLE]   (VSAMPLE: check only that many variant states, seed 3)
"""
import sys, os, random, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'research', 'COMBINE-AGAIN-20261215-001'))
sys.setrecursionlimit(100000)
import words as law
import variant as vt
from systems import System

DEPTH = int(sys.argv[1]) if len(sys.argv) > 1 else 4
VDEPTH = int(sys.argv[2]) if len(sys.argv) > 2 else 3
canon_ids = {}


def canon(store, n, memo):
    if n < 2:
        return n
    if n in memo:
        return memo[n]
    i, a, b = store[n]
    key = (i, canon(store, a, memo), canon(store, b, memo))
    r = canon_ids.setdefault(key, len(canon_ids) + 2)
    memo[n] = r
    return r


law_memo, vt_memo = {}, {}


def same(hl, hv):
    return canon(law.nodes, hl, law_memo) == canon(vt.nodes, hv, vt_memo)


def law_histories(depth):
    """(pairs, law root) for every law history through depth births, one per sequence of issuing knots."""
    out = []

    def rec(h, pairs):
        out.append((list(pairs), h))
        if len(pairs) == depth:
            return
        live = sorted(law.labels(h))
        adj = law.menu(h)[0]
        by = {}
        for v in live:
            by.setdefault(law.issue(v), []).append(v)
        ks = sorted(by)
        k = len(pairs) + 1
        for i in ks:
            for j in ks:
                if j < i:
                    continue
                if i == j:
                    if len(by[i]) < 2:
                        continue
                    x, y = by[i][0], by[i][1]
                else:
                    x, y = by[i][0], by[j][0]
                if adj[x] >> y & 1:
                    nxt = law.pay(h, x, y, 9 + 6 * (k - 1))
                    assert nxt
                    rec(nxt, pairs + [(x, y)])
    rec(law.seed(), [])
    return out


t0 = time.time()
hs = law_histories(DEPTH) if DEPTH >= 0 else []
bad1 = bad_menu = bad2 = 0
for pairs, hl in hs:
    s2 = vt.State(cap=2)
    s3 = vt.State(cap=3)
    for x, y in pairs:
        s2.birth(x, y)
        s3.birth(x, y)
    if not same(hl, s2.h):
        bad1 += 1
    live = sorted(law.labels(hl))
    assert sorted(s2.live) == live
    adj_l = law.menu(hl)[0]
    adj_v, single = s2.menu()
    if any(adj_l[v] != adj_v[v] for v in live) or single:
        bad_menu += 1
    # projection of the two-holder names
    h = s3.h
    for v in sorted(s3.live):
        if len(s3.holders[v]) == 2:
            h = vt.forall(h, v)
    if not same(hl, h):
        bad2 += 1
print(json.dumps(dict(check='cap 2 = words.py; cap 3 projected = words.py', depth=DEPTH, histories=len(hs),
                      table_mismatch=bad1, menu_mismatch=bad_menu, projection_mismatch=bad2,
                      seconds=round(time.time() - t0, 1))), flush=True)

# 3. variant histories against the count-vector engine
rng = random.Random(7)


def system_of(s):
    holders = {}
    for nm, hl in s.holders.items():
        holders[nm] = tuple(hl)
    return System(s.births + 1, holders, s.live)


def classes(s):
    by = {}
    for v in sorted(s.live):
        by.setdefault(tuple(s.holders[v]), []).append(v)
    return by


def vhist(depth):
    out = []

    def rec(s):
        out.append(s)
        if s.births == depth:
            return
        adj, _ = s.menu()
        cl = sorted(classes(s).items())
        for a in range(len(cl)):
            for b in range(a, len(cl)):
                na, nb = cl[a][1], cl[b][1]
                if a == b:
                    if len(na) < 2:
                        continue
                    x, y = na[0], na[1]
                else:
                    x, y = na[0], nb[0]
                if adj[x] >> y & 1:
                    rec(s.copy().birth(x, y))
    rec(vt.State(cap=3))
    return out


t0 = time.time()
vs = vhist(VDEPTH)
if len(sys.argv) > 3:
    vs = random.Random(3).sample(vs, min(int(sys.argv[3]), len(vs)))
bad3 = bad_count = bad_menu3 = bad_single = 0
checked_words = 0
for s in vs:
    sy = system_of(s)
    lg, sg = sy.legal()
    adj, single = s.menu()
    cl_of = {}
    for c, (hs, nms) in enumerate(sy.aclasses):
        for nm in nms:
            cl_of[nm] = c
    for x in s.live:
        if bool(single >> x & 1) != sg[cl_of[x]]:
            bad_single += 1
        for y in s.live:
            if x < y:
                a, b = sorted((cl_of[x], cl_of[y]))
                if bool(adj[x] >> y & 1) != lg[a, b]:
                    bad_menu3 += 1
    nv = vt.count_words(s.h, s.live)
    if nv != sy.words_missing():
        bad_count += 1
    live = sorted(s.live)
    for _ in range(40):
        word = {v: rng.randint(0, 1) for v in live}
        marked = tuple(sorted(word.items(), reverse=True))
        inb = vt.fixes(s.h, marked) == 1
        if inb != sy.missing_word(word):
            bad3 += 1
        checked_words += 1
print(json.dumps(dict(check='cap 3 BDD = count-vector engine', vdepth=VDEPTH, histories=len(vs), count_mismatch=bad_count, menu_mismatch=bad_menu3, single_mismatch=bad_single,
                      word_mismatch=bad3, words_checked=checked_words, seconds=round(time.time() - t0, 1))), flush=True)
