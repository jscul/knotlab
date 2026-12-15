"""Run the canonical CLI on the stated binary primitives, with a failed erasure."""
from itertools import product
import json, os, subprocess, sys


def verdict(r, missing):
    names = 'abcdefghijklmno'[:r]
    cnf = ';'.join(' '.join(('~' if b else '') + x for x, b in zip(names, w))
                   for w in missing)
    command = [sys.executable, '-B', '-m', 'knotlab', 'check', '--cnf', cnf,
               '--loops', *names[:-1], '--contact', names[-1], '--json']
    raw = subprocess.check_output(command, env={**os.environ, 'PYTHONPATH': 'tools'})
    return {k: v for k, v in json.loads(raw).items() if isinstance(v, bool)}


def by_weight(r, weights):
    return [w for w in product(range(2), repeat=r) if sum(w) in weights]


if __name__ == '__main__':
    # A six-name pilot took 0.04s. Under 30 CLI checks, r <= 10.
    rows = {}
    for r, weights in [(3,[0,2]),(4,[2]),(5,[1,3]),(6,[2,4]),(7,[0,2,5,7]),
                       (8,[0,2,4,6,8]),(8,[2,4,6]),(8,[1,3,5,7]),
                       (8,[1,3,5,7,8]),(8,[0,2,6,8]),(8,[3,5]),(8,[0,3,5,8]),
                       (8,[2,6]),(8,[0,4,8]),(8,[4]),(8,[1,7]),(8,[0,8]),
                       (9,[1,3,6,8]),(9,[1,8]),(10,[2,4,6,8])]:
        row = verdict(r, by_weight(r, weights))
        expected = all(y-x>1 for x,y in zip(sorted(weights), sorted(weights)[1:]))
        assert row['is_knot'] == expected
        rows[f'{r} missing {weights}'] = row
    print(json.dumps(rows, indent=2, sort_keys=True))
