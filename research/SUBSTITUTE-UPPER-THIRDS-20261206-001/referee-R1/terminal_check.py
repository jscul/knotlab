"""Claim 1 side check: the premise of the whole-depth argument at the two terminal births.
At each signed complete original recorded in closing/terminal.json, recompute with own SAT the
values every grown name can take on the preclosing stage (the author says: one value for every
grown name except the newest preparation h, which takes both)."""
import json
import nae
from nae import Stage, stage

base47, tape47, base139, tape139 = nae.lowers()
term = nae.read(nae.STUDY / 'closing/terminal.json')
out = {}
for n, base, tape, age in ((47, base47, tape47, 10), (139, base139, tape139, 22)):
    t = [r for r in term if r['n_original'] == n and r['age'] == age][0]['terminal']
    pre = stage(base, tape[:age - 1])
    names = max(max(k) for k in pre) + 1
    rows = []
    for ref in t['signed_reference_checks']:
        U = int(ref['signed_original'], 16)
        ulits = [(v + 1) if (U >> v) & 1 else -(v + 1) for v in range(n)]
        dom = {}
        with Stage(pre) as s:
            assert s.sat(ulits)
            for g in range(n, names):
                dom[str(g)] = [b for b in (0, 1) if s.sat(ulits + [(g + 1) if b else -(g + 1)])]
        rows.append({'signed_original': ref['signed_original'], 'mine': dom,
                     'agrees_with_author': dom == {k: v for k, v in ref['complete_grown_domains'].items()},
                     'two_valued': [g for g, v in dom.items() if len(v) == 2]})
    out[f'{n}/{age}'] = rows
    print(n, age, [(r['agrees_with_author'], r['two_valued']) for r in rows])
(nae.HERE / 'terminal_check.json').write_text(json.dumps(out, indent=1) + '\n')
