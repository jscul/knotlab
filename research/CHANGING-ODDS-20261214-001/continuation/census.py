"""Two-draw check using named payments and the separate physical-issue engine."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations_with_replacement, permutations
import json
from math import comb, factorial, prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/'KEPT-CHANGES-20261214-001/referee-R1'))
from short_tapes import Row, State, physical_parts


def issue(index):
    return tuple(range(9 + index*6, 15 + index*6))


def prepare(bits, reserve, ordinary):
    rows, state, groups = [], State.seed(), []

    def pay(x, y):
        assert state.can_meet(x, y)
        row, = Row.read([(x, y, issue(len(rows)))])
        row.pay(state)
        rows.append(row)
        assert physical_parts(rows) == {p.names for p in state.parts}
        return row.fresh

    sixes = [tuple(range(3, 9)), pay(1, 2)]
    triples = []
    for j in range((1 + ordinary)*len(bits) + reserve - 2):
        g, h = sixes.pop(0), sixes.pop(0)
        triples.extend([g[3:], h[3:]])
        sixes.extend(pay(a, b) for a, b in zip(g[:3], h[:3]))
    spare = sixes.pop() if reserve else ()
    for i, bit in enumerate(bits):
        s = sixes.pop()
        if ordinary:
            h, t = sixes.pop(), triples.pop()
            c, d = pay(s[0], h[0]), pay(s[1], h[1])
            w = pay(t[0], s[2]) if bit else pay(t[1], c[0])
            lists = [s[2+bit:], h[2:], c[1-bit:], d, w]
            groups.append(('pair', i, 0, (t[bit], t[2])))
        else:
            u = pay(s[0], s[1])
            v = pay(s[2], u[0])
            w = pay(u[1], v[0])
            x = pay(w[0], u[2] if bit else v[1])
            lists = [s[3:], u[2+bit:], v[2-bit:], w[1:], x]
        groups.extend((str(bit), i, j, g) for j, g in enumerate(lists))
    assert not sixes
    groups.extend(('triple', j, 0, t) for j, t in enumerate(triples))
    if spare:
        groups.append(('reserve', 0, 0, spare))
    n, m = 8+4*len(rows), max(map(len, state.parts))
    assert m == n - 2*ordinary*len(bits)
    assert {x for *_, g in groups for x in g} == set().union(*(p.names for p in state.parts))
    return rows, state, groups, spare, n, m


def offers(state, groups, n):
    """Keep the two roles, whether in the same private set, and serving size."""
    by_type = {}
    for i, j in combinations_with_replacement(range(len(groups)), 2):
        a, x, r, g = groups[i]
        b, y, s, f = groups[j]
        part = state.part_of(g[0])
        if state.part_of(f[0]) is not part:
            continue
        size = len(part)
        count = comb(len(g), 2) if i == j else len(g)*len(f)
        if count:
            label = (tuple(sorted(((a, r), (b, s)))), (a, x) == (b, y), size)
            if label not in by_type:
                by_type[label] = [(g[0], f[int(i == j)]), 0]
            by_type[label][1] += count
    total = Q()
    for key, (pair, count) in by_type.items():
        weight = Q(2*count, n*(key[-1]-1))
        total += weight
        yield pair, count, weight
    assert total == 1


def after(groups, pair, w):
    # Only unused copies of the same private setting may still be permuted.
    touched = {(a, i) for a, i, _, g in groups if set(g).intersection(pair)}
    left = []
    for a, i, r, g in groups:
        names = tuple(z for z in g if z not in pair)
        if names:
            left.append((f'{a}:{i}' if (a, i) in touched else a, i, r, names))
    return left + [('new', 0, 0, w)]


def splits(state, pair, fresh):
    assert state.can_meet(*pair)
    move = state.step(*pair, fresh)
    return sum(bool(p.names.difference(fresh)) for p in move.parts) >= 2


def census(bits, event, ordinary, limit):
    rows, state, groups, spare, n, m = prepare(bits, event == 'B', ordinary)
    w, last = issue(len(rows)), issue(len(rows)+1)
    values = Counter()
    counts = Counter()
    for pair, num, weight in offers(state, groups, n):
        if limit and counts['first_classes'] >= limit:
            break
        counts['first_classes'] += 1
        counts['first_pairs'] += num
        new = state.copy()
        divided = len(new.step(*pair, w).parts) > 1
        row, = Row.read([(*pair, w)])
        assert physical_parts(rows+[row]) == {p.names for p in new.parts}
        for second, mult, p in offers(new, after(groups, pair, w), n+4):
            counts['both_classes'] += 1
            counts['both_paths'] += num*mult
            values['all'] += weight*p
            if event != 'E' and len(set(second).intersection(w)) != 1:
                continue
            if event == 'B' and (divided or set(spare).intersection(pair+second)):
                continue
            if not splits(new.copy(), second, last):
                continue
            if event == 'B':
                z, = set(second).difference(w)
                rival = (spare[0], z)
                if not new.can_meet(*rival) or splits(new.copy(), rival, last):
                    continue
            values[event] += weight*p
    if not limit:
        assert values['all'] == 1
    return dict(bits=bits, birth_pairs=[(r.x, r.y) for r in rows], spare=spare,
                N=n, m=m, checked=counts, mass=values['all'], probability=Q(values[event]))


def formula(event, ordinary, h, n, m):
    k = 2*h - 'EUB'.index(event)
    d = h-1-int(event == 'B')
    # Signed count of triple hits, including the denominator after each cross.
    dist = {0: Q(1)}
    for t in range(h):
        nxt = Counter()
        for hits, value in dist.items():
            value *= Q(2, (n+4*t)*(m+4*t-1-2*hits))
            for add, sign in enumerate([1, -2, 1] if t < d else [1]):
                nxt[hits+add] += value*sign
        dist = nxt
    assert sum(dist.values()) > 0
    coefficient = dict(E=-9, U=18, B=(108 if ordinary else 378))[event]
    return (sum(dist.values())*3**(2*d)*coefficient*factorial(k)
            / 2**(d+int(event == 'E')))


def check(event, ordinary=False, limit=None):
    k = 4-'EUB'.index(event)
    # A permutation of independently prepared, equal-role sets realizes each
    # setting of that weight. All named entrants are checked, not sampled.
    answers = []
    for a in range(k+1):
        row = census([1]*a+[0]*(k-a), event, ordinary, limit)
        answers.append(row)
        print(event, ordinary, a, row['checked']['both_classes'], file=sys.stderr)
        if limit:
            break
        for bits in set(permutations(row['bits'])):
            _, _, _, _, n, m = prepare(bits, event == 'B', ordinary)
            assert (n,m) == (row['N'],row['m'])
    result = dict(event=event, ordinary=ordinary, rows=answers)
    if not limit:
        value = sum((-1)**(k-a)*comb(k,a)*r['probability'] for a,r in enumerate(answers))
        expect = formula(event, ordinary, 2, n, m)
        assert value == expect, (value, expect)
        result.update(observed=value, predicted=expect)
    return result


if __name__ == '__main__':
    pilot = 'pilot' in sys.argv
    print(json.dumps([check(s, o, 4 if pilot else None)
                      for s, o in [('E', False), ('U', False), ('B', False), ('B', True)]],
                     default=str, indent=2))
