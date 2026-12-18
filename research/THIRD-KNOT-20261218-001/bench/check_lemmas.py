"""Lemmas A (strong form) and B against the exact menu on every variant history through DEPTH births (a check of two
proved statements; a state where a condition holds and the menu is incomplete would refute one)."""
import sys, os, json
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.setrecursionlimit(100000)
import variant as vt
from sep_hist_lib import classes, lemma_a, rich_checks

DEPTH = int(sys.argv[1]) if len(sys.argv) > 1 else 4
tab = defaultdict(int)


def visit(s):
    adj, _ = s.menu()
    live = sorted(s.live)
    L = len(live)
    complete = sum(bin(adj[v]).count('1') for v in live) == L * (L - 1)
    a, b = lemma_a(s, strong=True), rich_checks(s) >= 2
    tab[(s.births, 'states')] += 1
    tab[(s.births, 'complete')] += complete
    tab[(s.births, 'A')] += a
    tab[(s.births, 'B')] += b
    tab[(s.births, 'A or B')] += a or b
    tab[(s.births, 'A but incomplete')] += a and not complete
    tab[(s.births, 'B but incomplete')] += b and not complete
    if s.births == DEPTH:
        return
    for x, y in [(c[1][0], c[1][1]) for c in classes(s) if len(c[1]) > 1] + \
            [(p[1][0], q[1][0]) for i, p in enumerate(classes(s)) for q in classes(s)[i + 1:]]:
        if adj[x] >> y & 1:
            visit(s.copy().birth(x, y))


visit(vt.State(cap=3))
print(json.dumps({f'{k[0]} births: {k[1]}': v for k, v in sorted(tab.items())}))
