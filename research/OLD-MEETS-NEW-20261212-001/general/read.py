"""Reconstruct one named component. The inputs are exactly its pairwise d and u."""
import sys
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations
from math import prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"TWO-COUNTS-20261212-001"/"orientation"))
from check import components, predict

C,P,Q,T = range(4)
ONE = F(1)


def node(t, arms):
    # Erase the temporary binary subdivisions of one site.
    out = []
    for x in arms:
        if t in (P,Q) and isinstance(x,tuple) and t == x[0]:
            out.extend(x[1])
        else:
            out.append(x)
    return t, tuple(out)


def bias(x):
    return (x-1)/(x+1)


def odds(x):
    return (1+x)/(1-x)


@dataclass
class Arm:
    tree: object
    names: frozenset
    i: int
    a: F = ONE
    lam: F = ONE
    pi: F | None = None

    def __post_init__(self):
        assert 0 < self.lam <= 1 and self.a >= 1
        assert self.a == 1 or 0 < self.pi < 1

    @property
    def w(self):
        return 2*self.lam/(1+self.a)


def free(i):
    return Arm(i, frozenset({i}), i)


@dataclass
class Site:
    direct: frozenset
    parts: list
    H: F
    D: F
    small: F | None = None


class Reader:
    def __init__(self,n,pairs,reverse=False):
        self.names = frozenset(range(n))
        self.pairs = pairs
        self.H = {p: 2*(v.equal_overlap+v.unequal_overlap)
                  for p,v in predict(tuple(range(n)),pairs).items()}
        self.stats = Counter()
        self.pick = max if reverse else min

    def h(self,i,j):
        return self.H[min(i,j),max(i,j)]

    def locate(self,direct):
        x,y = tuple(direct)[:2]
        h = self.h
        H = h(x,y)
        D = (1-H)/(2-H)
        rest = self.names - direct
        def R(i,j):
            return H*h(i,j)/(h(x,i)*h(x,j))
        def groups(names,op):
            return [frozenset(z) for z in components(names, lambda i,j: op(R(i,j)))]
        small = None
        if len(direct) == 4 and rest:
            p = 4*D
            parts = groups(rest,lambda v: v >= 7*(2-p)/9)
            if len(parts)>1:
                ref = self.pick(rest)
                for k in {R(ref,i) for i in rest-{ref}}:
                    parts = groups(rest,lambda v: v!=k)
                    if len(parts)>1:
                        break
                assert len(parts)>1
                if len(parts)>2:
                    # The smaller zero probability is the root below sqrt(p).
                    s = (16+p-7*(2-p)/k)/4
                    t = s*s - 4*p
                    from math import isqrt
                    rt = F(isqrt(t.numerator),isqrt(t.denominator))
                    assert rt**2 == t
                    small = (s-rt)/2
                    self.stats["CP"] += 1
        else:
            parts = [z for z in groups(rest,lambda v: v>1) if len(z)%2]
            left = rest.difference(*parts)
            if left:
                parts.append(left)
        return Site(direct,parts,H,D,small)

    def twin(self,x,y,external):
        h = self.h
        i,j = x.i,y.i
        H = h(i,j)/(x.w*y.w)
        if H>=1 or any(h(i,k)*y.w != h(j,k)*x.w for k in self.names-x.names-y.names):
            return None
        groups = components(external,lambda k,l: 2*h(i,j)*h(k,l) >= 3*H*h(i,k)*h(j,l))
        return Q if len(groups)==1 else T

    def two(self,x,y,external):
        if x.a > y.a:
            x,y = y,x
        h = self.h
        a,b = x.a,y.a
        i,j = x.i,y.i
        k = h(i,j)/(2*x.lam*y.lam)
        if k*(1+b) == (1 if a==1 else 1-x.pi+x.pi/a):
            z = (1+a*b)/(a+b)
            pi = None
            if z>1:
                p = a/(a+b)
                pi = (x.pi-p)/(a*b/(1+a*b)-p)
                if not 0 < pi < 1:
                    return
            self.stats["P"] += 1
            return Arm(node(P,[x.tree,y.tree]),x.names|y.names,i,z,x.lam*(1+b)/(a+b),pi)
        if a>1:
            yes = 2*k == x.pi/a+y.pi/b
        elif b>1:
            yes = (k == y.pi/b and all(h(i,l)*y.lam == h(j,l)*x.lam
                                      for l in self.names-x.names-y.names))
        else:
            yes = self.twin(x,y,external) == Q
        if yes and 0 < (a+b)*k < 1:
            self.stats["Q"+str(int(a==1)+int(b==1))] += 1
            return Arm(node(Q,[x.tree,y.tree]),x.names|y.names,i,a+b,x.lam,(a+b)*k)

    def three(self,abc,external):
        x,y,z = sorted(abc,key=lambda v:v.a)
        a,b,c = x.a,y.a,z.a
        h = self.h
        k = lambda r,s: h(r.i,s.i)/(2*r.lam*s.lam)
        # When two children are balanced use their common-site test to recover
        # one marginal, as needed by the one-invisible certificate.
        py = y.pi
        if b==1:
            if self.twin(x,y,external+[z.i])!=T:
                return
            py = k(x,y)
        if c==1:
            # Superset control only. Three balanced arms at T are nonphysical.
            if self.twin(x,z,external+[y.i])!=T or self.twin(y,z,external+[x.i])!=T:
                return
            pz = k(x,z)
        elif a==1:
            coef = (2*c*b+c+b)/(c+b-2)
            if 1+((1+coef)/(2*c)-1)*z.pi+((1+coef)/(2*b)-1)*py != k(x,z)+k(x,y)+coef*k(z,y):
                return
            if any((2+b)*h(x.i,l)*z.lam != (1+c+b)*h(z.i,l)*x.lam
                   for l in self.names-x.names-y.names-z.names):
                return
            pz = z.pi
        else:
            f = lambda r,s: 2*(r*s-F(1,3))/(r+s-2)
            ab,ac,bc = f(a,b),f(a,c),f(b,c)
            if (1+((ab+ac)/(2*a)-1)*x.pi+((ab+bc)/(2*b)-1)*py+((ac+bc)/(2*c)-1)*z.pi
                != ab*k(x,y)+ac*k(x,z)+bc*k(y,z)):
                return
            pz = z.pi
        E,O = 1+a*b+a*c+b*c,a+b+c
        pi = (pz-c/O)/(c*(a+b)/E-c/O)
        if 0<pi<1:
            self.stats["T"+str(sum(arm.a==1 for arm in abc))] += 1
            return Arm(node(T,[x.tree,y.tree,z.tree]),x.names|y.names|z.names,x.i,
                       E/O,x.lam*(1+b+c)/O,pi)

    def interval(self,arms,up):
        # up probes the one remaining terminal on which no calibration is given.
        out = list(arms)
        while len(out)>1:
            chosen = None
            for take in (2,3):
                for idx in combinations(range(len(out)),take):
                    ext = [up]+[v.i for i,v in enumerate(out) if i not in idx]
                    group = [out[i] for i in idx]
                    chosen = self.two(*group,ext) if take==2 else self.three(group,ext)
                    if chosen:
                        break
                if chosen:
                    break
            assert chosen, [(t.tree,t.a,t.lam,t.pi) for t in out]
            out = [v for i,v in enumerate(out) if i not in idx]+[chosen]
        return out[0]

    def site(self,v,up):
        # up is the entire parent-side set (empty at the chosen root).
        x = self.pick(v.direct)
        children = []
        for side in v.parts:
            if side == up:
                continue
            arms = []
            rest = side
            for w in self.sites:
                if not w.direct <= side:
                    continue
                top = next(d for d in w.parts if x in d)
                if any(z.direct<=side and z.direct<=top and
                       not any(x in e and w.direct<=e for e in z.parts) for z in self.sites):
                    continue
                arms.append(self.site(w,top))
                rest = rest & top
            arms.extend(free(i) for i in sorted(rest))
            assert sum(len(a.names) for a in arms) == len(side)
            children.append(self.interval(arms,x))
        names = self.names-up
        zero = lambda child: child.a/(1+child.a)
        head = sorted(v.direct)
        if v.small is None:
            site = node(C,head+[j.tree for j in children])
            if not up:
                return site
            if len(up)%2:
                return Arm(site,names,x,ONE,v.H)
            z = v.D*2**(len(head)-2)/prod(zero(j) for j in children)
        else:
            w = v.small
            zbig = 4*v.D/w
            tiny = [j for j in children if zero(j)==w]
            big = [j for j in children if zero(j)!=w]
            if tiny:
                site = node(C,head+[tiny[0].tree])
                if not up:
                    return node(C,head+[tiny[0].tree,node(P,[j.tree for j in big])])
                c = zbig/(1-zbig)
                S = 4/(4-w)
                product = prod(bias(j.a) for j in big)
                b = odds(bias(c)/product)
                A = odds(bias(S)*product)
                return Arm(node(P,[site]+[j.tree for j in big]),names,x,A,(1+A)/(1+S),A/(A+b))
            assert up
            site = node(C,head+[node(P,[j.tree for j in big])])
            z = w
        a = 1/(1-v.D/z)
        return Arm(site,names,x,a,ONE,(1-z)/(1-v.D))

    def recover(self):
        def same(i,j):
            i,j = sorted((i,j))
            d,u = self.pairs[i,j]
            return not d and u>F(1,2) and self.h(i,j)<1
        self.sites = [self.locate(frozenset(c)) for c in components(self.names,same) if len(c)>1]
        if self.sites:
            return self.site(self.pick(self.sites,key=lambda v:min(v.direct)),frozenset())
        up = self.pick(self.names)
        other = self.interval([free(i) for i in sorted(self.names-{up})],up)
        if len(self.names)==2:
            return node(P,[up,other.tree])
        t,arms = other.tree
        return node(t,[up,*arms])
