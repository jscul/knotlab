"""Referee R1: an independent builder for media of blocks, links and meetings on a box of sites (or a torus),
with SAT reading of forbidden one-colour blocks and the pure forward closure. Written from proof.md / instrument.md."""
import random
from pysat.solvers import Solver

BOUNCE_DIRS = {'H': (1, 0), 'V': (0, 1), 'D': (1, 1), 'R': (1, -1)}
BOUNCE_MEETS = (('G1', 'V', 'D', 'R'), ('G2', 'R', 'H', 'V'))

class Med:
    def __init__(self, i_range, j_range, dirs=BOUNCE_DIRS, middle=('H',), meets=BOUNCE_MEETS, torus=None, sites=None, all_middles=False):
        self.dirs = dict(dirs); self.middle = set(middle); self.torus = torus
        self.var = {}; self.K = set(); self.blk = {}; self.links = []; self.meets = []
        self.sites = list(sites) if sites is not None else [(i, j) for i in i_range for j in j_range]; S = set(self.sites)
        for (i, j) in self.sites:
            for T in self.dirs: self.blk[(T, i, j)] = tuple(self.v((T, i, j, k)) for k in range(3))
        for (i, j) in self.sites:
            for T, (di, dj) in self.dirs.items():
                i2, j2 = i + di, j + dj
                if torus: i2, j2 = i2 % torus, j2 % torus
                if T in self.middle and all_middles:
                    m = ('m' + T, i, j); self.blk[m] = tuple(self.v((m, k)) for k in range(3)); self.link((T, i, j), m)
                    if (i2, j2) in S: self.link(m, (T, i2, j2))
                    continue
                if (i2, j2) not in S: continue
                if T in self.middle:
                    m = ('m' + T, i, j); self.blk[m] = tuple(self.v((m, k)) for k in range(3))
                    self.link((T, i, j), m); self.link(m, (T, i2, j2))
                else:
                    self.link((T, i, j), (T, i2, j2))
            for g, a, b, c in meets:
                G = (g, i, j)
                p, q, r, q2, r2, p2 = (self.v((G, s)) for s in ('p', 'q', 'r', 'q2', 'r2', 'p2'))
                self.blk[G + ('x',)] = (p, q, r); self.blk[G + ('y',)] = (p, q2, r2); self.blk[G + ('z',)] = (p2, q2, r2)
                self.knot(p2, q, r2); self.knot(p2, q2, r)
                self.link((a, i, j), G + ('x',)); self.link((b, i, j), G + ('y',)); self.link(G + ('z',), (c, i, j))
                self.meets.append((G + ('x',), G + ('y',), G + ('z',)))
    def v(self, key):
        if key not in self.var: self.var[key] = len(self.var) + 1
        return self.var[key]
    def knot(self, a, b, c): self.K.add(tuple(sorted((a, b, c))))
    def link(self, X, Y):
        x, y = self.blk[X], self.blk[Y]
        self.knot(x[0], y[1], y[2]); self.knot(x[1], y[0], y[2]); self.knot(x[2], y[0], y[1])
        self.links.append((X, Y))
    def rays(self): return [k for k in self.blk if len(k) == 3]          # ray and middle blocks
    def inner(self): return [k for k in self.blk if len(k) == 4]
    def solver(self, extra=()):
        s = Solver(name='cadical153')
        for t in list(self.K) + list(extra):
            s.add_clause([t[0], t[1], t[2]]); s.add_clause([-t[0], -t[1], -t[2]])
        return s
    def forbidden(self, seeds, keys=None):
        """blocks (of keys) one-colour in no state of the medium with knots on the seed blocks' triples"""
        s = self.solver([self.blk[x] for x in seeds]); assert s.solve()
        keys = list(keys if keys is not None else self.blk); seen = set(); forb = set()
        def absorb(m):
            val = {abs(l): l > 0 for l in m}
            for k in keys:
                if k in seen: continue
                a, b, c = self.blk[k]
                if val[a] == val[b] == val[c]: seen.add(k)
        for k in keys:
            if k in seen: continue
            a, b, c = self.blk[k]; got = False
            for sg in (1, -1):
                if s.solve(assumptions=[sg * a, sg * b, sg * c]): absorb(s.get_model()); got = True; break
            if not got: forb.add(k)
        s.delete(); return forb
    def closure(self, seeds):
        F = set(seeds); out = {}
        for X, Y in self.links: out.setdefault(X, []).append(Y)
        partner = {}
        for x, y, z in self.meets: partner[x] = (y, z); partner[y] = (x, z)
        st = list(F)
        while st:
            u = st.pop(); nxt = list(out.get(u, []))
            if u in partner and partner[u][0] in F: nxt.append(partner[u][1])
            for w in nxt:
                if w not in F: F.add(w); st.append(w)
        return F
    def sign(self):
        """two-colour the sign constraints: links flip; in a meeting x flips from z, y keeps; None if unbalanced"""
        adj = {}
        def add(a, b, f): adj.setdefault(a, []).append((b, f)); adj.setdefault(b, []).append((a, f))
        for X, Y in self.links: add(X, Y, 1)
        for x, y, z in self.meets: add(x, z, 1); add(y, z, 0)
        col = {}
        for s0 in adj:
            if s0 in col: continue
            col[s0] = 0; st = [s0]
            while st:
                u = st.pop()
                for w, f in adj[u]:
                    if w not in col: col[w] = col[u] ^ f; st.append(w)
                    elif col[w] != col[u] ^ f: return None
        return col
