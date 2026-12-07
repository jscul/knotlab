"""Audit the declared surviving-output/companion interface separately from a finite paid table."""
import json
from pathlib import Path
from time import perf_counter
import sys
from itertools import product
from pysat.solvers import Cadical195
from check import C, HERE, read


def one(n,base,tape,age,z,is_fresh):
    target_next=n+sum(f for _,_,f in tape[:age-1])
    ren=lambda v: v+int(is_fresh and v>=target_next)
    source=[tuple(sorted((*p,v))) for p,v,f in tape]
    rows=[tuple(sorted(ren(v) for v in q)) for q in source]
    p=tape[age-1][0]
    rows.insert(age-1,tuple(sorted((*p,z))))
    width=n+sum(f for _,_,f in tape)+int(is_fresh)
    o=ren(tape[-2][1])
    mover=[ren(v) for v in tape[-1][0] if ren(v)!=o]
    assert len(mover)==1
    m=mover[0]
    support=all(m in r for r in rows if o in r)
    def cnf(row):
        a=[v+1 for v in row]
        return (a,[-v for v in a])
    with Cadical195(bootstrap_with=[cl for r in base for cl in cnf(r)]) as board:
        board.add_clause([-5]) # original x=4 has bit zero; complementation supplies the other sign.
        for replica,(left,right) in enumerate(product(range(2),repeat=2)):
            copy=lambda v: v if v<n else v+replica*(width-n)
            for r in rows:
                for cl in cnf([copy(v) for v in r]):
                    board.add_clause(cl)
            board.add_clause([(copy(m)+1)*(2*left-1)])
            board.add_clause([(copy(o)+1)*(2*right-1)])
        fits=board.solve()
        model=sum(1<<(v-1) for v in board.get_model() if 0<v<=n) if fits else None
    return support,hex(model) if model is not None else None


def cases(size):
    if size==47:
        src=read(C/"module.json")["source_module"]
        base,tape=src["base"],src["physical_parent"]["moves"]
    else:
        a=read(HERE.parents[1]/"ALMOST-SURE-JOIN-SUPPLY-20261206-001/ambient/actual_three_full.json.gz")
        base,tape=a["lower"],a["physical_upper"]
    prices=read(HERE.parent/"prices"/f"alternative_{size}.json")
    def component(s,e,at,z,is_fresh):
        declared=range(size)
        mapping={v:v for v in declared}
        compact=[]
        for i,(p,v,f) in enumerate(tape[s:e],s+1):
            if i==at:
                if not is_fresh and z not in mapping:
                    return "cross_constituent",None
                for chosen in p:assert chosen in mapping
                local_third=len(mapping) if is_fresh else mapping[z]
            if f:
                mapping[v]=len(mapping)
            compact.append(([mapping[u] for u in p],mapping[v],f))
        return one(size,base,compact,at-s,local_third,is_fresh)
    result=[]
    for src in prices:
        age=src["age"]
        for z in src["other_legal_old_thirds"]+[src["current_names"]]:
            fresh=z==src["current_names"]
            root=one(size,base,tape,age,z,fresh)
            if size==47:
                part=root
            elif age<=20:
                start=0 if age<=10 else 10
                part=component(start,start+10,age,z,fresh)
            else:
                part=("unchanged",None)
            result.append(dict(n=size,age=age,third=z,fresh=fresh,root=root,affected_part=part))
    return result


if __name__=="__main__":
    t=perf_counter()
    if len(sys.argv)>1:
        out=cases(int(sys.argv[1]))
    else:
        out=cases(47)+cases(139)
    print(json.dumps(out,separators=(",",":")))
    print(f"{perf_counter()-t:.3f}s",file=sys.stderr)
