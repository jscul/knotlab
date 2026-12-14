"""Task 1: the recorded 83-birth tape (CARRY-CAUSES-20261213-001/replay, recharge)."""
import json, sys
from engine import replay_rows, links_from
from kept import follow
R = '/home/jscul/p-vs-np-contact-first/research/'
d = json.load(open(R + 'CARRY-CAUSES-20261213-001/replay/recharge.json'))
rows = list(d['actual_rows'].values())
tape = replay_rows(rows, validate=True)
loss = [i for i, t in enumerate(tape) if t['lost'] and t['k'] >= 16]
print('births', len(tape), 'losses from 16:', [(tape[i]['k'], tape[i]['lost']) for i in loss], flush=True)
out = {}
for hi in loss:
    r = follow(tape, hi, horizons=(), limit=10**9, trace=True)
    tr = r.pop('trace')
    r['kdir_by_birth'] = {k: v for k, v, _ in tr}
    r['common_by_birth'] = {k: c for k, _, c in tr}
    r['transfers'] = {tape[g]['k']: v for g, v in r['transfers'].items()}
    lit = links_from(tape, hi)
    r['literal_links'] = {tape[g]['k']: v for g, v in lit.items()}
    out[tape[hi]['k']] = r
    print(tape[hi]['k'], 'labels', r['labels'], 'kdir0', r['kdir0'], 'emptied', r['emptied'], r['how'],
          'kdir at end', tr[-1][1] if tr else None, 'withheld births', r['withheld_births'], 'family births', r['fam'],
          'transfers', r['transfers'], 'literal', r['literal_links'], flush=True)
json.dump(out, open('../results/task1.json', 'w'), indent=1)
