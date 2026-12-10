"""Exact census of faithful stages on n names, each counted once, by shape.

A pruned depth-first search over the triples of 0..n-1 (the order-free study's referee's method): deciding each triple
in turn as a knot or not, cutting a branch once the allowed states are empty, a mixed class is missing on some triple, or
a triple already decided "not a knot" has lost its one-colour class (adding knots only removes states, so none of these
can be repaired). States are read up to the global flip (name n-1 fixed to 0).

For every faithful stage using every name it records the number of knots m, tau (the fewest names such that every
knot holds one of them: 1, 2, or 3+; the literature's transversal number), the busiest name's knots, whether the stage
is pair-joined, and with FLAGS whether it is single-write (holds no self-implying set: greedy peeling of knots the rest
does not imply empties it; Lemma 2' of the order-free study). With DUMP the stages are written as triple bitmasks.
Usage: python census_shape.py N OUT.json [flags] [dump=PATH]
"""
from collections import Counter
from itertools import combinations
import json
import sys
import time

n = int(sys.argv[1])
T = list(combinations(range(n), 3))
NT = len(T)
NS = 1 << (n - 1)


def mask(pred):
    m = 0
    for s in range(NS):
        if pred(s):
            m |= 1 << s
    return m


def bit(s, v):
    return (s >> v) & 1


NAE, CLS = [], []
for a, b, c in T:
    NAE.append(mask(lambda s: not (bit(s, a) == bit(s, b) == bit(s, c))))
    CLS.append([mask(lambda s: bit(s, a) == bit(s, b) == bit(s, c)),
                mask(lambda s: bit(s, a) == bit(s, b) != bit(s, c)),
                mask(lambda s: bit(s, a) == bit(s, c) != bit(s, b)),
                mask(lambda s: bit(s, a) != bit(s, b) == bit(s, c))])
MONO = [c[0] for c in CLS]
PAIRS = [frozenset(((a, b), (a, c), (b, c))) for a, b, c in T]
SETS = [frozenset(t) for t in T]


def mixed_ok(sol):
    for c in CLS:
        if not (sol & c[1] and sol & c[2] and sol & c[3]):
            return False
    return True


def tau(K):
    common = frozenset(range(n))
    for k in K:
        common &= SETS[k]
    if common:
        return 1
    for a, b in combinations(range(n), 2):
        if all(a in SETS[k] or b in SETS[k] for k in K):
            return 2
    return 3


def joined(K):
    seen = {K[0]}; stack = [K[0]]
    while stack:
        i = stack.pop()
        for j in K:
            if j not in seen and PAIRS[i] & PAIRS[j]:
                seen.add(j); stack.append(j)
    return len(seen) == len(K)


FLAGS = 'flags' in sys.argv[3:]
DUMP = next((a[5:] for a in sys.argv[3:] if a.startswith('dump=')), None)
dumped = []
tally = Counter()
by_m = Counter()
FULL = (1 << NS) - 1


def sol_of(K):
    s = FULL
    for k in K:
        s &= NAE[k]
    return s


def single_write(K):
    cur = list(K)
    while cur:
        removable = [k for k in cur if sol_of([x for x in cur if x != k]) & MONO[k]]
        if not removable:
            return False
        cur = [k for k in cur if k not in set(removable)]
    return True


def leaf(inc):
    used = set()
    for k in inc:
        used |= SETS[k]
    if len(used) != n:
        return
    deg = Counter(v for k in inc for v in T[k])
    t = tau(inc)
    j = joined(inc)
    sw = single_write(inc) if FLAGS else None
    tally[(len(inc), t, max(deg.values()), j, sw)] += 1
    if DUMP:
        dumped.append(sum(1 << k for k in inc))


def dfs(i, sol, inc, exc):
    if i == NT:
        if inc:
            leaf(inc)
        return
    if sol & MONO[i]:
        exc.append(i)
        dfs(i + 1, sol, inc, exc)
        exc.pop()
    new = sol & NAE[i]
    if new and mixed_ok(new) and all(new & MONO[j] for j in exc):
        inc.append(i)
        dfs(i + 1, new, inc, exc)
        inc.pop()


t0 = time.time()
dfs(0, (1 << NS) - 1, [], [])
rows = [{'knots': m, 'tau': t, 'top': d, 'joined': j, 'single_write': sw, 'count': c}
        for (m, t, d, j, sw), c in sorted(tally.items(), key=lambda x: tuple(-1 if v is None else v for v in x[0]))]
total = sum(r['count'] for r in rows)
by_tau = Counter(); by_tau_j = Counter()
for r in rows:
    by_tau[r['tau']] += r['count']
    if r['joined']:
        by_tau_j[r['tau']] += r['count']
out = {'n': n, 'faithful_using_every_name': total, 'by_tau': dict(by_tau), 'pair_joined_by_tau': dict(by_tau_j),
       'rows': rows, 'seconds': round(time.time() - t0, 1)}
if FLAGS:
    out['single_write'] = sum(r['count'] for r in rows if r['single_write'])
    out['single_write_by_tau'] = dict(Counter({r['tau']: 0 for r in rows}) + Counter())
    sw = Counter()
    for r in rows:
        if r['single_write']:
            sw[r['tau']] += r['count']
    out['single_write_by_tau'] = dict(sw)
if DUMP:
    import pickle
    pickle.dump({'n': n, 'stages': dumped}, open(DUMP, 'wb'))
json.dump(out, open(sys.argv[2], 'w'), indent=1)
print(n, total, dict(by_tau), dict(by_tau_j), out['seconds'])
