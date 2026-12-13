"""Compare marked (d,u) readings and every corresponding update on the first controls."""

import argparse
import importlib.util
import json
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, permutations, product
from math import factorial, prod
from pathlib import Path

import networkx as nx


HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / "READ-THE-NEXT-SIX-20261212-001"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


POLICY = load("previous_six_release", BASE / "policy/check.py")
READER = load("previous_missing_relation_reader", BASE / "replay/check.py")
DIAGRAM = POLICY.physical.PHYSICAL.Diagram
RAW = POLICY.physical.PHYSICAL.raw_agreement
HALF = Fraction(1, 2)
ZERO = Fraction(0)


def pair(i, j):
    return (i, j) if i < j else (j, i)


def project(d, root, kept):
    """Forget every name outside kept into a fresh diagram."""
    target = DIAGRAM()
    roots = {0: 0, 1: 1}
    for n in d.reachable(root):
        name, low, high = d.nodes[n]
        a, b = roots[low], roots[high]
        roots[n] = target.node(name, a, b) if name in kept else target.either(a, b)
    return target, roots[root]


def count_pair(d, h, names, missing_count, i, j):
    a = d.fix(d.fix(h, i, 0), j, 1)
    b = d.fix(d.fix(h, i, 1), j, 0)
    others = set(names) - {i, j}
    unequal = d.count(a, others) + d.count(b, others)
    exchanged_and_still_missing = d.count(d.both(a, b), others)
    return Fraction(unequal - 2 * exchanged_and_still_missing, missing_count), Fraction(unequal, missing_count)


@dataclass
class Matrix:
    names: tuple[int, ...]
    values: dict

    def value(self, i, j):
        return self.values[pair(i, j)]

    def twins(self, i, j):
        return all(self.value(i, k) == self.value(j, k) for k in self.names if k != i and k != j)

    def d_only(self):
        return Matrix(self.names, {p: c[0] for p, c in self.values.items()})


def measurements(state):
    d = DIAGRAM()
    h = d.negate(state.dd.copy_to(state.allowed, d))
    names = tuple(sorted(state.live))
    offered = READER.meeting_pairs(d, h, names)
    groups = READER.components(names, offered)
    factors = []
    values = dict.fromkeys(combinations(names, 2), (HALF, HALF))
    whole = DIAGRAM()
    reconstructed = []
    for group in groups:
        local, table = project(d, h, set(group))
        factors.append((local, table, group))
        reconstructed.append(local.copy_to(table, whole))
        assert len(group) >= 2 and POLICY.flip(local, table, set(group)) == table
        assert not all(local.both(table, local.parity(group, p)) for p in (0, 1))
        interchange = READER.exchange_classes(local, table, group)
        denominator = local.count(table, group)
        for i, first in enumerate(interchange):
            for second in interchange[i:]:
                if first == second and len(first) == 1:
                    continue
                group_pairs = tuple(combinations(first, 2) if first == second else product(first, second))
                c = count_pair(local, table, group, denominator, *group_pairs[0])
                for a, b in group_pairs:
                    values[pair(a, b)] = c
    # Outside a factor independence, a fixed parity per factor and balanced
    # single names give d=u=1/2. Verify the factorization used by the count.
    assert whole.all(reconstructed) == d.copy_to(h, whole)
    assert {p for p, c in values.items() if c[0] < HALF} == offered
    return Matrix(names, values), factors


def check_full_pair(state, table, p):
    d = DIAGRAM()
    h = d.negate(state.dd.copy_to(state.allowed, d))
    assert count_pair(d, h, state.live, d.count(h, state.live), *p) == table.value(*p)


def partition(names, linked):
    out = []
    for name in names:
        for group in out:
            if linked(name, group[0]):
                group.append(name)
                break
        else:
            out.append([name])
    return tuple(tuple(g) for g in out)


@dataclass
class Layout:
    """The complete weighted graph modulo transpositions of its names."""

    matrix: Matrix
    groups: tuple
    site: dict
    graph: nx.Graph

    @classmethod
    def make(cls, matrix):
        groups = partition(matrix.names, matrix.twins)
        graph = nx.Graph()
        for i, group in enumerate(groups):
            inner = matrix.value(group[0], group[1]) if len(group) > 1 else None
            graph.add_node(i, label=(len(group), inner))
        for i, j in combinations(range(len(groups)), 2):
            graph.add_edge(i, j, label=matrix.value(groups[i][0], groups[j][0]))
        site = {n: i for i, g in enumerate(groups) for n in g}
        return cls(matrix, groups, site, graph)

    def marked(self, paid):
        return Counter(self.site[n] for n in paid)

    def maps(self, other, paid=None, image=None):
        first, second = self.graph, other.graph
        if paid is not None:
            first, second = first.copy(), second.copy()
            nx.set_node_attributes(first, dict(self.marked(paid)), "paid_names")
            nx.set_node_attributes(second, dict(other.marked(image)), "paid_names")
        return nx.algorithms.isomorphism.GraphMatcher(
            first, second, node_match=lambda a, b: a == b,
            edge_match=lambda a, b: a == b).isomorphisms_iter()


def lift(layout_a, layout_b, mapping, mark_a, mark_b):
    """One lift of an exact marked quotient map, extending one survivor map."""
    old = {}
    for i, group in enumerate(layout_a.groups):
        target = layout_b.groups[mapping[i]]
        for paid in (False, True):
            a = [n for n in group if (n in mark_a) == paid]
            b = [n for n in target if (n in mark_b) == paid]
            assert len(a) == len(b)
            old.update(zip(a, b))
    return old


def discrepancy(a, b, correspondence):
    assert set(correspondence) == set(a.names) and set(correspondence.values()) == set(b.names)
    for i, j in a.values:
        x, y = correspondence[i], correspondence[j]
        first, second = a.value(i, j), b.value(x, y)
        if first != second:
            return {"named_pair_before_transport": (i, j), "named_pair_after_transport": (x, y),
                    "measurements_first": first, "measurements_second": second}
    return None


def paid_orbits(matrix):
    # d=0 means the actual missing relation is preserved by a transposition.
    # It witnesses equivariant transport of a literal physical birth.
    physical_twins = partition(matrix.names, lambda i, j: matrix.value(i, j)[0] == ZERO)
    for i, a in enumerate(physical_twins):
        for b in physical_twins[i:]:
            members = tuple(sorted(pair(x, y) for x, y in (combinations(a, 2) if a == b else product(a, b))))
            if members and matrix.value(*members[0])[0] < HALF:
                yield members


def write(state, p, n):
    proposal = POLICY.trial(p, n)
    new, receipt = state.attempt(proposal)
    assert new is not None and receipt["whole_K1_K2_K3"] == [True, True, True], receipt
    return new, proposal, receipt


def family(state, active, paid_births, pilot):
    matrix, factors = measurements(state)
    layout = Layout.make(matrix)
    block_names = [g for _, _, g in factors]
    orbits = tuple(paid_orbits(matrix))
    assert sum(map(len, orbits)) == sum(c[0] < HALF for c in matrix.values.values())
    updates = []
    for members in orbits[:1] if pilot else orbits:
        paid = members[0]
        new, proposal, receipt = write(state, paid, paid_births)
        post, _ = measurements(new)
        fresh = proposal.output
        assert all(post.twins(fresh[0], x) for x in fresh[1:])
        counts = layout.marked(paid)
        survivor_multiplicity = prod(factorial(len(g) - counts[i]) for i, g in enumerate(layout.groups))
        full_multiplicity = survivor_multiplicity * prod(map(factorial, counts.values()))
        unstable = []
        groups_to_check = []
        num_generators = 0
        for group in layout.groups:
            survivor = [n for n in group if n not in paid]
            if len(survivor) > 1:
                groups_to_check.append(survivor)
                num_generators += len(survivor) - 1
                unstable.extend((survivor[0], n) for n in survivor[1:] if not post.twins(survivor[0], n))
        if not updates:
            RAW(new)
            check_full_pair(state, matrix, paid)
            check_full_pair(new, post, fresh[:2])
        item = {"paid_pair": paid, "physically_transported_pair_count": len(members), "pair_orbit": members,
                "paid_in_active_group": set(paid) <= active, "trial": receipt,
                "marked_measurement_classes": dict(counts), "survivor_generator_count": num_generators,
                "survivor_generator_stars": groups_to_check, "unstable_survivor_generators": unstable,
                "new_names_interchangeable": True, "survivor_lifts_per_quotient_map": survivor_multiplicity,
                "input_lifts_per_quotient_map": full_multiplicity}
        updates.append((paid, post, fresh, item))
    return layout, updates, {"all_available_names": len(state.live), "whole_component_sizes": sorted(map(len, block_names)),
                             "all_legal_paid_pairs": sum(map(len, orbits)), "input_classes": layout.groups,
                             "raw_projection_checked_for_the_first_update": bool(updates),
                             "active_paid_pairs": sum(len(g) for g in orbits if set(g[0]) <= active),
                             "trial_orbits": [item for _, _, _, item in updates]}


def compare(families):
    counts = Counter()
    differences = []
    receipts = []
    for name, (layout, updates, _) in families.items():
        for paid, post, _, item in updates:
            for i, j in item["unstable_survivor_generators"]:
                mapping = dict(zip(post.names, post.names)) | {i: j, j: i}
                witness = discrepancy(post, post, mapping)
                assert witness
                differences.append({"source": name, "target": name, "paid_pair": paid,
                                    "unstable_mark_preserving_transposition": (i, j), "witness": witness})
    for (name_a, (a, updates_a, _)), (name_b, (b, updates_b, _)) in product(families.items(), repeat=2):
        entry = Counter()
        checked_maps = []
        for mapping in a.maps(b):
            entry["unmarked_quotient_maps"] += 1
            matched = 0
            for paid_a, post_a, fresh_a, item_a in updates_a:
                mark = Counter({mapping[i]: n for i, n in a.marked(paid_a).items()})
                for paid_b, post_b, fresh_b, item_b in updates_b:
                    if b.marked(paid_b) != mark:
                        continue
                    matched += 1
                    images = item_a["physically_transported_pair_count"] * item_b["physically_transported_pair_count"]
                    entry["representative_marked_quotient_maps"] += 1
                    entry["named_marked_quotient_maps"] += images
                    entry["surviving_permutations"] += images * item_a["survivor_lifts_per_quotient_map"]
                    entry["full_input_permutations"] += images * item_a["input_lifts_per_quotient_map"]
                    full = lift(a, b, mapping, paid_a, paid_b)
                    post_map = {i: j for i, j in full.items() if i not in paid_a} | dict(zip(fresh_a, fresh_b))
                    witness = discrepancy(post_a, post_b, post_map)
                    if witness:
                        assert discrepancy(a.matrix, b.matrix, full) is None
                        differences.append({"source": name_a, "target": name_b, "paid_pair": paid_a,
                                            "image_paid_pair": paid_b, "input_map": full, "witness": witness})
            checked_maps.append({"map": mapping, "representative_mark_matches": matched})
        counts.update(entry)
        receipts.append({"source": name_a, "target": name_b, "totals": dict(entry), "quotient_maps": checked_maps})
    return {"all_correspondences": dict(counts), "comparisons": receipts, "differences": differences}


def opening():
    state = POLICY.seed()
    births = []
    for n in range(6):
        _, choices, _, _, fallback = POLICY.read(state.dd, state.allowed, {i: i for i in state.live})
        assert choices and not fallback
        state, proposal, receipt = write(state, min(choices), n)
        births.append(receipt)
    recognized = READER.read(state.dd, state.allowed, state.live)
    group, = (g for g, good in recognized["six_name_product_tests"] if good)
    first, proposal, receipt = write(state, group[:2], 6)
    births.append(receipt)
    RAW(first)
    return first, group, (group[2:], proposal.output), births


def first_controls(pilot):
    first, released, (four, six), opening_receipts = opening()
    routes = {"inside_four": four[:2], "inside_six": six[:2], "between_four_and_six": (four[0], six[0])}
    first_matrix, _ = measurements(first)
    assert all(first_matrix.value(i, j)[0] == ZERO for g in (four, six) for i, j in combinations(g, 2))
    assert all(first_matrix.value(i, j)[0] < HALF for i, j in combinations(four + six, 2))
    second_pairs = {"inside_four": 6, "inside_six": 15, "between_four_and_six": 24}
    if pilot:
        routes = {"inside_four": routes["inside_four"]}
    families = {}
    applied = {}
    for name, p in routes.items():
        state, paid, written = write(first, p, 7)
        active = (set(four + six) - set(p)) | set(paid.output)
        assert len(active) == 14
        families[name] = family(state, active, 8, pilot)
        applied[name] = {"second_birth": written, "active_names_at_next_cut": sorted(active),
                         "equivalent_second_pairs": second_pairs[name]}
    return {"opening_and_first_internal_birth": opening_receipts, "released_six": released,
            "second_births": applied, "next_birth_checks": {name: item[2] for name, item in families.items()},
            "complete_marked_comparison": compare(families)}


def follow_three(state, pairs):
    trials = [POLICY.trial(p, 42 + i) for i, p in enumerate(pairs)]
    d = DIAGRAM()
    predicted = POLICY.joint(d, d.negate(state.dd.copy_to(state.allowed, d)), pairs)
    outcomes = []
    for order in permutations(range(3)):
        current = state
        receipts = []
        for i in order:
            current, result = current.attempt(trials[i])
            receipts.append(result)
            assert result["whole_K1_K2_K3"][1:] == [True, True]
            if current is None:
                assert result["status"] == "refused"
                break
        assert [r["status"] for r in receipts] == ["written", "written", "written" if predicted else "refused"]
        outcomes.append({"order": order, "trials": receipts})
    return {"named_proposals": pairs, "joint_from_full_missing_list": predicted, "physical_orderings": outcomes}


def wide_control():
    history = json.loads((BASE / "exchange/roles.json").read_text())
    state = POLICY.seed()
    for n, p in enumerate(history["pairs"]):
        state, _, _ = write(state, tuple(p), n)
    assert n == 40 and len(state.live) == 172
    odd, even = [tuple(row["names"]) for row in history["groups"][:2]]
    a, b = odd[:2], even[:2]
    initial, _ = measurements(state)
    assert initial.value(*a) == (ZERO, HALF)
    assert initial.value(*b) == (ZERO, Fraction(8, 15))
    for marked in (a, b):
        check_full_pair(state, initial, marked)

    first_only = Layout.make(initial.d_only())
    quotient_map = next(first_only.maps(first_only, a, b))
    correspondence = lift(first_only, first_only, quotient_map, a, b)
    assert discrepancy(first_only.matrix, first_only.matrix, correspondence) is None
    assert initial.value(*a)[1] != initial.value(*b)[1]
    assert {correspondence[n] for n in odd} == set(even)

    left, first_a, receipt_a = write(state, a, 41)
    right, first_b, receipt_b = write(state, b, 41)
    after_a, _ = measurements(left)
    after_b, _ = measurements(right)
    for post, proposal in ((after_a, first_a), (after_b, first_b)):
        assert all(post.twins(proposal.output[0], n) for n in proposal.output[1:])
    survivor = {n: correspondence[n] for n in initial.names if n not in a}
    full = survivor | dict(zip(first_a.output, first_b.output))
    exact_post = discrepancy(after_a, after_b, full)
    post_d = discrepancy(after_a.d_only(), after_b.d_only(), full)
    assert exact_post is not None
    after_paid = [pair(i, j) for i, j in zip(odd[2:5], first_a.output[:3])]
    transported = [pair(full[i], full[j]) for i, j in after_paid]
    a_results, b_results = follow_three(left, after_paid), follow_three(right, transported)
    assert a_results["joint_from_full_missing_list"] and not b_results["joint_from_full_missing_list"]
    return {"all_written_before_control": 41, "available_names": len(state.live),
            "first_paid_pair": a, "image_paid_pair": b, "marked_d_only_alignment": correspondence,
            "first_paid_measurement": initial.value(*a), "image_paid_measurement": initial.value(*b),
            "u_gap_on_paid_pair": initial.value(*b)[1] - initial.value(*a)[1],
            "first_update": receipt_a, "image_update": receipt_b,
            "corresponding_post_update_difference": exact_post, "corresponding_post_update_d_difference": post_d,
            "odd_source_followup": a_results, "mixed_even_source_followup": b_results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="check one next birth after the within-four choice")
    parser.add_argument("--short", action="store_true", help="check only the family of three second births")
    args = parser.parse_args()
    result = {"short_control": first_controls(args.pilot)}
    if not args.pilot and not args.short:
        result["wide_control"] = wide_control()
    print(json.dumps(result, default=str, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
