"""Small word calculations. No history code, grouping cache, or dependence on other runs."""
import itertools as it
import json
import os
import subprocess
import sys

def law(w,n,constants):
    return w.bit_count()%2 or (constants and w in (0,2**n-1))

def knot(n,constants):
    v='abcdefgh'[:n]
    clauses=[' '.join(('~' if w>>i&1 else '')+x for i,x in enumerate(v))
             for w in range(2**n) if not law(w,n,constants)]
    result=json.loads(subprocess.check_output(
        [sys.executable,'-B','-m','knotlab','check','--cnf',';'.join(clauses),
         '--loops',*v[:-1],'--contact',v[-1],'--json'], env=dict(os.environ,PYTHONPATH='tools')))
    assert all(result[x] for x in ('is_knot','binding','coexistence','loss_on_erasure'))
    return len(result['allowed'])

def first(q,seed=True,rule=True):
    # Existentially project both shared variables in the allowed relation.
    return {x+2**q*y for x,y in it.product(range(2**q),repeat=2)
            if not any(law(4*x+a,q+2,seed) and law(4*y+a,q+2,rule) for a in range(4))}

def survive(H,F):
    for f in F:
        H=H.intersection(w^f for w in H)
    return H

def test(q):
    n=q+2
    M=first(q)
    mix=range(1,2**q-1)
    assert M=={s+2**q*z for s,z in it.product(mix,repeat=2) if (s.bit_count()+z.bit_count())%2}
    f=[(1+2**q)<<i for i in range(q)]
    k=q-2
    x=2**k-1+(1<<(2*q-1))
    K=[survive(M,[f[i] for i in range(k) if s>>i&1]) for s in range(2**k)]
    assert all(x in A and survive(A,[f[k]]) for A in K[:-1])
    assert K[-1] and x not in K[-1] and not survive(K[-1],[f[k]])
    pair=lambda i,j:(1<<i)+(1<<j)
    assert all(survive(M,f[:i]+f[i+1:k]+[pair(i,q-1),f[k]]) for i in range(k))
    # Demand both fillings even if only one is seen first.
    assert survive(M,[f[0]])!=M
    # Project onto current full-group parities vs split every name.
    labels=lambda S:{((w%(2**q)).bit_count()%2,(w>>q).bit_count()%2) for w in S}
    assert all(labels(a)=={(0,1),(1,0)} for a in K)
    H=first(q,False,False)
    assert len(H)==2**(2*q-1) and survive(H,f)==H
    assert first(q,True,False)!=M
    res={'original_knot_allowed':knot(n,True),'odd_knot_allowed':knot(n,False),
         'after_one':len(M),'survives_all':len(K[-1]),'one_more':len(survive(K[-1],[f[k]])),
         'proper_subsets':len(K)-1,'coarse_lists':[list(a) for a in sorted(labels(K[-1]))]}
    if q==6:
        rivals={}
        for a,b in it.product((0,1),repeat=2):
            g=[]
            for i,c in ((0,a),(2,b)):
                g+=f[i:i+2] if c else [pair(i,i+1),pair(i+q,i+q+1)]
            R=survive(M,g)
            assert R
            success=len(survive(R,[f[4]]))
            assert bool(success)==(not (a and b))
            rivals[str(a)+str(b)]=[len(R),success]
        res['across_bits_before_after_trial']=rivals
    return res

def controls():
    # Missing bits a,b,x,y with a second copy of each. Flips change both copies.
    H={a+2*b+4*x+8*y for a,b,x,y in it.product((0,1),repeat=4) if not a*x and not b*y}
    A,B,C=(survive(H,F) for F in ([4],[8],[4,8]))
    p=lambda H:{(w&1)^((w>>1)&1) for w in H}
    assert C and C==A&B and p(C)<p(A)&p(B)
    # Three of the four settings of two readings. No second, complete orbit.
    assert survive({0,1,2},[1]) & survive({0,1,2},[2])=={0}
    assert not survive({0,1,2},[1,2])
    for n in (3,7,12):
        E={w for w in range(2**n) if w.bit_count()%2==0}
        cuts=[(1<<i)+(1<<(i+1)) for i in range(0,n-1,2)]
        assert 2*len(E)==2**n and survive(E,cuts)==E
    return {'same_words_after_intersection':len(C),'one_lost_projected_list':sorted(p(A)&p(B)-p(C)),
            'parity_lengths':[3,7,12]}

if __name__=='__main__':
    print(json.dumps({'controls':controls(),**{str(q):test(q) for q in ([4] if '--pilot' in sys.argv else [4,6])}},sort_keys=True,indent=2))
