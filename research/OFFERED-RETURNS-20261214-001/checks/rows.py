"""Generate all table rows and all possible placements of the earlier receipt."""
import argparse
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from math import comb
from pathlib import Path
import json

DIR = Path(__file__).resolve().parent
SPEC = spec_from_file_location("table_entrance", DIR.parent / "horizons/menu.py")
menu = module_from_spec(SPEC)
SPEC.loader.exec_module(menu)
C = menu.C


def figure(pre):
    return (len(pre.names), pre.count, tuple(sorted(len(g) for g in pre.transpositions)))


def opening(item):
    W = set(item.paid.output)
    inside = next(q for q in item.children if W <= q.names)
    return len(inside.names), tuple(sorted(len(q.names) for q in item.children if q is not inside))


def size_row(pre, by_key, old):
    key = figure(pre)
    slots = [list(n for n in g if n not in old) for g in pre.transpositions]
    counts = Counter()
    for pair, n in C.orbits(pre.projected(pre.names - old) if old else pre, slots):
        target = [item.number for item in by_key[key]
                  if C.matching(pre,pair,item.acting,item.paid.pair) is not None]
        assert len(target) <= 1
        row = C.R.step("test", pair, max(pre.names)+1)
        parts = C.split(pre.advance(row))
        hold = next((p for p in parts if old and old <= p.names), None)
        assert not old or hold is not None
        w = len(hold.names) if old else 0
        out = tuple(sorted(len(p.names) for p in parts if p is not hold))
        counts[(target[0] if target else -1,w,out)] += n
    assert sum(counts.values()) == comb(len(pre.names)-len(old),2)
    return sorted((i, w, list(u), n) for (i,w,u),n in counts.items())


def collect(ledger):
    by_key = {}
    for x in ledger:
        by_key.setdefault(figure(x.acting),[]).append(x)
    tables = []
    observed = set()
    for items in by_key.values():
        for item in items:
            if item.number in observed:
                continue
            pre = item.acting
            full = size_row(pre, by_key, set())
            labels = {i for i,_,_,_ in full if i>=0}
            assert labels.isdisjoint(observed) and item.number in labels
            observed.update(labels)
            holds = []
            for group in pre.transpositions:
                # Inside an exchangeable class any six are equivalent. No actual receipt can
                # occupy two classes; requiring its six slots mixed is a necessary condition.
                if len(group) < 6:
                    continue
                old = set(sorted(group)[:6])
                d = pre.diagram
                if d.both(pre.missing,d.weight(old,(0,6))):
                    continue
                holds.append([sorted(old),size_row(pre,by_key,old)])
            tables.append({"representative":item.number, "size":len(pre.names),
                           "exterior":full, "old":holds})
    assert len(observed) == len(ledger)
    return {"sources":[opening(i) for i in ledger],"tables":tables}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--limit",type=int,default=112)
    args = p.parse_args()
    print(json.dumps(collect(menu.candidates(args.limit)),indent=2))
