"""Build and replay ordinary Boolean witnesses for the 502-birth crossing.

The replay of the gate, the order and the 216 necessities uses raw assignments
and integer bit sets. It does not call a solver. Three holding equations also
have separate unsatisfiability checks at generation.
"""
from argparse import ArgumentParser
from hashlib import sha256
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
from random import Random
from time import perf_counter

from pysat.solvers import Solver
from search_check import build

HERE = Path(__file__).resolve().parent
DATA = HERE / 'strict_witnesses.json'


def system():
    base, births, outputs = build('interleave', (1,), True, True)
    # Third digits agree or advance by one at every letter.
    expected = {(p,27+p,54+q) for p,q in product(range(27),repeat=2)
                if all(((q//d)%3-(p//d)%3)%3 in (0,1) for d in (1,3,9))}
    assert len(base) == len(expected) == 216 and set(base) == expected
    assert len(set(base + births)) == 718 and len(births) == 502
    return base, births, outputs


def laws(triple):
    pos = tuple(i+1 for i in triple)
    return pos, tuple(-i for i in pos)


def true_bits(model, n):
    return sum(1 << i for i in range(n) if model[i] > 0)


def satisfies(state, t):
    a,b,c = t
    return ((state>>a) ^ (state>>b) | (state>>a) ^ (state>>c)) & 1


def maj(x,y,z):
    return x*y + y*z + x*z >= 1


def readings(state):
    level = [int(state >> i & 1) for i in range(81)]
    levels = [level]
    while len(level) > 3:
        level = [maj(*level[i:i+3]) for i in range(0,len(level),3)]
        levels.append(level)
    return levels


def cover(base, births, pilot, given=None):
    knots = base + births
    named = {tuple(t) for t in knots}
    n = max(max(t) for t in knots)+1
    indices = sorted({v for t in knots for v in t})
    count = holes = 0
    pool = []
    columns = [0]*n
    def append(state):
        assert all(satisfies(state,t) for t in knots)
        pos = 1 << len(pool)
        for v in indices:
            if state >> v & 1:
                columns[v] |= pos
        pool.append(state)

    solver = None
    try:
        if given is None:
            solver = Solver(name='cd', bootstrap_with=[c for t in knots for c in laws(t)])
            rng = Random(57492)
            for _ in range(96):
                pins = [v+1 if rng.getrandbits(1) else -v-1 for v in rng.sample(indices,6)]
                if solver.solve(assumptions=pins):
                    append(true_bits(solver.get_model(),n))
        else:
            for state in given:
                append(state)
        full = (1 << len(pool))-1
        for ia,a in enumerate(indices[:-2]):
            if pilot and ia >= 2:
                break
            for j in range(ia+1,len(indices)-1):
                b = indices[j]
                for c in indices[j+1:]:
                    t = (a,b,c)
                    count += 1
                    # Diff to a represents each word together with its complement.
                    # Recompute after adding a witness to the pool.
                    ab, ac = columns[a]^columns[b], columns[a]^columns[c]
                    if ab & ac and ab & ~ac and ac & ~ab and (t in named or (ab | ac) != full):
                        continue
                    for vb,vc in product((0,1),repeat=2):
                        if not vb and not vc and t in named:
                            continue
                        ab, ac = columns[a]^columns[b], columns[a]^columns[c]
                        if (ab if vb else ~ab) & (ac if vc else ~ac) & full:
                            continue
                        assert solver is not None, ('absent in archived states',t,vb,vc)
                        assert solver.solve(assumptions=[-a-1,b+1 if vb else -b-1,c+1 if vc else -c-1]), (t,vb,vc)
                        holes += 1
                        append(true_bits(solver.get_model(),n))
                        full = (1 << len(pool))-1
        return pool, {'triples':count,'complete assignments in cover':len(pool),'additional SAT witnesses':holes}
    finally:
        if solver is not None:
            solver.delete()


def witnesses(base, births, outputs, pilot):
    knots = base + births
    n = max(max(t) for t in knots)+1
    selected = tuple(range(n+1,n+len(knots)+1))
    clauses = [[-s,*c] for s,t in zip(selected,knots) for c in laws(t)]
    previous = list(range(1,82))
    next_id = selected[-1]+1
    levels = [previous]
    while len(previous)>3:
        following = []
        for i in range(0,len(previous),3):
            y = next_id
            next_id += 1
            for a,b in combinations(previous[i:i+3],2):
                clauses.extend(((-a,-b,y),(a,b,-y)))
            following.append(y)
        previous = following
        levels.append(following)
    block = [levels[2][j] for j in (0,3,6)]
    prefix = []
    deletion = []
    with Solver(name='cd',bootstrap_with=clauses) as solver:
        for x,y in zip(outputs,block):
            for u,v in ((1,-1),(-1,1)):
                assert not solver.solve(assumptions=[*selected,u*(x+1),v*y])
        for target in (block,levels[-1]):
            observed = []
            for w in product((0,1),repeat=3):
                if solver.solve(assumptions=[*selected,*[x if b else -x for x,b in zip(target,w)]]):
                    observed.append(w)
            assert len(observed) == 6 and all(len(set(w)) == 2 for w in observed)
        for i,knot in enumerate(births[:2] if pilot else births):
            # One witness just before its own birth certifies the equal word at
            # every earlier prefix, even if some variables were then absent.
            end = len(base)+i
            assert solver.solve(assumptions=[*selected[:end],*[-x-1 for x in knot]])
            prefix.append(true_bits(solver.get_model(),n))
        for i in range(2 if pilot else len(base)):
            assert solver.solve(assumptions=[*selected[:i],*selected[i+1:],*levels[-1]])
            deletion.append(true_bits(solver.get_model(),n))
    return prefix,deletion


def replay(base,births,outputs,prefix,deletion):
    active = {x for t in base for x in t}
    for i,state in enumerate(prefix):
        k = births[i]
        assert active.intersection(k) and not satisfies(state,k)
        assert all(satisfies(state,t) for t in base + births[:i])
        active.update(k)
    failures = []
    for i,state in enumerate(deletion):
        assert [j for j,t in enumerate(base) if not satisfies(state,t)] == [i]
        assert all(satisfies(state,t) for t in births)
        levels = readings(state)
        assert all(levels[-1])
        if (state >> outputs[2] & 1) != levels[2][6]:
            failures.append(base[i])
    return {'prefixes witnessed':len(prefix),'tower deletion witnesses':len(deletion),
            'deletion witnesses with C output different from its block reading':len(failures),
            'beneath block among those':sum(54 <= q < 63 for _,_,q in failures)}


def main(pilot,verify):
    begin = perf_counter()
    base,births,outs = system()
    digest = sha256(json.dumps(base+births,separators=(',',':')).encode()).hexdigest()
    if verify:
        d = json.loads(DATA.read_text())
        assert digest == d['roster SHA256']
        pool,prefix,deletion = ([int(w,16) for w in d[label]] for label in ('gate','prefix','deletions'))
        _,coverage = cover(base,births,pilot,pool)
    else:
        pool,coverage = cover(base,births,pilot)
        prefix,deletion = witnesses(base,births,outs,pilot)
    stats = {**coverage,**replay(base,births,outs,prefix,deletion),
             'roster SHA256':digest,'seconds':round(perf_counter()-begin,3)}
    if not pilot:
        assert stats['triples'] == comb(len(set().union(*base,*births)),3)
        assert stats['prefixes witnessed'] == 502 and stats['tower deletion witnesses'] == 216
        if not verify:
            data = {**stats, 'encoding':'Hex integer, bit i is distinction i; global flip supplies complements.',
                    'gate':list(map(hex,pool)), 'prefix':list(map(hex,prefix)),
                    'deletions':list(map(hex,deletion))}
            DATA.write_text(json.dumps(data,indent=1)+'\n')
    print(json.dumps(stats,indent=2))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    parser.add_argument('--verify', action='store_true')
    opts = parser.parse_args()
    main(opts.pilot,opts.verify)
