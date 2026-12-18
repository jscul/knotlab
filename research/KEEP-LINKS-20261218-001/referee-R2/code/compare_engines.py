"""Name-for-name comparison of the study's engine (bench/words_w.py, rule from KEEP_W) with referee R2's engine,
along the study's own tapes (pairs read from bench/grow/<tag>_s<seed>.jsonl); under W0 also words_w against words.py.

usage: KEEP_W=0,1,3,5,7 python compare_engines.py <tag> <seeds e.g. 1,2,3,4>
At each state: their missing table, copied into my diagram, equals NOT(my allowed table); their legal name pairs
(words_w.menu) equal mine (OneApart per knot, mapped to names), pair by pair.
"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
STUDY = os.path.join(HERE, '..', '..')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(STUDY, 'bench'))
sys.setrecursionlimit(1000000)
import words_w as ww
from grow_r2 import Growth

W = sorted(ww.W)
tag, seeds = sys.argv[1], [int(s) for s in sys.argv[2].split(',')]
law = None
if W == [0, 1, 3, 5, 7, 8]:
    sys.path.insert(0, os.path.join(STUDY, '..', 'COMBINE-AGAIN-20261215-001'))
    import words as law


def convert(E, mod, h):
    memo = {}

    def rec(u):
        if u < 2:
            return u
        r = memo.get(u)
        if r is None:
            i, a, b = mod.nodes[u]
            r = E.mk(i, rec(a), rec(b))
            memo[u] = r
        return r
    return rec(h)


for seed in seeds:
    rows = [json.loads(l) for l in open(os.path.join(STUDY, 'bench', 'grow', f'{tag}_s{seed}.jsonl'))]
    pays = [tuple(r['pair']) for r in rows if 'pair' in r and 'names' in r]
    g = Growth(W)
    h = ww.seed()
    hl = law.seed() if law else None
    tab_bad = menu_bad = law_bad = 0
    pairs_checked = 0
    for k, p in enumerate([None] + pays):
        if k:
            x, y = p
            first = 9 + 6 * (k - 1)
            newA, fresh, a, b = g.pay(x, y)
            assert fresh[0] == first
            g.commit(newA, fresh, x, y, a, b)
            h = ww.pay(h, x, y, first)
            if law:
                hl = law.pay(hl, x, y, first)
        E = g.E
        if convert(E, ww, h) != E.NOT(g.A):
            tab_bad += 1
        if law and convert(E, law, hl) != convert(E, ww, h):
            law_bad += 1
        E.clear()
        legal = g.legal_knot_pairs()
        adj = ww.menu(h)[0]
        names = g.names()
        for i, u in enumerate(names):
            for v in names[i + 1:]:
                a, b = sorted((g.issuer[u], g.issuer[v]))
                pairs_checked += 1
                menu_bad += (((a, b) in legal) != bool(adj[u] >> v & 1))
    print(json.dumps(dict(W=W, tag=tag, seed=seed, payments=len(pays), states=len(pays) + 1, table_mismatches=tab_bad,
                          name_pairs_checked=pairs_checked, menu_pair_mismatches=menu_bad,
                          words_w_vs_words_py_mismatches=(law_bad if law else None))), flush=True)
