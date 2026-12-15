"""Literal comparison of the proposed opposite-incidence tree operations."""

from argparse import ArgumentParser
from collections import Counter, deque
from functools import cache
from itertools import combinations, product
import json
from math import prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "KEEP-THE-BLOCK-20261215-001/paired"))
from early import Diagram, SEED, compact, launches, literal_parts, pay
from minimum import mask, minimums


class Tree:
    def __init__(self, links=None, ranks=None):
        self.links = links if links is not None else {}
        self.ranks = ranks if ranks is not None else {}

    def copy(self):
        return Tree({node: set(other) for node, other in self.links.items()}, dict(self.ranks))

    def connect(self, a, b):
        assert a != b
        left = self.links.setdefault(a, set())
        right = self.links.setdefault(b, set())
        assert b not in left and a not in right
        left.add(b)
        right.add(a)

    def disconnect(self, a, b):
        self.links[a].remove(b)
        self.links[b].remove(a)

    def new_node(self, rank):
        node = min(self.ranks, default=0) - 1
        self.ranks[node] = rank
        self.links[node] = set()
        return node

    def path(self, a, b):
        todo = deque([(a, (a,))])
        seen = {a}
        while todo:
            end, route = todo.popleft()
            if end == b:
                return route
            for node in self.links[end] - seen:
                seen.add(node)
                todo.append((node, (*route, node)))
        return None

    def leaves(self, node, parent=None):
        if node > 0:
            return frozenset((node,))
        return frozenset().union(*(self.leaves(neighbor, node) for neighbor in self.links[node] - {parent}))

    def parts(self):
        remaining = set(self.links) - set(self.ranks)
        parts = []
        while remaining:
            first = min(remaining)
            start = next(iter(self.links[first]))
            part = self.leaves(start)
            assert first in part and part <= remaining
            parts.append(part)
            remaining -= part
        return parts

    def normalize(self, events):
        while True:
            fixed = next((node for node, rank in self.ranks.items() if rank in (0, len(self.links[node]))), None)
            if fixed is not None:
                rank = self.ranks.pop(fixed)
                old = tuple(self.links[fixed])
                for node in old:
                    assert node < 0, ("forced leaf", fixed, node)
                    self.disconnect(fixed, node)
                    self.ranks[node] -= int(rank == 0)
                del self.links[fixed]
                events["forces all one" if rank else "forces all zero"] += 1
                continue
            serial = next((node for node, rank in self.ranks.items() if rank == 1 and len(self.links[node]) == 2
                           and min(self.links[node]) < 0), None)
            if serial is None:
                break
            a, b = tuple(self.links[serial])
            self.disconnect(a, serial)
            self.disconnect(b, serial)
            del self.ranks[serial], self.links[serial]
            self.connect(a, b)
            events["suppressed"] += 1
        assert all(0 < self.ranks[node] < len(self.links[node]) for node in self.ranks)

    def birth(self, pair, issue):
        trial = self.copy()
        route = self.path(*pair)
        if route is None:
            return None, Counter()
        moves = {}
        events = Counter()
        for i, node in enumerate(route[1:-1], 1):
            removed = {route[i - 1], route[i + 1]}
            odd_neighbors = {other for other in self.links[node] if len(self.leaves(other, node)) % 2}
            combine = odd_neighbors - removed if self.ranks[node] == 2 and len(odd_neighbors) == 4 and removed <= odd_neighbors else ()
            moves[node] = combine
            if combine:
                events["combined two odd branches"] += 1
                assert len(combine) == 2
        for a, b in zip(route, route[1:]):
            trial.disconnect(a, b)
        for endpoint in pair:
            del trial.links[endpoint]
        center = trial.new_node(1)
        for node, combine in moves.items():
            if combine:
                new = trial.new_node(1)
                for other in combine:
                    trial.disconnect(node, other)
                    trial.connect(new, other)
                trial.connect(node, new)
            trial.connect(node, center)
        receipt = trial.new_node(2)
        trial.connect(receipt, center)
        for leaf in issue:
            trial.connect(receipt, leaf)
        trial.normalize(events)
        return trial, events

    def minima(self):
        @cache
        def words(node, parent, parent_choice):
            children = tuple(sorted(self.links[node] - {parent}))
            choose = self.ranks[node] - parent_choice
            if not 0 <= choose <= len(children):
                return ()
            answer = []
            for selected in combinations(children, choose):
                choices = []
                for child in children:
                    chosen = int(child in selected)
                    if child > 0:
                        choices.append((mask((child,)) if chosen else 0,))
                    else:
                        choices.append(words(child, node, 1 - chosen))
                answer.extend(sum(row) for row in product(*choices))
            return tuple(answer)

        factors = [words(next(iter(self.links[min(part)])), None, 0) for part in self.parts()]
        return {sum(terms) for terms in product(*factors)}

    def count_minima(self):
        @cache
        def count(node, parent, parent_choice):
            children = tuple(sorted(self.links[node] - {parent}))
            choose = self.ranks[node] - parent_choice
            if not 0 <= choose <= len(children):
                return 0
            return sum(prod(count(child, node, int(child not in selected)) for child in children if child < 0)
                       for selected in combinations(children, choose))

        return prod(count(next(iter(self.links[min(part)])), None, 0) for part in self.parts())


def starting_tree():
    tree = Tree()
    center = tree.new_node(2)
    for leaf in SEED:
        tree.connect(center, leaf)
    return tree


def validate(diagram, state, tree, all_words):
    assert {frozenset(part) for part in literal_parts(diagram, state)} == set(tree.parts())
    assert set(state[1]) == set(tree.links) - set(tree.ranks)
    for node, rank in tree.ranks.items():
        degree = len(tree.links[node])
        assert rank in (1, 2) and degree > rank
        assert sum(len(tree.leaves(other, node)) % 2 for other in tree.links[node]) % 2 == 0
    if all_words:
        assert tree.minima() == minimums(diagram, state)
    else:
        @cache
        def least(node):
            if node < 2:
                return (0, 1) if node == 0 else (float("inf"), 0)
            _, lo, hi = diagram.nodes[node]
            a, x = least(lo)
            b, y = least(hi)
            b += 1
            best = min(a, b)
            return best, (x if best == a else 0) + (y if best == b else 0)

        weight, count = least(state[0])
        assert weight == len(state[1]) // 4
        assert count == tree.count_minima(), (len(state[1]), count, tree.count_minima())


def early(depth):
    counters = Counter()
    named = Counter()
    rewrites = Counter()
    samples = {}

    def visit(diagram, state, tree, tape, multiplicity):
        validate(diagram, state, tree, True)
        rank = len(tape)
        counters[rank] += 1
        named[rank] += multiplicity
        if rank == depth:
            return
        fresh = tuple(range(9 + 6 * rank, 15 + 6 * rank))
        for paid, weight, child in launches(diagram, state, rank):
            new, actions = tree.birth(paid, fresh)
            assert new is not None
            rewrites.update(actions)
            joined = (*tape, paid)
            try:
                new_d, states = compact(diagram, {"state": child})
                visit(new_d, states["state"], new, joined, multiplicity * weight)
            except AssertionError as error:
                raise AssertionError((joined, new.ranks, new.links, str(error))) from error
            for action in actions:
                samples.setdefault(action, joined)

    d = Diagram()
    visit(d, (d.primitive(SEED), frozenset(SEED)), starting_tree(), (), 1)
    return {"depth": depth, "representatives": counters, "labelled_tapes": named, "actions": rewrites, "examples": samples}


def older_sample():
    source = RESEARCH / "READ-THE-NEXT-SIX-20261212-001/exchange/roles.json"
    d = Diagram()
    state = d.primitive(SEED), frozenset(SEED)
    tree = starting_tree()
    totals = Counter()
    first = {}
    rows = json.loads(source.read_text())["pairs"]
    for rank, pair in enumerate(rows, 1):
        paid = tuple(pair)
        fresh = tuple(range(9 + 6 * (rank - 1), 15 + 6 * (rank - 1)))
        tree, actions = tree.birth(paid, fresh)
        state, status = pay(d, state, paid, fresh)
        assert status == "paid" and tree is not None
        validate(d, state, tree, False)
        for action in actions:
            first.setdefault(action, {"rank": rank, "paid": paid})
        totals.update(actions)
        if len(d.nodes) > 24000:
            d, states = compact(d, {"state": state})
            state = states["state"]
    return {"rank": len(rows), "actions": totals, "first_action": first, "parts": sorted(map(len, tree.parts()))}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    result = {"all_early": early(2 if args.pilot else 4)}
    if not args.pilot:
        result["ranks_to_41"] = older_sample()
    print(json.dumps(result, indent=2))
