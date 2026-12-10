"""Post hoc (after the run): the global sampler from a two-name start (name 0 knotted with pairs inside one half of the rest, name 1 with pairs inside the other). Does the chain stay among two-name stages? Usage: python twoname_post_hoc.py N STEPS SEED"""
import sys, random, time
from collections import Counter
from itertools import combinations
sys.path.insert(0, __import__('os').path.dirname(__file__))
import sampler as S
n = int(sys.argv[1]); steps = int(sys.argv[2]); seed = int(sys.argv[3])
rng = random.Random(seed)
# two-name start: y=0 knotted with pairs inside P, z=1 with pairs inside Q (P, Q split the rest), each graph without isolated names
rest = list(range(2, n)); rng.shuffle(rest); P, Q = rest[:len(rest)//2], rest[len(rest)//2:]
def g(names, hub):
    while True:
        e = [x for x in combinations(sorted(names), 2) if rng.random() < 0.5]
        if {v for x in e for v in x} == set(names):
            return [tuple(sorted((hub,) + x)) for x in e]
K = g(P, 0) + g(Q, 1)
ch = S.CountOnce(K, n, seed)
taus = Counter(); ms = []
for i in range(steps):
    ch.step()
    if i >= steps // 2 and i % 200 == 0:
        sh = S.shape(ch.K, n); taus[sh['tau']] += 1; ms.append(sh['knots'])
print(n, 'start m', len(K), 'second half tau', dict(taus), 'mean m', round(sum(ms)/len(ms),1), dict(ch.tally))
