"""Condition the next unprotected service on a necessary invariant of its actual table."""
from functools import cache
from fractions import Fraction as F
from math import comb
from collections import defaultdict
import sys
from count import external, fresh, slow_rank
from signatures import signatures


@cache
def lookup(c):
    out=defaultdict(list)
    for sig,law in signatures(c,2,lookup=True):
        out[sig].append(law)
    return out


@cache
def after(c,b,k,signature):
    prior=external(c,b,k,True) if c>6 else fresh(b)
    if c<=8 or c>16 or not k:
        return prior
    laws=lookup(c).get(signature)
    if not laws:
        return prior
    @cache
    def one(key):
        loss,_,new,others,remaining=key
        split=loss+(external(new,b,k-1,True) if new>6 else fresh(b))+sum(external(i,b,k-1) for i in others)
        rank=sum(slow_rank(r,b) for r in remaining)+(1+F(c+4,b-4))*slow_rank(6,b)+loss-len(others)
        return min(split,rank)
    bound=F(c,(c+b)*comb(c,2))*max(sum(freq*one(key) for key,freq in law) for law in laws)
    return min(prior,bound)


@cache
def improved(c,b,k):
    prior=external(c,b,k)
    @cache
    def one(key):
        loss,_,new,others,remaining,signature=key
        split=loss+after(new,b,k-1,signature)+sum(external(i,b,k-1) for i in others)
        rank=sum(slow_rank(r,b) for r in remaining)+(1+F(c+4,b-4))*slow_rank(6,b)+loss-len(others)
        return min(split,rank)
    bound=F(c,(c+b)*comb(c,2))*max(sum(freq*one(key) for key,freq in law) for law in signatures(c,0,describe_output=True))
    return min(prior,bound)


if __name__=='__main__':
    ns=tuple(int(a) for a in sys.argv[1:])
    for n in ns:
        print(n,float(improved(n,8,5)),flush=True)
