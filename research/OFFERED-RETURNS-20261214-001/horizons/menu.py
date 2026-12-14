"""Reconstruct the marked-pair orbit and first two charges from the named table."""
import argparse
import json
from fractions import Fraction as F
from importlib.util import module_from_spec, spec_from_file_location
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = spec_from_file_location("fresh_tables", ROOT / "roster/fresh.py")
fresh = module_from_spec(SPEC)
SPEC.loader.exec_module(fresh)
C = fresh.C


def candidates(limit):
    ledger = json.loads((ROOT / "roster/results.json").read_text())
    ledger["candidates"] = ledger["candidates"][:limit]
    return fresh.reload_candidates(ledger)[1].entries


def coverage(entry):
    pre = entry.acting
    a = len(pre.names)
    v = a + 4
    result = []
    for other, count in C.orbits(pre, pre.transpositions):
        image = C.matching(pre, entry.paid.pair, pre, other)
        if image:
            result.append([list(other), count])
    intact = []
    for part in entry.children:
        if len(part.names) == a and part.count == pre.count:
            for other, count in C.orbits(part, part.transpositions):
                if C.matching(pre, entry.paid.pair, part, other):
                    intact.append([list(other), count])

    def stop_rate(part):
        q = len(part.names)
        if q <= 8:
            return F(1)
        return 1 - F(comb(q-6, 2), comb(q, 2))

    W = set(entry.paid.output)
    gate = F(0)
    first = F(0)
    expires = F(0)
    sizes = {}
    groups = C.safe_groups(entry.acting, entry.paid)
    for part in entry.children:
        q = len(part.names)
        for pair, count in C.orbits(part, groups):
            mass = F(2*count, v*(q-1))
            row = C.R.step("first", pair, max(W)+1)
            if W.intersection(pair):
                expires += mass
                continue
            _, daughters, _, restored = fresh.successor(entry.children, ((0, pre),), row)
            if restored:
                first += mass
                gate += mass
            else:
                live = next(p for p in (*daughters, *(x for x in entry.children if x is not part))
                            if W.issubset(p.names))
                size = len(live.names)
                sizes[size] = sizes.get(size, F(0)) + mass
                if size > 8:
                    gate += mass * (1 - F(size, v+4)*stop_rate(live))
                elif size == 8:
                    gate += mass * (1 - F(8, v+4))
    assert first + sum(sizes.values()) + expires == 1
    return {"type": entry.number, "a": a, "orbit": result,
            "share": F(sum(m for _, m in result), comb(a, 2)), "dormant_ready": intact,
            "first_link": first, "touched": expires, "remaining_by_size": sizes, "p": gate,
            "daughters": sorted(len(c.names) for c in entry.children)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", default=112, type=int)
    args = parser.parse_args()
    print(json.dumps([coverage(entry) for entry in candidates(args.limit)], indent=2, default=str))
