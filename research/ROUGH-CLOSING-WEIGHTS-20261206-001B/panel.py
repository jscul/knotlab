"""Measure full-state bond balls and ordinary step balls on the same finite roster."""

from collections import Counter
from itertools import combinations
from pathlib import Path
import gzip
import json
import os
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLDER = ROOT / 'research' / 'ROUGH-WEAVE-20261206-001M'
sys.path.insert(0, str(OLDER))
from balls import Roster, distances


BINARY = Path(os.environ.get('ROUGH_BOND_BINARY', '/tmp/rough-closing-bonds-001b'))


def first_names(rows, n):
    appeared = set()
    for i, t in enumerate(rows):
        appeared.update(t)
        if len(appeared) == n:
            return rows[:i+1]
    raise ValueError(f'tape exhausted before {n} distinctions')


def costs(roster):
    forward = [{w for w in out if (roster.colors[w]-roster.colors[v]) % 3 == 1}
               for v, out in enumerate(roster.graph)]
    table = [distances(forward, (v,)) for v in range(len(forward))]
    assert all(min(row) == 0 for row in table)
    return table


def bond_supports(roster, max_order, timeout=45):
    ds = costs(roster)
    body = '\n'.join([f'{len(ds)} {max_order}', *(' '.join(map(str, row)) for row in ds)])
    done = subprocess.run([str(BINARY)], input=body, capture_output=True,
                          text=True, timeout=timeout, check=True)
    bonds = [tuple(map(int, line.split())) for line in done.stdout.splitlines()]
    assert len(bonds) == len(set(bonds))
    assert {s for s in bonds if len(s) == 3} == roster.written
    return bonds


def paired(roster, supports, max_order):
    n = len(roster.graph)
    radius = max_order-1 if max_order else n-1
    bd = [[None]*n for _ in range(n)]
    for i in range(n):
        bd[i][i] = 0
    for s in supports:
        for x, y in combinations(s, 2):
            if bd[x][y] is None or len(s)-1 < bd[x][y]:
                bd[x][y] = bd[y][x] = len(s)-1
    ordinary = [distances(roster.graph, (x,)) for x in range(n)]
    rows = []
    for root in range(n):
        b = bd[root]
        step = ordinary[root]
        assert {i for i in range(n) if b[i] is not None and b[i] <= 2} == {root} | roster.graph[root]
        rows.append({
            'bond': [sum(v is not None and v<=r for v in b) for r in range(radius+1)],
            'step': [sum(v<=r for v in step) for r in range(radius+1)],
            'bond_outside_step': [sum(v is not None and v<=r<d for v,d in zip(b,step)) for r in range(radius+1)],
            'step_outside_bond': [sum(d<=r and (v is None or r<v) for v,d in zip(b,step)) for r in range(radius+1)],
            'distance_to_selvage': min(step[v] for v in roster.boundary)
        })
    return rows, bd


def read_tape(path):
    with gzip.open(path, 'rt') as f:
        raw = json.load(f)
    return raw['knots']
