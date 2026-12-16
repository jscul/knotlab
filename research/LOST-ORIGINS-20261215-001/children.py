"""Controls for paid records along one first-use line. No observation labels used by the laws."""
from pathlib import Path
from fractions import Fraction as Q
from math import comb,prod
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'FAMILY-RESTRICTION-20261215-001'))
from parts import law,parts,birth,ordinary,products

def steps(roles,model):
    gs=[frozenset(range(1,9))]
    h=law.seed()
    out=[]
    for j,(a,b) in enumerate(roles):
        new=9+6*j
        live=sorted(set().union(*gs))
        assert len(live)==8+4*j
        sizes=list(map(len,gs))
        left=[i for i in live if birth(i)==a]
        right=[i for i in live if birth(i)==b]
        p=left[0],right[int(a==b)]
        # Slot choices are symmetric given the history.
        if model=='logical':
            h,t=law.step(h,p,new)
            if h:gs=parts(h)
        else:
            gs,t=ordinary(gs,p,new)
            if model=='siblings' and Q(t['named']):
                for slots in [left] if a==b else [left,right]:
                    g=set(slots)-set(p)
                    if len(g)==2:
                        block=next(r for r in gs if g<=r)
                        assert len(block)>2
                        gs=[r for r in gs if r!=block]+[block-g,frozenset(g)]
        assert t['eligible']==len(live) and t['offers']==sum(comb(s,2) for s in sizes)
        t.update(before=sorted(sizes),record=[a,b],survivors_before=[len(left),len(right)])
        if not Q(t['named']):
            assert j==len(roles)-1
            t['both_available']=set(p)<=set(live)
        else:
            t['after']=sorted(map(len,gs))
        out.append(t)
    return dict(rows=out,**products(out))

if __name__=='__main__':
    examples=dict(along=[(0,0),(0,1),(1,2),(1,3),(1,4),(1,1)],
                  double=[(0,0),(1,1),(0,1),(0,1),(0,1)])
    pilot='--pilot' in sys.argv
    out={key:{rule:steps(r[:3] if pilot else r,rule) for rule in ['logical','siblings','all']}
            for key,r in examples.items()}
    print(json.dumps(out,sort_keys=True,indent=1))
