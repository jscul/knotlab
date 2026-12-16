"""Exact sections at the same assignment of every unmarked letter."""
import sys,json
from pathlib import Path
from collections import Counter
from itertools import combinations,product
from math import comb
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'JOINT-PAYMENT-20261215-001'))
from cuts import (seed, replay, sections, types, sub, multiplicity, fresh, box,
                  stride, prices, after, select, replace)

def columns(n,h,q,p):
    # Bits of H are indexed by tuples of numbers of ones. Delete four slots first.
    r=sub(sub(n,q),p)
    a,b=(sum(stride[i] for i in ij) for ij in (q,p))
    keep=box(r)
    return tuple((h>>step)&keep for step in (0,b,a,a+b))

def score(col):
    a,b,c,d=col
    full=bool(a&b&c&d)
    triples=sum(map(bool,(a&b&c,a&b&d,a&c&d,b&c&d)))
    return full,triples

def masks(col):
    # List nonempty patterns. Letter in position i refers to column i.
    return [''.join(map(str,t)) for t in product(range(2),repeat=4)
            if any(t) and exists(col,t)]

def exists(col,t):
    ok=-1
    for x,f in zip(col,t):
        ok&=x if f else ~x
    return bool(ok)

def tests(n,q,p,sq):
    # First and second birth parity at one common exterior per pair of parities.
    (k00,k01),(k10,k11)=[sections(v,sub(n,q),p) for v in sq]
    return [bool(v) for v in (k00,k01,k10,k11)]

def controls():
    # Four hypothetical settings, each missing one different option.
    fake=tuple(15^(1<<i) for i in range(4))
    assert score(fake)==(False,4)
    assert score(tuple(x&7 for x in fake))==(False,3)
    assert score(tuple(x|16 for x in fake))==(True,4)
    # One companion, CO order XY. The rival also keeps p unchanged.
    n,h,g=replay([(1,2),(3,9),(4,10),(5,19),(11,22)])
    def at(*a):return tuple(sorted(next(i for i,s in enumerate(g) if v in s) for v in a))
    p=at(17,18)
    rows=[]
    for names in [(15,16),(21,23)]:
        q=at(*names)
        col=columns(n,h,q,p)
        ks=tests(n,q,p,sections(h,n,q))
        rows.append(dict(q=names,p=(17,18),patterns=masks(col),result=score(col),K=ks))
        assert any(ks[2:]) and (ks[1] or ks[3])
    assert rows[0]['result']==(False,2) and rows[1]['result']==(True,4)
    return rows

def statekey(g,p,q,hist,ks,col):
    qnames=select(g,q)
    pnames=select(g,p,qnames)
    return dict(history=hist,q=qnames,p=pnames,K=ks,masks=masks(col))

def tally(k,cut,nex):
    counts=Counter()
    mass=Counter()
    examples={}
    stops=F(0)
    prob=F(0)
    for (n,h),(freq,paths,g,hist) in cut.items():
        prob+=freq
        counts['histories']+=paths
        assert sum(n)==8+4*k and tuple(map(len,g))==n
        qs={q:sections(h,n,q) for q in types(n)}
        first=prices(n,[q for q,s in qs.items() if any(s)])
        if not first:
            stops+=freq
        # Keep the same p while varying the first pair, including overlapping rivals.
        fullp=set()
        cells=[]
        for q,sq in qs.items():
            r=sub(n,q)
            if q in first:
                post=after(n,q,*sq)
                second=prices(r+(6,),post)
                if not second:
                    stops+=freq*first[q]
                for p,m in second.items():
                    if p[1]==len(n):
                        mass['fresh']+=freq*first[q]*m
                if nex is not None:
                    key=(r+(6,),fresh(*sq,len(n)))
                    if key not in nex:
                        take=select(g,q)
                        nex[key]=[F(0),0,replace(g,take,9+6*k),hist+[take]]
                    nex[key][0]+=freq*first[q]
                    nex[key][1]+=paths*multiplicity(n,q)
            for p in types(r):
                col=columns(n,h,q,p)
                full,triples=score(col)
                ks=tests(n,q,p,sq)
                assert ks[3]==full and (any(ks)==(q in first and p in second))
                if full:
                    fullp.add(p)
                named=paths*multiplicity(n,q)*multiplicity(r,p)
                weight=freq*first[q]*second[p] if any(ks) else F(0)
                qsingle=ks[2] or ks[3]
                psingle=ks[1] or ks[3]
                flags=['all_pairs','triples_'+str(triples)]
                if all(col): flags.append('all_separately')
                if any(ks): flags.append('both_pay')
                if qsingle and psingle:flags.append('both_tests')
                if full:
                    flags.append('full')
                else:
                    if qsingle and psingle: flags.append('singles_no_full')
                    if triples:
                        flags.append('some_triple_no_full')
                    if triples==4:
                        flags.append('raw')
                        flags.append('raw_tests_'+str(int(qsingle))+str(int(psingle)))
                        if any(ks):flags.append('raw_both_pay')
                        if 'raw' not in examples:
                            examples['raw']=statekey(g,p,q,hist,ks,col)
                cells.append((p,q,flags,named,weight,col,ks))
        for p,q,flags,named,weight,col,ks in cells:
            if 'raw' in flags:
                if p in fullp: flags.append('raw_rival')
                if 'both_tests' in flags:
                    flags.append('raw_singles')
                    if p in fullp:
                        raise RuntimeError(('matched witness, stop',statekey(g,p,q,hist,ks,col)))
            if 'singles_no_full' in flags:
                flags.append('singles_no_full_triples_'+str(score(col)[1]))
                if p in fullp:flags.append('singles_no_full_rival')
            for tag in flags:
                counts[tag]+=named
                if weight:mass[tag]+=weight
            counts['placements']+=1
    assert prob==1 and stops==0 and mass['fresh']+mass['both_pay']==1
    assert counts['all_pairs']==counts['histories']*comb(8+4*k,2)*comb(6+4*k,2)
    assert counts['triples_4']==counts['raw']+counts['full']
    assert counts['raw_singles']==counts['raw_tests_11']
    assert sum(counts['triples_'+str(i)] for i in range(5))==counts['all_pairs']
    return dict(prior=k,tables=len(cut),counts=dict(counts),mass={t:str(m) for t,m in mass.items()},
                stops=str(stops),examples=examples)

def run(last):
    n,h,g=seed()
    cut={(n,h):[F(1),1,g,[]]}
    out=dict(one_companion=controls(),cuts=[])
    for k in range(last+1):
        nex={} if k<last else None
        out['cuts'].append(tally(k,cut,nex))
        cut=nex
    return out

if __name__=='__main__':
    last=int(sys.argv[1])
    assert 0<=last<=4
    print(json.dumps(run(last),sort_keys=True,indent=2))
