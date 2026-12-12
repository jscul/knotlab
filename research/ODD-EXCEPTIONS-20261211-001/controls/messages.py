"""Two-bit messages on physical holder/block incidences."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cache
from itertools import combinations
from math import prod


def bit(word, index):
    return (word >> index) & 1


def pack(word, positions):
    return sum(bit(word, position) << index for index, position in enumerate(positions))


@dataclass(frozen=True)
class Rule:
    names: tuple
    allowed: frozenset

    def k2(self):
        return all(word in self.allowed or (word ^ (1 << i)) in self.allowed
                   for word in range(1 << len(self.names)) for i in range(len(self.names)))


@cache
def e8_allowed():
    return frozenset(word for word in range(256) if word.bit_count() in (0, 1, 3, 5, 7, 8))


def e8(names):
    assert len(names) == len(set(names)) == 8
    return Rule(tuple(names), e8_allowed())


def from_test(names, test):
    return Rule(tuple(names), frozenset(word for word in range(1 << len(names)) if test(word)))


def ownership(rules):
    owners = defaultdict(list)
    for holder, row in enumerate(rules):
        assert len(row.names) == len(set(row.names))
        for name in row.names:
            owners[name].append(holder)
    assert all(len(found) in (1, 2) for found in owners.values())
    return {name: tuple(found) for name, found in owners.items()}


def block_edges(n, owners):
    """Use depth-first low points on the simple holder graph; retain all names per link."""
    neighbors = [set() for _ in range(n)]
    for link in set(owners.values()):
        if len(link) == 2:
            v, w = link
            neighbors[v].add(w)
            neighbors[w].add(v)
    discovered, low, stack, blocks = {}, {}, [], []

    def visit(v, parent):
        discovered[v] = low[v] = len(discovered)
        for w in sorted(neighbors[v]):
            if w == parent:
                continue
            link = tuple(sorted((v, w)))
            if w not in discovered:
                stack.append(link)
                visit(w, v)
                low[v] = min(low[v], low[w])
                if low[w] >= discovered[v]:
                    block = []
                    while not block or block[-1] != link:
                        block.append(stack.pop())
                    blocks.append(tuple(sorted(block)))
            elif discovered[w] < discovered[v]:
                low[v] = min(low[v], discovered[w])
                stack.append(link)

    visit(0, None)
    assert len(discovered) == n and not stack
    return tuple(sorted(blocks))


@cache
def local_signatures(allowed, exterior, groups):
    encoded = []
    for a in allowed:
        sig = sum(((a & mask).bit_count() % 2) << j for j, mask in enumerate(groups))
        encoded.append((pack(a, exterior), sig))
    return frozenset(encoded)


class Model:
    def __init__(self, rules):
        self.rules = rules
        self.n = len(rules)
        owners = ownership(rules)
        name_by_pair = defaultdict(list)
        for name, link in owners.items():
            if len(link) == 2:
                name_by_pair[link].append(name)
        self.blocks = block_edges(self.n, owners)
        self.exterior = tuple(sorted(name for name, row in owners.items() if len(row) == 1))
        group_names = [dict() for _ in rules]
        self.block_holders = []
        self.group_names = group_names
        for node, edges in enumerate(self.blocks, self.n):
            incident = defaultdict(list)
            for v, w in edges:
                incident[v].extend(name_by_pair[v, w])
                incident[w].extend(name_by_pair[v, w])
            holders = tuple(sorted(incident))
            self.block_holders.append(holders)
            for v in holders:
                group_names[v][node] = tuple(sorted(incident[v]))
        self.incident_blocks = [tuple(g) for g in group_names]
        self.local_outside = []
        self.present = []
        for v, rule in enumerate(rules):
            index = {name: i for i, name in enumerate(rule.names)}
            outside = tuple(i for i, name in enumerate(rule.names) if len(owners[name]) == 1)
            self.local_outside.append(tuple(rule.names[i] for i in outside))
            masks = tuple(sum(1 << index[name] for name in group) for group in group_names[v].values())
            self.present.append(local_signatures(rule.allowed, outside, masks))
        self.links = tuple((v, b) for v, group in enumerate(group_names) for b in group)
        assert len(self.links) == self.n + len(self.blocks) - 1

    def blocked_local(self, pins, weights):
        tables = []
        for v, outside in enumerate(self.local_outside):
            candidates = []
            for word in range(1 << len(outside)):
                letters = tuple(bit(word, i) for i in range(len(outside)))
                if all(name not in pins or pins[name] == value for name, value in zip(outside, letters)):
                    weight = prod(weights.get(name, (1, 1))[value] for name, value in zip(outside, letters))
                    candidates.append((word, weight))
            tables.append(tuple(sum(weight for word, weight in candidates if (word, parity) not in self.present[v])
                                for parity in range(1 << len(self.incident_blocks[v]))))
        return tables

    def missing(self, pins=None, weights=None):
        pins = {} if pins is None else pins
        weights = {} if weights is None else weights
        assert set(pins) <= set(self.exterior) and set(weights) <= set(self.exterior)
        local_counts = self.blocked_local(pins, weights)

        def holder(v, parent):
            children = [(i, block(b, v)) for i, b in enumerate(self.incident_blocks[v]) if b != parent]
            sums = [0, 0]
            parent_index = self.incident_blocks[v].index(parent) if parent is not None else None
            for word, count in enumerate(local_counts[v]):
                if count:
                    term = count * prod(message[bit(word, i)] for i, message in children)
                    sums[bit(word, parent_index) if parent_index is not None else 0] += term
            return sums if parent_index is not None else sums[0]

        def block(b, parent):
            holders = self.block_holders[b - self.n]
            even, odd = 1, 0
            for v in holders:
                if v != parent:
                    zero, one = holder(v, b)
                    even, odd = even * zero + odd * one, even * one + odd * zero
            return (odd, even) if (len(holders) - 1) % 2 else (even, odd)

        return holder(0, None)

    def certificates(self, pins):
        """For tiny instances, enumerate the labels independently of tree messages."""
        assert set(pins) == set(self.exterior)
        answers = []
        values = {v: sum(pins[name] << i for i, name in enumerate(names)) for v, names in enumerate(self.local_outside)}
        for row in range(1 << len(self.links)):
            bits = {link: bit(row, i) for i, link in enumerate(self.links)}
            if any(sum(bits[v, b] for v in members) % 2 != (len(members) - 1) % 2
                   for b, members in enumerate(self.block_holders, self.n)):
                continue
            if any((values[v], sum(bits[v, b] << i for i, b in enumerate(groups))) in self.present[v]
                   for v, groups in enumerate(self.incident_blocks)):
                continue
            answers.append(bits)
        return answers


def literal_counts(rules, exterior=None, pins=None):
    """Enumerate every physical assignment, without using blocks."""
    owners = ownership(rules)
    pins = {} if pins is None else pins
    names = tuple(sorted(set(owners) - set(pins)))
    if exterior is None:
        exterior = tuple(name for name in names if len(owners[name]) == 1)
    at = {name: i for i, name in enumerate(names)}
    masks = tuple(tuple((name in pins, pins[name] if name in pins else at[name]) for name in row.names) for row in rules)
    ext_positions = tuple(at[n] for n in exterior)
    counts = [0] * (1 << len(exterior))
    for w in range(1 << len(names)):
        if all(sum((position if fixed else bit(w, position)) << i for i, (fixed, position) in enumerate(mask)) in row.allowed
               for mask, row in zip(masks, rules)):
            counts[pack(w, ext_positions)] += 1
    return counts


def restrict(rules, pins):
    remaining = []
    for row in rules:
        keep = tuple(i for i, name in enumerate(row.names) if name not in pins)
        permitted = frozenset(pack(word, keep) for word in row.allowed
                              if all(name not in pins or pins[name] == bit(word, i) for i, name in enumerate(row.names)))
        remaining.append(Rule(tuple(row.names[i] for i in keep), permitted))
    return tuple(remaining)


def components(rules):
    owners = ownership(rules)
    neighboring = [set() for _ in rules]
    for where in owners.values():
        if len(where) == 2:
            a, b = where
            neighboring[a].add(b)
            neighboring[b].add(a)
    unseen = set(range(len(rules)))
    found = []
    while unseen:
        component = {min(unseen)}
        frontier = list(component)
        while frontier:
            current = frontier.pop()
            added = neighboring[current] - component
            component.update(added)
            frontier.extend(sorted(added))
        found.append(tuple(sorted(component)))
        unseen.difference_update(component)
    return found


def restricted_missing(rules, pins):
    residual = restrict(rules, pins)
    models = [Model(tuple(residual[j] for j in group)) for group in components(residual)]
    sizes = tuple(2**len(model.exterior) for model in models)
    return prod(sizes) - prod(size - model.missing() for size, model in zip(sizes, models))


def exception_test(rules, ordinary, pins):
    """Independently test each compatible exception after substituting all pins."""
    residual = restrict(rules, pins)
    owners = ownership(residual)
    assert all(len(found) == 2 for found in owners.values())
    charges = [ordinary[v] ^ (sum(pins[name] for name in row.names if name in pins) % 2) for v, row in enumerate(rules)]
    outcomes = []
    for component in components(residual):
        accepted = []
        failed = []
        if sum(charges[v] for v in component) % 2 == 0:
            outcomes.append({"component": component, "ordinary": True, "accepted": [], "failed": []})
            continue
        for v in component:
            rest = tuple(w for w in component if w != v)
            branches = [tuple(rest[i] for i in group) for group in components(tuple(residual[w] for w in rest))]
            row = residual[v]
            for w in sorted(row.allowed):
                if w.bit_count() % 2 == charges[v]:
                    continue
                mismatches = []
                for branch in branches:
                    touched = tuple(i for i, name in enumerate(row.names) if any(holder in branch for holder in owners[name]))
                    if (sum(charges[holder] for holder in branch) + pack(w, touched).bit_count()) % 2:
                        mismatches.append(branch)
                if mismatches:
                    assert len(mismatches) % 2 == 0
                    failed.append((v, w, tuple(mismatches)))
                else:
                    accepted.append((v, w))
        outcomes.append({"component": component, "ordinary": False, "accepted": accepted, "failed": failed})
    return all(c["ordinary"] or c["accepted"] for c in outcomes), outcomes
