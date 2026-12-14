import json, sys, time
from engine import replay_rows, links_from
R='/home/jscul/p-vs-np-contact-first/research/'
d=json.load(open(R+'CARRY-CAUSES-20261213-001/replay/results.json'))
rows=list(d['through_35']['rows'].values())
t0=time.time()
tape=replay_rows(rows)
print('replayed',len(tape),'births in',round(time.time()-t0,2),'s')
mine={t['k']:t['lost'] for t in tape if t['k']>=16}
theirs={int(k):v for k,v in d['through_35']['actual_losses_by_slot'].items()}
print('loss counts agree from 16:', all(mine[k]==theirs[k] for k in theirs), {k:v for k,v in mine.items() if v})
print('loss slots before 16:', {t['k']:t['lost'] for t in tape if t['k']<16 and t['lost']})
idx={t['k']:i for i,t in enumerate(tape)}
for src,targets in d['through_35']['earlier_omission_matrix'].items():
    out=links_from(tape, idx[int(src)])
    got={tape[i]['k']:v for i,v in out.items()}
    want={int(k):v['restored'] for k,v in targets.items()}
    print('omit',src,'mine',{k:got.get(k,0) for k in want},'theirs',want)
print('birth 35 acting size', tape[idx[35]]['size'], 'groups', [len(g) for g in tape[idx[35]]['groups']])
