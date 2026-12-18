"""Step 0: the rule-parameter engine against the law's engine and against the count-vector engine."""
import os, sys, json
from functools import lru_cache
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'COMBINE-AGAIN-20261215-001'))
import words as law
import words_w as ww
from scan import law_state

sys.setrecursionlimit(100000)


def run(mod, pairs):
    h = mod.seed()
    for k, (x, y) in enumerate(pairs, 1):
        h = mod.pay(h, x, y, 9 + 6 * (k - 1))
        if not h:
            return None
    return h


def same(m1, h1, m2, h2):
    memo = {}

    def rec(a, b):
        if (a, b) in memo:
            return memo[(a, b)]
        if a <= 1 or b <= 1:
            r = (a == b)
        else:
            i, x, y = m1.nodes[a]
            j, u, v = m2.nodes[b]
            r = (i == j) and rec(x, u) and rec(y, v)
        memo[(a, b)] = r
        return r
    return rec(h1, h2)


def count_words(mod, h):
    """Number of missing words: a path that skips names leaves them free."""
    names = sorted(mod.labels(h))
    rank = {x: k for k, x in enumerate(names)}       # names below x in the descending order: rank[x]

    @lru_cache(maxsize=None)
    def c(n):
        if n == 0:
            return 0
        if n == 1:
            return 1
        i, a, b = mod.nodes[n]
        tot = 0
        for m in (a, b):
            if m == 0:
                continue
            if m == 1:
                tot += 2 ** rank[i]
            else:
                j = mod.nodes[m][0]
                tot += c(m) * 2 ** (rank[i] - rank[j] - 1)
        return tot
    top = mod.nodes[h][0]
    return c(h) * 2 ** (len(names) - 1 - rank[top])


W = os.environ.get('KEEP_W', '0,1,3,5,7,8')
A = [(1, 2), (3, 4), (5, 6), (7, 9), (8, 15)]
B = [(1, 2), (3, 4), (5, 6), (7, 15), (8, 9)]
out = dict(W=W)
if W == '0,1,3,5,7,8':
    out['equal_to_law'] = [same(law, run(law, p), ww, run(ww, p)) for p in ([(1, 2)], [(1, 2), (3, 9), (4, 15)], A, B)]
hA, hB = run(ww, A), run(ww, B)
out['A_equals_B_name_for_name'] = (hA == hB)
out['missing_words_A'] = count_words(ww, hA)
st = law_state(A)
out['count_vector_engine_A'] = st.words_missing(st.missing(frozenset(int(k) for k in W.split(','))))
print(json.dumps(out), flush=True)
