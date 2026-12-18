"""Search networks of the law's shape (no legality) for GAC knot relays: a knot table that fixes a bit only after
receiving a fixed bit.  Every network found is also a test of GAC vs exact and of the study's propagation_rule."""
import sys, json, random, time
sys.path.insert(0, '.')
sys.path.insert(0, '../../bench')
from reflib import *
from menu_tree import propagation_rule

seed = int(sys.argv[1]); N = int(sys.argv[2])
rng = random.Random(seed)
tally = dict(nets=0, no_empty=0, relay_nets=0, relay_sat=0, relay_unsat=0, gac_eq=0, built_eq=0, study_prop_eq=0,
             unsat_prop=0, unsat_prop_relay=0)
rounds_hist = {}
ex = []
mism = []
t0 = time.time()
for t in range(N):
    K = rng.randint(3, 30)
    kp = []; living = [8]
    expo = rng.choice([1.0, 2.0, 3.0])
    for k in range(1, K + 1):
        ok = False
        for tries in range(20):
            alive = [v for v in range(k) if living[v] > 0]
            a = rng.choices(alive, [1.0 / living[v] ** expo for v in alive])[0]
            alive2 = [v for v in alive if living[v] - (v == a) > 0]
            if not alive2:
                continue
            b = a if (living[a] >= 2 and rng.random() < 0.3) else rng.choices(alive2, [1.0 / living[v] ** expo for v in alive2])[0]
            lv, lk = knot_net(kp + [(a, b)])
            T = Tree(lv, lk)
            if all(ktable(T.living[v], T.mask[v]) for v in range(T.R)):
                kp.append((a, b)); living = lv; ok = True
                break
        if not ok:
            break
    lv, lk = knot_net(kp)
    T = Tree(lv, lk)
    tally['nets'] += 1
    ec = exact_count(T); sat = ec > 0
    cons, dom, info = gac(T)
    bl = (build_solution(T, dom) is not None) if cons else False
    sp = propagation_rule(lv, [(u, w, None) for u, w in lk])
    tally['gac_eq'] += cons == sat; tally['built_eq'] += bl == sat; tally['study_prop_eq'] += sp == sat
    if not info['empty_table']:
        tally['no_empty'] += 1
    if not sat and not info['empty_table']:
        tally['unsat_prop'] += 1; tally['unsat_prop_relay'] += info['knot_relays'] > 0
        okr, rnd = rounds_to_decide(T); rounds_hist[rnd] = rounds_hist.get(rnd, 0) + 1
    if info['knot_relays'] > 0:
        tally['relay_nets'] += 1
        tally['relay_sat'] += sat; tally['relay_unsat'] += (not sat)
        if len(ex) < 5:
            ex.append(dict(kp=kp, sat=sat, relays=info['knot_relays']))
    if (cons != sat or bl != sat or sp != sat) and len(mism) < 10:
        mism.append(dict(kp=kp, sat=sat, gac=cons, built=bl, sp=sp))
tally['seconds'] = round(time.time() - t0, 1)
print(json.dumps(dict(seed=seed, tally=tally, rounds=dict(sorted(rounds_hist.items())), examples=ex, mismatches=mism)))
