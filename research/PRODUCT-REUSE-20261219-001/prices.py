"""Actual local words on the two 14-name comparison histories."""
from itertools import combinations
from math import log2
from fractions import Fraction
import json,sys

def p(w):return w.bit_count()%2
def mix(w,n):return 0<w<(1<<n)-1

def local(h,cross):
    H=set()
    for w in range(1<<14):
        if p(w)!=h:continue
        a=w>>8
        b=(w>>2)&63
        r=w&3
        if cross:
            if mix(w&7,3) or h:
                if mix(w>>3&31,5) and mix(a,6):H.add(w)
        elif mix(a,6) and mix(b,6) and (mix(r,2) or not (p(a) and p(b))):
            H.add(w)
    return H

def split(H):
    # A new issue must mix. It has two witnesses with the original pair flipped.
    hist={}
    for i,j in combinations(range(14),2):
        mask=(1<<i)|(1<<j)
        S={w&~mask for w in H if w^mask in H and not w>>i&1}
        # At one remaining setting the old paid sum is fixed by total.
        # Every possible new sign has all its mixed words. Old-old flips
        # preserve that sign, and old-new flips exchange it.
        active=[1<<k for k in range(14) if k not in (i,j)]
        seen=set()
        def reach(a):
            return {b for b in active+[0] if a!=b and any(w^a^b in S for w in S)}
        sizes=[]
        for a in active+[0]:
            if a not in seen:
                peers=reach(a)|{a}
                assert not (peers&seen) and all(reach(b)|{b}==peers for b in peers)
                sizes.append(len(peers)+5*(0 in peers))
                seen.update(peers)
        key=str(sorted(sizes))
        hist[key]=hist.get(key,0)+1
    return hist

def main(pilot):
    out={}
    for c in [True] if pilot else [True,False]:
        H=local(0,c)
        results=split(H)
        assert results['[2, 16]']==(33 if c else 36)
        assert (len(H),len(local(1,c)))==((5580,7440) if c else (5640,7688))
        out[str(c)]={'signs':[len(H),len(local(1,c))],'split':results,
                     'whole_price_at_48':str(Fraction(14,48)*Fraction(results['[2, 16]'],91))}
    out['per_choice']=log2(31/15)
    return out

if __name__=='__main__':print(json.dumps(main('--pilot' in sys.argv),indent=2))
