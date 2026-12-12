"""Read the two chosen-arrival laws from an unordered family of NAE triples."""

import argparse
import importlib.util
import json
import sys
from collections import Counter, defaultdict, deque
from itertools import combinations, permutations
from pathlib import Path


PRIOR_PATH = Path(__file__).resolve().parents[2] / "PRODUCT-HELPER-20261211-001" / "finite" / "reader.py"
PRIOR_SPEC = importlib.util.spec_from_file_location("product_helper_unordered_reader", PRIOR_PATH)
PRIOR = importlib.util.module_from_spec(PRIOR_SPEC)
sys.modules[PRIOR_SPEC.name] = PRIOR
PRIOR_SPEC.loader.exec_module(PRIOR)

from product_helper_unordered_reader import (  # noqa: E402
    Interpretation, MEETING_BY_PAIR, MEETINGS, Producer, Reading, SEED_ROLES,
    advance, fixed_partner as prior_partner, legal_target, name_key,
)


def selected(t):
    if t < 4 or t % 3 == 0:
        return None
    if t % 3 == 1:
        return ("B", t, 5 * t)
    return ("A", t, 7 * t)


def selected_v(v, view, law):
    kind, t, j = view.signals[v]
    target = selected(t)
    if kind != "V" or target is None:
        return None
    if law == "guide":
        return target if j == target[2] else None
    maker = view.producers.get(v)
    return target if j > 0 and maker is not None and maker.action == "advance" else None


def earlier_products(v, view):
    """Use actual V and H makers, following their advancing input each time."""
    while view.producers[v].action == "advance":
        v = view.producers[v].inputs[0]
    return_maker = view.producers[v]
    assert return_maker.action == "meeting"
    h = return_maker.inputs[1]
    assert view.signals[h][0] == "H"
    required = [view.seed_names[2]]
    stack = []
    while h in view.producers:
        h, helper = view.producers[h].inputs
        if helper in view.signals and view.signals[helper][0] in ("A", "B"):
            stack.append(helper)
    return (*required, *reversed(stack))


def supports(view, supplied):
    """Compute the premises needed by each head in the unique-maker implications."""
    needs = {name: frozenset((name,)) for name in supplied}
    for head, maker in view.producers.items():
        if head not in needs:
            first, second = maker.inputs
            if first in needs and second in needs:
                needs[head] = needs[first] | needs[second]
    return needs


def qualifies(u, v, supplied, needs):
    return u != v and u not in supplied and needs.get(u) == supplied


def fixed_partner(name, view):
    maker = view.producers.get(name)
    if maker is not None and maker.action == "selected":
        return maker.inputs[1]
    return prior_partner(name, view)


def h_partner(h, name, view):
    if name not in view.signals:
        return False
    kind, i, j = view.signals[name]
    if i != h:
        return False
    if kind in ("A", "B"):
        maker = view.producers.get(name)
        return (j == (5 if kind == "B" else 7) * h
                and maker is not None and maker.action in ("meeting", "selected"))
    return kind in ("R0", "R1") and 0 < j < (5 + 2 * int(kind[-1])) * h


def ordinary_meeting(c, u, view, reverse):
    cs, us = view.signals[c], view.signals[u]
    rule = MEETING_BY_PAIR.get(frozenset((cs[0], us[0])))
    if rule is None or cs[1:] != us[1:]:
        return None
    first, _, out = rule
    target = (out, *cs[1:])
    chosen = selected(cs[1])
    if first == "V" and chosen is not None and cs[2] == chosen[2]:
        if not reverse or target == chosen:
            return None
    return Producer("meeting", (c, u) if cs[0] == first else (u, c), target)


def pair_actions(c, u, view, law, reverse):
    if c in view.signals and u in view.signals:
        ordinary = ordinary_meeting(c, u, view, reverse)
        if ordinary is not None:
            yield ordinary
        for v, other in ((c, u), (u, c)):
            target = selected_v(v, view, law)
            if target is not None:
                supplied = frozenset(earlier_products(v, view))
                if qualifies(other, v, supplied, supports(view, supplied)):
                    yield Producer("selected", (v, other), target)
    for source, partner in ((c, u), (u, c)):
        if source not in view.signals:
            continue
        tag = view.signals[source]
        kind, i, _ = tag
        allowed = (h_partner(i, partner, view) if kind == "H" and i > 0
                   else partner == fixed_partner(source, view))
        if allowed:
            yield Producer("advance", (source, partner), advance(tag))


def offers(view, law, reverse=False):
    by_tag = {tag: name for name, tag in view.signals.items()}
    assigned = set(by_tag) | {maker.target for maker in view.unfinished.values()}
    used = {frozenset(maker.inputs) for maker in (*view.producers.values(), *view.unfinished.values())}
    menu = {frozenset((name, view.a)): maker for name, maker in view.unfinished.items()}
    qualified = {}

    def offer(maker):
        pair = frozenset(maker.inputs)
        if legal_target(maker.target, assigned) and pair not in used:
            assert menu.get(pair, maker) == maker, (pair, menu.get(pair), maker)
            menu[pair] = maker

    for name, tag in view.signals.items():
        kind, t, j = tag
        successor = advance(tag)
        if legal_target(successor, assigned):
            if kind == "H" and t > 0:
                for candidate in view.signals:
                    if h_partner(t, candidate, view):
                        offer(Producer("advance", (name, candidate), successor))
            else:
                offer(Producer("advance", (name, fixed_partner(name, view)), successor))
        for first, second, _ in MEETINGS:
            other = by_tag.get((second, t, j))
            if kind == first and other is not None:
                ordinary = ordinary_meeting(name, other, view, reverse)
                if ordinary is not None:
                    offer(ordinary)
        target = selected_v(name, view, law)
        if target is not None and legal_target(target, assigned):
            if t not in qualified:
                supplied = frozenset(earlier_products(name, view))
                need = supports(view, supplied)
                qualified[t] = tuple(u for u in view.signals if u not in supplied and need.get(u) == supplied)
            for other in qualified[t]:
                if other != name:
                    offer(Producer("selected", (name, other), target))
    return menu


def recover(a, b, helper, seeds, pure, incident, finish, law, reverse):
    # The ready queue gives a topological order of the inferred makers, even
    # when the input triples arrive in an arbitrary order.
    view = Interpretation(a, b, helper, seeds, dict(zip(seeds, SEED_ROLES)), {}, {})
    known = set(seeds)
    if helper is not None:
        known.add(helper)
    assigned = set(SEED_ROLES)
    used = set()
    private = set()
    consumed = set()
    finishes = 0
    ready = deque(index for index, row in enumerate(pure) if len(row & known) >= 2)
    while ready:
        index = ready.popleft()
        if index in consumed:
            continue
        row = pure[index]
        pair = row & known
        if len(pair) != 2 or pair in used:
            return None
        d, = row - pair
        if len(incident[d]) != 1:
            return None
        actions = [maker for maker in pair_actions(*pair, view, law, reverse)
                   if legal_target(maker.target, assigned)]
        if not actions:
            return None
        assert len(actions) == 1, (pair, actions)
        maker, = actions
        used.add(pair)
        assigned.add(maker.target)
        consumed.add(index)
        private.add(d)
        if d not in finish:
            view.unfinished[d] = maker
            continue
        result = finish[d]
        if result in known or result in private:
            return None
        known.add(result)
        view.signals[result] = maker.target
        view.producers[result] = maker
        finishes += 1
        for follower in incident[result]:
            if follower not in consumed and len(pure[follower] & known) >= 2:
                ready.append(follower)
    if len(consumed) == len(pure) and 2 * finishes == len(finish):
        return view
    return None


def read_knots(knots, seed_count, law, reverse=False):
    """Enumerate whole interpretations and unite the offers of all survivors."""
    if law not in ("guide", "positive") or seed_count not in (5, 6):
        raise ValueError("use guide or positive law and five or six seed knots")

    def invalid(message):
        return Reading(frozenset(), (), error=message)

    if not knots:
        return invalid("the start has one knot")
    raw = []
    for row in knots:
        if (not isinstance(row, (tuple, list, set, frozenset)) or len(row) != 3
                or any(type(name) not in (int, str) for name in row)
                or len(set(row)) != 3):
            return invalid("each knot requires three distinct integer or string names")
        raw.append(frozenset(row))
    if len(set(raw)) != len(raw):
        return invalid("duplicate physical knot")
    pair_counts = Counter(frozenset(pair) for row in raw for pair in combinations(row, 2))
    if len(raw) == 1:
        return Reading(frozenset(pair_counts), ())
    if len(raw) < seed_count:
        match = [pair for pair, count in pair_counts.items() if count == len(raw)]
        if len(match) == 1:
            return Reading(frozenset(match), (), match[0])
        return invalid("incompatible start")
    repeated = [pair for pair, count in pair_counts.items() if count > 1]
    if len(repeated) != 1 or pair_counts[repeated[0]] != seed_count:
        return invalid("only the common pair may repeat, and only for the initial knots")
    core, = repeated
    ends = {name for row in raw if core <= row for name in row - core}
    suffix = [row for row in raw if not core <= row]
    attached = {name for row in suffix for name in row & core}
    if len(attached) > 1:
        return invalid("only one common distinction can be used in finishes")
    pure = [row for row in suffix if row.isdisjoint(core)]
    incident = defaultdict(list)
    helper_requirements = []
    for index, row in enumerate(pure):
        for name in row:
            incident[name].append(index)
        initial = row & ends
        if len(initial) == 3:
            return invalid("a claim must introduce a new private distinction")
        if seed_count == 6 and len(initial) == 2:
            helper_requirements.append(initial)
    helpers = ends.intersection(*helper_requirements) if seed_count == 6 else (None,)
    finish = {}
    for row in suffix:
        if row & core:
            x, y = row - core
            if x in ends or y in ends or x in finish or y in finish:
                return invalid("a finish needs its own two noninitial distinctions")
            finish[x], finish[y] = y, x
    readings = []
    pairs = set()
    for a, b in permutations(core):
        if attached and a not in attached:
            continue
        for helper in helpers:
            for seeds in permutations(ends - {helper}):
                view = recover(a, b, helper, seeds, pure, incident, finish, law, reverse)
                if view is not None:
                    readings.append(view)
                    pairs.update(offers(view, law, reverse))
    if not readings:
        return invalid("no role assignment can write these knots")
    return Reading(frozenset(pairs), tuple(readings), core)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, choices=(5, 6), required=True)
    parser.add_argument("--law", choices=("guide", "positive"), required=True)
    args = parser.parse_args()
    result = read_knots(json.load(sys.stdin), args.seeds, args.law)
    pairs = [sorted(pair, key=name_key) for pair in result.pairs]
    pairs.sort(key=lambda pair: tuple(map(name_key, pair)))
    print(json.dumps({"pairs": pairs, "assignment_count": len(result.assignments), "error": result.error}))
