"""Forward full-relation and ordinary-group replays at the same competition."""
import sys,json
from pathlib import Path
from math import comb
from fractions import Fraction as Q

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'FAMILY-RESTRICTION-20261215-001'))
from parts import law, parts, products, ordinary, birth


def record(path,model):
    h=law.seed()
    gs=[frozenset(range(1,9))]
    doubles=set()
    rows=[]
    for j,p in enumerate(path):
        first=9+6*j
        x,y=map(birth,p)
        live=set().union(*gs)
        assert set(p)<=live
        sizes=sorted(map(len,gs))
        if x==y:
            doubles.add(x)
        if model=='logical':
            t0=law.witness(h,*p)
            h,t=law.step(h,p,first)
            t['missing_witness']=t0
            assert bool(h)==(t['missing_witness'] is not None)
            if h:
                gs=parts(h)
        else:
            gs,t=ordinary(gs,p,first)
            if model!='all' and Q(t['named']):
                for origin in sorted({x,y}):
                    if model=='exempt' and origin in doubles:
                        continue
                    rest={i for i in live-set(p) if birth(i)==origin}
                    if len(rest)==2:
                        a=next(s for s in gs if rest<=s)
                        gs=[s for s in gs if s!=a]+[a-rest,frozenset(rest)]
        assert t['eligible']==len(live) and t['offers']==sum(comb(i,2) for i in sizes)
        t.update(record=sorted([x,y]),parts=sizes)
        rows.append(t)
        if not Q(t['named']):
            break
    return dict(steps=rows,prefix_prices=[products(rows[:j+1]) for j in range(len(rows))],
                first_refusal=(len(rows) if rows[-1]['named']=='0' else None),**products(rows))


def run(pilot):
    base=[(1,2),(9,10),(11,3),(12,4)]
    paths={a+'-'+b:base+[p,q] for a,p in [('R',(13,5)),('U',(15,5)),('other',(21,5))]
           for b,q in [('U',(16,6)),('R',(14,6))]}
    agree={}
    for name,last in [('direct',[]),('use',[(7,33)]),('extra',[(7,39)]),
                      ('repair-use',[(45,33)]),('repair-extra',[(45,39)])]:
        roots=[]
        for i in range(2):
            twins=[(15,16),(21,22)]
            path=[(1,2),(3,9),(4,10)]+(twins if not i else twins[::-1])+[(5,17),(11,18),(6,27)]+last
            paths[name+str(i)]=path+[(12,19)]
            if not pilot:
                roots.append(law.route(law.seed(),9,path)[0])
        if not pilot:
            a,b=roots
            if not a or not b:
                agree[name]=dict(reached=[bool(a),bool(b)])
                continue
            assert law.labels(a)==law.labels(b)
            agree[name]=dict(same_missing=a==b,same_menu=law.menu(a)==law.menu(b),
                             menus=[list(map(len,parts(s))) for s in roots])
    ans={}
    for k,path in paths.items():
        ans[k]={m:record(path,m) for m in ['logical','siblings','exempt','all']}
        if pilot:
            break
    return dict(comparison=agree,paths=ans)


if __name__=='__main__':
    print(json.dumps(run('--pilot' in sys.argv),indent=1,sort_keys=True))
