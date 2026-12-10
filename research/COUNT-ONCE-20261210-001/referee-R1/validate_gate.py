"""Validate the referee's gate: exhaustive count at 6 names (all 2^20 sets of triples) against the census (7,453 faithful
using every name; 7,438 single-write); and agreement with the archived gate (growth.ModelBank.check) on random stages."""
from itertools import combinations
from collections import Counter
import random, sys, time, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import rgate
n = 6
T = list(combinations(range(n), 3))
tot = sw = 0
t0 = time.time()
for mask in range(1, 1 << len(T)):
    K = [T[i] for i in range(len(T)) if mask >> i & 1]
    if len({v for k in K for v in k}) < n:
        continue
    if not rgate.faithful(K, n):
        continue
    tot += 1
    cur = list(K)
    while cur:
        imp = rgate.implied(cur, n)
        if all(imp):
            break
        cur = [k for k, x in zip(cur, imp) if x]
    sw += not cur
print('6 names exhaustive: faithful using every name', tot, 'single-write', sw, round(time.time() - t0, 1), 's')
res = {'exhaustive_6': {'faithful': tot, 'single_write': sw}}
# agreement with the archived gate on random stages (random sets and sets grown by random valid adds)
ROOT = __file__.rsplit('/research/', 1)[0]
sys.path.insert(0, ROOT + '/experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births')
import growth
rng = random.Random(5)
agree = Counter()
for n in (9, 12, 15):
    T = list(combinations(range(n), 3))
    for trial in range(150):
        # grow a random faithful stage by random adds, then test a random extra triple and a random set
        K = []
        target = rng.randint(n // 2, n * n // 6)
        for _ in range(4000):
            if len(K) >= target: break
            t = rng.choice(T)
            if t in K: continue
            if rgate.faithful(K + [t], n): K.append(t)
        for cand in (K + [rng.choice([t for t in T if t not in K])], rng.sample(T, len(K))):
            cand = sorted(cand)
            mine = rgate.faithful(cand, n)
            theirs = growth.ModelBank(trial).check([list(k) for k in cand], n, Counter())[0]
            agree[(n, mine, theirs)] += 1
print({str(k): v for k, v in sorted(agree.items())})
res['agreement_with_archived_gate'] = {str(k): v for k, v in sorted(agree.items())}
json.dump(res, open(__file__.rsplit('/', 1)[0] + '/validate_gate.json', 'w'), indent=1)
