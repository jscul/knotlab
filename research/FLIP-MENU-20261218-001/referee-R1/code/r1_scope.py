"""Referee R1: scope checks with engine.py (own code).
(a) Every rule W passing the knot test on one eight-name knot (proper, nonempty, and forgetting one name leaves the rest
    unconstrained: W meets {m, m+1} for every m in 0..7): the exact flip menu at the seed, and on the 89 canonical W0/L1
    states through three births.
(b) The even rule on the 2,112 states: F equal to F under the odd rule, class pair for class pair.
(c) A counterexample search for F2: F's own canonical histories, exact F (count engine, odd rule) through FIVE births
    at cap 3 and cap 4, and rule S (spans) through DEEP births at caps 3, 4, 5, 6: any legal pair with different holders
    or at d >= 1.
usage: python -B r1_scope.py DEEP OUT.json
"""
import sys, os, json, time
from itertools import combinations
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *
from engine import _chi

DEEP = int(sys.argv[1])
O = {1, 3, 5, 7}; E = {0, 2, 4, 6, 8}; W0 = {0, 1, 3, 5, 7, 8}
t0 = time.time()
res = {}

rules = []
for r in range(1, 9):
    for W in combinations(range(9), r):
        if all(m in W or m + 1 in W for m in range(8)):
            rules.append(frozenset(W))
res['knot rules'] = len(rules)

# W0/L1 canonical states through four births
states = []


def visit_w0(s, depth):
    states.append(s)
    if len(s.pairs) == depth:
        return
    m, _ = Table(s, W0).flip_menu(want_l1=True)
    for x, y in canonical_children(s, lambda i, j: m[(i, j)][1]):
        visit_w0(s.copy().birth(x, y), depth)


visit_w0(St(3), 4)
small = [s for s in states if len(s.pairs) <= 3]
seed_nonempty = []
rows = []
for W in rules:
    nonempty = 0; far = 0; diff = 0
    for s in small:
        m, _ = Table(s, W).flip_menu()
        av = s.classes(True)
        g = knot_graph(s)
        legal = [(i, j) for (i, j), (f, _) in m.items() if f]
        nonempty += bool(legal)
        far += sum(1 for i, j in legal if dist(g, av[i][0], av[j][0]) >= 1)
        diff += sum(1 for i, j in legal if av[i][0] != av[j][0])
        if not s.pairs and legal:
            seed_nonempty.append(sorted(W))
    rows.append(dict(W=sorted(W), states_F_nonempty=nonempty, class_pairs_d_ge1=far, class_pairs_diff_holders=diff))
res['rules with F nonempty at the seed'] = seed_nonempty
res['rules with F nonempty at some of the 89 states'] = [r for r in rows if r['states_F_nonempty']]
print('(a)', round(time.time() - t0, 1), seed_nonempty, flush=True)

# (b) even rule vs odd rule
agree = 0; tot = 0
for s in states:
    mo, _ = Table(s, O).flip_menu()
    me, _ = Table(s, E).flip_menu()
    tot += 1
    agree += all(mo[k][0] == me[k][0] for k in mo)
res['even rule: states with F equal to the odd rule'] = [agree, tot]
print('(b)', agree, tot, round(time.time() - t0, 1), flush=True)


# (c) counterexample search
def s_classes(s):
    sp = Span(s)
    av = s.classes(True)
    key = [sp.canon(_chi(h)) for h, ns in av]
    return av, key


def search_exact(cap, depth):
    stat = Counter(); ex = []

    def visit(s):
        m, _ = Table(s, O).flip_menu()
        av = s.classes(True)
        _, key = s_classes(s)
        g = knot_graph(s)
        stat[f'states at {len(s.pairs)}'] += 1
        for (i, j), (f, _) in m.items():
            if f != (key[i] != 0 and key[i] == key[j]):
                stat['F != S'] += 1
            if f and (av[i][0] != av[j][0] or dist(g, av[i][0], av[j][0]) >= 1):
                stat['bad'] += 1
                if len(ex) < 5:
                    ex.append(dict(pairs=s.pairs, classes=[av[i][0], av[j][0]]))
        if len(s.pairs) == depth:
            return
        for x, y in canonical_children(s, lambda i, j: m[(i, j)][0]):
            visit(s.copy().birth(x, y))
    visit(St(cap))
    return dict(stat, examples=ex)


def search_s(cap, depth):
    stat = Counter(); ex = []

    def visit(s):
        av, key = s_classes(s)
        g = knot_graph(s)
        stat[f'states at {len(s.pairs)}'] += 1
        legal = lambda i, j: key[i] != 0 and key[i] == key[j]
        for i in range(len(av)):
            for j in range(i, len(av)):
                if i == j and len(av[i][1]) < 2:
                    continue
                if legal(i, j) and (av[i][0] != av[j][0] or dist(g, av[i][0], av[j][0]) >= 1):
                    stat['bad'] += 1
                    if len(ex) < 5:
                        ex.append(dict(pairs=s.pairs, classes=[av[i][0], av[j][0]]))
        if len(s.pairs) == depth:
            return
        for x, y in canonical_children(s, legal):
            visit(s.copy().birth(x, y))
    visit(St(cap))
    return dict(stat, examples=ex)


for cap in (3, 4):
    res[f'exact search cap {cap} through 5 births'] = search_exact(cap, 5)
    print('(c) exact', cap, res[f'exact search cap {cap} through 5 births'], round(time.time() - t0, 1), flush=True)
for cap in (3, 4, 5, 6):
    res[f'S search cap {cap} through {DEEP} births'] = search_s(cap, DEEP)
    print('(c) S', cap, res[f'S search cap {cap} through {DEEP} births'], round(time.time() - t0, 1), flush=True)
res['seconds'] = round(time.time() - t0, 1)
json.dump(res, open(sys.argv[2], 'w'), indent=1)
