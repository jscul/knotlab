"""Independent referee: sampled whole openings for claims 1 and 2.

Random histories from the original eight under the stated draw (uniform
eligible first name, then uniform legal partner), with a stated seed.  After
every payment each new part made exactly of one, two or three intact issues
is classified: its sign table and, for each issue, whether its receiving pair
was two names of one earlier birth.  A sample, not an exhaustion; weighting:
the stated draw.

Usage: python -B sample.py RUNS STEPS SEED [--maxT M] [--full]
(--full computes every menu for the draw; the default draws inside parts and
checks full menus on parts of at most six cells.  --parts uses a different
weighting for search only: a uniform part, then a uniform pair in it, with
parts of more than M class tuples frozen.)
"""
import sys, json, time, random
from collections import Counter
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import wlaw


def draw_fast(state, rng):
    """The same draw when every part is a complete menu (checked exhaustively
    elsewhere and by full menus here on parts of at most SMALL cells): first
    name uniform over names in parts of two or more, partner uniform in its
    part.  A refused draw would raise."""
    names = [x for F in state.factors if F.size() >= 2 for x in F.names()]
    x = rng.choice(names)
    F = state.factor_of(x)
    y = rng.choice([z for z in F.names() if z != x])
    return (x, y)


SMALL = 6


def draw_parts(state, rng, maxT):
    """A different weighting, for search only: a uniform part among parts of
    two or more names whose table has at most maxT class tuples (larger parts
    are frozen), then a uniform pair inside it."""
    Fs = [F for F in state.factors if F.size() >= 2 and len(F.T) <= maxT]
    if not Fs:
        return None
    F = rng.choice(Fs)
    x, y = rng.sample(F.names(), 2)
    return (x, y)


def draw(state, rng):
    deg, menus = state.menu()
    elig = [x for x in state.living() if deg[x] > 0]
    if not elig:
        return None
    x = rng.choice(elig)
    fi, ci, _ = state.loc()[x]
    F = state.factors[fi]
    partners = []
    for cj, (b, names) in enumerate(F.cells):
        if (min(ci, cj), max(ci, cj)) in menus[fi]:
            partners += [y for y in names if y != x]
    y = rng.choice(partners)
    return (x, y)


def classify(state, F):
    tags = []
    for b, names in F.cells:
        if b == 0 or len(names) != 6:
            return None
        o = state.births[b]['origins']
        tags.append('D' if o[0] == o[1] else 'X')
    if len(tags) > 3:
        return None
    signs = tuple(sorted(''.join('0' if v == wlaw.M0 else '1' if v == wlaw.M1 else '?' for v in t)
                         for t in F.T))
    return len(tags), ''.join(sorted(tags)), signs


EXPECT = {1: {('0',)}, 2: {('01', '10')},
          3: {('001', '010', '100'), ('000', '011', '101', '110')}}


def main(runs, steps, seed, maxT, fast=True, parts=False):
    rng = random.Random(seed)
    t0 = time.time()
    found = Counter()
    bad = []
    stats = Counter()
    maxpart = 0
    for r in range(runs):
        s = wlaw.State.seed()
        for k in range(steps):
            if not parts and max(len(F.T) for F in s.factors) > maxT:
                stats['stopped_large_T'] += 1
                break
            if parts:
                p = draw_parts(s, rng, maxT)
            else:
                p = draw_fast(s, rng) if fast else draw(s, rng)
            if p is None:
                stats['no_eligible'] += 1
                break
            s2 = s.pay(*p)
            assert s2 is not None, 'drawn pair refused'
            old = {id(F) for F in s.factors}
            fresh = [F for F in s2.factors if id(F) not in old]
            s = s2
            stats['payments'] += 1
            if not fast and not s.complete_menus():
                stats['incomplete'] += 1
            for F in fresh:
                if fast and len(F.cells) <= SMALL:
                    fi = s.factors.index(F)
                    m = s.factor_menu(fi)
                    need = sum(1 for a in range(len(F.cells)) for b in range(a, len(F.cells))
                               if a != b or len(F.cells[a][1]) >= 2)
                    stats['checked_menus'] += 1
                    if len(m) != need:
                        stats['incomplete'] += 1
                if any(len({t[c] for t in F.T}) == 1 and next(iter(F.T))[c] in (0, 1)
                       for c in range(len(F.cells))):
                    stats['constant_cell'] += 1
                maxpart = max(maxpart, F.size())
                if F.size() % 2:
                    stats['odd_part'] += 1
                c = classify(s, F)
                if c is None:
                    continue
                kk, tk, sg = c
                found[(kk, tk, sg)] += 1
                ok = sg in EXPECT[kk]
                if kk == 3:
                    ok = ok and ((sg == ('001', '010', '100')) == ('D' in tk))
                if not ok:
                    bad.append(dict(run=r, step=k + 1, k=kk, tags=tk, signs=sg))
        stats['runs'] += 1
    return dict(runs=runs, steps=steps, seed=seed, maxT=maxT, stats=dict(stats),
                max_part=maxpart,
                found=[dict(k=a, tags=b, signs=c, count=n) for (a, b, c), n in sorted(found.items())],
                counterexamples=bad, seconds=round(time.time() - t0, 1))


if __name__ == '__main__':
    a = sys.argv
    mt = int(a[a.index('--maxT') + 1]) if '--maxT' in a else 20000
    print(json.dumps(main(int(a[1]), int(a[2]), int(a[3]), mt, '--full' not in a,
                          '--parts' in a), indent=1, default=list))
