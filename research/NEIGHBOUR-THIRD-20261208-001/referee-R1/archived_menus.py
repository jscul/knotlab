"""Black-box use of the authors' archived source loader (same_payer_replay.sources, run only to read the archived
47-original tape), then the referee's own menu computation for each archived old birth under the 'either' rule.
Run from the repository root: .venv/bin/python -B research/NEIGHBOUR-THIRD-20261208-001/referee-R1/archived_menus.py
"""
import sys, json, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'))
import same_payer_replay as old   # black box: data loader only
src = old.sources()[47]
lower = [tuple(sorted(k)) for k in src.base]
knots = list(lower)
res = []
for i, (pair, third, fresh) in enumerate(src.tape, 1):
    a, b = pair
    def nb(x):
        return {v for k in knots if x in k for v in k} - {x}
    menu = (nb(a) | nb(b)) - {a, b}
    t = tuple(sorted((a, b, third)))
    res.append({'birth': i, 'payer': [a, b], 'third': third, 'fresh': bool(fresh), 'knot': list(t),
                'either_menu': sorted(menu) if not fresh else None,
                'neighbour_legal': (third in menu) if not fresh else None})
    knots.append(t)
for r in res:
    print(r)
json.dump(res, open(os.path.join(os.path.dirname(__file__), 'archived_menus.json'), 'w'), indent=1)
