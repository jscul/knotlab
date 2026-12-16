"""Actual seed, original offers and a matched permanent partition. All probabilities are unconditional at their stated start."""
from fractions import Fraction as Q
import sys,json
from pathlib import Path
from itertools import product
from sequences import control
from parts import law,ordinary,parts,products

root=Path(__file__).resolve().parent
match=json.loads((root/'sequences.json').read_text())['levels']['7']['matched']
paths=dict(control=control,**match)

def receipt(start,role):
    prior=[(1,2)]
    if start=='even':prior.extend([(3,9),(4,10),(5,11),(6,12),(7,8)])
    h,seed=law.route(law.seed(),9,prior)
    base=3+6*len(prior)
    gs=parts(h)
    even=[2,4];both=[1,2,3,4,5]
    assert law.weights(h,base)==(even if start=='even' else both)
    rows=[];null=[];out=dict(prior=seed,parts=[sorted(t) for t in gs],law=rows,permanent=null)
    tr=[(43,44),(45,46),(47,49),(48,55)]
    for k,(x,y) in enumerate(list(paths[role])+tr,1):
        pair=(x+base-1,y+base-1)
        new=base+6*k
        g,d,n,total=law.menu(h)
        same=all({j,*law.positions(g[j])}==group for group in gs for j in group)
        gs,a=ordinary(gs,pair,new)
        a['same_menu']=same
        h,w=law.step(h,pair,new)
        assert Q(a['named']) and (Q(w['named']) or k==11)
        rows.append(w);null.append(a)
        if k==7:
            assert not (set(law.labels(h)) & set(range(base,base+6)))
            out['weights']=law.weights(h,new)
            assert out['weights']==(both if role=='copy' and start=='both' else even)
    assert null[0]['same_menu'] and bool(h)==(start=='both' and role=='copy')
    for label,seq in [('actual',rows),('comparison',null)]:
        out[label]=dict(to_choice=products(seq[:4]),to_issue=products(seq[:7]),
                        trial_ready=products(seq[:10]),completed=products(seq))
    out['from_seed']=dict(to_issue=products(seed['steps']+rows[:7]),
                          trial_ready=products(seed['steps']+rows[:10]),completed=products(seed['steps']+rows))
    return out

if __name__=='__main__':
    opt=[('even','copy')] if '--pilot' in sys.argv else product(('even','both'),paths)
    print(json.dumps({s+'-'+c:receipt(s,c) for s,c in opt},indent=1,sort_keys=True))
