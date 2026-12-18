"""HEIGHT-BOUND-20261218-001: measures of the charge bound's hypothesis on a replayed state.

Imports THREE-FLIP-20261218-001's engine read-only (bench/engine3.py).  Everything here reads a state of that engine:
syndrome classes (keys), holders, origins.

Partners.  For the menus of the record:
  F   x, y meet when key(x) = key(y) != 0
  T   key(x), key(y) nonzero and different, and an occupied class key(x) ^ key(y)  (z is then automatically another name)
  Tn  some z not in {x, y} with key(z) = key(x) ^ key(y)   (minimality dropped; a separate menu)
A class a != 0 is T-active when some occupied b not in {0, a} has a ^ b occupied.  The T-degree of a name of class a is
the sum of |b| over those b.  Both are found with a random linear 64-bit fingerprint of the keys (linear, so no true pair
is missed) and every fingerprint hit is then verified on the exact keys, so the counts are exact.
"""
import numpy as np

_TAB = {}


def _table(P, seed=20261218):
    """Fingerprint table for P bytes: T[pos, byte] = XOR of the random words of the set bits."""
    t = _TAB.get('t')
    if t is not None and t.shape[0] >= P:
        return t
    P2 = max(P, 64) * 2
    rng = np.random.default_rng(seed)
    R = rng.integers(0, 2 ** 63 - 1, size=(P2 * 8,), dtype=np.int64).astype(np.uint64) * np.uint64(2) + \
        rng.integers(0, 2, size=(P2 * 8,), dtype=np.int64).astype(np.uint64)
    t = np.zeros((P2, 256), dtype=np.uint64)
    bytes_ = np.arange(256)
    for j in range(8):
        cols = np.nonzero((bytes_ >> j) & 1)[0]
        t[:, cols] ^= R[np.arange(P2) * 8 + j][:, None]
    _TAB['t'] = t
    return t


def fingerprints(keys):
    nb = max(1, max(k.bit_length() for k in keys) // 8 + 1)
    t = _table(nb)
    out = np.empty(len(keys), dtype=np.uint64)
    ar = np.arange(nb)
    for i, k in enumerate(keys):
        b = np.frombuffer(k.to_bytes(nb, 'little'), dtype=np.uint8)
        out[i] = np.bitwise_xor.reduce(t[ar, b])
    return out


def class_table(e):
    """Lists over the occupied classes: keys, sizes, Cls objects; index of class 0 or -1."""
    cl = list(e.cls.values())
    keys = [c.key for c in cl]
    sizes = np.array([len(c.names) for c in cl], dtype=np.int64)
    z = -1
    for i, k in enumerate(keys):
        if k == 0:
            z = i
    return cl, keys, sizes, z


def t_structure(keys, sizes, z, want_degree=True, block_cells=4_000_000, want_pairs=False):
    """For every occupied class a: active[a] (T-active) and tdeg[a] = sum of |b| over b not in {0, a} with a ^ b
    occupied (the T-degree of each name of class a).  Exact: fingerprint hits are verified on the keys."""
    C = len(keys)
    fp = fingerprints(keys)
    order = np.argsort(fp, kind='stable')
    sfp = fp[order]
    keyset = set(keys)
    active = np.zeros(C, dtype=bool)
    tdeg = np.zeros(C, dtype=np.int64)
    blk = max(1, block_cells // max(1, C))
    nonzero_col = np.ones(C, dtype=bool)
    if z >= 0:
        nonzero_col[z] = False
    false_hits = 0
    pa, pb = [], []
    for s in range(0, C, blk):
        rows = np.arange(s, min(C, s + blk))
        X = fp[rows][:, None] ^ fp[None, :]
        idx = np.searchsorted(sfp, X)
        idx[idx >= C] = C - 1
        hit = sfp[idx] == X
        hit &= nonzero_col[None, :]
        hit[np.arange(len(rows)), rows] = False
        if z >= 0:
            hit[rows == z, :] = False
        rr, bb = np.nonzero(hit)
        for r, b in zip(rr.tolist(), bb.tolist()):
            a = rows[r]
            if (keys[a] ^ keys[b]) in keyset:
                active[a] = True
                if want_degree:
                    tdeg[a] += sizes[b]
                if want_pairs:
                    pa.append(a)
                    pb.append(b)
            else:
                false_hits += 1
    if want_pairs:
        return active, tdeg, false_hits, (np.array(pa, dtype=np.int64), np.array(pb, dtype=np.int64))
    return active, tdeg, false_hits


def partner_classes(e, menu, need_degree=False):
    """See partner_classes_full; returns (classes, has_partner, degree or None, info)."""
    r = partner_classes_full(e, menu, need_degree)
    return r[0], r[1], r[2], r[3]


def partner_classes_full(e, menu, need_degree=False):
    """Per class: has_partner (bool) and, if need_degree, the degree of each of its names.  menu in
    F, T, FT, Tn, FTn, blind."""
    cl, keys, sizes, z = class_table(e)
    C = len(cl)
    nz = np.array([k != 0 for k in keys])
    s0 = sizes[z] if z >= 0 else 0
    fpart = nz & (sizes >= 2)
    fdeg = np.where(nz, sizes - 1, 0)
    info = dict(classes=C, closed=int(s0), false_hits=0)
    if menu == 'blind':
        L = int(sizes.sum())
        return cl, np.ones(C, dtype=bool), (np.full(C, L - 1) if need_degree else None), info, None, sizes
    if menu == 'F':
        return cl, fpart, (fdeg if need_degree else None), info, None, sizes
    if need_degree:
        active, tdeg, fh, pairs = t_structure(keys, sizes, z, want_degree=True, want_pairs=True)
    else:
        active, tdeg, fh = t_structure(keys, sizes, z, want_degree=False)
        pairs = None
    info['false_hits'] = fh
    if menu == 'T':
        return cl, active, (tdeg if need_degree else None), info, pairs, sizes
    if menu == 'FT':
        return cl, fpart | active, (fdeg + tdeg if need_degree else None), info, pairs, sizes
    if menu in ('Tn', 'FTn'):
        # Tn partner, a != 0: (|a| >= 2 and |0| >= 1) or T-active(a); a = 0: |0| >= 3 or some b != 0 with |b| >= 2
        tn = (nz & (((sizes >= 2) & (s0 >= 1)) | active))
        if z >= 0:
            tn[z] = (s0 >= 3) or bool(np.any(nz & (sizes >= 2)))
        if menu == 'FTn':
            tn = tn | fpart
        return cl, tn, None, info, None, sizes
    raise ValueError(menu)


def min_degree_charge(menu, deg, pairs, sizes, keys):
    """Per class a: the charge mass c(a) each of its names carries when every allowed pair is charged to its end of
    smaller degree (ties split evenly).  Sum over names of c = number of allowed pairs M."""
    C = len(sizes)
    c = np.zeros(C, dtype=np.float64)
    if menu == 'FT':
        nz = np.array([k != 0 for k in keys])
        c += np.where(nz & (sizes >= 2), 0.5 * (sizes - 1), 0.0)
    if pairs is not None and len(pairs[0]):
        pa, pb = pairs
        da, db = deg[pa], deg[pb]
        w = np.where(db > da, 1.0, np.where(db == da, 0.5, 0.0)) * sizes[pb]
        np.add.at(c, pa, w)
    return c
