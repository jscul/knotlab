"""Recount the earlier samples and test every raw distinction against every block reading."""

import argparse
from collections import Counter
from functools import lru_cache
from itertools import combinations, islice
import json
from pathlib import Path
from random import Random
from time import perf_counter

from pysat.solvers import Solver

from tower import tower

HERE = Path(__file__).resolve().parent
SOURCES = HERE.parents[1] / 'TOWER-AMONG-20261203-001' / 'out'
FILES = ('a_h1_before', 'a_h1_batch', 'a_h1_during', 'a_h2_before_all',
         'a_h2_during_all', 'a_h3_before_all')


@lru_cache(maxsize=6)
def base(h):
    return tower(h)


@lru_cache(maxsize=600)
def check(h, outside):
    n = 3**(h+1)
    variables = sorted(set(range(n)).union(*(set(t) for t in outside)))
    clauses = []
    for a,b,c in [*base(h), *outside]:
        clauses.extend(((a+1, b+1, c+1), (-a-1, -b-1, -c-1)))
    next_var = max(variables) + 2
    raw = [i+1 for i in variables]
    level = list(range(1,n+1))
    readings = []
    while len(level) > 3:
        parents = []
        for start in range(0,len(level),3):
            out = next_var
            next_var += 1
            for a,b in combinations(level[start:start+3],2):
                clauses.extend(((-a,-b,out), (a,b,-out)))
            parents.append(out)
        readings.extend(parents)
        level = parents
    with Solver(bootstrap_with=clauses) as solver:
        rng = Random(68118)
        states = []
        for _ in range(16):
            solver.set_phases([x if rng.getrandbits(1) else -x for x in raw])
            assert solver.solve()
            states.append(solver.get_model())
        def encode(lit):
            return sum((m[lit-1] > 0) << i for i,m in enumerate(states))
        columns = {v: encode(v) for v in raw + readings}
        mask = (1 << len(states)) - 1
        holds = []
        for idx, r in enumerate(readings):
            for v in raw:
                diff = columns[v] ^ columns[r]
                if diff not in (0,mask):
                    continue
                # Complementing a state flips every bit and every majority.
                # Thus r=1 and v different suffices to refute equality.
                pins = [r, -v if diff == 0 else v]
                if not solver.solve(assumptions=pins):
                    holds.append((idx, v-1, 'equal' if diff == 0 else 'opposite'))
                else:
                    m = solver.get_model()
                    for x in columns:
                        columns[x] = 2 * columns[x] + (m[x-1] > 0)
                    mask = 2 * mask + 1
    return len(readings) * len(raw), holds


def main(pilot):
    total = Counter()
    configuration = Counter()
    part_counts = Counter()
    rows_per_file = {}
    exceptions = []
    begin = perf_counter()
    for name in FILES:
        count = 0
        with (SOURCES / (name + '.jsonl')).open() as file:
            for count,line in enumerate(islice(file,pilot),1):
                d = json.loads(line)
                h = d['h']+1
                knots = tuple(sorted(tuple(sorted(t)) for t in d['neighbours']))
                size = 3 ** (h+1)
                total['rows'] += 1
                configuration[d['weighting'], d['b'], len(knots)] += 1
                tally = Counter()
                for triple in knots:
                    for a,b in combinations(triple,2):
                        if b < size and a//3 == b//3:
                            other, = set(triple) - {a,b}
                            if other//3 != a//3:
                                tally[a//3,other] += 1
                part_counts[max(tally.values(), default=0)] += 1
                total_pairs, holds = check(h,knots)
                total['reading and distinction pairs'] += total_pairs
                if holds:
                    excluded = all(j < size//3 and v//3 == j and sign == 'equal'
                                   for j,v,sign in holds) and not d['grown stage faithful']
                    # Equating a constituent to its bottom reading excludes a
                    # mixed word on the original triple at any such prefix.
                    exceptions.append({'source':name,'row':count,'holds with all proposed tower laws':holds,
                                       'excluded by mixed word at an admitted stage':excluded})
                    assert excluded
        rows_per_file[name] = count
    return {'rows per file': rows_per_file, 'totals': dict(total),
            'rows by maximum number of parts on one bottom block': dict(part_counts),
            'rows by weighting and outside count':
            {f'{w}({b}), {k} outside':cnt for (w,b,k),cnt in sorted(configuration.items())},
            'maximum outside births': max(k for w,b,k in configuration),
            'rows holding a reading in admitted stages': 0, 'exceptions screened': exceptions,
            'seconds': round(perf_counter()-begin,3)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', type=int, default=None,
                        help='first N rows of each of the same six input files')
    args = parser.parse_args()
    print(json.dumps(main(args.pilot), indent=2))
