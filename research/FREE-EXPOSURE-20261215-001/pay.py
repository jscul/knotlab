"""Forward exact projection and all-offer prices from the first eight."""
import sys,json
from pathlib import Path
from fractions import Fraction as Q
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'FAMILY-RESTRICTION-20261215-001'))
from parts import parts,products,ordinary,law

def start(copy):
    mid=[(1,2),(3,4),(5,6),(7,8),(13,19) if copy else (9,13),(10,25),(11,12)]
    old=[(1,2)]+[(i+8,j+8) for i,j in mid]
    h,base=law.route(law.seed(),9,old)
    assert law.weights(h,51)==([2,4] if not copy else [1,2,3,4,5])
    return h,base

def doubles(a):
    return [(i,i+1) for i in range(a,a+6,2)]

def rest(copy):
    return doubles(3)+[(17 if copy else 27,34),(35,36),(37,38),(22,23),(24,25),
        (28,29),(30,31),(26,32)]+doubles(39)+doubles(45)

def loss(a):
    return [(3,4),(5,6),(7,a),(8,a+6)]

def alter(q,i):
    return [(q,q+1),(q+2,q+3),(q+4,q+i),(q+5,q+12)]

def price(gs,marked):
    a=Q();n=sum(map(len,gs));m=0
    for g in gs:
        x=len(marked&g)
        a+=Q(2*x*(len(g)-x),n*(len(g)-1))
        m+=x*(len(g)-x)
    return (m,str(a))

def roster(a):
    return set(range(a,a+6))

def reset():
    for f in vars(law).values():
        if hasattr(f,'cache_clear'):f.cache_clear()
    del law.nodes[2:]

def one(copy,tag,pairs):
    reset()
    h,base=start(copy)
    gs=parts(h)
    assert sorted(map(len,gs))==([40] if copy else [6,34])
    root=set(law.labels(h));family=roster(51)
    source=family.copy()
    steps=[];null=[]
    uses=[];survivors={}
    comparison=tag.startswith('test')
    for i,p in enumerate(pairs):
        nxt=57+6*i
        assert set(p)<=set(law.labels(h))
        old=h
        cond=parts(h)
        gs,r=ordinary(gs,p,nxt)
        null.append(r)
        h,row=law.step(h,p,nxt)
        row.update(size=list(map(len,cond)),joint=price(cond,family))
        steps.append(row)
        if not h:
            assert i==len(pairs)-1 or (not copy and tag=='all')
            row['spent']=False
            break
        k=len(set(p)&family)
        if k==1:
            live=set(law.labels(old))
            assert law.weights(h,nxt)==list(range(1,6))
            uses.append(dict(at=i+1,old_left=len(source&live),opening_left=len(root&live),issued=nxt,
                             next_cross=price(parts(h),roster(nxt))))
            family=roster(nxt)
            source=family.copy()
        elif k==2:
            family=family.difference(p)|roster(nxt)
        if comparison and i==0:
            assert nxt==57 and 4 in law.positions(law.menu(h)[0][57])
            partners=set(law.positions(law.menu(h)[0][57]))-roster(57)
        if comparison and i==4:
            assert not (roster(57)&set(law.labels(h))) and nxt==81
            assert 4 in law.labels(h)
            assert 3 in law.weights(h,81)
            surviving=set(law.labels(h))&partners
            assert surviving==partners
            active=surviving&set(law.positions(law.menu(h)[0][81]))
            assert active==(set() if tag=='test_a' else partners)
            survivors=dict(original=len(partners),remaining=len(active))
    if tag.startswith('loss'):
        assert h and not uses and price(parts(h),family)[0]==0
        assert price(gs,family)[0] or not copy
    if tag=='all' and copy:
        assert len(uses)==2 and all(not u['old_left'] for u in uses) and not uses[0]['opening_left']
    return dict(after_opening=products(steps),parts_after_opening=products(null),steps=steps,permanent=null,
                uses=uses,controlled=survivors,tail=price(parts(h),family) if h else None)

def fast(copy):
    reset()
    h,base=start(copy)
    gs=parts(h)
    first=price(gs,roster(51))
    follow=[];prob=Q()
    for group in gs:
        inside=roster(51)&group
        if not inside:continue
        for j in sorted(group-inside):
            if j!=min(k for k in group if law.issue(k)==law.issue(j)):continue
            multiplicity=6*sum(law.issue(j)==law.issue(k) for k in group)
            hh,r=law.step(h,(51,j),57)
            assert multiplicity==r['slots'] and law.weights(hh,57)==list(range(1,6))
            pairs,p=price(parts(hh),roster(57))
            follow.append(dict(first_partner=j,slots=multiplicity,first=r['origins'],
                      sizes=list(map(len,parts(hh))),joint_pairs=pairs,next=p))
            prob+=Q(r['origins'])*Q(p)
    assert sum((Q(t['first']) for t in follow),Q())==Q(first[1])
    assert price(gs,roster(51))==first
    # Permanent parts always keep exactly this enlarged issue's original part.
    return dict(preparation=base,first=first,following=follow,both=str(prob),
                permanent_both=str(Q(first[1])*Q(2*6*38,44*43)))

def cases(copy):
    routes={'loss':loss(57),'loss_after':doubles(51)+loss(75),
            'all':doubles(51)+rest(copy)+[(57,141)]+doubles(177)+[(183,58)]}
    if copy:
        for tag,i in [('test_a',6),('test_b',13)]:
            routes[tag]=[(51,3)]+alter(57,i)+[(81,4)]
    return dict(immediate=fast(copy),**{tag:one(copy,tag,p) for tag,p in routes.items()})

if __name__=='__main__':
    out={tag:cases(copy) for tag,copy in [('copy',True),('clear',False)]}
    print(json.dumps(out,sort_keys=True,indent=1))
