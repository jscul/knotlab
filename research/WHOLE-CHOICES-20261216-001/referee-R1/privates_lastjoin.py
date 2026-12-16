"""Check of the partial argument for (a): when a piece's last payment joins two pieces,
the joined piece has both private signs or none. Same enumeration as privates.py.
Usage: python privates_lastjoin.py UMAX NMAX DMAX SIZES"""
import sys, json
import law
from exhaust12 import class_pairs
from privates import connected_all_paid


def comps(u, hist):
    parent = list(range(u))

    def f(x):
        while parent[x] != x:
            x = parent[x]
        return x
    origin = {i: i for i in range(u)}
    for (x, y, new) in hist:
        rx, ry = f(origin[x]), f(origin[y])
        if rx != ry:
            parent[rx] = ry
        for z in new:
            origin[z] = f(ry)
    return f, origin


umax, nmax, dmax = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
sizes = tuple(int(x) for x in sys.argv[4].split(','))
out = dict(joined_last=0, joined_both=0, joined_none=0, joined_one_sign=0)
for u in range(2, umax + 1):
    stack = [([law.parity_class(u, 0), law.parity_class(u, 1)], u, list(range(u)), ['o'] * u, 0, ())]
    while stack:
        G, L, names, cls, r, hist = stack.pop()
        if hist and connected_all_paid(u, hist):
            f, origin = comps(u, hist[:-1])
            x, y, _ = hist[-1]
            if f(origin[x]) != f(origin[y]):
                out['joined_last'] += 1
                a0, a1 = G[0].any(), G[1].any()
                out['joined_both' if (a0 and a1) else 'joined_none' if not (a0 or a1) else 'joined_one_sign'] += 1
        if r >= dmax:
            continue
        for q in sizes:
            if L - 2 + q > nmax:
                continue
            for a, b in class_pairs(cls):
                G2 = [law.pay(P, L, a, b, q)[0] for P in G]
                if not (G2[0].any() or G2[1].any()):
                    out['joined_none'] += 0
                nid = max(names) + 1
                new = list(range(nid, nid + q))
                stack.append((G2, L - 2 + q, [z for i, z in enumerate(names) if i not in (a, b)] + new,
                              [c for i, c in enumerate(cls) if i not in (a, b)] + [('i', r + 1)] * q, r + 1,
                              hist + ((names[a], names[b], tuple(new)),)))
print(json.dumps(out))
json.dump(out, open(f'privates_lastjoin_u{umax}_n{nmax}_d{dmax}.json', 'w'))
