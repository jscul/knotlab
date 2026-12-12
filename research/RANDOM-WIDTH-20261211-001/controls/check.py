#!/usr/bin/env python3
"""Exact E8 all-group tracking controls. No probabilities are estimated from histories."""

import argparse
from collections import Counter
from dataclasses import dataclass
from functools import cache
import importlib.util
from itertools import combinations, product
import json
from pathlib import Path


DIAGRAM_PATH = Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001" / "replay" / "diagram.py"
SPEC = importlib.util.spec_from_file_location("published_reading_diagram", DIAGRAM_PATH)
PROJECT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PROJECT)


class Diagram(PROJECT.Diagram):
    def physical_knot(self, names):
        assert len(names) == len(set(names)) == 8
        return self.weight(names, (0, 1, 3, 5, 7, 8))


@dataclass(frozen=True, order=True)
class Collection:
    id: int
    groups: tuple

    @property
    def names(self):
        return tuple(name for group in self.groups for name in group)

    @property
    def weight(self):
        return sum(len(group) - 2 for group in self.groups)


@dataclass(frozen=True)
class Shape:
    untracked: tuple
    collections: tuple
    pairs: tuple

    @property
    def width(self):
        return len(self.untracked) + len(self.collections)

    @property
    def visible(self):
        return tuple(sorted((*self.untracked, *(name for track in self.collections for name in track.names),
                             *(name for pair in self.pairs for name in pair))))

    def assign(self, row):
        outside = {name: row >> i & 1 for i, name in enumerate(self.untracked)}
        track = {part.id: row >> (len(self.untracked) + i) & 1 for i, part in enumerate(self.collections)}
        return outside, track

    def encode(self, outside, track):
        return (sum(outside[name] << i for i, name in enumerate(self.untracked)) |
                sum(track[part.id] << (len(self.untracked) + i) for i, part in enumerate(self.collections)))


def layout(untracked, tracks, pairs):
    return Shape(tuple(sorted(untracked)), tuple(sorted(tracks)), tuple(sorted(tuple(sorted(group)) for group in pairs)))


@dataclass(frozen=True)
class Reading:
    shape: Shape
    bad: frozenset


def seed():
    return Reading(layout(range(8), (), ()), frozenset(word for word in range(256) if word.bit_count() in (2, 4, 6)))


def bipolar(word, at):
    return word & (1 << at) != 0


def mix(values):
    return len(set(values)) == 2


def update(state, use, fresh):
    before = state.shape
    tracked = {name: (part.id, group) for part in before.collections for group in part.groups for name in group}
    in_pair = {name: pair for pair in before.pairs for name in pair}
    untracked = set(before.untracked)
    collections = {part.id: list(part.groups) for part in before.collections}
    pairs = set(before.pairs)
    born = fresh[0]
    detached = []
    leftovers = ()
    distinct_tracks = ()
    chosen_track = None
    eaten_z = tuple(name for name in use if name in untracked)

    if any(name in in_pair for name in use):
        if use not in pairs:
            return "refused cross with released pair", None, ()
        mode = "spend released pair"
        pairs.remove(use)
        collections[born] = [fresh]
    elif len(eaten_z) == 2:
        mode = "two untracked"
        untracked.difference_update(use)
        collections[born] = [fresh]
    elif len(eaten_z) == 1:
        mode = "group and untracked"
        bad_name = eaten_z[0]
        untracked.remove(bad_name)
        chosen_track, group = tracked[next(name for name in use if name in tracked)]
        remaining = tuple(name for name in group if name not in use)
        collections[chosen_track].remove(group)
        if len(remaining) == 2:
            detached.append(remaining)
        else:
            collections[chosen_track].append(remaining)
        collections[chosen_track].append(fresh)
    else:
        (left, first), (right, second) = (tracked[name] for name in use)
        if first == second:
            mode = "within group"
            chosen_track = left
            collections[left].remove(first)
            leftovers = tuple(name for name in first if name not in use)
            untracked.update(leftovers)
            collections[born] = [fresh]
        else:
            mode = "cross within collection" if left == right else "merge collections"
            for holder, group in ((left, first), (right, second)):
                remaining = tuple(name for name in group if name not in use)
                collections[holder].remove(group)
                if len(remaining) == 2:
                    detached.append(remaining)
                else:
                    collections[holder].append(remaining)
            if mode == "merge collections":
                distinct_tracks = (left, right)
                chosen_track = min(left, right)
                discarded = max(left, right)
                collections[chosen_track].extend(collections.pop(discarded))
            else:
                chosen_track = left
            collections[chosen_track].append(fresh)
    pairs.update(detached)
    after = layout(untracked, (Collection(i, tuple(sorted(groups))) for i, groups in collections.items() if groups), pairs)
    assert after.width <= 16, ("chosen scope too large for the abstract predicate table", mode, after.width)
    accepted = set()
    released_parity = len(detached) % 2
    for trial in range(1 << after.width):
        z, p = after.assign(trial)
        earlier_z = {name: z[name] for name in before.untracked if name in z}
        earlier_p = {part.id: p[part.id] for part in before.collections if part.id in p}

        def included():
            return before.encode(earlier_z, earlier_p) in state.bad

        if mode == "spend released pair":
            valid = p[born] == 0 and included()
        elif mode == "two untracked":
            first, second = use
            earlier_z[first] = 0
            earlier_z[second] = 1 ^ p[born]
            one = included()
            earlier_z[first] ^= 1
            earlier_z[second] ^= 1
            valid = one and included()
        elif mode == "within group":
            earlier_p[chosen_track] = p.get(chosen_track, 0) ^ (sum(z[name] for name in leftovers) % 2) ^ 1 ^ p[born]
            valid = (p[born] == 0 or mix(z[name] for name in leftovers)) and included()
        elif mode == "group and untracked":
            earlier_z[bad_name] = 0
            earlier_p[chosen_track] = p[chosen_track] ^ 1 ^ released_parity
            one = included()
            earlier_z[bad_name] ^= 1
            earlier_p[chosen_track] ^= 1
            valid = one and included()
        elif mode == "cross within collection":
            earlier_p[chosen_track] = p[chosen_track] ^ 1 ^ released_parity
            valid = included()
        else:
            assert mode == "merge collections"
            first, second = distinct_tracks
            earlier_p[first] = 0
            earlier_p[second] = p[chosen_track] ^ 1 ^ released_parity
            one = included()
            earlier_p[first] ^= 1
            earlier_p[second] ^= 1
            valid = one and included()
        if valid:
            accepted.add(trial)
    return mode, Reading(after, frozenset(accepted)) if accepted else None, tuple(sorted(detached))


def if_then(diagram, condition, yes, no):
    return diagram.either(diagram.both(condition, yes), diagram.both(diagram.negate(condition), no))


def compiled_predicate(diagram, shape, accepted):
    conditions = tuple(diagram.node(name, 0, 1) for name in shape.untracked)
    conditions += tuple(diagram.parity(group.names, 1) for group in shape.collections)

    @cache
    def reduce_input(position, normalized_rows):
        if not normalized_rows:
            return 0
        if len(normalized_rows) == 1 << (len(conditions) - position):
            return 1
        zero, one = [], []
        for row in normalized_rows:
            (one if row & 1 else zero).append(row >> 1)
        return if_then(diagram, conditions[position], reduce_input(position + 1, tuple(one)),
                       reduce_input(position + 1, tuple(zero)))

    return reduce_input(0, tuple(sorted(accepted)))


def compiled_missing(diagram, state):
    shape = state.shape
    conditions = [compiled_predicate(diagram, shape, state.bad)]
    conditions.extend(diagram.weight(group, range(1, len(group))) for track in shape.collections for group in track.groups)
    conditions.extend(diagram.weight(pair, (1,)) for pair in shape.pairs)
    return diagram.all(conditions)


def literal_pair(diagram, hole, name, other):
    """A two-input completion test using joint traversal of two literal cofactors."""
    for values in (0, 1):
        @cache
        def search(first, second):
            if 0 in (first, second):
                return False
            if first == second == 1:
                return True
            left, low_left, high_left = diagram.nodes[first]
            right, low_right, high_right = diagram.nodes[second]
            top = min(left, right)
            if left != top:
                low_left = high_left = first
            if right != top:
                low_right = high_right = second
            if top == name:
                return search(low_left, high_right)
            if top == other:
                return search(high_left, low_right) if values else search(low_left, high_right)
            return search(low_left, low_right) or search(high_left, high_right)

        result = search(hole, hole)
        search.cache_clear()
        if result:
            return True
    return False


def predicted_menu(state):
    shape = state.shape
    untracked = {name: pos for pos, name in enumerate(shape.untracked)}
    grouped = {name: len(untracked) + i for i, track in enumerate(shape.collections) for name in track.names}
    detached = {name: pair for pair in shape.pairs for name in pair}

    @cache
    def both(minus):
        return any(word ^ minus in state.bad for word in state.bad)

    result = set()
    for pair in combinations(shape.visible, 2):
        first, second = pair
        if first in detached or second in detached:
            can_write = pair in shape.pairs
        elif first in grouped and second in grouped and grouped[first] == grouped[second]:
            can_write = True
        else:
            earlier = grouped[first] if first in grouped else untracked[first]
            later = grouped[second] if second in grouped else untracked[second]
            can_write = both((1 << earlier) ^ (1 << later))
        if can_write:
            result.add(pair)
    return result


def counts(state):
    shape = state.shape
    groups = [group for track in shape.collections for group in track.groups]
    return {"untracked": len(shape.untracked), "tracked": sum(map(len, groups)), "groups": len(groups),
            "collections": len(shape.collections), "released_pairs": len(shape.pairs),
            "W": sum(track.weight for track in shape.collections),
            "excess": sum(max(0, len(track.names) - 2 * track.weight) for track in shape.collections),
            "largest_W": max((track.weight for track in shape.collections), default=0),
            "within_group_pairs": sum(len(group) * (len(group) - 1) // 2 for group in groups),
            "abstract_predicate_bits": shape.width, "true_predicate_rows": len(state.bad)}


def check_changes(before, after, mode, use, detached):
    old, new = counts(before), counts(after)
    change = {label: new[label] - old[label] for label in old}
    removed_groups = [group for track in before.shape.collections for group in track.groups if set(use) <= set(group)]
    if mode == "within group":
        len_old = len(removed_groups[0])
        containing = next(track for track in before.shape.collections if removed_groups[0] in track.groups)
        wanted = (6 - len_old, 6 - len_old, len_old - 2, 0, int(len(containing.groups) > 1))
    elif mode in ("merge collections", "cross within collection"):
        wanted = (2, 4 - 2 * len(detached), 0, len(detached), -int(mode == "merge collections"))
    elif mode == "group and untracked":
        wanted = (3, 5 - 2 * len(detached), -1, len(detached), 0)
    elif mode == "two untracked":
        wanted = (4, 6, -2, 0, 1)
    else:
        assert mode == "spend released pair"
        wanted = (4, 6, 0, -1, 1)
    assert tuple(change[k] for k in ("W", "tracked", "untracked", "released_pairs", "collections")) == wanted
    assert change["tracked"] + change["untracked"] + 2 * change["released_pairs"] == 4
    assert change["excess"] <= (2 if mode == "within group" else 0)
    assert mode == "within group" or change["largest_W"] >= 0
    return change


def show_shape(state):
    shape = state.shape
    return {"untracked": shape.untracked, "collections": [{"id": part.id, "groups": part.groups} for part in shape.collections],
            "marked_released_pairs": shape.pairs, "counts": counts(state)}


class Trial:
    def __init__(self):
        self.state = seed()
        self.rows = [tuple(range(8))]
        self.records = []
        self.factor_checks = []
        self.rejected = []
        self.weakening = {}
        self.total_moves = Counter()
        self.within_sizes = []
        self.direct_checks = None
        self.record("seed")

    def literal(self):
        physical_counts = PROJECT.occurrences(self.rows)
        assert all(frequency in (1, 2) for frequency in physical_counts.values())
        seen = tuple(sorted(name for name, frequency in physical_counts.items() if frequency == 1))
        assert seen == self.state.shape.visible and len(seen) == 4 * len(self.rows) + 4
        diagram = Diagram()
        allowed = PROJECT.physical_read(diagram, self.rows, seen)
        return diagram, diagram.negate(allowed), seen

    def record(self, label, born=None):
        diagram, hole, seen = self.literal()
        state = self.state
        assert hole not in (0, 1)
        assert hole == compiled_missing(diagram, state), (label, self.rows)
        assert diagram.both(hole, diagram.parity(seen, (len(self.rows) - 1) % 2 ^ 1)) == 0
        truth = {pair for pair in combinations(seen, 2) if literal_pair(diagram, hole, *pair)}
        predicted = predicted_menu(state)
        assert predicted == truth, (label, sorted(predicted ^ truth))
        for part in state.shape.collections:
            in_collection = set(combinations(sorted(part.names), 2))
            assert in_collection <= truth
            assert 3 * part.weight <= 2 * len(part.names) <= 6 * part.weight
        if state.shape.collections:
            data = counts(state)
            assert sum(len(part.names)**2 for part in state.shape.collections) <= (4 * data["largest_W"] * data["W"] +
                                                                                  5 * data["largest_W"] * data["excess"])
        data = counts(state)
        two_untracked = self.total_moves["two untracked"]
        one_untracked = self.total_moves["group and untracked"]
        from_pair = self.total_moves["spend released pair"]
        assert data["untracked"] + 2 * two_untracked + one_untracked == 8 + sum(size - 2 for size in self.within_sizes)
        assert data["W"] == (2 * (len(self.rows) - 1) + 2 * two_untracked + one_untracked + 2 * from_pair
                             + sum(4 - size for size in self.within_sizes))
        assert self.total_moves["merge collections"] <= len(self.within_sizes) + two_untracked + from_pair
        assert data["within_group_pairs"] + len(state.shape.pairs) <= (5 * len(seen)) // 2
        entry = {"label": label, "written_knots": len(self.rows), "width": len(seen), "new_knot": self.rows[-1],
                 "masked_word_count": diagram.count(hole, seen), "pair_checks": len(seen) * (len(seen) - 1) // 2,
                 "actual_offers": len(truth), "bdd_nodes": len(diagram.nodes), **show_shape(state)}
        if born:
            entry.update(born)
        self.records.append(entry)
        return truth

    def birth(self, first, second, label):
        use = tuple(sorted((first, second)))
        fresh = self.next_names()
        old = self.state
        assert use in predicted_menu(old)
        mode, state, detached = update(old, use, fresh)
        assert state is not None
        changes = check_changes(old, state, mode, use, detached)
        self.total_moves[mode] += 1
        if mode == "within group":
            prior_group = next(group for track in old.shape.collections for group in track.groups if set(use) <= set(group))
            self.within_sizes.append(len(prior_group))
        self.rows.append((*use, *fresh))
        self.state = state
        self.record(label, {"mode": mode, "detached": detached, "changes": changes})
        return fresh

    def next_names(self):
        start = max(self.rows[-1]) + 1
        return tuple(range(start, start + 6))

    def direct_append(self, use):
        fresh = self.next_names()
        visible = tuple(name for name in self.state.shape.visible if name not in use) + fresh
        return PROJECT.physical_read(Diagram(), [*self.rows, (*use, *fresh)], visible)

    def reject_cross(self, first, second):
        use = tuple(sorted((first, second)))
        assert use not in predicted_menu(self.state)
        assert self.direct_append(use) == 1
        self.rejected.append({"stage": len(self.rows), "inputs": use, "trial_append_is_free": True})

    def compare_literal_small(self):
        diagram, hole, seen = self.literal()
        hidden = sorted(set().union(*self.rows) - set(seen))
        allowed_totals = (0, 1, 3, 5, 7, 8)
        for observed_bits in product((0, 1), repeat=len(seen)):
            word = dict(zip(seen, observed_bits))
            allowed = False
            for hidden_bits in product((0, 1), repeat=len(hidden)):
                word.update(zip(hidden, hidden_bits))
                if all(sum(word[name] for name in row) in allowed_totals for row in self.rows):
                    allowed = True
                    break
            assert allowed != diagram.evaluate(hole, word)
        for use in combinations(seen, 2):
            assert (self.direct_append(use) != 1) == literal_pair(diagram, hole, *use)
        self.direct_checks = {"stages": len(self.rows), "individually_checked_words": 2**len(seen),
                              "append_projections": len(seen) * (len(seen) - 1) // 2}

    def factor(self, side, label, expected, weights=None):
        diagram, hole, seen = self.literal()
        part, rest = set(side), set(seen) - set(side)
        assert part and rest
        left, right = hole, hole
        for name in sorted(rest):
            left = diagram.hide(left, name)
        for name in sorted(part):
            right = diagram.hide(right, name)
        recombined = diagram.both(left, right)
        actual = recombined == hole
        assert actual == expected
        if weights is not None:
            assert left == diagram.weight(part, weights)
        allowed_on_side = diagram.negate(hole)
        for name in sorted(rest):
            allowed_on_side = diagram.hide(allowed_on_side, name)
        self.factor_checks.append({"label": label, "stage": len(self.rows), "queried_names": sorted(part),
                                   "missing_set_factors_at_cut": actual,
                                   "weights_of_missing_margin": weights,
                                   "plain_allowed_projection_free": allowed_on_side == 1,
                                   "counterexample_word": diagram.example(diagram.both(recombined, diagram.negate(hole)), seen)})

    def total_parity_shortcut(self):
        diagram, hole, seen = self.literal()
        shape = self.state.shape
        width = len(shape.collections)
        mask = (1 << len(shape.untracked)) - 1
        by_total = {(word & mask, (word >> len(shape.untracked)).bit_count() % 2) for word in self.state.bad}
        weakened = frozenset((p << len(shape.untracked)) | z for z, total in by_total for p in range(1 << width)
                             if p.bit_count() % 2 == total)
        wrong = compiled_missing(diagram, Reading(shape, weakened))
        example = diagram.example(diagram.both(wrong, diagram.negate(hole)), seen)
        assert example is not None
        self.weakening["replace_collection_parities_with_their_XOR"] = {"stage": len(self.rows), "names": seen,
            "incorrectly_predicted_missing_word": example, "shape": show_shape(self.state)}

    def omit_all(self):
        _, _, seen = self.literal()
        for index in range(len(self.rows)):
            assert PROJECT.physical_read(Diagram(), self.rows[:index] + self.rows[index + 1:], seen) == 1

    def result(self):
        return {"chronological_rows": self.rows, "stages": self.records, "factor_checks": self.factor_checks,
                "shortcut_counterexamples": self.weakening, "move_counts": dict(self.total_moves),
                "within_group_input_sizes": self.within_sizes, "refused_trial_appends": self.rejected,
                "direct_small_checks": self.direct_checks}


def tracked_history(pilot, releasing_merge=False):
    trial = Trial()
    if not releasing_merge:
        trial.compare_literal_small()
    first = trial.birth(0, 1, "first six tracked from seed")
    second = trial.birth(first[0], 2, "join tracked and untracked")
    third = trial.birth(*second[:2], "one group retires to untracked with a new six")
    trial.factor(third, "distinct active collections remain coupled", False)
    trial.total_parity_shortcut()
    fourth = trial.birth(first[1], third[0], "crossing two collections really merges them")
    if pilot:
        return trial.result()
    trial.birth(first[2], third[1], "cross in one collection shortens a four")
    later = trial.birth(third[2], fourth[0], "another cross retains the same collection")
    if releasing_merge:
        separate = trial.birth(3, 4, "a second collection arrives while the tracked three waits")
        trial.birth(first[3], separate[0], "merge with a tracked three and release its unused names")
        trial.factor(first[4:], "the mixed pair produced at a merge factors", True, (1,))
        return trial.result()
    trial.birth(first[3], third[3], "one cross releases two mixed pairs")
    left = first[4:]
    right = third[4:]
    trial.factor(left, "the first released pair really factors", True, (1,))
    trial.factor(right, "the second released pair really factors", True, (1,))
    trial.reject_cross(left[0], right[0])
    separate = trial.birth(3, 4, "two untracked inputs while groups and released pairs persist")
    trial.reject_cross(left[0], right[0])
    trial.birth(later[0], separate[0], "a delayed merge skips both released pairs")
    child = trial.birth(*left, "spend a released pair after two unrelated writes")
    trial.factor(child, "fresh mixed even six is independent of the other choices", True, (2, 4))
    trial.reject_cross(right[0], child[0])
    trial.omit_all()
    return {**trial.result(), "physical_omissions_at_last_stage": len(trial.rows)}


def untracked_release_history():
    trial = Trial()
    first = trial.birth(0, 1, "first six only")
    for index, name in enumerate(first[:4]):
        trial.birth(name, index + 2, f"group with previously untracked name {index + 1}")
    explicit = first[4:]
    implicit = (6, 7)
    assert explicit in trial.state.shape.pairs and implicit not in trial.state.shape.pairs
    trial.factor(implicit, "untracked names can be an independent pair without a marked release", True, (1,))
    trial.factor(explicit, "the tracked pair is independently released", True, (1,))
    child = trial.birth(*implicit, "two untracked names in one genuinely separate factor")
    trial.factor(child, "untracked hidden split produces its own mixed even six", True, (2, 4))
    return trial.result()


def sole_group_history():
    trial = Trial()
    first = trial.birth(0, 1, "start with one tracked group")
    trial.compare_literal_small()
    trial.birth(*first[:2], "retire the only group of a collection")
    trial.birth(2, 3, "a later two-untracked choice updates the parity predicate")
    return trial.result()


def shortened_group(size):
    trial = Trial()
    first = trial.birth(0, 1, "start with six to be shortened")
    for index, name in enumerate(first[:-size]):
        trial.birth(name, index + 2, f"shorten the original six with untracked input {index + 1}")
    return trial, first[-size:]


def boundary_inside_history(size):
    trial, group = shortened_group(size)
    child = trial.birth(*group[:2], f"write within a tracked group of size {size}")
    if size == 3:
        trial.factor(child, "a leftover of size one cannot supply mixed bits", True, (2, 4))
    return trial.result()


def excess_history():
    trial = Trial()
    inputs = [(0, 1), (2, 8), (14, 15), (9, 20), (10, 21), (22, 26),
              (3, 4), (5, 6), (7, 16), (17, 18), (32, 33), (38, 39)]
    for first, second in inputs:
        trial.birth(first, second, "fixed continuation toward positive excess")
    excess = next(part for part in trial.state.shape.collections if len(part.names) > 2 * part.weight)
    assert tuple(map(len, excess.groups)) == (3, 3, 5)
    return {**trial.result(), "collection_violating_g_at_most_twice_W": excess.groups}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    arguments = parser.parse_args()
    result = {"tracked_collisions_and_releases": tracked_history(arguments.pilot)}
    if not arguments.pilot:
        result.update(untracked_release=untracked_release_history(), sole_group=sole_group_history(),
                      releasing_merge=tracked_history(False, releasing_merge=True), positive_excess=excess_history())
        result.update({f"within_size_{size}": boundary_inside_history(size) for size in (3, 4, 5)})
    if arguments.output:
        arguments.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
