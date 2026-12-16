"""Private statements about one piece, by exhaustion over private histories.

A piece: u opening names and a sequence of payments among its own descendants, every
opening name paid and all of them joined. G(t) = the private run from the table of all
words of sign t on the u opening names. Checked at every connected piece:
  Z1  sign one available  =>  sign zero available
  Z2  u odd  =>  both signs or neither
  C1  both signs  =>  some changeable name (two good words differing there alone)
  C2  x changeable, and two good words of one sign differ exactly on {x, y}
      =>  y changeable
Symmetry: unpaid opening names are interchangeable (the start is symmetric), and unpaid
names of one issue are interchangeable.
Usage: python privates.py UMAX NMAX DMAX SIZES
"""
import sys, json, time
import numpy as np
import law
from exhaust12 import class_pairs


def connected_all_paid(u, hist):
    parent = list(range(u))

    def f(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    # map every name id to an opening root via birth
    origin = {i: i for i in range(u)}
    paid = set()
    for (x, y, new) in hist:
        rx, ry = f(origin[x]), f(origin[y])
        parent[rx] = ry
        for z in new:
            origin[z] = ry
        paid.update((x, y))
    return all(i in paid for i in range(u)) and len({f(i) for i in range(u)}) == 1


def check(G0, G1, L, st):
    ix = np.arange(1 << L)
    a0, a1 = G0.any(), G1.any()
    out = {}
    if a1 and not a0:
        st['fail_Z1'] += 1
    if not (a0 or a1):
        st['dead'] += 1
        return
    st['both' if (a0 and a1) else 'zero_only'] += 1
    if a0 and a1:
        ch = [x for x in range(L) if (G0 & G1[ix ^ (1 << x)]).any()]
        if not ch:
            st['fail_C1'] += 1
        chs = set(ch)
        for x in ch:
            for y in range(L):
                if y == x or y in chs:
                    continue
                t = (1 << x) | (1 << y)
                if (G0 & G0[ix ^ t]).any() or (G1 & G1[ix ^ t]).any():
                    st['fail_C2'] += 1


def run(u, nmax, dmax, sizes, st):
    stack = [([law.parity_class(u, 0), law.parity_class(u, 1)], u, list(range(u)), ['o'] * u, 0, ())]
    while stack:
        G, L, names, cls, r, hist = stack.pop()
        st['histories'] += 1
        if connected_all_paid(u, hist) or (u == 1 and r == 0):
            st['pieces'] += 1
            if u % 2 == 1 and (G[0].any() != G[1].any()):
                st['fail_Z2'] += 1
            check(G[0], G[1], L, st)
        if r >= dmax:
            continue
        for q in sizes:
            if L - 2 + q > nmax:
                continue
            for a, b in class_pairs(cls):
                G2 = [law.pay(P, L, a, b, q)[0] for P in G]
                if not (G2[0].any() or G2[1].any()):
                    st['dead_branches'] += 1
                    continue
                nid = max(names) + 1
                new = list(range(nid, nid + q))
                names2 = [x for i, x in enumerate(names) if i not in (a, b)] + new
                cls2 = [c for i, c in enumerate(cls) if i not in (a, b)] + [('i', r + 1)] * q
                stack.append((G2, L - 2 + q, names2, cls2, r + 1, hist + ((names[a], names[b], tuple(new)),)))


if __name__ == '__main__':
    umax, nmax, dmax = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    sizes = tuple(int(x) for x in sys.argv[4].split(','))
    res = {}
    t0 = time.time()
    umin = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    for u in range(umin, umax + 1):
        st = dict(histories=0, pieces=0, both=0, zero_only=0, dead=0, dead_branches=0,
                  fail_Z1=0, fail_Z2=0, fail_C1=0, fail_C2=0)
        t1 = time.time()
        run(u, nmax, dmax, sizes, st)
        st['seconds'] = round(time.time() - t1, 1)
        res[str(u)] = st
        print(u, json.dumps(st), flush=True)
    res['params'] = dict(umax=umax, nmax=nmax, dmax=dmax, sizes=list(sizes), seconds=round(time.time() - t0, 1))
    json.dump(res, open(f'privates_u{umin}-{umax}_n{nmax}_d{dmax}_q{"-".join(map(str, sizes))}.json', 'w'), indent=1)
