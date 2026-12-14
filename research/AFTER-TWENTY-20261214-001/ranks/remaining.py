"""Retain the same preparation and change only the last pair in three larger entries."""
from fractions import Fraction as F
from collections import defaultdict,Counter
from math import comb
import json, sys
from pathlib import Path
import upper
d=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(d/"repeat"),str(d.parent/"OFFERED-RETURNS-20261214-001"/"checks")]
import tape,rows

fresh=upper.menu.fresh
C=fresh.C
base,book=fresh.reload_candidates(json.loads((d/'reached'/'reachable.json').read_text()))
h=tape.candidate('G24')
assert book.read(h.acting,h.paid,h.children,h.tail,h.causes)==126
root=book.entries[0]

def compare(e):
    factors=root.children
    earlier=[(0,root.acting)]
    mass=F(1)
    for i,birth in enumerate(e.tail[:-1],1):
        prior,children,alt,restored=fresh.successor(factors,earlier,birth)
        mass*=F(2,sum(len(f.names) for f in factors)*(len(prior.names)-1))
        if restored:
            alt.append((i,C.joined(factors)))
        earlier=alt
        factors=tuple(p for p in factors if p is not prior)+children
    pre=next(x for x in factors if set(e.paid.pair)<=x.names)
    assert C.matching(pre,e.paid.pair,e.acting,e.paid.pair) is not None
    # Only group letters transposable in all live comparisons.
    parts=[pre.transpositions]+[x.transpositions for i,x in earlier]
    by_key=defaultdict(list)
    for x in sorted(pre.names):
        key=tuple(next(j for j,g in enumerate(groups) if x in g) if any(x in g for g in groups) else -x-1 for groups in parts)
        by_key[key].append(x)
    cases=[]
    for pair,n in C.orbits(pre,list(by_key.values())):
        step=C.R.step('alternative mark',pair,e.paid.output[0])
        prior,children,alt,restored=fresh.successor(factors,earlier,step)
        number=book.read(prior,step,children,e.tail[:-1]+(step,),restored) if restored else None
        cases.append(dict(pair=pair,choices=n,physical_loss=bool(C.birth_loss(prior,step,children)),restored=restored,kind=number,
                      offspring=rows.opening(C.Candidate(-1,prior,step,children,(),restored))))
    m=len(pre.names)
    assert sum(x["choices"] for x in cases)==comb(m,2)
    return dict(mark=e.number,weight_exact_named_prefix=mass,one_pair=F(2,sum(len(f.names) for f in factors)*(m-1)),cases=cases)

caps=(124,) if '--pilot' in sys.argv else (124,125,126)
search=[compare(book.entries[i]) for i in caps]
new=book.entries[127:]
result=dict(cuts=search,new=[],rows=rows.collect([book.entries[i] for i in caps]+new))
for x in new:
    means=fresh.FixedRank(x,3,x.paid.output[-1]+1).run()["fresh_means"]
    result["new"].append(dict(record=x.describe(),means=means,ranks=upper.examine(x,24 if '--pilot' in sys.argv else 1024)))
print(json.dumps(result,default=str,indent=2))
