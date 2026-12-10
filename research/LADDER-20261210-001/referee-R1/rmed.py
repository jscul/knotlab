"""Referee R1's own code (imports none of the authors' modules).

Media of the class, transcribed from proof.md / instrument.md by hand:
  kinds with a direction d_T; meetings (IN1, IN2 -> OUT) at every index; seeds on stream blocks;
  'middle' kinds are linked through a middle block (irrelevant for the closure on stream blocks).
Forward closure on a region [i0,i1) x [j0,j1): seeds; T at s gives T at s + d_T; IN1 and IN2 at s give OUT at s.
"""
from collections import deque, defaultdict

MEDIA = {
    'rung1': dict(dirs={'H': (1, 0), 'V': (0, 1)}, meets=[], middle=['H'], seeds=[('V', 2, 0)]),
    'rung2': dict(dirs={'H': (1, 0), 'G': (1, 0), 'V': (0, 1), 'R': (1, -1)},
                  meets=[('V', 'G', 'R'), ('R', 'H', 'V')], middle=['H', 'G'],
                  seeds=[('H', 0, 0), ('G', 0, 5), ('V', 2, 0)]),
    'rung3': dict(dirs={'H': (1, 0), 'D': (1, 1), 'V': (0, 1), 'R': (1, -1), 'P': (0, 1), 'Q': (0, 1),
                        'E': (1, 0), 'L': (-1, 1), 'Z': (-1, 1)},
                  meets=[('V', 'D', 'R'), ('R', 'H', 'V'), ('E', 'Q', 'L'), ('L', 'P', 'E'), ('V', 'E', 'Z')],
                  middle=['H', 'E'],
                  seeds=[('H', 0, 0), ('D', 0, 0), ('V', 1, 0), ('P', 2, 1), ('Q', 5, 1), ('E', 2, 1)]),
    'control': dict(dirs={'H': (1, 0), 'G': (1, 0), 'V': (0, 1), 'R': (1, -1), 'P': (0, 1), 'Q': (0, 1),
                          'E': (1, 0), 'L': (-1, 1), 'Z': (-1, 1)},
                    meets=[('V', 'G', 'R'), ('R', 'H', 'V'), ('E', 'Q', 'L'), ('L', 'P', 'E'), ('V', 'E', 'Z')],
                    middle=['H', 'G', 'E'],
                    seeds=[('H', 0, 0), ('G', 0, 4), ('V', 2, 0), ('P', 2, 1), ('Q', 5, 1), ('E', 2, 1)]),
}


class Closure:
    def __init__(self, med, i0, i1, j0, j1):
        self.med, self.i0, self.i1, self.j0, self.j1 = med, i0, i1, j0, j1
        self.kinds = list(med['dirs'])
        self.ki = {T: n for n, T in enumerate(self.kinds)}
        self.NI, self.NJ = i1 - i0, j1 - j0
        self.made = bytearray(len(self.kinds) * self.NI * self.NJ)
        self._run()

    def inside(self, i, j):
        return self.i0 <= i < self.i1 and self.j0 <= j < self.j1

    def key(self, T, i, j):
        return (self.ki[T] * self.NI + (i - self.i0)) * self.NJ + (j - self.j0)

    def has(self, T, i, j):
        return self.inside(i, j) and self.made[self.key(T, i, j)] == 1

    def _run(self):
        med = self.med
        by_in = defaultdict(list)
        for a, b, c in med['meets']:
            by_in[a].append((b, c)); by_in[b].append((a, c))
        q = deque()
        made = self.made

        def add(T, i, j):
            if self.inside(i, j):
                k = self.key(T, i, j)
                if not made[k]:
                    made[k] = 1; q.append((T, i, j))
        for T, i, j in med['seeds']:
            add(T, i, j)
        dirs = med['dirs']
        while q:
            T, i, j = q.popleft()
            di, dj = dirs[T]
            add(T, i + di, j + dj)
            for other, out in by_in[T]:
                if self.has(other, i, j):
                    add(out, i, j)

    def blocks(self, T):
        out = []
        t = self.ki[T]
        base = t * self.NI * self.NJ
        for a in range(self.NI):
            row = base + a * self.NJ
            seg = self.made[row:row + self.NJ]
            if 1 in seg:
                for b in range(self.NJ):
                    if seg[b]:
                        out.append((a + self.i0, b + self.j0))
        return out

    def starts(self, T):
        di, dj = self.med['dirs'][T]
        return [(i, j) for (i, j) in self.blocks(T) if not self.has(T, i - di, j - dj)]

    def firings_at(self, T, i, j):
        """meetings whose output is T and both of whose inputs are made at (i, j)"""
        return [(a, b) for a, b, c in self.med['meets'] if c == T and self.has(a, i, j) and self.has(b, i, j)]

    def stream_start(self, T, i, j):
        di, dj = self.med['dirs'][T]
        while self.has(T, i - di, j - dj):
            i, j = i - di, j - dj
            if not self.inside(i - di, j - dj):
                return (T, i, j, 'cut')   # runs out of the region backwards
        return (T, i, j)
