"""Literal check of the class representation of four_law.py.

A literal state is the full table of missing words over all living names
(a boolean array of length 2^n, bit k of the index = letter of the k-th
living name).  The payment update is applied word by word from the
definition: (s, y) missing after iff y mixed and (s, p) missing for both
payer fillings p of parity 1 + parity(y).  Legal pairs are found from the
definition (some missing word after) and compared with the equivalent test
"two missing words differ exactly on that pair".

Checks, for the common opening of both histories (first five payments, up
to 28 living names) and for random legal schedules from the seed with a
fixed seed of the random generator: the literal table equals the class
table expanded to words, the menus agree (legal pairs by the definition,
by the two-missing-words test and by the class engine), and full one-letter
erasures hold.  (The literal finest decomposition, `parts`, is exponential
when names are pairwise independent and is not run.)
"""
import random
import sys
import time
import json
import numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import four_law as L  # noqa: E402


class Literal:
    def __init__(self, q=6, seed=8):
        self.q = q
        self.names = list(range(1, seed + 1))
        n = seed
        idx = np.arange(1 << n, dtype=np.int64)
        w = np.zeros(1 << n, dtype=np.int64)
        for k in range(n):
            w += (idx >> k) & 1
        self.H = (w % 2 == 0) & (w != 0) & (w != n)
        self.next = seed + 1

    def update(self, a, b):
        names = self.names
        n = len(names)
        ia, ib = names.index(a), names.index(b)
        rest = [k for k in range(n) if k not in (ia, ib)]
        H = self.H.reshape((2,) * n)          # axis j <-> bit (n-1-j)
        ax = lambda k: n - 1 - k
        Hm = np.moveaxis(H, [ax(ia), ax(ib)], [n - 2, n - 1])
        # Hm[..., pa, pb], remaining axes correspond to rest bits in order of descending k
        both_odd = Hm[..., 0, 1] & Hm[..., 1, 0]   # fillings of parity 1
        both_even = Hm[..., 0, 0] & Hm[..., 1, 1]  # fillings of parity 0
        q = self.q
        yw = np.array([bin(v).count("1") for v in range(1 << q)])
        mixed = (yw != 0) & (yw != q)
        # new name order: rest (in old order) then fresh names
        # remaining axes of Hm are in descending k order of `rest`
        r = len(rest)
        S1 = both_odd.reshape(1 << r) if r else both_odd.reshape(1)
        S0 = both_even.reshape(1 << r) if r else both_even.reshape(1)
        # index of S: bits of rest in descending order -> rest position r-1-j
        # build new table: index = sum rest bits at positions 0..r-1 (rest order) + fresh bits at r..r+q-1
        # S's flat index already has rest[ r-1 ] as most significant? axis order descending k:
        # first axis = largest original k among rest -> most significant bit.  Since rest is
        # ascending in k, most significant = rest[-1] -> position r-1.  So flat S index has
        # rest[j] at bit j.  Good.
        newH = np.zeros((1 << q, 1 << r), dtype=bool)
        for y in range(1 << q):
            if not mixed[y]:
                continue
            newH[y] = S1 if yw[y] % 2 == 0 else S0
        newH = newH.reshape(1 << (q + r))
        fresh = list(range(self.next, self.next + q))
        return [names[k] for k in rest] + fresh, newH, fresh

    def legal(self, a, b):
        _, newH, _ = self.update(a, b)
        return bool(newH.any())

    def legal_by_pairs(self, a, b):
        n = len(self.names)
        ia, ib = self.names.index(a), self.names.index(b)
        idx = np.nonzero(self.H)[0]
        flip = idx ^ ((1 << ia) | (1 << ib))
        return bool(self.H[flip].any())

    def pay(self, a, b):
        names, newH, fresh = self.update(a, b)
        if not newH.any():
            return False
        self.names, self.H = names, newH
        self.next += self.q
        return True

    def erasures_ok(self):
        idx = np.nonzero(self.H)[0]
        for k in range(len(self.names)):
            if self.H[idx ^ (1 << k)].any():
                return False
        return True

    def parts(self):
        """Finest product decomposition over names (literal)."""
        n = len(self.names)
        H = self.H.reshape((2,) * n)
        ax = lambda k: n - 1 - k
        total = int(self.H.sum())
        # pairwise dependence then subset merge, at name level
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        for i in range(n):
            for j in range(i + 1, n):
                others = tuple(ax(k) for k in range(n) if k not in (i, j))
                P = H.any(axis=others)
                if int(P.sum()) != int(P.any(axis=0).sum()) * int(P.any(axis=1).sum()):
                    parent[find(i)] = find(j)
        comps = {}
        for i in range(n):
            comps.setdefault(find(i), []).append(i)
        comps = list(comps.values())
        # verify each union of components that is a product (greedy merge as in four_law)
        from itertools import combinations
        blocks, remaining = [], list(range(len(comps)))
        while remaining:
            first, rest = remaining[0], remaining[1:]
            found = None
            for size in range(len(rest) + 1):
                for extra in combinations(rest, size):
                    ch = [first] + list(extra)
                    S = sorted(a for c in ch for a in comps[c])
                    Sc = [k for k in range(n) if k not in S]
                    if not Sc:
                        found = ch
                        break
                    pS = H.any(axis=tuple(ax(k) for k in Sc))
                    pC = H.any(axis=tuple(ax(k) for k in S))
                    if int(pS.sum()) * int(pC.sum()) == total:
                        found = ch
                        break
                if found:
                    break
            blocks.append(sorted(self.names[a] for c in found for a in comps[c]))
            remaining = [c for c in remaining if c not in found]
        return sorted(blocks)


def expand(st, idx=None):
    """Expand the class state of four_law to a literal table over st.living()
    (or, if idx is given, evaluate it on those word indices only)."""
    names = st.living()
    n = len(names)
    pos = {nm: k for k, nm in enumerate(names)}
    if idx is None:
        idx = np.arange(1 << n, dtype=np.int64)
    out = np.ones(len(idx), dtype=bool)
    for p in st.parts:
        vals = None
        # class index of each group for every word
        sel = np.ones(len(idx), dtype=bool)
        cls_idx = []
        for k, g in enumerate(p.gids):
            mem = st.groups[g]
            w = np.zeros(len(idx), dtype=np.int64)
            for nm in mem:
                w += (idx >> pos[nm]) & 1
            m = len(mem)
            c = np.where(w == 0, L.ZERO, np.where(w == m, L.ONE, np.where(w % 2 == 0, L.MEVEN, L.MODD)))
            ci = np.full(len(idx), -1, dtype=np.int64)
            for j, cc in enumerate(p.cls[k]):
                ci[c == cc] = j
            sel &= ci >= 0
            cls_idx.append(np.where(ci >= 0, ci, 0))
        v = p.T[tuple(cls_idx)] & sel
        out &= v
    return names, out


def compare(st, lit):
    names, E = expand(st)
    assert names == lit.names, (names, lit.names)
    return bool(np.array_equal(E, lit.H))


def run_schedule(pairs, q=6):
    st = L.State(q=q)
    lit = Literal(q=q)
    results = []
    for a, b in pairs:
        okc, _ = st.pay(a, b)
        okl = lit.pay(a, b)
        assert okc == okl
        results.append(compare(st, lit))
    return st, lit, results


def menu_compare(st, lit):
    legal, deg, e = st.menu()
    names = lit.names
    ok = True
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            l1 = lit.legal(a, b)
            l2 = lit.legal_by_pairs(a, b)
            ga, gb = st.group_of[a], st.group_of[b]
            key = (ga, gb) if (ga, gb) in legal else (gb, ga)
            lc = legal.get(key, False)
            if not (l1 == l2 == lc):
                ok = False
    return ok


if __name__ == "__main__":
    t0 = time.time()
    out = {}
    # 1. common opening of both histories: tables after each of the first five
    #    payments (12 to 28 living names), menus after the first four
    opening = [(1, 2), (3, 9), (4, 10), (5, 11), (6, 12)]
    st, lit = L.State(), Literal()
    tables, menus = [], []
    for k, (a, b) in enumerate(opening, start=1):
        st.pay(a, b)
        lit.pay(a, b)
        if k <= 4:
            tables.append(compare(st, lit))
        else:
            # 28 names: compare on 2^22 sampled words plus every missing word
            rs = np.random.default_rng(5)
            idx = rs.integers(0, 1 << len(lit.names), size=1 << 22, dtype=np.int64)
            idx = np.concatenate([idx, np.nonzero(lit.H)[0][: 1 << 22]])
            _, E = expand(st, idx)
            tables.append(bool(np.array_equal(E, lit.H[idx])))
        if k <= 4:
            menus.append(menu_compare(st, lit))
        print("opening step", k, tables[-1], menus[-1] if k <= 4 else None, "%.1fs" % (time.time() - t0), flush=True)
    out["opening_tables_equal"] = tables
    out["opening_menus_equal"] = menus
    out["opening_erasures_after5"] = lit.erasures_ok()
    # 2. random legal schedules from the seed (q = 6 or 4), up to 20 names;
    #    each step drawn uniformly among legal pairs of the literal menu
    rng = random.Random(20261216)
    nsched, nsteps, allgood = 0, 0, True
    for trial in range(40):
        q = rng.choice([4, 6])
        st, lit = L.State(q=q), Literal(q=q)
        while len(lit.names) + q - 2 <= 20:
            names = lit.names
            leg = [(names[i], names[j]) for i in range(len(names)) for j in range(i + 1, len(names))
                   if lit.legal(names[i], names[j])]
            if not leg:
                break
            if not menu_compare(st, lit):
                allgood = False
            a, b = rng.choice(leg)
            st.pay(a, b)
            lit.pay(a, b)
            if not compare(st, lit) or not lit.erasures_ok():
                allgood = False
            nsteps += 1
        nsched += 1
    out["random_schedules"] = nsched
    out["random_steps"] = nsteps
    out["random_all_agree"] = allgood
    out["seconds_total"] = time.time() - t0
    print(out)
    json.dump(out, open(__file__.rsplit("/", 1)[0] + "/four_literal.json", "w"), indent=1)
