"""Reproduce the two-triple entrance, its two controls and their exact draw prices."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import prod
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root / "TWO-RETURNS-20261215-001" / "finite"))
from endpoints import (Tape, actual, check_j_pretype, factor, odds_at_fixed_exterior,
                       verify_factor, word_filter, word_pay, word_permission)
from restart import family_window, home, law


def build(pilot,gate,strong):
    t=Tape()
    if strong:
        t.rows[5]["pair"]=(13,14)
        t.rows[5]["tag"]="redeem the four-single protected pair"
    t.spend_c()
    s=t.append(t.t,"redeem T")
    x=t.append(s[:2],"S double")
    y=t.append((s[2],x[0]),"S single")
    k=t.append((x[1],y[0]),"reserve K")
    spare=t.append((x[2],y[1]),"surplus six")
    def odd(v,tag):
        left=t.append(v[:2],tag+" first double")
        right=t.append(v[2:4],tag+" second double")
        t.append((left[0],right[0]),tag+" first cross")
        t.append((v[4],left[1]),tag+" second cross")
        return left
    surplus_first=odd(spare,"surplus")
    a,z,four=s[3:],x[3:],y[2:]
    entrance=len(t.rows)
    u=t.append(four[:2],"old four double")
    r=four[2:]
    w=t.append((a[0],z[0]),"middle g")
    g=len(t.rows)
    middle=(a[1],k[0])
    info={"entrance":entrance,"groups":(a,z,four,k),"k":k,"g":g,"middle":middle,
          "g_rival":(r[0],u[0]),"f_rival":(t.a[0],t.a[-1]),"s":s,"w":w}
    if pilot:
        return t,info
    if gate:
        t.append((t.a[1],t.b[1]),"close the older redemption comparison")
    if strong:
        t.append(a[1:],"redeem A pair")
        t.append(z[1:],"redeem Z pair")
        t.append((spare[5],surplus_first[2]),"second surplus odd check")
    t.append((r[1],u[1]),"common guard test")
    left=odd(w,"force W odd")
    t.append((w[5],left[2]),"last original W")
    info["open"]=len(t.rows)
    info["target_groups"],info["final"]=t.open_j(k,"terminal J")
    return t,info


def branch(diagram,words,tape,start,rival,watch_ranks,end,open_at,k):
    state=words[start-1]
    results={}
    parity=None
    for row in tape.rows[start-1:end]:
        rank=row["rank"]
        pair=rival if rank==start else row["pair"]
        status=word_permission(diagram,state,pair)
        if status!="offered":
            return status,rank,results,parity
        if rank in watch_ranks:
            before=word_permission(diagram,state,watch_ranks[rank])
        state=word_pay(diagram,state,row,pair)
        if rank in watch_ranks:
            results[rank]=(before,word_permission(diagram,state,watch_ranks[rank]))
        if rank==open_at:
            parity=bool(odds_at_fixed_exterior(diagram,state,k))
    return "complete",end,results,parity


def main():
    p=ArgumentParser()
    p.add_argument("mode",choices=("pilot","gated","ungated","strong"))
    p.add_argument("--rivals",type=int,nargs="+")
    p.add_argument("--limit",type=int,default=0)
    args=p.parse_args()
    law.LIMIT=15
    t,v=build(args.mode=="pilot",args.mode!="ungated",args.mode=="strong")
    d,words,physical=actual(t)
    f,g,j=t.source,v["g"],len(t.rows)
    groups=v["groups"]
    names=tuple(sorted(n for group in groups for n in group))
    assert sorted(home(physical[v["entrance"]],names[0]).names)==list(names)
    expected=word_filter(d,names,range(1,len(names),2))
    for gp in groups:
        expected=d.and_(expected,word_filter(d,gp,range(1,len(gp))))
    verify_factor(d,words[v["entrance"]],names,expected)
    watches={f:t.source_watch,g:v["middle"]}
    if j>g:
        watches[j]=v["final"]
        factor(d,words[v["open"]],v["k"],{2,4})
        check_j_pretype(d,words[j-1],v["target_groups"])
    for start,finish,issue in [(f,g,t.c)]+([(g,j,v["w"])] if j>g else []):
        paid={u for row in t.rows[start:finish-1] for u in row["pair"]}
        assert set(issue)<=paid
    for n,pair in watches.items():
        assert (word_permission(d,words[n-1],pair),word_permission(d,words[n],pair))==("offered","refused")
    print("indices",f,g,j,"rosters",groups,"watches",watches)
    print("actual",[(r["rank"],r["pair"],r["acting_part"],r["lost_meetings"]) for r in t.rows])
    for n,alt in ((f,v["f_rival"]),(g,v["g_rival"])):
        result=branch(d,words,t,n,alt,watches,j,v.get("open",-1),v["k"])
        print("named rival",n,alt,result,flush=True)
        if n==f:
            assert result[2][g]==("offered","offered") and result[2][f]==("offered","offered")
            if j>g:
                bypass=args.mode=="ungated"
                assert result[2][j]==("offered", "offered" if bypass else "refused")
                assert result[3] is bypass
        elif j>g:
            assert result[2][g]==result[2][j]==("offered","offered") and result[3]
    if j>g:
        print("prices seed/f-source-global/f-source-family/g-after-family",
              prod(r["price"] for r in t.rows),prod(r["price"] for r in t.rows[f:]),
              prod(r[3] for r in family_window(t.rows,physical,f,j)),
              prod(r[3] for r in family_window(t.rows,physical,g,j)))
    if args.rivals:
        checks=Counter()
        for n in args.rivals:
            old=t.rows[n-1]["pair"]
            future={u for row in t.rows[n:j] for u in row["pair"]}|set(watches[j])
            possible=sorted(home(physical[n-1],old[0]).names)
            complete=[]
            groups=defaultdict(list)
            for alt in combinations(possible,2):
                if set(alt)==set(old):
                    continue
                if (set(alt)-set(old))&future:
                    checks["required name missing"]+=1
                    continue
                signature=tuple(sorted((law.origin(u), u if u in old else 0) for u in alt))
                groups[signature].append(alt)
            print("precheck",n,"orbit count",len(groups),"roster",len(possible),flush=True)
            for alts in groups.values():
                alt=alts[0]
                if args.limit and sum(checks[x] for x in ("restored","not restored","missing","refused"))>=args.limit:
                    break
                st,why,out,odd=branch(d,words,t,n,alt,{j:watches[j]},j,-1,())
                if st=="complete":
                    st="restored" if out[j]==("offered","offered") else "not restored"
                    if st=="restored":
                        complete.extend(alts)
                checks[st]+=len(alts)
            if not args.limit:
                assert sum(checks.values())==len(possible)*(len(possible)-1)//2-1
                if args.mode=="strong":
                    assert len(complete)=={8:6,19:3,20:21}.get(n,0)
            print("earlier alternatives",n,dict(checks),"restore",complete,flush=True)
            checks.clear()
if __name__=="__main__":
    main()
