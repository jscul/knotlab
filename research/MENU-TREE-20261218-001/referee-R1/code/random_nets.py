"""The proof's step 'GAC decides the local-table system' on networks of the law's shape that the law need not reach:
knot sequences chosen without legality (each knot 8 places; payer knots chosen by a biased draw that spends names).
Compares: exact sum-product count > 0, my GAC, the constructive build, the study's propagation_rule, brute force (small)."""
import sys, json, random, time
sys.path.insert(0, '.')
sys.path.insert(0, '../../bench')
from reflib import *
from menu_tree import propagation_rule, local_nonempty

seed = int(sys.argv[1]); N = int(sys.argv[2])
rng = random.Random(seed)
tally = dict(nets=0, sat=0, gac_eq=0, built_eq=0, study_prop_eq=0, study_local_eq=0, brute_checked=0, brute_eq=0,
             unsat_empty=0, unsat_prop=0, unsat_knot_relay=0, sat_with_forced=0)
rounds_hist = {}
mism = []
t0 = time.time()
for t in range(N):
    K = rng.randint(2, 40)
    living = [8]; kp = []
    style = rng.choice(['recent', 'spend', 'uniform', 'pairs'])
    for k in range(1, K + 1):
        alive = [v for v in range(k) if living[v] > 0]
        if not alive:
            break
        if style == 'recent':
            w = [2.0 ** (v - k) * 8 for v in alive]
        elif style == 'spend':
            w = [1.0 / (living[v] ** 2) for v in alive]
        else:
            w = [1.0] * len(alive)
        a = rng.choices(alive, w)[0]
        living[a] -= 1
        if style == 'pairs' and living[a] > 0 and rng.random() < 0.5:
            b = a
        else:
            alive = [v for v in range(k) if living[v] > 0]
            if not alive:
                living[a] += 1; break
            w2 = [1.0 / (living[v] ** 2) if style == 'spend' else 1.0 for v in alive]
            b = rng.choices(alive, w2)[0]
        living[b] -= 1
        living.append(6); kp.append((a, b))
    if not kp:
        continue
    lv, links = knot_net(kp)
    T = Tree(lv, links)
    ec = exact_count(T)
    cons, dom, info = gac(T)
    bl = (build_solution(T, dom) is not None) if cons else False
    lk = [(a, b, None) for a, b in links]
    sp = propagation_rule(lv, lk); sl = local_nonempty(lv, lk)
    sat = ec > 0
    tally['nets'] += 1; tally['sat'] += sat
    tally['gac_eq'] += (cons == sat); tally['built_eq'] += (bl == sat)
    tally['study_prop_eq'] += (sp == sat); tally['study_local_eq'] += (sl == sat)
    if len(T.inc) <= 14:
        tally['brute_checked'] += 1; tally['brute_eq'] += (brute_count(T) == ec)
    if not sat:
        if info['empty_table']:
            tally['unsat_empty'] += 1
        else:
            tally['unsat_prop'] += 1
            tally['unsat_knot_relay'] += (info['knot_relays'] > 0)
            ok, rnd = rounds_to_decide(T)
            rounds_hist[rnd] = rounds_hist.get(rnd, 0) + 1
    else:
        tally['sat_with_forced'] += any(len(d) == 1 for d in dom)
    if (cons != sat or bl != sat or sp != sat or sl != sat) and len(mism) < 10:
        mism.append(dict(kp=kp, sat=sat, gac=cons, built=bl, sp=sp, sl=sl))
tally['seconds'] = round(time.time() - t0, 1)
print(json.dumps(dict(seed=seed, tally=tally, rounds_to_contradiction=rounds_hist, mismatches=mism)))
