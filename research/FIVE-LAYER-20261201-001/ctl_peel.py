"""ctl_peel.py: the chronology condition C2 (dfs5.peel) must hold on every stage the engine grows under the registered
meeting rule (any sub-collection too); stages grown from random census starts with random takes, both fresh counts."""
import sys, json, random
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'experiments/PARTS-MEET-AGAIN-20261124-001A/PARTS-MEET-AGAIN-20261124-001A-E001_meet_again'))
sys.path.insert(0, str(ROOT / 'research/FORBID-EDITS-20261126-001'))
import pm, forbid as F, dfs5
CEN = F.census(); rng = random.Random(20261203); out = {'stages': 0, 'pass': 0, 'laws': 0, 'takes': 0, 'subsets': 0, 'subsets pass': 0}
for k in range(300):
    form = ('FLOOR0', 'FLOOR1')[k % 2]
    law = pm.Law(ration=form, treatment='CANCEL-OFFSHOOT', take='MET', choice='OLDEST')
    S = pm.from_stars(F.supports_of(CEN[rng.randrange(len(CEN))]))
    for t in range(rng.choice([3, 4, 5, 6, 8])):
        try:
            r = pm.round_step(S, law, {'chooser': lambda key, c: c[rng.randrange(len(c))]})
        except pm.GuardStop:
            break
        if r['stopped'] or not r['births']: break
    L = [tuple(S.places[u]) for u in S.knots()]
    if len(L) > 400: continue
    out['stages'] += 1; out['laws'] += len(L)
    out['takes'] += sum(1 for u in S.knots() for x in S.places[u] if S.holders[x].index(u) >= 2)
    out['pass'] += dfs5.peel(L)
    for _ in range(5):
        sub = rng.sample(L, max(1, len(L) // 2)); out['subsets'] += 1; out['subsets pass'] += dfs5.peel(sub)
print(out); json.dump(out, open(HERE / 'out/ctl_peel.json', 'w'), indent=1)
