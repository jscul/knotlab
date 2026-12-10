"""Independent pure-Python verification of two 7-name counterexamples to 'W(H) faithful iff H three-part'."""
from itertools import combinations, product
def sts(K, n):
    return [a for a in range(1 << n) if all(not ((a >> x & 1) == (a >> y & 1) == (a >> z & 1)) for x, y, z in K)]
def faithful(K, n):
    Ks = {tuple(sorted(k)) for k in K}; S = sts(Ks, n)
    for t in combinations(range(n), 3):
        ws = {((a >> t[0]) & 1, (a >> t[1]) & 1, (a >> t[2]) & 1) for a in S}
        if t in Ks:
            if len(ws) != 6 or (0,0,0) in ws or (1,1,1) in ws: return False, t, sorted(ws)
        elif len(ws) != 8: return False, t, sorted(ws)
    return True, None, len(S)
def three_part(K, n):
    return any(all(len({c[v] for v in k}) == 3 for k in K) for c in product(range(3), repeat=n))
def W(K, s=2):
    return sorted({tuple(sorted((a*s+x, b*s+y, c*s+z))) for a, b, c in K for x, y, z in product(range(s), repeat=3)})
for K in ([(0,2,5),(0,3,4),(1,4,5),(3,5,6)], sorted({tuple(sorted((i,(i+1)%7,(i+2)%7))) for i in range(7)})):
    print('H', K)
    print('  H faithful', faithful(K, 7), 'three-part', three_part(K, 7))
    print('  W(H) (14 names) faithful', faithful(W(K), 14))
