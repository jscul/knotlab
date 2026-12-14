"""Complete menus on the replays of the recorded 83-birth tape (every pair in every replay part meets)."""
import json
from itertools import combinations
from engine import replay_rows, World
from law3 import meets, TooBig
R = '/home/jscul/p-vs-np-contact-first/research/'
rows = list(json.load(open(R + 'CARRY-CAUSES-20261213-001/replay/recharge.json'))['actual_rows'].values())
tape = replay_rows(rows, validate=False)
for k in (35, 54, 63, 70):
    hi = k - 1
    h = tape[hi]; rep = World([h['part']]); act = World([h['part']]); act.pay(h['x'], h['y'], h['U'])
    withheld = set(h['U']); checked = bad = 0
    for g in tape[hi + 1:]:
        if g['x'] not in act.where: continue
        act.pay(g['x'], g['y'], g['U'])
        if g['x'] in withheld or g['y'] in withheld:
            withheld.update(g['U']); continue
        rep.pay(g['x'], g['y'], g['U'])
        for p in rep.parts.values():
            for a, b in combinations(p.names, 2):
                checked += 1; bad += not meets(p, a, b)
    print('withheld', k, 'replay pairs checked', checked, 'failures', bad, flush=True)
