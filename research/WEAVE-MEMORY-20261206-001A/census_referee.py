"""Independent small-size census using archived raw offers and boundary relabelings."""

from argparse import ArgumentParser
from itertools import permutations
import json
from pathlib import Path
from time import monotonic
from types import SimpleNamespace

from engine import Rule, from_rows
from literal import full_menu
from search import state_digest


def boundary_orbit(rows):
    """All cyclic boundary orientations and every interior permutation."""
    n = max(v for row in rows for v in row) + 1
    incidence = {}
    for a, b, c in rows:
        for pair in ((a, b), (a, c), (b, c)):
            incidence[pair] = incidence.get(pair, 0) + 1
    around = {}
    for (a, b), count in incidence.items():
        if count != 1:
            continue
        around.setdefault(a, []).append(b)
        around.setdefault(b, []).append(a)
    assert around and all(len(near) == 2 for near in around.values())
    start = next(iter(around))
    ring = [start]
    seen = {start}
    latest, prev = around[start][0], start
    while latest != start:
        assert latest not in seen
        seen.add(latest)
        ring.append(latest)
        a, b = around[latest]
        prev, latest = latest, a if b == prev else b
    assert seen == around.keys()
    inside = tuple(sorted(set(range(n)) - seen))
    size = len(ring)
    best = None
    for direction in (ring, ring[::-1]):
        for i in range(size):
            for rest in permutations(inside):
                names = direction[i:] + direction[:i] + list(rest)
                new_id = {vertex:j for j,vertex in enumerate(names)}
                image = tuple(sorted(tuple(sorted(new_id[v] for v in row)) for row in rows))
                if best is None or image < best:
                    best = image
    return best


def census(record):
    began = monotonic()
    rule = Rule(**record['rule'])
    current = {((0, 1, 2),)}
    steps = []
    for expected in record['complete_layers']:
        assert expected['classes'] == len(current)
        digest = state_digest(from_rows(rows).normalize() for rows in current)
        assert digest == expected['class_sha256']
        now = {'written':expected['knots'], 'classes':len(current),
               'main_key_digest_after_independent_construction':digest, 'total_wall_seconds':monotonic() - began}
        steps.append(now)
        print(record['mode'], now, flush=True)
        if 'all_candidate_decisions_from_layer' not in expected:
            break
        children = set()
        written = 0
        for rows in sorted(current):
            frame = SimpleNamespace(rows=rows, n=max(v for t in rows for v in t) + 1)
            offers = full_menu(frame, rule)
            written += len(offers)
            for t in offers:
                children.add(boundary_orbit((*rows, t)))
        assert written == expected['children_before_next_class_reduction']
        now['legal_writes_including_aliases_from_other_parents'] = written
        current = children
    return {'mode':record['mode'], 'verified':steps, 'wall_seconds':monotonic() - began}


if __name__ == '__main__':
    ap = ArgumentParser(description=__doc__)
    ap.add_argument('inputs', nargs='+', type=Path)
    ap.add_argument('--out', required=True, type=Path)
    args = ap.parse_args()
    independent = [census(json.loads(path.read_bytes())) for path in args.inputs]
    args.out.write_text(json.dumps(independent, indent=2)+'\n')
