"""Exact chronological menus and a query returning one failed physical tuple."""

from collections import Counter
from functools import cache
from pathlib import Path
import sys

from messages import bit, e8, exception_test, literal_counts, ownership


MENUS = Path(__file__).resolve().parents[2] / "MANY-MAKERS-WIDTH-20261211-001" / "controls"
sys.path.insert(0, str(MENUS))
from menus import E8, WEIGHTS, menu_factors, project


def make_birth(chronology, used):
    new = max(chronology[-1].names) + 1
    chronology.append(e8((*used, *range(new, new + 6))))


def menu_ancestry(rules, catalog=True):
    diagram = E8()
    allowed = diagram.physical_knot(rules[0].names)
    visible = set(rules[0].names)
    present = visible.copy()
    menus = menu_factors(diagram, allowed, visible, ()) if catalog else {}
    owner = {frozenset(visible): 0}
    parents = [None]
    timelines = [tuple(len(menu) for menu in menus)]
    for v, rule in enumerate(rules[1:], 1):
        consumed, new = rule.names[:2], rule.names[2:]
        assert set(consumed) <= visible and present.isdisjoint(new)
        present.update(new)
        visible.difference_update(consumed)
        visible.update(new)
        next_diagram = E8()
        extended = next_diagram.both(diagram.copy_to(allowed, next_diagram), next_diagram.physical_knot(rule.names))
        allowed = project(next_diagram, extended, consumed)
        assert allowed not in (0, 1)
        # All states of the all-odd parity class are possible. This checks K2 by projection.
        assert next_diagram.both(next_diagram.parity(visible, (v + 1) % 2), next_diagram.negate(allowed)) == 0
        if catalog:
            next_menus = menu_factors(next_diagram, allowed, visible, ())
            acting, = [group for group in menus if set(consumed) <= group]
            parents.append(owner[acting])
            preserved = set(menus) - {acting}
            assert preserved <= set(next_menus)
            for group in preserved:
                assert diagram.copy_to(menus[group], next_diagram) == next_menus[group]
            created = set(next_menus) - preserved
            assert set().union(*created) == (acting - set(consumed)) | set(new)
            owner = {**{group: owner[group] for group in preserved}, **dict.fromkeys(created, v)}
            menus = next_menus
            timelines.append(tuple(sorted(map(len, menus))))
        diagram = next_diagram
    return diagram, allowed, tuple(sorted(visible)), parents, timelines


def children_and_support(parents, rules):
    children = [[] for _ in parents]
    depth = [0] * len(parents)
    for i, parent in enumerate(parents[1:], 1):
        assert parent < i
        children[parent].append(i)
        depth[i] = depth[parent] + 1
    subtree = [tuple([i]) for i in range(len(parents))]
    for holder in reversed(range(len(parents))):
        subtree[holder] += tuple(j for child in children[holder] for j in subtree[child])
    supports = []
    for branch in subtree:
        supports.append(ownership(tuple(rules[j] for j in branch)))
    for immediate in children:
        for i, branch in enumerate(immediate):
            for sibling in immediate[:i]:
                assert not (set(supports[sibling]) & set(supports[branch]))
    return children, subtree, supports, depth


def replay_queries(rules, pins=None, first_hidden_names_only=None):
    diagram, relation, visible, parents, timelines = menu_ancestry(rules)
    if pins is None:
        word = diagram.example(diagram.negate(relation), visible)
        pins = dict(zip(visible, map(int, word)))
    assert set(pins) == set(visible) and not diagram.evaluate(relation, pins)
    children, subtree, supports, depth = children_and_support(parents, rules)
    hidden = tuple(sorted(set(ownership(rules)) - set(visible)))
    varied = len(hidden) if first_hidden_names_only is None else first_hidden_names_only
    assert 0 <= varied <= len(hidden)
    routes, length = Counter(), Counter()
    reach = Counter()
    query_examples = {}
    continued_constants = 0

    @cache
    def feasible(holder, given):
        physical = tuple(rules[i] for i in subtree[holder])
        chosen = dict(given)
        okay, _ = exception_test(physical, (1,) * len(physical), chosen)
        truth, = literal_counts(physical, exterior=(), pins=chosen)
        assert bool(truth) == okay
        return okay

    for h in range(1 << varied):
        assignment = pins | {name: bit(h, i) for i, name in enumerate(hidden)}
        known = pins.copy()
        selected = 0
        path, requests = [], []
        while True:
            path.append(selected)
            row = rules[selected].names
            pending = tuple(name for name in row if name not in known)
            if selected:
                assert set(pending) <= set(row[2:])
            for n in pending:
                known[n] = assignment[n]
                requests.append(n)
            total = sum(known[n] for n in row)
            if total not in WEIGHTS:
                break
            if total in (0, 8):
                continued_constants += 1
            for child in children[selected]:
                available = supports[child]
                given = tuple((n, known[n]) for n in sorted(available) if n in known)
                assert all(n in known or len(v) == 2 for n, v in available.items())
                if not feasible(child, given):
                    assert child > selected
                    if len(children[selected]) > 1:
                        reach[selected, child] += 1
                    selected = child
                    break
            else:
                raise AssertionError(("no impossible child", selected, path))
        assert len(set(requests)) == len(requests) <= 8 + 6 * depth[selected]
        assert len(requests) == len(set(known) - set(pins))
        routes[selected] += 1
        length[len(requests)] += 1
        query_examples.setdefault(selected, {"visited_holders": path, "query_order": requests,
                                              "failed_tuple": ''.join(str(known[n]) for n in row)})
    return {"physical_rows": tuple(rule.names for rule in rules), "pinned_values": sorted(pins.items()),
            "menu_sizes_along_history": timelines, "menu_tree_parent": parents, "max_menu_ancestry": max(depth),
            "total_hidden_assignments": 1 << len(hidden), "hidden_assignments_checked": 1 << varied,
            "hidden_names_set_to_zero_in_sample": hidden[varied:],
            "child_feasibility_checks_vs_literal_counts": feasible.cache_info().misses,
            "accepted_constant_tuple_visits": continued_constants, "queries_histogram": dict(sorted(length.items())),
            "failed_holder_histogram": dict(sorted(routes.items())), "examples_by_failed_holder": query_examples,
            "choices_at_branching_holders": [(*pair, n) for pair, n in sorted(reach.items())]}
