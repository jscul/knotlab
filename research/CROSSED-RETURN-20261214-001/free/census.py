"""Family prices for third losses after service two pays old with new.

No sample. A representative stands for permutations of still untouched names
of the same issue. Every third-payment rival is replayed on the suffix
representative, including those spending a subsequently required name.
"""
import argparse
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations
import json
from math import comb
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'KEPT-CHANGES-20261214-001/code'))
import law3 as L

Q,U,C = L.six(1), L.six(2), L.six(3)
Z, A = Q[3:], U[1:]


def cut(odd):
    # Just after two family services; odd is the incoming rival support.
    groups = ([L.Block([n], {0,1}) for n in Z] if odd else
              [L.Block([Z], {0,1})])
    return [L.Part(groups+[L.Block([n], {0,1}) for n in (A,C)], int(odd))]


def which(state):
    return {n:p for p in state for n in p.names}


def move(state, pay, j):
    x,y = pay
    for part in state:
        if x in part.varof and y in part.varof:
            assert L.meets(part,x,y)
            return [q for q in state if q is not part]+L.birth(part,x,y,L.six(j+1))
    return None


def losses(pre,post):
    after = which(post)
    return {tuple(sorted((a,b))) for part in pre
            for a,b in combinations([u for u in part.names if u in after],2)
            if after[a] is not after[b]}


def pairs(state):
    total = sum(len(p.names) for p in state)
    for part in state:
        groups = defaultdict(list)
        for name in sorted(part.names):
            groups[L.origin(name)].append(name)
        groups=list(groups.values())
        w=Fraction(2,total*(len(part.names)-1))
        for i, pool in enumerate(groups):
            if len(pool)>1:
                yield (pool[0],pool[1]), w*comb(len(pool),2)
            for prev in groups[:i]:
                yield (prev[0],pool[0]), w*len(prev)*len(pool)


def possible(part_map,e):
    x,y=e
    return x in part_map and part_map[x] is part_map.get(y)


def third(j):
    actual = (Z[0], (A if j=="U" else C)[0])
    state = cut(False)
    main = move(state,actual,3)
    opposed = move(cut(True),actual,3)
    lost = sorted(losses(state, main))
    assert len(lost)==20 and not losses(cut(True), opposed)
    assert all(possible(which(opposed), e) for e in lost)
    others = []
    for rival in combinations(sorted(which(state)), 2):
        if rival==actual:
            continue
        other = move(state, rival, 3)
        affects = which(other)
        saved = sum(1<<i for i,e in enumerate(lost) if possible(affects,e))
        if saved:
            unchanged = not losses(state, other)
            others.append((other,rival,saved,unchanged))
    return main, opposed, lost, others, actual


def check(pre,post,watches,old,earlier,route,examples):
    # Each bit denotes one particular earlier watch. Keeping it is required.
    rescued = Counter()
    shortcuts = Counter()
    menus = [(False,"matched"),(True,"no_split")]
    witnesses = {}
    for before,after,rival,mask,pure in old:
        a,b = which(before),which(after)
        for e in watches:
            if not possible(a,e):
                continue
            for limited,lab in menus:
                if limited and not pure:
                    continue
                if possible(b,e):
                    rescued[lab,e] |= mask
                    witnesses.setdefault((lab,e),[]).append((mask,rival))
                else:
                    shortcuts[lab,e] |= mask
    flags = {"loss"}
    for lab,e in rescued:
        flags.add(lab)
        different = rescued[lab,e] & ~shortcuts[lab,e]
        if different:
            key=lab+"_necessary"
            flags.add(key)
            if key not in examples:
                bit=different & -different
                r=next(r for m,r in witnesses[lab,e] if m&bit)
                examples[key]=dict(path=route, third_watch=earlier[bit.bit_length()-1],
                                   later_watch=e, rival=r)
    return flags


def run(j,limit=None):
    main, opposed, lost, others, actual=third(j)
    weights=defaultdict(Counter)
    counts=Counter()
    examples={}
    def visit(now, odd, alternatives, route, w, previous):
        depth=len(route)+3
        assert sum(len(p.names) for p in now)==6+4*(depth-1)
        cases=list(pairs(now))
        assert sum(b for _,b in cases)==1
        for index,(pay,mass) in enumerate(cases):
            if limit and depth==4 and index>=limit:
                break
            hist=route+[pay]
            after=move(now,pay,depth)
            watches=losses(now,after)
            counts[depth]+=1
            flags=set()
            if depth<6 or watches:
                old=[]
                for other,rival,mask,pure in alternatives:
                    changed=move(other,pay,depth)
                    if changed is not None:
                        old.append((other,changed,rival,mask,pure))
                other_odd=move(odd,pay,depth) if odd else None
            if watches:
                flags=check(now,after,sorted(watches),old,lost,hist,examples)
                if "matched" in flags and other_odd:
                    newly = losses(odd,other_odd)
                    if watches-newly:
                        flags.add("incoming_may_differ")
            current=w*mass
            for flag in flags|{"total"}:
                weights[depth][flag]+=current
            yes=previous|flags
            if depth==6:
                for flag in yes|{"total"}:
                    weights["through6"][flag]+=current
            else:
                visit(after,other_odd,[(y,r,m,p) for x,y,r,m,p in old],hist,current,yes)
    visit(main,opposed,others,[actual],Fraction(1),set())
    if not limit:
        assert all(v["total"]==1 for v in weights.values())
    return dict(third=actual,third_pairs=15 if j=='U' else 18,first_three=str(
        Fraction(24,45)*Fraction(15 if j=="U" else 18,91)),
        representatives=counts,conditional={k:{f:str(p) for f,p in w.items()}
        for k,w in weights.items()},examples=examples)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--pilot",type=int)
    ap.add_argument("--which",default="UC")
    args=ap.parse_args()
    bank={c:run(c,args.pilot) for c in args.which}
    print(json.dumps(bank,indent=2))
