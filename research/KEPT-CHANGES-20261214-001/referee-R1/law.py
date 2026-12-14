"""Exact two-completion law for the eight-name study.

The seed's missing words are the even words except the two constants. A
part represents its missing words by a tree of parity tables. A link is a
shared auxiliary bit, and each table can exclude at most two parity rows.

The two inputs and the intervening link bits flip together along their
unique route. At each table on that route, replace its two flipping bits
by their sum, and exclude the image of each excluded row: that image has
lost at least one of its two required completions. The sum of these new
bits is the sum of the inputs, so the fresh mixed six links them with
total parity one. Pure parity tables on the route enter that total
directly. Fixing any forced auxiliary bit separates the two sides of its
link. This is an exact product of missing relations on disjoint names.

Each remaining small table is checked for two-flips. At arity at least
four, at most two forbidden rows cannot hit all the 2**(arity-2)
candidate pairs. Coherent orientations along a route and free bits on
its off-route branches give a two-flip between any two names of the
part. Distinct parts have fixed parity separately and cannot meet.
"""

from __future__ import annotations

from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import combinations


class IllegalMove(ValueError):
    """A proposed birth does not satisfy the named law."""


def _mask(names):
    mask = 0
    for name in names:
        mask |= 1 << name
    return mask


@dataclass(frozen=True, slots=True)
class _Table:
    names: frozenset[int]
    links: frozenset[int]
    parity: int
    excluded: tuple[frozenset[int], ...] = ()

    @property
    def arity(self):
        return len(self.names) + len(self.links)

    def can_flip(self, left, right):
        candidates = 1 << (self.arity - 2)
        if candidates > len(self.excluded):
            return True
        edited = {row.difference((left, right)) for row in self.excluded}
        return len(edited) < candidates

    def forced(self):
        """Return one fixed position, or certify all local two-flips."""
        arity = self.arity
        if arity <= 1:
            if arity == 0:
                assert self.parity == 0 and not self.excluded
                return None
            assert not self.excluded
            return next(iter(self.names | self.links)), self.parity
        half = 1 << (arity - 2)
        if len(self.excluded) < half:
            return None
        assert len(self.excluded) < 2 * half
        positions = self.names | self.links
        for position in positions:
            ones = sum(position in row for row in self.excluded)
            if ones == half:
                return position, 0
            if len(self.excluded) - ones == half:
                return position, 1
        assert all(self.can_flip(left, right)
                   for left, right in combinations(positions, 2))
        return None

    def condition(self, link, value):
        excluded = tuple(row.difference((link,)) for row in self.excluded
                         if (link in row) == value)
        return _Table(self.names, self.links.difference((link,)),
                      self.parity ^ value, excluded)

    def project(self, left, right, replacement):
        paid = frozenset((left, right))
        excluded = set()
        for row in self.excluded:
            edited = row - paid
            if len(row & paid) == 1:
                edited = edited.union((replacement,))
            excluded.add(edited)
        return _Table(
            self.names - paid,
            (self.links - paid).union((replacement,)),
            self.parity,
            tuple(excluded),
        )

    def mixed_group(self):
        return (len(self.names) >= 3 and len(self.links) <= 1
                and len(self.excluded) == 2
                and {row & self.names for row in self.excluded}
                == {frozenset(), self.names})


def _other(endpoints, holder):
    first, second = endpoints
    return second if first == holder else first


def _path(tables, links, owners, x, y):
    """Return (table, left variable, right variable) from x to y."""
    start, stop = owners[x], owners[y]
    if start == stop:
        return [(start, x, y)]

    start_links, stop_links = tables[start].links, tables[stop].links
    if len(start_links) == len(stop_links) == 1:
        first, last = next(iter(start_links)), next(iter(stop_links))
        if first == last:
            return [(start, x, first), (stop, first, y)]
        center = _other(links[first], start)
        if center == _other(links[last], stop):
            return [(start, x, first), (center, first, last), (stop, last, y)]

    # Expand the smallest pending table first. The large parity table need
    # not be expanded when the searches reach it from its two sides.
    parents = {start: (None, x, 0), stop: (None, y, 1)}
    pending = [(len(start_links), start), (len(stop_links), stop)]
    pending.sort()
    while pending:
        _, holder = heappop(pending)
        previous, _, side = parents[holder]
        for link in tables[holder].links:
            neighbor = _other(links[link], holder)
            if neighbor == previous:
                continue
            if neighbor not in parents:
                parents[neighbor] = (holder, link, side)
                heappush(pending, (len(tables[neighbor].links), neighbor))
                continue
            if parents[neighbor][2] == side:
                continue
            left, right = (holder, neighbor) if side == 0 else (neighbor, holder)
            before, after = [], []
            inward = link
            while left is not None:
                parent, outward, _ = parents[left]
                before.append((left, outward, inward))
                left, inward = parent, outward
            inward = link
            while right is not None:
                parent, outward, _ = parents[right]
                after.append((right, inward, outward))
                right, inward = parent, outward
            before.reverse()
            return before + after
    raise AssertionError("a part's table tree is disconnected")


def _walk(tables, links, start, parent=None):
    yield start
    stack = [(start, parent, iter(tables[start].links))]
    while stack:
        holder, previous, pending = stack[-1]
        link = next(pending, None)
        if link is None:
            stack.pop()
            continue
        neighbor = _other(links[link], holder)
        if neighbor != previous:
            yield neighbor
            stack.append((neighbor, holder, iter(tables[neighbor].links)))


class _Network:
    __slots__ = ("tables", "links", "owners", "mask")

    def __init__(self, tables, links, owners, mask):
        self.tables, self.links, self.owners, self.mask = tables, links, owners, mask

    def copy(self):
        return _Network(self.tables.copy(), self.links.copy(),
                        self.owners.copy(), self.mask)

    def detach_smaller(self, first, second):
        """Move one component out after a link cut, visiting the smaller side."""
        left = _walk(self.tables, self.links, first)
        right = _walk(self.tables, self.links, second)
        visited_left, visited_right = [], []
        while True:
            candidate_left = next(left, None)
            if candidate_left is None:
                detached = visited_left
                break
            visited_left.append(candidate_left)
            candidate_right = next(right, None)
            if candidate_right is None:
                detached = visited_right
                break
            visited_right.append(candidate_right)

        tables, links, owners = {}, {}, {}
        for holder in detached:
            table = self.tables.pop(holder)
            tables[holder] = table
            for name in table.names:
                owners[name] = self.owners.pop(name)
            for link in table.links:
                if link not in links:
                    links[link] = self.links.pop(link)
        mask = _mask(owners)
        self.mask ^= mask
        return _Network(tables, links, owners, mask)

    def contract(self, route, x, y, fresh, next_id):
        # Keep the identity of the largest parity table on the route, to
        # avoid remapping its untouched attachment bits.
        pure = [holder for holder, _, _ in route if not self.tables[holder].excluded]
        if pure:
            center = max(pure, key=lambda holder: self.tables[holder].arity)
        else:
            center = next_id
            next_id += 1
        center_names, center_links = frozenset(), frozenset()
        center_parity = 1
        changed = {center}
        attachments = set()
        for holder, left, right in route:
            old = self.tables[holder]
            if right < 0:
                del self.links[right]
            if old.excluded:
                replacement = -next_id
                next_id += 1
                self.tables[holder] = old.project(left, right, replacement)
                self.links[replacement] = (holder, center)
                attachments.add(replacement)
                changed.add(holder)
                continue

            names = old.names.difference((left, right))
            links = old.links.difference((left, right))
            if holder != center:
                del self.tables[holder]
                self.owners.update(dict.fromkeys(names, center))
                for link in links:
                    self.links[link] = (center, _other(self.links[link], holder))
            center_names |= names
            center_links |= links
            center_parity ^= old.parity

        new_holder = next_id
        attachment = -next_id
        next_id += 1
        self.tables[new_holder] = _Table(fresh, frozenset((attachment,)), 0,
                                         (frozenset(), fresh))
        self.links[attachment] = (new_holder, center)
        attachments.add(attachment)
        self.tables[center] = _Table(center_names, center_links | attachments, center_parity)
        self.owners.update(dict.fromkeys(fresh, new_holder))
        del self.owners[x]
        del self.owners[y]
        self.mask = (self.mask ^ (1 << x) ^ (1 << y)) | _mask(fresh)
        changed.add(new_holder)
        return next_id, changed


def _normalize(network, dirty):
    """Fix forced shared bits; only changed tables need new certificates."""
    pending = [(network, dirty)]
    result = []
    while pending:
        current, dirty = pending.pop()
        while dirty:
            holder = dirty.pop()
            table = current.tables[holder]
            fixed = table.forced()
            if table.arity == 0:
                del current.tables[holder]
            if fixed is None:
                continue
            link, value = fixed
            assert link < 0, "an exterior name is fixed"
            neighbor = _other(current.links.pop(link), holder)
            current.tables[holder] = table.condition(link, value)
            current.tables[neighbor] = current.tables[neighbor].condition(link, value)
            dirty.update((holder, neighbor))
            detached = current.detach_smaller(holder, neighbor)
            detached_dirty = dirty.intersection(detached.tables)
            dirty.difference_update(detached_dirty)
            pending.append((detached, detached_dirty))
        if current.owners:
            assert len(current.links) == len(current.tables) - 1
            result.append(current)
        else:
            assert not (current.tables or current.links)
    return result


class Part:
    """An immutable snapshot of one exact factor of the missing relation."""

    __slots__ = ("_network", "_next_id", "_seen_mask", "_names", "_groups")

    def __init__(self, network, next_id, seen_mask):
        self._network = network
        self._next_id = next_id
        self._seen_mask = seen_mask
        self._names = None
        self._groups = None

    def __len__(self):
        return len(self._network.owners)

    @property
    def name_mask(self):
        return self._network.mask

    @property
    def names(self):
        if self._names is None:
            self._names = frozenset(self._network.owners)
        return self._names

    @property
    def groups(self):
        if self._groups is None:
            self._groups = tuple(table.names for table in self._network.tables.values()
                                 if table.mixed_group())
        return self._groups

    def group_of(self, name):
        holder = self._network.owners.get(name)
        if holder is not None:
            table = self._network.tables[holder]
            if table.mixed_group():
                return table.names
        return None

    def _route(self, x, y):
        network = self._network
        return _path(network.tables, network.links, network.owners, x, y)

    def can_meet(self, x, y):
        owners = self._network.owners
        return (x != y and x in owners and y in owners
                and all(self._network.tables[holder].can_flip(left, right)
                        for holder, left, right in self._route(x, y)))

    def pairs(self):
        """Enumerate pairs certified by the normalized table tree."""
        return combinations(sorted(self._network.owners), 2)

    def check_complete(self, *, exhaustive=False):
        """Recheck the tree certificate and optionally every named pair."""
        network = self._network
        start = next(iter(network.tables))
        walked = set()
        for holder in _walk(network.tables, network.links, start):
            assert holder not in walked
            walked.add(holder)
        assert walked == network.tables.keys()
        assert len(network.links) == len(walked) - 1
        assert network.mask == _mask(network.owners)
        exterior_count = 0
        for holder, table in network.tables.items():
            assert table.arity >= 2 and table.forced() is None
            assert len(table.excluded) <= 2
            positions = table.names | table.links
            assert all(row <= positions and len(row) % 2 == table.parity
                       for row in table.excluded)
            assert all(network.owners[name] == holder for name in table.names)
            assert all(holder in network.links[link] for link in table.links)
            exterior_count += len(table.names)
        assert exterior_count == len(network.owners)
        if exhaustive:
            assert all(self.can_meet(x, y) for x, y in self.pairs())
        return len(self) * (len(self) - 1) // 2

    def _step(self, x, y, fresh):
        route = self._route(x, y)
        if not all(self._network.tables[holder].can_flip(left, right)
                   for holder, left, right in route):
            raise IllegalMove(f"no two-flip at ({x}, {y})")
        edited = self._network.copy()
        next_id, changed = edited.contract(route, x, y, fresh, self._next_id)
        seen_mask = self._seen_mask | _mask(fresh)
        return tuple(Part(network, next_id, seen_mask)
                     for network in _normalize(edited, changed))


@dataclass(frozen=True, slots=True)
class Move:
    old: Part
    parts: tuple[Part, ...]

    @property
    def released(self):
        return self.parts[1:]


class State:
    """Name lookup for a collection of exact missing-relation parts."""

    __slots__ = ("_parts", "_owners", "_seen_mask", "_next_key")

    def __init__(self, parts=()):
        self._parts = dict(enumerate(parts))
        self._owners = {}
        self._seen_mask = 0
        indexed_mask = 0
        for key, part in self._parts.items():
            if part.name_mask & indexed_mask:
                raise ValueError("parts share exterior names")
            self._owners.update(dict.fromkeys(part._network.owners, key))
            indexed_mask |= part.name_mask
            self._seen_mask |= part._seen_mask
        self._next_key = len(self._parts)

    @classmethod
    def seed(cls):
        names = frozenset(range(1, 9))
        mask = _mask(names)
        seed = _Table(names, frozenset(), 0, (frozenset(), names))
        network = _Network({1: seed}, {}, dict.fromkeys(names, 1), mask)
        return cls((Part(network, 2, mask),))

    @classmethod
    def from_parts(cls, parts):
        return cls(parts)

    def copy(self):
        new = type(self)()
        new._parts = self._parts.copy()
        new._owners = self._owners.copy()
        new._seen_mask = self._seen_mask
        new._next_key = self._next_key
        return new

    @property
    def parts(self):
        return self._parts.values()

    def part_of(self, name):
        return self._parts.get(self._owners.get(name))

    def can_meet(self, x, y):
        part = self.part_of(x)
        return part is not None and part.can_meet(x, y)

    def step(self, x, y, fresh):
        key = self._owners.get(x)
        if x == y or key is None or key != self._owners.get(y):
            raise IllegalMove(f"inputs {x} and {y} must be distinct names in one part")
        fresh = tuple(fresh)
        fresh_names = frozenset(fresh)
        if (len(fresh) != 6 or len(fresh_names) != 6
                or any(type(name) is not int or name <= 0 for name in fresh_names)):
            raise IllegalMove("a birth requires six distinct positive integer names")
        fresh_mask = _mask(fresh_names)
        if fresh_mask & self._seen_mask:
            raise IllegalMove("an output name was used before this birth")

        old = self._parts[key]
        parts = old._step(x, y, fresh_names)
        main, = (part for part in parts if fresh[0] in part._network.owners)
        assert fresh_names <= main._network.owners.keys()
        released = tuple(part for part in parts if part is not main)

        # Keep the index key on the largest successor. Move only the names
        # in smaller pieces, even when the fresh six itself separates.
        largest = max(parts, key=len)
        self._parts[key] = largest
        del self._owners[x]
        del self._owners[y]
        if main is largest:
            self._owners.update(dict.fromkeys(fresh_names, key))
        for part in parts:
            if part is largest:
                continue
            new_key = self._next_key
            self._next_key += 1
            self._parts[new_key] = part
            self._owners.update(dict.fromkeys(part._network.owners, new_key))
        self._seen_mask |= fresh_mask
        return Move(old, (main, *released))
