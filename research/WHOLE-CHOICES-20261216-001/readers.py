"""Direct projections and free draws inside one six and its descendants.
Use slots 3 through 8 for the six so that new names start at 9.
"""
from fractions import Fraction as Q
from itertools import product,permutations
from math import prod
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ISSUE-SIZE-20261216-001'))
from control import check
from release import law,parts,products,update


def reader(g,nextname):
    return [(g,g+1),(g+2,g+3),(g+4,nextname),(g+5,nextname+6)]


def signs(h):
    # Read every whole word reached on these 18 names. Go once down each
    # branch for each assignment actually present.
    signs_count={}
    def visit(t,vec):
        if t==0:
            return
        if t==1:
            assert all(0<x<6 for x in vec)
            sign=''.join(str(x%2) for x in vec)
            signs_count[sign]=signs_count.get(sign,0)+1
            return
        i,a,b=law.nodes[t]
        j=(i-9)//6
        visit(a,vec)
        vec[j]+=1
        visit(b,vec)
        vec[j]-=1
    visit(h,[0,0,0])
    for s,k in signs_count.items():
        assert k==prod((30,32)[int(v)] for v in s)
    return signs_count


def trial(odd,order):
    H={format(x,'06b') for x in range(64) if x.bit_count()%2==odd and x not in (0,63)}
    h=law.place(tuple(int(format((1<<w)-1,'06b') in H) for w in range(7)),8)
    g=parts(h)
    links={}
    ordinary_first=None
    rows=[]
    blocks={}
    path=[(3,4),(5,6),(7,8)]+reader(9+6*order[0],27)+reader(9+6*order[1],51)
    for j,p in enumerate(path):
        menu=parts(h)
        blocks[j]=menu
        if j==7:
            other=(9+6*order[1],9+6*order[2])
            _,cross=law.step(h,other,9+6*j)
            assert Q(cross['origins'])==(Q(36,187) if odd else 0)
        a,b=law.step(h,p,9+6*j)
        b['sizes']=sorted(map(len,menu))
        rows.append(b)
        if ordinary_first is None:
            g,links,t=update(g,links,p,9+6*j)
            if a and parts(a)!=g:
                ordinary_first=dict(after=j+1,ordinary=sorted(map(len,g)),actual=sorted(map(len,parts(a))))
        elif j==2:
            g,links,third=update(g,links,p,9+6*j)
        if j==2:
            z=signs(a)
            expected={'000','011','101','110'} if odd else {'100','010','001'}
            assert set(z)==expected and list(map(len,parts(a)))==[18]
        if not a:
            assert not odd and j==10
            break
        h=a
    assert len(rows)==11 and bool(a)==bool(odd)
    data=dict(steps=rows,common=products(rows[:10]),all=products(rows),
              signs=z,cross=cross,ordinary=ordinary_first,third=third)
    return data,blocks


def singletons():
    # Keep the actual six older origin groups distinct, on a supplied
    # six-member part. New issues still have six interchangeable slots.
    old=(9,15,21,27,33,39)
    gs=[frozenset(old)]
    links={}
    steps=[]
    path=list(zip(old[::2],old[1::2]))+reader(45,63)
    for j,p in enumerate(path):
        gs,links,row=update(gs,links,p,45+6*j)
        steps.append(row)
        if not Q(row['named']):
            break
    assert len(steps)==6 and not Q(steps[-1]['named'])
    return steps


def run(pilot):
    cases={}
    for j,p in enumerate(permutations(range(3))):
        if j and pilot:break
        outcomes=[trial(b,p) for b in range(2)]
        a,b=(t for t,_ in outcomes)
        first_menu=next(i+1 for i in range(11) if outcomes[0][1][i]!=outcomes[1][1][i])
        first_price=next(i+1 for i in range(11) if a['steps'][i]['named']!=b['steps'][i]['named'])
        cases[''.join(map(str,p))]=dict(E=a,O=b,first_menu=first_menu,first_price=first_price)
    checks=[check(6,{format(x,'06b') for x in range(1,63) if x.bit_count()%2==odd}) for odd in range(2)]
    assert all(y['is_knot'] for y in checks)
    return dict(cases=cases,checks=checks,singletons=singletons())


if __name__=='__main__':
    print(json.dumps(run('--pilot' in sys.argv),sort_keys=True,separators=(',',':')))
