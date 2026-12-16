"""Independent referee's implementation of the eight-name law (q = 6), written from the
definitions only.

State: living names grouped by birth (the seed remainder is one group, every issue's
living remainder is one group).  The missing set H is invariant under permutations inside
each group, so H is stored as a set of weight tuples, one weight per group: a word is
missing exactly when its tuple of group weights is in H.

Payment of payers i, j (groups a, b): the fresh six y and an assignment s of the other
names give a missing word (s, y) exactly when y is mixed and (s, p) is missing for both
payer fillings p of parity 1 + parity(y).  Legal exactly when the new missing set is
nonempty.  All probabilities are exact Fractions.
"""
from fractions import Fraction as Q
from itertools import combinations

Q6 = 6  # fresh names per payment


class State:
    __slots__ = ("groups", "labels", "H", "nxt")

    def __init__(self, groups, labels, H, nxt):
        self.groups = groups      # tuple of tuples of living names
        self.labels = labels      # tuple: 0 for the seed group, k for the k-th issue
        self.H = H                # frozenset of weight tuples
        self.nxt = nxt            # next fresh name

    def where(self, name):
        for g, names in enumerate(self.groups):
            if name in names:
                return g
        raise KeyError(name)

    def names(self):
        return [x for g in self.groups for x in g]

    def nwords(self):
        from math import comb
        tot = 0
        for w in self.H:
            p = 1
            for g, k in zip(self.groups, w):
                p *= comb(len(g), k)
            tot += p
        return tot


def seed(n=8, missing=(2, 4, 6)):
    return State((tuple(range(1, n + 1)),), (0,), frozenset((k,) for k in missing), n + 1)


def pay(st, i, j, check=False):
    """Return the state after paying (i, j); its H is empty when the payment is illegal."""
    a, b = st.where(i), st.where(j)
    sizes = [len(g) for g in st.groups]
    avail = {}
    if a != b:
        for w in st.H:
            for pi in (0, 1):
                ra = w[a] - pi
                if ra < 0 or ra > sizes[a] - 1:
                    continue
                for pj in (0, 1):
                    rb = w[b] - pj
                    if rb < 0 or rb > sizes[b] - 1:
                        continue
                    r = list(w); r[a] = ra; r[b] = rb
                    avail.setdefault(tuple(r), set()).add((pi, pj))
    else:
        for w in st.H:
            for pi in (0, 1):
                for pj in (0, 1):
                    ra = w[a] - pi - pj
                    if ra < 0 or ra > sizes[a] - 2:
                        continue
                    r = list(w); r[a] = ra
                    avail.setdefault(tuple(r), set()).add((pi, pj))
    newH = set()
    for r, f in avail.items():
        cls = None
        if (0, 0) in f and (1, 1) in f:
            cls = 0
        if (0, 1) in f and (1, 0) in f:
            assert cls is None, "both payer classes missing: K2 violated"
            cls = 1
        if cls is None:
            continue
        # payer fillings of parity cls require fresh parity 1 + cls
        fres = (1, 3, 5) if cls == 0 else (2, 4)
        for fw in fres:
            newH.add(r + (fw,))
    # remove the payers from their groups, drop empty groups
    groups = [list(g) for g in st.groups]
    groups[a].remove(i)
    groups[b].remove(j)
    keep = [g for g in range(len(groups)) if groups[g]]
    fresh = tuple(range(st.nxt, st.nxt + Q6))
    ngroups = tuple(tuple(groups[g]) for g in keep) + (fresh,)
    nlabels = tuple(st.labels[g] for g in keep) + (max(st.labels) + 1,)
    # drop coordinates of empty groups (their weight is 0)
    dropped = [g for g in range(len(groups)) if not groups[g]]
    if dropped:
        H2 = set()
        for t in newH:
            assert all(t[g] == 0 for g in dropped)
            H2.add(tuple(t[g] for g in keep) + (t[-1],))
        newH = H2
    out = State(ngroups, nlabels, frozenset(newH), st.nxt + Q6)
    if check:
        assert k2(out)
    return out


def k2(st):
    """Full one-letter erasures: no two missing words differ at exactly one name."""
    for w in st.H:
        for a in range(len(w)):
            v = list(w); v[a] += 1
            if tuple(v) in st.H:
                return False
    return True


def legal_groups(st, a, b):
    """Is a pair with one payer in group a and one in group b legal? (a == b: two names of a)."""
    sizes = [len(g) for g in st.groups]
    H = st.H
    if a == b:
        if sizes[a] < 2:
            return False
        for w in H:
            if 1 <= w[a] <= sizes[a] - 1:
                return True
            v = list(w); v[a] += 2
            if tuple(v) in H:
                return True
        return False
    for w in H:
        for da in (1, -1):
            for db in (1, -1):
                v = list(w); v[a] += da; v[b] += db
                if 0 <= v[a] <= sizes[a] and 0 <= v[b] <= sizes[b] and tuple(v) in H:
                    return True
    return False


def menu(st):
    """Degrees of every living name, the eligible count and the legal group pairs."""
    G = len(st.groups)
    sizes = [len(g) for g in st.groups]
    L = {}
    for a in range(G):
        for b in range(a, G):
            L[(a, b)] = L[(b, a)] = legal_groups(st, a, b)
    deg = {}
    for a in range(G):
        d = sum(sizes[b] - (1 if a == b else 0) for b in range(G) if L[(a, b)])
        for x in st.groups[a]:
            deg[x] = d
    N = sum(1 for x in deg if deg[x] > 0)
    offers = 0
    for a in range(G):
        for b in range(a, G):
            if L[(a, b)]:
                offers += sizes[a] * (sizes[a] - 1) // 2 if a == b else sizes[a] * sizes[b]
    return deg, N, L, offers


def price(st, i, j, m=None):
    """Probability that the next free draw pays the unordered pair (i, j):
    uniform eligible first name, then uniform legal partner."""
    if m is None:
        m = menu(st)
    deg, N, L, _ = m
    a, b = st.where(i), st.where(j)
    if not L[(a, b)]:
        return Q(0)
    return Q(1, N) * (Q(1, deg[i]) + Q(1, deg[j]))


def route(st, pairs, check=False):
    """Pay a list of pairs in order; return final state and the list of named prices."""
    prices = []
    for (i, j) in pairs:
        m = menu(st)
        p = price(st, i, j, m)
        prices.append(p)
        nst = pay(st, i, j, check)
        if not nst.H:
            assert p == 0
            return nst, prices
        assert p > 0
        st = nst
    return st, prices


def parities_of(st, g):
    """Set of parities attained by group g over all missing words."""
    return {w[g] % 2 for w in st.H}
