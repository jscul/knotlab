"""Forward and backward sums on each conditional prefix."""
from fractions import Fraction as Q
from pathlib import Path
import json
r=Path(__file__).resolve().parent
p,q=[json.loads((r/x).read_text()) for x in ['prices.json','replay/receipt.json']]
checks=0
for a,b in [('odd','all_odd'),('even','mixed_even')]:
    assert q[b]['opening']['all_original_pairs']=='2/1365'
    for k,path in [('double',q[b]['old_doubles']),('issue',q[b]['preceding_birth']['steps'])]:
        last=Q(1)
        for s,t in zip(p[a][k],path,strict=True):
            assert s['step']==t['depth']
            assert s['mass']==t['probability']
            assert s['leaves_here']==t['first_departure_mass']
            assert not Q(t['stop_mass'])
            assert Q(s['mass'])+Q(s['leaves_here'])==last
            last=Q(s['mass'])
            checks+=1
        if k=='double' or a=='odd':
            assert last>0
        else:
            assert not last
print(checks,'prefixes agree')
