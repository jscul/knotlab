"""Independent engine (referee R1): allowed words as a boolean / count tensor, one axis per available name.
No code shared with replay.py or words.py.  Birth k on (i, j) makes fresh names 6k+3..6k+8."""
import numpy as np, sys, time, itertools

POP = np.array([bin(f).count('1') for f in range(64)])

class State:
    def __init__(self, W, count=False):
        self.W = frozenset(W); self.count = count
        dt = np.int64 if count else bool
        t = np.zeros([2]*8, dtype=dt)
        for idx in itertools.product((0, 1), repeat=8):
            if sum(idx) in self.W: t[idx] = 1
        self.t = t; self.names = list(range(1, 9)); self.k = 0

    def birth(self, i, j):
        self.k += 1; k = self.k
        a, b = self.names.index(i), self.names.index(j)
        t = np.moveaxis(self.t, (a, b), (0, 1))
        rest = [n for n in self.names if n not in (i, j)]
        if self.count:
            S = [t[0, 0], t[0, 1] + t[1, 0], t[1, 1]]
        else:
            S = [t[0, 0], t[0, 1] | t[1, 0], t[1, 1]]
        G = []
        for w in range(7):
            acc = None
            for s in range(3):
                if s + w in self.W:
                    acc = S[s].copy() if acc is None else (acc + S[s] if self.count else acc | S[s])
            assert acc is not None
            G.append(acc)
        shape = S[0].shape
        new = np.empty(shape + (64,), dtype=S[0].dtype)
        for f in range(64):
            new[..., f] = G[POP[f]]
        fresh = list(range(6*k+3, 6*k+9))
        # f's bit p (p=5 most significant in reshape order) -> fresh[...]; reshape (64,) -> (2,)*6 big-endian
        self.t = new.reshape(shape + (2,)*6)
        self.names = rest + fresh   # big-endian: first of the six axes is bit 5 of f; any fixed order is fine (symmetric)
        self.G = G; self.rest = rest
        return self

    def missing_count(self):
        return int(self.t.size - np.count_nonzero(self.t))

    def canon(self):
        """Missing table with axes sorted by name, as a packed byte string."""
        order = sorted(range(len(self.names)), key=lambda q: self.names[q])
        return np.packbits(np.transpose(self.t != 0, order).ravel()).tobytes()

def run(W, pairs, count=False):
    s = State(W, count)
    for p in pairs: s.birth(*p)
    return s

if __name__ == '__main__':
    W0 = {0, 1, 3, 5, 7, 8}
    t0 = time.time()
    A = [(1, 2), (3, 4), (5, 6), (7, 9), (8, 15)]
    B = [(1, 2), (3, 4), (5, 6), (7, 15), (8, 9)]
    sa = run(W0, A); ca = sa.canon(); ma = sa.missing_count(); del sa
    sb = run(W0, B); cb = sb.canon(); mb = sb.missing_count(); del sb
    print('law A,B missing', ma, mb, 'equal tables', ca == cb, f'{time.time()-t0:.1f}s', flush=True)
