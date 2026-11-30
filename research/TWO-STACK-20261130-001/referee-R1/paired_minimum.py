"""Test seven direct lower laws jointly enforcing two crossing upper laws on four blocks."""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations, product
from math import comb
import json
from pathlib import Path
from time import perf_counter


TRIPLES = list(product(range(3), repeat=3))
LOW = [0, 1, 2, 4]
# A state here names the minority member (if present) in each zero-majority block.
DEMANDS = [[(1 << c, 0) if not (a >> i & 1 or b >> j & 1)
            else (0, 1 << c) if (a >> i & 1 and b >> j & 1) else (0, 0)
            for i,j,c in TRIPLES] for a,b in product(LOW,repeat=2)]


def catalogue(size, limit):
    signatures = Counter()
    examples = {}
    for selected in combinations(range(27), size):
        if selected[0] >= limit:
            break
        impossible = permits_zero = 0
        for case, demands in enumerate(DEMANDS):
            ones = zeros = 0
            for t in selected:
                x, y = demands[t]
                ones |= x
                zeros |= y
            if ones & zeros:
                impossible |= 1 << case
            elif ones.bit_count() < 2:
                permits_zero |= 1 << case
        key = (impossible, permits_zero)
        signatures[key] += 1
        examples.setdefault(key, selected)
    return signatures, examples


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    pilot = parser.parse_args().pilot
    start = perf_counter()
    catalogues = {k: catalogue(k, 1 if pilot else 27) for k in range(2,6)}
    rows = []
    for small, large in ((2,5),(3,4),(4,4)):
        a, ex_a = catalogues[small]
        b, ex_b = catalogues[large]
        hits = 0
        first = None
        for (deny_a, fail_a), n in a.items():
            for (deny_b, fail_b), m in b.items():
                if not (fail_a & ~deny_b or fail_b & ~deny_a):
                    hits += n*m
                    if first is None:
                        first = [[TRIPLES[i] for i in ex_a[deny_a,fail_a]],
                                 [TRIPLES[i] for i in ex_b[deny_b,fail_b]]]
        rows.append(dict(split=[small,large], pairs=sum(a.values())*sum(b.values()),
                         qualifying_pairs=hits, first_example=first))
    if not pilot:
        assert all(sum(catalogues[k][0].values()) == comb(27,k) for k in catalogues)
        (Path(__file__).with_suffix('.json')).write_text(json.dumps(rows, indent=2)+'\n')
    print(json.dumps(dict(rows=rows, seconds=perf_counter()-start)))
