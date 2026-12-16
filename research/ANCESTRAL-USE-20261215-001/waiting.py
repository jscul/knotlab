"""Check how delaying the next use can change a response without touching it."""
from prices import law
from pathlib import Path
import json,sys
from fractions import Fraction as Q
# Opening and the first D round, followed by the first double of the next use.
prefix=[(1,2),(3,9),(4,10),(5,11),(6,12),(7,8),
        (39,40),(41,42),(45,46),(43,44),(63,64)]
waiting=[(51,52),(53,54),(55,75)]
# Same second double, same cross and fourth, same three trial preparations and trial.
# Earlier new A is 69-74. Second double issues 99-104, last 111-116.
suffix=[(65,66),(69,99),(67,68),(111,112),(113,114),(115,117),(116,123)]

def test(last):
    h,r=law.route(law.seed(),9,prefix)
    assert h
    sets=[]
    for i,pair in enumerate(waiting+[(56,last)]):
        assert set(pair).isdisjoint(range(63,75))
        h,row=law.step(h,pair,75+6*i)
        assert h
        sets.append(row)
    g,d,n,c=law.menu(h)
    ten=set(range(65,75))
    assert all(ten-{j}<=set(law.positions(g[j])) for j in ten)
    assert len({d[j] for j in range(65,69)})==1
    end,z=law.route(h,99,suffix)
    assert all(Q(v['named']) for v in z['steps'][:-1])
    return dict(intervention=sets,ten_degrees=[d[j] for j in sorted(ten)],trial=z,prefix=r)

if __name__=='__main__':
    print(json.dumps({k:test(k) for k in ([81] if '--pilot' in sys.argv else [81,76])},indent=1,sort_keys=True))
