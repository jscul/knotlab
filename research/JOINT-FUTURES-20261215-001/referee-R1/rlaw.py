"""Independent referee: the payment law on explicit tables, written from the definitions.

A state is (names, H): names is a list of integer labels, H a numpy bool array of
length 2**n where index w has bit i equal to the letter of names[i]; H[w] is True
when the word w is MISSING.  Nothing here imports the authors' modules.
"""
from itertools import combinations
import numpy as np

# ---------------------------------------------------------------- incoming tables

def incoming(q, kind='main'):
    """Allowed table IN[pa, pb, y] of the incoming relation on 2+q names.
    y index: bit j = letter of fresh slot j.
    main     : odd total, or the word constant on all 2+q names
    pure_odd : odd total only
    enlarged : odd total, or y constant (any payer filling)
    """
    ys = np.arange(1 << q)
    py = np.array([bin(int(y)).count('1') & 1 for y in ys])
    full = (1 << q) - 1
    IN = np.zeros((2, 2, 1 << q), dtype=bool)
    for pa in (0, 1):
        for pb in (0, 1):
            odd = ((pa + pb + py) & 1) == 1
            if kind == 'main':
                const = ((pa == 0) & (pb == 0) & (ys == 0)) | ((pa == 1) & (pb == 1) & (ys == full))
            elif kind == 'pure_odd':
                const = np.zeros_like(odd)
            elif kind == 'enlarged':
                const = (ys == 0) | (ys == full)
            else:
                raise ValueError(kind)
            IN[pa, pb] = odd | const
    return IN

# ---------------------------------------------------------------- index helpers

_cache = {}

def old_index(n, ia, ib):
    """Array idx[s, pa, pb] = old word index for survivor word s (bits in survivor
    order) and payer letters pa (name index ia), pb (name index ib)."""
    key = (n, ia, ib)
    if key in _cache:
        return _cache[key]
    surv = [i for i in range(n) if i not in (ia, ib)]
    S = 1 << (n - 2)
    s = np.arange(S, dtype=np.int64)
    base = np.zeros(S, dtype=np.int64)
    for k, i in enumerate(surv):
        base |= ((s >> k) & 1) << i
    idx = np.empty((S, 2, 2), dtype=np.int64)
    for pa in (0, 1):
        for pb in (0, 1):
            idx[:, pa, pb] = base | (pa << ia) | (pb << ib)
    _cache[key] = idx
    return idx

# ---------------------------------------------------------------- one payment

def pay(names, H, a, b, fresh_labels, IN):
    """Definitional payment: join the old ALLOWED relation with the incoming allowed
    relation on (a, b, fresh), then forget a and b.  Returns (new_names, new_H)."""
    n = len(names)
    ia, ib = names.index(a), names.index(b)
    q = IN.shape[2].bit_length() - 1
    idx = old_index(n, ia, ib)
    allowed_old = ~H[idx]                      # (S, 2, 2)
    S = allowed_old.shape[0]
    allowed_new = np.zeros((1 << q, S), dtype=bool)   # [y, s]
    for pa in (0, 1):
        for pb in (0, 1):
            allowed_new |= IN[pa, pb][:, None] & allowed_old[None, :, pa, pb]
    newH = (~allowed_new).reshape(-1)          # index y * 2**(n-2) + s
    surv = [names[i] for i in range(n) if i not in (ia, ib)]
    return surv + list(fresh_labels), newH

def pay_formula(names, H, a, b, fresh_labels, q):
    """The authors' identity (1): (s,y) missing iff y mixed and (s,p) missing for both
    payer fillings p of parity 1 + parity(y).  Used only to compare with pay()."""
    n = len(names)
    ia, ib = names.index(a), names.index(b)
    idx = old_index(n, ia, ib)
    Hs = H[idx]
    even_cls = Hs[:, 0, 0] & Hs[:, 1, 1]
    odd_cls = Hs[:, 0, 1] & Hs[:, 1, 0]
    ys = np.arange(1 << q)
    py = np.array([bin(int(y)).count('1') & 1 for y in ys])
    mixed = (ys != 0) & (ys != (1 << q) - 1)
    # parity(p) = 1 + parity(y): py odd -> p even class ; py even -> p odd class
    newH = np.where((py == 1)[:, None], even_cls[None, :], odd_cls[None, :]) & mixed[:, None]
    surv = [names[i] for i in range(n) if i not in (ia, ib)]
    return surv + list(fresh_labels), newH.reshape(-1)

# ---------------------------------------------------------------- K1-K3

def k2(H, n):
    """Full one-letter erasures: no two missing words differ at exactly one name."""
    w = np.nonzero(H)[0]
    for i in range(n):
        if np.any(H[w ^ (1 << i)]):
            return False
    return True

def knot_ok(H, n):
    """K1: constrained (some word missing); K2: every one-letter erasure unrestricted;
    K3: some word allowed."""
    return bool(H.any()) and k2(H, n) and not bool(H.all())

# ---------------------------------------------------------------- menus

def pair_legal_fast(H, n, ia, ib):
    """Two missing words differing exactly on names ia, ib (claimed equivalent to legality)."""
    Hs = H[old_index(n, ia, ib)]
    return bool(np.any((Hs[:, 0, 0] & Hs[:, 1, 1]) | (Hs[:, 0, 1] & Hs[:, 1, 0])))

def menu_fast(names, H):
    n = len(names)
    out = []
    for ia, ib in combinations(range(n), 2):
        if pair_legal_fast(H, n, ia, ib):
            out.append((names[ia], names[ib]))
    return out

# ---------------------------------------------------------------- questions

def families(n):
    """All families of disjoint groups (bitmasks over name indices), each of size >= 2.
    Returned as sorted tuples of masks; includes the empty family."""
    out = []
    def rec(rest, fam):
        if rest == 0:
            out.append(tuple(sorted(fam)))
            return
        low = rest & -rest
        # low is left ungrouped
        rec(rest ^ low, fam)
        # or low starts a group with a nonempty subset of the others
        others = rest ^ low
        sub = others
        while sub:
            g = sub | low
            rec(rest ^ g, fam + [g])
            sub = (sub - 1) & others
    rec((1 << n) - 1, [])
    return sorted(set(out))

def questions(n):
    """All registered questions: families with, per group, free (0) or required even (1,
    only for even-sized groups)."""
    out = []
    for fam in families(n):
        opts = [((0, 1) if bin(g).count('1') % 2 == 0 else (0,)) for g in fam]
        def rec(k, acc):
            if k == len(fam):
                out.append(tuple(acc))
                return
            for f in opts[k]:
                rec(k + 1, acc + [(fam[k], f)])
        rec(0, [])
    return out

def _popcount_arr(x):
    x = x.copy()
    c = np.zeros_like(x)
    while np.any(x):
        c += x & 1
        x >>= 1
    return c

class QuestionBank:
    """Evaluates every registered question on many tables at once, by brute force:
    a question is true when, at one setting r of the ungrouped names and one sign per
    group (sign 0 forced on required-even groups), every word with those group parities
    and that setting is missing."""
    def __init__(self, n):
        self.n = n
        self.qs = questions(n)
        self.index = {qq: k for k, qq in enumerate(self.qs)}
        words = np.arange(1 << n, dtype=np.int64)
        self.fams = families(n)
        self.fam_data = []
        for fam in self.fams:
            union = 0
            for g in fam:
                union |= g
            outside = words & ~union
            # compress outside bits to a small index
            out_bits = [i for i in range(n) if not (union >> i) & 1]
            oidx = np.zeros_like(words)
            for k, i in enumerate(out_bits):
                oidx |= ((words >> i) & 1) << k
            sig = np.zeros_like(words)
            for k, g in enumerate(fam):
                sig |= (_popcount_arr(words & g) & 1) << k
            key = oidx * (1 << len(fam)) + sig
            nkeys = (1 << len(out_bits)) * (1 << len(fam))
            need = 1
            for g in fam:
                need *= 1 << (bin(g).count('1') - 1)
            self.fam_data.append((fam, key, nkeys, need, len(fam)))

    def evaluate(self, Hmat):
        """Hmat: (R, 2**n) bool. Returns (R, #questions) bool."""
        R = Hmat.shape[0]
        out = np.zeros((R, len(self.qs)), dtype=bool)
        Hi = Hmat.astype(np.float32)
        words = np.arange(1 << self.n)
        for fam, key, nkeys, need, k in self.fam_data:
            M = np.zeros((1 << self.n, nkeys), dtype=np.float32)
            M[words, key] = 1.0
            full = (Hi @ M) == need                   # (R, nkeys): witness key
            nk = full.shape[1]
            sig = np.arange(nk) % (1 << k)
            opts = [((0, 1) if bin(g).count('1') % 2 == 0 else (0,)) for g in fam]
            def rec(j, acc):
                if j == k:
                    req = 0
                    for jj, f in enumerate(acc):
                        if f:
                            req |= 1 << jj
                    ok = (sig & req) == 0
                    qq = tuple((fam[jj], acc[jj]) for jj in range(k))
                    out[:, self.index[qq]] = np.any(full[:, ok], axis=1)
                    return
                for f in opts[j]:
                    rec(j + 1, acc + [f])
            rec(0, [])
        return out

# ---------------------------------------------------------------- enumeration of starts

def k2_tables(n):
    """All nonempty tables on n names with full one-letter erasures (independent sets
    of the n-cube), as a list of ints (bit w set = word w missing)."""
    N = 1 << n
    res = []
    def rec(w, h, forbidden):
        if w == N:
            if h:
                res.append(h)
            return
        rec(w + 1, h, forbidden)
        if not (forbidden >> w) & 1:
            nb = 0
            for i in range(n):
                nb |= 1 << (w ^ (1 << i))
            rec(w + 1, h | (1 << w), forbidden | nb)
    rec(0, 0, 0)
    return res

def int_to_arr(h, n):
    return np.array([(h >> w) & 1 for w in range(1 << n)], dtype=bool)

def arr_to_int(H):
    v = 0
    for w in np.nonzero(H)[0]:
        v |= 1 << int(w)
    return v
