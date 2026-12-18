"""Histories grown to maximise forcing: at each step evaluate up to M random knot pairs (every one is a test instance:
exact count > 0 vs my GAC vs the constructive build vs the study's propagation_rule), then pay the satisfiable one with the
most forced bits at the GAC fixpoint (ties random).  Satisfiable = law-legal by claim 1, so the chosen history is a law
history; law_confirm.py replays it in the law.  Usage: forcing_runs.py SEED STEPS M"""
import sys, json, random, time
sys.path.insert(0, '.')
sys.path.insert(0, '../../bench')
from reflib import *
from menu_tree import propagation_rule

seed = int(sys.argv[1]); STEPS = int(sys.argv[2]); M = int(sys.argv[3])
rng = random.Random(seed)
tally = dict(instances=0, sat=0, gac_eq=0, built_eq=0, study_prop_eq=0, adv3_eq=0, unsat_empty=0, unsat_prop=0,
             unsat_knot_relay=0, adv3_miss=0, forced_max=0, sat_knot_relay=0, sat_rounds_max=0)
OBJ = sys.argv[4] if len(sys.argv) > 4 else 'forced'
rounds_hist = {}
mism = []
examples = []
t0 = time.time()
kp = []
for k in range(1, STEPS + 1):
    living, links = knot_net(kp)
    alive = [v for v in range(k) if living[v] > 0]
    cand = [(a, b) for i, a in enumerate(alive) for b in alive[i:] if a != b or living[a] >= 2]
    if len(cand) > M:
        cand = rng.sample(cand, M)
    best = None
    for (a, b) in cand:
        lv, lk = knot_net(kp + [(a, b)])
        T = Tree(lv, lk)
        ec = exact_count(T)
        cons, dom, info = gac(T)
        bl = (build_solution(T, dom) is not None) if cons else False
        sp = propagation_rule(lv, [(u, w, None) for u, w in lk])
        r3, r4 = advisor_rules(T)
        sat = ec > 0
        tally['instances'] += 1; tally['sat'] += sat
        tally['gac_eq'] += (cons == sat); tally['built_eq'] += (bl == sat); tally['study_prop_eq'] += (sp == sat)
        tally['adv3_eq'] += (r3 == sat)
        if not sat:
            if info['empty_table']:
                tally['unsat_empty'] += 1
            else:
                tally['unsat_prop'] += 1
                kr = info['knot_relays'] > 0
                tally['unsat_knot_relay'] += kr
                ok, rnd = rounds_to_decide(T)
                rounds_hist[rnd] = rounds_hist.get(rnd, 0) + 1
                tally['adv3_miss'] += r3
                if (kr or rnd >= 3) and len(examples) < 6:
                    examples.append(dict(kp=kp + [(a, b)], rounds=rnd, knot_relays=info['knot_relays']))
        if (cons != sat or bl != sat or sp != sat) and len(mism) < 10:
            mism.append(dict(kp=kp + [(a, b)], sat=sat, gac=cons, built=bl, sp=sp))
        if sat:
            nf = sum(1 for d in dom if len(d) == 1)
            tally['sat_knot_relay'] += info['knot_relays'] > 0
            okr, rr = rounds_to_decide(T)
            tally['sat_rounds_max'] = max(tally['sat_rounds_max'], rr)
            key = ((info['knot_relays'], rr, nf) if OBJ == 'relay' else (nf,), rng.random())
            if best is None or key > best[0]:
                best = (key, (a, b))
    if best is None:
        tally['stopped_at'] = k
        break
    tally['forced_max'] = max(tally['forced_max'], best[0][0][-1])
    kp.append(best[1])
tally['seconds'] = round(time.time() - t0, 1)
print(json.dumps(dict(seed=seed, tally=tally, rounds_to_contradiction=dict(sorted(rounds_hist.items())), mismatches=mism,
                      examples=examples, history=kp)))
