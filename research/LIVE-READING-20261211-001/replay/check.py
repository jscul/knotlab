"""Replay recurring six-name choices with exact physical projections."""

import argparse
import json
import random
import sys
from itertools import product
from pathlib import Path
from subprocess import run
from time import monotonic

import networkx as nx
from pysat.solvers import Solver

from diagram import Diagram, occurrences, physical_read


class Replay:
    def __init__(self):
        self.logic = Diagram()
        self.last = 6
        self.knots = [tuple(range(1, 7))]
        self.available = set(self.knots[0])
        self.allowed = self.logic.physical_knot(self.knots[0])
        self.diagram_rebases = 0
        self.prefix_check()

    def prefix_check(self):
        counts = occurrences(self.knots)
        assert self.available == {name for name, degree in counts.items() if degree == 1}
        assert set(counts.values()) <= {1, 2}
        assert len(self.available) == 2 * len(self.knots) + 4
        assert self.allowed not in (0, 1)
        wrong_parity = self.logic.parity(self.available, len(self.knots) % 2)
        assert self.logic.both(self.logic.negate(self.allowed), wrong_parity) == 0

    def missing_corners(self, first, second):
        assert first != second and {first, second} <= self.available
        missing = self.logic.negate(self.allowed)

        def corner(x, y):
            return self.logic.fix(self.logic.fix(missing, first, x), second, y)

        return self.logic.both(corner(0, 0), corner(1, 1)), self.logic.both(corner(0, 1), corner(1, 0))

    def trial(self, first, second):
        fresh = tuple(range(self.last + 1, self.last + 5))
        knot = (first, second, *fresh)
        bound = self.logic.both(self.allowed, self.logic.physical_knot(knot))
        projected = self.logic.hide(self.logic.hide(bound, first), second)
        observed = (self.available - {first, second}) | set(fresh)
        return knot, observed, projected

    def birth(self, first, second):
        assert any(self.missing_corners(first, second)), (first, second)
        knot, self.available, self.allowed = self.trial(first, second)
        self.last += 4
        self.knots.append(knot)
        self.prefix_check()
        if len(self.logic.nodes) >= 80000:
            diagram = Diagram()
            self.allowed = self.logic.copy_to(self.allowed, diagram)
            self.logic = diagram
            self.diagram_rebases += 1
        return knot[2:]

    def prolong(self, head, steps):
        previous = []
        for _ in range(steps):
            previous.append(head)
            head = self.birth(*head[2:])
        return (*previous, head)

    def read_unordered(self, roster=None, observed=None):
        if roster is None:
            roster = self.knots
        if observed is None:
            observed = {name for name, count in occurrences(roster).items() if count == 1}
        scratch = Diagram()
        root = physical_read(scratch, {frozenset(knot) for knot in roster}, observed)
        return scratch.copy_to(root, self.logic)

    def group(self, names, kind):
        weights = {"pair": (1,), "odd": (1, 3), "center": (2,)}
        return self.logic.weight(names, weights[kind])

    def independent_groups(self, pairs, centers):
        return self.logic.all([*(self.group(p, "pair") for p in pairs),
                               *(self.group(g, "center") for g in centers)])

    def mixed(self, first, second):
        return self.logic.either(
            self.logic.both(self.group(first, "center"), self.group(second, "odd")),
            self.logic.both(self.group(first, "odd"), self.group(second, "center")))

    def mixed_long(self, c, final, residues):
        all_odd = 1
        one_even = 0
        for residue in residues:
            odd = self.group(residue, "pair")
            one_even = self.logic.either(self.logic.both(one_even, odd),
                                         self.logic.both(all_odd, self.logic.negate(odd)))
            all_odd = self.logic.both(all_odd, odd)
        both_center = self.logic.both(self.group(c, "center"), self.group(final, "center"))
        return self.logic.either(self.logic.both(all_odd, self.mixed(c, final)),
                                 self.logic.both(one_even, both_center))

    def cross_once(self, first, second, output):
        one_a, two_a = (self.logic.weight(first, (n,)) for n in (1, 2))
        one_b, two_b = (self.logic.weight(second, (n,)) for n in (1, 2))
        equal = self.logic.either(self.logic.both(one_a, one_b), self.logic.both(two_a, two_b))
        different = self.logic.either(self.logic.both(one_a, two_b), self.logic.both(two_a, one_b))
        return self.logic.either(self.logic.both(equal, self.group(output, "center")),
                                 self.logic.both(different, self.group(output, "odd")))

    def check_missing(self, predicted):
        actual = self.logic.negate(self.allowed)
        assert actual == predicted
        return self.logic.count(actual, self.available)


def all_words(names):
    return product((0, 1), repeat=len(names))


def sat_missing(knots, shown):
    clauses = [tuple(-name if bit else name for name, bit in zip(knot, word))
               for knot in knots for word in all_words(knot) if sum(word) in (2, 4)]
    with Solver(name="cadical153", bootstrap_with=clauses) as solver:
        return {word for word in all_words(shown) if not solver.solve(
            assumptions=[name if bit else -name for name, bit in zip(shown, word)])}


def knotlab(missing, shown):
    labels = [f"v{n}" for n in shown]
    table = "; ".join(" ".join(f"{'~' if bit else ''}{name}" for name, bit in zip(labels, word))
                      for word in sorted(missing))
    response = run([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", table,
                    "--loops", *labels[:-1], "--contact", labels[-1], "--json"],
                   text=True, capture_output=True, check=True)
    result = json.loads(response.stdout)
    assert set(result["allowed"]) == {"".join(map(str, word)) for word in all_words(shown) if word not in missing}
    return [result[key] for key in ("binding", "loss_on_erasure", "coexistence")]


def direct_k(diagram, root, names):
    scratch = Diagram()
    root = diagram.copy_to(root, scratch)
    return [root != 1, all(scratch.hide(root, name) == 1 for name in names), root != 0]


def literal_sample(writer, missing_count, canonical=False, full_deletions=False):
    shown = sorted(writer.available)
    assert writer.read_unordered() == writer.allowed
    missing = sat_missing(writer.knots, shown)
    exact = {word for word in all_words(shown) if not writer.logic.evaluate(writer.allowed, dict(zip(shown, word)))}
    assert missing == exact and len(missing) == missing_count
    verdict = direct_k(writer.logic, writer.allowed, shown)
    assert verdict == [True, True, True]
    result = {"physical_knots": len(writer.knots), "width": len(shown), "missing": len(missing),
              "direct_K1_K2_K3": verdict}
    if canonical:
        assert knotlab(missing, shown) == verdict
        result["knotlab_K1_K2_K3"] = verdict
    if full_deletions:
        for k in range(len(writer.knots)):
            assert sat_missing(writer.knots[:k] + writer.knots[k + 1:], shown) == set()
        result["literal_single_deletions_free"] = len(writer.knots)
    return result


def initial(writer):
    rows = [literal_sample(writer, 30, canonical=True, full_deletions=True)]
    a = writer.knots[0][:4]
    b = writer.birth(*writer.knots[0][-2:])
    assert writer.check_missing(writer.mixed(a, b)) == 96
    rows.append(literal_sample(writer, 96, canonical=True, full_deletions=True))
    c = writer.birth(a[0], b[0])
    assert writer.check_missing(writer.cross_once(a[1:], b[1:], c)) == 252
    rows.append(literal_sample(writer, 252, full_deletions=True))
    d = writer.birth(a[1], b[1])
    pairs = (a[2:], b[2:])
    source = writer.independent_groups(pairs, ())
    assert writer.check_missing(writer.logic.both(source, writer.mixed(c, d))) == 384
    rows.append(literal_sample(writer, 384, full_deletions=True))

    declined = (a[2], b[2])
    assert writer.missing_corners(*declined) == (0, 0)
    knot, observed, trial = writer.trial(*declined)
    names = sorted(observed)
    absent = sat_missing(writer.knots + [knot], names)
    assert not absent and trial == 1
    verdict = knotlab(absent, names)
    assert verdict == [False, True, True]
    assert any(writer.missing_corners(*a[2:]))
    return (c, d, pairs[0], pairs, ()), {"births": rows, "refused_pair": declined,
                                        "positive_pair": a[2:], "refused_trial_width": len(names),
                                        "refused_trial_knotlab": verdict}


def co_knotted(roster):
    graph = nx.Graph()
    for knot in roster:
        for a in knot:
            graph.add_edges_from((a, b) for b in knot if a < b)
    return graph


def incidence_view(roster, graph, roots, radius):
    observed = set().union(*(nx.single_source_shortest_path_length(graph, at, cutoff=radius) for at in roots))
    degrees = occurrences(roster)
    view = nx.Graph()
    for i, knot in enumerate(roster):
        if not observed.intersection(knot):
            continue
        view.add_node(("knot", i), color=("physical knot",))
        for n in knot:
            role = roots.index(n) if n in roots else -1
            view.add_node(("name", n), color=("name", n in observed, role, degrees[n]))
            view.add_edge(("knot", i), ("name", n))
    return view


def radius_control(roster, permitted, refused, radius, depth, correspondence):
    old = co_knotted(roster)
    separation = nx.shortest_path_length(old, *permitted)
    assert separation == nx.shortest_path_length(old, *refused) == depth + 3
    positive = incidence_view(roster, old, permitted, radius)
    negative = incidence_view(roster, old, refused, radius)
    tip_view = nx.node_connected_component(positive, ("name", permitted[1]))
    assert ("name", permitted[0]) not in tip_view
    mapping = {node: ("name", correspondence[node[1]]) if node in tip_view else node
               for node in positive if node[0] == "name"}
    knot_by_members = {frozenset(negative[node]): node for node in negative if node[0] == "knot"}
    for node in positive:
        if node[0] == "knot":
            mapping[node] = knot_by_members[frozenset(mapping[member] for member in positive[node])]
    assert len(mapping) == len(negative) and set(mapping.values()) == set(negative)
    assert all(positive.nodes[node]["color"] == negative.nodes[mapped]["color"] for node, mapped in mapping.items())
    assert {frozenset((mapping[a], mapping[b])) for a, b in positive.edges} == set(map(frozenset, negative.edges))
    return {"radius": radius, "equal_steps": separation, "vertices": len(positive),
            "physical_knots_in_view": sum(node[0] == "knot" for node in positive), "rooted_isomorphic": True,
            "tip_view_name_mapping": sorted((node[1], mapping[node][1]) for node in tip_view if node[0] == "name")}


def physical_omissions(writer, all_knots):
    roster = writer.knots
    before = writer.read_unordered()
    assert before == writer.allowed
    cut = list(range(len(roster))) if all_knots else sorted({0, len(roster) // 2, len(roster) - 1})
    for k in cut:
        assert physical_read(Diagram(), roster[:k] + roster[k + 1:], writer.available) == 1, (k, len(roster))
    return {"physical_knots": len(roster), "omitted_one_at_a_time": [k + 1 for k in cut],
            "all_words_restored_in_every_cut": True}


def long_trial(writer, p, won):
    corners = writer.missing_corners(*p)
    assert bool(any(corners)) == won
    row, shown, root = writer.trial(*p)
    assert writer.read_unordered(writer.knots + [row], shown) == root
    direct = direct_k(writer.logic, root, shown)
    assert direct == [won, True, True]
    old_rest = writer.available - set(p)
    witnesses = [writer.logic.example(e, old_rest) for e in corners]
    missing = writer.logic.negate(root)
    return {"pair": p, "projected_K1_K2_K3": direct, "width": len(shown),
            "missing_count": writer.logic.count(missing, shown), "paired_missing_word_witnesses": witnesses,
            "witnesses_in_order": sorted(old_rest), "next_missing_word_example": writer.logic.example(missing, shown)}


def spend_older(writer, c, d, reserved, pairs, centers):
    keep = set(c + d + reserved)
    old = writer.available - keep
    before = len(writer.knots)
    new = [writer.birth(*p) for p in pairs if p != reserved]
    for group in centers:
        new.append(writer.birth(*group[:2]))
        new.append(writer.birth(*group[2:]))
    assert writer.available.isdisjoint(old)
    assert writer.available == keep | set().union(*map(set, new))
    future = writer.independent_groups((reserved,), new)
    writer.check_missing(writer.logic.both(future, writer.mixed(c, d)))
    return (c, d, reserved, (reserved,), tuple(new)), {"births": len(writer.knots) - before,
            "older_names_used": len(old), "reserved_names": sorted(keep), "new_center_groups": len(new)}


def recurrent_round(writer, state, radius, cut_all):
    c, d, reserved, older_pairs, older_centers = state
    available_before = set(writer.available)
    new_x = writer.birth(*reserved)
    rest = tuple(p for p in older_pairs if p != reserved)
    x_base = writer.independent_groups(rest, older_centers + (new_x,))
    x_missing = writer.check_missing(writer.logic.both(x_base, writer.mixed(c, d)))
    base_count = (2 ** len(rest)) * (6 ** (len(older_centers) + 1))
    assert x_missing == base_count * 96
    if len(writer.knots) == 5:
        assert len(sat_missing(writer.knots, sorted(writer.available))) == x_missing == 1152
    chain_depth = 2 * radius + 4
    d_chain = writer.prolong(d, chain_depth)
    x_chain = writer.prolong(new_x, chain_depth)
    tip_d, tip_x = d_chain[-1], x_chain[-1]
    d_residues = tuple(group[:2] for group in d_chain[:-1])
    x_residues = tuple(group[:2] for group in x_chain[:-1])
    independent = writer.independent_groups(rest + x_residues, older_centers + (tip_x,))
    holes = writer.check_missing(writer.logic.both(independent, writer.mixed_long(c, tip_d, d_residues)))
    long_count = base_count * 2 ** (2 * chain_depth)
    assert holes == long_count * (96 + 36 * chain_depth)

    earlier_shown = set(writer.available)
    checkpoint = Diagram()
    earlier_read = writer.logic.copy_to(writer.allowed, checkpoint)
    yes, no = (c[0], tip_d[0]), (c[0], tip_x[0])
    correspondence = {i: j for d_group, x_group in zip(d_chain, x_chain) for i, j in zip(d_group, x_group)}
    local = radius_control(writer.knots, yes, no, radius, chain_depth, correspondence)
    compare = {"knots": len(writer.knots), "width": len(writer.available), "missing": holes,
               "view": local, "accepted": long_trial(writer, yes, True), "refused": long_trial(writer, no, False),
               "cuts": physical_omissions(writer, cut_all), "old_core": (c, d), "x_from_residue": new_x,
               "missing_after_x_birth": x_missing, "d_tip": tip_d, "x_tip": tip_x, "chain_depth": chain_depth}

    next_c = writer.birth(*yes)
    stable = writer.independent_groups(rest + x_residues + d_residues, older_centers + (tip_x,))
    count_once = writer.check_missing(writer.logic.both(stable, writer.cross_once(c[1:], tip_d[1:], next_c)))
    assert count_once == compare["accepted"]["missing_count"] == long_count * 252
    follow = (c[1], tip_d[1])
    next_d = writer.birth(*follow)
    extras = rest + x_residues + d_residues + (c[2:], tip_d[2:])
    centers = older_centers + (tip_x,)
    count_twice = writer.check_missing(writer.logic.both(writer.independent_groups(extras, centers),
                                                        writer.mixed(next_c, next_d)))
    assert count_twice == long_count * 384
    assert writer.read_unordered(observed=earlier_shown) == checkpoint.copy_to(earlier_read, writer.logic)
    assert writer.read_unordered() == writer.allowed

    # Split each input of the last knot in place, with all other physical names intact.
    split = []
    for index in (0, 1):
        last = list(writer.knots[-1])
        replaced = last[index]
        last[index] = writer.last + 1
        assert writer.read_unordered(writer.knots[:-1] + [last], writer.available) == 1
        split.append(replaced)
    inherited = {"second_accepted_pair": follow, "new_core": (next_c, next_d),
                 "after_one_cross_missing": count_once, "after_two_crosses_missing": count_twice,
                 "old_reading_preserved": True, "split_input_each_restored_all_words": split,
                 "cuts": physical_omissions(writer, cut_all)}
    state, spending = spend_older(writer, next_c, next_d, c[2:], extras, centers)
    assert (available_before - set(state[2])).isdisjoint(writer.available)
    return state, {"comparison": compare, "inheritance": inherited, "spending": spending}


def common_source(roster):
    names = set(occurrences(roster))
    assert all(sum(n == change for n in knot) not in (2, 4) for change in names for knot in roster)
    return {"base": "all zero", "names_checked": len(names), "largest_finite_change": 1}


def rename_control(writer):
    """Compare the whole early relation after names and knot order are permuted."""
    rng = random.Random(11214)
    pool = list(range(101, 101 + writer.last))
    rng.shuffle(pool)
    renaming = {n: new for n, new in enumerate(pool, 1)}
    shuffled = [rng.sample([renaming[n] for n in row], 6) for row in writer.knots]
    rng.shuffle(shuffled)
    order = sorted(writer.available)
    changed_order = [renaming[n] for n in order]
    logic = Diagram()
    renamed_root = physical_read(logic, shuffled, changed_order)
    for word in all_words(order):
        assert writer.logic.evaluate(writer.allowed, dict(zip(order, word))) == (
            logic.evaluate(renamed_root, dict(zip(changed_order, word))))
    return {"width": len(order), "seed": 11214, "all_words_match": True}


def execute(radii, all_cuts_at):
    begin = monotonic()
    writer = Replay()
    progression, initial_data = initial(writer)
    initial_data["renamed"] = rename_control(writer)
    results = []
    for n, radius in enumerate(radii):
        round_start = monotonic()
        progression, row = recurrent_round(writer, progression, radius, n < all_cuts_at)
        row["seconds"] = round(monotonic() - round_start, 3)
        results.append(row)
    rss_line = next(row for row in Path("/proc/self/status").read_text().splitlines() if row.startswith("VmHWM:"))
    return {"initial": initial_data, "rounds": results, "final_knots": len(writer.knots),
            "final_available": len(writer.available), "allocated_diagram_nodes": len(writer.logic.nodes),
            "diagram_rebases": writer.diagram_rebases,
            "common_finite_source": common_source(writer.knots), "seconds": round(monotonic() - begin, 3),
            "peak_kib": int(rss_line.split()[1])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--pilot", action="store_true")
    modes.add_argument("--stress", action="store_true")
    args = parser.parse_args()
    radii = (0,) if args.pilot else (1, 3, 6) if args.stress else (1, 3)
    all_cuts = 1 if args.pilot else 2
    print(json.dumps(execute(radii, all_cuts), indent=2))


if __name__ == "__main__":
    main()
