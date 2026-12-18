"""Referee R1: the history pairs inside J's groups that F does not tell apart: are their odd-rule tables equal?
(Same available names with the same holders is implied by equal labelled hank data; tables compared as count arrays.)
usage: python -B r1_j_untold.py OUT.json
"""
import sys, os, json
from collections import defaultdict
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *

ROOT = '/home/jscul/p-vs-np-contact-first/research'
O = {1, 3, 5, 7}; W0 = {0, 1, 3, 5, 7, 8}
ref = {}
for l in open(f'{ROOT}/THIRD-KNOT-20261218-001/referee-R1/out/hist4.jsonl'):
    r = json.loads(l)
    if len(r['pairs_hist']) == 4:
        ref[norm(r['pairs_hist'])] = (r['hank1'], r['hank2'])


def fsig(s):
    m, _ = Table(s, O).flip_menu()
    av = s.classes(True)
    out = set()
    for (i, j), (f, _) in m.items():
        if f:
            for x in av[i][1]:
                for y in av[j][1]:
                    if x != y:
                        out.add(tuple(sorted((x, y))))
    return frozenset(out)


res = {}
for rd in (0, 1):
    groups = defaultdict(list)
    for h, keys in ref.items():
        groups[keys[rd]].append(h)
    untold = []
    for g in groups.values():
        if len(g) < 2:
            continue
        sts = {h: replay(h) for h in g}
        sig = {h: fsig(sts[h]) for h in g}
        for a in range(len(g)):
            for b in range(a + 1, len(g)):
                A, B = g[a], g[b]
                if sig[A] != sig[B]:
                    continue
                sa, sb = sts[A], sts[B]
                same_av = sa.classes(True) == sb.classes(True)
                eq = {}
                for name, W in (('odd', O), ('W0', W0)):
                    ta, tb = Table(sa, W), Table(sb, W)
                    eq[name] = bool(same_av and ta.G.shape == tb.G.shape and np.array_equal(ta.G, tb.G))
                untold.append(dict(a=A, b=B, same_available_classes=same_av, odd_tables_equal=eq['odd'],
                                   W0_tables_equal=eq['W0'], spent_a=sa.classes(False), spent_b=sb.classes(False)))
    res[f'reading {rd + 1}'] = untold
json.dump(res, open(sys.argv[1], 'w'), indent=1, default=str)
print(json.dumps(res, indent=1, default=str))
