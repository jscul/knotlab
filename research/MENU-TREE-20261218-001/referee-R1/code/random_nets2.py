"""Like random_nets.py, but each step keeps every knot table nonempty (tries up to 40 random spending pairs), so that
unsatisfiable systems are decided by propagation, not by an empty table.  The law plays no part."""
import sys, json, random, time
sys.path.insert(0, '.')
sys.path.insert(0, '../../bench')
from reflib import *
from menu_tree import propagation_rule

seed = int(sys.argv[1]); N = int(sys.argv[2]); KMAX = int(sys.argv[3]) if len(sys.argv) > 3 else 40
rng = random.Random(seed)
tally = dict(nets=0, sat=0, gac_eq=0, built_eq=0, study_prop_eq=0, brute_checked=0, brute_eq=0,
             unsat_empty=0, unsat_prop=0, unsat_knot_relay=0, sat_with_forced=0)
rounds_hist = {}
mism = []
t0 = time.time()


def no_empty(T):
    return all(ktable(T.living[v], T.mask[v]) for v in range(T.R))


for t in range(N):
    K = rng.randint(3, KMAX)
    kp = []; living = [8]
    for k in range(1, K + 1):
        done = False
        for tries in range(40):
            alive = [v for v in range(k) if living[v] > 0]
            w = [1.0 / (living[v] ** 1.5) for v in alive]
            a = rng.choices(alive, w)[0]
            alive2 = [v for v in alive if living[v] - (v == a) > 0]
            if not alive2:
                continue
            b = rng.choices(alive2, [1.0 / (living[v] ** 1.5) for v in alive2])[0]
            lv, links = knot_net(kp + [(a, b)])
            T = Tree(lv, links)
            if no_empty(T):
                kp.append((a, b)); living = lv; done = True
                break
        if not done:
            break
    lv, links = knot_net(kp)
    T = Tree(lv, links)
    ec = exact_count(T)
    cons, dom, info = gac(T)
    bl = (build_solution(T, dom) is not None) if cons else False
    sp = propagation_rule(lv, [(a, b, None) for a, b in links])
    sat = ec > 0
    tally['nets'] += 1; tally['sat'] += sat
    tally['gac_eq'] += (cons == sat); tally['built_eq'] += (bl == sat); tally['study_prop_eq'] += (sp == sat)
    if len(T.inc) <= 16:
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
    if (cons != sat or bl != sat or sp != sat) and len(mism) < 10:
        mism.append(dict(kp=kp, sat=sat, gac=cons, built=bl, sp=sp))
tally['seconds'] = round(time.time() - t0, 1)
print(json.dumps(dict(seed=seed, tally=tally, rounds_to_contradiction=dict(sorted(rounds_hist.items())), mismatches=mism)))
