"""Exact fixed-law search with binomial weights on surviving supplier groups."""

import argparse
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations_with_replacement, permutations, product
from math import comb, prod


def legal_pattern(pattern, sizes):
    return all(pattern.count(i) <= size for i, size in enumerate(sizes))


def canon(kind, groups):
    if kind == 'single':
        return tuple(sorted(groups))
    if kind == 'overlap':
        return (groups[0], *sorted(groups[1:]))
    return sum(sorted((tuple(sorted(groups[:2])), tuple(sorted(groups[2:])))), ())


def questions(sizes):
    for kind, length in (('single', 2), ('overlap', 3), ('disjoint', 4)):
        for groups in product(range(len(sizes)), repeat=length):
            if groups == canon(kind, groups) and legal_pattern(groups, sizes):
                yield kind, groups


class State:
    def __init__(self, arity, forbidden, sizes, rows, history=()):
        self.arity = arity
        self.forbidden = forbidden
        self.sizes = sizes
        self.rows = frozenset(rows)
        self.history = history
        self.step = []
        stride = 1
        for s in sizes:
            self.step.append(stride)
            stride *= s + 1
        self.bits = sum(1 << self.code(w) for w in self.rows)
        self.mass = sum(prod(comb(s, n) for s, n in zip(sizes, w)) for w in self.rows)

    def code(self, w):
        return sum(n * stride for n, stride in zip(w, self.step))

    @cache
    def exterior(self, marked):
        ranges = [range(s - k + 1) for s, k in zip(self.sizes, marked)]
        return sum(1 << self.code(w) for w in product(*ranges))

    def arm_section(self, groups, choices):
        """Bitset of unmarked weight tuples at the specified marked bits."""
        shift = sum(self.step[g] for i, g in enumerate(groups) if choices & (1 << i))
        return self.bits >> shift

    @cache
    def read(self, kind, groups):
        marked = tuple(groups.count(i) for i in range(len(self.sizes)))
        exterior = self.exterior(marked)
        sets = [self.arm_section(groups, k) for k in range(1 << len(groups))]
        if kind == 'single':
            return any(exterior & sets[k] & sets[k ^ 3] for k in range(4))
        q = 5 if kind == 'overlap' else 12
        return any(exterior & sets[k] & sets[k ^ 3] & sets[k ^ q] & ~sets[k ^ 3 ^ q]
                   for k in range(len(sets)))

    @cache
    def pair(self, i, j):
        marked = tuple((k == i) + (k == j) for k in range(len(self.sizes)))
        diff = loss = 0
        ranges = [range(s - k + 1) for s, k in zip(self.sizes, marked)]
        for w in product(*ranges):
            mass = prod(comb(s - k, z) for s, k, z in zip(self.sizes, marked, w))
            both = []
            for bit in (i, j):
                full = list(w)
                full[bit] += 1
                both.append(tuple(full) in self.rows)
            diff += sum(both) * mass
            loss += (both[0] != both[1]) * mass
        return (1 << (sum(self.sizes)-1)) - diff, Fraction(loss, self.mass)

    def pay(self, i, j):
        rem = [n - (i == k) - (j == k) for k, n in enumerate(self.sizes)]
        f = self.forbidden
        fresh = self.arity - 2
        eq = tuple(y for y in range(fresh+1) if y+1 in f)
        opp = tuple(y for y in range(fresh+1) if y in f and y+2 in f)
        rows = set()
        for w in product(*(range(s+1) for s in rem)):
            masks = [list(w) for _ in range(4)]
            for mask in range(4):
                masks[mask][i] += mask & 1
                masks[mask][j] += (mask >> 1) & 1
            ok = [tuple(v) in self.rows for v in masks]
            kept = tuple(z for z, s in zip(w, rem) if s)
            if ok[0] and ok[3]:
                rows.update(kept+(y,) for y in eq)
            if ok[1] and ok[2]:
                rows.update(kept+(y,) for y in opp)
        if rows:
            return State(self.arity, f, tuple(s for s in rem if s) + (fresh,), rows,
                         self.history + ((i, j),))


def agrees(left, right, cells, only_bits=True):
    sizes = tuple(n for _, _, n in cells)
    for kind, groups in questions(sizes):
        a = canon(kind, tuple(cells[g][0] for g in groups))
        b = canon(kind, tuple(cells[g][1] for g in groups))
        if left.read(kind, a) != right.read(kind, b):
            return False
    if only_bits:
        return True
    for i, j in combinations_with_replacement(range(len(cells)), 2):
        if i == j and sizes[i] == 1:
            continue
        a, b = cells[i][:2]
        c, d = cells[j][:2]
        if left.pair(*sorted((a, c))) != right.pair(*sorted((b, d))):
            return ((a, c), (b, d), left.pair(*sorted((a, c))), right.pair(*sorted((b, d))))
    return False


def data(state):
    """Merge only individual-name transpositions that preserve every measured bit."""
    k = len(state.sizes)
    classes = []
    for i in range(k):
        for block in classes:
            j = block[0]
            common = [(g, g, n-(g in (i, j))) for g, n in enumerate(state.sizes)]
            cells = [(g, h, n) for g, h, n in common if n] + [(i, j, 1), (j, i, 1)]
            if agrees(state, state, cells):
                discrepancy = agrees(state, state, cells, only_bits=False)
                if discrepancy:
                    return None, (state, state, cells, discrepancy)
                block.append(i)
                break
        else:
            classes.append([i])
    return classes, None


def mappings(left, right, a, b):
    """One canonical matching for each permutation of whole interchangeable classes."""
    sizes_a = [sum(left.sizes[i] for i in group) for group in a]
    sizes_b = [sum(right.sizes[i] for i in group) for group in b]
    for perm in permutations(range(len(b))):
        if [sizes_b[i] for i in perm] != sizes_a:
            continue
        cells = Counter()
        for idx, other in enumerate(perm):
            x = [i for i in a[idx] for _ in range(left.sizes[i])]
            y = [i for i in b[other] for _ in range(right.sizes[i])]
            cells.update(zip(x, y))
        yield [(i, j, size) for (i, j), size in cells.items()]


def find(law, depth):
    arity, f = law
    seed = State(arity, f, (arity,), [(s,) for s in f])
    level = [seed]
    for rank in range(depth+1):
        seen = {}
        for state in level:
            classes, witness = data(state)
            if witness:
                return witness
            key = tuple(sorted(sum(state.sizes[i] for i in g) for g in classes))
            for left, other_classes in seen.get(key, []) + [(state, classes)]:
                for cells in mappings(left, state, other_classes, classes):
                    if agrees(left, state, cells):
                        discrepancy = agrees(left, state, cells, only_bits=False)
                        if discrepancy:
                            return left, state, cells, discrepancy
            seen.setdefault(key, []).append((state, classes))
        if rank < depth:
            following = []
            for state in level:
                for i, j in combinations_with_replacement(range(len(state.sizes)), 2):
                    if i != j or state.sizes[i] >= 2:
                        child = state.pay(i, j)
                        if child:
                            following.append(child)
            level = following
    return None


def laws(max_arity, include_frozen=False):
    preferred = [(8, (3, 5)), (8, (0, 3, 5, 8))]
    for law in preferred:
        if law[0] <= max_arity:
            yield law
    for arity in range(4, max_arity+1, 2):
        for mask in range(1, 1 << (arity//2+1)):
            weights = [i for i in range(arity+1) if mask & (1 << min(i, arity-i))]
            if any(i+1 in weights for i in weights):
                continue
            law = (arity, tuple(weights))
            if law not in preferred and (include_frozen or law != (8, (0, 2, 6, 8))):
                yield law


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--depth', type=int, default=3)
    parser.add_argument('--count', type=int, default=2)
    parser.add_argument('--max-arity', type=int, default=10)
    args = parser.parse_args()
    for number, law in enumerate(laws(args.max_arity)):
        if number >= args.count:
            break
        witness = find(law, args.depth)
        print(law, flush=True)
        if witness:
            a, b, cells, d = witness
            print(a.sizes, a.history, b.sizes, b.history, cells, d, flush=True)
            for state in (a, b):
                print('all pairs eligible:', all(state.pay(i, j) for i, j in
                      combinations_with_replacement(range(len(state.sizes)), 2)
                      if i != j or state.sizes[i] >= 2))
            break
