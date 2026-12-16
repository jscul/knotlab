"""Compare the replay by input sections with the direct full-word calculation."""
from fractions import Fraction as Q
from pathlib import Path
from math import prod
import json

root=Path(__file__).resolve().parent
primary=json.loads((root/'prices.json').read_text())
replay=json.loads((root/'replay/receipt.json').read_text())

def same(a,b):
    for k,j in [('pair','pair'),('degrees','degrees'),('eligible','eligible'),('offers','all_offers'),
                ('slots','slots'),('named','named'),('origins','origin'),('stop','stop')]:
        if k=='slots' and not Q(a['named']):
            # Primary counts candidate pairs, the replay counts only actual offers.
            assert a[k]==6 and b[j]==0 and a['pair']==[92,99]
        else:
            assert str(a[k])==str(b[j]),(k,a,b)

count=0
for label,prefix in [('released_even','even'),('coupled_positive','both')]:
    start=replay[label]
    for path,x in start['paths'].items():
        case=prefix+''.join('X' if i=='cross' else 'D' for i in path.split('/'))
        y=primary[case]
        seed=start['seed_steps']
        for a,b in zip(y['preparation']['steps'],seed,strict=True):
            same(a,b)
        for i,rnd in enumerate(x['rounds']):
            assert sorted({w%2 for w in y['weights'][i+1]})==rnd['output_parities']
            for k,j in [('X','cross'),('D','within_first'),('other','within_second')]:
                same(y['forks'][i][k],rnd['fork']['choices'][j])
        rows=[v for rnd in x['rounds'] for v in rnd['steps']]+x['observer']
        for i,(a,b,c) in enumerate(zip(y['logical'],rows,y['permanent'],strict=True)):
            same(a,b)
            count+=1
            n=32+4*i if prefix=='even' else 12+4*i
            d=5+4*i if prefix=='even' else n-1
            assert c['degrees']==[d,d] and c['eligible']==n
            assert c['offers']==(d+1)*d//2+(277 if prefix=='even' else 0)
            assert Q(c['named'])==Q(2,n*d) and Q(c['origins'])==Q(2*a['slots'],n*d)
            assert c['same_menu']==(prefix=='both' or case[-2]=='D' or i<3)
        for k,j in [('named','named'),('origins','origin')]:
            assert x['origin_and_named'][j]==y['original_from_opening'][k]
            assert prod(Q(v[j]) for v in seed+rows)==Q(y['original_from_seed'][k])
            assert Q(x['departures'][j])+Q(x['origin_and_named'][j])==1
print(count,'positions and all alternatives matched, including permanent part prices')
