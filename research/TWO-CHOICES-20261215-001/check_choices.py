"""Match every preparation and registered test factor with the independent receipts."""
from pathlib import Path
import json
from fractions import Fraction as F
r=Path(__file__).parent
data=json.loads((r/'replay/receipt.json').read_text())
s=(r/'choices.txt').read_text().splitlines()
terms={('QQQQ','standard'):'first_only', ('PPPP','standard'):'second_only',
       ('QQQQPPPP','standard'):'both', ('QQQQPPPP','substitute'):'replace'}
seen=set()
n=0
def check(t,row):
    assert int(t[t.index('eligible')+1])==row['eligible']
    assert int(t[t.index('pairs')+1])==row['offered_named']
    j=t.index('degrees')
    assert list(map(int,t[j+1:j+3]))==row['partners']
    assert F(t[t.index('chance')+1])==F(row['price'])
    assert F(row['stop'])==0
for line in s:
    t=line.split()
    if t[0]=='preparation':
        _,arm,order=t
        z=data['arms'][arm+'-'+order]['preparation']
        pre=iter(data['opening']+[z['earlier_receipts'][i] for i in order]+z['receivers'])
    elif t[0]=='named' and t[1]!='to':
        row=next(pre)
        assert sorted(row['pair'])==sorted(map(int,t[1:3]))
        check(t,row)
        n+=1
    elif t[0]=='partner':
        assert any(t[1]==str(v['marked'][0]) and t[-1]==str(v['preserving']) for v in z['question'].values())
    elif t[0]=='outer':
        assert list(map(int,t[-4:]))==[z['sector_count'].get(str((i,j)),0) for i in range(2) for j in range(2)]
    elif t[0]=='record':
        key=terms[tuple(t[1:])]
    elif t[0].isdigit():
        for order in ('XY','YX'):
            rec=data['arms'][arm+'-'+order]['records'][key]
            step=rec['steps'][int(t[0])-1]
            check(t,step)
            assert F(t[-1])==F(step['prefix'])
            n+=1
    elif t[0]=='end':
        for order in ('XY','YX'):
            rec=data['arms'][arm+'-'+order]['records'][key]
            assert F(t[1])==F(rec['price']) and F(t[3])==F(rec['other_draw'])
            seen.add((arm,order,key))
    elif t[0]=='summary':
        assert F(t[-3])==F(data['arms'][arm+'-XY']['from_seed_named_and_both'])
assert len(seen)==32 and n==248
print(n,'matched transitions,',len(seen),'ordered comparisons')
