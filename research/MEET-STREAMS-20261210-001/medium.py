"""General medium repeated two ways, recording its links and meetings, with the pure closure (no SAT).
Medium(W, dirs, double, meets, torus): ray kinds with directions, kinds linked through a middle block, meetings as
(IN1, IN2, OUT) kinds at every site; open edges, or a torus (indices mod W). The default is the bounce medium of
bounce.py. Sign balance is tested by two-colouring the sign constraints (links and x flip, y keeps)."""
from itertools import combinations
from pysat.solvers import Solver

DIRS = {'H': (1, 0), 'V': (0, 1), 'D': (1, 1), 'R': (1, -1)}
MEETS = (('G1', 'V', 'D', 'R'), ('G2', 'R', 'H', 'V'))

class Medium:
    def __init__(self, W, dirs=DIRS, double=('H',), meets=MEETS, torus=False):
        self.W, self.dirs, self.double, self.torus = W, dict(dirs), set(double), torus
        self.names, self.K, self.blocks, self.links, self.meets, self.sign = {}, set(), {}, [], [], []
        for i in range(W):
            for j in range(W):
                for T in self.dirs: self.blocks[(T, i, j)] = tuple(self.nm((T, i, j, k)) for k in range(3))
        for i in range(W):
            for j in range(W):
                for T, (di, dj) in self.dirs.items():
                    i2, j2 = i + di, j + dj
                    if torus: i2, j2 = i2 % W, j2 % W
                    elif not (0 <= i2 < W and 0 <= j2 < W): continue
                    if T in self.double:
                        mk = ('m' + T, i, j); self.blocks[mk] = tuple(self.nm((mk, k)) for k in range(3))
                        self.link((T, i, j), mk); self.link(mk, (T, i2, j2))
                    else:
                        self.link((T, i, j), (T, i2, j2))
                for g, a, b, c in meets: self.gadget((g, i, j), (a, i, j), (b, i, j), (c, i, j))
    def nm(self, x):
        if x not in self.names: self.names[x] = len(self.names)
        return self.names[x]
    def link(self, X, Y):
        (a, b, c), (y0, y1, y2) = self.blocks[X], self.blocks[Y]
        for k in ((a, y1, y2), (b, y0, y2), (c, y0, y1)): self.K.add(tuple(sorted(k)))
        self.links.append((X, Y)); self.sign.append((X, Y, 1))
    def gadget(self, g, IN1, IN2, OUT):
        p, q, r, q2, r2, p2 = (self.nm((g, s)) for s in ('p', 'q', 'r', "q'", "r'", "p'"))
        x, y, z = (g, 'x'), (g, 'y'), (g, 'z')
        self.blocks[x], self.blocks[y], self.blocks[z] = (p, q, r), (p, q2, r2), (p2, q2, r2)
        self.K.add(tuple(sorted((p2, q, r2)))); self.K.add(tuple(sorted((p2, q2, r))))
        self.link(IN1, x); self.link(IN2, y); self.link(z, OUT)
        self.meets.append((x, y, z)); self.sign.append((x, z, 1)); self.sign.append((y, z, 0))
    def balanced(self):
        adj = {}
        for a, b, f in self.sign: adj.setdefault(a, []).append((b, f)); adj.setdefault(b, []).append((a, f))
        col = {}
        for s in adj:
            if s in col: continue
            col[s] = 0; st = [s]
            while st:
                u = st.pop()
                for v, f in adj[u]:
                    if v not in col: col[v] = col[u] ^ f; st.append(v)
                    elif col[v] != col[u] ^ f: return False
        return True
    def closure(self, seeds):
        """Least set holding the seed blocks, closed under links (X in F gives Y in F) and meetings (x, y in F gives z)."""
        F = set(seeds); out = {}
        for X, Y in self.links: out.setdefault(X, []).append(Y)
        both = {}
        for x, y, z in self.meets: both[x] = (y, z); both[y] = (x, z)
        st = list(F)
        while st:
            u = st.pop()
            nxt = list(out.get(u, []))
            if u in both and both[u][0] in F: nxt.append(both[u][1])
            for v in nxt:
                if v not in F: F.add(v); st.append(v)
        return F

def solver_for(K):
    s = Solver(name='cadical153')
    for a, b, c in K:
        s.add_clause([a + 1, b + 1, c + 1]); s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
    return s

def can_be_mono(s, t):
    a, b, c = t
    return s.solve(assumptions=[a + 1, b + 1, c + 1]) or s.solve(assumptions=[-(a + 1), -(b + 1), -(c + 1)])

def forbidden(M, seeds, keys=None):
    s = solver_for(set(M.K) | {tuple(sorted(M.blocks[x])) for x in seeds})
    assert s.solve(), 'no state'
    out = {k for k in (keys or M.blocks) if not can_be_mono(s, M.blocks[k])}
    s.delete(); return out
