"""Full projections for the six released on a single eight and the joint test in its family.
Internally add 2 to local numbers so the first new issue starts at 9. Output local numbers.
"""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json,sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'FAMILY-RESTRICTION-20261215-001'))
from parts import law,parts,birth,ordinary,products


def separate(h,u):
    assert set(range(u,u+6))<=set(law.labels(h))
    same=set()
    for word in product([0,1],repeat=6):
        z=law.fixes(h,tuple(reversed(list(enumerate(word,u)))))
        if bool(z)!=(sum(word) in (2,4)):
            return False
        if z:
            same.add(z)
    return len(same)==1


def update(gs,links,p,new,allow=True):
    current=next(g for g in gs if p[0] in g)
    gs,row=ordinary(gs,p,new)
    if not Q(row['named']):
        return gs,links,row
    live=set().union(*gs)
    def group(w):
        return {i for i in live if birth(i)==w}
    def split(s):
        i=next(i for i,g in enumerate(gs) if s<=g)
        assert gs[i]!=s
        gs[i]=gs[i]-s
        gs.append(frozenset(s))
    a,b=map(birth,p)
    touched={a,b}
    links=links.copy()
    for w,v in list(links.items()):
        if v in touched or (a==b==w):
            del links[w]
            touched.add(w)
        elif w in touched and len(group(w))==1:
            split(group(links.pop(w)))
    for w in touched:
        if w not in links and len(group(w))==2:
            split(group(w))
    if allow and a!=0 and a==b and len(group(a))==4 and len(current)>6:
        links[a]=birth(new)
    return sorted(gs,key=min),links,row


def seed_control():
    # Spending from the original eight twice does not make the second
    # payment the first use of an issued six.
    gs=[frozenset(range(1,9))]
    links={}
    for j,p in enumerate([(1,2),(3,4),(5,9),(6,21)]):
        gs,links,row=update(gs,links,p,9+6*j)
        assert Q(row['named']) and not links
    assert frozenset((7,8)) in gs


def entrance():
    h=law.seed()
    rows=[]
    g=[frozenset(range(1,9))]
    links={}
    for j,p in enumerate([(1,2),(3,9),(4,10),(5,11),(6,12),(7,8)]):
        h,v=law.step(h,p,9+6*j)
        g,links,t=update(g,links,p,9+6*j)
        assert h and t==v and parts(h)==g
        rows.append(v)
    assert separate(h,39)
    return dict(steps=rows,**products(rows))


def history(order):
    path=[(1,2),(3,7),(4,8),(5,6)]+[(i,i+6) for i in range(13,17)]
    path.extend((31+i*6,32+i*6) for i in order)
    for i in [33,34,39,40,45,46,51,52,55,67]:
        path.append((i,9 if len(path)==12 else 7+6*(len(path)-1)))
    return path


def play(h,g,l,p,j):
    p=tuple(x+2 for x in p)
    u,t=law.step(h,p,9+6*j)
    gs,links,r=update(g,l,p,9+6*j)
    assert t==r
    if u:
        assert parts(u)==gs
    t.update(pair=[x-2 for x in p],before=sorted(map(len,g)),sources=sorted(map(birth,p)))
    return u,gs,links,t


def output(h):
    return dict(sixes=[i for i in (61,73) if separate(h,i+2)],
                supports=[law.weights(h,i+2) for i in (61,73)],
                groups=[[k-2 for k in sorted(g)] for g in parts(h)])


def replay(pilot):
    seed_control()
    checked={}
    ready=set()
    controls=set()
    prices=set()
    for key in (['0123'] if pilot else ['0123','1023','0132','1032','0321']):
        path=history(list(map(int,key)))
        h=law.place((0,0,1,0,1,0,0),8)
        g=parts(h)
        plain=g
        l={}
        earlier=None
        rows=[]
        for j,p in enumerate(path):
            h,g,l,t=play(h,g,l,p,j)
            assert h
            rows.append(t)
            if earlier is None:
                plain,_,_=update(plain,{},tuple(x+2 for x in p),9+6*j,False)
                if g!=plain:
                    earlier=j+1
        assert len(path)==22 and len(l)==2
        prices.add(tuple((s['named'],s['origins'],s['offers'],tuple(s['before'])) for s in rows))
        ready.add(h)
        start=output(h)
        assert not start['sixes']
        data=dict(prefix=rows,prior=start,price=products(rows),unlinked_diverges=earlier)
        for label,p in [('joint',(41,53)),('instead',(80,86))]:
            u,gs,ls,t=play(h,g,l,p,len(path))
            works=key in ('0123','0321') or label=='instead'
            assert bool(u)==works
            ctx=law.witness(h,p[0]+2,p[1]+2)
            assert bool(ctx is not None)==works
            z=dict(last=t,price=products(rows+[t]))
            if u:
                z.update(ones=[k-2 for k in sorted(ctx)],after=output(u),issue=law.weights(u,141))
                if label=='joint':
                    assert z['after']['sixes']==[61,73] and not ls
                    controls.add(u)
                else:
                    assert not z['after']['sixes'] and {43,55}<=set(law.labels(u))
            data[label]=z
        checked[key]=data
    assert len(prices)==1 and len(ready)==len(checked) and len(controls)==1
    return dict(entrance=entrance(),cases=checked,distinct_ready=len(ready),distinct_success=len(controls))


if __name__=='__main__':
    print(json.dumps(replay('--pilot' in sys.argv),sort_keys=True,separators=(',',':')))
