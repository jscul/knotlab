"""Small exact Boolean decision diagrams for eliminating physical names."""

from collections import Counter


class Diagram:
    def __init__(self):
        self.nodes = [(float("inf"), 0, 0), (float("inf"), 1, 1)]
        self.unique = {}
        self.complements = {0: 1, 1: 0}
        self.conjunctions = {}
        self.cofactors = {}
        self.weights = {}

    def node(self, name, low, high):
        if low == high:
            return low
        key = (name, low, high)
        if key not in self.unique:
            self.unique[key] = len(self.nodes)
            self.nodes.append(key)
        return self.unique[key]

    def negate(self, root):
        if root not in self.complements:
            name, low, high = self.nodes[root]
            negation = self.node(name, self.negate(low), self.negate(high))
            self.complements[root] = negation
            self.complements[negation] = root
        return self.complements[root]

    def both(self, first, second):
        if first == second or second == 1:
            return first
        if first == 1:
            return second
        if first == 0 or second == 0 or self.complements.get(first) == second:
            return 0
        key = tuple(sorted((first, second)))
        if key not in self.conjunctions:
            a, lo_a, hi_a = self.nodes[first]
            b, lo_b, hi_b = self.nodes[second]
            if a < b:
                lo_b = hi_b = second
            elif b < a:
                lo_a = hi_a = first
            self.conjunctions[key] = self.node(min(a, b), self.both(lo_a, lo_b), self.both(hi_a, hi_b))
        return self.conjunctions[key]

    def either(self, first, second):
        return self.negate(self.both(self.negate(first), self.negate(second)))

    def all(self, factors):
        result = 1
        for factor in factors:
            result = self.both(result, factor)
        return result

    def any(self, factors):
        return self.negate(self.all(self.negate(factor) for factor in factors))

    def fix(self, root, name, bit):
        top, low, high = self.nodes[root]
        if top > name:
            return root
        if top == name:
            return high if bit else low
        key = (root, name, bit)
        if key not in self.cofactors:
            self.cofactors[key] = self.node(top, self.fix(low, name, bit), self.fix(high, name, bit))
        return self.cofactors[key]

    def hide(self, root, name):
        return self.either(self.fix(root, name, 0), self.fix(root, name, 1))

    def weight(self, names, weights):
        key = (tuple(sorted(names)), tuple(sorted(weights)))
        if key not in self.weights:
            order, targets = key
            by_weight = [int(n in targets) for n in range(len(order) + 1)]
            for name in reversed(order):
                by_weight = [self.node(name, low, high) for low, high in zip(by_weight, by_weight[1:])]
            self.weights[key] = by_weight[0]
        return self.weights[key]

    def physical_knot(self, names):
        assert len(set(names)) == 6
        return self.weight(names, (0, 1, 3, 5, 6))

    def parity(self, names, target):
        even, odd = 1, 0
        for name in sorted(names, reverse=True):
            even, odd = self.node(name, even, odd), self.node(name, odd, even)
        return even if target == 0 else odd

    def count(self, root, names):
        rank = {name: index for index, name in enumerate(sorted(names))}
        counts = {0: (len(rank), 0), 1: (len(rank), 1)}
        for current in self.reachable(root):
            name, low, high = self.nodes[current]
            index = rank[name]
            lo_at, lo_count = counts[low]
            hi_at, hi_count = counts[high]
            counts[current] = (index, (lo_count << (lo_at - index - 1)) + (hi_count << (hi_at - index - 1)))
        index, ways = counts[root]
        return ways << index

    def reachable(self, root):
        visited = {0, 1}
        todo = [root]
        while todo:
            current = todo.pop()
            if current not in visited:
                visited.add(current)
                todo.extend(self.nodes[current][1:])
        return sorted(visited - {0, 1})

    def copy_to(self, root, target):
        translated = {0: 0, 1: 1}
        for current in self.reachable(root):
            name, low, high = self.nodes[current]
            translated[current] = target.node(name, translated[low], translated[high])
        return translated[root]

    def evaluate(self, root, word):
        while root >= 2:
            name, low, high = self.nodes[root]
            root = high if word[name] else low
        return root == 1

    def example(self, root, names):
        if root == 0:
            return None
        values = {}
        while root >= 2:
            name, low, high = self.nodes[root]
            values[name] = int(low == 0)
            root = high if low == 0 else low
        return "".join(str(values.get(name, 0)) for name in sorted(names))


def occurrences(roster):
    return Counter(name for knot in roster for name in knot)


def physical_read(diagram, roster, observed):
    """Project the whole conjunction from an unordered physical record."""
    raw = tuple(frozenset(knot) for knot in roster)
    masked = set().union(*raw) - set(observed)
    factors = [(names, diagram.physical_knot(names)) for names in raw]
    for name in sorted(masked):
        keep = []
        touches = []
        for names, factor in factors:
            (touches if name in names else keep).append((names, factor))
        if touches:
            result = diagram.hide(diagram.all(factor for _, factor in touches), name)
            if result == 0:
                return 0
            if result != 1:
                scope = frozenset.union(*(names for names, _ in touches)) - {name}
                keep.append((scope, result))
        factors = keep
    factors.sort(key=lambda entry: tuple(sorted(entry[0])), reverse=True)
    return diagram.all(factor for _, factor in factors)
