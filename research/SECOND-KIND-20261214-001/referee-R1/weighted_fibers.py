"""Exact missing-word fibers on independently sampled birth histories."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from struct import pack
import sys
from time import perf_counter


PRIOR_REFEREE = Path(__file__).resolve().parents[2] / "KEPT-CHANGES-20261214-001/referee-R1"
sys.path.insert(0, str(PRIOR_REFEREE))
from law import State  # noqa: E402


def mask(positions):
    return sum(1 << position for position in positions)


def profiles(positions, excluded):
    """Possible (parity, matching-exclusions) for assignments to positions."""
    rows = {}
    for i, row in enumerate(excluded):
        projection = row.intersection(positions)
        rows[projection] = rows.get(projection, 0) | (1 << i)
    specified = [(len(word) % 2, matches) for word, matches in rows.items()]
    populations = (1, 0) if not positions else (1 << (len(positions) - 1),) * 2
    for parity, population in enumerate(populations):
        if population > sum(p == parity for p, _ in specified):
            specified.append((parity, 0))
    return specified


class Diagram:
    """Canonical decision diagram over exact outside-word profiles."""

    def __init__(self):
        self.nodes = [None, None]
        self.unique = {}
        self.memo = {}
        self.negated = {0: 1, 1: 0}

    def node(self, order, options):
        options = tuple(options)
        if len(set(options)) == 1:
            return options[0]
        key = order, options
        if key not in self.unique:
            self.unique[key] = len(self.nodes)
            self.nodes.append(key)
        return self.unique[key]

    def apply(self, either, a, b):
        if a > b:
            a, b = b, a
        if a == b:
            return a
        if a <= 1:
            return (b if a == 0 else 1) if either else (0 if a == 0 else b)
        key = either, a, b
        if key not in self.memo:
            ao, ac = self.nodes[a]
            bo, bc = self.nodes[b]
            if ao < bo:
                children = (self.apply(either, child, b) for child in ac)
            elif bo < ao:
                children = (self.apply(either, a, child) for child in bc)
            else:
                assert len(ac) == len(bc)
                children = (self.apply(either, x, y) for x, y in zip(ac, bc))
            self.memo[key] = self.node(min(ao, bo), children)
        return self.memo[key]

    def complement(self, term):
        if term not in self.negated:
            order, options = self.nodes[term]
            self.negated[term] = self.node(order, map(self.complement, options))
        return self.negated[term]


@dataclass(frozen=True)
class Table:
    order: int
    names: frozenset
    named_mask: int
    parity: int
    excluded: tuple
    parent: int | None
    children: tuple
    subtree_mask: int
    subtree_parity: int
    subtree_has_exclusion: bool


class PartTables:
    def __init__(self, part):
        network = part._network
        self.root = max(network.tables, key=lambda holder: network.tables[holder].arity)
        hierarchy = [(self.root, None, ())]
        for index, (holder, parent_link, _) in enumerate(hierarchy):
            children = []
            for link in sorted(network.tables[holder].links - {parent_link}):
                first, second = network.links[link]
                child = second if first == holder else first
                hierarchy.append((child, link, ()))
                children.append((link, child))
            hierarchy[index] = holder, parent_link, tuple(children)
        assert len(hierarchy) == len(network.tables)
        self.tables = {}
        for index in reversed(range(len(hierarchy))):
            holder, parent, children = hierarchy[index]
            source = network.tables[holder]
            named_mask = mask(source.names)
            descendants = named_mask
            parity = source.parity
            exclusion = bool(source.excluded)
            for _, child in children:
                other = self.tables[child]
                descendants |= other.subtree_mask
                parity ^= other.subtree_parity
                exclusion |= other.subtree_has_exclusion
            self.tables[holder] = Table(index, source.names, named_mask,
                                        source.parity, source.excluded, parent, children,
                                        descendants, parity, exclusion)
            assert descendants  # a one-link branch without names would force its link
        assert self.tables[self.root].subtree_mask == part.name_mask

    def fibers(self, inside_mask):
        diagram = Diagram()
        empty_possible = False

        def visit(holder):
            nonlocal empty_possible
            table = self.tables[holder]
            if table.named_mask & inside_mask == table.named_mask:
                inside, outside = set(table.names), set()
            elif not table.named_mask & inside_mask:
                inside, outside = set(), set(table.names)
            else:
                inside = {n for n in table.names if (1 << n) & inside_mask}
                outside = set(table.names) - inside
            offset = 0
            mixed_children = []
            for link, child in table.children:
                subtree = self.tables[child]
                inside_bits = subtree.subtree_mask & inside_mask
                if inside_bits == subtree.subtree_mask:
                    inside.add(link)
                    offset ^= subtree.subtree_parity
                    empty_possible |= subtree.subtree_has_exclusion
                elif not inside_bits:
                    outside.add(link)
                else:
                    mixed_children.append((link, child))

            outside_rows = profiles(outside, table.excluded)
            outside_parities = tuple(diagram.node(table.order, (int(p == want) for p, _ in outside_rows))
                                     for want in (0, 1))
            outside_matches = tuple(diagram.node(table.order, (int(bool(matches & (1 << i)))
                                                              for _, matches in outside_rows))
                                    for i in range(len(table.excluded)))
            states = {
                (outside_parities[p], outside_parities[p ^ 1], p ^ offset,
                 tuple(term if matches & (1 << i) else 0
                       for i, term in enumerate(outside_matches)))
                for p, matches in profiles(inside, table.excluded)
            }
            for link, child in mixed_children:
                child_states = visit(child)
                excluded_bits = [int(link in row) for row in table.excluded]
                joined = set()
                for left_zero, left_one, left_parity, left_bad in states:
                    for right_zero, right_one, right_parity in child_states:
                        zero = diagram.apply(True,
                                             diagram.apply(False, left_zero, right_zero),
                                             diagram.apply(False, left_one, right_one))
                        one = diagram.apply(True,
                                            diagram.apply(False, left_zero, right_one),
                                            diagram.apply(False, left_one, right_zero))
                        bad = tuple(diagram.apply(False, term, (right_zero, right_one)[bit])
                                    for term, bit in zip(left_bad, excluded_bits))
                        joined.add((zero, one, left_parity ^ right_parity, bad))
                states = joined

            # Select the table's parity and forbid its exceptional rows.
            finished = set()
            for zero, one, parity, bad in states:
                residual = []
                for bit in (0, 1):
                    excluded = 0
                    for term, row in zip(bad, table.excluded):
                        if (table.parent in row) == bit:
                            excluded = diagram.apply(True, excluded, term)
                    residual.append(diagram.apply(False, (zero, one)[table.parity ^ bit],
                                                  diagram.complement(excluded)))
                finished.add((*residual, parity))
            return finished

        fibers = (set(), set())
        for root_zero, _, parity in visit(self.root):
            if root_zero:
                fibers[parity].add(root_zero)
            else:
                empty_possible = True
        return len(fibers[0] | fibers[1]), tuple(map(len, fibers)), empty_possible

    def literal(self, inside_mask):
        """Expand all named words and set each link from its descendant parity."""
        all_names = self.tables[self.root].subtree_mask
        names = [i for i in range(all_names.bit_length()) if (1 << i) & all_names]
        outside_mask = all_names ^ inside_mask
        fibers = {}
        for local_word in range(1 << len(names)):
            word = sum(1 << n for i, n in enumerate(names) if (1 << i) & local_word)
            valid = True
            for table in self.tables.values():
                active = {n for n in table.names if (1 << n) & word}
                for link, child in table.children:
                    subtree = self.tables[child]
                    if (word & subtree.subtree_mask).bit_count() % 2 != subtree.subtree_parity:
                        active.add(link)
                if table.parent is not None:
                    if (word & table.subtree_mask).bit_count() % 2 != table.subtree_parity:
                        active.add(table.parent)
                if len(active) % 2 != table.parity or active in table.excluded:
                    valid = False
                    break
            if valid:
                fibers.setdefault(word & inside_mask, set()).add(word & outside_mask)
        by_parity = tuple({frozenset(f) for s, f in fibers.items() if s.bit_count() % 2 == p}
                          for p in (0, 1))
        empty = len(fibers) < 1 << inside_mask.bit_count()
        return len(by_parity[0] | by_parity[1]), tuple(map(len, by_parity)), empty


def birth_of(name):
    return 0 if name < 9 else (name - 9) // 6 + 1


def root_kind(x, y):
    a, b = birth_of(x), birth_of(y)
    if a == b:
        return "one issued six" if a else "seed pair"
    return "two issued sixes" if min(a, b) else "seed and issued six"


class Sample:
    def __init__(self, rng):
        self.state = State.seed()
        self.ancestry = dict.fromkeys(range(1, 9), frozenset())
        self.crossed = set()
        self.inside_births = Counter()
        self.tape = []
        self.kinds = {}
        self.rng = rng

    def pay(self, x, y):
        step = len(self.tape) + 1
        fresh = range(6 * step + 3, 6 * step + 9)
        self.state.step(x, y, fresh)
        self.tape.append((x, y))
        self.kinds[step] = root_kind(x, y)
        x_ancestry, y_ancestry = self.ancestry.pop(x), self.ancestry.pop(y)
        common = x_ancestry & y_ancestry
        self.crossed.update(x_ancestry ^ y_ancestry)
        self.inside_births.update(common)
        self.ancestry.update(dict.fromkeys(fresh, common | {step}))

    def draw(self, mode, same_probability=0.5):
        if mode == "same-six" and self.rng.random() < same_probability:
            by = defaultdict(list)
            for n in self.ancestry:
                by[(birth_of(n), self.state.part_of(n))].append(n)
            choices = [names for names in by.values() if len(names) >= 2]
            if choices:
                return self.rng.sample(self.rng.choice(choices), 2)
        x = self.rng.choice(tuple(self.ancestry))
        part = self.state.part_of(x)
        return x, self.rng.choice([name for name in part._network.owners if name != x])

    def draw_target(self, root, inside_probability, pair_weighted):
        inside = self.rng.random() < inside_probability
        by = defaultdict(list)
        for n, owners in self.ancestry.items():
            if (root in owners) == inside:
                by[self.state.part_of(n)].append(n)
        choices = [names for names in by.values() if len(names) >= 2]
        if not choices:
            return None
        if pair_weighted:
            weights = [len(names) * (len(names) - 1) // 2 for names in choices]
            ticket = self.rng.randrange(sum(weights))
            for names, weight in zip(choices, weights):
                if ticket < weight:
                    return self.rng.sample(names, 2)
                ticket -= weight
            raise AssertionError("pair draw exceeded the total")
        return self.rng.sample(self.rng.choice(choices), 2)

    def survey(self, totals, root=None):
        members = defaultdict(dict)
        for n, owners in self.ancestry.items():
            if root is not None:
                owners = (root,) if root in owners else ()
            for owner in owners:
                if owner not in self.crossed:
                    part = self.state.part_of(n)
                    previous = members[owner].get(part, 0)
                    members[owner][part] = previous | (1 << n)
        layouts = {}
        for owner, parts in members.items():
            for part, inside in parts.items():
                if inside == part.name_mask:
                    continue
                if part not in layouts:
                    layouts[part] = PartTables(part)
                table_part = layouts[part]
                result = table_part.fibers(inside)
                width = len(part)
                if width <= totals.literal_width and totals.literal_checks < totals.literal_limit:
                    literal = table_part.literal(inside)
                    assert result == literal, (self.tape, owner, inside, result, literal)
                    totals.literal_checks += 1
                totals.record(self, owner, width, inside.bit_count(), result)


class Totals:
    def __init__(self, literal_width, literal_limit):
        self.literal_width = literal_width
        self.literal_limit = literal_limit
        self.literal_checks = 0
        self.rows = defaultdict(Counter)
        self.widest = Counter()
        self.max_inside_births = Counter()
        self.max_inside_names = Counter()
        self.counterexamples = []

    def record(self, sample, owner, width, inside_names, result):
        nonempty, by_parity, empty = result
        inside_births = sample.inside_births[owner]
        eligible = "inside birth" if inside_births else "no inside birth"
        kind = sample.kinds[owner]
        rows = self.rows[(eligible, kind)]
        rows[(nonempty, *by_parity, empty)] += 1
        self.widest[eligible] = max(self.widest[eligible], width)
        self.max_inside_births[eligible] = max(self.max_inside_births[eligible], inside_births)
        self.max_inside_names[eligible] = max(self.max_inside_names[eligible], inside_names)
        if nonempty >= 3 or max(by_parity) > 1:
            self.counterexamples.append({"tape": sample.tape.copy(), "root": owner, "fiber_result": result})

    def export(self):
        rows = []
        for (eligibility, kind), counts in sorted(self.rows.items()):
            for (number, even, odd, empty), count in sorted(counts.items()):
                rows.append({"eligibility": eligibility, "root_kind": kind, "nonempty_fibers": number,
                             "even_fibers": even, "odd_fibers": odd, "empty_fiber": empty, "rows": count})
        return {"rows": rows, "max_part_names": self.widest, "max_inside_names": self.max_inside_names,
                "max_inside_births": self.max_inside_births, "literal_checks": self.literal_checks,
                "counterexamples": self.counterexamples}


def survey(args):
    randomized = Random(args.seed)
    totals = Totals(args.literal_width, args.literal_limit)
    digests = []
    completed = 0
    for _ in range(args.histories):
        sample = Sample(randomized)
        if args.target:
            sample.pay(1, 2)
            if args.target == "issued":
                sample.pay(3, 4)
                sample.pay(9, 15)
            else:
                sample.pay(3, 9)
            root = len(sample.tape)
            for _ in range(args.births):
                pair = sample.draw_target(root, args.inside_probability, args.pair_weighted)
                if pair is None:
                    continue
                sample.pay(*pair)
                assert root not in sample.crossed
                sample.survey(totals, root)
        else:
            for birth in range(1, args.births + 1):
                sample.pay(*sample.draw(args.mode))
                if birth % args.every == 0:
                    sample.survey(totals)
        digest = sha256()
        for x, y in sample.tape:
            digest.update(pack("<II", x, y))
        digests.append(digest.hexdigest())
        completed += len(sample.tape)
    return {"births_completed_including_target_prefixes": completed, "tape_sha256": digests, **totals.export()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("plain", "same-six", "targeted"))
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--histories", type=int, default=1)
    parser.add_argument("--births", type=int, default=2000)
    parser.add_argument("--every", type=int, default=50)
    parser.add_argument("--literal-width", type=int, default=12)
    parser.add_argument("--literal-limit", type=int, default=48)
    parser.add_argument("--target", choices=("seed-issued", "issued"))
    parser.add_argument("--inside-probability", type=float, default=0.5)
    parser.add_argument("--pair-weighted", action="store_true")
    args = parser.parse_args()
    if (args.mode == "targeted") != bool(args.target):
        parser.error("targeted mode requires --target, while plain and same-six do not")
    started = perf_counter()
    results = survey(args)
    results["seconds"] = round(perf_counter() - started, 3)
    print(json.dumps({"parameters": vars(args), **results}, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
