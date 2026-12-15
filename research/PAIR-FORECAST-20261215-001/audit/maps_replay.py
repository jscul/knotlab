"""Direct named Boolean elimination for the certificates. No physical-tree reductions."""

import argparse
import json
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from math import comb
from pathlib import Path
from time import perf_counter


class Diagram:
    def __init__(self, order):
        self.order = order
        self.nodes = [(len(order), 0, 0), (len(order), 1, 1)]
        self.unique = {}
        self.apply_cache = {}

    def make(self, k, low, high):
        if low == high:
            return low
        triple = k, low, high
        if triple not in self.unique:
            self.unique[triple] = len(self.nodes)
            self.nodes.append(triple)
        return self.unique[triple]

    def apply(self, both, a, b):
        if a == b:
            return a
        if a > b:
            a, b = b, a
        if a <= 1:
            if both:
                return 0 if a == 0 else b
            return 1 if a == 1 else b
        key = both, a, b
        if key not in self.apply_cache:
            i, la, ha = self.nodes[a]
            j, lb, hb = self.nodes[b]
            k = min(i, j)
            if i > k:
                la = ha = a
            if j > k:
                lb = hb = b
            self.apply_cache[key] = self.make(k, self.apply(both, la, lb), self.apply(both, ha, hb))
        return self.apply_cache[key]

    def by_weight(self, names, weights):
        order = sorted(self.order[x] for x in names)
        @cache
        def fill(k, w):
            return int(w in weights) if k == len(order) else self.make(
                order[k], fill(k + 1, w), fill(k + 1, w + 1))
        return fill(0, 0)

    def fixes(self, root, bits):
        values = {self.order[x]: v for x, v in bits.items()}
        last = max(values)
        @cache
        def visit(node):
            k, left, right = self.nodes[node]
            if k > last:
                return node
            if k in values:
                return visit(right if values[k] else left)
            return self.make(k, visit(left), visit(right))
        return visit(root)

    def count(self, root, living):
        at = {self.order[x]: j for j, x in enumerate(sorted(living, key=self.order.get))}
        at[len(self.order)] = len(living)
        @cache
        def below(node):
            if node < 2:
                return node
            k, lo, hi = self.nodes[node]
            lower = at[k] + 1
            return sum(below(n) << (at[self.nodes[n][0]] - lower) for n in (lo, hi))
        return below(root) << at[self.nodes[root][0]]

    def shrunk(self, root):
        out = Diagram(self.order)
        @cache
        def clone(i):
            if i < 2:
                return i
            k, lo, hi = self.nodes[i]
            return out.make(k, clone(lo), clone(hi))
        return out, clone(root)


def parts_of(arm):
    return [arm['small_common'], *arm['odd_spectators'], *arm['even_sixes'], *arm['data']]


def ordering(tape, parts):
    birth_groups = [tuple(range(1, 9))] + [tuple(range(9 + 6*j, 15 + 6*j)) for j in range(len(tape))]
    labels = {}
    for part, spec in enumerate(parts):
        for group, members in enumerate([*spec['mixed'], spec['free']]):
            for x in members:
                labels[x] = part, group
    from_children = {}
    order_data = {}
    for j in reversed(range(len(birth_groups))):
        names = birth_groups[j]
        existing = [labels[x] for x in names if x in labels]
        if not existing:
            existing = [from_children[x] for x in names if x in from_children]
        label = Counter(existing).most_common(1)[0][0] if existing else (0, 0)
        for x in names:
            order_data[x] = label, j, x
        if j:
            for x in tape[j-1]:
                from_children[x] = label
    order = sorted(order_data, key=order_data.get)
    return {x: i for i, x in enumerate(order)}


def replay(tape, parts=(), prefix=None):
    d = Diagram(ordering(tape, parts))
    living = set(range(1, 9))
    root = d.by_weight(living, (2, 4, 6))
    max_live = 0
    for j, (a, b) in enumerate(tape[:prefix]):
        assert a != b and {a, b} <= living
        new = tuple(range(9 + 6*j, 15 + 6*j))
        branch = [d.fixes(root, {a:i, b:k}) for i,k in product(range(2), repeat=2)]
        even = d.apply(True, d.apply(True, branch[1], branch[2]), d.by_weight(new, (2, 4)))
        odd = d.apply(True, d.apply(True, branch[0], branch[3]), d.by_weight(new, (1, 3, 5)))
        root = d.apply(False, even, odd)
        assert root
        living.difference_update((a, b))
        living.update(new)
        d, root = d.shrunk(root)
        max_live = max(max_live, len(d.nodes))
    return d, root, living, max_live


def expected(d, parts):
    root = 1
    for spec in reversed(parts):
        names = spec['free'] + sum(spec['mixed'], [])
        piece = d.by_weight(names, range(spec['parity'], len(names) + 1, 2))
        for g in spec['mixed']:
            piece = d.apply(True, piece, d.by_weight(g, range(1, len(g))))
        root = d.apply(True, root, piece)
    return root


def check_product(receipt, arm, prefix):
    info = receipt[arm]
    parts = parts_of(info)
    d, root, living, peak = replay(info['payments'], parts, prefix)
    checked = prefix is None or prefix >= len(info['payments'])
    if checked:
        assert root == expected(d, parts)
    return dict(arm=arm, meetings=min(len(info['payments']), prefix or 10**8), names=len(living),
                maximum_live_nodes=peak, exact_factor_match=checked, missing=d.count(root, living))


def role_groups(tape):
    paid = set(sum(tape, []))
    cohorts = [range(1, 9)] + [range(9 + 6*j, 15 + 6*j) for j in range(len(tape))]
    surviving = [[x for x in g if x not in paid] for g in cohorts]
    return [g for g in surviving if g]


def pair_raw(d, root, living, a, b):
    # Global complementation gives the same mass in the other disagreeing orientation.
    missing = 2*d.count(d.fixes(root, {a: 0, b: 1}), living - {a, b})
    return 2 ** (len(living) - 1) - missing


def can_flip(d, root, marks):
    # At one common exterior, all local fillings of at least one parity must be missing.
    for target in range(2):
        joint = 1
        for bits in product(range(2), repeat=len(marks)):
            if sum(bits) % 2 == target:
                joint = d.apply(True, joint, d.fixes(root, dict(zip(marks, bits))))
                if not joint:
                    break
        if joint:
            return True
    return False


def check_rank_nine(receipt):
    answers = []
    raw = []
    mapping = {int(i): j for i,j in receipt['correspondence'].items()}
    for tape in receipt['tapes']:
        d, root, living, peak = replay(tape)
        groups = role_groups(tape)
        values = {}
        hosts = Counter()
        for i, g in enumerate(groups):
            for j, h in enumerate(groups[i:], i):
                reps = list(combinations(g, 2)) if i == j else list(product(g, h))
                if not reps:
                    continue
                a, b = reps[0]
                assert can_flip(d, root, (a, b))
                value = pair_raw(d, root, living, a, b)
                values.update({tuple(sorted(p)): value for p in reps})
                host = 6
                for cells in groups:
                    other = [k for k in cells if k not in (a, b)]
                    if other and can_flip(d, root, (a, b, other[0])):
                        host += len(other)
                hosts[host] += len(reps)
        n = len(living)
        price = sum(Fraction(30*freq, comb(n, 2)*(n+4)*(size-1)) for size,freq in hosts.items())
        raw.append(values)
        answers.append(dict(missing=d.count(root, living), host_frequencies=sorted(hosts.items()),
                            price=str(price), maximum_live_nodes=peak))
    assert {tuple(sorted((mapping[a], mapping[b]))): v for (a, b), v in raw[0].items()} == raw[1]
    assert len(raw[0]) == comb(44, 2) and answers[0]['price'] != answers[1]['price']
    return answers


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('receipt', type=Path)
    p.add_argument('--arm', choices=['A', 'B', 'both'], default='both')
    p.add_argument('--prefix', type=int)
    p.add_argument('--line', type=int)
    args = p.parse_args()
    t = perf_counter()
    if args.line:
        data = json.loads(args.receipt.read_text().splitlines()[args.line - 1])
        print(json.dumps(check_rank_nine(data)), flush=True)
    else:
        data = json.loads(args.receipt.read_text())
        for arm in ('AB' if args.arm == 'both' else args.arm):
            print(json.dumps(check_product(data, arm, args.prefix)), flush=True)
    print('seconds', round(perf_counter() - t, 3))
