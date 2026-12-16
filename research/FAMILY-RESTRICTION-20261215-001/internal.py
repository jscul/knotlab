"""B523 full competition over equal named preparations. Descending missing-word tables."""
import sys,json
from pathlib import Path
from fractions import Fraction as Q
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'COMBINE-AGAIN-20261215-001'))
import words as law

def cut(arm,mode):
    x,y,z=arm
    start=law.seed()
    pairs=[(1,2),(3,9),(4,10),(5,19 if x=='C' else 21),(11,20 if y=='C' else 22),
           (15,16),(17,18)]
    h,early=law.route(start,9,pairs)
    h,q=law.route(h,51,[(39,40),(41,42),(43,51),(44,52 if mode=='release' else 57)])
    p=law.weights(h,45)
    tape=[(45,46),(47,75),(48,81),(49,50)] if mode!='moved' else [(45,46),(47,48),(49,50),(75,81)]
    h,transfer=law.route(h,75,tape)
    before={k:law.weights(h,i) for k,i in [('W',87),('S',93)]}
    h,a=law.step(h,(76,82),99)
    partner=77 if z=='C' else 83
    exchange=law.swap(h,partner,79)
    h,b=law.route(h,105,[(99,partner),(79,80)])
    prep=[a]+b['steps']
    assert h and len(law.labels(h))==80
    offers,deg,n,num=law.menu(h)
    trials={k:law.trial(h,117,i,111) for k,i in [('W',87),('S',93)]}
    single={k:law.solo(h,117,i) for k,i in [('W',87),('S',93),('T',111)]}
    assert all(before[k]==single[k]['weights'] for k in ('W','S'))
    lists={k:list(law.positions(offers[i])) for k,i in [('W',87),('S',93),('T',111)]}
    outside=[i for i in lists['T'] if not (87<=i<=98)]
    assert all([i for i in law.positions(offers[j]) if not (87<=i<=98 or 111<=i<=116)]==
               [i for i in outside if not (111<=i<=116)] for j in range(111,117))
    path=q['steps']+transfer['steps']+prep
    prices={}
    for record in ('named','origins'):
        stay=Q(1)
        leave=Q(0)
        for r in path:
            cost=Q(r[record])
            leave+=stay*(1-cost)
            stay*=cost
        assert stay>0 and leave+stay==1
        prices[record]=dict(to80=str(stay),from8_to80=str(stay*Q(early['named'])),first_departures=str(leave))
        for k,t in trials.items():
            value=stay*Q(t[record])
            prices[record][k]=dict(from36=str(value),from8=str(value*Q(early['named'])),
                                  first_departures=str(leave+stay-value))
    row=dict(early=early,first=q,transfer=transfer,P=p,before=before,preparation=prep,
             exchange=exchange,partners=lists,T_outside=outside,trial=trials,solo=single,prices=prices)
    return h,row

def has(root,ones):
    while root>1:
        i,a,b=law.nodes[root]
        root=b if i in ones else a
    return bool(root)

def joint(h1,h2):
    # One common base word. A W reversal works in h1, an S reversal in h2.
    def flip(h,i,j):
        if h<2:return h
        name,a,b=law.nodes[h]
        if name<min(i,j):return h
        if name in (i,j):a,b=b,a
        return law.node(name,flip(a,i,j),flip(b,i,j))
    from functools import cache
    flip=cache(flip)
    a=law.intersect(h1,h2)
    r=law.intersect(a,law.intersect(flip(h1,87,111),flip(h2,93,111)))
    if not r:return None
    xs=set()
    while r>1:
        i,a,b=law.nodes[r]
        if not a:xs.add(i)
        r=a or b
    assert has(h1,xs) and has(h2,xs)
    changes=[[has(u,xs^{i,111}) for i in (87,93)] for u in (h1,h2)]
    return dict(ones=sorted(xs),changes=changes)

def run(pilot):
    out={}
    for arm in (['CCO'] if pilot else ['CCO','CCC','COO','COC','OCO','OCC','OOO','OOC']):
        d={mode:cut(arm,mode) for mode in ['ordinary','moved','release']}
        h1,u=d['ordinary']
        h2,v=d['moved']
        assert set(law.labels(h1))==set(law.labels(h2))
        assert u['T_outside']==v['T_outside']
        assert set(u['partners']['S'])=={j+6 if 87<=j<=92 else j-6 if 93<=j<=98 else j for j in v['partners']['W']}
        out[arm]=dict(cases={m:r for m,(h,r) in d.items()},common=joint(h1,h2))
    return out

if __name__=='__main__':
    print(json.dumps(run('--pilot' in sys.argv),indent=1,sort_keys=True))
