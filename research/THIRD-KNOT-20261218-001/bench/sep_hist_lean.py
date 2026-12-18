"""sep_hist.py for births 4 and 5 with bounded memory: the diagram store is emptied for each three-birth subtree and
tables are compared by content hashes (blake2b of the reduced diagram).  Adds the parity code test of parity_code.py.
usage: python -B sep_hist_lean.py DEPTH [SAMPLE SEED]   (SAMPLE: that many three-birth subtrees, drawn with the seed)
"""
import sys, os, json, time, hashlib
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.setrecursionlimit(100000)
import variant as vt
from systems import hank_data
from sep_hist_lib import classes, nullspace_rows, lemma_a

DEPTH = int(sys.argv[1]) if len(sys.argv) > 1 else 5
CAP = 3
stats = {b: defaultdict(int) for b in range(4, DEPTH + 1)}
groups = {b: defaultdict(lambda: [defaultdict(list), set()]) for b in range(4, DEPTH + 1)}
lvl2 = defaultdict(int)
inc_ex = {}
t0 = time.time()


def H(x):
    return hashlib.blake2b(repr(x).encode(), digest_size=16).digest()


def legal_pairs(s, adj):
    for x, y in cands(s):
        yield x, y, bool(adj[x] >> y & 1)


def cands(s):
    cl = classes(s)
    for i in range(len(cl)):
        for j in range(i, len(cl)):
            na, nb = cl[i][1], cl[j][1]
            if i == j:
                if len(na) < 2:
                    continue
                yield na[0], na[1]
            else:
                yield na[0], nb[0]


def record(s, adj, single, memo):
    b = s.births
    live = sorted(s.live)
    L = len(live)
    deg = sum(bin(adj[v]).count('1') for v in live)
    complete = deg == L * (L - 1)
    la, la2 = lemma_a(s), lemma_a(s, strong=True)
    st = stats[b]
    st['states'] += 1
    st['complete'] += complete
    st['lemma_a'] += la
    st['lemma_a_but_incomplete'] += la and not complete
    st['lemma_a_strong'] += la2
    st['lemma_a_strong_but_incomplete'] += la2 and not complete
    st['illegal_name_pairs'] += (L * (L - 1) - deg) // 2
    st['one_letter'] += bool(single)
    st['empty_menu'] += deg == 0
    cols = []
    for nm, hs in s.holders.items():
        if nm not in s.live:
            cols.append(sum(1 << v for v in hs))
    lam = nullspace_rows(b + 1, cols)
    c = len(lam)
    st[f'code_dim_{min(c, 3)}'] += 1
    st['c>=2 but incomplete'] += c >= 2 and not complete
    if c == 1:
        side = {v: bin(lam[0] & sum(1 << k for k in s.holders[v])).count('1') % 2 for v in live}
        st['c1 pairs'] += L * (L - 1) // 2
        st['c1 pairs off the side rule'] += sum(1 for x in live for y in live if x < y and bool(adj[x] >> y & 1) != (side[x] == side[y]))
    if not complete and b not in inc_ex:
        inc_ex[b] = dict(pairs=s.pairs, illegal=(L * (L - 1) - deg) // 2, code_dim=c)
    key = H(hank_data(b + 1, {nm: tuple(h) for nm, h in s.holders.items()}, s.live))
    g = groups[b][key]
    g[0][vt.content_hash(s.h, memo)].append(s.pairs)
    g[1].add(H(tuple(adj[v] for v in live)))


def dfs(s, memo):
    adj, single = s.menu()
    if s.births >= 4:
        record(s, adj, single, memo)
    if s.births == DEPTH:
        return
    for x, y, l1 in legal_pairs(s, adj):
        if s.births >= 3:
            nxt = s.copy().birth(x, y)
            spends = sum(len(s.holders[v]) + 1 >= CAP for v in (x, y))
            lvl2[(s.births, spends, l1, bool(nxt.h))] += 1
            if l1:
                dfs(nxt, memo)
        elif l1:
            dfs(s.copy().birth(x, y), memo)


def report(final):
    for b in range(4, DEPTH + 1):
        gs = groups[b]
        multi = [g for g in gs.values() if sum(len(v) for v in g[0].values()) > 1]
        tsep = [g for g in multi if len(g[0]) > 1]
        msep = [g for g in multi if len(g[1]) > 1]
        ex = [list(tsep[0][0].values())[k][0] for k in range(2)] if tsep else None
        print(json.dumps(dict(test='a-hist' if final else 'a-hist partial', subtrees_done=done[0], cap=CAP, births=b, knots=b + 1, **stats[b], groups=len(gs),
                              groups_with_two_or_more=len(multi),
                              histories_in_them=sum(sum(len(v) for v in g[0].values()) for g in multi),
                              table_separating_groups=len(tsep), menu_separating_groups=len(msep),
                              example=[ex[0], ex[1]] if ex else None, incomplete_example=inc_ex.get(b),
                              seconds=round(time.time() - t0, 1))), flush=True)


done = [0]
# the three-birth states, then each subtree in a fresh store
roots = []


def collect(s):
    if s.births == 3:
        roots.append(list(s.pairs)); return
    adj, _ = s.menu()
    for x, y, l1 in legal_pairs(s, adj):
        if l1:
            collect(s.copy().birth(x, y))


collect(vt.State(cap=CAP))
if len(sys.argv) > 3:
    import random
    k, sd = int(sys.argv[2]), int(sys.argv[3])
    pick = sorted(random.Random(sd).sample(range(len(roots)), k))
    print(json.dumps(dict(sample=f'{k} of {len(roots)} three-birth subtrees, seed {sd}', subtrees=pick)), flush=True)
    roots = [roots[i] for i in pick]
for n, pairs in enumerate(roots):
    vt.reset()
    s = vt.State(cap=CAP)
    for x, y in pairs:
        s.birth(x, y)
    dfs(s, {})
    done[0] += 1
    if n % 4 == 3:
        report(False)
    if n % 5 == 0:
        print(json.dumps(dict(progress=n, of=len(roots), seconds=round(time.time() - t0, 1))), flush=True)
report(True)
print(json.dumps(dict(test='b', cap=CAP, note='births made from states with 3 and 4 births',
                      L1_vs_L2={f'from {k[0]} births, spends {k[1]}, L1 {int(k[2])}, L2 {int(k[3])}': v
                                for k, v in sorted(lvl2.items())})), flush=True)
