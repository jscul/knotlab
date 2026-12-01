"""ctl_sub.py: any sub-collection of a grown stage's laws must be found in 'out' mode (the rest act as outside laws)."""
import sys, json, random
import stages, roles
sys.path.insert(0, str(stages.ROOT / 'experiments/PARTS-MEET-AGAIN-20261124-001A/PARTS-MEET-AGAIN-20261124-001A-E001_meet_again'))
sys.path.insert(0, str(stages.ROOT / 'research/FORBID-EDITS-20261126-001'))
import pm, forbid as F
CEN = F.census()
def grow(form, start, rounds, seed):
    law = pm.Law(ration=form, treatment='CANCEL-OFFSHOOT', take='MET', choice='OLDEST')
    rng = random.Random(seed); S = pm.from_stars(F.supports_of(CEN[start]))
    for t in range(rounds):
        r = pm.round_step(S, law, {'chooser': lambda key, c: c[rng.randrange(len(c))]})
        if r['stopped'] or not r['births']: break
    return S
rng = random.Random(7); out = []
for k in range(60):
    form = ('FLOOR0', 'FLOOR1')[k % 2]
    S = grow(form, rng.randrange(len(CEN)), rng.choice([4, 5, 6]), k)
    L = [tuple(sorted(S.places[u])) for u in S.knots()]
    if len(L) < 8 or len(L) > 70: continue
    for size in (4, 8, 16):
        if size >= len(L): continue
        sub = rng.sample(L, size)
        res = roles.solve(sub, 'out', form, rounds=40, minimize=False)
        out.append({'form': form, 'laws': len(L), 'subset': size, 'result': res['result']})
bad = [r for r in out if r['result'] != 'sat']
print(len(out), 'subsets;', len(bad), 'not found', bad[:5])
json.dump(out, open('out/controls_subsets.json', 'w'), indent=1)
