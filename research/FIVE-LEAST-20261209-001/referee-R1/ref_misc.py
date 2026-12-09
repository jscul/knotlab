"""Small referee checks: (1) my reader on the 32 eq_same 10-name stages; (2) classes by pinned parity from the authors'
native.json (data only); (3) orbits of the 19 eq_opp fewest-knot ordered stages, with attachability on every held pair.
Usage: ref_misc.py OUT.json"""
import json, random, sys
from collections import Counter
from pathlib import Path
from ref_common import solutions
from ref_sample import kind_sets
from ref_orbits import forms
from ref_stages import Canon
HERE = Path(__file__).resolve().parent
out = {}
c = json.loads((HERE.parent / 'out/cells/eq_same_10.jsonl').read_text().splitlines()[0])
per = []; cls = Counter()
for s in c['stages']:
    f, other = kind_sets(solutions(10, [tuple(k) for k in s['knots']]), random.Random(1))
    per.append(len(f)); cls.update(x['classes'][0][0] for x in f)
out['reader_on_eq_same_10'] = {'sets_per_stage': per, 'classes': dict(cls)}
nat = json.loads((HERE.parent / 'out/native.json').read_text())
keys = {(r['history'], tuple(r['pin'][:2]), r['pin'][2], r['classes'][0][0]) for r in nat}
out['by_pinned_parity'] = dict(Counter(('A' if k[0].startswith('A') else 'walk', k[3]) for k in keys).items())
out['by_pinned_parity'] = {f'{a} {b}': v for (a, b), v in out['by_pinned_parity'].items()}
att = json.loads((HERE / 'out/attach_eq_opp_11.json').read_text())
rows = {}
for p in sorted((HERE.parent / 'out/checks').glob('eq_opp_11_p*.json')):
    for r in json.loads(p.read_text()):
        rows[r['stage']] = r
can = Canon('eq_opp', 11)
F = forms(can, [rows[a['stage']]['stage_knots'] for a in att])
orb = {}
for a, f in zip(att, F):
    orb.setdefault(f, set()).add(a['attachable_all_pairs'] == a['held_pairs'])
out['eq_opp_fewest_ordered_orbits'] = {'orbits': len(orb), 'attachable_on_every_held_pair': sum(1 for v in orb.values() if v == {True}),
                                       'mixed': sum(1 for v in orb.values() if len(v) > 1)}
print(json.dumps(out, indent=1))
Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')
