"""Referee R1, own code: exact census of faithful stages on n names by a pruned depth-first search.

A stage is a set of triples of 0..n-1. States are all 2^n assignments (no flip reduction, to keep the check plain).
Faithful: some state allowed; every triple shows the three mixed classes; every triple that is not a knot shows the
one-colour class too. (A tie on a pair would remove two classes on every triple holding the pair, so it is covered.)
Pruning: adding a knot only removes states, so a missing mixed class, an empty state set, or a missing one-colour class
on a triple already decided "not a knot" can never be repaired.

For each faithful stage using every name: pair-joined or not; its redundant knots (implied by the other knots); its
largest self-implying set (what peeling non-redundant knots in any order leaves); whether some single-write order from
one knot, each later knot holding a pair held before it and not implied by those before it, exists (breadth-first
search over subsets, run on every pair-joined stage when FULL=1, else only where neither shortcut decides).
Usage: python census_ref.py N [full]
"""
from itertools import combinations, permutations
import json
import sys
import time

n = int(sys.argv[1])
FULL_BFS = len(sys.argv) > 2 and sys.argv[2] == 'full'
T = list(combinations(range(n), 3))
NT = len(T)
NS = 1 << n
ALL = (1 << NS) - 1


def mask(pred):
    m = 0
    for s in range(NS):
        if pred(s):
            m |= 1 << s
    return m


def bit(s, v):
    return (s >> v) & 1


NAE = []
CLS = []   # CLS[i][w]: w=0 one colour, 1: a=b!=c, 2: a=c!=b, 3: a!=b=c
for a, b, c in T:
    NAE.append(mask(lambda s: not (bit(s, a) == bit(s, b) == bit(s, c))))
    CLS.append([mask(lambda s: bit(s, a) == bit(s, b) == bit(s, c)),
                mask(lambda s: bit(s, a) == bit(s, b) != bit(s, c)),
                mask(lambda s: bit(s, a) == bit(s, c) != bit(s, b)),
                mask(lambda s: bit(s, a) != bit(s, b) == bit(s, c))])
MONO = [CLS[i][0] for i in range(NT)]
PAIRS = [frozenset(((a, b), (a, c), (b, c))) for a, b, c in T]

found = []   # (knot index tuple, sol mask)


def mixed_ok(sol):
    for j in range(NT):
        c = CLS[j]
        if not (sol & c[1] and sol & c[2] and sol & c[3]):
            return False
    return True


def dfs(i, sol, inc, exc):
    if i == NT:
        found.append((tuple(inc), sol))
        return
    # exclude triple i: it must keep its one-colour class (and later writes must keep it too)
    if sol & MONO[i]:
        exc.append(i)
        dfs(i + 1, sol, inc, exc)
        exc.pop()
    new = sol & NAE[i]
    if new and mixed_ok(new) and all(new & MONO[j] for j in exc):
        inc.append(i)
        dfs(i + 1, new, inc, exc)
        inc.pop()


def sol_of(K):
    s = ALL
    for k in K:
        s &= NAE[k]
    return s


def implied(sol, k):
    return not (sol & MONO[k])


def joined(K):
    K = list(K)
    if not K:
        return False
    seen = {K[0]}
    stack = [K[0]]
    while stack:
        i = stack.pop()
        for j in K:
            if j not in seen and PAIRS[i] & PAIRS[j]:
                seen.add(j)
                stack.append(j)
    return len(seen) == len(K)


def redundant(K):
    return [k for k in K if implied(sol_of([x for x in K if x != k]), k)]


def largest_self_implying(K):
    cur = list(K)
    changed = True
    while changed:
        changed = False
        for k in list(cur):
            rest = [x for x in cur if x != k]
            if not implied(sol_of(rest), k):
                cur = rest
                changed = True
                break
    return cur


def pair_order(K):
    """Return one order (list) if a single-write pair order exists, else None."""
    K = list(K)
    m = len(K)
    full = (1 << m) - 1
    sols = {}

    def sm(msk):
        if msk not in sols:
            sols[msk] = sol_of([K[j] for j in range(m) if msk >> j & 1])
        return sols[msk]

    parent = {}
    frontier = []
    for j in range(m):
        parent[1 << j] = (None, j)
        frontier.append(1 << j)
    while frontier:
        new = []
        for msk in frontier:
            held = set()
            for j in range(m):
                if msk >> j & 1:
                    held |= PAIRS[K[j]]
            s = sm(msk)
            for j in range(m):
                if msk >> j & 1 or not (PAIRS[K[j]] & held) or implied(s, K[j]):
                    continue
                m2 = msk | (1 << j)
                if m2 not in parent:
                    parent[m2] = (msk, j)
                    new.append(m2)
        frontier = new
    if full not in parent:
        return None
    order = []
    cur = full
    while cur is not None:
        prev, j = parent[cur]
        order.append(K[j])
        cur = prev
    return order[::-1]


def faithful_direct(K):
    s = sol_of(K)
    if not s:
        return False
    Ks = set(K)
    for j in range(NT):
        c = CLS[j]
        if not (s & c[1] and s & c[2] and s & c[3]):
            return False
        if j not in Ks and not s & c[0]:
            return False
    return True


def canon(K):
    best = None
    for p in permutations(range(n)):
        key = tuple(sorted(tuple(sorted(p[v] for v in T[i])) for i in K))
        if best is None or key < best:
            best = key
    return best


t0 = time.time()
dfs(0, ALL, [], [])
t_dfs = time.time() - t0
every = [(K, s) for K, s in found if len({v for k in K for v in T[k]}) == n]
res = {'n': n, 'faithful_all_name_sets': len(found), 'faithful_using_every_name': len(every), 'dfs_seconds': round(t_dfs, 1)}
nj = 0
no_order = []
with_red = 0
red_ge2_noself = 0
checked_orders = 0
lemma0 = {}
for K, s in found:
    lemma0.setdefault(s, []).append(K)
res['lemma0_states_fix_knots'] = all(len(v) == 1 for v in lemma0.values())
for K, s in every:
    if not joined(K):
        continue
    nj += 1
    r = redundant(K)
    if r:
        with_red += 1
    M = largest_self_implying(K)
    if M:
        has = False
    elif len(r) <= 1 and not FULL_BFS:
        has = True
    else:
        if len(r) >= 2:
            red_ge2_noself += 1
        o = pair_order(K)
        has = o is not None
        if has:
            checked_orders += 1
            # independent check of Lemma 2 on the found order: every prefix faithful
            assert all(faithful_direct(o[:i]) for i in range(1, len(o) + 1)), (K, o)
    if FULL_BFS:
        o = pair_order(K)
        assert (o is not None) == has, (K, M, r)
    if not has:
        no_order.append((K, M))
res['pair_joined'] = nj
res['pair_joined_with_redundant_knot'] = with_red
res['pair_joined_ge2_redundant_no_self_implying'] = red_ge2_noself
res['joined_without_order'] = len(no_order)
res['joined_without_order_with_self_implying_set'] = sum(1 for K, M in no_order if M)
res['joined_without_order_without_self_implying_set'] = sum(1 for K, M in no_order if not M)
if n <= 7:
    classes = {}
    for K, M in no_order:
        c = canon(K)
        classes.setdefault(c, 0)
        classes[c] += 1
    res['no_order_up_to_renaming'] = len(classes)
    res['no_order_classes'] = [[list(map(list, c)), cnt] for c, cnt in list(classes.items())[:10]]
    msets = {}
    for K, M in no_order:
        if M:
            c = canon(M)
            msets[c] = msets.get(c, 0) + 1
    res['largest_self_implying_set_classes'] = [[list(map(list, c)), cnt] for c, cnt in msets.items()]
res['seconds'] = round(time.time() - t0, 1)
print(json.dumps(res))
