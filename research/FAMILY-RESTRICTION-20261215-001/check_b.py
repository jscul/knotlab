"""Verify reported counts against the independent joint-history classification."""
from pathlib import Path
import json
root=Path(__file__).parent
main=json.loads((root/'output.json').read_text())
replay=json.loads((root/'census/receipt.json').read_text())
all_mixed=[1,2,3,4,5]
even=[2,4]
assert len(main['counts'])==len(replay['cuts'])==4
for x,y in zip(main['counts'],replay['cuts'],strict=True):
    assert x['length']==y['depth']
    assert x['qualifying']==[] and y['comparisons']['complete']
    for names,token in [('named','.named'),('grouped','.roles')]:
        single=lambda k:x['single'].get(k+token,0)
        joint=lambda k:x['paired'].get(k+token,0)
        p=y['paths'][names]
        q=y['comparisons'][names]
        assert p['odd_entrance']==p['some_entrance']==single('all')
        assert p['both_entrances']==p['even_entrance']==single('all')-single('failed')
        assert p.get('copy',0)==single('copy')
        assert p.get('replacement',0)==single('full.copy')+single('full.even_entrance_positive')
        assert q.get('all',0)==joint('legal')
        assert q.get('complete_replacement',0)==joint('full')
        assert q.get('unequal_readouts',0)==2*joint('copy_to_even_entrance_positive')
        assert q.get('unequal_and_replaced',0)==2*joint('full_copy_to_even_entrance_positive')
index={tuple(map(tuple,v['steps'])):v for v in main['tapes']}
assert len(index)==195
assert all(v['outputs'][1]==all_mixed for v in index.values())
for key,row in replay['controls'].items():
    t=tuple(tuple(sorted(((a-1)//6,(b-1)//6))) for a,b in row['tape'])
    assert index[t]['outputs']==row['weights']
for change,expected in [(2,even),(1,all_mixed)]:
    t=((0,0),(0,0),(1,change),(0,0))
    assert index[t]['outputs']==[expected,all_mixed] and not index[t]['survivors'][0]
print('195 history types. All cut totals, copy controls and matched unequal outcomes checked.')
