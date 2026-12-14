"""Use the alternative horizon implementation and literal two-service census."""
from fractions import Fraction as F
from pathlib import Path
from math import comb
import json, sys
from upper import HERE
sys.path.insert(0,str(HERE.parent/'repeat'))
from review import C, replay_one, transitions, price

base, catalogue=C.seed()
main=catalogue.entries[0]
records=json.loads((HERE/"remaining.json").read_text())
for v in records['new'][:1 if '--pilot' in sys.argv else None]:
    e=replay_one(main,base,v['record'])
    q=v['ranks']
    audit=C.Catalogue()
    audit.buckets[(len(e.acting.names),e.acting.count)]=[e]
    census=C.Census(audit,e,2,max(e.paid.output)+1,only=e.number).run()
    assert all(x['probability']==1 and x['fresh_distribution']=={0:F(1)} for x in census)
    m=len(e.acting.names)
    count,reserved=transitions(e)
    assert F(count,comb(m,2))==F(q['menu']['share'])
    share=F(q['live']['upper_share'])
    high=max(price(m,share,count,reserved,j) for j in range(3,q['through']+1))
    assert high<=F(q['largest_upper'])<1
    print(e.number,count,q['through'],high)
