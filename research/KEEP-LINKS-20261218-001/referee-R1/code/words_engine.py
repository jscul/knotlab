"""Word-level engine: explicit allowed tables over living names, grown by existential projection (words.py's pay, any W).

names: list of (knot, index) in axis order.  A: boolean array with one axis of size 2 per living name (True = allowed).
pay(x, y): new table over (rest, six fresh) = OR over values of x, y of [A(rest, x, y) and (ones among fresh + x + y) in W].
"""
import numpy as np

POP6 = np.array([bin(i).count('1') for i in range(64)])


class WState:
    def __init__(self, W):
        self.W = W
        self.names = [(0, i) for i in range(8)]
        pop = np.array([bin(i).count('1') for i in range(256)])
        A = np.array([(W >> int(p)) & 1 for p in pop], dtype=bool)
        # bit i of index = name i ; axes in order names[0..7] with names[0] the LAST bit -> use explicit construction
        self.A = A.reshape((2,) * 8)  # axis j <-> bit (7 - j); symmetric anyway
        self.R = 1

    def pay(self, x, y):
        """x, y: positions (axes) of two living names."""
        n = len(self.names)
        rest = [i for i in range(n) if i not in (x, y)]
        A = np.transpose(self.A, rest + [x, y]).reshape(-1, 4)       # columns: (bx, by) = 00, 01, 10, 11
        K = np.zeros((4, 64), dtype=bool)
        for j in range(4):
            s = (j >> 1) + (j & 1)
            K[j] = [(self.W >> int(p + s)) & 1 for p in POP6]
        new = np.zeros((A.shape[0], 64), dtype=bool)
        for j in range(4):
            new |= A[:, j:j + 1] & K[j:j + 1, :]
        self.names = [self.names[i] for i in rest] + [(self.R, i) for i in range(6)]
        self.R += 1
        self.A = new.reshape((2,) * len(self.names))

    def count_table(self, living):
        """Missing table projected to count vectors; asserts symmetry inside each knot. Returns bool array shape living+1."""
        R = len(living)
        miss = ~self.A
        knots = np.array([k for k, _ in self.names])
        n = len(self.names)
        idx = np.indices((2,) * n).reshape(n, -1)
        cv = np.zeros((R, idx.shape[1]), dtype=np.int64)
        for j in range(n):
            cv[knots[j]] += idx[j]
        flat = miss.reshape(-1)
        shape = tuple(x + 1 for x in living)
        lin = np.ravel_multi_index(tuple(cv), shape)
        tot = np.bincount(lin, minlength=int(np.prod(shape)))
        on = np.bincount(lin, weights=flat, minlength=int(np.prod(shape)))
        assert ((on == 0) | (on == tot)).all(), 'table not symmetric inside knots'
        return (on > 0).reshape(shape)

    def legal_names(self):
        """Set of (axis i, axis j) i<j: two missing words differ exactly at names i and j."""
        miss = ~self.A
        n = len(self.names)
        flat = miss.reshape(-1)
        N = flat.size
        ar = np.arange(N)
        out = set()
        for i in range(n):
            for j in range(i + 1, n):
                bi = 1 << (n - 1 - i); bj = 1 << (n - 1 - j)
                if (flat & flat[ar ^ bi ^ bj]).any():
                    out.add((i, j))
        return out
