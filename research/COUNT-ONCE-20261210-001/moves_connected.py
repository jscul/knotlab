"""Is the set of single-write faithful stages using every name connected under single adds and removes (the
sampler's moves), and is each level of the knot count connected under swaps (the ladder's fixed-count chain)?
Reads the census's dump (all faithful stages using every name, as triple bitmasks); a stage holding a self-implying set
is never next to a single-write one (an add that completes such a set adds an implied knot), so the search from a
single-write stage stays among them.
Usage: python moves_connected.py N STAGES.pkl OUT.json
"""
from collections import Counter, defaultdict, deque
from itertools import combinations
import json
import pickle
import sys

n = int(sys.argv[1])
d = pickle.load(open(sys.argv[2], 'rb'))
S = set(d['stages'])
NT = len(list(combinations(range(n), 3)))
start = min(S, key=lambda x: bin(x).count('1'))
seen = {start}
q = deque([start])
while q:
    x = q.popleft()
    for i in range(NT):
        y = x ^ (1 << i)
        if y in S and y not in seen:
            seen.add(y); q.append(y)
by_m = defaultdict(set)
for x in S:
    by_m[bin(x).count('1')].add(x)
levels = {}
for m, L in sorted(by_m.items()):
    if len(L) > 200000:
        levels[m] = 'not checked (too many)'
        continue
    comp = 0; left = set(L)
    sizes = []
    while left:
        s0 = left.pop(); comp += 1; size = 1
        qq = deque([s0])
        while qq:
            x = qq.popleft()
            ones = [i for i in range(NT) if x >> i & 1]
            zeros = [i for i in range(NT) if not x >> i & 1]
            for i in ones:
                for j in zeros:
                    y = x ^ (1 << i) ^ (1 << j)
                    if y in left:
                        left.discard(y); qq.append(y); size += 1
        sizes.append(size)
    levels[m] = {'stages': len(L), 'components': comp, 'largest': max(sizes)}
out = {'n': n, 'faithful_using_every_name': len(S), 'reached_by_adds_and_removes': len(seen), 'swap_levels': levels}
json.dump(out, open(sys.argv[3], 'w'), indent=1)
print(json.dumps(out)[:1500])
