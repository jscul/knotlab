"""Cap 2: the referee engine against the law's own engine words.py (tables by count, menus name by name)."""
import sys
sys.path.insert(0, '/home/jscul/p-vs-np-contact-first/research/COMBINE-AGAIN-20261215-001')
sys.setrecursionlimit(100000)
import words as W
from functools import lru_cache
from eng import history_system

def count_paths(root):
    memo = {}
    def c(n):
        if n == 0: return 0
        if n == 1: return 1
        if n in memo: return memo[n]
        i, a, b = W.nodes[n]
        r = c(a) + c(b)
        memo[n] = r
        return r
    return c(root)

def walk(depth):
    out = []
    def rec(h, pairs):
        s = history_system(pairs, cap=2)
        # compare
        nm = s.n_missing()
        cp = count_paths(h)
        assert nm == cp, (pairs, nm, cp)
        adj, deg, elig, total = W.menu(h)
        live = sorted(adj)
        assert live == s.avail, (pairs, live, s.avail)
        em, ill, tot = s.menu()
        cl = s.classes(); cls_of = {n: A for A, ns in cl.items() for n in ns}
        for i in live:
            for j in live:
                if i < j:
                    A, B = sorted([cls_of[i], cls_of[j]])
                    assert bool(adj[i] >> j & 1) == em[(A, B)], (pairs, i, j)
        out.append(pairs)
        if len(pairs) == depth:
            return
        k = len(pairs) + 1
        first = 9 + 6 * (k - 1)
        # one history per pair of issuing knots (classes), lowest names
        for (A, B), ok in em.items():
            if not ok:
                continue
            if A == B:
                x, y = cl[A][0], cl[A][1]
            else:
                x, y = cl[A][0], cl[B][0]
            nxt = W.pay(h, max(x, y), min(x, y), first)
            rec(nxt, pairs + [(x, y)])
    rec(W.seed(), [])
    return out

if __name__ == '__main__':
    d = int(sys.argv[1])
    o = walk(d)
    print('law histories checked through', d, 'births:', len(o))
