"""Conditional whole-family orders, reconstructed from physical holders at every cut."""

import argparse
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations,combinations_with_replacement
from math import comb
import json

from links import follow, loss, offered, parts, row, template, where


# All third controls use one actual independent six reached through the registered seed introduction.
START, STEPS, WS, RIVALS, IDS = template(False)
THIRD = next(i for i,s in enumerate(STEPS) if s[0]=="three")
PREFIX = STEPS[:THIRD]
SLOT = START.slot+THIRD
EVEN = follow(START,PREFIX,WS,{})[1]
BOTH = follow(START,PREFIX,WS,{"incoming":RIVALS["incoming"]})[1]
BASE = IDS["q"][0]


def pb(p):
    return tuple(a+BASE-9 for a in p)


def local(tape):
    return {n: part for part in parts(tape) for n in part if n>=BASE}


def legal(d,p):
    return p[0] in d and p[1] in d[p[0]]


def oldloss(d,dd):
    by_side = defaultdict(list)
    for n,v in d.items():
        if n in dd:
            by_side[v].append(n)
    return {tuple(sorted((a,b))) for names in by_side.values()
            for a,b in combinations(names,2) if dd[a]!=dd[b]}


def source(n):
    return (n-BASE)//6


def possibilities(d,oldN):
    assert len(d)==oldN
    for group in {p for p in d.values()}:
        gs=defaultdict(list)
        for n in sorted(group):
            gs[source(n)].append(n)
        for a,b in combinations_with_replacement(gs.values(),2):
            within=a is b
            w=comb(len(a),2) if within else len(a)*len(b)
            if w:
                yield (a[0],b[1] if within else b[0]),Fraction(2*w,oldN*(len(group)-1))


def physical_cases(side):
    original = pb((12,16 if side=="U" else 21))
    opening = local(EVEN)
    actual = EVEN+(row(SLOT,original),)
    rich = BOTH+(row(SLOT,original),)
    old = sorted(oldloss(opening,local(actual)))
    assert len(old)==20
    assert all(legal(local(rich),e) for e in old)
    alts = []
    for p in combinations(sorted(opening),2):
        if p==original:
            continue
        tup=EVEN+(row(SLOT,p),)
        d=local(tup)
        saved=sum(1<<i for i,e in enumerate(old) if legal(d,e))
        pure=not oldloss(opening,d)
        if pure or saved:
            alts.append((tup,d,p,saved,pure))
    return actual,rich,alts,old


def classify(later,alts,early):
    if not later:
        return set(),{}
    flags={"loss"}
    details={}
    for e in later:
        restore = [0,0]
        bypass = [0,0]
        bare = []
        saved_by = []
        for d,dd,p,msk,pure in alts:
            if not legal(d,e):
                continue
            if legal(dd,e):
                restore[0] |= msk
                if pure:
                    restore[1] |= msk
                saved_by.append((p,msk,pure))
            else:
                bypass[0] |= msk
                if pure:
                    bypass[1] |= msk
                    bare.append(p)
        for idx,name in enumerate(("matched","no_split")):
            if restore[idx]:
                flags.add(name)
            if restore[idx] & ~bypass[idx]:
                flags.add(name+"_necessary")
        if restore[1] & ~bypass[1] and not bare:
            flags.add("strong_no_split")
        details[e]=dict(rescue=restore,shortcut=bypass,all_pure_shortcuts=bare,rescues=saved_by)
    return flags,details


def census(side,depth,limit):
    actual,rich,alternatives,earlier = physical_cases(side)
    totals=defaultdict(Counter)
    counts=Counter()

    def visit(tape,d,odd,alts,prev,stage,weight):
        options=list(possibilities(d,6+4*(stage-1)))
        assert sum(m for _,m in options)==1
        for p,share in options[:limit if stage==4 else None]:
            counts[stage]+=1
            r=row(SLOT+stage-3,p)
            nxt=tape+(r,)
            nd=local(nxt)
            pay=weight*share
            targets=oldloss(d,nd)
            other, tested = [], []
            rich_next=None
            if stage<depth or targets:
                if odd is not None and legal(local(odd),p):
                    rich_next=odd+(r,)
                for alt,ad,rr,mask,pure in alts:
                    if legal(ad,p):
                        at=alt+(r,)
                        pd=local(at)
                        other.append((at,pd,rr,mask,pure))
                        tested.append((ad,pd,rr,mask,pure))
            flags,detail=classify(targets,tested,earlier)
            if rich_next is not None and targets:
                rn=local(rich_next)
                for e,ent in detail.items():
                    if ent["rescue"][0] and legal(rn,e):
                        flags.add("incoming_restores_matched")
            past=prev|flags
            for f in flags|{"total"}:
                totals[stage][f]+=pay
            if stage==depth:
                for f in past|{"total"}:
                    totals["any"][f]+=pay
            else:
                visit(nxt,nd,rich_next,other,past,stage+1,pay)
    visit(actual,local(actual),rich,alternatives,set(),4,Fraction(1))
    return {"counts":counts,"fractions":{j:{k:str(p) for k,p in w.items()} for j,w in totals.items()}}


def examples(side):
    actual,rich,alts,early=physical_cases(side)
    tail=[(21,22),(17,23),(18,24)] if side=="U" else [(16,22),(17,23),(18,24)]
    target=pb((19,25) if side=="U" else (25,33))
    prior=pb((13,26) if side=="U" else (13,16))
    assert prior in early
    out=Counter()
    named={}
    for alt,d,p,msk,pure in alts:
        if not pure:
            continue
        track=alt
        for i,q in enumerate(tail,1):
            if not legal(d,pb(q)):
                out["suffix_failed"]+=1
                break
            prev=d
            track+=(row(SLOT+i,pb(q)),)
            d=local(track)
        else:
            remained = legal(local(alt),prior)
            if not legal(prev,target):
                status="target_missing_before"
            elif legal(d,target):
                status="target_preserved"
            else:
                status="target_lost"
            key=status+("; earlier_watch_kept" if remained else "; earlier_watch_spent")
            out[key]+=1
            named.setdefault(key,[n-BASE+9 for n in p])
    return {"third_watch":[n-BASE+9 for n in prior],"later_watch":[n-BASE+9 for n in target],
            "counts":out,"first_example":named}


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--depth",type=int,default=6)
    p.add_argument("--limit",type=int)
    p.add_argument("--side",default="UC")
    args=p.parse_args()
    print(json.dumps({s:{"tree":census(s,args.depth,args.limit),"examples":examples(s)}
                      for s in args.side},indent=2))
