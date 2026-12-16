"""Exercise the frozen comparison ladder on synthetic answer tables and the old forecast controls."""
from copy import deepcopy
from itertools import combinations
from pathlib import Path
import sys

here=Path(__file__).resolve().parents[1]
a=here.name+'A'
sys.path.insert(0,str(here.parents[1]/'experiments'/a/(a+'-E001_fifth')))
from fifth import comparison,compare,seal
from census import questions,totals

seal()
# The following four-name orbits are only a check on the reporting interface.
# One yes on an overlap versus one yes on a disjoint query. Same total, different split.
shape=(1,)*4
keys=list(questions(shape))
def synthetic(n,kind,success=False):
    bits=['0']*len(keys)
    match=next(i for i,(k,_) in enumerate(keys) if k==kind)
    bits[match]='1'
    if success:
        bits[0]='1'
    obs=(shape,''.join(bits))
    return dict(history=[[n,n+1]],offered=0,relation=(shape,str(n)),reading=obs,totals=totals(obs))
x=synthetic(1,'overlap')
y=synthetic(2,'disjoint')
z=synthetic(3,'disjoint',True)
v=synthetic(4,'disjoint',True)
row=dict(classes=[x,y,z,v],readings=3,paths=4,matches=[dict(openings=[2,3],permutation=list(enumerate(range(4))))])
assert comparison(row)['first']==dict(components=3,indexed=2,full_match=1)
for cmd in ['suppress','duplicate']:
    bad=deepcopy(row)
    if cmd=='suppress':
        bad['matches'].clear()
    else:
        bad['classes'][0]['relation']=bad['classes'][1]['relation']
    try:
        comparison(bad)
    except AssertionError:
        continue
    raise AssertionError(cmd)
# Real cases, deliberately outside the target law. One fork, no genuine match.
law=(0,2,6,8)
a=compare(8,law,[[1,2]],[[7,8]])
assert a['separation'] is None and a['reuse']==['6/11','6/11']
assert compare(8,law,[[1,2]],[[1,2],[3,4]])['separation']=='two'
assert compare(8,law,[[1,2],[3,4]],[[1,2],[3,9]])['separation']=='three'
print("Synthetic comparison stages and both corruptions passed. Old stopped and two/three-payment controls passed.")
