"""Reconcile independently reconstructed full-word and parity-family menus."""
from fractions import Fraction as Q
import json
from pathlib import Path
root=Path(__file__).parent
read=lambda x:json.loads((root/x).read_text())
primary=read('internal.json')
replay=read('replay/receipt.json')
steps=0

def compare(a,b):
    global steps
    assert a['pair']==b['pair'] and a['degrees']==b['partners'],(a,b)
    assert a['eligible']==b['eligible'] and a['offers']==b['total_offers']
    assert not a['stop'] and not int(b['stop'])
    assert a['named']==b['named'] and a['origins']==b['origin']
    assert b['slots']==(a['slots'] if Q(a['named']) else 0)
    steps+=1

def compare_path(x,y):
    for a,b in zip(x,y,strict=True):compare(a,b)

assert len(replay['arms'])==24 and len(primary)==8
for arm,z in primary.items():
    for mode,alt in [('ordinary','regular'),('moved','transfer_substitute'),('release','release')]:
        r=replay['arms'][arm+'/'+alt]
        x=z['cases'][mode]
        assert x['exchange']==r['comparison']['preserves']==(arm[2]=='C')
        compare_path(x['early']['steps'],replay['opening']+replay['preparation'][arm[:2]]['steps'])
        compare_path(x['first']['steps'],r['Q_prices']['steps'])
        compare_path(x['transfer']['steps'],r['transfer_prices']['steps'])
        compare_path(x['preparation'],sum([p['steps'] for p in r['inside_prices']],[]))
        assert sorted({n%2 for n in x['P']})==r['P_at_52']
        for k,i in [('S',93),('W',87),('T',111)]:
            assert x['partners'][k]==r['partners'][str(i)]['full']
            test=x['solo'][k]
            b=r['solos'][k]
            assert sorted({n%2 for n in test['weights']})==b['parities']
            compare_path(test['steps'],b['steps'])
            if k=='T':continue
            assert test['weights']==x['before'][k]
            trial=r['trials'][k+'T']
            compare(x['trial'][k],trial)
            for a,c in [('origins','origin'),('named','named')]:
                prices=x['prices'][a]
                assert prices['to80']==r['prefix_36'][c]
                assert prices[k]['from36']==trial['from_36'][c]
                assert prices[k]['from8']==trial['from_seed_with_named_preparation'][c]
                assert prices[k]['first_departures']==trial['first_departures_from_36'][c]
        assert x['prices']['named']['from8_to80']==r['named_prefix_seed']
        assert all(v>0 for v in map(int,[b['eligible'] for b in x['preparation']]))
        assert all([i for i in x['T_outside'] if i<111]==r['partners'][str(j)]['outside_S_W_T'] for j in range(111,117))
    if arm[2]=='O' and arm[:2]!='OO':
        assert z['common']['changes']==[[True,False],[False,True]]
        assert primary[arm]['cases']['ordinary']['T_outside']==primary[arm]['cases']['moved']['T_outside']
# A wrong assumption of equal S,T permission after changing the transfer must fail.
x=primary['CCO']['cases']
assert x['ordinary']['trial']['S']['named']=='0' and x['moved']['trial']['S']['named']=='1/1080'
print(steps,'priced comparisons on 24 histories, including standalone tests and all six outside lists')
