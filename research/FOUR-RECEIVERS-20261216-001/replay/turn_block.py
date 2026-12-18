"""Block engine: the requirement moved backwards to the collected cut, over
classes of whole births, composed through the collected lists.

Setting.  At the collected cut the four receiving issues U, P, Q, R are one
separate part whose missing words are exactly: every issue mixed and the
list of their parities in L (computed in turn_cut.py, checked from the seed
by the system of rules).  Every payment considered here uses names that
descend from those 24 names (or are born to such payments).  Group the
issues into blocks so that no payment joins two blocks.  Unrolling the
update (turn_lib.backward_missing) gives, for a word w on the living
descendants,

   w missing  <=>  for every block B: every extension of w_B back to the cut
                   keeps every issued word mixed and every cut six mixed,
                   and  prod_B S_B(w_B) is contained in L,

where S_B(w_B) is the set of sign tuples (parities of the block's cut sixes)
reached by the extensions of w_B.  The extension variables of different
blocks are independent, which is all this uses.  (Proof: the conjunction
over all extensions f = (f_B)_B splits as a conjunction over blocks of the
mixing conditions and one condition on the tuple of reached signs.)

Inside a block the table depends on each living remainder of one birth only
through its class (all zero, all one, mixed even, mixed odd); this is the
class lemma of review/internal.md, and every table here is also checked on
random representatives of every class (not only the canonical ones).

Legality uses the criterion "two missing words differ exactly on the pair",
equal to the definition (turn_check_small.py), with the paid names split
out of their groups as single letters.
"""
import itertools
import random
import numpy as np

ZERO, ONE, MEVEN, MODD = 0, 1, 2, 3
CLS_NAME = {ZERO: "zero", ONE: "one", MEVEN: "mixed even", MODD: "mixed odd"}


def realizable(n):
    if n == 1:
        return [ZERO, ONE]
    if n == 2:
        return [ZERO, ONE, MODD]
    return [ZERO, ONE, MEVEN, MODD]


def class_parity(c, n):
    if c == ZERO or c == MEVEN:
        return 0
    if c == MODD:
        return 1
    return n % 2


def class_count(n, c):
    if c in (ZERO, ONE):
        return 1
    if c == MEVEN:
        return (1 << (n - 1)) - 1 - (1 if n % 2 == 0 else 0)
    return (1 << (n - 1)) - (1 if n % 2 == 1 else 0)


def canonical(n, c):
    if c == ZERO:
        return [0] * n
    if c == ONE:
        return [1] * n
    if c == MEVEN:
        return [1, 1] + [0] * (n - 2)
    return [1] + [0] * (n - 1)


def random_rep(rng, n, c):
    while True:
        w = [rng.randint(0, 1) for _ in range(n)]
        s = sum(w)
        cc = ZERO if s == 0 else ONE if s == n else (MEVEN if s % 2 == 0 else MODD)
        if cc == c:
            return w


class Block:
    """issues: list of (label, six names) at the cut, in the order of the
    sign tuple; payments: list of (a, b, Y) made after the cut inside the
    block, in order."""

    def __init__(self, issues, payments, q=6):
        self.issues = [(lab, list(six)) for lab, six in issues]
        self.payments = [(a, b, list(Y)) for a, b, Y in payments]
        self.q = q
        living = []
        birth = {}
        for lab, six in self.issues:
            for x in six:
                living.append(x)
                birth[x] = ("cut", lab)
        for k, (a, b, Y) in enumerate(self.payments):
            assert a in living and b in living, (a, b)
            living.remove(a)
            living.remove(b)
            for y in Y:
                living.append(y)
                birth[y] = ("pay", k)
        self.living = living
        groups = {}
        for x in living:
            groups.setdefault(birth[x], []).append(x)
        self.groups = [sorted(v) for k, v in sorted(groups.items(), key=lambda kv: min(kv[1]))]
        full = set()
        for lab, six in self.issues:
            full.add(tuple(sorted(six)))
        for a, b, Y in self.payments:
            full.add(tuple(sorted(Y)))
        self.whole = [tuple(g) in full for g in self.groups]

    def labels(self):
        return [lab for lab, _ in self.issues]

    def _units(self, split):
        """units: groups with the split names taken out as single letters"""
        units = []
        for g, wh in zip(self.groups, self.whole):
            rest = [x for x in g if x not in split]
            sp = [x for x in g if x in split]
            for x in sp:
                units.append(([x], [ZERO, ONE], False))
            if rest:
                whole = wh and not sp
                opts = [MEVEN, MODD] if whole else realizable(len(rest))
                units.append((rest, opts, whole))
        return units

    def evaluate(self, split=(), rng=None, chunk=1 << 12):
        """Enumerate class tuples over the units.  Returns (units, tuples,
        ok, mask): tuples an int array (m, U) of classes, ok bool (m,),
        mask int (m,) the set of reached sign tuples (bit s for sign index s,
        s = sum sign_i << (k-1-i))."""
        units = self._units(split)
        opts = [u[1] for u in units]
        tuples = product_array(opts)
        m = tuples.shape[0]
        names = [x for u in units for x in u[0]]
        col = {x: k for k, x in enumerate(names)}
        words = np.zeros((m, len(names)), dtype=np.uint8)
        for j, (nm, op, wh) in enumerate(units):
            n = len(nm)
            for c in op:
                sel = tuples[:, j] == c
                if not sel.any():
                    continue
                if rng is None:
                    rep = canonical(n, c)
                    for t, x in enumerate(nm):
                        words[sel, col[x]] = rep[t]
                else:
                    idx = np.flatnonzero(sel)
                    for i in idx:
                        rep = random_rep(rng, n, c)
                        for t, x in enumerate(nm):
                            words[i, col[x]] = rep[t]
        ok = np.zeros(m, dtype=bool)
        mask = np.zeros(m, dtype=np.int64)
        for c0 in range(0, m, chunk):
            o, mk = self._backward(words[c0:c0 + chunk], names)
            ok[c0:c0 + chunk] = o
            mask[c0:c0 + chunk] = mk
        return units, tuples, ok, mask

    def _backward(self, words, names):
        n = len(self.payments)
        m = words.shape[0]
        F = 1 << n
        f = ((np.arange(F)[None, :] >> np.arange(n)[:, None]) & 1).astype(np.uint8)
        letters = {}
        for k, nm in enumerate(names):
            letters[nm] = np.broadcast_to(words[:, k:k + 1], (m, F))
        ok = np.ones((m, F), dtype=bool)
        for k in range(n - 1, -1, -1):
            a, b, Y = self.payments[k]
            par = np.zeros((m, F), dtype=np.uint8)
            allz = np.ones((m, F), dtype=bool)
            allo = np.ones((m, F), dtype=bool)
            for y in Y:
                v = letters[y]
                par = par ^ v
                allz &= (v == 0)
                allo &= (v == 1)
            ok &= ~(allz | allo)
            fa = np.broadcast_to(f[k][None, :], (m, F))
            letters[a] = fa
            letters[b] = fa ^ 1 ^ par
            for y in Y:
                del letters[y]
        sidx = np.zeros((m, F), dtype=np.int64)
        K = len(self.issues)
        for i, (lab, six) in enumerate(self.issues):
            par = np.zeros((m, F), dtype=np.uint8)
            allz = np.ones((m, F), dtype=bool)
            allo = np.ones((m, F), dtype=bool)
            for x in six:
                v = letters[x]
                par = par ^ v
                allz &= (v == 0)
                allo &= (v == 1)
            ok &= ~(allz | allo)
            sidx |= par.astype(np.int64) << (K - 1 - i)
        okw = ok.all(axis=1)
        bits = (np.int64(1) << sidx)
        mask = np.bitwise_or.reduce(bits, axis=1)
        return okw, mask


def product_array(opts):
    """cartesian product of option lists as an array, rows in lexicographic order"""
    radix = [len(o) for o in opts]
    m = 1
    for r in radix:
        m *= r
    out = np.empty((m, len(opts)), dtype=np.int8)
    rep = m
    for j, o in enumerate(opts):
        rep //= len(o)
        out[:, j] = np.tile(np.repeat(np.array(o, dtype=np.int8), rep), m // (rep * len(o)))
    return out


def mask_tuples(mask, K):
    return [tuple((s >> (K - 1 - i)) & 1 for i in range(K)) for s in range(1 << K) if (mask >> s) & 1]


class Composite:
    """Blocks composed through the list set L (tuples over all issue labels
    in `order`)."""

    def __init__(self, blocks, L, order=("U", "P", "Q", "R")):
        self.blocks = blocks
        self.L = set(tuple(x) for x in L)
        self.order = list(order)
        self.cache = {}

    def block_masks(self, i, split=()):
        key = (i, tuple(sorted(split)))
        if key not in self.cache:
            self.cache[key] = self.blocks[i].evaluate(split=split)
        return self.cache[key]

    def full(self, bi, tuples_by_block):
        """sign tuple over order from per-block tuples"""
        val = {}
        for b, t in zip(self.blocks, tuples_by_block):
            for lab, v in zip(b.labels(), t):
                val[lab] = v
        return tuple(val[lab] for lab in self.order)

    def feasible(self, masks):
        """masks: one reached mask per block; product contained in L?"""
        key = ("feasible", tuple(masks))
        if key in self.cache:
            return self.cache[key]
        sets = [mask_tuples(mk, len(b.issues)) for b, mk in zip(self.blocks, masks)]
        res = True
        for combo in itertools.product(*sets):
            if self.full(None, combo) not in self.L:
                res = False
                break
        self.cache[key] = res
        return res

    def ok_masks(self, i):
        units, tuples, ok, mask = self.block_masks(i)
        return sorted(set(int(x) for x in mask[ok]))

    def feasible_mask_combos(self):
        per = [self.ok_masks(i) for i in range(len(self.blocks))]
        out = []
        for combo in itertools.product(*per):
            if self.feasible(combo):
                out.append(combo)
        return out

    def nonempty(self):
        return len(self.feasible_mask_combos()) > 0

    def parity_lists(self, groupsets):
        """groupsets: list of lists of names (each a set whose total parity is
        read); every name must lie in one block and each set inside one
        block.  Returns the set of parity tuples over all missing words."""
        # per block: for each ok cell, mask and parity vector of the sets in it
        res = set()
        per_block = []
        for i, b in enumerate(self.blocks):
            units, tuples, ok, mask = self.block_masks(i)
            names_in = set(x for u in units for x in u[0])
            sel = [k for k, gs in enumerate(groupsets) if set(gs) <= names_in]
            for k, gs in enumerate(groupsets):
                assert set(gs) <= names_in or not (set(gs) & names_in), "set across blocks"
            # each set must be a union of whole units
            d = {}
            for row, o, mk in zip(tuples, ok, mask):
                if not o:
                    continue
                vec = []
                for k in sel:
                    gs = set(groupsets[k])
                    p = 0
                    for (nm, op, wh), c in zip(units, row):
                        if set(nm) <= gs:
                            p ^= class_parity(int(c), len(nm))
                        else:
                            assert not (set(nm) & gs), "set splits a unit"
                    vec.append(p)
                d.setdefault(int(mk), set()).add(tuple(vec))
            per_block.append((sel, d))
        for combo in self.feasible_mask_combos():
            parts = [per_block[i][1][combo[i]] for i in range(len(self.blocks))]
            for pick in itertools.product(*parts):
                out = [None] * len(groupsets)
                for i, vec in enumerate(pick):
                    for k, v in zip(per_block[i][0], vec):
                        out[k] = v
                res.add(tuple(out))
        return res

    def count_missing(self):
        """number of missing words of the composed table"""
        tot = 0
        per = []
        for i, b in enumerate(self.blocks):
            units, tuples, ok, mask = self.block_masks(i)
            d = {}
            for row, o, mk in zip(tuples, ok, mask):
                if not o:
                    continue
                c = 1
                for (nm, op, wh), cl in zip(units, row):
                    c *= class_count(len(nm), int(cl)) if len(nm) > 1 else 1
                d[int(mk)] = d.get(int(mk), 0) + c
            per.append(d)
        for combo in self.feasible_mask_combos():
            c = 1
            for i, mk in enumerate(combo):
                c *= per[i][mk]
            tot += c
        return tot

    # ---------------------------------------------------- legality
    def _flip_pairs(self, i, split):
        """set of (mask, mask') over ok cells whose split letters, all
        flipped, give an ok cell (vectorized: rows are in the order of
        itertools.product, so flipping a split letter moves the row index
        by that unit's stride)"""
        units, tuples, ok, mask = self.block_masks(i, split)
        key = (i, tuple(sorted(split)), "flip")
        if key in self.cache:
            return self.cache[key]
        radix = [len(u[1]) for u in units]
        strides = [1] * len(units)
        for j in range(len(units) - 2, -1, -1):
            strides[j] = strides[j + 1] * radix[j + 1]
        m = tuples.shape[0]
        k = np.arange(m, dtype=np.int64)
        k2 = k.copy()
        for j, u in enumerate(units):
            if len(u[0]) == 1 and u[0][0] in split and u[1] == [ZERO, ONE]:
                idx = tuples[:, j].astype(np.int64)      # ZERO=0, ONE=1 = option index
                k2 += strides[j] * (1 - 2 * idx)
        good = ok & ok[k2]
        pairs = np.stack([mask[good], mask[k2[good]]], axis=1)
        out = set((int(a), int(b)) for a, b in np.unique(pairs, axis=0)) if pairs.size else set()
        self.cache[key] = out
        return out

    def _flip_pairs_slow(self, i, split):
        """reference implementation of _flip_pairs"""
        units, tuples, ok, mask = self.block_masks(i, split)
        sp_idx = [j for j, u in enumerate(units) if len(u[0]) == 1 and u[0][0] in split and u[1] == [ZERO, ONE]]
        index = {tuple(int(v) for v in row): k for k, row in enumerate(tuples)}
        out = set()
        for k, row in enumerate(tuples):
            if not ok[k]:
                continue
            r2 = list(int(v) for v in row)
            for j in sp_idx:
                r2[j] = 1 - r2[j]
            k2 = index[tuple(r2)]
            if ok[k2]:
                out.add((int(mask[k]), int(mask[k2])))
        return out

    def legal(self, a, b):
        ba = self.block_of(a)
        bb = self.block_of(b)
        others = [i for i in range(len(self.blocks)) if i not in (ba, bb)]
        other_masks = [self.ok_masks(i) for i in others]
        if ba == bb:
            fp = self._flip_pairs(ba, (a, b))
            for (m1, m2) in fp:
                for om in itertools.product(*other_masks):
                    c1 = [None] * len(self.blocks)
                    c2 = [None] * len(self.blocks)
                    c1[ba], c2[ba] = m1, m2
                    for i, mk in zip(others, om):
                        c1[i] = c2[i] = mk
                    if self.feasible(c1) and self.feasible(c2):
                        return True
            return False
        fa = self._flip_pairs(ba, (a,))
        fb = self._flip_pairs(bb, (b,))
        for (a1, a2) in fa:
            for (b1, b2) in fb:
                for om in itertools.product(*other_masks):
                    c1 = [None] * len(self.blocks)
                    c2 = [None] * len(self.blocks)
                    c1[ba], c2[ba] = a1, a2
                    c1[bb], c2[bb] = b1, b2
                    for i, mk in zip(others, om):
                        c1[i] = c2[i] = mk
                    if self.feasible(c1) and self.feasible(c2):
                        return True
        return False

    def block_of(self, x):
        for i, b in enumerate(self.blocks):
            if x in b.living:
                return i
        raise KeyError(x)

    def groups(self):
        out = []
        for i, b in enumerate(self.blocks):
            for g in b.groups:
                out.append((i, g))
        return out

    def menu(self):
        """legal pairs by groups (names of one group are interchangeable);
        returns legal dict over (group index, group index) and degrees"""
        G = self.groups()
        legal = {}
        for x in range(len(G)):
            for y in range(x, len(G)):
                gx, gy = G[x][1], G[y][1]
                if x == y:
                    if len(gx) < 2:
                        continue
                    legal[(x, y)] = self.legal(gx[0], gx[1])
                else:
                    legal[(x, y)] = self.legal(gx[0], gy[0])
        deg = {}
        for x in range(len(G)):
            d = 0
            for y in range(len(G)):
                key = (min(x, y), max(x, y))
                if legal.get(key, False):
                    d += len(G[y][1]) - (1 if x == y else 0)
            for nm in G[x][1]:
                deg[nm] = d
        return G, legal, deg

    def parts(self, G, legal):
        parent = list(range(len(G)))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        for (x, y), v in legal.items():
            if v and x != y:
                parent[find(x)] = find(y)
        comp = {}
        for x in range(len(G)):
            comp.setdefault(find(x), []).extend(G[x][1])
        return sorted((sorted(c) for c in comp.values()), key=lambda c: c[0])


def check_class_lemma(block, rng, reps=2):
    """the table at canonical representatives equals the table at random
    representatives of every class tuple"""
    u0, t0, ok0, m0 = block.evaluate()
    bad = 0
    for r in range(reps):
        u1, t1, ok1, m1 = block.evaluate(rng=rng)
        bad += int((ok0 != ok1).sum()) + int(((m0 != m1) & ok0).sum())
    return bad


class JoinedBlock:
    """Two issues' lineages joined by one payment (a, b, N), a in the first
    lineage and b in the second, with N not paid afterwards and every other
    payment inside one lineage.  Going backwards, the joining payment sets
    a = f and b = f + 1 + parity(N) and asks N mixed; each lineage is then
    an ordinary block in which a (resp. b) is a living input letter.  So the
    joined table is computed from the two lineage tables (exact; the same
    unrolled formula, with the joining payment's variable taken first).
    Same interface as Block."""

    def __init__(self, blk_u, blk_p, a, b, N):
        self.sub = (blk_u, blk_p)
        self.a, self.b, self.N = a, b, list(N)
        assert a in blk_u.living and b in blk_p.living
        self.issues = blk_u.issues + blk_p.issues
        self.payments = blk_u.payments + blk_p.payments + [(a, b, list(N))]
        self.living = [x for x in blk_u.living if x != a] + [x for x in blk_p.living if x != b] + list(N)
        gu = [[x for x in g if x != a] for g in blk_u.groups]
        gp = [[x for x in g if x != b] for g in blk_p.groups]
        self.groups = sorted([g for g in gu + gp if g] + [sorted(N)], key=lambda g: g[0])

    def labels(self):
        return [lab for lab, _ in self.issues]

    @staticmethod
    def _split_rows(units, tuples, ok, mask, x):
        """arrays OK[rest, letter], MASK[rest, letter] with x's unit removed"""
        jx = [j for j, u in enumerate(units) if u[0] == [x]][0]
        radix = [len(u[1]) for u in units]
        stride = 1
        for j in range(len(units) - 1, jx, -1):
            stride *= radix[j]
        m = tuples.shape[0]
        r = np.arange(m, dtype=np.int64)
        val = (r // stride) % 2
        rest = (r // (stride * 2)) * stride + (r % stride)
        nrest = m // 2
        OK = np.zeros((nrest, 2), dtype=bool)
        MK = np.zeros((nrest, 2), dtype=np.int64)
        OK[rest, val] = ok
        MK[rest, val] = mask
        rest_units = [u for j, u in enumerate(units) if j != jx]
        return rest_units, OK, MK

    def evaluate(self, split=(), rng=None, chunk=None):
        bu, bp = self.sub
        su = tuple(sorted(set([self.a]) | (set(split) & set(bu.living))))
        sp = tuple(sorted(set([self.b]) | (set(split) & set(bp.living))))
        uu, ut, uok, umask = bu.evaluate(split=su, rng=rng)
        pu, pt, pok, pmask = bp.evaluate(split=sp, rng=rng)
        ru, OKU, MU = self._split_rows(uu, ut, uok, umask, self.a)
        rp, OKP, MP = self._split_rows(pu, pt, pok, pmask, self.b)
        # units of N
        spN = [x for x in self.N if x in split]
        restN = [x for x in self.N if x not in split]
        nunits = [([x], [ZERO, ONE], False) for x in spN]
        if restN:
            nunits.append((restN, [MEVEN, MODD] if not spN else realizable(len(restN)), not spN))
        ncombo = list(itertools.product(*[u[1] for u in nunits]))
        parN = np.zeros(len(ncombo), dtype=np.int64)
        mixN = np.zeros(len(ncombo), dtype=bool)
        for i, cmb in enumerate(ncombo):
            letters = []
            p = 0
            const = None
            mixed = False
            for (nm, op, wh), c in zip(nunits, cmb):
                if len(nm) == 1 and op == [ZERO, ONE]:
                    v = int(c)
                    p ^= v
                    if const is None:
                        const = v
                    elif const != v:
                        mixed = True
                else:
                    p ^= class_parity(int(c), len(nm))
                    if c in (MEVEN, MODD):
                        mixed = True
                    else:
                        v = 0 if c == ZERO else 1
                        if const is None:
                            const = v
                        elif const != v:
                            mixed = True
            parN[i] = p
            mixN[i] = mixed
        # joint sign mask from the two one-issue masks
        comb = np.zeros((4, 4), dtype=np.int64)
        for mu in range(4):
            for mp in range(4):
                v = 0
                for su_ in (0, 1):
                    for sp_ in (0, 1):
                        if (mu >> su_) & 1 and (mp >> sp_) & 1:
                            v |= 1 << ((su_ << 1) | sp_)
                comb[mu, mp] = v
        nu, np_, nn = OKU.shape[0], OKP.shape[0], len(ncombo)
        ok = np.broadcast_to(mixN[None, None, :], (nu, np_, nn)).copy()
        mask = np.zeros((nu, np_, nn), dtype=np.int64)
        for f in (0, 1):
            av = f
            bv = (f ^ 1 ^ parN) % 2                       # (nn,)
            oku = OKU[:, av][:, None, None]
            okp = OKP[:, bv][None, :, :]                   # (np_, nn)
            ok &= oku & okp
            mu = MU[:, av][:, None, None]
            mp = MP[:, bv][None, :, :]
            mask |= comb[np.broadcast_to(mu, (nu, np_, nn)) & 3, np.broadcast_to(mp, (nu, np_, nn)) & 3]
        units = ru + rp + nunits
        tuples = product_array([u[1] for u in units])
        return units, tuples, ok.reshape(-1), mask.reshape(-1)
