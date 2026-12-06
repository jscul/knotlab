"""A zero-memory, six-closing version of the archived disc move rule."""

from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from itertools import combinations


SEED = bytes((0, 1, 2))


def side(a, b):
    return (a, b) if a < b else (b, a)


@dataclass(frozen=True, slots=True)
class Rule:
    strict: bool = False
    priority: str = 'none'
    no_fifths: bool = False
    readiness: str = 'guarded'
    adjacency: str = 'boundary'


class Board:
    def __init__(self, encoded):
        self.written = encoded
        self.rows = list(zip(encoded[::3], encoded[1::3], encoded[2::3], strict=True))
        self.n = max(encoded) + 1
        self.count = [0] * self.n
        self.owners = defaultdict(list)
        for i, row in enumerate(self.rows):
            for value in row:
                self.count[value] += 1
            for pair in combinations(row, 2):
                self.owners[pair].append(i)
        self.boundary = {pair for pair, at in self.owners.items() if len(at) == 1}
        self.ends = defaultdict(list)
        for a, b in sorted(self.boundary):
            self.ends[a].append(b)
            self.ends[b].append(a)
        assert all(len(at) == 2 for at in self.ends.values())

    def circuit(self):
        if not self.ends:
            return ()
        first = min(self.ends)
        sequence = [first, self.ends[first][0]]
        while sequence[-1] != first:
            previous, current = sequence[-2:]
            a, b = self.ends[current]
            sequence.append(b if previous == a else a)
            assert len(sequence) <= len(self.ends) + 1
        assert set(sequence[:-1]) == self.ends.keys()
        return tuple(sequence[:-1])

    def normalize(self, with_relabel=False):
        """Exact canonical pair-connected written roster, with optional physical reindexing."""
        boundary = self.circuit()
        if boundary:
            length = len(boundary)
            best_word, starting = None, []
            for direction in (boundary, boundary[::-1]):
                degrees = tuple(self.count[v] for v in direction)
                for i in range(length):
                    word = degrees[i:] + degrees[:i]
                    if best_word is None or word < best_word:
                        best_word, starting = word, []
                    if word == best_word:
                        a, b = direction[i], direction[(i + 1) % length]
                        starting.append((self.owners[side(a, b)][0], a, b))
        else:
            starting = [(i, a, b) for i, row in enumerate(self.rows) for a in row for b in row if a != b]
        best_code, best_map = None, None
        for i, a, b in starting:
            code, labels = self.flag_code(i, a, b)
            if best_code is None or code < best_code:
                best_code, best_map = code, labels
        return (best_code, best_map) if with_relabel else best_code

    def flag_code(self, i, a, b):
        labels = [-1] * self.n
        following = 0
        seen = {i}
        queue = deque([(i, a, b)])
        while queue:
            i, x, y = queue.popleft()
            z = self.third(i, x, y)
            for v in (x, y, z):
                if labels[v] == -1:
                    labels[v] = following
                    following += 1
            for first, second in ((x, y), (y, z), (z, x)):
                others = self.owners[side(first, second)]
                if len(others) == 2:
                    first_owner, second_owner = others
                    peer = second_owner if first_owner == i else first_owner
                    if peer not in seen:
                        seen.add(peer)
                        queue.append((peer, second, first))
        assert len(seen) == len(self.rows) and following == self.n
        renamed = sorted(tuple(sorted(labels[v] for v in t)) for t in self.rows)
        return bytes(v for row in renamed for v in row), labels

    def third(self, i, a, b):
        x, y, z = self.rows[i]
        return x + y + z - a - b

    def child(self, t):
        return Board(bytes(v for row in sorted([*self.rows, t]) for v in row))

    def locked(self):
        return [v for v in sorted(self.ends) if self.count[v] == 6]

    def closings(self, t):
        chosen = set(t)
        return tuple(v for v in t if v in self.ends and set(self.ends[v]).issubset(chosen))

    def offered(self):
        fresh = [tuple(sorted((*pay, self.n))) for pay in self.boundary]
        held = {tuple(sorted((v, a, b))) for v, (a, b) in self.ends.items()}
        return sorted([*fresh, *held])

    def structural(self, t, rule, *, apply_fifths=True):
        present = [v for v in t if v < self.n]
        elders = {p for p in combinations(t, 2) if p in self.owners}
        if not elders or any(p not in self.boundary for p in elders) or t in self.rows:
            return 'disc'
        if len(present) == 3 and len(elders) < 2:
            return 'disc'
        if any(self.count[v] >= 6 for v in present):
            return 'seventh_knot'
        closes = self.closings(t)
        if any(self.count[v] != 5 for v in closes):
            return 'closure_other_than_six'
        if rule.strict and any(self.count[v] == 5 and v not in closes for v in present):
            return 'new_open_six'
        if rule.no_fifths and apply_fifths:
            touched = set(present)
            high = {v for v in self.ends if v not in closes and self.count[v] + (v in touched) >= 5}
            if len(high) >= 2:
                if rule.adjacency == 'boundary':
                    pairs = (self.boundary - elders) | (set(combinations(present, 2)) - elders)
                elif rule.adjacency == 'co_knotted':
                    pairs = self.owners.keys() | set(combinations(present, 2))
                else:
                    raise ValueError('Unknown adjacency reading')
                if any(a in high and b in high for a, b in pairs):
                    return 'adjacent_open_fifths'
        return closes

    def menu(self, rule):
        structural = {t: self.structural(t, rule) for t in self.offered()}
        if rule.priority not in {'none', 'local', 'global'}:
            raise ValueError('Unknown close-first guard')
        if rule.priority == 'none':
            return structural
        if rule.readiness == 'primitive' and rule.no_fifths:
            closing_list = [self.structural(t, rule, apply_fifths=False) for t in structural if self.n not in t]
        elif rule.readiness == 'guarded' or not rule.no_fifths:
            closing_list = structural.values()
        else:
            raise ValueError('Unknown closing-readiness reading')
        closers = {v for closes in closing_list if not isinstance(closes, str) for v in closes}
        if closers:
            for t, closes in structural.items():
                if closes == () and (rule.priority == 'global' or closers.intersection(t)):
                    structural[t] = 'close_first'
        return structural

    def development(self):
        """The observer's developed positions, derived from written incidences only."""
        position = dict(zip(self.rows[0], ((0, 0), (1, 0), (0, 1)), strict=True))
        seen = {0}
        queue = deque([0])
        while queue:
            i = queue.popleft()
            for a, b in combinations(self.rows[i], 2):
                pa, pb, pc = (position[v] for v in (a, b, self.third(i, a, b)))
                for j in self.owners[(a, b)]:
                    if j == i:
                        continue
                    third = self.third(j, a, b)
                    value = tuple(x + y - z for x, y, z in zip(pa, pb, pc, strict=True))
                    if third in position and position[third] != value:
                        return {'inconsistent': [third, position[third], value], 'collisions': []}
                    position[third] = value
                    if j not in seen:
                        seen.add(j)
                        queue.append(j)
        inverse = defaultdict(list)
        for v, xy in sorted(position.items()):
            inverse[xy].append(v)
        return {'positions': position, 'collisions': [group for group in inverse.values() if len(group) > 1]}

    def colors(self):
        colors = dict(zip(self.rows[0], range(3), strict=True))
        seen = {0}
        queue = deque([0])
        while queue:
            i = queue.popleft()
            for a, b in combinations(self.rows[i], 2):
                at = self.owners[(a, b)]
                for j in at:
                    if j not in seen:
                        c = self.third(j, a, b)
                        letter, = {0, 1, 2} - {colors[a], colors[b]}
                        assert c not in colors or colors[c] == letter
                        colors[c] = letter
                        seen.add(j)
                        queue.append(j)
        assert len(colors) == self.n and all(len({colors[v] for v in row}) == 3 for row in self.rows)
        return tuple(colors[v] for v in range(self.n))


def from_rows(rows):
    return Board(bytes(v for row in sorted(tuple(sorted(row)) for row in rows) for v in row))
