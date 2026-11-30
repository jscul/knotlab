"""two_stack.py OUT.json [six|four]: the stock-take system used at two layers, read exactly.  TWO-STACK-20261130-001; README.md.

Nine blocks of three distinctions (27 distinctions, block u holds 3u, 3u+1, 3u+2) have majorities m_0 .. m_8, grouped
into upper blocks A = (m0, m1, m2), B = (m3, m4, m5), C = (m6, m7, m8).  Six upper knots follow the stock-take pattern on
the nine majorities: (a1 b1 c1), (a2 b2 c2), (a3 b3 c3), (a1 b1 c2), (a2 b2 c3), (a3 b3 c1).  Each upper knot (u, v, w) is
realized by a stock-take component on the nine distinctions of blocks u, v, w: (u1 v1 w1), (u2 v2 w2), (u3 v3 w3),
(u1 v1 w2), (u2 v2 w3), (u3 v3 w1).  That gives 36 three-place not-all-equal knots, each distinction held by four ('six').  The variant 'four' realizes each
upper knot by the four knots meeting once each on two members of each block (the advisor's), 24 knots, holders 2, 4, 2.
Every one of the 2^27 assignments is enumerated once, in chunks, and read:
  - the nine majorities' joint image, against the 126 words the six upper not-all-equal laws allow on nine free values;
  - each upper knot's three majorities: exactly the six not-all-equal words?
  - the top: M_A, M_B, M_C, the majorities of A, B and C: exactly the six not-all-equal words?
  - for each of the 36 laws, the words when it alone is removed: does 000 or 111 reach the top, or its own upper triple?
  - for each reading and each knot: is the reading a function of that knot's three values on the allowed states?"""
import sys, json, itertools
import numpy as np

UP = [(0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6)]           # the stock-take pattern on m0..m8


def component(u, v, w):
    U, V, W = [[3 * b + j for j in range(3)] for b in (u, v, w)]
    return [(U[0], V[0], W[0]), (U[1], V[1], W[1]), (U[2], V[2], W[2]), (U[0], V[0], W[1]), (U[1], V[1], W[2]), (U[2], V[2], W[0])]


def four_cover(u, v, w, use):
    """the four knots meeting once each on two members of each block; a block's first upper knot uses members 0, 1 and
    its second uses members 1, 2"""
    P, Q, R = [[3 * b + j for j in ((0, 1) if use[b] == 0 else (1, 2))] for b in (u, v, w)]
    for b in (u, v, w): use[b] += 1
    return [(P[0], Q[0], R[0]), (P[0], Q[1], R[1]), (P[1], Q[0], R[1]), (P[1], Q[1], R[0])]


VARIANT = sys.argv[2] if len(sys.argv) > 2 else 'six'
if VARIANT == 'six':
    KNOTS = [k for up in UP for k in component(*up)]
else:
    _use = [0] * 9; KNOTS = [k for up in UP for k in four_cover(*up, _use)]
PER = len(KNOTS) // 6
NAE6 = {1, 2, 3, 4, 5, 6}


def bits(s, x): return ((s >> np.uint64(x)) & np.uint64(1)).astype(np.int8)


if __name__ == '__main__':
    assert all(sum(x in k for k in KNOTS) >= 1 for x in range(27))
    nK = len(KNOTS); CH = 1 << 22
    img9 = set(); img9_rm = [set() for _ in range(nK)]; n_allowed = 0
    seen = {}                                                    # (reading, knot) -> set of (knot value, reading value)
    for c0 in range(0, 1 << 27, CH):
        s = np.arange(c0, c0 + CH, dtype=np.uint64)
        nviol = np.zeros(CH, dtype=np.int8); last = np.full(CH, -1, dtype=np.int16)
        for q, k in enumerate(KNOTS):
            t = bits(s, k[0]) + bits(s, k[1]) + bits(s, k[2]); bad = (t == 0) | (t == 3)
            nviol += bad; last[bad] = q
        keep = nviol <= 1
        s = s[keep]; last = last[keep]; nviol = nviol[keep]
        m = [((bits(s, 3 * u) + bits(s, 3 * u + 1) + bits(s, 3 * u + 2)) >= 2).astype(np.int64) for u in range(9)]
        w9 = np.zeros(len(s), dtype=np.int64)
        for u in range(9): w9 |= m[u] << u
        ok = nviol == 0; n_allowed += int(ok.sum())
        img9 |= set(np.unique(w9[ok]).tolist())
        for q in range(nK):
            sel = (nviol == 1) & (last == q)
            if sel.any(): img9_rm[q] |= set(np.unique(w9[sel]).tolist())
        # locality: every reading (nine majorities and three top majorities) against every knot
        A = s[ok]; wA = w9[ok]
        tops = [((((wA >> a) & 1) + ((wA >> b) & 1) + ((wA >> c) & 1)) >= 2).astype(np.int64) for a, b, c in ((0, 1, 2), (3, 4, 5), (6, 7, 8))]
        reads = [((wA >> u) & 1) for u in range(9)] + tops
        for q, k in enumerate(KNOTS):
            kv = (bits(A, k[0]).astype(np.int64) << 2) | (bits(A, k[1]).astype(np.int64) << 1) | bits(A, k[2]).astype(np.int64)
            for r, rv in enumerate(reads):
                seen.setdefault((r, q), set()).update(np.unique(kv * 2 + rv).tolist())
    # the upper system on nine free values
    up_allowed = {w for w in range(512) if all(len({(w >> a) & 1, (w >> b) & 1, (w >> c) & 1}) == 2 for a, b, c in UP)}
    def triple(ws, a, b, c): return {4 * ((w >> a) & 1) + 2 * ((w >> b) & 1) + ((w >> c) & 1) for w in ws}
    def top(ws): return {4 * (((w >> 0 & 1) + (w >> 1 & 1) + (w >> 2 & 1)) >= 2) + 2 * (((w >> 3 & 1) + (w >> 4 & 1) + (w >> 5 & 1)) >= 2)
                         + (((w >> 6 & 1) + (w >> 7 & 1) + (w >> 8 & 1)) >= 2) for w in ws}
    out = {'variant': VARIANT, 'knots': [list(k) for k in KNOTS], 'holders': sorted(set(sum(x in k for k in KNOTS) for x in range(27))),
           'allowed states': n_allowed, 'nine majorities: words': len(img9), 'upper laws allow': len(up_allowed),
           'image equals the upper system': img9 == up_allowed,
           'each upper triple exactly not-all-equal': [triple(img9, *up) == NAE6 for up in UP],
           'top words': sorted(top(img9)), 'top exactly not-all-equal': top(img9) == NAE6}
    need_top, need_own = [], []
    for q in range(nK):
        ws = img9 | img9_rm[q]
        need_top.append(bool(top(ws) & {0, 7})); need_own.append(bool(triple(ws, *UP[q // PER]) & {0, 7}))
    out['each law needed for the top'] = need_top; out['every law needed for the top'] = all(need_top)
    out['each law needed for its own upper triple'] = need_own; out['every law needed for its own triple'] = all(need_own)
    # a reading is read at a knot when each knot value meets one reading value
    def is_read(r, q):
        pairs = seen[(r, q)]; kvs = {p // 2 for p in pairs}
        return all(len({p % 2 for p in pairs if p // 2 == kv}) == 1 for kv in kvs)
    out['readings read at a single knot'] = [[r, q] for r in range(12) for q in range(nK) if is_read(r, q)]
    json.dump(out, open(sys.argv[1], 'w'), indent=1, default=list)
    print(json.dumps({k: v for k, v in out.items() if k != 'knots'}, default=list))
