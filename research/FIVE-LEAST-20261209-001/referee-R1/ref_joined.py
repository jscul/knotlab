"""The stages the authors report as joined by shared pairs but with no pair-rule order: my order search (brute-force
gate) on each, and a check that every one is truly joined. Also: their 13-knot stages in the eq_opp and neq 11-name cells,
by orbit, for comparison with my own enumeration of all stages with at most 13 knots.
Usage: ref_joined.py OUT.json"""
import json, sys
from pathlib import Path
from ref_common import pair_rule_order, faithful
from ref_orbits import forms
from ref_stages import Canon
HERE = Path(__file__).resolve().parent
out = {'joined_unordered': [], 'thirteen_knot_orbits': {}}
for cell in ('eq_same_11', 'eq_opp_11', 'neq_11'):
    for p in sorted((HERE.parent / 'out/checks').glob(f'{cell}_p*.json')):
        for r in json.loads(p.read_text()):
            if r['pair_rule_order'] is None and r['pair_joined']:
                kn = [tuple(k) for k in r['stage_knots']]
                o = pair_rule_order(kn)
                out['joined_unordered'].append({'cell': cell, 'stage': r['stage'], 'knots': len(kn), 'my_order': o,
                                                'whole_faithful': faithful(kn)})
                print(out['joined_unordered'][-1], flush=True)
for cell, cls in (('eq_opp_11', 'eq_opp'), ('neq_11', 'neq')):
    c = json.loads((HERE.parent / f'out/cells/{cell}.jsonl').read_text().splitlines()[0])
    st = [s['knots'] for s in c['stages'] if len(s['knots']) <= 13]
    can = Canon(cls, 11)
    F = set(forms(can, st))
    mine_file = HERE / f'out/mine_{cell}_k13.json'
    mine = set(forms(can, [r['stage'] for r in json.loads(mine_file.read_text())])) if mine_file.exists() else None
    out['thirteen_knot_orbits'][cell] = {'their_stages': len(st), 'their_orbits': len(F),
                                         'my_orbits': len(mine) if mine is not None else None,
                                         'equal': (F == mine) if mine is not None else None}
    print(cell, out['thirteen_knot_orbits'][cell], flush=True)
Path(sys.argv[1]).write_text(json.dumps(out, indent=1, default=list) + '\n')
