"""For a stage found by the exact search: is there an order of its knots that the pair law can grow, one birth at a time?

An order k1, ..., km is grown when k1 is the start knot and each later knot holds a pair of names already held together in
an earlier knot, its third name being either present already (an old third) or new (a fresh name), and every prefix stage
passes the archived gate (`growth.faithful`; cadence one, as on the stored one-law histories). Depth-first search over
orders, pruning on the gate. Names in no knot are ignored.

Run from the repository root:
  .venv/bin/python -B research/PARITY-STAGE-20261208-001/orders.py '[[0,1,4],[...]]'
"""
from functools import lru_cache
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth   # noqa: E402


def grown_orders(knots, limit=1):
    knots = [tuple(sorted(k)) for k in knots]
    found = []

    @lru_cache(maxsize=None)
    def ok(prefix):
        return growth.faithful(list(prefix))

    def held(prefix):
        return {frozenset(p) for k in prefix for p in ((k[0], k[1]), (k[0], k[2]), (k[1], k[2]))}

    dead = set()   # knot sets from which no order completes (the rest depends only on the set)

    def dfs(prefix, rest):
        if len(found) >= limit:
            return
        if not rest:
            found.append(list(prefix)); return
        key = frozenset(prefix)
        if key in dead:
            return
        before = len(found)
        h = held(prefix)
        for k in sorted(rest):
            if not any(frozenset(p) in h for p in ((k[0], k[1]), (k[0], k[2]), (k[1], k[2]))):
                continue
            nxt = tuple(sorted(prefix + (k,)))
            if ok(nxt):
                dfs(prefix + (k,), rest - {k})
        if len(found) == before:
            dead.add(key)

    for k0 in sorted(knots):
        dfs((k0,), frozenset(knots) - {k0})
    return found


if __name__ == '__main__':
    ks = json.loads(sys.argv[1])
    print(grown_orders(ks, limit=3))
