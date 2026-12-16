"""Reconcile the independent table and the full named-word calculation."""
from pathlib import Path
from fractions import Fraction
import json

base=Path(__file__).parent
read=lambda name: json.loads((base/name).read_text())
main=read('reuse.json')
other=read('census/receipt.json')
steps=0

def compare(a,b):
    global steps
    for i,j in [('pair','pair'),('eligible','eligible'),('offers','total_offers'),
                ('degrees','partners'),('named','named'),('origins','origin')]:
        # The independent menu lists families in X,Y then Q then P order.
        v=b[j][::-1] if i=='degrees' and a['pair'] in ([93,117],[87,117]) else b[j]
        assert a[i]==v,(i,a,b)
    assert b['slots']==(a['slots'] if a['named']!='0' else 0)
    assert a['stop']==int(b['stop'])==0
    assert Fraction(a['origins'])==a['slots']*Fraction(a['named'])
    steps+=1

def compare_route(a,b):
    for u,v in zip(a['steps'],b['steps'],strict=True):compare(u,v)
    assert a['named']==b['named'] and a['origins']==b['origin']
    assert a['departure']==b['origin_first_departure']
    if 'weights' in a:
        assert sorted({w%2 for w in a['weights']})==b['parities']

kinds={'standard':'regular','upstream':'upstream_substitute','moved':'transfer_substitute'}
assert len(main)==len(other['results'])==24
for key,m in main.items():
    kind,choices=key.split('-')
    r=other['results'][choices+'/'+kinds[kind]]
    prep=other['preparations'][choices[:2]]
    assert m['price36']==prep['named_price_from_seed']
    for a,b in zip(m['opening']['steps']+m['early']+m['receivers']['steps'],
                   other['opening']+prep['steps'],strict=True):
        compare(a,b)
    for i,j in [('combine','Q'),('P','P_at_52'),('transfer','transfer'),
                ('cross','new_crosses'),('third','third_choice')]:
        compare_route(m[i],r[j])
    assert sorted({w%2 for w in m['at68']})==r['S_at_68']['parities']
    assert m['choice_preserves']==r['third_exchange']['preserves']==(choices[2]=='C')
    for label in 'SWT':
        compare_route(m[label],r['final_solos'][label])
    old=(choices[:2]=='OO' or kind=='upstream')
    third=choices[2]=='O'
    for label,answer in [('P',old),('S',old or kind=='moved'),('W',old or kind!='moved'),('T',third)]:
        assert (m[label]['named']!='0')==answer
        assert any(w%2==0 for w in m[label]['weights'])
    for name in ['ST','WT']:
        compare(m[name],r['trials'][name])
        assert (m[name]['named']!='0')==(old and third)
    for i,j in [('named','named'),('origins','origin')]:
        assert m['to84'][i]==r['prefix_from_36'][j]
        assert m['from36'][i]==r['trials']['ST']['from_36'][j]
        assert m['from8'][i]==r['trials']['ST']['from_seed_with_named_preparation'][j]
bad=main['moved-CCO']
assert all(bad[k]['named']!='0' for k in ('S','T')) and bad['ST']['named']=='0'
print('24 paths,',steps,'priced steps, including the intervention with two individual successes and refusal')
