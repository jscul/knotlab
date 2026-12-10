"""At 6 names: are the single-write faithful stages using every name connected under single adds and removes, and how
many pieces does each level have under swaps? (Referee's own enumeration with rgate.)"""
from itertools import combinations
from collections import deque, defaultdict
import sys, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import rgate
n = 6
T = list(combinations(range(n), 3))
NT = len(T)
F = set(); SW = set()
for mask in range(1, 1 << NT):
    K = [T[i] for i in range(NT) if mask >> i & 1]
    if len({v for k in K for v in k}) < n or not rgate.faithful(K, n):
        continue
    F.add(mask)
    cur = list(K)
    while cur:
        imp = rgate.implied(cur, n)
        if all(imp): break
        cur = [k for k, x in zip(cur, imp) if x]
    if not cur: SW.add(mask)
start = next(iter(SW)); seen = {start}; q = deque([start])
while q:
    x = q.popleft()
    for i in range(NT):
        y = x ^ (1 << i)
        if y in F and y not in seen:
            seen.add(y); q.append(y)
lev = defaultdict(set)
for x in F: lev[bin(x).count('1')].add(x)
pieces = {}
for m, L in sorted(lev.items()):
    left = set(L); comps = []
    while left:
        s0 = left.pop(); qq = deque([s0]); size = 1
        while qq:
            x = qq.popleft()
            ones = [i for i in range(NT) if x >> i & 1]; zeros = [i for i in range(NT) if not x >> i & 1]
            for i in ones:
                for j in zeros:
                    y = x ^ (1 << i) ^ (1 << j)
                    if y in left: left.discard(y); qq.append(y); size += 1
        comps.append(size)
    pieces[m] = {'stages': len(L), 'pieces': len(comps), 'largest': max(comps)}
res = {'faithful': len(F), 'single_write': len(SW), 'reached_from_a_single_write_stage': len(seen),
       'reached_are_single_write': seen <= SW, 'swap_pieces': pieces}
print(json.dumps(res))
json.dump(res, open(__file__.rsplit('/', 1)[0] + '/moves6.json', 'w'), indent=1)
