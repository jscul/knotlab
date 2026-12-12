"""Exact sums of allowed physical six-letter words."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, product


def full_part(depth, padding=()):
    if depth == 0:
        return (None, None) if 0 in padding else None
    half = 1 << (depth - 1)
    return (full_part(depth - 1, tuple(i for i in padding if i < half)),
            full_part(depth - 1, tuple(i - half for i in padding if i >= half)))


def roster_for(parts, switch=False):
    assert len(parts) == 4
    next_name = 1

    def pair():
        nonlocal next_name
        old = next_name
        next_name += 2
        return old, old + 1

    center = pair()
    arms = tuple(pair() for _ in parts)
    order = (0, 2, 1, 3) if switch else (0, 1, 2, 3)
    roster = [(*center, *arms[order[i]], *arms[order[i + 1]]) for i in (0, 2)]

    def write(part, incoming):
        if part is None:
            return (incoming,)
        left, right = pair(), pair()
        roster.append((*incoming, *left, *right))
        return write(part[0], left) + write(part[1], right)

    terminal_pairs = tuple(write(part, pending) for part, pending in zip(parts, arms))
    return tuple(roster), terminal_pairs


def primitive(bits):
    return sum(bits) in (0, 1, 3, 5, 6)


def visible_groups(roster):
    occurrences = Counter(n for row in roster for n in row)
    assert set(occurrences.values()) <= {1, 2}
    return tuple(tuple(sorted(n for n in row if occurrences[n] == 1)) for row in roster)


def physical_tree(roster):
    result = {i: {} for i in range(len(roster))}
    for (i, row), (j, other) in combinations(enumerate(roster), 2):
        shared = tuple(sorted(set(row) & set(other)))
        if shared:
            assert len(shared) == 2
            result[i][j] = result[j][i] = shared
    assert sum(map(len, result.values())) == 2 * (len(roster) - 1)
    return result


def raw_count(roster, pins):
    unobserved = sorted(set(n for row in roster for n in row) - pins.keys())
    values = pins.copy()
    ways = 0
    for word in product((0, 1), repeat=len(unobserved)):
        values.update(zip(unobserved, word))
        ways += all(primitive(tuple(values[n] for n in row)) for row in roster)
    return ways


class PhysicalCounter:
    def __init__(self, roster):
        self.roster = roster
        self.groups = visible_groups(roster)
        self.tree = physical_tree(roster)
        self.visible = tuple(sorted(n for group in self.groups for n in group))
        self.messages = self._compile(0, -1)[1]

    def _compile(self, at, parent):
        local = self.roster[at]
        children = sorted(self.tree[at].keys() - {parent})
        outgoing = [self._compile(n, at) for n in children]
        learned = set(self.groups[at]).union(*(names for names, _ in outgoing))

        def state(index, word):
            a, b = self.tree[at][index]
            return 2 * word[local.index(a)] + word[local.index(b)]

        states = [(word, state(parent, word) if parent >= 0 else 0,
                   tuple(state(n, word) for n in children))
                  for word in product((0, 1), repeat=6) if primitive(word)]

        @lru_cache(maxsize=None)
        def calc(pins):
            values = dict(pins)
            local_pins = tuple((local.index(n), values[n]) for n in self.groups[at] if n in values)
            counts = [solve(tuple((n, b) for n, b in pins if n in side)) for side, solve in outgoing]
            totals = [0] * (4 if parent >= 0 else 1)
            for word, incoming, child_states in states:
                if all(word[i] == b for i, b in local_pins):
                    amount = 1
                    for message, p in zip(counts, child_states):
                        amount *= message[p]
                    totals[incoming] += amount
            return tuple(totals)

        return learned, calc

    def count(self, pins=None):
        return self.messages(tuple(sorted(pins.items())) if pins else ())[0]


ORDERED_PAIRS = tuple(product((0, 1), repeat=2))
TRIPLES = tuple(tuple((j, k) for j, k in product(range(4), repeat=2)
                      if primitive((*ORDERED_PAIRS[i], *ORDERED_PAIRS[j], *ORDERED_PAIRS[k]))) for i in range(4))


@lru_cache(maxsize=None)
def combine(left, right):
    return tuple(sum(left[j] * right[k] for j, k in good) for good in TRIPLES)


def word_pins(pairs, states):
    return {n: bit for pair, i in zip(pairs, states) for n, bit in zip(pair, ORDERED_PAIRS[i])}
