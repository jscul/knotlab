"""Check the reachable bounded-cost comparison, preserving every live letter in each condition."""

from fractions import Fraction
from itertools import combinations,product
from pathlib import Path
import argparse
import json
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"referee"))
from check_matched import Family, issue


def parity(n):
    return n.bit_count()%2


def basis(equations):
    # Low bit is the right-hand side of the equation.
    pivots = {}
    for r in equations:
        for i in sorted(pivots,reverse=True):
            if (r>>i)&1:
                r ^= pivots[i]
        if r==1:
            return None
        if r:
            i=r.bit_length()-1
            for j,u in pivots.items():
                if (u>>i)&1:
                    pivots[j]=u^r
            pivots[i]=r
    return tuple(pivots[i] for i in sorted(pivots,reverse=True))


def construct(flags,swap=False,reverse=False,omitted=None):
    m=len(flags)
    f=Family("seed",8)
    f.pay(("seed",0),("seed",1),"E")
    for i,g in enumerate(("A","B","D")):
        f.pay(("seed",2+2*i),("seed",3+2*i),g)
    active={}
    for s in "AB":
        f.pay((s,0),(s,1),s+"U")
        f.pay((s,2),(s+"U",0),s+"V")
        bulk=[s+"U",s+"V"]
        for j in range(2*m-2):
            h=next(g for g in bulk if len(f.groups[g])==5)
            g=next(g for g in bulk if len(f.groups[g])==6)
            new=s+"grow"+str(j)
            f.pay(f.groups[h][0],f.groups[g][0],new)
            bulk.append(new)
        active[s]=bulk
    for j,flag in enumerate(flags):
        if j==omitted:
            continue
        aa,ab=[f.groups[g][0] for g in active["A"][2*j:2*j+2]]
        ba,bb=[f.groups[g][0] for g in active["B"][2*j:2*j+2]]
        if flag:
            steps=[(aa,bb if swap else ba,"Aout"+str(j)),
                   (ab,ba if swap else bb,"Bout"+str(j))]
        else:
            steps=[(aa,ab,"Aout"+str(j)),(bb,ba,"Bout"+str(j))]
        for step in (reversed(steps) if reverse else steps):
            f.pay(*step)
    return f


def named_table(f, cross, m_effective):
    living=sorted(n for group in f.groups.values() for n in group)
    namebits={n:1<<(i+1) for i,n in enumerate(living)}
    total=sum(namebits.values()) | (f.draws%2)
    actual=set()
    for guard in f.guards.values():
        bad=guard.offsets | {h^guard.ones for h in guard.offsets}
        anchor=next(iter(bad))
        equations=[total]
        for c in range(1,guard.ones+1):
            if any(parity((h^anchor)&c) for h in bad):
                continue
            form=sum(namebits[n] for n,v in guard.columns.items() if parity(c&v))
            equations.append(form | parity(c&anchor))
        canonical=basis(equations)
        if canonical is not None:
            actual.add(canonical)
    predicted=set()
    groupbits={g:sum(namebits[n] for n in group) for g,group in f.groups.items() if group}
    def sign(g):
        # Within the side two initial payments and an even number of widening
        # payments occurred, then one more per completed within quartet.
        return sum(v for x,v in groupbits.items() if x.startswith(g)) | (m_effective%2)
    for g in groupbits:
        words=f.groups[g]
        equations=[total]
        equations += [namebits[words[0]]^namebits[v] for v in words[1:]]
        if not cross and g in ("A","B"):
            equations.append(sign(g))
        predicted.add(basis(equations))
    if cross:
        predicted.add(basis([total,groupbits["D"]^1,groupbits["E"]^1]))
    else:
        predicted.add(basis([total,sign("A")^1,sign("B")^1,groupbits["D"]^1]))
    assert actual==predicted, (len(actual-predicted),len(predicted-actual))
    return tuple(sorted(actual)),len(living)


def analytical_cost(cross):
    # Each side has a mixed odd-sized group supplying a fair sign independently.
    # d,e are the independent initial signs of mixed sixes; both triples are free.
    p=[Fraction(15,31),Fraction(16,31)]
    result=Fraction()
    for d,e,a in product((0,1),repeat=3):
        b=d^e^a
        if cross:
            ratio=Fraction(9,16) if not (d and e) else 0
        else:
            ratio=(Fraction(3,4) if not a else 1)*(Fraction(3,4) if not b else 1)
            if a and b and d:
                ratio=0
        result += p[d]*p[e]*Fraction(1,2)*ratio
    return result


def reduced_menu(n_groups):
    # With both residual triples mixed the smaller table suffices. At fixed
    # total 0 and without d=e=1, test every one-/two-group parity change.
    # Four representative groups suffice: D, E, and the two unmarked groups.
    cutoff={r for r in range(16) if parity(r)==0 and r&3!=3}
    for i,j in combinations(range(4),2):
        assert any((r^(1<<i)^(1<<j)) in cutoff for r in cutoff)
    assert n_groups>=4


def run(pilot):
    sizes=(1,) if pilot else (1,2,3,4)
    result={"cost":{k:str(analytical_cost(z)) for z,k in ((0,"all_within"),(1,"any_across"))}}
    assert analytical_cost(False)==Fraction(19449,30752)
    assert analytical_cost(True)==Fraction(6345,15376)
    for m in sizes:
        classes={}
        for flags in product((False,True),repeat=m):
            f=construct(flags)
            sig,n=named_table(f,any(flags),m)
            assert n==24*m+24
            classes.setdefault(any(flags),sig)
            assert sig==classes[any(flags)]
            if any(flags):
                for g in (construct(flags,swap=True),construct(flags,reverse=True)):
                    assert named_table(g,True,m)[0]==sig
        assert len(set(classes.values()))==2
        for j in range(m):
            only=tuple(i==j for i in range(m))
            f=construct(only,omitted=j)
            named_table(f,False,m-1)
        reduced_menu(4*m+4)
        result[m]={"histories":1<<m,"unique_literal_tables":2,"eligible":n,
                   "named_initial_pair_chance":str(Fraction(2,n*(n-1))),
                   "sensitivity_at_all_within":m,
                   "unmasked_final_offers":1}
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot",action="store_true")
    a=p.parse_args()
    start=time.perf_counter()
    out=run(a.pilot)
    out["seconds"]=round(time.perf_counter()-start,4)
    print(json.dumps(out,indent=2))
