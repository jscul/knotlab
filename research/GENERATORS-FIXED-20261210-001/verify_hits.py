"""For each far-implying template found by the screen: extension both ways, the transfer check on the endless chain
(implied knots at every distance, order-only at every distance), separate products, three-part or not."""
import json, sys
from transfer import run
from tp_check import three_part
from chain2 import build
from itertools import product

def extends(tm):
    b = tm['b']; inner = [tuple(x) for x in tm['in']]; cross = [tuple(x) for x in tm['x']]
    ok = lambda a, ks: all(not (a[x] == a[y] == a[z]) for x, y, z in ks)
    bl = [a for a in product((0, 1), repeat=b) if ok(a, inner)]
    return all(any(ok(a + c, cross) for c in bl) for a in bl) and all(any(ok(a + c, cross) for a in bl) for c in bl)

rows = [json.loads(l) for l in open(sys.argv[1])][1:]
for r in rows:
    tm = {'b': r['b'], 'in': r['in'], 'x': r['x']}
    ext = extends(tm)
    tr = run(tm, tuple(r['t']), 3) if ext else None
    per = tr['steps'][tr['period_start']:] if tr else []
    far = [u for s in per for u in s['implied_in_window']]
    out = {'b': r['b'], 'x': r['x'], 'in': r['in'], 't': r['t'], 'extends_both_ways': ext,
           'every_distance_implied': sorted({tuple(u) for u in far}) if tr else None,
           'order_only_every_distance': all(s['order_only_here'] for s in tr['steps']) if tr else None,
           'medium_ok': tr['medium_ok_window'] if tr else None, 'period': (tr['repeat_at'] - tr['period_start']) if tr else None,
           'groups_L4': r['groups'], 'three_part': three_part(build([tuple(x) for x in r['in']], [tuple(x) for x in r['x']], r['b'], 4), 4 * r['b'])}
    print(json.dumps(out), flush=True)
