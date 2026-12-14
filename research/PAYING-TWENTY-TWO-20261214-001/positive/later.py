"""A later, fully paid cut for the first inconclusive marked type, 141."""

import argparse
from fractions import Fraction as F
import json
from math import comb

from returns import C, HERE, Tape, advance, mark, triple
from tape import FRESH, RESERVE, load


LIVE = load("horizons/live.py","paying_live")
UNIT = 10**12


def root():
    tape=Tape()
    arms=triple(tape,tape.entrance,"opening")
    advance(tape,arms,"old","prepare")
    mark(tape,arms,"old",(0,0,2,1),"source")
    _,book=C.seed()
    factors=book.entries[0].children
    for row in tape.rows[35:]:
        part=next(p for p in factors if set(row.pair)<=p.names)
        children=C.split(part.advance(row))
        factors=tuple(p for p in factors if p is not part)+children
    assert len(part.names)==26 and row.pair==(225,243) and part.count==17748000
    return C.Candidate(141,part,row,children,(),())


def later_share(source,depth,lookahead):
    share,stock_mean,leaves,nodes=F(0),F(0),0,0
    forward,forward_stock=F(0),F(0)
    size=len(source.acting.names)+4
    def visit(j,parts,alts,groups,mass,stock):
        nonlocal share,stock_mean,leaves,nodes,forward,forward_stock
        nodes+=1
        if j==depth:
            leaves+=1
            current=size+4*j
            previous={source_id:{k for k,p in enumerate(parts) if LIVE.possible(p,old)}
                      for source_id,old in alts}
            occupied=set.union(set(),*previous.values())
            n=sum(len(parts[k].names) for k in occupied)
            share+=mass*F(n,current)
            stock_mean+=mass*len(stock)
            if lookahead:
                # Only retained old comparisons can give the next cause.
                # A changed paid part may divide; keep its entire descendant family.
                forward_stock+=mass*len(stock)
                for k,part in enumerate(parts):
                    for pair,m in C.orbits(part,groups):
                        alive=set.union(set(),*(previous[a] for a,t in alts if set(pair)<=t.names))
                        if not alive:
                            continue
                        weight=mass*F(2*m,current*(len(part.names)-1))
                        active=sum(len(parts[l].names) for l in alive)+4*(k in alive)
                        forward+=weight*F(active,current+4)
                        if k in alive and len(part.names)==26 and part.count==source.acting.count:
                            if C.matching(part,pair,source.acting,source.paid.pair):
                                forward_stock+=weight
            return
        if not alts and not stock:
            return
        for part in parts:
            for pair,m in C.orbits(part,groups):
                new_stock=tuple(t for t in stock if t.isdisjoint(pair))
                if not new_stock and not any(set(pair)<=a.names for _,a in alts):
                    continue
                row=C.R.step("service "+str(j+1),pair,max(source.paid.output)+1+6*j)
                prior,kids,alt,restored=FRESH.successor(parts,alts,row)
                if restored:
                    if len(prior.names)==26 and C.matching(prior,pair,source.acting,source.paid.pair):
                        new_stock+= (frozenset().union(*(k.names for k in kids)),)
                    alt.append((j+1,C.joined(parts)))
                others=tuple(p for p in parts if p is not prior)
                keep=tuple(tuple(n for n in g if n not in pair) for g in groups)
                branch=mass*F(2*m,(size+4*j)*(len(prior.names)-1))
                visit(j+1,others+kids,alt,tuple(g for g in keep if g)+(row.output,),branch,new_stock)
    visit(0,source.children,[(0,source.acting)],C.safe_groups(source.acting,source.paid),F(1),())
    result={"depth":depth,"live_share":share,"stock":stock_mean,"nodes":nodes,"terminal_nonempty":leaves}
    if lookahead:
        result.update(next_share_upper=forward,next_stock_upper=forward_stock)
    return result


def ceiling(x,y):
    return -((-x)//y)


def capacity(source, service, begin, end):
    a=len(source.acting.names)
    labels,total,reserved=service
    assert total==comb(a,2)
    sizes=set(reserved)
    for s in reserved:
        sizes.update(range(s,a,4))
    price=0
    copy=UNIT
    fees=dict.fromkeys(sizes,0)
    for j in range(end-1,begin-1,-1):
        S=a+4+4*j
        h=max(0,ceiling(labels*copy+sum(count*fees[s] for s,count in reserved.items()),total))
        if not h:
            break
        price+=h
        copy=ceiling((S-a-4)*copy,S)
        fees={s:ceiling((S-s)*fee+s*((fees[s+4] if s+4<a else 0)-h),S) for s,fee in fees.items()}
    return F(price,UNIT)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--depth",type=int,required=True,choices=(2,3,4))
    parser.add_argument("--last",type=int,default=1024)
    parser.add_argument("--lookahead",action="store_true")
    args=parser.parse_args()
    source=root()
    values=later_share(source,args.depth,args.lookahead)
    menu=RESERVE.service(source)
    reference=json.loads((HERE.parent/"reaches/ranks.json").read_text())["restarts"]["141"]["reservation"]
    assert F(menu[0],menu[1])==F(reference["menu"]["share"])
    if args.depth==2:
        assert values["live_share"]==F(reference["live"]["upper_share"]) and values["stock"]==0
    upper=F(0)
    cut=args.depth+int(args.lookahead)
    share=values.get("next_share_upper",values["live_share"])
    stock=values.get("next_stock_upper",values["stock"])
    for n in range(cut,args.last+1):
        value=stock+share*capacity(source,menu,cut,n)
        if value>=1:
            break
        upper=max(upper,value)
    values.update(through=n-int(value>=1),max_upper=upper,first_miss=[n,value] if value>=1 else None)
    print(json.dumps(values,default=str,indent=2))


if __name__=="__main__":
    main()
