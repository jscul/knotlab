"""One extra measurement, over up to four names. Compare with literal physical births."""
from collections import Counter
from itertools import combinations
from fractions import Fraction as F
from pathlib import Path
import json
import sys

TREE = Path(__file__).resolve().parents[1] / 'tree'
sys.path.insert(0, str(TREE))
from control import direct, physical, trial


def instrument(st, inputs):
    d = st.dd
    source = d.negate(st.allowed)
    size = d.count(source, st.live)
    def measure(survivors, rows):
        names = inputs + survivors
        inter = 1
        for row in rows:
            term = source
            for name, bit in zip(names, row, strict=True):
                term = d.fix(term, name, int(bit))
            inter = d.both(inter, term)
        return F(d.count(inter, st.live.difference(names)), size)
    return measure


def predict(measure, old, new, pair):
    # No assignments, state, history, tree or mass reach this function.
    opposite, same = ('01', '10'), ('00', '11')
    a = measure((), opposite)
    b = measure((), same)
    m = 30*a + 32*b
    rest = tuple(x for x in pair if x in old)
    assert all(x in old or x in new for x in pair)
    if len(rest) == 0:
        return (F(0), 16*(a+b)/m), m
    if len(rest) == 1:
        j = sum(measure(rest, [p+c for p in opposite] + [q+t for q in same])
                for c, t in [('0', '1'), ('1', '0')])
        return (F(1,2)-30*j/m, F(1,2)), m
    u, both = 0, 0
    for w, orientations in [(30, opposite), (32, same)]:
        o, e = [[p+end for p in orientations] for end in ('01', '10')]
        u += w * (measure(rest, o)+measure(rest, e))
        both += w * measure(rest, o+e)
    return ((u-2*both)/m, u/m), m


def clean(s):
    diagram = type(s.dd)()
    return type(s)(s.roster, s.live, diagram, s.dd.copy_to(s.allowed, diagram))


def test(tape, pair, pilot=False):
    s = physical(tape)
    instr = instrument(s, pair)
    before, _, legal = direct(s, *pair)
    assert legal
    old = s.live.difference(pair)
    write = trial(pair, len(tape))
    s2, info = s.attempt(write)
    assert s2, info
    new = set(write.output)
    assert s2.live == new.union(old)
    seen = Counter()
    for index, uv in enumerate(combinations(sorted(s2.live), 2)):
        if index and index%64 == 0:
            if pilot:
                break
            # The decision diagrams retain their intermediate nodes. Keep just the root functions.
            s, s2 = clean(s), clean(s2)
            instr = instrument(s, pair)
        (d, u), m = predict(instr, old, new, uv)
        after, got, ok = direct(s2, *uv)
        assert (d, u) == tuple(F(*v) for v in got[:2])
        assert (d < F(1,2)) == ok and m == F(after, before)
        tag = ('new', 'mixed', 'survivor')[len(old.intersection(uv))]
        seen[tag] += 1
        if not ok:
            seen[tag+'_refused'] += 1
    return dict(depth=len(tape),inputs=pair,pilot=pilot,ratio=str(m),counts=seen)


if __name__ == '__main__':
    history = json.loads((TREE / 'two.json').read_text())
    path = list(map(tuple, history['start']))
    jobs = [([], (1,2), False), (path[:1], (3,9), False),
            (path[:6], (39,40), False), (path[:8], (41,42), False),
            (path[:8], (41,51), False), (path[:8], (51,52), False),
            (path, (41,42), False), (path, (97,98), False)]
    if '--pilot' in sys.argv:
        jobs = jobs[:2]+[(path, (41,42), True)]
    print(json.dumps([test(*row) for row in jobs], indent=2))
