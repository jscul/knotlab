"""Re-check two specified payments on both directly reconstructed Boolean functions."""
from fractions import Fraction as F
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent/'audit'))
from trade_read import cofactor_payment, mass, offer, role_core
from trade_words import inputs, replay

receipts=inputs(20)
results={}
for code in ('A','B'):
    record=receipts[code]
    d,h,_=replay(record)
    names=role_core(record['groups'])
    Z=mass(d,h,len(names))
    fresh=list(range(2907,2913))
    assert not set(fresh).intersection(names) and len(names)==128
    rows=[]
    for i,j in [(19,2562),(19,86)]:
        x,y=(i,j) if code=='A' else (receipts['correspondence'][str(i)],receipts['correspondence'][str(j)])
        assert offer(d,h,x,y)
        loss=F(d.exchange(h,x,y,128),Z)
        post=cofactor_payment(d,h,x,y,fresh)
        t=6+sum(offer(d,post,k,fresh[0]) for k in names if k not in (x,y))
        rows.append(dict(pair=[x,y],loss=str(loss),size=t,ratio=str(F(mass(d,post,132),Z))))
    results[code]=rows
    d.clear()
    if '--pilot' in sys.argv:
        break
if len(results)==2:
    a,b=results['A'],results['B']
    assert a[0]['ratio']!=b[0]['ratio'] and (a[0]['size'],b[0]['size'])==(16,56)
    assert a[1]['loss']==b[1]['loss'] and (a[1]['size'],b[1]['size'])==(82,74)
print(json.dumps(results,indent=2))
