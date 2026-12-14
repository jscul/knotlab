"""Two physical protected openings and a direct BDD check of the two-service rows."""
import argparse
from collections import Counter
import importlib.util
from itertools import combinations
import json
from math import comb
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1] / "OFFERED-RETURNS-20261214-001"
SPEC = importlib.util.spec_from_file_location("old_roster", OLD / "roster/check.py")
C = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = C
SPEC.loader.exec_module(C)


def physical(tag):
    d = C.DIAGRAM()
    names = frozenset(range(20))
    def guard(i):
        return d.either(d.parity((i,i+1),1),d.parity((i+2,i+3),1))
    conditions = [d.parity(names,0)] + [guard(i) for i in (0,4,8)]
    if tag == "V":
        conditions += [guard(12),guard(16)]
        core_groups = [(1,5), (8,9), (10,11), (12,13), (14,15), (16,17), (18,19), tuple(range(20,26))]
    else:
        conditions += [d.weight(range(12,18),range(1,6)),d.either(d.parity((18,19),1),d.parity(range(8),1))]
        core_groups = [(18,19), (1,5), tuple(range(20,26)), (8,9), (10,11), tuple(range(12,18))]
    before = C.Reading(names,d,d.all(conditions))
    issuer = C.R.step("issuer", (0,4), 20)
    whole = before.advance(issuer)
    parts = C.split(whole)
    assert {p.names for p in parts if len(p.names)==2} == set(map(frozenset,[(2,3),(6,7)]))
    core = next(p for p in parts if len(p.names)==20)
    return before, whole, core, core_groups


def write(reading,pair,start):
    result=reading.advance(C.R.step("service",pair,start))
    assert result is not None
    return result


def restoration(before,whole):
    # A formerly detached pair still admits equal values if the issuer alone is absent.
    actual, prior = whole,before
    watch=(30,34)
    for number,pair in enumerate([(2,3),(26,27),(28,32),(29,33)]):
        if number == 3:
            assert actual.offers(watch) and prior.offers(watch)
        actual=write(actual,pair,26+6*number)
        prior=write(prior,pair,26+6*number)
    assert not actual.offers(watch) and prior.offers(watch)


def active_counts(main,omitted):
    direct=Counter()
    for a,b in combinations(sorted(main.names-set(range(20,26))),2):
        latest=write(main,(a,b),26)
        parts=C.split(latest)
        shared=main.names-set(range(20,26))-{a,b}
        lost=[(x,y) for i,p in enumerate(parts) for q in parts[i+1:]
              for x in p.names&shared for y in q.names&shared]
        if not lost: continue
        if not omitted.offers((a,b)):
            direct["undefined"]+=1
            continue
        prior=write(omitted,(a,b),26)
        direct["direct" if any(omitted.offers(w) and prior.offers(w) for w in lost) else "defined without restoration"]+=1
    return direct


def live_V():
    d=C.DIAGRAM()
    names=frozenset(range(20))
    odd=lambda slots:d.parity(slots,1)
    whole=lambda start:range(start,start+4)
    guard=lambda start:d.either(odd((start,start+1)),odd((start+2,start+3)))
    K=[4,5,6,7,*whole(12),*whole(16)]
    D=[8,9,10,11]
    core=d.all([d.parity(names,0),guard(12),guard(16),
                d.either(odd((4,5)),odd(K[2:])),guard(8),
                d.any([odd((2,3)),d.parity(K,0),d.parity(D,0)])])
    omitted=C.Reading(names,d,core)
    actual=write(omitted,(6,10),20)
    parts=C.split(actual)
    assert {p.names for p in parts if len(p.names)==2}==set(map(frozenset,[(4,5),(8,9)]))
    main=next(p for p in parts if len(p.names)==20)
    local=d.all([d.parity(main.names,1),d.weight(range(20,26),range(1,6)),
                 guard(0),guard(12),guard(16)])
    assert main.diagram.copy_to(main.missing,d)==local
    _,previous,_,_=physical("V")
    relabel=dict(enumerate([6,7,4,5,10,11,8,9,0,1,2,3,*range(12,26)]))
    assert C.same_relation(previous,actual,{j:relabel[j] for j in previous.names})
    g,watch=(2,7),(0,12)
    assert actual.offers(watch) and omitted.offers(watch)
    assert not write(actual,g,26).offers(watch) and write(omitted,g,26).offers(watch)
    direct=active_counts(main,omitted)
    assert direct["direct"]==44 and sum(direct.values())==84
    print("live V",sorted(direct.items()),"fixed witness",g,watch)
    return main,omitted,[(0,1),(2,3),(7,),(11,),(12,13),(14,15),(16,17),(18,19),tuple(range(20,26))]


def live_R():
    d=C.DIAGRAM()
    names=frozenset(range(20))
    guard=lambda i:d.either(d.parity((i,i+1),1),d.parity((i+2,i+3),1))
    root=d.all([d.parity(names,0),guard(0),guard(4),guard(8),d.weight(range(12,18),range(1,6)),
                d.any([d.parity((18,19),1),d.parity(range(4),0),d.parity(range(4,8),0)])])
    omitted=C.Reading(names,d,root)
    actual=write(omitted,(0,4),20)
    _,previous,main,_=physical("R")
    assert previous.diagram.copy_to(previous.missing,actual.diagram)==actual.missing
    g,watch=(1,8),(18,12)
    assert actual.offers(watch) and omitted.offers(watch)
    assert not write(actual,g,26).offers(watch) and write(omitted,g,26).offers(watch)
    direct=active_counts(main,omitted)
    assert direct["direct"]==44 and sum(direct.values())==72
    print("live R",sorted(direct.items()),"fixed witness",g,watch)
    return main,omitted,[(1,),(5,),(8,9),(10,11),tuple(range(12,18)),(18,19),tuple(range(20,26))]


def exterior(tag):
    from match import target_rows
    d=C.DIAGRAM()
    full=frozenset(range(20))
    guard=lambda i:d.either(d.parity((i,i+1),1),d.parity((i+2,i+3),1))
    cond=[d.parity(full,0)]+[guard(i) for i in (0,4,8)]
    groups=[(i,i+1) for i in range(0,12,2)]
    if tag=="U":
        cond.extend([guard(12),guard(16)])
        groups.extend((i,i+1) for i in range(12,20,2))
    else:
        V=tuple(range(14,20))
        cond.extend([d.weight(V,range(1,6)),d.either(d.parity((12,13),1),d.parity(V,0))])
        groups.extend([(12,13),V])
    source=C.Reading(full,d,d.all(cond))
    row=Counter()
    for pair,n in payments(groups):
        post=write(source,pair,20)
        ps=split_groups(post,groups,pair,20)
        sizes=list(map(lambda p:len(names(p)),ps))
        genuine=int(sum(size>(6 if j==0 else 0) for j,size in enumerate(sizes))>=2)
        key=(genuine,0,sizes[0],tuple(sorted(sizes[1:])))
        row[key]+=n
    assert row=={(loss,old,new,tuple(rest)):n for (loss,old,new,rest),n in target_rows()[tag]}
    print(tag,"all physical choices",sum(row.values()),"matched the target schedule")


def later(tag,limit):
    main,omitted,groups=live_V() if tag=="laterV" else live_R()
    W=frozenset(range(20,26))
    J=frozenset(range(26,32))
    totals=Counter()
    both=Counter()
    seen=0
    for first,first_n in payments(groups):
        if W.intersection(first): continue
        paid=write(main,first,26)
        first_parts=split_groups(paid,groups,first,26)
        large=first_parts[0]
        bundle=names(large)
        if len(bundle) not in (22,24): continue
        assert W|J<=bundle
        if limit is not None and seen>=limit: break
        seen+=1
        previous=write(omitted,first,26)
        first_shared=main.names-W-set(first)
        first_is_direct=any(omitted.offers((x,y)) and previous.offers((x,y))
                            for i,p in enumerate(first_parts) for q in first_parts[i+1:]
                            for x in names(p)&first_shared for y in names(q)&first_shared)
        part=paid if bundle==paid.names else paid.projected(bundle)
        causes=physical_losses=safe=0
        for second,second_n in payments(large):
            if W.intersection(second): continue
            safe+=second_n
            output=write(part,second,32)
            ps=split_groups(output,large,second,32)
            surviving=bundle-W-set(second)
            lost=[(x,y) for i,p in enumerate(ps) for q in ps[i+1:]
                  for x in names(p)&surviving for y in names(q)&surviving]
            if not lost: continue
            physical_losses+=second_n
            if not previous.offers(second): continue
            trial=write(previous,second,32)
            if any(previous.offers(w) and trial.offers(w) for w in lost):
                causes+=second_n
        assert safe==comb(len(bundle)-6,2)
        totals[len(bundle),physical_losses,causes]+=first_n
        if first_is_direct:
            both[len(bundle),physical_losses,causes]+=first_n
    print(tag,"(width,physical losses,direct losses): first multiplicity",
          sorted(totals.items()))
    print(tag,"first itself direct",sorted(both.items()))


def payments(groups):
    for i,left in enumerate(groups):
        if len(left)>=2:
            yield (left[0],left[1]),comb(len(left),2)
        for right in groups[i+1:]:
            yield (left[0],right[0]),len(left)*len(right)


def split_groups(post,groups,pair,start):
    fresh=tuple(range(start,start+6))
    parts=[[fresh]]
    for group in groups:
        part=tuple(n for n in group if n not in pair)
        if not part:
            continue
        joint=next((j for j in parts if post.offers((part[0],j[0][0]))),None)
        if joint is None:
            parts.append([part])
        else:
            joint.append(part)
    return parts


def names(part):
    return frozenset(n for group in part for n in group)


def run(tag,limit):
    omitted,whole,core,groups=physical(tag)
    restoration(omitted,whole)
    W=frozenset(range(20,26))
    companion=frozenset(range(12,18)) if tag=="R" else frozenset()
    index=json.loads((HERE/"second.json").read_text())
    tables={json.dumps(row,separators=(",",":")):i for i,row in enumerate(index["second_rows"])}
    first_results=Counter()
    tested=checked=direct=0
    for pair,m in payments(groups):
        if W.intersection(pair): continue
        post=write(core,pair,26)
        parts=split_groups(post,groups,pair,26)
        surviving=core.names-W-set(pair)
        losses=[(x,y) for i,p in enumerate(parts) for q in parts[i+1:]
                for x in names(p)&surviving for y in names(q)&surviving]
        if losses:
            prior=write(omitted,pair,26)
            direct+=m*any(omitted.offers(w) and prior.offers(w) for w in losses)
        tested+=m
        large=parts[0]
        bundle=names(large)
        size=len(bundle)
        if size not in (22,24) or (limit is not None and checked>=limit): continue
        checked+=1
        fresh=frozenset(range(26,32))
        marks=[(1,W),(2,fresh),(4,companion)]
        mask=sum(bit for bit,old in marks if old and old<=bundle)
        local=post.projected(bundle) if len(parts)>1 else post
        count=Counter()
        for second,n in payments(large):
            paid=write(local,second,32)
            outcome=sorted((len(ns),sum(bit for bit,old in marks+[(8,frozenset(range(32,38)))]
                                       if old and old<=ns))
                           for ns in map(names,split_groups(paid,large,second,32)))
            count[tuple(outcome)]+=n
        seq=[[n,list(parts)] for parts,n in sorted(count.items())]
        key=json.dumps([size,mask,seq],separators=(",",":"))
        assert key in tables
        first_results[tables[key]]+=m
    assert tested==91 and direct==0
    if limit is None:
        assert any(t==tag and k==(1 if tag=="V" else 2) and dict(row)==first_results
                   for t,k,row,n in index["first_choices"])
    print(tag,"safe pairs",tested,"actual direct targets inside",direct,
          "outside omission restored",True,"second rows",checked,"first-pair multiplicities",sum(first_results.values()))


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("tags",nargs="*",default=["V","R"])
    ap.add_argument("--limit",type=int)
    args=ap.parse_args()
    for tag in args.tags:
        if tag=="liveV": live_V()
        elif tag=="liveR": live_R()
        elif tag in ("laterV","laterR"): later(tag,args.limit)
        elif tag in ("U","F"): exterior(tag)
        else:
            assert tag in ("V","R")
            run(tag,args.limit)
