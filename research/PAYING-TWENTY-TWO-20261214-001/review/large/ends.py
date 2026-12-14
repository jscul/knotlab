"""Exact first-draw tests which end the exterior daughter's comparison."""
from fractions import Fraction as F
import json
from math import comb
from plan import C, Planner, STUDY, choices, read, scan, subgroups


def check():
    records = read(STUDY/"reaches/discovery.json")["candidates"]
    _, book = C.seed()
    paid = {}
    for record in records[134:]:
        x = scan.actual_candidate(book.entries[0],record)
        W = frozenset(x.paid.output)
        [own] = [p for p in x.children if W<=p.names]
        [exterior] = [p for p in x.children if not W<=p.names]
        c,s = len(own.names),len(exterior.names)
        safe,ending = 0,0
        for pair,n in choices(subgroups(x.acting.transpositions,x.paid,own),W):
            g = C.R.step("exterior ending",pair,max(W)+1)
            omitted = x.acting.advance(g)
            safe += n
            if omitted is None or Planner.sterile(exterior,W,omitted):
                ending += n
        assert safe==comb(c-6,2)
        touch = comb(c,2)-safe
        rate = F(2*(ending+touch),c-1)
        paid[x.number]={"own":c,"exterior":s,"touch":touch,"disjoint_ending":ending,
                        "rate":str(rate),"exterior_factor":str(1-(rate-8)/(s+c))}
    return paid


if __name__ == "__main__":
    print(json.dumps(check(),indent=2))
