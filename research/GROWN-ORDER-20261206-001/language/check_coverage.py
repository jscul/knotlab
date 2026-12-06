"""Check late target windows against the archived chronological square list."""

import argparse
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
SOURCE, = (ROOT / "proofs" / "GROW-FACE-20261110-001A").glob("*/check.py")
WIDTH = 12
BASE = 40


def archive_positions(last):
    spec = spec_from_file_location("november_spiral", SOURCE)
    source = module_from_spec(spec)
    spec.loader.exec_module(source)
    order = source.spiral_cells(last)
    assert len(order) == len(set(order)) == (2 * last + 1) ** 2
    return order, {q: t for t, q in enumerate(order)}


def representative(q):
    a, b = q
    m = max(abs(a), abs(b))
    if abs(abs(a) - abs(b)) > 2 * WIDTH:
        p = (BASE if a > 0 else -BASE, 0) if abs(a) == m else (0, BASE if b > 0 else -BASE)
        return p, "side"
    def inward(x):
        return x - (m - BASE) if x > 0 else x + (m - BASE)
    return (inward(a), inward(b)), "corner"


def prior_mask(position, age):
    a, b = position
    t = age[position]
    return bytes(age[(a + i, b + j)] < t for i in range(-WIDTH, WIDTH + 1)
                 for j in range(-WIDTH, WIDTH + 1))


def verify(rings):
    order, age = archive_positions(max(rings) + WIDTH)
    cached = {}
    checks = []
    for r in rings:
        if r <= BASE:
            raise ValueError("test rings must exceed the representative ring")
        kinds = Counter()
        destinations = set()
        for q in order[(2 * r - 1) ** 2 : (2 * r + 1) ** 2]:
            p, kind = representative(q)
            assert max(map(abs, p)) == BASE
            if p not in cached:
                cached[p] = prior_mask(p, age)
            assert prior_mask(q, age) == cached[p]
            kinds[kind] += 1
            destinations.add(p)
        assert sum(kinds.values()) == 8 * r
        checks.append({"ring": r, "target_squares": 8 * r,
                       "window_addresses_per_square": (2 * WIDTH + 1) ** 2,
                       "representatives_on_ring_40": len(destinations),
                       "counts": dict(kinds)})
    return checks


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rings", type=int, nargs="*", default=[41, 80])
    args = parser.parse_args()
    print(json.dumps(verify(args.rings), indent=2))
