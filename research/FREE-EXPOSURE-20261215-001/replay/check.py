#!/usr/bin/env python3
"""Backward payment queries and exact full-competition prices."""

import argparse
from dataclasses import dataclass
from fractions import Fraction
from functools import cached_property, lru_cache
from itertools import combinations, product
from math import comb, prod
import json


P = frozenset(range(51, 57))
PRIOR = ((1, 2), (3, 4), (5, 6), (7, 8))
PATHS = {"clear": PRIOR + ((9, 13), (10, 25), (11, 12)),
         "copy": PRIOR + ((13, 19), (10, 25), (11, 12))}
DOUBLES = ((51, 52), (53, 54), (55, 56))
OLDER = ((3, 4), (5, 6), (7, 8), (17, 34), (35, 36), (37, 38), (22, 23), (24, 25),
         (28, 29), (30, 31), (26, 32), (39, 40), (41, 42), (43, 44), (45, 46), (47, 48), (49, 50))
TURN = DOUBLES + OLDER + ((57, 141), (177, 178), (179, 180), (181, 182), (183, 58))


def mask(names):
    return sum(1 << (n - 1) for n in names)


def pull(request, paid, issue):
    """Pull back one product of whole parity classes."""
    if request is None:
        return None
    keep = []
    merge = paid
    untouched = issue
    pieces = []
    mixed_free = False
    for block, even in request:
        new = block & issue
        untouched &= ~new
        if not new:
            keep.append((block, even))
        elif new == block:
            if not even:
                pieces.append(new.bit_count() % 2)
        else:
            merge |= block ^ new
            mixed_free |= not even
    pieces += [1] * untouched.bit_count()
    if not pieces or pieces == [1]:
        return None
    forced_even = not mixed_free and (len(pieces) == 1 or pieces == [1, 1])
    assert not forced_even or merge.bit_count() % 2 == 0
    keep.append((merge, forced_even))
    return tuple(sorted(keep))


@lru_cache(maxsize=1024)
def at_seed(request):
    if request is None:
        return False
    covered = 0
    choices = []
    for block, even in request:
        assert not block & covered
        covered |= block
        if not even:
            choices.append(block.bit_count() % 2)
    assert covered < 256
    choices += [1] * (8 - covered.bit_count())
    # The initial missing set consists of the even words minus both
    # constants. Their piece-sign patterns are zero and choices.
    if not choices:
        return False
    return (1 << (len(choices) - 1)) > (2 if any(choices) else 1)


def direct_seed(request):
    if request is None:
        return False
    union = 0
    for block, _ in request:
        union |= block
    classes = {}
    for w in range(256):
        p = tuple((w & block).bit_count() % 2 for block, _ in request)
        if any(bit and even for bit, (_, even) in zip(p, request, strict=True)):
            continue
        obs = w & ~union, p
        classes[obs] = classes.get(obs, True) and w.bit_count() in (2, 4, 6)
    return any(classes.values())


@dataclass(frozen=True)
class History:
    tape: tuple = ()
    groups: tuple = (tuple(range(1, 9)),)

    @cached_property
    def live(self):
        return frozenset(n for g in self.groups for n in g)

    @property
    def first_new(self):
        return 9 + 6 * len(self.tape)

    def query(self, pair, even=False, seed_check=False):
        request = ((mask(pair), even),)
        for paid, issue in reversed(self.tape):
            request = pull(request, paid, issue)
            if request is None:
                return False
        result = at_seed(request)
        if seed_check:
            assert direct_seed(request) == result
        return result

    def extend(self, pair):
        assert set(pair) <= self.live and len(set(pair)) == 2
        issued = tuple(range(self.first_new, self.first_new + 6))
        groups = tuple(tuple(n for n in g if n not in pair) for g in self.groups) + (issued,)
        return History(self.tape + ((mask(pair), mask(issued)),), groups)

    @cached_property
    def parts(self):
        # On the physical eight-name histories each permission part is
        # complete, no name is isolated and surviving slots of a birth
        # are interchangeable. A single representative against each
        # remaining birth therefore identifies the entire named part.
        waiting = [g for g in self.groups if g]
        out = []
        while waiting:
            ref, *rest = waiting
            part = list(ref)
            waiting = []
            for g in rest:
                if self.query((ref[0], g[0])):
                    part.extend(g)
                else:
                    waiting.append(g)
            if len(ref) > 1:
                assert self.query(ref[:2])
            assert len(part) > 1
            out.append(frozenset(part))
        return tuple(out)


def menu_price(parts, pair):
    a, b = pair
    both = [next((p for p in parts if n in p), ()) for n in pair]
    assert all(both)
    n = sum(len(p) for p in parts if len(p) > 1)
    d, e = [len(p) - 1 for p in both]
    allowed = both[0] == both[1] and bool(d)
    named = Fraction(2, n * d) if allowed else Fraction()
    roles = sorted(map(birth, pair))
    slots = 0
    mass = Fraction()
    normal = Fraction()
    for p in parts:
        if len(p) <= 1:
            continue
        w = Fraction(2, n * (len(p) - 1))
        a = sum(birth(s) == roles[0] for s in p)
        b = sum(birth(s) == roles[1] for s in p)
        copies = comb(a, 2) if roles[0] == roles[1] else a * b
        normal += comb(len(p), 2) * w
        slots += copies
        mass += copies * w
    assert normal == bool(n)
    return dict(pair=pair, named=str(named), origin=str(mass), origin_slots=slots,
                eligible=n, degrees=(d, e), total_offers=sum(comb(len(p), 2) for p in parts),
                parts=[sorted(p) for p in parts], stopped=not n)


def birth(n):
    return 0 if n <= 8 else (n - 9) // 6 + 1


def crossing(parts, marked):
    n = sum(len(p) for p in parts if len(p) > 1)
    if not n:
        return Fraction()
    return sum(Fraction(2 * len(p & marked) * len(p - marked), n * (len(p) - 1))
               for p in parts if len(p) > 1)


def exact_joint(history, marked, verify_odd):
    if verify_odd:
        for part in history.parts:
            left = [tuple(sorted(part & marked & set(g))) for g in history.groups]
            right = [tuple(sorted((part - marked) & set(g))) for g in history.groups]
            for xs, ys in product(left, right):
                if xs and ys:
                    assert history.query((xs[0], ys[0]), even=True)
    return crossing(history.parts, marked)


def opening(label):
    tape = ((1, 2),) + tuple(tuple(n + 8 for n in pair) for pair in PATHS[label])
    state = History()
    records = []
    for pair in tape:
        rec = menu_price(state.parts, pair)
        assert Fraction(rec["named"]) and state.query(pair)
        records.append(dict(issued=state.first_new, **rec))
        state = state.extend(pair)
    assert len(state.live) == 40
    return state, records


def check_initial_menu(state):
    for part in state.parts:
        assert all(state.query(p, seed_check=True) for p in combinations(sorted(part), 2))
    full = {p for part in state.parts for p in combinations(sorted(part), 2)}
    assert all(state.query(p, seed_check=True) == (p in full) for p in combinations(sorted(state.live), 2))


def exact_immediate(state):
    p_first = exact_joint(state, P, verify_odd=True)
    p_both = Fraction()
    per = []
    for part in state.parts:
        if not part.intersection(P) or not part.difference(P):
            continue
        for group in state.groups:
            older = sorted((part - P).intersection(group))
            if not older:
                continue
            pair = (min(part & P), older[0])
            unit = Fraction(menu_price(state.parts, pair)["named"])
            multiplicity = len(part & P) * len(older)
            next_state = state.extend(pair)
            newest = frozenset(range(state.first_new, state.first_new + 6))
            second = exact_joint(next_state, newest, verify_odd=True)
            weight = unit * multiplicity
            p_both += weight * second
            per.append(dict(first=pair, older_slots=older, count=multiplicity, named_price=str(unit),
                            group_mass=str(weight), second_joint_probability=str(second),
                            second_parts=[sorted(x) for x in next_state.parts]))
    assert sum(Fraction(c["group_mass"]) for c in per) == p_first
    return dict(first_joint=str(p_first), consecutive_two=str(p_both), by_first_origin=per)


def trace(history, tape, permanent=False):
    rows = []
    parts = history.parts
    marked = P
    original_issue = P
    original_other = history.live - P
    on_tape = Fraction(1)
    origin_tape = Fraction(1)
    for step, pair in enumerate(tape, 1):
        crossing_now = (pair[0] in marked) != (pair[1] in marked)
        rec = menu_price(parts, pair)
        named = Fraction(rec["named"])
        if not permanent:
            assert bool(named) == history.query(pair)
        rec.update(step=step, first_new=history.first_new, on_tape_prefix=str(on_tape),
                   joint=crossing_now, available_joint_mass=str(crossing(parts, marked)))
        if crossing_now:
            rec["marked_turned_over"] = original_issue.isdisjoint(history.live)
            rec["outside_turned_over"] = original_other.isdisjoint(history.live)
            if named and not permanent:
                rec["odd_new_issue"] = history.query(pair, even=True)
                assert rec["odd_new_issue"]
        rows.append(rec)
        on_tape *= named
        origin_tape *= Fraction(rec["origin"])
        if not named:
            break
        fresh = frozenset(range(history.first_new, history.first_new + 6))
        history = history.extend(pair)
        if permanent:
            parts = tuple(p.difference(pair).union(fresh) if set(pair) <= p else p for p in parts)
        else:
            parts = history.parts
        if crossing_now:
            marked = original_issue = fresh
            original_other = history.live - fresh
        elif set(pair) <= marked:
            marked = marked.difference(pair).union(fresh)
    latest = tuple(range(history.first_new - 6, history.first_new))
    return dict(rows=rows, named=str(on_tape), origin=str(origin_tape),
                last_parts=[sorted(p) for p in parts], last_joint_mass=str(crossing(parts, marked)),
                most_recent_issue_odd=None if permanent else history.query(latest),
                live=sorted(history.live))


def older_loss(first):
    return ((3, 4), (5, 6), (7, first), (8, first + 6))


def newborn_branch(switch):
    return ((51, 3), (57, 58), (59, 60), (61, 70 if switch else 63), (62, 69), (81, 4))


def match_clear(tape):
    return tuple(tuple(27 if n == 17 else 17 if n == 27 else n for n in pair) for pair in tape)


def dataset(pilot):
    results = {}
    for label in (("copy",) if pilot else ("clear", "copy")):
        state, prepared = opening(label)
        check_initial_menu(state)
        prefix = prod(Fraction(r["named"]) for r in prepared)
        odd_on_opening = state.query(tuple(sorted(P)))
        assert odd_on_opening == (label == "copy")
        rows = dict(preparation=prepared, named_preparation=str(prefix),
                    odd_on_opening=odd_on_opening, immediate=exact_immediate(state))
        routes = {"older_loss": older_loss(57), "post_replacement_loss": DOUBLES + older_loss(75)}
        long = match_clear(TURN) if label == "clear" else TURN
        routes.update(turnover=long, newborn_first=newborn_branch(False), newborn_second=newborn_branch(True))
        if pilot:
            routes = dict(routes, turnover=long[:10])
        comparison = {}
        for k, tape in routes.items():
            actual, rival = trace(state, tape), trace(state, tape, permanent=True)
            matching = [a["step"] for a, b in zip(actual["rows"], rival["rows"])
                        if sorted(a["parts"]) == sorted(b["parts"])]
            comparison[k] = dict(logical=actual, permanent_parts=rival,
                                 named_joint_with_preparation=str(Fraction(actual["named"]) * prefix),
                                 matching_menus_before_steps=matching)
        rows.update(comparison=comparison)
        n = len(state.live)
        ambient = state.parts
        rival_first = crossing(ambient, P)
        p_many = Fraction()
        for part in ambient:
            s = len(part & P)
            if not s or s == len(part):
                continue
            new_size = len(part) + 4
            p_many += Fraction(2 * s * (len(part) - s), n * (len(part) - 1)) * Fraction(
                2 * 6 * (new_size - 6), (n + 4) * (new_size - 1))
        rows["permanent_parts_immediate"] = dict(first_joint=str(rival_first), consecutive_two=str(p_many))
        if not pilot:
            if label == "clear":
                assert rows["immediate"]["first_joint"] == "0"
                rows["bounded_chances"] = dict(two_uses_exact="0", first_use_exact="0")
            else:
                loss_a = comparison["older_loss"]["logical"]
                loss_b = comparison["post_replacement_loss"]["logical"]
                assert loss_a["last_joint_mass"] == loss_b["last_joint_mass"] == "0"
                losses = Fraction(loss_a["named"]) + Fraction(loss_b["named"])
                turnover = comparison["turnover"]["logical"]
                successful = [r for r in turnover["rows"] if r["joint"]]
                assert len(successful) == 2 and all(r["marked_turned_over"] for r in successful)
                assert successful[0]["outside_turned_over"]
                lower = Fraction(turnover["named"])
                immediate = Fraction(rows["immediate"]["consecutive_two"])
                no_second = comparison["newborn_first"]["logical"]
                yes_second = comparison["newborn_second"]["logical"]
                stopped_trial = no_second["rows"][-1]
                assert tuple(stopped_trial["pair"]) == tuple(yes_second["rows"][-1]["pair"]) == (81, 4)
                assert stopped_trial["named"] == "0" and no_second["last_joint_mass"] == "0"
                assert all(stopped_trial["degrees"]) and Fraction(yes_second["named"])
                assert no_second["most_recent_issue_odd"]
                loss_second = Fraction(stopped_trial["on_tape_prefix"])
                rows["bounded_chances"] = dict(first_use_lower=rows["immediate"]["first_joint"],
                                               two_use_lower=str(immediate + lower),
                                               both_marks_spent_and_first_exterior_spent_lower=str(lower),
                                               no_first_joint_lower=str(losses), at_most_one_joint_extra_lower=str(loss_second),
                                               first_use_upper=str(1 - losses),
                                               two_uses_upper=str(1 - losses - loss_second))
        results[label] = rows
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(dataset(args.pilot), indent=2 if args.pilot else None))
