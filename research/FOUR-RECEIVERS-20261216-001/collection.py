"""One eight. Pay by literal common completions. All outside parts remain present."""
from pathlib import Path
from itertools import combinations,product
from fractions import Fraction as Q
from collections import Counter
from math import comb,prod
from functools import cache
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ISSUE-SIZE-20261216-001'))
from release import law,parts,products,update
sys.setrecursionlimit(8000)


def receipt(rows):
    return {**products(rows),'steps':rows}


def six(j):
    return tuple(range(j,j+6))


def structure(h):
    return [sorted(g) for g in parts(h)]


class Run:
    def __init__(self,h=None):
        self.h=h or law.seed()
        self.start=self.h
        self.n=max(law.labels(self.h))+1
        self.rows=[]

    def pay(self,x,y,allow_fail=False):
        b=self.n
        z,r=law.step(self.h,(x,y),b)
        assert r['eligible']==len(law.labels(self.h))
        r.update(parts=sorted(map(len,parts(self.h))),new=b)
        self.rows.append(r)
        assert z or allow_fail,(b,x,y,parts(self.h))
        self.n+=6
        self.h=z
        return six(b) if z else ()

    def mark(self,X,reader=False,keep=False):
        a,b=self.pay(*X[:2]),self.pay(*X[2:4])
        if reader:
            self.pay(X[4],a[0])
            return self.pay(X[5],b[0],True)
        if keep:
            self.pay(a[0],b[0])
            t=self.pay(*X[4:])
            return self.pay(*t[:2])
        c=self.pay(*a[:2])
        self.pay(X[4],a[2])
        return self.pay(b[0],c[0])

    def born(self,arm,erase=None):
        Y=self.pay(1,2)
        W,V,S,T=[self.pay(3+i,Y[i]) for i in range(4)]
        self.mark(W)
        vv=[V[:2],V[2:4]]
        st=list(zip(S[:4],T[:4]))
        pairs=[vv+st,st[:2]+vv+st[2:]][arm]
        X=[self.pay(*p) for p in pairs]
        old=[V[4:]]
        for i in range(3):
            a,b=X[2*i:2*i+2]
            children=[self.pay(x,y) for x,y in zip(a[:3],b[:3])]
            for j,z in enumerate(children):
                control=(i==arm and j==0)
                if control and erase=='skip':
                    continue
                self.mark(z,keep=control and erase=='replace')
            self.pay(*a[3:5])
            self.pay(*b[3:5])
            old.append((a[-1],b[-1]))
        return old

    def collect(self,old,order=(0,1,2,3)):
        payments={}
        for i in order:
            payments[i]=self.pay(*old[i])
        return [payments[i] for i in range(4)]


def read(h,groups,order):
    a=Run(h)
    for i in order:
        a.mark(groups[i],reader=True)
        if not a.h:break
    return a,receipt(a.rows)


def odd_filter(t):
    group=tuple(range(3,9))
    h=law.place(tuple(int(w%2==t and 0<w<6) for w in range(7)),8)
    a=Run(h)
    A,B=a.pay(3,4),a.pay(5,6)
    C=a.pay(*A[:2])
    a.pay(7,A[2])
    a.pay(B[0],C[0],True)
    return bool(a.h)


def checkpoint(arm):
    p=Run()
    old=p.born(arm)
    before=p.h
    U=p.collect(old)
    assert all(p.h and set(sum(U,()))==d for d in parts(p.h) if U[0][0] in d)
    print('arm',arm,'nodes',len(law.nodes),'rank',len(p.rows),'old',old,'N',len(law.labels(p.h)), 'parts',sorted(map(len,parts(p.h))),flush=True)
    return p,old,before,U


def clean():
    for fn in [law.common,law.differs_once,law.intersect,law.fixes,law.menu]:
        fn.cache_clear()


def strip(h,U):
    # One canonical remainder for every one of 7^4 weight combinations.
    def assess(t,g):
        if not t:return [0]*7
        nodes={0:t}
        for j in reversed(g):
            row={}
            for w,r in nodes.items():
                if r:i,a,b=law.nodes[r];assert i==j
                else:a,b=0,0
                for v,x in [(w,a),(w+1,b)]:
                    if v in row:assert x==row[v]
                    row[v]=x
            nodes=row
        return [nodes[i] for i in range(7)]
    answers={():h}
    for g in reversed(U):
        answers={(i,)+w:u for w,v in answers.items() for i,u in enumerate(assess(v,g))}
    outside=set(answers.values())-{0}
    assert len(outside)==1
    words=Counter(''.join(str(j%2) for j in w) for w,t in answers.items() if t)
    for w,t in answers.items():
        assert bool(t)==(all(0<i<6 for i in w) and ''.join(str(i%2) for i in w) in words)
    return outside.pop(),sorted(words)


def comparison(arm,short):
    p,old,before,U=checkpoint(arm)
    assert frozenset(sum(old,())) in parts(before)
    outside,signs=strip(p.h,U)
    assert signs==[''.join(map(str,s)) for s in product(range(2),repeat=4)
                   if not sum(s)%2 and not (s[0] and s[arm+1])]
    readings={}
    for order in [(0,),(1,),(2,),(3,),(0,1),(0,2),(0,3)]:
        b,x=read(p.h,U,order)
        assert bool(b.h)==(order!=(0,arm+1)) and len(b.rows)==4*len(order)
        readings[''.join('UPQR'[i] for i in order)]=x
    first,_=read(p.h,U,(0,))
    pairs=[]
    for i,j in combinations(range(1,4),2):
        q=Run(first.h)
        q.pay(U[i][0],U[j][0],True)
        pairs.extend(q.rows)
    data=dict(arm=arm,old=old,issues=U,start=receipt(p.rows),signs=signs,reads=readings,
              after_u=pairs,parts_before=structure(before),parts_after=structure(p.h))
    print(arm,signs,'U then P',readings['UP']['origins'],flush=True)
    clean()
    return data,outside


def ordinary(before,rows):
    groups=[frozenset(g) for g in before]
    ret=[]
    links={}
    for r in rows:
        groups,links,x=update(groups,links,r['pair'],r['new'])
        ret.append(x)
        if Q(x['named'])==0:break
    return receipt(ret)


def base(short):
    a,e=comparison(0,short)
    if short:return a
    b,f=comparison(1,short)
    assert e==f and a['parts_before']==b['parts_before'] and a['parts_after']==b['parts_after']
    assert a['old']==b['old'] and a['issues']==b['issues']
    assert a['start']['steps'][-4:]==b['start']['steps'][-4:]
    out={'arms':[a,b]}
    for i,row in enumerate([a,b]):
        row['ordinary']=ordinary([list(range(1,9))],row['start']['steps'])
        row['supplied']=ordinary(row['parts_after'],row['reads']['UP']['steps'])
    return out


def erasure(arm,how):
    p=Run()
    pairs=p.born(arm,how)
    U=p.collect(pairs)
    r,x=read(p.h,U,(0,arm+1))
    assert r.h
    print('erasure',arm,how,len(p.rows),x['named'])
    return dict(arm=arm,mode=how,start=receipt(p.rows),issues=U,read=x)


if __name__=='__main__':
    assert [odd_filter(t) for t in range(2)]==[False,True]
    if '--pilot' in sys.argv:
        base(True)
    else:
        if '--erase' in sys.argv:
            mode=sys.argv[-2]
            k=int(sys.argv[-1])
            x=erasure(k,mode)
            name=mode+str(k)
        else:
            x=base(False)
            name='payment'
        Path(__file__).with_name(name+'.json').write_text(json.dumps(x,separators=(',',':'))+'\n')
