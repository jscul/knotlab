"""Compare each paid or refused step, not just the final probabilities."""
from pathlib import Path
import json
here=Path(__file__).resolve().parent
primary=json.loads((here/'prices.json').read_text())
replay=json.loads((here/'replay/receipt.json').read_text())
count=0
def compare(rows,rows_again):
    global count
    for a,b in zip(rows,rows_again,strict=True):
        for x in ['pair','named','eligible','degrees','offers','origins','slots','stop']:
            key=dict(offers='total_offers',origins='origin',slots='origin_slots',stop='stopped').get(x,x)
            # Primary counts candidate slots, replay counts only offered slots.
            if x=='slots' and a['named']=='0':
                assert a[x]>0 and b[key]==0
                continue
            assert a[x]==b[key], (x,a[x],b[key],a['pair'])
        if 'joint' in a:
            assert a['joint'][1]==b['available_joint_mass']
            assert sorted(a['size'])==sorted(map(len,b['parts']))
        count+=1
for tag,case in primary.items():
    other=replay[tag]
    immediate=case['immediate']
    compare(immediate['preparation']['steps'],other['preparation'])
    assert immediate['first'][1]==other['immediate']['first_joint']
    assert immediate['both']==other['immediate']['consecutive_two']
    assert immediate['permanent_both']==other['permanent_parts_immediate']['consecutive_two']
    for key,match in [('loss','older_loss'),('loss_after','post_replacement_loss'),('all','turnover'),
                      ('test_a','newborn_first'),('test_b','newborn_second')]:
        if key not in case:continue
        for method,alt in [('steps','logical'),('permanent','permanent_parts')]:
            compare(case[key][method],other['comparison'][match][alt]['rows'])
print('Prices, pair, eligibility, degrees and offer counts agree on',count,'rows.')
