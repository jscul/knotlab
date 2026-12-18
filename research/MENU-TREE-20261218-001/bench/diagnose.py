"""Diagnose the first states where the closed forms fail: which local tables force which incidence bits, and where the
forcing reaches a contradiction."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from menu_tree import block_data, rule_rows, local_nonempty

d = json.load(open(sys.argv[1]))
for m in d['mismatches']['forced'][:3]:
    living, links = m['living'], [(a, b, None) for a, b in m['links']]
    R = len(living)
    bl, inc = block_data(R, links)
    print('state after the payment', m['history'][-1], '| law legal:', m['law'], '| local solver:', local_nonempty(living, links))
    for v in range(R):
        ks = [k for k, (u, b, mm) in enumerate(inc) if u == v]
        mask = tuple(inc[k][2] % 2 for k in ks)
        rows = rule_rows(living[v], mask)
        full = 2 ** len(ks)
        if len(rows) < full:
            forced = [ (inc[k][1], vals.pop()) for k, vals in ((k, {r[i] for r in rows}) for i, k in enumerate(ks)) if len(vals) == 1]
            print('  knot', v, 'living', living[v], 'blocks', [(inc[k][1], inc[k][2]) for k in ks], 'rows', sorted(rows), 'forced', forced)
    for bi, B in enumerate(bl):
        print('  block', bi, 'knots', B['rules'], 'target parity', (len(B['rules']) - 1) % 2)
    print()
