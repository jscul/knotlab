"""Referee R1: the even-class stage on 12 names found by my encoding (cell even 12 cadical153 lex). Re-read it by brute
force and growth.faithful, list its four-name projection, the parts of S, the pair-rule check, the names used, and
search for an order the pair law can grow (cadence one, every prefix faithful). Run from the repository root."""
from itertools import combinations
from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ref
from orders_ref import make_reader, grown_order

ST = [(0, 3, 10), (0, 3, 11), (0, 8, 9), (0, 8, 11), (0, 9, 10), (1, 2, 7), (1, 2, 9), (1, 6, 9), (1, 6, 11), (1, 7, 11),
      (2, 5, 7), (2, 5, 10), (2, 9, 10), (3, 4, 6), (3, 4, 7), (3, 4, 10), (3, 7, 11), (4, 5, 7), (4, 5, 10), (6, 8, 9),
      (6, 8, 11)]
n = 12
sol = ref.solutions(n, ST)
S = (0, 1, 2, 3)
held = {}
for t in ST:
    ins = tuple(v for v in t if v in S)
    out = [v for v in t if v not in S]
    if len(ins) == 2:
        held.setdefault(out[0], []).append(ins)
ok, bad = ref.faithful_brute(ST)
f = make_reader(n)
order = grown_order(ST, f)
order_gate = None
if order:
    order_gate = all(ref.gate_faithful(order[:i + 1]) for i in range(len(order)))
rec = {'knots': len(ST), 'names': sorted({v for t in ST for v in t}), 'solutions': int(len(sol)),
       'projection_S': ref.projection(sol, S), 'even_class': ref.projection(sol, S) == sorted(ref.CLASSES['even']),
       'parts_of_S_full': all(len(ref.projection(sol, p)) == 8 for p in combinations(S, 3)),
       'knots_inside_S': [t for t in ST if set(t) <= set(S)],
       'brute_faithful': ok, 'gate_faithful': ref.gate_faithful(ST), 'bitmask_reader_faithful': f(tuple(sorted(ST))),
       'pairs_of_S_by_outside_name': {str(h): v for h, v in sorted(held.items())},
       'even_rule_holds': all(len(v) <= 1 for v in held.values()),
       'grown_order': order, 'grown_order_rechecked_by_gate': order_gate}
print(json.dumps(rec))
(Path(__file__).resolve().parent / 'out' / 'even12.json').write_text(json.dumps(rec, indent=1) + '\n')
