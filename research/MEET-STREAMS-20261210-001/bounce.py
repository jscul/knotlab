"""A medium repeated two ways (sites (i, j) of a W x W window, open edges). Each site holds four ray blocks H, V, D, R
(three names each) and two meeting gadgets. Rays carry a forbidden one-colour state by fuse links:
  H: (i,j) -> (i+1,j);  V: (i,j) -> (i,j+1);  D: (i,j) -> (i+1,j+1);  R: (i,j) -> (i+1,j-1).
Gadget G1 at each site: V and D meeting imply R; gadget G2: R and H meeting imply V. A gadget has input blocks
x = (p,q,r), y = (p,q',r'), output z = (p',q',r') and medium knots (p',q,r'), (p',q',r) (a Pasch half {x, y, two
medium knots} whose other half holds z); fuse links bring the two input rays into x and y and take z into the output ray.
Events: a block triple is 'forbidden one-colour' when the stage with the seeds allows no state where it is one-colour.
"""
import sys, json
from itertools import combinations
from pysat.solvers import Solver

class Medium:
    def __init__(self, W, double=('H',)):
        self.double = set(double); self.W = W; self.names = {}; self.K = set(); self.blocks = {}
        for i in range(W):
            for j in range(W):
                for T in 'HVDR': self.blocks[(T, i, j)] = tuple(self.nm((T, i, j, k)) for k in range(3))
        for i in range(W):
            for j in range(W):
                for T, (di, dj) in (('H', (1, 0)), ('V', (0, 1)), ('D', (1, 1)), ('R', (1, -1))):
                    if 0 <= i + di < W and 0 <= j + dj < W:
                        if T in self.double:      # two links through a middle block: no change of colour
                            mid = tuple(self.nm(('m' + T, i, j, k)) for k in range(3))
                            self.link(self.blocks[(T, i, j)], mid); self.link(mid, self.blocks[(T, i + di, j + dj)])
                        else:
                            self.link(self.blocks[(T, i, j)], self.blocks[(T, i + di, j + dj)])
                self.gadget(('G1', i, j), self.blocks[('V', i, j)], self.blocks[('D', i, j)], self.blocks[('R', i, j)])
                self.gadget(('G2', i, j), self.blocks[('R', i, j)], self.blocks[('H', i, j)], self.blocks[('V', i, j)])
    def nm(self, x):
        if x not in self.names: self.names[x] = len(self.names)
        return self.names[x]
    def link(self, X, Y):
        """Phase-keeping fuse link: each name of X with the two names of Y in the other two places, so that every
        block keeps the same three places (the whole medium is three-part). Y one-colour v forces X one-colour not-v."""
        a, b, c = X; y0, y1, y2 = Y
        for k in ((a, y1, y2), (b, y0, y2), (c, y0, y1)): self.K.add(tuple(sorted(k)))
    def gadget(self, g, IN1, IN2, OUT):
        p, q, r, q2, r2, p2 = (self.nm((g, s)) for s in ('p', 'q', 'r', "q'", "r'", "p'"))
        x, y, z = (p, q, r), (p, q2, r2), (p2, q2, r2)
        self.blocks[(g, 'x')] = x; self.blocks[(g, 'y')] = y; self.blocks[(g, 'z')] = z
        self.K.add(tuple(sorted((p2, q, r2)))); self.K.add(tuple(sorted((p2, q2, r))))
        self.link(IN1, x); self.link(IN2, y); self.link(z, OUT)

def solver_for(K):
    s = Solver(name='cadical153')
    for a, b, c in K:
        s.add_clause([a + 1, b + 1, c + 1]); s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
    return s

def can_be_mono(s, t):
    a, b, c = t
    return s.solve(assumptions=[a + 1, b + 1, c + 1]) or s.solve(assumptions=[-(a + 1), -(b + 1), -(c + 1)])

def events(M, seeds):
    K = set(M.K) | {tuple(sorted(M.blocks[x])) for x in seeds}
    s = solver_for(K)
    assert s.solve(), 'no state'
    out = {}
    for key, t in M.blocks.items():
        if isinstance(key[0], str) and key[0] in 'HVDR':
            out[key] = not can_be_mono(s, t)
    s.delete()
    return out

def show(M, ev, T):
    W = M.W
    rows = []
    for j in reversed(range(W)):
        rows.append(f'{j:2d} ' + ''.join('#' if ev[(T, i, j)] else '.' for i in range(W)))
    return '\n'.join(rows)

if __name__ == '__main__':
    W = int(sys.argv[1]); i0 = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    M = Medium(W)
    print('names', len(M.names), 'knots', len(M.K))
    for lab, seeds in (('none', []), ('H', [('H', 0, 0)]), ('D', [('D', 0, 0)]), ('V', [('V', i0, 0)]),
                       ('H+D', [('H', 0, 0), ('D', 0, 0)]), ('H+D+V', [('H', 0, 0), ('D', 0, 0), ('V', i0, 0)])):
        ev = events(M, seeds)
        cnt = {T: sum(v for k, v in ev.items() if k[0] == T) for T in 'HVDR'}
        print('seeds', lab, 'forbidden one-colour blocks by type', cnt)
        if lab == 'H+D+V':
            for T in 'VR':
                print(T); print(show(M, ev, T))
