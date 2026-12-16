"""Combined response, independent third choice, and two distinct interventions."""
from words import initial,route,step,trial,solo,swap,weights
from fractions import Fraction as F
from math import prod
import sys,json

def case(arm,kind):
    h,opening=initial()
    early=[(5,19 if arm[0]=='C' else 21),(11,20 if arm[1]=='C' else 22)]
    prior=[]
    for k,(x,y) in enumerate(early):
        assert swap(h,y,[15,17][k])==(arm[k]=='C')
        h,i=step(h,(x,y),27+6*k)
        prior.append(i)
    h,two=route(h,39,[(15,16),(17,18)])
    h,combine=route(h,51,[(39,40),(41,42),(43,51),(44,52 if kind=='upstream' else 57)])
    assert h
    before=solo(h,75,45)
    transfers={'moved':[(45,46),(47,48),(49,50),(75,81)]}
    h,trans=route(h,75,transfers.get(kind,[(45,46),(47,75),(48,81),(49,50)]))
    assert h
    transferred=weights(h,93)
    h,cross=route(h,99,[(27,33),(28,34)])
    assert h
    z=29 if arm[2]=='C' else 105
    own=swap(h,z,31)
    h,third=route(h,111,[(99,z),(31,32)])
    assert h
    reports={t:solo(h,123,x) for t,x in [('S',93),('T',117),('W',87)]}
    st=trial(h,123,93,117)
    wt=trial(h,123,87,117)
    to36=F(opening['named'])*prod(F(row['named']) for row in prior)*F(two['named'])
    prefix=[combine,trans,cross,third]
    prices={k:prod(F(v[k]) for v in prefix) for k in ('named','origins')}
    complete={k:prices[k]*F(st[k]) for k in prices}
    return dict(opening=opening,early=prior,receivers=two,combine=combine,P=before,
                transfer=trans,at68=transferred,cross=cross,choice_preserves=own,
                third=third,**reports,ST=st,WT=wt,price36=str(to36),
                to84={k:str(v) for k,v in prices.items()},
                from36={k:str(v) for k,v in complete.items()},
                from8={k:str(v*to36) for k,v in complete.items()})

def run(pilot):
    out={}
    for kind in ['standard','upstream','moved']:
        for arm in ('OOO','OOC','COO','COC','OCO','OCC','CCO','CCC'):
            out[kind+'-'+arm]=case(arm,kind)
            if pilot:return out
    return out

if __name__=='__main__':
    print(json.dumps(run('--pilot' in sys.argv),sort_keys=True,indent=1))
