"""Complete prefix search with physical menus and separate replays of each rival."""

import argparse
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations
import json

from early import EVEN,BOTH,SLOT,legal,local,oldloss,possibilities,row


def new_record(tape,actual,before,old_watches,r,stage):
    alternatives=[]
    for p in combinations(sorted(before[actual[0]]),2):
        if set(actual)==set(p):
            continue
        branch=tape+(row(SLOT+stage-3,p),)
        bm=local(branch)
        separated=bool(oldloss(before,bm))
        mask=sum(1<<i for i,v in enumerate(old_watches) if legal(bm,v))
        if mask or not separated:
            alternatives.append((branch,bm,mask,not separated))
    return stage,alternatives


def classify(records,targets,rich):
    tags=set()
    for stage,data in records:
        for pair in targets:
            preserve=pure_preserve=bypass=0
            unconditional_bypass=False
            for before,after,mask,pure in data:
                if not legal(before,pair):
                    continue
                if legal(after,pair):
                    preserve|=mask
                    if pure:
                        pure_preserve|=mask
                else:
                    bypass|=mask
                    unconditional_bypass|=pure
            if not preserve:
                continue
            t={"matched"}
            if pure_preserve:
                t.add("pure")
            if preserve & ~bypass:
                t.add("watch")
            if pure_preserve and not unconditional_bypass:
                t.add("any_old_pair")
            if pure_preserve & ~bypass and not unconditional_bypass:
                t.add("both")
                if not legal(rich,pair):
                    t.add("both_direct")
            if legal(rich,pair):
                t.add("incoming_saves")
            tags.update((stage,key) for key in t)
    return tags


def run(horizon,retire,limit):
    wgroup=set(row(SLOT,(0,1)).fresh)
    output=defaultdict(Counter)
    nodes=Counter()

    def visit(tape,rich,records,ancestors,weight,stage):
        old=local(tape)
        remaining=wgroup.intersection(old)
        opts=possibilities(old,6+4*(stage-1))
        assert not remaining or stage>3
        for ix,(p,prob) in enumerate(opts):
            if limit is not None and stage==3 and ix>=limit:
                break
            if retire and stage>3 and len(remaining-set(p))>2*max(horizon-stage-1,0):
                continue
            if retire and stage==horizon and remaining:
                continue
            r=row(SLOT+stage-3,p)
            nxt=tape+(r,)
            new=local(nxt)
            lost=oldloss(old,new)
            if retire and stage==3 and not lost:
                continue
            nodes[stage]+=1
            assert rich is not None and legal(local(rich),p)
            other=rich+(r,)
            om=local(other)
            earned=sorted(q for q in lost if legal(om,q))
            active=[]
            seen=[]
            if stage<horizon or lost:
                for rank,records0 in records:
                    updated=[]
                    passed=[]
                    for t,before,mask,pure in records0:
                        if not legal(before,p):
                            continue
                        child=t+(r,)
                        after=local(child)
                        updated.append((child,after,mask,pure))
                        if lost:
                            passed.append((before,after,mask,pure))
                    active.append((rank,updated))
                    seen.append((rank,passed))
            flags=set()
            if lost and (not retire or stage>3 and not remaining):
                flags.add("final_loss")
                for rank,key in classify(seen,lost,om):
                    flags.add(key)
                    flags.add(f"{key} {rank}-{stage}")
            if earned and stage<horizon and (not retire or stage==3):
                active.append(new_record(tape,p,old,earned,r,stage))
            mass=weight*prob
            for key in flags|{"total"}:
                output[stage][key]+=mass
            if earned:
                output[stage]["incoming"]+=mass
            occ=ancestors|flags
            if stage==horizon:
                for key in occ|{"total"}:
                    output["overall"][key]+=mass
            else:
                visit(nxt,other,active,occ,mass,stage+1)
    visit(EVEN,BOTH,[],set(),Fraction(24,45),3)
    return {"representatives":nodes,"weights":{t:{i:str(w) for i,w in d.items()}
                                                for t,d in output.items()}}


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--horizon",type=int,default=6)
    p.add_argument("--retire",action="store_true")
    p.add_argument("--limit",type=int)
    a=p.parse_args()
    print(json.dumps(run(a.horizon,a.retire,a.limit),indent=2))
