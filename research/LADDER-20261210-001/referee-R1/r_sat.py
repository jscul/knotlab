"""Referee R1: the knot medium on a window [0, W)^2 (own builder, from proof.md of MEET-STREAMS), SAT against the
window closure on every block (stream, middle, inner), and the sign (2-colouring: a link flips, in a meeting x flips
from z and y keeps z's sign).
Blocks are name triples (places 0, 1, 2). Link X -> Y: knots (x0,y1,y2), (x1,y0,y2), (x2,y0,y1).
Meeting (IN1, IN2 -> OUT): x=(p,q,r), y=(p,q',r'), z=(p',q',r'); knots (p',q,r'), (p',q',r); links IN1->x, IN2->y, z->OUT.
A middle kind T is linked T(s) -> mT(s) -> T(s + d_T). Seeds: one knot on the seed block's own triple.
Forbidden(X): no state with X one-colour (either colour).  Usage: r_sat.py MEDIUM W [lo]"""
import json, sys, time
from collections import defaultdict
from pysat.solvers import Solver
from rmed import MEDIA, Closure

class Knots:
    def __init__(self, med, W, lo=0):
        self.med, self.W, self.lo = med, W, lo
        self.n = 0; self.blocks = {}; self.knots = []; self.links = []; self.sgn = []
        dirs = med['dirs']
        rng = range(lo, W)
        ins = lambda i, j: lo <= i < W and lo <= j < W
        for T in dirs:
            for i in rng:
                for j in rng: self.blocks[(T, i, j)] = self.new3()
        for T, (di, dj) in dirs.items():
            for i in rng:
                for j in rng:
                    if not ins(i + di, j + dj): continue
                    if T in med['middle']:
                        mk = ('m' + T, i, j); self.blocks[mk] = self.new3()
                        self.link((T, i, j), mk); self.link(mk, (T, i + di, j + dj))
                    else:
                        self.link((T, i, j), (T, i + di, j + dj))
        self.meet_blocks = []
        for g, (a, b, c) in enumerate(med['meets']):
            for i in rng:
                for j in rng:
                    p, q, r, q2, r2, p2 = (self.new() for _ in range(6))
                    x, y, z = ('x', g, i, j), ('y', g, i, j), ('z', g, i, j)
                    self.blocks[x], self.blocks[y], self.blocks[z] = (p, q, r), (p, q2, r2), (p2, q2, r2)
                    self.knots.append((p2, q, r2)); self.knots.append((p2, q2, r))
                    self.link((a, i, j), x); self.link((b, i, j), y); self.link(z, (c, i, j))
                    self.sgn.append((x, z, 1)); self.sgn.append((y, z, 0))
                    self.meet_blocks.append((g, i, j))
        for T, i, j in med['seeds']:
            self.knots.append(self.blocks[(T, i, j)])

    def new(self):
        self.n += 1; return self.n
    def new3(self):
        return (self.new(), self.new(), self.new())
    def link(self, X, Y):
        a, b, c = self.blocks[X]; y0, y1, y2 = self.blocks[Y]
        self.knots += [(a, y1, y2), (b, y0, y2), (c, y0, y1)]
        self.links.append((X, Y)); self.sgn.append((X, Y, 1))

    def signed(self):
        adj = defaultdict(list)
        for a, b, f in self.sgn: adj[a].append((b, f)); adj[b].append((a, f))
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

    def forbidden(self):
        s = Solver(name='cadical153')
        for k in self.knots:
            assert len(set(k)) == 3
            s.add_clause(list(k)); s.add_clause([-v for v in k])
        assert s.solve(), 'no state'
        keys = list(self.blocks)
        cleared = set()
        def harvest(model):
            val = {abs(v): v > 0 for v in model}
            for key in keys:
                if key in cleared: continue
                a, b, c = self.blocks[key]
                if val[a] == val[b] == val[c]: cleared.add(key)
        harvest(s.get_model())
        forb = set(); nsolve = 0
        for key in keys:
            if key in cleared: continue
            a, b, c = self.blocks[key]
            ok = False
            for sg in (1, -1):
                nsolve += 1
                if s.solve(assumptions=[sg * a, sg * b, sg * c]):
                    harvest(s.get_model()); ok = True; break
            if not ok: forb.add(key)
        s.delete()
        return forb, nsolve

def closure_keys(med, W, lo=0):
    C = Closure(med, lo, W, lo, W)
    F = set()
    for T in C.kinds:
        for (i, j) in C.blocks(T): F.add((T, i, j))
    for T in med['middle']:
        di, dj = med['dirs'][T]
        for (i, j) in C.blocks(T):
            if lo <= i + di < W and lo <= j + dj < W: F.add(('m' + T, i, j))
    for g, (a, b, c) in enumerate(med['meets']):
        for i in range(lo, W):
            for j in range(lo, W):
                A, B = C.has(a, i, j), C.has(b, i, j)
                if A: F.add(('x', g, i, j))
                if B: F.add(('y', g, i, j))
                if A and B: F.add(('z', g, i, j))
    return F

def main(name, W, lo=0):
    t0 = time.time()
    med = MEDIA[name]
    K = Knots(med, W, lo)
    signed = K.signed()
    forb, nsolve = K.forbidden()
    F = closure_keys(med, W, lo)
    cls = lambda k: 'stream' if k[0] in med['dirs'] else ('middle' if k[0].startswith('m') else 'inner')
    res = {'medium': name, 'W': W, 'lo': lo, 'names': K.n, 'knots': len(K.knots), 'blocks': len(K.blocks),
           'signed': signed, 'solves': nsolve}
    for c in ('stream', 'middle', 'inner'):
        S = {k for k in forb if cls(k) == c}; Fc = {k for k in F if cls(k) == c}
        res[c] = {'sat_forbidden': len(S), 'closure': len(Fc), 'sat_not_closure': sorted(map(str, S - Fc))[:5],
                  'closure_not_sat': sorted(map(str, Fc - S))[:5], 'equal': S == Fc}
    res['by_kind_stream'] = {T: sum(1 for k in forb if k[0] == T) for T in med['dirs']}
    res['seconds'] = round(time.time() - t0, 1)
    return res

if __name__ == '__main__':
    name, W = sys.argv[1], int(sys.argv[2]); lo = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    r = main(name, W, lo)
    json.dump(r, open(f'out/sat_{name}_{W}_lo{lo}.json', 'w'), indent=1)
    print(json.dumps(r))
