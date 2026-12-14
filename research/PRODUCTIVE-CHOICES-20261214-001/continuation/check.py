"""Compare the derived signals with named physical projections and finite truth tables."""
from importlib.util import spec_from_file_location, module_from_spec
from fractions import Fraction
from pathlib import Path
import json
import sys

here = Path(__file__).resolve().parent
spec = spec_from_file_location("witness", here.parent / "rhythms" / "check.py")
source = module_from_spec(spec)
spec.loader.exec_module(source)
law = source.law


def physical(n):
    names = law.Names()
    s = law.POLICY.seed()

    def paid(a, b):
        nonlocal s
        row = names.birth("stock", a, b)
        s = law.write(s, (row,))
        return row.output

    sixes = [tuple(range(3, 9)), paid(1, 2)]
    triples = []
    for _ in range(n-1):
        a, b, *sixes = sixes
        triples.extend([a[3:], b[3:]])
        for i in range(3):
            sixes.append(paid(a[i], b[i]))
    spare = sixes.pop()
    arms = [(g[4:], paid(g[0], g[1]), paid(g[2], g[3])) for g in sixes]
    rows = [names.birth("question", v[0], spare[0]) for _, _, v in arms]
    probes = [law.write(s, [r]) for r in rows]

    def put(bits, places, weight):
        bits.update((slot, int(i < weight)) for i, slot in enumerate(places))

    def missing(t, pins):
        assert t.live == pins.keys()
        return not t.dd.evaluate(t.allowed, pins)

    profiles = set()
    responses = []
    for mask in range(1 << n):
        inside = {}
        for t in triples:
            put(inside, t, 1)
        for i, (a, u, _) in enumerate(arms):
            force = (mask >> i) & 1
            put(inside, a, 1-force)
            put(inside, u, 2-force)
        out = []
        for odd in range(1 << n):
            word = dict(inside)
            for i, (_, _, v) in enumerate(arms):
                put(word, v, 2-((odd >> i) & 1))
            q = ((len(s.roster)-1) - sum(word.values())) % 2
            put(word, spare, 2-q)
            ok = missing(s, word)
            assert ok == (mask & odd == 0)
            out.append(int(ok))
        profiles.add(tuple(out))
        answers = []
        for j, (test, row) in enumerate(zip(probes, rows)):
            word = dict(inside)
            for i, (_, _, v) in enumerate(arms):
                put(word, v[int(i == j):], 2)
            put(word, spare[1:], 2)
            p = ((len(test.roster)-1) - sum(word.values())) % 2
            put(word, row.output, 2-p)
            ok = missing(test, word)
            assert ok == (mask & (1 << j) == 0)
            answers.append(int(ok))
        responses.append(answers)
    assert len(profiles) == 1 << n
    return dict(n=n, prefix=len(s.roster)-1, named=[r.pair for r in rows],
                old_tests=4**n, different=len(profiles), after=responses)


def arithmetic(m):
    width = 1 << m
    rows = []
    for a in range(width):
        row = []
        for z in range(width):
            partial = [(a >> j & 1) & (z >> j & 1) for j in range(m)]
            while len(partial) > 1:
                partial = [partial[i] ^ partial[i+1] for i in range(0, len(partial)-1, 2)] + (
                    partial[-1:] if len(partial) % 2 else [])
            assert partial[0] == ((a & z).bit_count() % 2)
            row.append(partial[0])
        rows.append(tuple(row))
    assert len(set(rows)) == width and len({r for r in rows if r[-1] == 0}) == width//2
    assert all(sum(s != t for s, t in zip(rows[0], x)) == width//2 for x in rows[1:])
    return dict(m=m, distinct=width, same_parity=width//2)


if __name__ == "__main__":
    a = Fraction(30, 66)*Fraction(20, 45)
    b = Fraction(6, 45)*Fraction(36, 66)
    assert 7*a*a == Fraction(2800, 9801) < 1
    assert b == Fraction(4, 55) and 12*b < 1
    assert max(3*Fraction(6, 45), (1+Fraction(36, 66))/2) == Fraction(17, 22) < 1
    from math import comb
    target = [max(Fraction(h*j, h*(j+(h+j)%2)+comb(h,2)) for j in range(h))
              for h in (6,5)]
    assert target == [Fraction(8,13), Fraction(3,5)]
    assert 7*(target[0]*target[1])**2 == Fraction(4032,4225) < 1
    assert max(Fraction(2,5), Fraction(17,22)*Fraction(2,3)) == Fraction(17,33)
    short = max(Fraction(4*j, 45 + 10*(j+j%2)) for j in range(6))
    cross = target[0]*target[1]
    assert short == Fraction(4,21) and 6*cross*short == Fraction(192,455)
    last = max(Fraction(12*j, 66+12*j) for j in range(7))
    assert last == Fraction(12,23)
    assert 6*cross*6*2*Fraction(comb(4,2),comb(16,2))*last == Fraction(5184,7475) < 1
    sizes = (1,) if "--pilot" in sys.argv else (1, 2, 3, 4)
    print(json.dumps(dict(physical=[physical(n) for n in sizes],
                          masks=[arithmetic(m) for m in range(1, 2*len(sizes)+1)]), indent=1))
