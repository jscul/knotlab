"""Search a priced spread of distinct signed C/C settings and retain physical witnesses."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from math import comb, gcd, isqrt
from pathlib import Path
from subprocess import check_output
from time import monotonic

from screen_supply import (ROOT, FirstJoin, Section, Variant, cut_pins, describe_parent, digest, first_actual_cut_return,
                           first_source_rows, flags, holds_pair, pair_donors, parents_on, signed_states, source_snapshot, write_output)


STUDY = "GROWN-LOWER-SUPPLY-20261206-001"
PROTOCOL = Path("research", STUDY+"B", "separate_footprints.md")


def salt(*values):
    return int.from_bytes(sha256(repr(values).encode()).digest()[:8], "big")


def progression(size, tag, cap):
    if not size:
        return
    rank = salt(tag, "offset") % size
    jump = 1 + salt(tag, "step") % size
    while gcd(jump, size) != 1:
        jump = jump % size + 1
    for _ in range(min(size, cap)):
        yield rank
        rank = (rank+jump) % size


def unordered(rank):
    last = (1+isqrt(1+8*rank))//2
    return rank-comb(last, 2), last


def original_obstruction(board, panel):
    size = len(panel)
    for value in range(1 << (size-1)):
        # Fix one bit and use complementation for the other half.
        pins = tuple((v,(value >> i) & 1) for i,v in enumerate(panel))
        if board.witness(pins) is None:
            return {"full":False,"absent":pins,"words_checked_through_complement":2*(value+1)}
    return {"full":True,"words_checked_through_complement":1<<size}


def catalogue_keys(parents):
    aliases=defaultdict(list)
    for i,p in enumerate(parents):
        aliases[(p.pins,tuple(sorted(p.public)))].append(i)
    groups=sorted(aliases)
    shared=defaultdict(list)
    for i,(pins,public) in enumerate(groups):
        for name,value in pins:
            if name in public:
                shared[name,value].append(i)
    return groups,aliases,shared


def search(base, n, rid, binding, limit, tries):
    begin=monotonic()
    donors=pair_donors(base)
    with Section(base) as board:
        sources,ss=first_source_rows(board,donors,tuple(donors),FirstJoin,holds_pair)
        parents,ps=parents_on(board,sources)
        groups,aliases,shared=catalogue_keys(parents)
        print(rid,"sources",len(sources),"parents",len(parents),"settings",len(groups),round(monotonic()-begin,2),flush=True)
        names=[frozenset(dict(pins)) for pins,public in groups]
        original_rows=set(map(tuple,base))
        @lru_cache(maxsize=16384)
        def has_old_word(panel):
            return any(t in original_rows for t in combinations(panel,3))
        @lru_cache(maxsize=32768)
        def intact(pins):
            return board.witness(pins)
        @lru_cache(maxsize=65536)
        def repair(pins,cut):
            return first_actual_cut_return(board,pins,cut,(0,1))
        counts=Counter()
        strata=defaultdict(Counter)
        matches=[]
        seen_positive=set()
        cases=[]
        for name_value,ids in sorted(shared.items()):
            if len(ids)>1:
                cases.append((name_value,ids,comb(len(ids),2)))
        for tier in ("only-shared-name-in-footprints","allow-other-footprint-overlap"):
            if len(matches)>=8:
                break
            traversals=[iter(progression(N,(rid,tier,x),limit)) for x,ids,N in cases]
            for round_number in range(limit):
                for ((common,ids,N),order) in zip(cases,traversals,strict=True):
                    if len(matches)>=8:break
                    rank=next(order,None)
                    if rank is None:continue
                    l,r=unordered(rank)
                    g,h=ids[l],ids[r]
                    cohort=strata[f"{tier}/{common[0]}/{common[1]}"]
                    counts["setting_pair_visits"]+=1
                    cohort["visited"]+=1
                    if names[g] & names[h] != {common[0]}:continue
                    fixed=flags((*groups[g][0],*groups[h][0]))
                    if fixed is None:continue
                    panel=tuple(v for v,bit in fixed)
                    if has_old_word(panel):continue
                    counts["setting_pairs_without_contained_original_knot"]+=1
                    model=intact(fixed)
                    if model is None:continue
                    counts["intact_setting_pair_visits"]+=1
                    cohort["intact"]+=1
                    lhs,rhs=aliases[groups[g]],aliases[groups[h]]
                    for k in progression(len(lhs)*len(rhs),(rid,tier,common,rank,"physical"),tries):
                        i,j=lhs[k//len(rhs)],rhs[k%len(rhs)]
                        pp=(parents[i],parents[j]); cuts=pp[0].cuts+pp[1].cuts
                        counts["physical_visits"]+=1
                        if len(set(cuts))!=8:continue
                        if tier.startswith("only") and pp[0].footprint & pp[1].footprint!={common[0]}:continue
                        counts["eligible_eight_at_intact_setting"]+=1
                        cohort["eligible"]+=1
                        vv=[Variant("C",idx,None,p.pins,frozenset(dict(p.pins)),0) for idx,p in zip((i,j),pp,strict=True)]
                        returns=[]
                        for side,(v,p) in enumerate(zip(vv,pp,strict=True),1):
                            for slot,cut in enumerate(p.cuts):
                                w=repair(cut_pins(v,p,slot,fixed),cut)
                                if w is None:break
                                returns.append(w)
                            if len(returns)!=4*side:break
                        if len(returns)!=8:continue
                        key=(i,j)
                        if key in seen_positive:continue
                        seen_positive.add(key);cohort["positive"]+=1
                        rec={"rank":len(matches)+1,"case_id":rid+"-spread-"+str(len(matches)+1),"family":"CC",
                             "shared_public":list(common),"signed_original_pins":fixed,"relative_sign":1,
                             "complete_originals_hex":signed_states(model,n),
                             "cut_originals_hex":[{"lower_index":cut,"states_hex":signed_states(m,n)} for cut,m in zip(cuts,returns,strict=True)],
                             "parents":[describe_parent(v,p) for v,p in zip(vv,pp,strict=True)],
                             "original_footprints_intersection":sorted(pp[0].footprint & pp[1].footprint),
                             "original_projection":original_obstruction(board,panel)}
                        matches.append(rec)
                        print("SIGNED",rec["case_id"],rec["original_projection"],flush=True)
                        if len(matches)>=8:break
                if len(matches)>=8:break
                if all(round_number+1>=min(N,limit) for _,_,N in cases):break
    return {"schema_version":1,"roster_id":rid,"n":n,"base":base,"base_sha256":digest(base),"source_receipt":binding,
            "kind":"prospective search across signed settings", "source_counts":ss,"parent_counts":ps,
            "distinct_setting_groups":len(groups),"per_stratum_setting_limit":limit,"physical_aliases_per_setting":tries,
            "eligible_group_pairs_by_stratum":{f"{q[0]}/{q[1]}":N for q,_,N in cases},
            "counts":dict(counts)|{"signed_cuts_pass":len(matches),"signed_passes_saved":len(matches)},
            "visits_by_stratum":dict(strata),"passing_candidates":matches,"seconds":round(monotonic()-begin,3)}


def main():
    p=ArgumentParser()
    p.add_argument("--source",required=True,type=Path)
    p.add_argument("--target",required=True)
    p.add_argument("--release",required=True)
    p.add_argument("--supplement",required=True)
    p.add_argument("--output",required=True,type=Path)
    p.add_argument("--pilot",action="store_true")
    args=p.parse_args()
    assert check_output(["git","show",args.supplement+":"+str(PROTOCOL)],cwd=ROOT)==(ROOT/PROTOCOL).read_bytes()
    base,n,rid,binding=source_snapshot(args.source,args.release,args.target)
    if args.pilot:
        assert n==30
    q=search(base,n,rid+"-spread",binding,256 if args.pilot else 4096,4)
    q.update(supplement=args.supplement,timed_pilot=args.pilot)
    print(args.output,write_output(args.output,q),q["counts"],q["seconds"],flush=True)


if __name__=="__main__":
    main()
