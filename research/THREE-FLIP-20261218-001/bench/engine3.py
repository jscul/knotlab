"""THREE-FLIP-20261218-001: incremental engine for the variant law under the odd rule, with syndrome classes.

The variant law (THIRD-KNOT-20261218-001, cap three by default): knot 0 (the seed) holds names 1..8; birth k on two
available names x, y makes knot k holding x, y and the fresh names 9+6(k-1) .. 9+6(k-1)+5.  A name is available while it
has fewer than `cap` holders and spent at `cap`.

Syndrome classes.  Under the odd rule a name x has the syndrome class of its holder vector chi(H(x)) in the quotient
Q = F2^K / R, R the span of the spent names' holder vectors (the literature's cokernel of the incidence matrix).  Two
available names have equal syndromes exactly when their keys below are equal; s(x) = 0 exactly when key(x) = 0
(FLIP-MENU's homology check).

Keys.  Every available name carries the canonical remainder of chi(H(x)) modulo R: the unique element of its coset that
is zero at every pivot position.  Pivots are chosen as follows when R grows by a new (canonical, nonzero) vector r: the
pivot is the highest set bit of r.  Every key with that bit set is replaced by key ^ r.  This keeps all keys canonical.
No key of an old knot is ever needed, because a birth only ever adds the newborn knot k as a holder, and bit k is never
a pivot before birth k.

Within one birth on x (old key a) and y (old key b):
  - the fresh names get key e_k; x and y get a ^ e_k and b ^ e_k;
  - if x is spent: r = a ^ e_k (pivot k; only keys holding bit k move: the fresh names to a, y to a ^ b);
  - if y is spent: r = its current key; when x was spent too that is a ^ b (pivot below k; every class is scanned),
    otherwise b ^ e_k (pivot k).
So the number of independent checks c = K - rank rises by one (no name spent), stays (one), or, when both are spent with
a != b, falls by one; only that last case can merge two old classes (the advisor's hand account; tested along the tapes).

Classes are objects (key, set of names); merges move the smaller set into the larger.

Menus (all read from keys; FLIP-MENU's Lemma F1 and the referee's three-name check):
  F  : key(x) = key(y) != 0
  T  : key(x), key(y) nonzero and different, and some available z has key(z) = key(x) ^ key(y)
  Tn : (scaffold, minimality dropped) some available z not in {x, y} has key(z) = key(x) ^ key(y)
Arms: 'FT' = F or T;  'TF' = T alone, with F used only when T is empty (each such birth counted);  'F' = F alone;
'FTn' = F or Tn;  'TnF' = Tn alone, F when Tn is empty;  'blind' = every pair of distinct available names.
"""
import random
from bisect import bisect_left


class Cls:
    __slots__ = ('key', 'names')

    def __init__(self, key, names):
        self.key = key
        self.names = names


class Engine:
    def __init__(self, cap=3):
        self.cap = cap
        self.K = 1
        self.holders = {}
        self.origin = {}
        self.cls_of = {}          # available name -> Cls
        self.cls = {}             # key -> Cls (nonempty classes only)
        self.live = []            # sorted available names
        self.adj = [set()]        # knot graph: knots joined when they share a name with two or more holders
        self.rank = 0
        self.next_name = 9
        self._bn = set()
        c = Cls(1, set(range(1, 9)))
        self.cls[1] = c
        for n in range(1, 9):
            self.holders[n] = [0]
            self.origin[n] = 0
            self.cls_of[n] = c
            self.live.append(n)

    # ------------------------------------------------------------------ basic queries
    def key(self, n):
        return self.cls_of[n].key

    def c(self):
        return self.K - self.rank

    def n_classes(self, nonzero=True):
        return len(self.cls) - (1 if (nonzero and 0 in self.cls) else 0)

    def n_zero(self):
        z = self.cls.get(0)
        return len(z.names) if z else 0

    # ------------------------------------------------------------------ class bookkeeping
    def _remove_name(self, n):
        c = self.cls_of.pop(n)
        c.names.discard(n)
        if not c.names:
            del self.cls[c.key]

    def _add_name(self, n, key):
        c = self.cls.get(key)
        if c is None:
            c = Cls(key, set())
            self.cls[key] = c
        c.names.add(n)
        self.cls_of[n] = c

    def _rekey(self, c, newkey, stats):
        """Class c (already removed from self.cls) takes key newkey; merge if that key is taken."""
        d = self.cls.get(newkey)
        if d is None:
            c.key = newkey
            self.cls[newkey] = c
            return
        stats['merges'] += 1
        bn = self._bn
        if len(c.names) > len(c.names & bn) and len(d.names) > len(d.names & bn):
            stats['merges_old'] += 1
        if newkey == 0:
            stats['closed'] += len(c.names)
        big, small = (d, c) if len(d.names) >= len(c.names) else (c, d)
        for n in small.names:
            self.cls_of[n] = big
        big.names |= small.names
        big.key = newkey
        self.cls[newkey] = big

    def _divide(self, r, candidates, stats):
        """Add the canonical nonzero vector r to R.  Pivot: its highest bit.  candidates: the keys that may hold the
        pivot bit (None: scan every class)."""
        p = r.bit_length() - 1
        mask = 1 << p
        keys = list(self.cls.keys()) if candidates is None else [k for k in set(candidates) if k in self.cls]
        moved = []
        for u in keys:
            if u & mask:
                moved.append(self.cls.pop(u))
        for c in moved:
            nk = c.key ^ r
            if nk == 0 and 0 not in self.cls:
                stats['closed'] += len(c.names)
            self._rekey(c, nk, stats)
        self.rank += 1
        stats['rank_up'] += 1
        return p

    # ------------------------------------------------------------------ birth
    def birth(self, x, y):
        """Birth on available x != y.  Returns a stats dict for the birth."""
        assert x != y
        k = self.K
        ek = 1 << k
        a = self.key(x)
        b = self.key(y)
        stats = dict(a_zero=(a == 0), b_zero=(b == 0), same=(a == b), merges=0, merges_old=0, closed=0, rank_up=0, spent=0,
                     full_scan=False, ox=self.origin[x], oy=self.origin[y], hx=len(self.holders[x]),
                     hy=len(self.holders[y]), nx=self.holders[x][-1], ny=self.holders[y][-1])
        self._remove_name(x)
        self._remove_name(y)
        self.adj.append(set())
        for v in (x, y):
            for h in self.holders[v]:
                if h != k:
                    self.adj[k].add(h)
                    self.adj[h].add(k)
            self.holders[v].append(k)
        first = self.next_name
        fresh = list(range(first, first + 6))
        self.next_name = first + 6
        self._bn = set(fresh) | {x, y}
        for f in fresh:
            self.holders[f] = [k]
            self.origin[f] = k
            self._add_name(f, ek)
            self.live.append(f)
        sx = len(self.holders[x]) >= self.cap
        sy = len(self.holders[y]) >= self.cap
        kx = a ^ ek
        ky = b ^ ek
        if not sx:
            self._add_name(x, kx)
        if not sy:
            self._add_name(y, ky)
        self.K = k + 1
        # relations
        if sx:
            stats['spent'] += 1
            self._divide(kx, [ek, ky], stats)       # pivot k: fresh -> a, y -> a ^ b
            ky = ky ^ kx if (ky & ek) else ky
        if sy:
            stats['spent'] += 1
            r = ky
            if r != 0:
                if r & ek:
                    self._divide(r, [ek, kx], stats)
                else:
                    stats['full_scan'] = True
                    self._divide(r, None, stats)
        for v, s in ((x, sx), (y, sy)):
            if s:
                i = bisect_left(self.live, v)
                del self.live[i]
        return stats

    # ------------------------------------------------------------------ menus
    def F_ok(self, x, y):
        kx = self.cls_of[x].key
        return kx != 0 and kx == self.cls_of[y].key

    def T_ok(self, x, y):
        kx = self.cls_of[x].key
        ky = self.cls_of[y].key
        return kx != 0 and ky != 0 and kx != ky and (kx ^ ky) in self.cls

    def Tn_ok(self, x, y):
        kx = self.cls_of[x].key
        ky = self.cls_of[y].key
        z = self.cls.get(kx ^ ky)
        if z is None:
            return False
        m = len(z.names) - (x in z.names) - (y in z.names)
        return m > 0

    def T_adj_classes(self, a):
        """Keys b of classes whose names meet a name of class a under T."""
        if a == 0:
            return []
        cl = self.cls
        return [b for b in cl if b != 0 and b != a and (a ^ b) in cl]

    def T_active(self, a):
        if a == 0:
            return False
        cl = self.cls
        for b in cl:
            if b != 0 and b != a and (a ^ b) in cl:
                return True
        return False

    def T_nonempty(self):
        for a in self.cls:
            if self.T_active(a):
                return True
        return False

    def Tn_adj(self, x):
        """Names meeting x under Tn (minimality dropped)."""
        a = self.cls_of[x].key
        out = []
        for b, c in self.cls.items():
            z = self.cls.get(a ^ b)
            if z is None:
                continue
            for y in c.names:
                if y == x:
                    continue
                m = len(z.names) - (x in z.names) - (y in z.names)
                if m > 0:
                    out.append(y)
        return out

    def Tn_nonempty(self):
        """Tn is nonempty iff some x != y have a third name z with key(z) = key(x) ^ key(y)."""
        cl = self.cls
        z0 = len(cl[0].names) if 0 in cl else 0
        if z0 >= 3:
            return True
        if z0 >= 1:
            for b, c in cl.items():
                if b != 0 and len(c.names) >= 2:
                    return True
        for a in cl:
            if self.T_active(a):
                return True
        return False

    def adj_names(self, x, menu):
        """Sorted list of x's partners under menu ('F', 'T', 'FT', 'Tn', 'FTn')."""
        a = self.cls_of[x].key
        out = set()
        if 'F' in menu and a != 0:
            out |= self.cls_of[x].names
            out.discard(x)
        if 'Tn' in menu:
            out |= set(self.Tn_adj(x))
        elif 'T' in menu:
            for b in self.T_adj_classes(a):
                out |= self.cls[b].names
        return sorted(out)


# ---------------------------------------------------------------------- draws

class Drawer:
    """Draws for one tape.  mode 'exact': the referee's random calls (rng.choice on sorted lists); mode 'reject': the
    same law by rejection.  menu: 'FT', 'TF' (T alone, F when T empty), 'F', 'FTn', 'TnF', 'blind'.
    draw: 'named' (a name uniformly among names with a partner, then a partner uniformly), 'pair' (a pair uniformly
    among allowed pairs) or 'witness' (as 'named', the partner weighted by the number of flips containing x and it)."""

    def __init__(self, eng, menu, seed, mode='reject', draw='named'):
        self.e = eng
        self.menu = menu
        self.rng = random.Random(seed)
        self.mode = mode
        self.draw = draw
        self.fallback_F = 0      # births where T (or Tn) was empty and F was used

    def current_menu(self):
        """The menu in force at this state (for 'TF'/'TnF' it depends on whether T is empty)."""
        m = self.menu
        if m == 'TF':
            return 'T' if self.e.T_nonempty() else 'F'
        if m == 'TnF':
            return 'Tn' if self.e.Tn_nonempty() else 'F'
        return m

    def ok(self, menu, x, y):
        e = self.e
        if menu == 'F':
            return e.F_ok(x, y)
        if menu == 'T':
            return e.T_ok(x, y)
        if menu == 'FT':
            return e.F_ok(x, y) or e.T_ok(x, y)
        if menu == 'Tn':
            return e.Tn_ok(x, y)
        if menu == 'FTn':
            return e.F_ok(x, y) or e.Tn_ok(x, y)
        raise ValueError(menu)

    def next_pair(self):
        e = self.e
        if self.menu == 'blind':
            live = e.live
            L = len(live)
            rb = self.rng._randbelow
            ix = rb(L)
            j = rb(L - 1)
            return live[ix], live[j if j < ix else j + 1], 'B'
        if self.mode == 'exact':
            return self._exact()
        if self.draw == 'pair':
            return self._pair_reject()
        if self.draw == 'witness':
            return self._named_reject(witness=True)
        return self._named_reject()

    def _source(self, x, y):
        return 'F' if self.e.F_ok(x, y) else 'T'

    # exact: the referee's calls
    def _exact(self):
        e = self.e
        menu = self.current_menu()
        if menu != self.menu and self.menu in ('TF', 'TnF'):
            if menu == 'F':
                self.fallback_F += 1
        elig = []
        for n in e.live:
            if e.adj_names(n, menu):
                elig.append(n)
        if not elig:
            return None
        x = self.rng.choice(elig)
        y = self.rng.choice(e.adj_names(x, menu))
        return x, y, self._source(x, y)

    # rejection: the named draw's law
    def _pick_partner(self, x, menu, part, witness):
        """A partner of x: uniformly (the named draw), or (witness) in proportion to the number of flips that contain x
        and it: 1 for an F partner, |class [x] + [y]| for a T partner, so that every three-name flip containing x counts
        once."""
        if not witness:
            return part[self.rng._randbelow(len(part))]
        e = self.e
        a = e.cls_of[x].key
        w = []
        for y in part:
            b = e.cls_of[y].key
            if b == a:
                w.append(1)
            else:
                w.append(len(e.cls[a ^ b].names))
        tot = sum(w)
        r = self.rng._randbelow(tot)
        for y, wy in zip(part, w):
            if r < wy:
                return y
            r -= wy
        raise RuntimeError

    def _named_reject(self, witness=False):
        e = self.e
        rng = self.rng
        live = e.live
        menu = self.menu
        if menu in ('TF', 'TnF'):
            menu = 'T' if menu == 'TF' else 'Tn'
            fall = 'F'
        else:
            fall = None
        tries = 0
        while True:
            L = len(live)
            x = live[rng._randbelow(L)]
            a = e.cls_of[x].key
            tries += 1
            if a != 0 or menu in ('Tn', 'FTn'):
                part = e.adj_names(x, menu)
                if part:
                    y = self._pick_partner(x, menu, part, witness)
                    return x, y, self._source(x, y)
            if tries >= 200:
                # explicit eligible list (rare): also decides emptiness
                elig = [n for n in live if e.adj_names(n, menu)]
                if elig:
                    x = elig[rng._randbelow(len(elig))]
                    part = e.adj_names(x, menu)
                    y = self._pick_partner(x, menu, part, witness)
                    return x, y, self._source(x, y)
                if fall is None:
                    return None
                self.fallback_F += 1
                menu = fall
                fall = None
                tries = 0

    # rejection: a pair uniformly among allowed pairs
    def _pair_reject(self):
        e = self.e
        rng = self.rng
        live = e.live
        menu = self.menu
        if menu in ('TF', 'TnF'):
            base = 'T' if menu == 'TF' else 'Tn'
            nonempty = e.T_nonempty() if base == 'T' else e.Tn_nonempty()
            if nonempty:
                menu = base
            else:
                self.fallback_F += 1
                menu = 'F'
        tries = 0
        while True:
            L = len(live)
            ix = rng._randbelow(L)
            j = rng._randbelow(L - 1)
            x = live[ix]
            y = live[j if j < ix else j + 1]
            tries += 1
            if self.ok(menu, x, y):
                return x, y, self._source(x, y)
            if tries > 50 * L * L:
                return None


# ---------------------------------------------------------------------- steps apart

def steps(adj, A, B):
    """Least number of steps in the knot graph from a knot of A to a knot of B (0 when they share one); -1 if none."""
    A = set(A)
    B = set(B)
    if A & B:
        return 0
    da = {u: 0 for u in A}
    db = {u: 0 for u in B}
    fa = list(A)
    fb = list(B)
    la = lb = 0
    while fa and fb:
        if len(fa) <= len(fb):
            la += 1
            nf = []
            for u in fa:
                for w in adj[u]:
                    if w in db:
                        return la + lb
                    if w not in da:
                        da[w] = la
                        nf.append(w)
            fa = nf
        else:
            lb += 1
            nf = []
            for u in fb:
                for w in adj[u]:
                    if w in da:
                        return la + lb
                    if w not in db:
                        db[w] = lb
                        nf.append(w)
            fb = nf
    return -1
