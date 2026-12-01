"""ctl_true2.py: stages grown by the engine under SHORT-TAKES with the meeting rule's take; their own roles, rounds and
givers, fixed in roles2.py's model, must satisfy every condition (both modes); and the law='one' model must agree with
LAY-TWO's roles.py on its targets."""
import sys, json, random, z3
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/LAY-TWO-20261201-001'))
sys.path.insert(0, str(ROOT / 'experiments/PARTS-MEET-AGAIN-20261124-001A/PARTS-MEET-AGAIN-20261124-001A-E001_meet_again'))
sys.path.insert(0, str(ROOT / 'research/FORBID-EDITS-20261126-001'))
import pm, forbid as F, roles2, stages
CEN = F.census()
def grow(form, start, rounds, seed):
    law = pm.Law(ration=form, treatment='SHORT-TAKES', take='MET', choice='OLDEST')
    rng = random.Random(seed); S = pm.from_stars(F.supports_of(CEN[start])); recs = []
    for t in range(rounds):
        try:
            r = pm.round_step(S, law, {'chooser': lambda key, c: c[rng.randrange(len(c))]})
        except pm.GuardStop:
            break
        recs.append(r)
        if r['stopped'] or r['residual_stall'] or not r['births']: break
    return S, recs
out = []; rng = random.Random(20261202); ngiven = 0
cases = [(form, rng.randrange(len(CEN)), rng.choice([3, 4, 5]), k) for k in range(60) for form in ('FLOOR0', 'FLOOR1')]
for form, start, rounds, seed in cases:
    S, recs = grow(form, start, rounds, seed)
    ks = S.knots(); idx = {u: i for i, u in enumerate(ks)}
    L = [tuple(sorted(S.places[u])) for u in ks]
    if len(L) > 60 or len(L) < 4: continue
    giv = {}
    for r in recs:
        for b in r['births']:
            for d in b['given_shared']:
                q = [p for p in b['parents'] if p in S.holders[d] and S.holders[d].index(p) < S.holders[d].index(b['id'])]
                assert len(q) == 1, (b, q)
                giv[b['id'], d] = q[0]
    ngiven += len(giv)
    for mode in ('whole', 'out'):
        M = roles2.model(L, mode, form, 'short', census=True)
        s = M['s']
        for u in ks:
            s.add(M['r'][idx[u]] == (S.made[u] if u >= S.n_start else 0))
            for x in S.places[u]:
                s.add(M['role'][idx[u], x] == min(S.holders[x].index(u) + 1, 3))
                for q in S.holders[x]:
                    if q != u and (idx[u], x, idx[q]) in M['g']:
                        s.add(M['g'][idx[u], x, idx[q]] == (giv.get((u, x)) == q))
        for x in M['X']:
            s.add(z3.Not(M['o1'][x]), z3.Not(M['o2'][x]))
        for v in M['gout'].values():
            s.add(z3.Not(v))
        row = {'form': form, 'start': start, 'rounds': len(recs), 'laws': len(L), 'given': len(giv), 'mode': mode, 'true roles satisfy': str(s.check())}
        out.append(row)
        if row['true roles satisfy'] != 'sat': print(row, flush=True)
print(len(out), 'checks;', sum(r['true roles satisfy'] == 'sat' for r in out), 'satisfied;', ngiven, 'given distinctions in the stages')
json.dump(out, open('out/controls_true_roles_short.json', 'w'), indent=1)
