"""Unordered three-place knot births. All maintained lookups are functions of the written knots."""

from collections import Counter, defaultdict, deque
from itertools import combinations


def pair(a, b):
    return (a, b) if a < b else (b, a)


def triple(a, b, c):
    return tuple(sorted((a, b, c)))


class IndexedSet:
    """Uniform integer selection with constant-time additions and removals."""

    def __init__(self):
        self.cards = []
        self.index = {}

    def __len__(self):
        return len(self.cards)

    def add(self, card):
        assert card not in self.index
        self.index[card] = len(self.cards)
        self.cards.append(card)

    def remove(self, card):
        position = self.index.pop(card)
        last = self.cards.pop()
        if position < len(self.cards):
            self.cards[position] = last
            self.index[last] = position


class Growth:
    """The default rule preserves the six/eight signed projections. Its single release is the control."""

    def __init__(self, protect_unwritten=True):
        self.protect_unwritten = protect_unwritten
        self.knots = []
        self.used = set()
        self.holders = {}
        self.neighbors = []
        self.singly = []
        self.incident = []
        self.fresh = IndexedSet()
        self.close = IndexedSet()
        self.closing_at = {}
        self.old_witnesses = Counter()
        self.write((0, 1, 2))

    def eligible_count(self, vertex):
        count = self.incident[vertex]
        return count >= 3 and count % 2 == 1

    def closing_at_name(self, center):
        if len(self.singly[center]) != 2 or not self.eligible_count(center):
            return None
        u, v = self.singly[center]
        knot = triple(u, center, v)
        if knot in self.used:
            return None
        closing_pair = pair(u, v)
        multiplicity = self.holders.get(closing_pair, 0)
        if multiplicity == 1:
            # All three pairs are singly held. Each newly closed name must pass
            # the same count test. Alternative witnessing centers give one knot.
            all_close = (self.singly[u] == {center, v} and self.singly[v] == {center, u}
                         and self.eligible_count(u) and self.eligible_count(v))
            return knot if all_close else None
        if multiplicity != 0:
            return None
        if self.protect_unwritten:
            left, right = self.neighbors[u], self.neighbors[v]
            if len(left) > len(right):
                left, right = right, left
            if any(w != center and w in right for w in left):
                return None
        return knot

    def forget_closing(self, center):
        previous = self.closing_at.pop(center, None)
        if previous is not None:
            self.old_witnesses[previous] -= 1
            if not self.old_witnesses[previous]:
                del self.old_witnesses[previous]
                self.close.remove(previous)

    def refresh(self, center):
        current = self.closing_at_name(center)
        if current is not None:
            self.closing_at[center] = current
            if current not in self.old_witnesses:
                self.close.add(current)
            self.old_witnesses[current] += 1

    def local_names(self, knot):
        affected = set(knot)
        for v in knot:
            affected.update(self.singly[v])
        return affected

    def write(self, knot):
        assert knot not in self.used and len(set(knot)) == 3
        while len(self.incident) <= max(knot):
            self.incident.append(0)
            self.singly.append(set())
            self.neighbors.append(set())
        before = self.local_names(knot)
        self.used.add(knot)
        self.knots.append(knot)
        for v in knot:
            self.incident[v] += 1
        for u, v in combinations(knot, 2):
            p = (u, v)
            n = self.holders.get(p, 0)
            assert n < 2
            self.holders[p] = n + 1
            if n:
                self.fresh.remove(p)
                self.singly[u].remove(v)
                self.singly[v].remove(u)
            else:
                self.fresh.add(p)
                self.singly[u].add(v)
                self.singly[v].add(u)
                self.neighbors[u].add(v)
                self.neighbors[v].add(u)
        # A changed payee, missing pair or common neighbor can affect a center
        # only if it belongs to the write or has a singly held partner in it.
        affected = sorted(before | self.local_names(knot))
        for v in affected:
            self.forget_closing(v)
        for v in affected:
            self.refresh(v)

    def draw(self, rng):
        n = len(self.fresh)
        total = n + len(self.close)
        if not total:
            return None
        index = rng.randrange(total)
        if index < n:
            u, v = self.fresh.cards[index]
            return u, v, len(self.incident)
        return self.close.cards[index - n]

    def offered_knots(self):
        new = len(self.incident)
        return {(u, v, new) for u, v in self.fresh.cards} | set(self.close.cards)

    @classmethod
    def replay(cls, knots, protect_unwritten=True):
        growth = cls(protect_unwritten)
        assert tuple(knots[0]) == (0, 1, 2)
        for t in knots[1:]:
            t = tuple(t)
            assert t in growth.offered_knots()
            growth.write(t)
        return growth


def connected(adjacency):
    if not adjacency:
        return False
    start = next(iter(adjacency))
    seen = {start}
    todo = [start]
    while todo:
        here = todo.pop()
        for v in adjacency[here]:
            if v not in seen:
                seen.add(v)
                todo.append(v)
    return len(seen) == len(adjacency)


def audit(knots, protect_unwritten=True):
    """Reconstruct the complete menu, every link and ternary projection certificate from rows alone."""
    used = set(knots)
    assert len(used) == len(knots)
    incident = Counter(v for t in knots for v in t)
    new = max(incident) + 1
    assert set(incident) == set(range(new))
    neighbors = [set() for _ in incident]
    singles = defaultdict(set)
    holders = defaultdict(list)
    links = [defaultdict(set) for _ in incident]
    for t in knots:
        x, y, z = t
        assert x < y < z
        for center, u, v in ((x,y,z),(y,x,z),(z,x,y)):
            links[center][u].add(v)
            links[center][v].add(u)
            holders[pair(u,v)].append(t)
            neighbors[u].add(v)
            neighbors[v].add(u)
    fresh = set()
    for (u,v), owners in holders.items():
        assert len(owners) in (1,2)
        if len(owners) == 1:
            fresh.add((u,v,new))
            singles[u].add(v)
            singles[v].add(u)
    euler = new-len(holders)+len(used)
    assert euler == (1 if singles else 2)
    assert not singles or (all(len(ws)==2 for ws in singles.values()) and connected(singles))
    degrees = Counter()
    for v, group in enumerate(links):
        assert connected(group)
        ends = {w for w, other in group.items() if len(other)==1}
        assert max(map(len,group.values())) <= 2
        assert ends == singles.get(v,set())
        if not ends:
            assert incident[v] >= 4 and incident[v] % 2 == 0
            degrees[incident[v]] += 1
    start = knots[0]
    colors = {v:i for i,v in enumerate(start)}
    seen = {start}
    work = deque([start])
    while work:
        t = work.popleft()
        assert len({colors[v] for v in t})==3
        for u,v in combinations(t,2):
            for other in holders[u,v]:
                if other in seen:
                    continue
                w, = set(other)-{u,v}
                expected = 3-colors[u]-colors[v]
                assert colors.setdefault(w, expected)==expected
                seen.add(other)
                work.append(other)
    assert len(seen)==len(used)
    if protect_unwritten:
        for u,v in holders:
            assert all((u,v,w) in used for w in neighbors[u]&neighbors[v] if w>v)
    old = set()
    final = set()
    for center, neighbors_once in singles.items():
        u,v = sorted(neighbors_once)
        t = triple(u,v,center)
        if t in used:
            continue
        third_owners = holders.get((u,v),())
        if len(third_owners)>1:
            continue
        if third_owners and any(singles.get(w,set()) != set(t)-{w} for w in t):
            continue
        closing = t if third_owners else (center,)
        if any(incident[w]<3 or incident[w]%2==0 for w in closing):
            continue
        if not third_owners and protect_unwritten and neighbors[u]&neighbors[v]!={center}:
            continue
        old.add(t)
        if third_owners:
            final.add(t)
    return {'names':new,'knots':len(used),'pairs':len(holders),'euler':euler,
            'selvage_pairs':len(fresh),'closed_degrees':dict(sorted(degrees.items())),
            'fresh_offers':len(fresh),'old_offers':len(old),'final_offers':len(final),
            'three_coloring_verified':True,'every_three_clique_written_verified':protect_unwritten,
            'offered_knots':fresh|old}
