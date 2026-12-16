"""Independent referee: the observation with no old marks (anonymous.md).

At the cut after the three receiving payments (300 living names), take two
consecutive global draws (uniform eligible first name, then uniform legal
partner) with every part competing, and compute exactly the probability that
both payers of the second draw were issued at the first.  Also the same in
local service of the 18 receivers' family.  Every legal first pair is
enumerated, grouped by its pair of cells (names of one cell are
interchangeable; checked literally at small size in referee_literal.py).

Usage: python -B anon.py
"""
import sys, json, time
from fractions import Fraction as Q
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import wlaw
import prep70


def classes(state, restrict=None):
    """(i, j, multiplicity) for every legal cell pair, one representative each."""
    deg, menus = state.menu()
    out = []
    for fi, F in enumerate(state.factors):
        for (a, b) in sorted(menus[fi]):
            na, nb = F.cells[a][1], F.cells[b][1]
            if restrict is not None and not (set(na) <= restrict and set(nb) <= restrict):
                continue
            if a == b:
                out.append((na[0], na[1], len(na) * (len(na) - 1) // 2))
            else:
                out.append((na[0], nb[0], len(na) * len(nb)))
    return out


def newest_event(state, after, local_names=None):
    """Probability that the next draw pays two names of the newest birth."""
    b = max(after.births)
    Y = [x for x in after.births[b]['names'] if x in after.loc()]
    deg = after.menu()[0]
    if local_names is None:
        e = after.eligible()
    else:
        e = sum(1 for x in local_names if deg[x] > 0)
    tot = Q(0)
    for a in range(len(Y)):
        for c in range(a + 1, len(Y)):
            x, y = Y[a], Y[c]
            if after.legal(x, y):
                tot += Q(1, e) * (Q(1, deg[x]) + Q(1, deg[y]))
    part = next(len(c) for c in after.components() if Y[0] in c)
    return tot, part


def global_two(state):
    total = Q(0)
    check = Q(0)
    by_part = {}
    for (i, j, m) in classes(state):
        p = state.price(i, j)
        after = state.pay(i, j)
        ev, c = newest_event(state, after)
        total += m * p * ev
        check += m * p
        key = len(next(cc for cc in state.components() if i in cc))
        by_part.setdefault(key, Q(0))
        by_part[key] += m * p * ev
    assert check == 1, check
    return total, by_part


def local_two(state, fam):
    """Two successive local services of the family fam (its living names)."""
    fam = set(fam)
    deg = state.menu()[0]
    e = sum(1 for x in fam if deg[x] > 0)
    total = Q(0)
    check = Q(0)
    hist = {}
    for (i, j, m) in classes(state, restrict=fam):
        p = Q(1, e) * (Q(1, deg[i]) + Q(1, deg[j]))
        after = state.pay(i, j)
        fam2 = (fam - {i, j}) | set(after.births[max(after.births)]['names'])
        ev, c = newest_event(state, after, local_names=fam2)
        total += m * p * ev
        check += m * p
        hist[c] = hist.get(c, 0) + m
    assert check == 1
    return total, hist


def main():
    t0 = time.time()
    s70, rows, rec = prep70.rebuild(False)
    out = {}
    for which in ('E', 'O'):
        a, cut, af = prep70.arm(s70, which, (0, 1, 2), cross_check=False)
        fam = list(range(429, 447))
        loc, hist = local_two(cut, fam)
        glob, by_part = global_two(cut)
        out[which] = dict(N=len(cut.living()), eligible=cut.eligible(),
                          local=str(loc), local_newest_part_sizes=hist,
                          global_=str(glob),
                          global_by_first_part_size={str(k): str(v) for k, v in sorted(by_part.items())})
    out['difference_global'] = str(Q(out['E']['global_']) - Q(out['O']['global_']))
    out['difference_local'] = str(Q(out['E']['local']) - Q(out['O']['local']))
    out['claimed'] = dict(local_E='109/1309', local_O='5/77', global_difference='9/113050')
    out['agree'] = (out['difference_global'] == '9/113050' and out['E']['local'] == '109/1309'
                    and out['O']['local'] == '5/77')
    # contribution from outside the 18 on each side
    ext = {}
    for w in ('E', 'O'):
        ext[w] = str(sum((Q(v) for k, v in out[w]['global_by_first_part_size'].items() if k != '18'), Q(0)))
    out['outside_18_contribution'] = ext
    out['seconds'] = round(time.time() - t0, 2)
    return out


if __name__ == '__main__':
    print(json.dumps(main(), indent=1, sort_keys=True))
