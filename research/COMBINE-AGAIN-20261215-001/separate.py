"""First study. Complete named preparations and origin records on separate copies."""
import sys,json
from fractions import Fraction as F
from words import initial,route,step,trial,solo,swap

def case(arm,order):
    h,base=initial()
    controls={'paired':[(5,6),(11,12)],'crossed':[(5,11),(6,12)]}
    origins=[]
    swaps={}
    if arm in controls:
        choose=controls[arm]
    else:
        choose=[(15,5 if arm[0]=='C' else 22),(21,11 if arm[1]=='C' else 16)]
    for k,tag in enumerate(order):
        i='XY'.index(tag)
        pair=choose[i]
        if arm not in controls:
            swaps[tag]=swap(h,pair[1],[7,13][i])
        h,row=step(h,pair,27+k*6)
        assert h
        origins.append(row)
    h,recv=route(h,39,[(7,8),(13,14)])
    assert h
    u=solo(h,51,39)
    v=solo(h,51,45)
    xy=trial(h,51,39,45)
    pr=F(origins[0]['named'])*F(origins[1]['named'])*F(recv['named'])
    return dict(pre=base,swaps=swaps,early=origins,receivers=recv,U=u,V=v,trial=xy,
                price20=str(pr),price8=str(pr*F(base['named'])),
                named_from8=str(pr*F(base['named'])*F(xy['named'])),
                cross_from8=str(pr*F(base['named'])*F(xy['origins'])))

def run(pilot):
    out={}
    for arm in (['CO'] if pilot else ['CC','CO','OC','OO','paired','crossed']):
        for order in (['XY'] if pilot else ['XY','YX']):
            out[arm+'-'+order]=case(arm,order)
    return out

if __name__=='__main__':
    print(json.dumps(run('--pilot' in sys.argv),sort_keys=True,indent=1))
