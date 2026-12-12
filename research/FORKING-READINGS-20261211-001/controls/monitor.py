"""A forward-only queue on physically checked E8 tapes."""

from dataclasses import dataclass
from math import log
from random import Random

from literal import E8, SEED, bound, early_makers, fresh, loose, read, trial


class Tape:
    def __init__(self):
        self.rows = [SEED]
        self.dd = E8()
        self.allowed = self.dd.physical_knot(SEED)
        self.shown = set(SEED)

    def check(self, pair):
        assert len(set(pair)) == 2 and set(pair) <= self.shown
        new = fresh(self.rows, pair)
        return new, trial(self.dd, self.allowed, new)

    def record(self, candidate, compare_raw=False):
        new, after = candidate
        self.shown.difference_update(new[:2])
        self.shown.update(new[2:])
        self.rows.append(new)
        assert set(loose(self.rows)) == self.shown and bound(self.dd, after, self.shown)
        if compare_raw:
            assert after == read(self.dd, self.rows, self.shown)
        compact = E8()
        self.allowed = self.dd.copy_to(after, compact)
        self.dd = compact
        return new

    def birth(self, pair):
        return self.record(self.check(pair), True)


def actual_uniform(size, save=()):
    tape = Tape()
    rng = Random(418)
    rejected = 0
    snapshots = {}
    while len(tape.rows) < size:
        while True:
            pair = tuple(sorted(rng.sample(sorted(tape.shown), 2)))
            candidate = tape.check(pair)
            assert candidate[1] != 0
            if candidate[1] != 1:
                break
            rejected += 1
        tape.record(candidate, len(tape.rows) <= 8)
        if len(tape.rows) in save:
            dd = E8()
            snapshots[len(tape.rows)] = dd, tape.dd.copy_to(tape.allowed, dd)
    return tuple(tape.rows), rejected, snapshots


def controlled_tape():
    tape = Tape()
    first = tape.birth((1, 2))
    tape.birth((3, 4))
    for _ in range(6):
        tape.birth(tape.rows[-1][-2:])
    base = tape.rows[3:9]
    a, b, c = [tape.birth((x[2], y[2])) for x, y in zip(base[::2], base[1::2])]
    initial_count = len(tape.rows)
    one = tape.birth((first[2], a[2]))
    advance = tape.birth((one[2], c[2]))
    two = tape.birth((first[3], b[2]))
    fork_end = len(tape.rows)
    both = tape.birth((advance[2], two[2]))
    tape.birth(both[-2:])
    return tuple(tape.rows), initial_count, fork_end


class Labels:
    def __init__(self):
        self.groups = {}
        self.classes = {}
        self.released = set()

    def update(self, row, index):
        chosen = set(row[:2])
        participants = [i for i, g in self.groups.items() if chosen & set(g)]
        use_pair = {p for p in self.released if p & chosen}
        assert not use_pair or use_pair == {frozenset(chosen)}
        self.released.difference_update(use_pair)
        same = len(participants) == 1 and chosen <= set(self.groups[participants[0]])
        tags = [] if same else [self.classes[i] for i in participants]
        lineage = frozenset({index}) if not tags else frozenset().union(*tags)
        for i, prior in tuple(self.classes.items()):
            if prior in tags:
                self.classes[i] = lineage
        for i in participants:
            left = tuple(n for n in self.groups[i] if n not in chosen)
            if len(left) == 2 and not same:
                self.released.add(frozenset(left))
            if len(left) >= 3 and not same:
                self.groups[i] = left
            else:
                del self.groups[i], self.classes[i]
        self.groups[index] = row[2:]
        self.classes[index] = lineage

    def remaining(self, tag):
        return [maker for maker, tags in self.classes.items() if tag in tags]

    def weight(self, tag):
        return sum(len(self.groups[m]) - 2 for m in self.remaining(tag))

    def start_tag(self):
        if not self.classes:
            return None
        tags = set(self.classes.values())
        oldest = min(tags, key=lambda ts: (-self.weight(min(ts)), min(self.remaining(min(ts)))))
        return min(oldest)

    def verify(self, roster, snapshot=None):
        names = set(loose(roster))
        flattened = [n for members in self.groups.values() for n in members]
        flattened.extend(n for members in self.released for n in members)
        assert len(flattened) == len(set(flattened)) and set(flattened) <= names
        assert all(3 <= len(g) <= 6 for g in self.groups.values())
        if snapshot is None:
            dd = E8()
            allowed = read(dd, roster, names)
        else:
            dd, allowed = snapshot
        missing = dd.negate(allowed)
        for members in [*self.groups.values(), *self.released]:
            assert dd.both(missing, dd.negate(dd.weight(members, range(1, len(members))))) == 0


def ancestry(past, origin, depth):
    levels = [(origin,)]
    for _ in range(depth):
        if any(len(past[i]) != 2 for i in levels[-1]):
            return None
        levels.append(tuple(a for i in levels[-1] for a in past[i]))
    flat = [n for layer in levels for n in layer]
    return levels if len(flat) == len(set(flat)) else None


@dataclass(frozen=True)
class Slot:
    maker: int
    first_child: bool = False


class Monitor:
    def __init__(self, initial_roster=(), supplied=None):
        self.roster = [SEED]
        self.labels = Labels()
        for idx, row in enumerate(initial_roster[1:], 1):
            self.labels.update(row, idx)
            self.roster.append(row)
        self.tag = None
        self.slots = []
        self.selected = set()
        self.events = []
        if supplied is not None:
            assert len(self.labels.groups[supplied]) == 6
            self.tag = min(self.labels.classes[supplied])
            self.initialize(supplied, True)

    def event(self, name, **fields):
        self.events.append({"knots_seen": len(self.roster), "event": name, **fields})

    def initialize(self, root, supplied=False):
        self.slots = [Slot(root)]
        self.selected = {root}
        self.event("supplied_start" if supplied else "observed_start", maker=root, tag=self.tag)

    def drop(self, reason):
        self.event("restart", reason=reason, prior_selected=sorted(self.selected))
        self.tag = None
        self.slots = []
        self.selected = set()

    def sufficient(self):
        return self.tag is not None and self.labels.weight(self.tag) ** 2 >= len(self.roster)

    def consider(self):
        if self.tag is not None and not self.sufficient():
            self.drop("weight")
        if self.tag is None:
            tag = self.labels.start_tag()
            if tag is None or self.labels.weight(tag) ** 2 < len(self.roster):
                return
            self.tag = tag
        if self.slots:
            return
        group = next((i for i in self.labels.remaining(self.tag) if len(self.labels.groups[i]) == 6), None)
        if group is not None:
            self.initialize(group)

    def read_birth(self, row):
        """Input is just the next actual written knot; no candidate is computed here."""
        self.consider()
        t = len(self.roster)
        h = int(0.2 * log(t))
        owner, old = early_makers(self.roster)
        touched = [(pos, n) for pos, slot in enumerate(self.slots) for n in row[:2]
                   if n in self.labels.groups[slot.maker]]
        selected_before = self.selected.copy()
        extra = None
        before_count = None
        why = None
        if len(touched) > 1:
            why = "two waiting inputs"
        elif touched:
            pos, active = touched[0]
            before_count = len(self.labels.groups[self.slots[pos].maker])
            other, = set(row[:2]) - {active}
            extra = ancestry(old, owner[other], h + 1)
            occupied = {n for i in self.selected for n in self.roster[i]}
            forbidden = {i for i, knot in enumerate(self.roster) if occupied.intersection(knot)}
            if extra is None:
                why = "incomplete or repeated extra generation"
            elif any(j in forbidden for layer in extra for j in layer):
                why = "side meets retained knots or their neighbours"

        self.labels.update(row, t)
        self.roster.append(row)
        if not why and touched and self.tag not in self.labels.classes[t]:
            why = "fresh six left the followed collection"
        if why:
            self.drop(why)
        elif touched:
            side = {m for layer in extra[:h + 1] for m in layer}
            assert not side & self.selected
            self.selected.update(side | {t})
            waiting = self.slots[pos]
            if pos:
                action = "advance_nonhead"
                self.slots[pos] = Slot(t)
            elif not waiting.first_child:
                if before_count == 3:
                    action = "advance_size_three_head"
                    self.slots[0] = Slot(t)
                else:
                    action = "head_first_child"
                    self.slots[0] = Slot(waiting.maker, True)
                    self.slots.append(Slot(t))
            else:
                action = "head_second_child"
                self.slots.pop(0)
                self.slots.append(Slot(t))
            self.event(action, born=t, before=sorted(selected_before), side=sorted(side), used=row[:2], height=h,
                       selected=sorted(self.selected), waiting=[(s.maker, s.first_child) for s in self.slots])
        if self.tag is not None and not self.sufficient():
            self.drop("weight")
