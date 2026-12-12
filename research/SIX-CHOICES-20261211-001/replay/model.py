"""The proposed description of missing words for the six-name rule."""

from dataclasses import dataclass
from itertools import combinations


@dataclass(frozen=True)
class Slot:
    groups: tuple

    @property
    def names(self):
        return tuple(n for group in self.groups for n in group)

    def word_type(self, diagram, alternate):
        if len(self.groups) == 1:
            center = len(self.names) // 2
            return diagram.weight(self.names, (center - 1, center + 1) if alternate else (center,))
        left, right = self.groups
        low_l, high_l = (diagram.weight(left, (len(left) // 2 + n,)) for n in (0, 1))
        low_r, high_r = (diagram.weight(right, (len(right) // 2 + n,)) for n in (0, 1))
        if alternate:
            return diagram.either(diagram.both(low_l, low_r), diagram.both(high_l, high_r))
        return diagram.either(diagram.both(low_l, high_r), diagram.both(high_l, low_r))

    def rename(self, mapping):
        return Slot(tuple(tuple(mapping.get(n, n) for n in group) for group in self.groups))


def even(names):
    return Slot((tuple(names),))


def paired(first, second):
    return Slot((tuple(first), tuple(second)))


def pair(*names):
    return tuple(sorted(names))


@dataclass(frozen=True)
class Description:
    active: tuple
    outside: tuple

    @property
    def active_names(self):
        return tuple(n for slot in self.active for n in slot.names)

    @property
    def names(self):
        return (*self.active_names, *(n for slot in self.outside for n in slot.names))

    def owner(self, name):
        owner, = (slot for slot in (*self.active, *self.outside) if name in slot.names)
        return owner

    def rename(self, mapping):
        return Description(tuple(s.rename(mapping) for s in self.active), tuple(s.rename(mapping) for s in self.outside))

    def replace(self, old, new):
        return Description(tuple(new if slot == old else slot for slot in self.active),
                           tuple(new if slot == old else slot for slot in self.outside))

    def missing(self, diagram):
        ordinary_only, one_departure = 1, 0
        for slot in self.active:
            ordinary = slot.word_type(diagram, False)
            departing = slot.word_type(diagram, True)
            one_departure = diagram.either(diagram.both(one_departure, ordinary),
                                           diagram.both(ordinary_only, departing))
            ordinary_only = diagram.both(ordinary_only, ordinary)
        return diagram.both(one_departure, diagram.all(slot.word_type(diagram, False) for slot in self.outside))

    def menu(self):
        sets = (self.active_names, *(slot.names for slot in self.outside))
        return {pair(*two) for names in sets for two in combinations(names, 2)}

    def transition(self, c, u, fresh):
        left, right = self.owner(c), self.owner(u)
        new = even(fresh)

        def on_slot(old, inherit, ordinary):
            live = tuple(s for s in self.active if s != old)
            outside = tuple(s for s in self.outside if s != old)
            if old in self.active:
                live += inherit
            else:
                outside += inherit
            return Description(live, outside + ordinary)

        def remainder(group):
            return tuple(n for n in group if n not in (c, u))

        if left == right:
            membership = "active" if left in self.active else "outside"
            if len(left.groups) == 1:
                part = remainder(left.names)
                retain = (even(part), new) if part else (new,)
                return on_slot(left, retain, ()), f"even_{membership}"
            rest = tuple(remainder(group) for group in left.groups)
            if all(len(n) % 2 for n in rest):
                return on_slot(left, (paired(*rest),), (new,)), f"within_odd_{membership}"
            return on_slot(left, (new,), tuple(even(part) for part in rest if part)), f"between_odd_{membership}"

        if left not in self.active or right not in self.active:
            return None, "refused_between_sets"

        def after_cross(slot, selected):
            if len(slot.groups) == 1:
                return remainder(slot.names), ()
            staying, = (group for group in slot.groups if selected not in group)
            shortened, = (remainder(group) for group in slot.groups if selected in group)
            return staying, (even(shortened),) if shortened else ()

        odd_l, even_l = after_cross(left, c)
        odd_r, even_r = after_cross(right, u)
        retired = tuple(s for s in self.active if s not in (left, right))
        result = Description((paired(odd_l, odd_r), new), self.outside + retired + even_l + even_r)
        if len(left.groups) == len(right.groups) == 1:
            kind = "cross_even_even"
        else:
            input_group = next(group for slot in (left, right) if len(slot.groups) == 2
                               for group in slot.groups if c in group or u in group)
            kind = f"cross_consumes_odd_{len(input_group)}"
        return result, kind
