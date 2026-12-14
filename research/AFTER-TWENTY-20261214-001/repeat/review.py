"""Independent control of the 112–125 rank scope and the overlap of the two paths."""

import argparse
from fractions import Fraction as F
import json
from math import comb
from pathlib import Path

from tape import C, candidate


EPIC = Path(__file__).resolve().parents[1]
SCALE = 10**15


def transitions(e):
    m = len(e.acting.names)
    reserved, matched = {}, 0
    for pair, count in C.orbits(e.acting, e.acting.transpositions):
        if C.matching(e.acting,e.paid.pair,e.acting,pair):
            matched += count
        row = C.R.step("probe", pair, max(e.acting.names)+1)
        for part in C.split(e.acting.advance(row)):
            size = len(part.names)
            still_ready = size == m and part.count == e.acting.count and any(
                C.matching(e.acting,e.paid.pair,part,q)
                for q,_ in C.orbits(part,part.transpositions))
            if not still_ready:
                reserved[size] = reserved.get(size,0)+count
    return matched, reserved


def price(m, share, count, reserved, horizon):
    sizes = set(reserved)
    for s in reserved:
        sizes.update(range(s,m,4))
    cost = 0
    copy = SCALE
    fee = dict.fromkeys(sizes,0)
    def up(x,y):
        return -((-x)//y)
    for rank in range(horizon-1,1,-1):
        total = m+4*(1+rank)
        allowed = max(0,up(count*copy+sum(n*fee[s] for s,n in reserved.items()),comb(m,2)))
        if not allowed:
            break
        cost += allowed
        fee = {s:up((total-s)*w+s*((fee[s+4] if s+4<m else 0)-allowed),total)
               for s,w in fee.items()}
        copy = up((total-m-4)*copy,total)
    return share*cost/SCALE


def replay_one(start, base, record):
    factors = start.children
    suffix = []
    for i, old in enumerate(record["correspondence"],1):
        row = C.R.step("family "+str(i),old["paid"],old["issued"][0])
        assert list(row.output) == old["issued"]
        prior = next(p for p in factors if set(row.pair) <= p.names)
        children = C.split(prior.advance(row))
        factors = tuple(p for p in factors if p is not prior) + children
        suffix.append(row)
    assert set(record["prepayment_names"]) == prior.names and record["prepayment_missing_count"] == prior.count
    assert [list(x) for x in sorted((sorted(p.names) for p in children),key=lambda x:(len(x),x))] == record["resulting_parts"]
    full = (*base,*suffix)
    tags = record["replacing_witnesses"]
    source, _, watch = tags[0]
    skip = base[-1].role if source == 0 else suffix[source-1].role
    for omitted,wanted in (((),["written","refused"]),((skip,),["written","written"])):
        replayed = C.CHECK.raw_tape(full,omitted)
        assert replayed[1] is None and C.CHECK.raw_comparison(replayed,len(full),watch)["watch_before_after"] == wanted
    return C.Candidate(record["type"],prior,row,children,tuple(suffix),tuple(tags))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--pilot",action="store_true")
    args = p.parse_args()
    original = json.loads((EPIC/"reached/reachable.json").read_text())
    base, start = C.seed()
    horizons = json.loads((EPIC/"ranks/horizons.json").read_text())
    assert [r["source"] for r in horizons] == list(range(112,126))
    tested = [113] if args.pilot else list(range(112,126))
    results = {}
    tested_entries = []
    proven = {()}
    for i in tested:
        e = replay_one(start.entries[0],base,original["candidates"][i])
        physical = tuple((r.pair,r.output) for r in e.tail)
        assert physical[:e.causes[0][0]] in proven
        proven.add(physical)
        tested_entries.append(e)
        row = horizons[i-112]
        assert e.number == i and e.causes
        book = C.Catalogue()
        book.buckets[(len(e.acting.names),e.acting.count)] = [e]
        census = C.Census(book,e,2,max(e.paid.output)+1,only=e.number).run()
        assert all(x["probability"] == 1 and x["fresh_distribution"] == {0:F(1)} for x in census)
        m = len(e.acting.names)
        count, reserved = transitions(e)
        assert F(count,comb(m,2)) == F(row["menu"]["share"])
        if i == 125:
            assert (m,count,reserved) == (24,216,{6:432,16:216,28:60})
        share = F(row["live"]["upper_share"])
        assert 0 <= share <= F(row["menu"]["p"])
        last = 12 if args.pilot else row["through"]
        highest = max(price(m,share,count,reserved,n) for n in range(3,last+1))
        assert highest < 1
        if not args.pilot:
            assert abs(highest-F(row["largest_upper"])) < F(1,10**7)
            if row["first_inconclusive"]:
                assert price(m,share,count,reserved,last+1) >= 1
        results[i] = {"through":last,"upper":str(highest),"marked":count}
    print(json.dumps(results,indent=2))
    if not args.pilot:
        for k in ("G20","J20","P20","guard20","advance22","G24","guardCross20"):
            e = candidate(k)
            hits = [q.number for q in tested_entries if C.matching(e.acting,e.paid.pair,q.acting,q.paid.pair)]
            print(k,hits)


if __name__ == "__main__":
    main()
