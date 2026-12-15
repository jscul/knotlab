"""Upper bounds on minted-six opportunities after complete W spending."""

from collections import Counter
from fractions import Fraction
import json

from early import EVEN, SLOT, local, pb, possibilities, row


def prefixes(depth):
    distribution = {d:Counter() for d in range(3,depth+1)}
    def extend(tape, receipt, d, mass):
        cut = local(tape)
        count = len(receipt.intersection(cut))
        distribution[d][count] += mass
        if d==depth:
            return
        for pair,p in possibilities(cut,6+4*d):
            extend(tape+(row(SLOT+d-2,pair),),receipt,d+1,mass*p)
    for third, p in (((12,16),Fraction(8,91)),((12,21),Fraction(48,455))):
        r = row(SLOT,pb(third))
        extend(EVEN+(r,),set(r.fresh),3,p)
    assert all(sum(v.values())==Fraction(88,455) for v in distribution.values())
    return distribution


def bound(start, t, mass):
    v = [Fraction(0)]*7
    for j in range(t,start,-1):
        h = 6+4*(j-1)
        old=v
        v=[old[0]+int(j>=9)]
        for k in range(1,7):
            u = Fraction(2*k,h)
            low = (1-u)*old[k]+u*old[k-1]
            if k==1:
                v.append(low)
                continue
            high = (1-u/2)*old[k]+u/2*old[k-2]
            v.append(max(low,high))
    return sum(p*v[k] for k,p in mass.items())


def report(reference):
    out={}
    for start, mass in reference.items():
        t=35
        while bound(start,t+1,mass)<1:
            t+=1
        out[start]={"last_subcritical_T":t,"upper":str(bound(start,t,mass)),
                    "next_upper":str(bound(start,t+1,mass)),
                    "launch_and_remaining_count":{k:str(p) for k,p in mass.items()}}
    return out


if __name__ == "__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--prefix",type=int,default=6)
    print(json.dumps(report(prefixes(p.parse_args().prefix)),indent=2))
