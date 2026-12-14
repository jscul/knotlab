"""Join each target first orbit to its own exact next rows."""
import argparse
import json
from collections import Counter
from itertools import islice
from math import comb
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from match import SIZES


def extra_slot(shape, old):
    positions = []
    position = 0

    def scan(site, parent):
        nonlocal position
        _, kind, exposed, children = site
        if kind == 0 and exposed == 6 and len(children) + parent == 1 and position != old:
            positions.append(position)
        position += exposed
        for child in children:
            scan(child, 1)

    scan(shape, 0)
    assert len(positions) <= 1
    return positions[0] if positions else -1


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("executable", type=Path)
    ap.add_argument("matches", type=Path)
    ap.add_argument("--limit", type=int)
    args = ap.parse_args()
    with args.matches.open() as f:
        cases = [json.loads(line) for line in islice(f, args.limit)]
    payload = bytearray()
    for tag, old, intact, tree in cases:
        extra = extra_slot(tree, old)
        assert int(old >= 0) + int(extra >= 0) == intact
        payload.extend([old + 1, extra + 1])
        SIZES.append_shape(tree, payload)
    reply = subprocess.run([args.executable.resolve()], input=payload, capture_output=True, check=True)
    raw = [json.loads(line) for line in reply.stdout.splitlines()]
    catalogue, where = [], {}
    each = [Counter() for _ in cases]
    routes = [Counter() for _ in cases]
    for parent, a, b, multiplicity, size, marks, row in raw:
        assert a != b and sum(n for n, _ in row) == comb(size, 2)
        for _, parts in row:
            assert sum(w for w, _ in parts) == size + 4
            assert sum(bool(mask & 8) for _, mask in parts) == 1
            assert all(w % 2 == 0 for w, _ in parts)
            for bit in (1, 2, 4):
                assert sum(bool(mask & bit) for _, mask in parts) <= bool(marks & bit)
        key = json.dumps([size, marks, row], separators=(",", ":"))
        if key not in where:
            where[key] = len(catalogue)
            catalogue.append([size, marks, row])
        each[parent][where[key]] += multiplicity
        routes[parent][size] += multiplicity
    expected = {"U": {24: 10}, "F": {24: 22}, "V": {22: 24, 24: 7}, "R": {22: 36, 24: 19}}
    signatures = {}
    for (tag, _, intact, _), route, local in zip(cases, routes, each, strict=True):
        assert route == expected[tag]
        key = (tag, intact, tuple(sorted(local.items())))
        signatures[key] = signatures.get(key, 0) + 1
    print(json.dumps({"second_rows": catalogue,
                      "first_choices": [[tag, intact, list(local), count]
                                        for (tag, intact, local), count in sorted(signatures.items())]},
                     separators=(",", ":")))


if __name__ == "__main__":
    main()
