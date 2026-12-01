"""ctl_pattern.py: the paired-birth pattern (ONE-BLOCK referee, pattern.md) and whole newest-choice stages that carry it
must be found: the heaviest-take grown stages on record."""
import sys, json
import stages, roles
sys.path.insert(0, str(stages.ROOT / 'experiments/PARTS-MEET-AGAIN-20261124-001A/PARTS-MEET-AGAIN-20261124-001A-E001_meet_again'))
sys.path.insert(0, str(stages.ROOT / 'research/FORBID-EDITS-20261126-001'))
import pm, forbid as F
CEN = F.census(); out = []
def pattern(levels):
    a, b, c = 0, 1, 2; u = {}; v = {}; nxt = [3]
    def new():
        nxt[0] += 1; return nxt[0] - 1
    for t in range(levels + 1): u[t], v[t] = new(), new()
    L = [(a, b, c), (b, u[0], v[0]), (a, u[0], u[1]), (a, v[0], v[1])]
    for t in range(2, levels + 1): L += [(u[t-1], v[t-2], u[t]), (v[t-1], u[t-2], v[t])]
    return L
for lev in (4, 8, 12):
    for form in ('FLOOR0', 'FLOOR1'):
        res = roles.solve(pattern(lev), 'out', form, rounds=40)
        out.append({'case': 'pattern level %d' % lev, 'form': form, 'result': res['result'], 'min_outside_roles': res.get('min_outside_roles')})
        print(out[-1], flush=True)
for start in (1598, 1565, 1248):
    S = pm.from_stars(F.supports_of(CEN[start]))
    law = pm.Law(ration='FLOOR0', treatment='CANCEL-OFFSHOOT', take='MET', choice='NEWEST')
    for t in range(8):
        pm.round_step(S, law, {})
    L = [tuple(sorted(S.places[u])) for u in S.knots()]
    takes = sum(1 for u in S.knots() for x in S.places[u] if S.holders[x].index(u) >= 2)
    res = roles.solve(L, 'whole', 'FLOOR0', rounds=40, minimize=False)
    out.append({'case': 'newest choice, census %d, round 8' % start, 'laws': len(L), 'takes': takes, 'mode': 'whole', 'result': res['result'], 'seconds': res['seconds']})
    print(out[-1], flush=True)
json.dump(out, open('out/controls_pattern.json', 'w'), indent=1)
