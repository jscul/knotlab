"""Referee R1 of HEIGHT-BOUND-20261218-001: an independent engine for the variant law under the odd rule.

Written from the paper's definitions (what_growth_reads.tex, sections 1, 5-7), importing nothing from the study's
bench/ or from THREE-FLIP's engine.

Quotient representation.  Q = F2^{knots} / R, R spanned by the spent names' holder vectors.  A class is an element of
Q written in a basis of *free generators*: one generator per knot born spending no name (and one for the seed).  A knot
born spending x only has e(k) = [x] (the old class of x); spending y only, e(k) = [y]; spending both, e(k) = [x] and the
relation [x] + [y] = 0 is imposed by eliminating the LOWEST set generator of r = [x] + [y] from every stored key
(engine3 uses the highest knot bit; this is a different pivot rule and a different coordinate system).

Every class also carries a 64-bit linear fingerprint (XOR of random words of its generators), updated linearly.
"""
import random
import numpy as np


class Eng:
    def __init__(self, cap=3, fpseed=987654321):
        self.cap = cap
        self.K = 1                      # number of knots (seed = knot 0)
        self.fr = random.Random(fpseed)
        self.gw = []                    # random 64-bit word per generator
        self.holders = {}
        self.origin = {}
        self.key = {}                   # available name -> key
        self.cls = {}                   # key -> set of available names
        self.fpk = {}                   # key -> fingerprint
        self.live = []
        self.pos = {}
        self.adj = [set()]
        self.nspent_in = [0]            # spent names held, per knot (full knot: 0)
        self.nfull = 1
        self.next_name = 9
        self.nmerge = 0                 # births spending both names with different classes
        g, w = self._newgen()
        for nm in range(1, 9):
            self.holders[nm] = [0]
            self.origin[nm] = 0
            self._put(nm, g, w)
            self._live_add(nm)

    # ---------------------------------------------------------------- helpers
    def _newgen(self):
        w = self.fr.getrandbits(64)
        self.gw.append(w)
        return 1 << (len(self.gw) - 1), w

    def _put(self, nm, k, w):
        s = self.cls.get(k)
        if s is None:
            s = set()
            self.cls[k] = s
            self.fpk[k] = w
        s.add(nm)
        self.key[nm] = k

    def _take(self, nm):
        k = self.key.pop(nm)
        s = self.cls[k]
        s.discard(nm)
        if not s:
            del self.cls[k]
            del self.fpk[k]
        return k

    def _live_add(self, nm):
        self.pos[nm] = len(self.live)
        self.live.append(nm)

    def _live_del(self, nm):
        i = self.pos.pop(nm)
        last = self.live.pop()
        if last != nm:
            self.live[i] = last
            self.pos[last] = i

    def fp(self, k):
        f = self.fpk.get(k)
        if f is not None:
            return f
        f = 0
        b = 0
        while k:
            if k & 1:
                f ^= self.gw[b]
            k >>= 1
            b += 1
        return f

    def _eliminate(self, r, fr):
        p = (r & -r)                    # lowest set generator
        movers = [u for u in self.cls if u & p]
        olds = [(u, self.cls.pop(u), self.fpk.pop(u)) for u in movers]
        for u, s, f in olds:
            nu = u ^ r
            t = self.cls.get(nu)
            if t is None:
                self.cls[nu] = s
                self.fpk[nu] = f ^ fr
                for nm in s:
                    self.key[nm] = nu
            else:
                assert self.fpk[nu] == f ^ fr
                for nm in s:
                    self.key[nm] = nu
                big, small = (t, s) if len(t) >= len(s) else (s, t)
                big |= small
                self.cls[nu] = big

    # ---------------------------------------------------------------- birth
    def birth(self, x, y):
        assert x != y and x in self.key and y in self.key
        k = self.K
        a = self.key[x]
        b = self.key[y]
        fa = self.fpk[a]
        fb = self.fpk[b]
        self._take(x)
        self._take(y)
        self.adj.append(set())
        for v in (x, y):
            for h in self.holders[v]:
                self.adj[k].add(h)
                self.adj[h].add(k)
            self.holders[v].append(k)
        sx = len(self.holders[x]) >= self.cap
        sy = len(self.holders[y]) >= self.cap
        self.nspent_in.append(0)
        self.nfull += 1
        for v, s in ((x, sx), (y, sy)):
            if s:
                for h in self.holders[v]:
                    if self.nspent_in[h] == 0:
                        self.nfull -= 1
                    self.nspent_in[h] += 1
        if not sx and not sy:
            ek, fe = self._newgen()
        elif sx:
            ek, fe = a, fa
        else:
            ek, fe = b, fb
        fresh = range(self.next_name, self.next_name + 6)
        self.next_name += 6
        for nm in fresh:
            self.holders[nm] = [k]
            self.origin[nm] = k
            self._put(nm, ek, fe)
            self._live_add(nm)
        if not sx:
            self._put(x, a ^ ek, fa ^ fe)
        else:
            self._live_del(x)
        if not sy:
            self._put(y, b ^ ek, fb ^ fe)
        else:
            self._live_del(y)
        self.K = k + 1
        if sx and sy and a != b:
            self.nmerge += 1
            self._eliminate(a ^ b, fa ^ fb)
        return sx, sy

    # ---------------------------------------------------------------- menus (single pair)
    def F_ok(self, x, y):
        a = self.key[x]
        return a != 0 and a == self.key[y]

    def T_ok(self, x, y):
        a = self.key[x]
        b = self.key[y]
        return a != 0 and b != 0 and a != b and (a ^ b) in self.cls

    def Tn_ok(self, x, y):
        a = self.key[x]
        b = self.key[y]
        s = self.cls.get(a ^ b)
        if s is None:
            return False
        return len(s) - (x in s) - (y in s) > 0

    def ndim(self):
        return len(self.gw) - 0  # generators ever made (not the dimension after eliminations)

    # ---------------------------------------------------------------- class structure
    def class_arrays(self):
        keys = list(self.cls.keys())
        sizes = np.array([len(self.cls[k]) for k in keys], dtype=np.int64)
        fps = np.array([self.fpk[k] for k in keys], dtype=np.uint64)
        return keys, sizes, fps

    def t_structure(self, keys, sizes, fps, block=3_000_000):
        """active[i]: class i (nonzero) has a T partner; tdeg[i]: number of T partners of each name of class i;
        pairs: (i, j) with i != j, both nonzero and keys[i]^keys[j] occupied.  Fingerprint hits verified exactly."""
        C = len(keys)
        nz = np.array([k != 0 for k in keys], dtype=bool)
        order = np.argsort(fps)
        sfp = fps[order]
        active = np.zeros(C, dtype=bool)
        tdeg = np.zeros(C, dtype=np.int64)
        PI, PJ = [], []
        bad = 0
        rows_per = max(1, block // max(C, 1))
        cls = self.cls
        for s in range(0, C, rows_per):
            r = np.arange(s, min(C, s + rows_per))
            X = fps[r][:, None] ^ fps[None, :]
            idx = np.searchsorted(sfp, X)
            idx[idx >= C] = C - 1
            hit = (sfp[idx] == X)
            hit &= nz[None, :]
            hit &= nz[r][:, None]
            hit[np.arange(len(r)), r] = False
            ii, jj = np.nonzero(hit)
            for i0, j in zip(ii.tolist(), jj.tolist()):
                i = int(r[i0])
                kk = keys[i] ^ keys[j]
                if kk in cls and kk != 0:
                    active[i] = True
                    tdeg[i] += sizes[j]
                    PI.append(i)
                    PJ.append(j)
                else:
                    bad += 1
        return active, tdeg, np.array(PI, dtype=np.int64), np.array(PJ, dtype=np.int64), bad

    def T_empty_scan(self):
        keys = [k for k in self.cls if k != 0]
        ks = set(self.cls)
        for i, a in enumerate(keys):
            for b in keys:
                if b != a and (a ^ b) in ks:
                    return False
        return True

    def Tn_empty_scan(self):
        cl = self.cls
        z0 = len(cl[0]) if 0 in cl else 0
        if z0 >= 3:
            return False
        if z0 >= 1 and any(k != 0 and len(s) >= 2 for k, s in cl.items()):
            return False
        return self.T_empty_scan()
