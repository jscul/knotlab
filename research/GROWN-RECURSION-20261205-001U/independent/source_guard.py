"""No tail writes. Check necessary old-state conditions for O's fixed alternating law."""
from collections import Counter
from contextlib import ExitStack
from itertools import combinations, product
import json
from verify import HERE, OLDER, actual, complement, digest, full, originals, pairs, replay, require, sealed_input, solver


def solve(sat, assignments):
    return sat.solve(assumptions=tuple((n+1) if bit else -n-1 for n,bit in assignments))


def reversed_map(reverse):
    return {real:paid for paid,real in reverse.items()}


def possible_bypass(sat, assumptions, names, sign):
    return next((hex(full(sat)) for n,bit in zip(names,sign)
                 if solve(sat,assumptions+[(n,int(complement(bit)))])),None)


def stale_pair(sat,mapped_pair,stage):
    a,u=mapped_pair
    for pair in combinations(sorted({v for knot in stage for v in knot}),2):
        if tuple(sorted(mapped_pair))==pair:
            continue
        for x,y in product((0,1),repeat=2):
            units=[(pair[0],x),(pair[1],y)]
            # The old faithful relation realizes each two-name assignment.
            # Value 0 of a new holder is forbidden exactly if every old extension fixes a=u=0.
            if not solve(sat,units+[(a,1)]) and not solve(sat,units+[(u,1)]):
                require(solve(sat,units),"Two-name openness failed")
                return {"old_pair":pair,"old_values":[x,y],"forced_00_on":mapped_pair,"witness":hex(full(sat))}
    return None


def audit(omitted):
    base,events=sealed_input(); rows,h=actual(base,events,omitted)
    real,_,_,arms=replay(base,rows,h)
    quartet=(28,32,35,h)
    frames={"without58":(quartet,"0000"),"without54":(OLDER,"0100"),"lower":(OLDER,"0100"),"introduced":(OLDER,"0100")}
    grown=range(27,max(map(max,real))+1)
    summary={}
    with ExitStack() as stack:
        cut={role:stack.enter_context(solver(data[0])) for role,data in arms.items()}
        paid={role:stack.enter_context(solver(data[1])) for role,data in arms.items()}
        maps={role:reversed_map(data[3]) for role,data in arms.items()}
        donors={role:pairs(data[1]) for role,data in arms.items()}
        first_fresh={}
        for u in quartet:
            kept=tuple(v for v in quartet if v!=u)
            counts=Counter();examples={}; survivors=[]
            for a in grown:
                if a in quartet:continue
                rawp=tuple(sorted((a,u)))
                if rawp not in donors["physical"]:continue
                counts["physical_intro_payers"]+=1
                lacks=[r for r in arms if tuple(sorted(maps[r][v] for v in (a,u))) not in donors[r]]
                if lacks:
                    examples.setdefault("unpaid",{"A":a,"lost_in":lacks});continue
                counts["common_intro_payers"]+=1
                pins0=[(v,0) for v in kept]+[(u,1)]
                if not all(solve(cut["physical"],pins0+[(a,val)]) for val in (0,1)):continue
                counts["A_both_values_in_source_sector"]+=1
                for y in grown:
                    if y in quartet or y==a:continue
                    units=pins0+[(a,0),(y,0)]
                    if solve(cut["physical"],units):continue
                    counts["physical_odd_guards"]+=1
                    failures={}
                    for role,(axes,old) in frames.items():
                        counter=possible_bypass(cut[role],units,axes,old)
                        if counter:failures[role]=counter
                    if failures:
                        examples.setdefault("cut_bypass",{"A":a,"Y":y,"countermodels":failures});continue
                    counts["all_raw_guards"]+=1
                    if (a,u) not in first_fresh:
                        blocks={}
                        for role,data in arms.items():
                            pair=tuple(maps[role][v] for v in (a,u))
                            obstruction=stale_pair(paid[role],pair,data[1])
                            if obstruction:blocks[role]=obstruction
                        first_fresh[a,u]=blocks
                    blocks=first_fresh[a,u]
                    if blocks:
                        examples.setdefault("fresh_gate_obstruction",{"A":a,"Y":y,"roles":blocks})
                    else:
                        counts["all_raw_guards_and_first_payer_fresh_lawful"]+=1
                        survivors.append((a,y))
            summary[u]={"roles":dict(counts),"examples":examples,"survivors_A_Y":survivors}
    cohorts={}
    for a,y in summary[h]["survivors_A_Y"]:
        axes=tuple(v for v in quartet if v!=h)+(h,a)
        by_sign={}
        for t in (0,1):
            s=str(t); left=s*3+str(1-t)
            by_sign[s]={str(v):len(originals(real,axes,left+str(v))) for v in (0,1)}
            by_sign[s]["old_omissions"]={r:len(originals(arms[r][0],quartet,s*4)) for r in frames}
        cohorts[f"{a},{y}"]=by_sign
    return {"omitted":omitted,"physical_sha256":digest(real),"four_grown":quartet,"counts_by_retired_holder":summary,
            "newest_holder_original_cohorts_by_anchor_value_per_sign":cohorts,
            "second_reading":"0101/1010 contains two signs of each kind, outside the retained-three-equal source reduction",
            "sampled_continuations":0,"new_physical_laws_tested":0}


if __name__=="__main__":
    result={"two_grown_writes":audit((55,57)),"observed_all_four_writes":audit(())}
    (HERE/"source_guard.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    for name,value in result.items():
        print(name,value["newest_holder_original_cohorts_by_anchor_value_per_sign"])
