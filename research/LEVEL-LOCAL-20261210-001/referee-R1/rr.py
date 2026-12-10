"""Referee R1's own readers for LEVEL-LOCAL-20261210-001 (written independently; imports none of the authors' modules).

A knot on names (a, b, c) allows the six words on its names that are not all equal (clauses a|b|c and -a|-b|-c).
The stage at N names: the start knots plus the longest prefix of accepted knots whose names number at most N.
The words a set W takes: enumerated by depth-first branching on W's names in order, with one SAT call per branch that
leaves the last witness (Glucose 4, not the authors' CaDiCaL), after peeling knots that hold a name outside W that no
other remaining knot holds (such a knot never removes a word on the other names, so the peel is exact).
"""
from collections import defaultdict
from math import log2
import gzip
import json

from pysat.solvers import Solver

LK = 'research/LATE-KINDS-20261209-001'


def load(tag):
    h = json.loads(gzip.open(f'{LK}/histories/{tag}.json.gz').read())
    return [tuple(sorted(k)) for k in h['start']], [tuple(sorted(k)) for k in h['accepted']]


def stage(start, acc, N):
    """(knots, births): start plus the accepted knots up to (not including) the first that would bring the names past N."""
    names = set()
    for k in start:
        names.update(k)
    for i, k in enumerate(acc):
        if len(names | set(k)) > N:
            return list(start) + list(acc[:i]), i
        names.update(k)
    return None, None


def peel(knots, W):
    Ws = set(W)
    cnt = defaultdict(int)
    for k in knots:
        for v in k:
            cnt[v] += 1
    alive = [True] * len(knots)
    by = defaultdict(list)
    for i, k in enumerate(knots):
        for v in k:
            by[v].append(i)
    stack = [v for v, c in cnt.items() if c == 1 and v not in Ws]
    while stack:
        v = stack.pop()
        if cnt[v] != 1:
            continue
        for i in by[v]:
            if alive[i]:
                alive[i] = False
                for u in knots[i]:
                    cnt[u] -= 1
                    if cnt[u] == 1 and u not in Ws:
                        stack.append(u)
                break
    return [k for k, a in zip(knots, alive) if a]


def words(knots, W, want_models=False, solver='glucose4'):
    """All words of W (ints, W[j] at bit j), by branching; optionally one witness model per word."""
    core = peel(knots, W)
    s = Solver(name=solver)
    for k in core:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    for v in W:                       # make sure every name of W is a variable
        s.add_clause([v + 1, -(v + 1)])
    out, mods = [], []
    if not s.solve():
        s.delete()
        return (out, mods) if want_models else out
    m0 = s.get_model()
    lit = lambda v, b: (v + 1) if b else -(v + 1)

    def rec(depth, ass, word, model):
        if depth == len(W):
            out.append(word)
            if want_models:
                mods.append(model)
            return
        v = W[depth]
        b = model[v] > 0
        rec(depth + 1, ass + [lit(v, b)], word | (int(b) << depth), model)
        if s.solve(assumptions=ass + [lit(v, not b)]):
            rec(depth + 1, ass + [lit(v, not b)], word | (int(not b) << depth), s.get_model())
    rec(0, [], 0, m0)
    s.delete()
    return (out, mods) if want_models else out


def bits(knots, W):
    n = len(words(knots, W))
    return len(W) - log2(n)
