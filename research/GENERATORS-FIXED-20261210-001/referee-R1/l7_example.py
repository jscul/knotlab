from itertools import combinations
K = [(0,1,2),(0,3,4),(1,2,4),(1,3,4),(2,3,4)]; n = 5
S = [a for a in range(1 << n) if all(not ((a >> x & 1) == (a >> y & 1) == (a >> z & 1)) for x, y, z in K)]
print('states', len(S))
for t in combinations(range(n), 3):
    ws = sorted({''.join(str(a >> v & 1) for v in t) for a in S})
    print(t, 'knot' if t in K else '    ', len(ws), ws)
for p in combinations(range(n), 2):
    ws = sorted({''.join(str(a >> v & 1) for v in p) for a in S})
    if len(ws) < 4: print('pair', p, ws)
