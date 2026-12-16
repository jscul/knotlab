"""Reconcile all five cuts including the unrelated-interaction mass."""
import json
from fractions import Fraction as F
from pathlib import Path
from collections import Counter

here=Path(__file__).parent
a=json.loads((here/'triples.json').read_text())
b=json.loads((here/'census'/'receipt.json').read_text())
for row,external in zip(a['one_companion'],['one-companion','same-second-rival']):
    alt=b['controls'][external]
    assert row['q']==alt['q'] and row['p']==alt['p']
    assert {int(t[::-1],2) for t in row['patterns']}==set(alt['masks'])-{0}
    assert row['K']==[list(divmod(i,2)) in alt['parity_sectors'] for i in range(4)]

fields=dict(all_pairs='all_placements',both_pay='q_then_p_legal',full='all_four',
            both_tests='both_singles_after',triples_4='every_three',raw='raw',
            raw_both_pay='raw_legal',raw_tests_10='raw_q_single_after',
            raw_tests_01='raw_p_single_after',raw_singles='raw_both_singles_after',
            raw_rival='raw_rival',singles_no_full='both_singles_no_full',
            singles_no_full_rival='both_singles_no_full_with_rival')
assert len(a['cuts'])==len(b['cuts'])==5
for k,(x,y) in enumerate(zip(a['cuts'],b['cuts'])):
    assert x['prior']==y['cut']==k and x['tables']==y['tables']
    assert x['counts']['histories']==y['histories'] and y['complete']
    assert y['grouped']['all_placements']==x['counts']['placements']
    assert y['reach']=='1'
    assert all(y[v]==x['stops']=='0' for v in ['prior_stop','first_stop','second_stop'])
    assert F(x['mass']['fresh'])==F(y['mixed_second'])+F(y['two_fresh_second'])
    for tag,ref in fields.items():
        assert x['counts'].get(tag,0)==y['named'][ref],(k,tag)
        assert F(x['mass'].get(tag,0))==F(y['free_probability'][ref]),(k,tag)
    c=Counter()
    for entry in y['old_masks']:
        masks=set(entry['masks'])
        qty=entry['named_placements']
        covered=sum(any(m&t==t for m in masks) for t in (7,11,13,14))
        c['triples_'+str(covered)]+=qty
        if all(any(m&t for m in masks) for t in (1,2,4,8)):
            c['all_separately']+=qty
    assert all(x['counts'].get(tag,0)==v for tag,v in c.items())
    assert y['named']['raw_matched']==0 and F(y['free_probability']['raw_matched'])==0
    print(k, y['tables'],x['counts']['placements'],y['named']['raw'],y['free_probability']['raw'])
print('Agreed on',2*5*len(fields),'named counts and rational masses plus masks, coverage, controls and stops.')
