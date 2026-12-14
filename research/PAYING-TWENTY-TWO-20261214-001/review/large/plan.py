"""Build price-independent local service bills for the four 26-name tables."""
import argparse
from collections import Counter
from functools import lru_cache
import gc
import json
from math import comb
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[1]
sys.path.insert(0, str(STUDY / "reaches"))
import scan

C = scan.C


def read(path):
    return json.loads(path.read_text())


def choices(groups, omit=frozenset()):
    groups = [tuple(x for x in g if x not in omit) for g in groups]
    groups = [g for g in groups if g]
    for i, g in enumerate(groups):
        if len(g) >= 2:
            yield tuple(sorted(g[:2])), comb(len(g), 2)
        for h in groups[i+1:]:
            yield tuple(sorted((g[0], h[0]))), len(g)*len(h)


def owner_size(parts, W):
    if not W:
        return 0
    chosen = [p for p in parts if W & p.names]
    assert not chosen or (len(chosen) == 1 and W <= chosen[0].names)
    return len(chosen[0].names) if chosen else 0


def opening(parts, W):
    c = owner_size(parts, W)
    sizes = sorted(len(p.names) for p in parts)
    if c:
        sizes.remove(c)
    return c, tuple(sizes)


def subgroups(groups, row, part):
    used = set(row.pair)
    all_groups = [tuple(x for x in g if x not in used and x in part.names) for g in groups]
    all_groups.append(tuple(x for x in row.output if x in part.names))
    out = tuple(g for g in all_groups if g)
    assert sum(map(len, out)) == len(part.names)
    return out


class Planner:
    def __init__(self, eligible, next_name, sharpen):
        self.eligible = eligible
        self.next_name = next_name
        self.sharpen = sharpen
        self.nodes = []
        self.ids = {}

    def node(self, size, inside, events=()):
        key = size, inside, events
        index = self.ids.get(key)
        if index is None:
            index = len(self.nodes)
            self.nodes.append(key)
            self.ids[key] = index
        return index

    @lru_cache(maxsize=32)
    def children(self, table, pair, level):
        row = C.R.step("referee", pair, self.next_name+6*level)
        kids = C.split(table.advance(row))
        return row, kids

    @staticmethod
    def sterile(part, W, omitted):
        kept = part.names-W
        assert kept<=omitted.names
        actual = part.projected(kept)
        alt = omitted.projected(kept)
        tested = alt.diagram.copy_to(alt.missing, actual.diagram)
        return actual.diagram.both(tested,actual.missing) == tested

    def plan(self, table, groups, W, omitted, level, depth):
        s = len(table.names)
        inside = bool(W & table.names)
        assert not inside or W <= table.names
        if self.sharpen and omitted is not None and self.sterile(table,W,omitted):
            return self.node(6, True)  # identically zero
        if depth == 0 or (inside and s <= 8):
            return self.node(s, inside)
        outcomes = Counter()
        for pair, n in choices(groups, W):
            row, kids = self.children(table, pair, level)
            sub = tuple(subgroups(groups, row, k) for k in kids)
            alt = omitted.advance(row) if self.sharpen and omitted is not None else None
            dead = omitted is not None and self.sharpen and alt is None
            keep = () if owner_size(kids, W) == 6 or dead else tuple(sorted(
                self.plan(k, g, W, alt, level+1, depth-1) for k, g in zip(kids, sub)))
            award = ()
            if len(kids) > 1 and (s <= 22 or (s,table.count) in self.eligible):
                watches = [p for p in C.birth_loss(table, row, kids) if W.isdisjoint(p)]
                if watches and omitted is not None:
                    if not self.sharpen:
                        alt = omitted.advance(row)
                    watches = alt is not None and any(omitted.offers(p) and alt.offers(p) for p in watches)
                if watches:
                    award = opening(kids, frozenset(row.output)) if s <= 22 else (-1, ())
            outcomes[(keep, award)] += n
        assert sum(outcomes.values()) == comb(s-6*inside, 2)
        events = tuple(sorted((n,keep,award) for (keep,award),n in outcomes.items()))
        return self.node(s, inside, events)


def build(representative, depth, exterior_only, sharpen, extra, extra_old):
    records = read(STUDY/"reaches/discovery.json")["candidates"]
    assert [r["type"] for r in records] == list(range(150))
    gates = {(len(r["prepayment_names"]),r["prepayment_missing_count"]) for r in records}
    saved = read(STUDY/"price/more.json")
    row = next(r for r in saved["tables"] if r["representative"] == representative)
    _, book = C.seed()
    by_type = {t:scan.actual_candidate(book.entries[0],records[t])
               for t in sorted({x[0] for x in row["exterior"] if x[0]>=0})}
    pre = by_type[representative].acting
    assert len(pre.names)==26
    groups = pre.transpositions
    old = [frozenset()] + [frozenset(w) for w,_ in row["old"]]
    # These stored receipts are entire exchange classes on the four actual tables.
    assert all(any(w == set(g) for g in groups) for w in old[1:])
    expected = {frozenset(w):Counter({(t,c,tuple(ext)):n for t,c,ext,n in e})
                for w,e in [([],row["exterior"]),*row["old"]]}
    if exterior_only:
        old = old[:1]
    plan = Planner(gates, max(pre.names)+1, sharpen)
    entries, seen = [], {w:Counter() for w in old}
    extended = set()
    for pair,n in choices(groups):
        targets = [t for t,x in by_type.items() if C.matching(pre,pair,x.acting,x.paid.pair) is not None]
        assert len(targets)<=1
        target = targets[0] if targets else -1
        service,kids = plan.children(pre,pair,0)
        first = frozenset(service.output)
        sub = [subgroups(groups,service,k) for k in kids]
        charges = []
        for w in old:
            if not w.isdisjoint(pair):
                charges.append(None)
                continue
            c,rest = opening(kids,w)
            seen[w][target,c,rest] += n
            earlier_depth = depth + int(bool(w) and w == old[-1] and target in extra_old)
            keep = [] if c==6 else [plan.plan(k,g,w,None,1,earlier_depth) for k,g in zip(kids,sub)]
            can_pay = target>=0 and any(w.isdisjoint(p) for p in C.birth_loss(pre,service,kids))
            charges.append([can_pay,keep])
        start = []
        if target>=0:
            steps = depth
            if target in extra and target not in extended:
                steps += 1
                extended.add(target)
            for k,g in zip(kids,sub):
                start.append([len(k.names),first<=k.names,plan.plan(k,g,first,pre,1,steps)])
            c, others = opening(kids,first)
            assert [c,list(others)] == saved["sources"][target-134]
        entries.append([pair,n,target,charges,start])
        plan.children.cache_clear()
        gc.collect()
    assert all(seen[w] == expected[w] for w in old) and extended==set(extra)
    return {"table":representative,"services":depth,"omission_through_all":sharpen,
            "extended":sorted(extended),"extended_old_on_last":extra_old,"old":[sorted(w) for w in old],
            "events":entries,"plans":plan.nodes}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("table",type=int,choices=[134,139,142,146])
    p.add_argument("services",type=int,choices=[0,1,2,3])
    p.add_argument("--exterior-only",action="store_true")
    p.add_argument("--sharpen",action="store_true")
    p.add_argument("--extra",type=int,nargs="*",default=[])
    p.add_argument("--extra-old",type=int,nargs="*",default=[])
    a = p.parse_args()
    print(json.dumps(build(a.table,a.services,a.exterior_only,a.sharpen,a.extra,a.extra_old),
                     separators=(",",":")))
