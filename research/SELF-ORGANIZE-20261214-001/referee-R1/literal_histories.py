"""Check matched histories by conjoining primitive knots and forgetting paid names.

Run from the repository root with .venv/bin/python -B under the referee's
resource limits. The program uses neither the study's code nor its factor
form. Complete menus and the claims about closures are outputs of the check.
"""

import argparse
from collections import Counter
from dataclasses import dataclass
from functools import cache
from itertools import combinations
import json
from math import comb
from pathlib import Path
from time import perf_counter


SEED = tuple(range(1, 9))
ROOTS = (tuple(range(9, 15)), tuple(range(15, 21)))
PREFIX = ((1, 2), (3, 4))
JOIN = (13, 19)
ALLOWED_WEIGHTS = (0, 1, 3, 5, 7, 8)


class Diagram:
    """Reduced ordered Boolean decision diagram, in increasing name order."""

    def __init__(self):
        self.nodes = [None, None]  # 0 and 1 are the constant functions
        self.unique = {}
        self.conjunctions = {}

    def node(self, name, low, high):
        if low == high:
            return low
        key = (name, low, high)
        if key not in self.unique:
            self.unique[key] = len(self.nodes)
            self.nodes.append(key)
        return self.unique[key]

    @staticmethod
    def branches(node, name, node_id):
        return node[1:] if node[0] == name else (node_id, node_id)

    def and_(self, first, second):
        if first > second:
            first, second = second, first
        if first == 0 or first == second:
            return first
        if first == 1:
            return second
        key = (first, second)
        result = self.conjunctions.get(key)
        if result is None:
            left, right = self.nodes[first], self.nodes[second]
            name = min(left[0], right[0])
            left_low, left_high = self.branches(left, name, first)
            right_low, right_high = self.branches(right, name, second)
            result = self.node(name, self.and_(left_low, right_low), self.and_(left_high, right_high))
            self.conjunctions[key] = result
        return result

    def negate(self, root):
        @cache
        def visit(node):
            if node <= 1:
                return 1 - node
            name, low, high = self.nodes[node]
            return self.node(name, visit(low), visit(high))

        return visit(root)

    def exists(self, root, names):
        largest_paid = max(names)

        @cache
        def visit(node):
            if node <= 1 or self.nodes[node][0] > largest_paid:
                return node
            name, low, high = self.nodes[node]
            low, high = visit(low), visit(high)
            if name in names:
                return self.negate(self.and_(self.negate(low), self.negate(high)))
            return self.node(name, low, high)

        return visit(root)

    def primitive(self, names):
        names = sorted(names)
        assert len(names) == len(set(names)) == 8

        @cache
        def visit(index, weight):
            if index == 8:
                return int(weight in ALLOWED_WEIGHTS)
            return self.node(names[index], visit(index + 1, weight), visit(index + 1, weight + 1))

        return visit(0, 0)

    def meet(self, allowed, pair):
        """Search for a word and its exact two-flip with both copies false."""
        first, second = sorted(pair)
        nodes = self.nodes
        failures = set()

        def search(left, right):
            if left == 1 or right == 1:
                return False
            if left == 0 or right == 0:
                return True  # The other copy is nonconstant or constantly false.
            l_name, l_low, l_high = nodes[left]
            r_name, r_low, r_high = nodes[right]
            name = min(l_name, r_name)
            if left == right and name > second:
                return True
            key = (left, right)
            if key in failures:
                return False
            if l_name != name:
                l_low = l_high = left
            if r_name != name:
                r_low = r_high = right
            if name == first or name == second:
                r_low, r_high = r_high, r_low
            if search(l_low, r_low) or search(l_high, r_high):
                return True
            failures.add(key)
            return False

        return search(allowed, allowed)

    def allows(self, root, name_mask):
        while root > 1:
            name, low, high = self.nodes[root]
            root = high if name_mask & (1 << (name - 1)) else low
        return bool(root)

    def from_all_knots(self, rows, seed=SEED):
        """Conjoin the entire physical history before forgetting any name."""
        root = self.primitive(seed)
        for pair, fresh in rows:
            root = self.and_(root, self.primitive(pair + fresh))
        paid = {name for pair, _ in rows for name in pair}
        return self.exists(root, paid) if paid else root


@dataclass(frozen=True)
class History:
    allowed: int
    live: frozenset
    rows: tuple = ()

    def after(self, diagram, pair, *, verify=True):
        assert pair[0] != pair[1] and set(pair) <= self.live
        if verify:
            assert diagram.meet(self.allowed, pair), (self.rows, pair)
        first_fresh = 9 + 6 * len(self.rows)
        fresh = tuple(range(first_fresh, first_fresh + 6))
        joint = diagram.and_(self.allowed, diagram.primitive(pair + fresh))
        allowed = diagram.exists(joint, set(pair))
        assert allowed != 1, (self.rows, pair)
        live = self.live.difference(pair).union(fresh)
        return History(allowed, live, self.rows + ((pair, fresh),))


def physical_closure(history, root):
    names = set(root)
    for pair, fresh in history.rows:
        if set(pair) <= names:
            names.update(fresh)
    return names & history.live


def physical_menu(diagram, root, names):
    return {pair for pair in combinations(sorted(names), 2) if diagram.meet(root, pair)}


def part_sizes(names, menu):
    parent = {name: name for name in names}

    def find(name):
        while name != parent[name]:
            name = parent[name]
        return name

    for x, y in menu:
        parent[find(y)] = find(x)
    sizes = sorted(Counter(map(find, names)).values())
    return sizes, len(menu) == sum(comb(size, 2) for size in sizes)


def explicit_truth_table(diagram, history):
    """Enumerate every physical word, including every paid-name filling."""
    physical = [SEED, *(pair + fresh for pair, fresh in history.rows)]
    masks = [sum(1 << (name - 1) for name in row) for row in physical]
    live_mask = sum(1 << (name - 1) for name in history.live)
    n = max(map(max, physical))
    allowed_live = set()
    satisfying_words = 0
    for word in range(1 << n):
        if all((word & mask).bit_count() in ALLOWED_WEIGHTS for mask in masks):
            satisfying_words += 1
            allowed_live.add(word & live_mask)
    missing = set()
    for word in range(1 << n):
        if word & live_mask != word:
            continue
        assert diagram.allows(history.allowed, word) == (word in allowed_live)
        if word not in allowed_live:
            missing.add(word)
    exact_menu = set()
    for x, y in combinations(sorted(history.live), 2):
        flip = (1 << (x - 1)) | (1 << (y - 1))
        if any(word ^ flip in missing for word in missing):
            exact_menu.add((x, y))
    assert exact_menu == physical_menu(diagram, history.allowed, history.live)
    return {
        "physical_variables": n,
        "physical_assignments": 1 << n,
        "physical_solutions": satisfying_words,
        "unpaid_assignments": 1 << len(history.live),
        "missing_words": len(missing),
        "legal_pair_queries": comb(len(history.live), 2),
        "legal_pairs": len(exact_menu),
    }


def validation():
    diagram = Diagram()
    history = History(diagram.primitive(SEED), frozenset(SEED))
    tests = [explicit_truth_table(diagram, history)]
    for pair in PREFIX:
        history = history.after(diagram, pair)
        assert history.allowed == diagram.from_all_knots(history.rows)
        tests.append(explicit_truth_table(diagram, history))
    return tests


def inside_payment(root, first_issued, way):
    if way == "A":
        return root[2:4], {}
    if way == "B":
        swaps = {root[3]: first_issued, first_issued: root[3]}
        return (root[2], first_issued), swaps
    swaps = {root[2]: first_issued, first_issued: root[2], root[3]: first_issued + 1, first_issued + 1: root[3]}
    return (first_issued, first_issued + 1), swaps


def map_pair(pair, swaps):
    return tuple(sorted(swaps.get(n, n) for n in pair))


def menus_for(diagram, panel):
    menus = {}
    sizes = {}
    incomplete = []
    closures = None
    live = None
    for key, (history, swaps) in panel.items():
        names = {swaps.get(n, n) for n in history.live}
        own_closures = [{swaps.get(n, n) for n in physical_closure(history, root)} for root in ROOTS]
        if closures is not None:
            assert closures == own_closures and live == names, key
        closures, live = own_closures, names
        menu = physical_menu(diagram, history.allowed, history.live)
        menus[key] = {map_pair(pair, swaps) for pair in menu}
        sizes[key], complete = part_sizes(live, menus[key])
        if not complete:
            incomplete.append(key)
    return menus, sizes, incomplete, closures, live


def survey(diagram, panel, join_names=frozenset(), join_descendants=frozenset()):
    menus, sizes, incomplete, closures, live = menus_for(diagram, panel)
    full = len(menus) == 4
    side_one, side_two = closures
    outside = live.difference(side_one, side_two)
    patterns = Counter()
    checks = Counter()
    violations = []
    witnesses = {}

    def check(obligation, condition, pair, bits):
        checks[obligation] += 1
        if not condition:
            violations.append({"obligation": obligation, "pair": pair, "pattern": bits})

    for pair in combinations(sorted(live), 2):
        x, y = pair
        bits = tuple(pair in menu for menu in menus.values())
        bit_word = "".join("1" if bit else "0" for bit in bits)
        patterns[bit_word] += 1
        unchanged = len(set(bits)) == 1
        if x not in side_one and y not in side_one:
            if full:
                check("L4_side_one", bits[0] == bits[2], pair, bit_word)
                check("L4_side_one", bits[1] == bits[3], pair, bit_word)
            else:
                check("L4_side_one", unchanged, pair, bit_word)
        if full:
            if x not in side_two and y not in side_two:
                check("L4_side_two", bits[0] == bits[1], pair, bit_word)
                check("L4_side_two", bits[2] == bits[3], pair, bit_word)
            check("L5_no_matching", bit_word not in ("1001", "0110"), pair, bit_word)
            if (x in side_one and y in side_two) or (x in side_two and y in side_one):
                row = (bits[0] or bits[1], bits[2] or bits[3])
                column = (bits[0] or bits[2], bits[1] or bits[3])
                check("L5_cross_closure_AND", bits == tuple(a and b for a in row for b in column), pair, bit_word)
        if x in outside and y in outside:
            check("corollary_outside_both", unchanged, pair, bit_word)
            if x in join_names or y in join_names:
                check("corollary_join_name_with_outside_partner", unchanged, pair, bit_word)
            if x in join_descendants or y in join_descendants:
                check("corollary_join_descendant_with_outside_partner", unchanged, pair, bit_word)
        if not unchanged:
            witnesses.setdefault("any_changed_pair", {"pair": pair, "pattern": bit_word})
            if x in join_names or y in join_names:
                witnesses.setdefault("join_name_changed_partner", {"pair": pair, "pattern": bit_word})
            if x in join_descendants or y in join_descendants:
                witnesses.setdefault("join_descendant_changed_partner", {"pair": pair, "pattern": bit_word})
        if full and sum(bits) in (1, 3):
            witnesses.setdefault("one_or_three_histories", {"pair": pair, "pattern": bit_word})

    assert comb(len(live), 2) == sum(patterns.values())
    summary = {
        "live_names": len(live),
        "part_sizes": sizes,
        "histories_without_complete_menus": incomplete,
        "patterns": dict(sorted(patterns.items())),
        "claim_checks": dict(checks),
        "violations": violations,
        "witnesses": witnesses,
    }
    return summary, menus


def prepare(variant, both_sides):
    diagram = Diagram()
    base = History(diagram.primitive(SEED), frozenset(SEED))
    for pair in PREFIX:
        base = base.after(diagram, pair)
    labels = ("AA", "A" + variant, variant + "A", variant * 2) if both_sides else ("A", variant)
    panel = {label: (base, {}) for label in labels}
    prefixes = {"both_sixes_issued": survey(diagram, panel)[0]}
    for side, root in enumerate(ROOTS[:2 if both_sides else 1]):
        for label, (history, swaps) in panel.items():
            first = history.after(diagram, root[:2])
            panel[label] = first, swaps
        prefixes[f"side_{side + 1}_first_inside_birth"] = survey(diagram, panel)[0]
        for label, (history, swaps) in panel.items():
            fresh = history.rows[-1][1]
            pair, new_swaps = inside_payment(root, fresh[0], label[side])
            panel[label] = history.after(diagram, pair), swaps | new_swaps
        prefixes[f"side_{side + 1}_second_inside_birth"] = survey(diagram, panel)[0]
    return diagram, panel, prefixes


def advance(diagram, panel, payment):
    return {label: (history.after(diagram, map_pair(payment, swaps)), swaps)
            for label, (history, swaps) in panel.items()}


def independent_order_check(diagram, panel):
    """Check eventual elimination and a reversed numbering of all names."""
    checked = set()
    counts = Counter()
    for history, _ in panel.values():
        if history.rows in checked:
            continue
        checked.add(history.rows)
        assert history.allowed == diagram.from_all_knots(history.rows)
        high = history.rows[-1][1][-1] + 1

        def reverse(name):
            return high - name

        reverse_rows = [(tuple(map(reverse, pair)), tuple(map(reverse, fresh))) for pair, fresh in reversed(history.rows)]
        reverse_diagram = Diagram()
        reverse_root = reverse_diagram.from_all_knots(reverse_rows, tuple(map(reverse, SEED)))
        reverse_menu = physical_menu(reverse_diagram, reverse_root, map(reverse, history.live))
        menu = {tuple(sorted(map(reverse, pair))) for pair in reverse_menu}
        assert menu == physical_menu(diagram, history.allowed, history.live)
        counts["histories"] += 1
        counts["menu_pairs_compared"] += comb(len(history.live), 2)
    return dict(counts)


def run_family(variant, both_sides, limit=None):
    diagram, panel, prefixes = prepare(variant, both_sides)
    joined = advance(diagram, panel, JOIN)
    join_names = frozenset(next(iter(joined.values()))[0].rows[-1][1])
    after_join, menus = survey(diagram, joined, join_names)
    possible = set.union(*menus.values())
    common = set.intersection(*menus.values())
    menu_patterns = Counter()
    totals = Counter()
    patterns = Counter()
    part_counts = Counter()
    violations = []
    witnesses = {}
    checked = sorted(common) if limit is None else sorted(common)[:limit]

    for pair in sorted(possible):
        word = "".join("1" if pair in menu else "0" for menu in menus.values())
        menu_patterns[word] += 1
    for payment in checked:
        after = advance(diagram, joined, payment)
        uses_join = bool(join_names.intersection(payment))
        fresh = frozenset(next(iter(after.values()))[0].rows[-1][1])
        out, _ = survey(diagram, after, join_names, fresh if uses_join else frozenset())
        totals.update(out["claim_checks"])
        totals["later_births_paying_at_least_one_join_name"] += uses_join
        totals["later_births_paying_two_join_names"] += set(payment) <= join_names
        patterns.update(out["patterns"])
        for sizes in out["part_sizes"].values():
            part_counts[str(len(sizes))] += 1
        for violation in out["violations"]:
            violations.append({"payment": payment, **violation})
        if out["histories_without_complete_menus"]:
            violations.append({"payment": payment, "incomplete_menus": out["histories_without_complete_menus"]})
        for name, witness in out["witnesses"].items():
            witnesses.setdefault(name, {"payment": payment, **witness})

    return {
        "variant": variant,
        "changed_contributions": 2 if both_sides else 1,
        "history_order": list(joined),
        "prepared_payments": {key: [pair for pair, _ in history.rows] for key, (history, _) in joined.items()},
        "matching_swaps": {key: swaps for key, (_, swaps) in joined.items()},
        "join_names": sorted(join_names),
        "prefixes": prefixes,
        "after_join": after_join,
        "whole_conjunction_and_reversed_name_validation": independent_order_check(diagram, joined),
        "union_of_legal_follow_choices": dict(sorted(menu_patterns.items())),
        "common_follow_choices": len(common),
        "common_follow_choices_checked": len(checked),
        "all_follow_choices_by_pair_pattern": dict(sorted(patterns.items())),
        "all_follow_choices_by_number_of_parts": dict(sorted(part_counts.items())),
        "all_follow_choices_claim_checks": dict(totals),
        "all_follow_choices_violations": violations,
        "first_follow_choices_with_witnesses": witnesses,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--variant", choices=("B", "C"))
    parser.add_argument("--changed-contributions", type=int, choices=(1, 2))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    started = perf_counter()
    variants = (args.variant,) if args.variant else ("B", "C")
    side_counts = (args.changed_contributions,) if args.changed_contributions else (1, 2)
    output = {
        "domain": "two disjoint untouched sixes from fixed seed payments; all common one-birth continuations unless limited by the pilot",
        "method": "primitive truth functions conjoined and paid names existentially forgotten; all pair queries test simultaneous missing words directly",
        "explicit_truth_table_validation": validation(),
        "families": [run_family(variant, sides == 2, 8 if args.pilot else None)
                     for variant in variants for sides in side_counts],
        "elapsed_seconds": perf_counter() - started,
    }
    result = json.dumps(output, indent=2) + "\n"
    if args.output:
        with args.output.open("x") as file:
            file.write(result)
    for family in output["families"]:
        print(family["variant"], family["changed_contributions"],
              family["common_follow_choices_checked"], family["all_follow_choices_by_pair_pattern"],
              family["first_follow_choices_with_witnesses"], flush=True)
    print(output["explicit_truth_table_validation"], flush=True)
    print(f"elapsed {output['elapsed_seconds']:.3f} seconds", flush=True)


if __name__ == "__main__":
    main()
