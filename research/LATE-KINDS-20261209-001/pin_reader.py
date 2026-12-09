"""Exact reader of the five-name parity kind under one pin, with the other three names drawn from a given set.

The kind ("a = b, or a != b, forces x ^ y ^ z", every part free; `FIVE-LEAST-20261209-001/kind_sat.py`) pinned at (a, b)
with relation rel (0: a = b, 1: a != b). Under the pin, write d_v = v ^ a. A kind needs d_x ^ d_y ^ d_z constant on every
allowed state with the pin, no name of x, y, z forced (d_v constant) and no two of them tied (d_u ^ d_v constant), since
each of those leaves a four-name part constrained. The reader:
- takes the stage's sampled states with the pin's relation (topped up by SAT to at least 64);
- groups the names of the given set by their d-columns on those states, and verifies by SAT that each all-constant
  column is forced and that the names sharing a column are tied; a failed check adds its state and the grouping is
  redone, so at the end every grouping is exact;
- finds every triple of distinct free classes whose columns sum to a constant (a 64-bit linear hash of the columns, then
  the columns compared exactly), which contains every kind, since a forced parity is constant on every state;
- reads each candidate's 32 words by SAT: a forced three-name parity when, with the pin's relation, one parity value
  occurs; a kind when the words are exactly one signed class's 24 (eq classes with a < b; neq in either order).
Counted per triple of classes (an event): events with a forced parity, events with a kind, and the word count of one
forced member of each event without a kind (a kind with one more pair missing reads 22).
"""
from itertools import product
from pathlib import Path
import sys

import numpy as np
from pysat.solvers import Cadical195

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/FIVE-LEAST-20261209-001'))
import kind_sat as KS  # noqa: E402

CLASS_WORDS = {c: frozenset(KS.allowed_words(c)) for c in ('eq_same', 'eq_opp', 'neq')}
WORDS5 = list(product((0, 1), repeat=5))


def lit(v, b):
    return (v + 1) if b else -(v + 1)


class Stage:
    """A stage's solver and a sample of its allowed states (SAT under eight random assumptions per call)."""

    def __init__(self, knots, rng, samples=1500):
        self.names = sorted({v for k in knots for v in k})
        self.n = max(self.names) + 1
        assert self.names == list(range(self.n)), 'names must run from 0 without gaps'
        self.s = Cadical195()
        for k in knots:
            self.s.add_clause([v + 1 for v in k]); self.s.add_clause([-(v + 1) for v in k])
        self.rng = rng
        rows, tries = [], 0
        while len(rows) < samples and tries < samples * 4:
            tries += 1
            if self.s.solve(assumptions=[lit(v, rng.random() < 0.5) for v in rng.sample(self.names, min(8, self.n))]):
                rows.append(self.model())
        self.X = np.array(rows, dtype=np.uint8)
        self.calls = 0
        self.R64 = np.random.default_rng(7).integers(0, 2 ** 62, 1 << 16, dtype=np.uint64) * np.uint64(2) + np.uint64(1)

    def model(self):
        return (np.array(self.s.get_model()[:self.n]) > 0).astype(np.uint8)

    def solve(self, ass):
        self.calls += 1
        return self.s.solve(assumptions=ass)

    def words(self, S):
        return frozenset(''.join(map(str, w)) for w in product((0, 1), repeat=len(S))
                         if self.solve([lit(v, b) for v, b in zip(S, w)]))

    def close(self):
        self.s.delete()


def kind_of(words, S, rel):
    """The kind's record if `words` (on S = a, b, x, y, z) are exactly one signed class's 24, else None."""
    a, b = S[0], S[1]
    for first, second in ((a, b), (b, a)):
        pos = [S.index(v) for v in (first, second, S[2], S[3], S[4])]
        w2 = frozenset(''.join(u[p] for p in pos) for u in words)
        for c, cw in CLASS_WORDS.items():
            if w2 == cw and (c == 'neq' or first < second) and (c == 'neq') == bool(rel):
                return {'set': sorted(S), 'class': c, 'pair': [first, second]}
    return None


def read_pin(st, a, b, rel, names, minrows=64):
    """Every kind pinned at (a, b) under rel with x, y, z in `names`; None when the relation is not allowed."""
    rng = st.rng
    R = st.X[(st.X[:, a] ^ st.X[:, b]) == rel]
    extra, t = [], 0
    while len(R) + len(extra) < minrows and t < 4 * minrows:
        va = t % 2; t += 1
        if st.solve([lit(a, va), lit(b, va ^ rel)] + [lit(v, rng.random() < 0.5) for v in rng.sample(st.names, 6)]):
            extra.append(st.model())
    if not extra and len(R) == 0:   # one plain solve under the pin before calling the relation not allowed
        if st.solve([lit(a, 0), lit(b, rel)]):
            extra.append(st.model())
    if extra:
        R = np.vstack([R, np.array(extra)]) if len(R) else np.array(extra)
    if len(R) == 0:
        return None
    band = np.array([v for v in names if v != a and v != b], dtype=np.int64)

    def pin(va):
        return [lit(a, va), lit(b, va ^ rel)]

    while True:
        D = R[:, band] ^ R[:, [a]]
        c0 = D[0].copy()
        D ^= D[0]
        groups = {}
        for j in range(len(band)):
            groups.setdefault(D[:, j].tobytes(), []).append(j)
        zero = bytes(len(R))
        new_row = None
        for key, js in groups.items():
            if key == zero:
                for j in js:   # forced: v ^ a = c0[j] on every state with the pin? (a = 0 suffices: knots are
                    # unchanged by the global flip, which keeps every exclusive-or with a)
                    if st.solve(pin(0) + [lit(int(band[j]), int(c0[j]) ^ 1)]):
                        new_row = st.model()
                        break
            elif len(js) > 1:
                r = js[0]
                for j in js[1:]:   # tied: v ^ r = c0[j] ^ c0[r] on every state with the pin?
                    c = int(c0[j] ^ c0[r])
                    for vr in (0, 1):
                        if st.solve(pin(0) + [lit(int(band[r]), vr), lit(int(band[j]), vr ^ c ^ 1)]):
                            new_row = st.model(); break
                    if new_row is not None:
                        break
            if new_row is not None:
                break
        if new_row is None:
            break
        R = np.vstack([R, new_row[None, :]])
    forced = len(groups.get(zero, []))
    reps = [js for key, js in groups.items() if key != zero]
    tied = sum(len(js) * (len(js) - 1) // 2 for js in reps)
    m = len(R)
    cols = np.array([D[:, js[0]] for js in reps], dtype=np.uint8).reshape(len(reps), m)
    h = np.bitwise_xor.reduce(np.where(cols.astype(bool), st.R64[None, :m], np.uint64(0)), axis=1) \
        if len(reps) else np.zeros(0, dtype=np.uint64)
    o = np.argsort(h, kind='stable'); hs = h[o]
    trip = []
    for i in range(len(reps)):
        tgt = h[i] ^ h[i + 1:]
        pos = np.searchsorted(hs, tgt)
        inside = pos < len(hs)
        hit = np.flatnonzero(inside & (hs[np.where(inside, pos, 0)] == tgt))
        for jj in hit.tolist():
            j = i + 1 + jj
            p = int(pos[jj])
            while p < len(hs) and hs[p] == tgt[jj]:
                k = int(o[p])
                if k > j and np.array_equal(cols[i] ^ cols[j], cols[k]):
                    trip.append((i, j, k))
                p += 1
    parities, kinds, events, kind_events, other_words = 0, [], 0, 0, {}
    for i, j, k in trip:
        forced_here, kind_here, first_words = False, False, None
        for x, y, z in product(reps[i], reps[j], reps[k]):
            S = [a, b, int(band[x]), int(band[y]), int(band[z])]
            w = st.words(S)
            par = {int(u[0]) ^ int(u[2]) ^ int(u[3]) ^ int(u[4]) for u in w if (int(u[0]) ^ int(u[1])) == rel}
            if len(par) != 1:
                continue
            parities += 1
            forced_here = True
            hit = kind_of(w, S, rel)
            if hit:
                kind_here = True
                hit['event'] = [a, b, rel] + sorted(int(band[reps[q][0]]) for q in (i, j, k))
                kinds.append(hit)
            elif first_words is None:
                first_words = len(w)
        events += forced_here
        kind_events += kind_here
        if forced_here and not kind_here:
            other_words[first_words] = other_words.get(first_words, 0) + 1
    return {'forced': forced, 'tied': tied, 'candidates': len(trip), 'parities': parities, 'rows': m, 'kinds': kinds,
            'events': events, 'kind_events': kind_events, 'other_words': other_words}
