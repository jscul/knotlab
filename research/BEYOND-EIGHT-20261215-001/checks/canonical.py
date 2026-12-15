"""Finite primitive checks, including one deliberate failure of erasure."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'WHY-EIGHT-20261215-001' / 'checks'))
from start import verdict, by_weight


def run(test):
    n, F = test
    v = verdict(n, by_weight(n, F))
    assert v['is_knot'] == all(j-i > 1 for i, j in zip(F, F[1:]))
    return dict(arity=n, missing_weights=F, **v)


if __name__ == '__main__':
    tests = [(12, list(range(2, 12, 2)))]
    # All the symmetric seeds at the even arities in the bounded control.
    for n in (4, 6, 8, 10):
        for mask in range(1, 1 << (n//2 + 1)):
            f = [j for j in range(n+1) if mask >> min(j, n-j) & 1]
            if all(j-i > 1 for i, j in zip(f, f[1:])):
                tests.append((n, f))
    tests.append((6, [1, 2, 4]))
    with ThreadPoolExecutor(max_workers=4) as pool:
        print(json.dumps(list(pool.map(run, tests)), indent=2, sort_keys=True))
