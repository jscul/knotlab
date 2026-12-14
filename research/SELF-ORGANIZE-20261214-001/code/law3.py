"""Independent implementation of the eight-name law, for the review (version 2).

A part is a set of blocks coupled only by one total parity:
    missing(w) iff w|B in C_B for every block B and the total parity of w is h.
A block's variables are explicit names (positive ints) or a virtual six
(negative int -o): an untouched receipt of birth o, whose six words must be mixed
and which every constraint sees only through its parity bit (the identities'
"M(W)F(p(W),V)" form). A virtual six is expanded into its six names when one of
them is used.

Birth update (EIGHT-MAKERS identities.md): after paying (x,y) with fresh six u, a
word is missing iff u is mixed and both completions of (x,y) with
p(x,y) = 1 + p(u) were missing. Hence
  same block B:  new block (B - {x,y}) + [u] with words (r, pi), r in D_{1+pi},
                 D_0 = {r: r00, r11 in C}, D_1 = {r: r01, r10 in C}
  cross B1, B2:  B1' = {s: s0, s1 in C_B1}, B2' likewise, [u] free
  and the total parity flips.
"""

from itertools import combinations

MIX6 = tuple(u for u in range(64) if u not in (0, 63))
import os
LIMIT = int(os.environ.get('LAW_LIMIT', '22'))  # largest block (in variables) handled with explicit word sets


class TooBig(Exception):
    pass


def par(w):
    return w.bit_count() & 1


def drop(w, i):
    return ((w >> (i + 1)) << i) | (w & ((1 << i) - 1))


def origin(n):
    return 0 if n <= 8 else (n - 9) // 6 + 1


def six(o):
    a = 9 + 6 * (o - 1)
    return tuple(range(a, a + 6))


def var_names(v):
    return v if isinstance(v, tuple) else (v,)


def var_origin(v):
    return origin(v[0]) if isinstance(v, tuple) else origin(v)


def is_group(v):
    return isinstance(v, tuple)


def virtualize(b):
    """An explicit block that is exactly the mixed words (of one or both parities)
    on k >= 3 names becomes one group variable."""
    k = len(b.vars)
    if k < 3 or any(is_group(v) for v in b.vars):
        return b
    full = (1 << k) - 1
    if 0 in b.words or full in b.words:
        return b
    ps = b.parities()
    want = sum(1 for w in range(1, full) if par(w) in ps)
    if len(b.words) != want:
        return b
    return Block([tuple(b.vars)], sorted(ps))


class Block:
    __slots__ = ("vars", "words")

    def __init__(self, vars_, words):
        self.vars = tuple(vars_)
        self.words = frozenset(words)
        assert self.words, "empty block"

    def parities(self):
        s = set()
        for w in self.words:
            s.add(par(w))
            if len(s) == 2:
                break
        return s


class Part:
    __slots__ = ("blocks", "parity", "names", "varof")

    def __init__(self, blocks, parity):
        self.blocks = tuple(blocks)
        self.parity = parity
        self.varof = {}
        names = []
        for bi, b in enumerate(self.blocks):
            for v in b.vars:
                for n in var_names(v):
                    names.append(n)
                    self.varof[n] = (bi, v)
        self.names = tuple(names)


def compress(ws, idx):
    out = set()
    for w in ws:
        v = 0
        for k, i in enumerate(idx):
            if w >> i & 1:
                v |= 1 << k
        out.add(v)
    return out


def split_by_mask(vars_, ps, pt, m, t):
    n = len(vars_)
    sidx = [i for i in range(n) if m >> i & 1]
    tidx = [i for i in range(n) if t >> i & 1]
    return (Block([vars_[i] for i in sidx], compress(ps, sidx)),
            Block([vars_[i] for i in tidx], compress(pt, tidx)))


def product_split(b, mask):
    full = (1 << len(b.vars)) - 1
    t = full & ~mask
    ps = {w & mask for w in b.words}
    pt = {w & t for w in b.words}
    if len(ps) * len(pt) != len(b.words):
        return None
    return split_by_mask(b.vars, ps, pt, mask, t)


def origin_masks(vars_):
    by = {}
    for i, v in enumerate(vars_):
        o = var_origin(v)
        by[o] = by.get(o, 0) | (1 << i)
    full = (1 << len(vars_)) - 1
    return [m for m in by.values() if m != full]


def refine(block, exact_limit=8):
    out, todo = [], [block]
    while todo:
        b = todo.pop()
        n = len(b.vars)
        if n <= 1:
            out.append(b)
            continue
        found = None
        for i in range(n):
            found = product_split(b, 1 << i)
            if found:
                break
        if not found:
            for m in origin_masks(b.vars):
                found = product_split(b, m)
                if found:
                    break
        if not found and n <= exact_limit:
            for k in range(1, n - 1):
                for comb in combinations(range(1, n), k):
                    mask = 1
                    for i in comb:
                        mask |= 1 << i
                    found = product_split(b, mask)
                    if found:
                        break
                if found:
                    break
        if found:
            todo.extend(found)
        else:
            out.append(virtualize(b))
    return out


def parity_split(b, c, exact_limit=8):
    """Block of fixed parity c: find S with words = (pi_S x pi_T) at total parity c."""
    n = len(b.vars)
    full = (1 << n) - 1
    masks = origin_masks(b.vars)
    if n <= exact_limit:
        masks = masks + [m for k in range(2, n - 1) for m in
                         (sum(1 << i for i in comb) | 1 for comb in combinations(range(1, n), k - 1))]
    for m in masks:
        t = full & ~m
        ps = {w & m for w in b.words}
        pt = {w & t for w in b.words}
        if len(ps) < 2 or len(pt) < 2:
            continue
        ps0 = sum(1 for w in ps if not par(w))
        pt0 = sum(1 for w in pt if not par(w))
        ps1, pt1 = len(ps) - ps0, len(pt) - pt0
        cnt = ps0 * (pt0 if c == 0 else pt1) + ps1 * (pt1 if c == 0 else pt0)
        if cnt == len(b.words):
            return split_by_mask(b.vars, ps, pt, m, t)
    return None


def restrict_parity(block, p):
    return Block(block.vars, [w for w in block.words if par(w) == p])


def inflexible_mask(b):
    m = 0
    for i in range(len(b.vars)):
        bit = 1 << i
        if not any((w ^ bit) in b.words for w in b.words):
            m |= bit
    return m


def components_mask(b):
    """Meeting components inside one fixed-parity block: list of var masks."""
    n = len(b.vars)
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for i in range(n):
        for j in range(i + 1, n):
            if find(i) == find(j):
                continue
            m = (1 << i) | (1 << j)
            if any((w ^ m) in b.words for w in b.words):
                parent[find(i)] = find(j)
    comps = {}
    for i in range(n):
        comps[find(i)] = comps.get(find(i), 0) | (1 << i)
    return list(comps.values())


def parity_split_mask(b, c, m):
    n = len(b.vars)
    t = ((1 << n) - 1) & ~m
    ps = {w & m for w in b.words}
    pt = {w & t for w in b.words}
    ps0 = sum(1 for w in ps if not par(w))
    pt0 = sum(1 for w in pt if not par(w))
    ps1, pt1 = len(ps) - ps0, len(pt) - pt0
    cnt = ps0 * (pt0 if c == 0 else pt1) + ps1 * (pt1 if c == 0 else pt0)
    if cnt == len(b.words):
        return split_by_mask(b.vars, ps, pt, m, t)
    return None


def fixed_part(block, p):
    sp = parity_split(block, p)
    if not sp and len(block.vars) > 8:
        comps = components_mask(block)
        if len(comps) > 1:
            sp = parity_split_mask(block, p, comps[0])
            assert sp, "component split failed"
    if not sp:
        return [Part([block], p)]
    bl = []
    for b in sp:
        bl += refine(b)
    return normalize(bl, p)


def normalize(blocks, parity):
    parts, mixed = [], []
    h = parity
    todo = list(blocks)
    while todo:
        b = todo.pop()
        ps = b.parities()
        if len(ps) == 1:
            (p,) = ps
            parts += fixed_part(b, p)
            h ^= p
        else:
            mixed.append(b)
    if len(mixed) >= 2:
        # inflexible variables cannot meet outside their block: split them off
        again = False
        out = []
        for b in mixed:
            m = inflexible_mask(b)
            if m:
                sp = product_split(b, m)
                assert sp, "inflexible split failed"
                out += refine(sp[0]) + refine(sp[1])
                again = True
            else:
                out.append(b)
        if again:
            return parts + normalize(out, h)
        parts.append(Part(mixed, h))
    elif len(mixed) == 1:
        rb = restrict_parity(mixed[0], h)
        for sb in refine(rb):
            ps = sb.parities()
            assert len(ps) == 1
            parts += fixed_part(sb, ps.pop())
    else:
        assert h == 0, "inconsistent parity"
    return parts


def peel(block, vi, z):
    """Take name z out of group variable at index vi: the group keeps its other names
    (a group of two becomes a separate opposite pair) and z becomes explicit.
    Exact for any birth that requires both values of z (every birth paying z)."""
    G = block.vars[vi]
    rest = tuple(n for n in G if n != z)
    extra = []
    if len(block.vars) + 1 > LIMIT:
        raise TooBig(len(block.vars) + 1)
    if len(rest) >= 3:
        vars_ = list(block.vars[:vi]) + [rest] + list(block.vars[vi + 1:]) + [z]
        n = len(block.vars)
        words = []
        for w in block.words:
            bit = (w >> vi) & 1
            for q in (0, 1):
                xz = bit ^ q
                nw = (w & ~(1 << vi)) | (q << vi) | (xz << n)
                words.append(nw)
        return Block(vars_, words), extra
    # rest is an opposite pair with parity one
    extra.append(Block(rest, (1, 2)))
    vars_ = list(block.vars[:vi]) + list(block.vars[vi + 1:]) + [z]
    n = len(vars_) - 1
    words = []
    for w in block.words:
        bit = (w >> vi) & 1
        xz = bit ^ 1
        words.append(drop(w, vi) | (xz << n))
    return Block(vars_, words), extra


def double_in_group(block, vi, x, y, V):
    """Pay two names of one group variable."""
    G = block.vars[vi]
    R = [n for n in G if n not in (x, y)]
    k = len(R)
    if len(block.vars) + k - 1 > LIMIT:
        raise TooBig(len(block.vars) + k - 1)
    others = [v for j, v in enumerate(block.vars) if j != vi]
    m = len(others)
    fullR = (1 << k) - 1
    words = []
    for w in block.words:
        bit = (w >> vi) & 1
        s = drop(w, vi)
        for r in range(1 << k):
            pr = par(r)
            mixed = k >= 2 and r != 0 and r != fullR
            # pi' = 1 needs D_0: R mixed and bit = p(R); pi' = 0 needs D_1: bit = 1 + p(R)
            if bit == pr and mixed:
                words.append(s | (r << m) | (1 << (m + k)))
            if bit == pr ^ 1:
                words.append(s | (r << m) | (0 << (m + k)))
    return Block(others + R + [V], words)


def birth(part, x, y, U):
    """Pay (x,y) in part with fresh six U."""
    blocks = list(part.blocks)
    V = tuple(U)
    extra = []
    bi_x, vx = part.varof[x]
    bi_y, vy = part.varof[y]
    if is_group(vx) and vx == vy:
        b = blocks[bi_x]
        nb = double_in_group(b, b.vars.index(vx), x, y, V)
        rest = [bb for j, bb in enumerate(blocks) if j != bi_x]
        return normalize(rest + refine(nb), part.parity ^ 1)
    for z in (x, y):
        for bi, b in enumerate(blocks):
            hit = [j for j, v in enumerate(b.vars) if is_group(v) and z in v]
            if hit:
                nb, ex = peel(b, hit[0], z)
                blocks[bi] = nb
                extra += ex
                break
    bx = by = None
    for bi, b in enumerate(blocks):
        if x in b.vars:
            bx = bi
        if y in b.vars:
            by = bi
    assert bx is not None and by is not None, (x, y)
    rest = [b for bi, b in enumerate(blocks) if bi not in (bx, by)] + extra
    new = []
    if bx == by:
        b = blocks[bx]
        i, j = sorted((b.vars.index(x), b.vars.index(y)))
        seen = {}
        for w in b.words:
            r = drop(drop(w, j), i)
            seen.setdefault(r, set()).add(((w >> i) & 1, (w >> j) & 1))
        d0 = {r for r, s in seen.items() if (0, 0) in s and (1, 1) in s}
        d1 = {r for r, s in seen.items() if (0, 1) in s and (1, 0) in s}
        gv = [u for k, u in enumerate(b.vars) if k not in (i, j)]
        m = len(gv)
        words = [r | (0 << m) for r in d1] + [r | (1 << m) for r in d0]  # pi=0 needs D_1, pi=1 needs D_0
        new += refine(Block(gv + [V], words))
    else:
        for (bi, z) in ((bx, x), (by, y)):
            b = blocks[bi]
            i = b.vars.index(z)
            seen = {}
            for w in b.words:
                r = drop(w, i)
                seen[r] = seen.get(r, 0) | (1 << ((w >> i) & 1))
            e = {r for r, s in seen.items() if s == 3}
            assert e, "illegal cross"
            gv = [u for k, u in enumerate(b.vars) if k != i]
            if gv:
                new += refine(Block(gv, e))
        new.append(Block([V], (0, 1)))
    return normalize(rest + new, part.parity ^ 1)


def meets(part, a, b):
    """Exact two-flip test inside one part (validation)."""
    (ia, va), (ib, vb) = part.varof[a], part.varof[b]
    if va == vb and is_group(va):
        return True  # two names of one mixed group
    if ia == ib:
        blk = part.blocks[ia]
        i, j = blk.vars.index(va), blk.vars.index(vb)
        m = (1 << i) | (1 << j)
        ok = [w for w in blk.words if (w ^ m) in blk.words]
        if not ok:
            return False
        if len(part.blocks) == 1:
            return any(par(w) == part.parity for w in ok)
        return True

    def free(blk, v):
        i = blk.vars.index(v)
        return any((w ^ (1 << i)) in blk.words for w in blk.words)
    return free(part.blocks[ia], va) and free(part.blocks[ib], vb)


def seed_part():
    words = [w for w in range(256) if w not in (0, 255) and not par(w)]
    return Part([Block(range(1, 9), words)], 0)


def block_stats(part):
    return [(len(b.vars), len(b.words)) for b in part.blocks]
