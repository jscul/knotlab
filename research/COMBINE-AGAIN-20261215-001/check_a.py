"""Reconcile the independent table and the full named-word calculation."""
from pathlib import Path
from fractions import Fraction
import json

base=Path(__file__).parent
read=lambda name: json.loads((base/name).read_text())
main=read('separate.json')
other=read('replay/receipt.json')
steps=0

def compare(a,b):
    global steps
    for i,j in [('pair','pair'),('eligible','eligible'),('offers','total_offers'),
                ('degrees','partners'),('named','named'),('origins','origin')]:
        assert a[i]==b[j],(i,a,b)
    assert b['slots']==(a['slots'] if a['named']!='0' else 0)
    assert a['stop']==int(b['stop'])==0
    assert Fraction(a['origins'])==a['slots']*Fraction(a['named'])
    steps+=1

assert set(main)-set(other['arms'])=={'paired-YX','crossed-YX'}
assert len(main)==12 and len(other['arms'])==10
for key,row in other['arms'].items():
    m=main[key]
    assert m['price8']==row['named_prefix_from_seed']
    assert m['price20']==row['named_prefix_from_20']
    assert m['named_from8']==row['products_from_seed']['named']
    assert m['cross_from8']==row['products_from_seed']['origin']
    early=row['prefix_from_20']
    for a,b in zip(m['pre']['steps']+m['early']+m['receivers']['steps'],
                   other['opening']+early,strict=True):
        compare(a,b)
    if m['swaps']:
        for item in early[:2]:
            tag=item['role']
            assert item['questions']['preserves']==m['swaps'][tag]==(key['XY'.index(tag)]=='C')
            assert not item['questions']['payer_swap_preserves']
    else:
        # Name 5 is common to both first payments. Name 12 is common to both second payments.
        for item,ref,slot in zip(early[:2],('7','13'),(1,0),strict=True):
            assert item['questions']['both_references'][ref][slot]==key.startswith('paired')
        reverse=main[key.replace('XY','YX')]
        for part in ('U','V'):
            assert m[part]['weights']==reverse[part]['weights']
        assert m['trial']['named']==reverse['trial']['named']
        assert m['price8']==reverse['price8']
    compare(m['trial'],row['trial'])
    for label,parity,test in zip(('U','V'),row['support_by_issue'],row['solo'],strict=True):
        solo=m[label]
        assert sorted({w%2 for w in solo['weights']})==parity
        assert solo['origins']==test['origin_price']
        for a,b in zip(solo['steps'],test['steps'],strict=True):compare(a,b)
    assert (m['trial']['named']!='0')==all(m[k]['origins']!='0' for k in ('U','V'))
    assert (m['trial']['named']!='0')==(key.split('-')[0] in ('OO','paired'))
print('10 independent histories,',steps,'step comparisons, 2 control reorderings checked by symmetry')
