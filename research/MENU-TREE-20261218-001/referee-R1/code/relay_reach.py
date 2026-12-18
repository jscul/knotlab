"""Are the relay networks reachable by the law (every prefix satisfiable = every payment legal, by claim 1)?
Also: is there an unsatisfiable network, one payment after a reachable one, whose contradiction needs a relay?"""
import sys, json, random
sys.path.insert(0, '.')
from reflib import *
seed = int(sys.argv[1]); N = int(sys.argv[2])
rng = random.Random(seed)
def sat_of(kp):
    lv, lk = knot_net(kp); T = Tree(lv, lk); return exact_count(T) > 0, T
found = dict(relay_nets=0, reachable_relay_nets=0, deep_unsat_after_reachable=0, unsat_after_reachable=0)
ex = []
for t in range(N):
    K = rng.randint(3, 30); kp = []; living = [8]; expo = rng.choice([1.0, 2.0, 3.0])
    reachable = True
    for k in range(1, K + 1):
        ok = False
        for tries in range(20):
            alive = [v for v in range(k) if living[v] > 0]
            a = rng.choices(alive, [1.0 / living[v] ** expo for v in alive])[0]
            alive2 = [v for v in alive if living[v] - (v == a) > 0]
            if not alive2: continue
            b = a if (living[a] >= 2 and rng.random() < 0.3) else rng.choices(alive2, [1.0 / living[v] ** expo for v in alive2])[0]
            s, T = sat_of(kp + [(a, b)])
            if all(ktable(T.living[v], T.mask[v]) for v in range(T.R)):
                if reachable and not s:
                    found['unsat_after_reachable'] += 1
                    c, dom, info = gac(T); okr, rnd = rounds_to_decide(T)
                    if rnd > 2 or info['knot_relays'] > 0:
                        found['deep_unsat_after_reachable'] += 1
                        if len(ex) < 5: ex.append(dict(kp=kp + [(a, b)], rounds=rnd, relays=info['knot_relays']))
                reachable = reachable and s
                kp.append((a, b)); living = T.living; ok = True; break
        if not ok: break
    s, T = sat_of(kp)
    c, dom, info = gac(T)
    if info['knot_relays'] > 0:
        found['relay_nets'] += 1
        found['reachable_relay_nets'] += reachable
print(json.dumps(dict(found=found, examples=ex)))
