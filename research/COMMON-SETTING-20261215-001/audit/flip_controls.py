"""Small literal controls for the anchored reconstruction, with no site-query formulas."""

import argparse
from functools import cache
from itertools import combinations
import json
from time import perf_counter


def one_zero(values):
    return values.count(0)==1


def parity(w,positions):
    return sum((w>>i)&1 for i in positions)%2


def words(n,predicate):
    return frozenset(w for w in range(1<<n) if predicate(w))


def pair(i,j):
    return (1<<i) | (1<<j)


def reader(h,mark='none'):
    @cache
    def test(p,q):
        need = 0 if mark=='none' else (2 if p&q or mark=='both' else 1)
        return any((x^p) in h and (x^q) in h and (x^p^q) not in h
                   and int((x&p).bit_count()==1)+int((x&q).bit_count()==1)>=need for x in h)
    return lambda i,j,k,l: test(*sorted((pair(i,j),pair(k,l))))


def pattern(t,i,j,k,r):
    return t(i,j,k,r),t(i,k,j,r),t(i,r,j,k)


def partitions(n,blocks):
    whole=frozenset(range(n))
    arms=[frozenset(s) for s in blocks]
    return frozenset(arms+[whole-frozenset.union(*arms)])


def rooted(n,h,r,mark):
    names=frozenset(range(n))
    test=reader(h,mark)
    found={}
    def visit(leaves):
        if len(leaves)<=1:
            return
        adj={i:set() for i in leaves}
        for i,j,k in combinations(sorted(leaves),3):
            p=pattern(test,i,j,k,r)
            if sum(p)==2:
                a,b=[(i,j),(i,k),(j,k)][p.index(False)]
                adj[a].add(b)
                adj[b].add(a)
        todo=set(leaves)
        parts=[]
        while todo:
            block={todo.pop()}
            new=block
            while new:
                new=set.union(*(adj[i] for i in new)) & todo
                block=block|new
                todo-=new
            parts.append(frozenset(block))
        assert len(parts)>=2
        division=frozenset(parts+[names-leaves])
        i,j=[min(p) for p in parts[:2]]
        if not test(r,i,r,j):
            kind='P'
        elif any(len(g)%2 for g in division):
            kind='C'
        elif len(division)!=4:
            kind='Q'
        else:
            kind='T' if test(r,i,j,min(parts[2])) else 'Q'
        found[division]=kind
        for side in parts:
            visit(side)
    visit(names-{r})
    return found


def remote():
    # Two ordinary sites with single branches to a four-changing, weight-two site.
    n=8
    left,right=list(range(3)),list(range(3,6))
    h=words(n,lambda w:sum((parity(w,left),parity(w,right),w>>6&1,w>>7&1))==2)
    pos=reader(h)
    distant=pattern(pos,0,1,3,4)
    adjacent=pattern(pos,0,1,6,3)
    assert distant==(False,False,False) and adjacent==(False,True,True)
    expected={partitions(n,[[i] for i in left]):'P',
              partitions(n,[[i] for i in right]):'P',
              partitions(n,[left,right,[6]]):'C'}
    for r in range(n):
        for m in ('none','at_least_one'):
            assert rooted(n,h,r,m)==expected
    return {'mass':len(h),'P_to_P_quartet':distant,'adjacent_quartet':adjacent,'roots_checked':n}


def opposed(next_kind):
    # Join a three-place one-zero site to a restrictive neighbor with opposite bits.
    k={'T':3,'C':4,'Q':2}[next_kind]
    tail=2 if next_kind in ('Q','T') else 1
    n=4+k*tail
    groups=[[0,1],[2,3]]+[list(range(4+j*tail,4+(j+1)*tail)) for j in range(k)]
    def admitted(w):
        a,b,*v=[parity(w,g) for g in groups]
        for s in (0,1):
            bits=[1-s]+v
            if not one_zero([s,a,b]):
                continue
            if next_kind=='Q':
                good=one_zero(bits)
            else:
                good=sum(bits)%2==0 and any(bits)
                if next_kind=='C':
                    good=good and bits!=[0,1,1,1,1]
            if good:
                return True
        return False
    h=words(n,admitted)
    qs=pattern(reader(h),0,2,groups[2][0],groups[3][0])
    if next_kind=='Q':
        assert qs==(False,False,False)
        expected={partitions(n,groups[:-1]):'Q'}
    else:
        assert qs==(False,True,True)
        expected={partitions(n,groups[:2]):'Q',partitions(n,groups[2:]):next_kind}
    expected.update({partitions(n,[[i] for i in g]):'P' for g in groups if len(g)==2})
    for r in range(n):
        for m in ('none','at_least_one'):
            assert rooted(n,h,r,m)==expected
    return {'mass':len(h),'quartet':qs,'roots_checked':n}


def star():
    tests={}
    for label,n,h in [('P',4,words(4,lambda x:x.bit_count()%2==0)),
                      ('Q',5,words(5,lambda x:x.bit_count()==4)),
                      ('T',4,words(4,lambda x:x.bit_count() in (2,4))),
                      ('C4',4,words(4,lambda x:x.bit_count()==2)),
                      ('C5',5,words(5,lambda x:x.bit_count()%2==0 and x not in (0,15)))]:
        t=reader(h)
        variants={pattern(t,*q) for q in combinations(range(n),4)}
        assert all(len(set(p))==1 for p in variants)
        if label=='C5':
            assert len(variants)==2
        tests[label]=sorted(variants)
    return tests


def translated():
    h=words(8,lambda x:x.bit_count() in (2,4,6))
    other=frozenset(x^1 for x in h)
    t0,t1=reader(h),reader(other)
    ps=list(combinations(range(8),2))
    for i,j in ps:
        f=pair(i,j)
        assert any((w^f) in h for w in h)==any((w^f) in other for w in other)
    for a,b in combinations(ps,2):
        assert t0(*a,*b)==t1(*a,*b)
    d=[sum((x&1)!=((x>>1)&1) and (x^3) not in table for x in table) for table in (h,other)]
    assert d==[0,2]
    return {'mass':len(h),'loss_counts_on_named_pair':d,'equal_interference_entries':len(ps)*(len(ps)-1)//2}


def unequal_stars():
    h=words(6,lambda w:w.bit_count() in (2,4))
    rigid=[pattern(reader(h,m),0,1,2,3) for m in ('none','at_least_one','both')]
    assert rigid==[(True,True,True),(False,False,False),(False,False,False)]

    def c5(w):
        a,b,c=(w>>i&1 for i in range(3))
        x,y=parity(w,[3,4,5]),parity(w,[6,7])
        bits=[a,b,c,x,y]
        return sum(bits)%2==0 and any(bits) and bits!=[1,1,1,1,0]
    g=words(8,c5)
    two_loose=[pattern(reader(g,m),0,1,3,6) for m in ('none','at_least_one','both')]
    assert two_loose==[(True,True,True),(True,True,True),(False,True,True)]
    expected={partitions(8,[[i] for i in range(3)]+[[3,4,5]]):'C',
              partitions(8,[[3],[4],[5]]):'P',partitions(8,[[6],[7]]):'P'}
    for i,j in combinations(range(8),2):
        p=pair(i,j)
        assert any((w&p).bit_count()==1 and (w^p) in g for w in g)
    for r in range(8):
        assert rooted(8,g,r,'at_least_one')==expected
    return {'four_rigid':rigid,'two_rigid_two_flexible':two_loose,'mass_of_second':len(g)}


def two_payments():
    # D has four surviving seed names. U,V come from disjoint seed pairs.
    def allowed(w):
        return w in (0,8) or w%2==1
    @cache
    def missing(d,u,v):
        for ab in range(4):
            for cd in range(4):
                a,b=ab.bit_count(),cd.bit_count()
                if allowed(d+a+b) and allowed(u+a) and allowed(v+b):
                    return False
        return True
    h=words(16,lambda x:missing((x&15).bit_count(),((x>>4)&63).bit_count(),(x>>10).bit_count()))
    out=[pattern(reader(h,m),0,1,4,10) for m in ('none','at_least_one','both')]
    assert out==[(True,True,True),(True,True,True),(False,True,True)]
    return {'mass':len(h),'pairings_under_three_readings':out}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot',action='store_true')
    args=parser.parse_args()
    start=perf_counter()
    results={'star':star()}
    if not args.pilot:
        results.update(remote=remote(),Q_to_T=opposed('T'),Q_to_C=opposed('C'),
                       uncontracted_Q_to_Q=opposed('Q'),translated_seed=translated(),
                       restricted_star_controls=unequal_stars(),reached_two_payment=two_payments())
    results['seconds']=perf_counter()-start
    print(json.dumps(results,indent=2))
