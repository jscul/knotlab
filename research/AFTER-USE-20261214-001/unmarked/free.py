"""Two global observations without selecting a particular name or issue."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from unittest.mock import patch
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "CHANGING-ODDS-20261214-001/transport"))
import verify as v

law = v.LAW
WORDS = ["110000", "000101", "010001", "010100"]
X, Y = tuple(range(8001, 8007)), tuple(range(8007, 8013))


def cut(x, finish):
    class Captured(Exception):
        pass

    def capture(rows, options):
        raise Captured(rows)

    try:
        with patch.object(v.MASK, "inspect", capture):
            v.MASK.example(tuple(map(int, x)), (1, 0, 0))
    except Captured as outcome:
        rows = tuple(outcome.args[0][:228])
    else:
        raise AssertionError("missing probe")
    parts = v.all_steps(rows, [228])[228]
    w = rows[-1].output
    a, b = (rows[i - 1].output for i in [87, 124])
    uses = [(w[0],a[1]),(w[1],a[2]),(w[2],b[1])]
    if finish:
        uses += [(w[3],267), (w[4],w[5])]
    prices = []
    assert max(v.live(parts)) < 7000
    for j, (paid, other) in enumerate(uses):
        fresh = tuple(range(7001+6*j, 7007+6*j))
        p, = [p for p in parts if paid in p.varof]
        assert law.meets(p, paid, other)
        prices.append(Fraction(2, len(v.live(parts))*(len(p.names)-1)))
        parts = [r for r in parts if r != p]+law.birth(p, paid, other, fresh)
    assert len(v.live(parts)) == 920 + 4*len(uses)
    assert set(v.live(parts)).intersection(w) == set(w[3:] if not finish else ())
    import math
    stats = combine(parts, len(v.live(parts)))
    return dict(pairs=uses, price=[str(p) for p in prices], path=str(math.prod(prices)), **stats)


def shape(b):
    return tuple(len(law.var_names(a)) for a in b.vars), tuple(sorted(b.words))



def roles(p):
    kinds = {}
    def role(i, j):
        key = shape(p.blocks[i])
        return kinds.setdefault(key, len(kinds)), j
    return {n: (role(i, j), i) for i, b in enumerate(p.blocks)
            for j, a in enumerate(b.vars) for n in law.var_names(a)}


def representatives(p, first=None):
    slots = roles(p)
    types = {}
    pairs = (combinations(p.names, 2) if first is None else
             ((first, n) for n in p.names if n not in X))
    for l, r in pairs:
        (a, i), (b, j) = slots[l], slots[r]
        key = (min(a,b), max(a,b), i == j)
        row = types.setdefault(key, [l, r, 0])
        row[2] += 1
    return types.values()


def divides(children, issued):
    return sum(bool(set(p.names).difference(issued)) for p in children) >= 2


def local(p, n):
    s = len(p.names)
    results = Counter()
    details = Counter()
    for a,b,m in representatives(p):
        assert law.meets(p, a, b)
        prob = Fraction(2*m, n*(s-1))
        results['total'] += prob
        details['first types'] += 1
        after = law.birth(p, a,b, X)
        if divides(after, X):
            results['loss'] += prob
            details['loss pairs'] += m
            continue
        q, = [r for r in after if X[0] in r.varof]
        assert set(X).issubset(q.names)
        nxt = Fraction(12, (n+4)*(len(q.names)-1))
        changed = service = 0
        for u,v,c in representatives(q, X[0]):
            assert law.meets(q, u,v)
            details['second types'] += 1
            service += c
            if divides(law.birth(q,u,v,Y), Y):
                changed += c
        assert service == len(q.names)-6
        results['service'] += prob * nxt * service
        results['later loss'] += prob * nxt * changed
    assert results['total'] == Fraction(s,n)
    return results, details


def combine(parts, n):
    seen = {}
    for p in parts:
        key = p.parity, tuple(sorted(map(shape, p.blocks)))
        seen.setdefault(key, [p, 0])[1] += 1
    details = []
    odds = Counter()
    for p, copies in sorted(seen.values(), key=lambda row: len(row[0].names)):
        stats, sizes = local(p,n)
        for key, value in stats.items():
            odds[key] += copies * value
        details.append(dict(size=len(p.names), copies=copies, **sizes,
                            totals={key: str(val) for key,val in stats.items()}))
    assert odds['total'] == 1
    odds['later loss given service'] = odds['later loss'] / odds['service']
    p = max(parts, key=lambda r: len(r.names))
    assert all(len(b.vars) == 1 and b.words == {0,1} for b in p.blocks)
    groups = dict(sorted(Counter(shape(b)[0][0] for b in p.blocks).items()))
    return dict(large=groups, parity=p.parity, by_part=details,
                odds={key:str(v) for key,v in odds.items()})


if __name__ == '__main__':
    bank = {x: cut(x, "--finish" in sys.argv) for x in WORDS[:int(sys.argv[1])]}
    assert len({q['odds']['later loss'] for q in bank.values()}) == len(bank)
    assert len({q['odds']['later loss given service'] for q in bank.values()}) == len(bank)
    print(json.dumps(bank, indent=2))
