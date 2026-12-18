"""Search for a payment, one step after a reachable state (every earlier payment satisfiable), whose system is
unsatisfiable with no empty table and whose contradiction needs more than one block step (Jacobi rounds > 2) or a knot
relay.  Every candidate pair of every visited state is evaluated (exact count vs GAC vs study's propagation_rule).
Draws: spend-biased among satisfiable candidates.  The law is not called (claim 1 is checked elsewhere)."""
import sys, json, random, time
sys.path.insert(0, '.')
sys.path.insert(0, '../../bench')
from reflib import *
from menu_tree import propagation_rule

seed = int(sys.argv[1]); RUNS = int(sys.argv[2]); KMAX = int(sys.argv[3]); SAME = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
rng = random.Random(seed)
tally = dict(states=0, instances=0, sat=0, unsat_empty=0, unsat_prop=0, deep=0, relay_unsat=0, gac_eq=0, study_eq=0,
             one_step_rule_eq=0, relay_states=0)
rounds_hist = {}
ex = []; mism = []
t0 = time.time()


def initial_forced(T):
    """Incidences forced by the knot table alone (full domains)."""
    f = {}
    for v in range(T.R):
        rows = list(ktable(T.living[v], T.mask[v]).keys())
        for p, i in enumerate(T.kinc[v]):
            vals = {r[p] for r in rows}
            if len(vals) == 1:
                f[i] = vals.pop()
    return f


def one_step_rule(T):
    if any(not ktable(T.living[v], T.mask[v]) for v in range(T.R)):
        return False
    f = initial_forced(T)
    for b in range(len(T.blocks)):
        if all(i in f for i in T.binc[b]) and sum(f[i] for i in T.binc[b]) % 2 != T.target[b]:
            return False
    return True


for run in range(RUNS):
    kp = []; expo = rng.choice([0.0, 1.0, 2.0, 3.0]); K = rng.randint(5, KMAX)
    for k in range(1, K + 1):
        living, links = knot_net(kp)
        alive = [v for v in range(k) if living[v] > 0]
        cand = [(a, b) for i, a in enumerate(alive) for b in alive[i:] if a != b or living[a] >= 2]
        tally['states'] += 1
        sats = []
        for (a, b) in cand:
            lv, lk = knot_net(kp + [(a, b)])
            T = Tree(lv, lk)
            ec = exact_count(T); sat = ec > 0
            cons, dom, info = gac(T)
            sp = propagation_rule(lv, [(u, w, None) for u, w in lk])
            osr = one_step_rule(T)
            tally['instances'] += 1; tally['sat'] += sat
            tally['gac_eq'] += cons == sat; tally['study_eq'] += sp == sat; tally['one_step_rule_eq'] += osr == sat
            if not sat:
                if info['empty_table']:
                    tally['unsat_empty'] += 1
                else:
                    tally['unsat_prop'] += 1
                    okr, rnd = rounds_to_decide(T)
                    rounds_hist[rnd] = rounds_hist.get(rnd, 0) + 1
                    if rnd > 2 or info['knot_relays'] > 0:
                        tally['deep'] += 1; tally['relay_unsat'] += info['knot_relays'] > 0
                        if len(ex) < 5:
                            ex.append(dict(kp=kp + [(a, b)], rounds=rnd, relays=info['knot_relays']))
            else:
                sats.append(((a, b), info['knot_relays']))
            if (cons != sat or sp != sat or osr != sat) and len(mism) < 10:
                mism.append(dict(kp=kp + [(a, b)], sat=sat, gac=cons, sp=sp, one_step=osr))
        if not sats:
            break
        if any(r for _, r in sats):
            tally['relay_states'] += 1
        lv0 = knot_net(kp)[0]
        w = [(SAME if a == b else 1.0) / ((lv0[a] + lv0[b]) ** expo) for (a, b), _ in sats]
        kp.append(rng.choices([p for p, _ in sats], w)[0])
tally['seconds'] = round(time.time() - t0, 1)
print(json.dumps(dict(seed=seed, tally=tally, rounds=dict(sorted(rounds_hist.items())), examples=ex, mismatches=mism)))
