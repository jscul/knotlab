"""A marked pair alone versus the comparison of all pairs."""
from control import direct, physical
from check import trial
import json

steps = [(1,2),(3,9),(4,10),(5,11),(6,12),(7,8),(13,14),(39,40),
         (51,52),(53,54),(57,58),(55,59),(63,69),(45,46),(47,87),(93,94),
         (95,96),(99,105)]
s = physical(steps)
rows = []
for i,p in enumerate([(41,42),(97,98)]):
    m,old,ok = direct(s,*p)
    assert ok and old[:2]==((0,1),(2,3))
    assert old[2]==[(0,1),(1,6)][i]
    fresh = trial(p,18)
    n,check = s.attempt(fresh)
    assert n,check
    a,b,c = direct(n,*fresh.output[:2])
    assert b[1]==[(8,15),(12,23)][i]
    matched = [v for v in sorted(s.live) if v!=p[0] and direct(s,p[0],v)[2]]
    rows.append(dict(before=p,old_counts=old,old_mass=m,fresh=fresh.output,new_counts=b,
                     new_mass=a,legal_partners=matched))
assert len(rows[0]["legal_partners"])!=len(rows[1]["legal_partners"])
print(json.dumps(dict(start=steps,rows=rows),indent=2))
