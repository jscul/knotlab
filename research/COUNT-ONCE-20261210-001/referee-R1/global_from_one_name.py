"""Referee's own count-once chain (adds and removals over all knot counts, resting law even on the stages it reaches)
from a one-name start: does it leave the one-name stages? Usage: python global_from_one_name.py N STEPS SEED"""
from collections import Counter
from itertools import combinations
import random, sys, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import rgate
from muca import tau3
n, steps, seed = map(int, sys.argv[1:4])
rng = random.Random(seed)
T = list(combinations(range(n), 3)); N = len(T)
while True:
    E = [e for e in combinations(range(1, n), 2) if rng.random() < 0.5]
    if {v for e in E for v in e} == set(range(1, n)): break
K = [(0, a, b) for a, b in E]
assert rgate.faithful(K, n)
have = set(K); deg = Counter(v for k in K for v in k)
reads = []
for i in range(steps):
    m = len(K)
    if rng.random() < 0.5:
        t = T[rng.randrange(N)]
        if t not in have and rgate.faithful(K + [t], n):
            K = K + [t]; have.add(t)
            for v in t: deg[v] += 1
    else:
        j = rng.randrange(m); k = K[j]
        if all(deg[v] > 1 for v in k) and rng.random() < m / N:
            K2 = K[:j] + K[j + 1:]
            if rgate.faithful(K2, n):
                K = K2; have.discard(k)
                for v in k: deg[v] -= 1
    if i % 1000 == 0:
        reads.append((i, len(K), tau3(K, n)))
first_out = next((r for r in reads if r[2] != 1), None)
half = [r for r in reads if r[0] >= steps // 2]
res = {'n': n, 'steps': steps, 'seed': seed, 'start_m': len(E), 'first_read_not_one_name': first_out,
       'second_half_tau': dict(Counter(r[2] for r in half)), 'second_half_mean_m': sum(r[1] for r in half) / len(half)}
print(json.dumps(res))
json.dump(res, open(__file__.rsplit('/', 1)[0] + f'/runs/global_one_name_{n}_{seed}.json', 'w'))
