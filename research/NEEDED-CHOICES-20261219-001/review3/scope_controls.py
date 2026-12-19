"""Small counterexamples for the precise common-anchor and exchange hypotheses."""

from itertools import combinations,product
import json
import time


def oriented(pairs, signs):
    words=set()
    for first in product((0,1),repeat=len(pairs)):
        w=0
        for bit,(a,b),s in zip(first,pairs,signs):
            w|=bit<<a
            w|=(bit^1^s)<<b
        words.add(w)
    return words


def two_switch():
    tables={}
    spans={}
    for flags in product((0,1),repeat=2):
        pairs=[]
        for i,flag in enumerate(flags):
            a,b,c,d=range(4*i,4*i+4)
            pairs+= [(a,c),(d,b)] if flag else [(a,b),(d,c)]
        def reading(w):
            return ((w&3).bit_count()%2) + 2*((w&48).bit_count()%2)
        changes={0}
        for a,b in pairs:
            v=reading(1<<a)^reading(1<<b)
            changes |= {old^v for old in changes}
        cells=set()
        for s in product((0,1),repeat=4):
            raw=oriented(pairs,s)
            common=sum((1^bit)<<i for bit,i in zip(s,(0,3,4,7)))
            actual={reading(w) for w in raw}
            assert actual=={reading(common)^v for v in changes}
            for y in (0,1):
                # One unspent bit sets the fixed total, common to both matchings.
                if not y or 3 not in actual:
                    cells.add((s,y))
        tables[flags]=cells
        spans[flags]=changes
    assert len({frozenset(s) for s in spans.values()})==4
    assert all(tables.values()) and len({frozenset(s) for s in tables.values()})==4
    return {"spans":[sorted(v) for v in spans.values()],"word_profile_counts":[len(v) for v in tables.values()]}


def lost_anchor():
    outs=[]
    for pairs in (((0,1),(2,3)),((2,3),(0,1))):
        cells=set()
        for s in product((0,1),repeat=2):
            raw=oriented(pairs,s)
            for z in (0,1):
                if all((w.bit_count()+z)%2==0 and (w&3).bit_count()%2==0 for w in raw):
                    cells.add((s,z))
        outs.append(cells)
    assert outs[0]!=outs[1] and all(outs)
    return {"span_in_both":[0],"different_named_profiles":len(outs[0]^outs[1])}


def exchange(m):
    # g, m separate x bits and one letter fixing even total.
    h={w for w in range(1<<(m+2)) if w.bit_count()%2==0 and
       (not (w&1) or not ((w>>1)&((1<<m)-1)))}
    failed=[]
    for u,v in product(h,repeat=2):
        diff=[i for i in range(m+2) if (u^v)&(1<<i)]
        for a in diff:
            if not any((u^(1<<a)^(1<<b)) in h for b in diff if b!=a):
                failed.append((u,v,a))
    assert bool(failed)==(m>=2)
    return {"words":len(h),"failed_exchange_requests":len(failed),"one":failed[:1]}


if __name__=="__main__":
    then=time.perf_counter()
    data={"two_switches":two_switch(),"unanchored":lost_anchor(),
          "outside_readings":{m:exchange(m) for m in (1,2,3,4)}}
    data["seconds"]=round(time.perf_counter()-then,4)
    print(json.dumps(data,indent=2))
