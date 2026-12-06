"""C/C search in an original panel whose full projection follows from the three native types."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from itertools import combinations,product
from math import comb
import json
from pathlib import Path

from lower_supply import (ARTIFACTS, BITS, Snapshot, both_signed, describe,
                          four_cause_parents, leaf, leaf_pins, merged)


def proper_typed_source(snap,public,a,b):
    axes=(*public,a[0],b[0])
    table=set()
    for digits in product(BITS,repeat=4):
        pins=tuple(sorted(zip(axes,digits)))
        for sign in BITS:
            # Eliminating the three fresh letters gives an output equal to any one of the four original donors.
            if sign in digits[2:] or any(snap.permits(merged(pins,((h,sign),))) for h in (a[1],b[1])):
                table.add(digits+(sign,))
    return len(table)<32 and all(len({w[:i]+w[i+1:] for w in table})==16 for i in range(5))


def source_roles(snap):
    groups=defaultdict(list)
    counts=Counter()
    for public in sorted(snap.donors):
        all_feeders=[p for a,b in snap.donors if not ({a,b}&set(public)) for p in ((a,b),(b,a))]
        for shared,anchor in (public,public[::-1]):
            major_type=anchor//27
            feeders=[p for p in all_feeders if p[0]//27==major_type]
            for word in product(BITS,repeat=2):
                pins=tuple(zip(public,word))
                forced={}
                for m,h in feeders:
                    weak=merged(pins,((m,1),(h,0)))
                    core=snap.necessary_cuts(weak)
                    if core is None or not snap.permits(merged(pins,((m,1),(h,1)))):
                        continue
                    choices=[d for d in core if snap.holds((m,h),d) and snap.permits(weak,d)]
                    if choices:
                        forced[m,h]=choices
                for a,b in combinations(forced,2):
                    if set(a)&set(b):
                        continue
                    first=leaf(public,word,(a,b))
                    fixed=leaf_pins(first)
                    # The original pins are always freely realisable in this panel class.
                    assert snap.permits(fixed)
                    options=[]
                    for own,cross in ((a,b),(b,a)):
                        need=merged(fixed,((own[1],0),(cross[1],1)))
                        cross_only=merged(pins,((cross[0],1),(cross[1],0)))
                        options.append([d for d in forced[own] if snap.holds(cross,d) and not snap.permits(cross_only,d)
                                        and snap.permits(need,d)])
                    paid=[(i,j) for i,j in product(*options) if i!=j]
                    if not paid:
                        continue
                    if not proper_typed_source(snap,public,a,b):
                        continue
                    key=shared,major_type,dict(pins)[shared]
                    groups[key].extend((first,assignment) for assignment in paid)
                    counts["signed_first_sources"]+=1
                    counts["first_cut_assignments"]+=len(paid)
    return groups,counts


def run(stream,level,cap):
    raw=next(r for r in json.loads((ARTIFACTS/f"growth-{stream}.json").read_bytes())["snapshots"] if level in r["target_sizes"])
    snap=Snapshot(raw)
    result={}
    witness=None
    try:
        sources,counts=source_roles(snap)
        for (shared,main,sign),rows in sorted(sources.items()):
            parents=four_cause_parents(snap,rows)
            eligible=0
            checked=0
            by_name,by_cut=defaultdict(int),defaultdict(int)
            for index,parent in enumerate(parents):
                marker=1<<index
                for v,_ in parent["pins"]:
                    if v!=shared:
                        by_name[v]|=marker
                for d in parent["cuts"]:
                    by_cut[d]|=marker
            everyone=(1<<len(parents))-1
            for i,left in enumerate(parents):
                options=everyone & (-1 << (i+1))
                for v,_ in left["pins"]:
                    if v!=shared:
                        options &= ~by_name[v]
                for d in left["cuts"]:
                    options &= ~by_cut[d]
                eligible+=options.bit_count()
                while options and witness is None and checked<cap:
                    bit=options&-options
                    options^=bit
                    right=parents[bit.bit_length()-1]
                    fixed=merged(left["pins"],right["pins"])
                    assert fixed is not None and all(v==shared or v//27==main for v,_ in fixed)
                    checked+=1
                    signed=both_signed(snap,fixed,(left,right))
                    if signed is not None:
                        witness={"shared_physical_original":shared,"common_sign":sign,"main_type":main,
                                 "parents":[describe(left),describe(right)],"signed":signed}
            result[f"{shared}/{main}/{sign}"]={"first_cut_assignments":len(rows),"parents":len(parents),
                "parent_comparisons":comb(len(parents),2),"eligible":eligible,"signed_tested":checked}
        return {"stream":stream,"level":level,"sources":dict(counts),"strata":result,
                "total":{k:sum(s[k] for s in result.values()) for k in ("parents","parent_comparisons","eligible","signed_tested")},
                "witness":witness}
    finally:
        snap.close()


if __name__=="__main__":
    p=ArgumentParser()
    p.add_argument("--stream",type=int,required=True)
    p.add_argument("--level",type=int,required=True)
    p.add_argument("--cap",type=int,default=10000)
    p.add_argument("--out",type=Path)
    opt=p.parse_args()
    result=run(opt.stream,opt.level,opt.cap)
    if opt.out:
        opt.out.write_text(json.dumps(result,separators=(",",":"))+"\n")
    print(result["sources"],result["total"],result["witness"] is not None)
