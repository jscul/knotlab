"""Re-check found chain templates at more blocks: does one knot in block 0 make knots in the last block for every L?
Also: does a knot added in a middle block make knots on both sides; components of the made set."""
import json, sys
from chain2 import analyse, build
import numpy as np
from itertools import combinations

def made_from(K, n, b, t):
    from chain2 import all_states
    Ks = set(K); S = all_states(K, n)
    bits = ((S[:, None] >> np.arange(n)) & 1).astype(np.uint8)
    T = list(combinations(range(n), 3))
    code = (bits[:, [x[0] for x in T]] | (bits[:, [x[1] for x in T]] << 1) | (bits[:, [x[2] for x in T]] << 2))
    mono = np.packbits(((code == 0) | (code == 7)).T, axis=1)
    i = T.index(tuple(sorted(t)))
    notm = ~mono[i]
    W = [np.packbits((code == c).T, axis=1) for c in range(1, 7)]
    order_only = all((w & notm).any(axis=1).all() for w in W)
    knot = np.array([x in Ks for x in T])
    made = [T[k] for k in np.flatnonzero((~((mono & notm).any(axis=1))) & ~knot) if T[k] != tuple(sorted(t))]
    return order_only, made, int(len(S))

def comps(made):
    made = [set(m) for m in made]; seen = [False]*len(made); out = []
    for s in range(len(made)):
        if seen[s]: continue
        seen[s] = True; st = [s]; c = []
        while st:
            u = st.pop(); c.append(u)
            for v in range(len(made)):
                if not seen[v] and made[u] & made[v]: seen[v] = True; st.append(v)
        out.append(len(c))
    return sorted(out, reverse=True)

if __name__ == '__main__':
    tmpl = json.loads(sys.argv[1]); b = tmpl['b']
    for L in range(3, int(sys.argv[2]) + 1):
        n = b * L
        if n > 24: break
        K = build([tuple(x) for x in tmpl['in']], [tuple(x) for x in tmpl['x']], b, L)
        t0 = tuple(tmpl['t'])
        oo, made, ns = made_from(K, n, b, t0)
        far = max((max(u)//b for u in made), default=-1)
        # a knot in the middle block, shifted copy of t
        mid = L // 2
        tm = tuple(x + mid * b for x in t0)
        oom, mm, _ = made_from(K, n, b, tm)
        lo = min((min(u)//b for u in mm), default=None); hi = max((max(u)//b for u in mm), default=None)
        print(json.dumps({'L': L, 'states': ns, 'order_only': oo, 'made': len(made), 'farthest_block': far,
                          'components': comps(made), 'middle_t': tm, 'middle_order_only': oom, 'middle_made_blocks': [lo, hi]}), flush=True)
