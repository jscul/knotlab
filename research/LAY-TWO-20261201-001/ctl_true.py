"""ctl_true.py: the engine's own roles and rounds, fixed in roles.py's model, must satisfy every constraint."""
import sys, json, random, time, z3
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
out = []
rng = random.Random(20261201)
cases = [(form, rng.randrange(len(CEN)), rng.choice([3, 4, 5, 6]), k) for k in range(40) for form in ('FLOOR0', 'FLOOR1')]
for form, start, rounds, seed in cases:
    S = grow(form, start, rounds, seed)
    ks = S.knots(); idx = {u: i for i, u in enumerate(ks)}
    L = [tuple(sorted(S.places[u])) for u in ks]
    if len(L) > 70 or len(L) < 4: continue
    for mode in ('whole', 'out'):
        s, r, role, o1, o2, nout, nstart, X, H = roles.model(L, mode, form, 40)
        for u in ks:
            s.add(r[idx[u]] == (S.made[u] if u >= S.n_start else 0))
            for x in S.places[u]:
                hs = S.holders[x]; k = hs.index(u)
                s.add(role[idx[u], x] == min(k + 1, 3))
        for x in X:
            s.add(z3.Not(o1[x]), z3.Not(o2[x]))
        takes = sum(1 for u in ks for x in S.places[u] if S.holders[x].index(u) >= 2)
        row = {'form': form, 'start': start, 'rounds': rounds, 'seed': seed, 'laws': len(L), 'takes': takes, 'mode': mode, 'true roles satisfy': str(s.check())}
        print(json.dumps(row), flush=True); out.append(row)
json.dump(out, open('out/controls_true_roles.json', 'w'), indent=1)
print('all satisfied:', all(r['true roles satisfy'] == 'sat' for r in out), len(out))
