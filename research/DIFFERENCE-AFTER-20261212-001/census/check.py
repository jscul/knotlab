"""Exact boundary-preserving interruption census on the matched physical histories."""

import argparse
from collections import Counter, defaultdict
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, permutations, product
import json
from pathlib import Path

import networkx as nx


SOURCE = Path(__file__).resolve().parents[2] / "CHOOSING-PARTNERS-20261212-001" / "replay" / "check.py"
spec = spec_from_file_location("physical_replay_helpers", SOURCE)
replay = module_from_spec(spec)
spec.loader.exec_module(replay)
archive = replay.WRITER  # MEETINGS-AND-RETURNS replay and the raw physical tape.


def pair(a, b):
    return tuple(sorted((a, b)))


def step(arms, proposed, label):
    children = [replay.advance(t, proposed, label) for t in arms]
    assert children[0] == children[1] and arms[0].live == arms[1].live
    return children[0]


class Internal:
    def __init__(self, rows):
        self.rows = tuple(tuple(sorted(row)) for row in rows)
        assert len(self.rows[0]) == 6 and all(len(row) == 8 for row in self.rows[1:])
        incidences = defaultdict(list)
        for i, row in enumerate(self.rows):
            for name in row:
                incidences[name].append(i)
        self.pools = defaultdict(list)
        self.owner = {}
        for name, makers in sorted(incidences.items()):
            assert len(makers) in (1, 2)
            self.pools[tuple(makers)].append(name)
            if len(makers) == 1:
                self.owner[name] = makers[0]
        self.graph = nx.Graph()
        self.graph.add_nodes_from((i, {"boundary": i == 0, "available": len(self.pools[i,])})
                                  for i in range(len(self.rows)))
        self.graph.add_edges_from((i, j, {"multiplicity": len(names)})
                                  for (i, j), names in self.shared_pools())
        self.fingerprint = tuple(sorted((len(row), self.graph.nodes[i]["available"],
                                         tuple(sorted(self.graph[i][j]["multiplicity"] for j in self.graph[i])))
                                        for i, row in enumerate(self.rows)))

    def shared_pools(self):
        return [(owners, names) for owners, names in self.pools.items() if len(owners) == 2]

    def all_input_pairs(self):
        return set(combinations(sorted(self.owner), 2))

    def automorphisms(self):
        result = permutations_of_knots(self, self)
        raw = {tuple(m[i] for i in range(len(self.rows))) for m in result}
        check = set()
        for future in permutations(range(1, len(self.rows))):
            perm = (0, *future)
            if any(self.graph.nodes[i] != self.graph.nodes[perm[i]] for i in range(len(perm))):
                continue
            if all(self.graph.get_edge_data(i, j) == self.graph.get_edge_data(perm[i], perm[j])
                   for i, j in combinations(range(len(perm)), 2)):
                check.add(perm)
        assert raw == check
        return result

    def input_orbits(self):
        sym = self.automorphisms()
        remaining = self.all_input_pairs()
        while remaining:
            seed = min(remaining)
            locations = {pair(m[self.owner[seed[0]]], m[self.owner[seed[1]]]) for m in sym}
            orbit = {candidate for candidate in remaining
                     if pair(*(self.owner[n] for n in candidate)) in locations}
            assert seed in orbit
            for target in sorted(orbit):
                name_lift = witness_for_pair(self, sym, seed, target)
                assert {name_lift[n] for n in seed} == set(target)
            remaining -= orbit
            yield seed, orbit, sorted(locations)


def permutations_of_knots(a, b):
    if a.fingerprint != b.fingerprint:
        return []
    check = nx.isomorphism.GraphMatcher(a.graph, b.graph,
                                      node_match=lambda x, y: x == y,
                                      edge_match=lambda x, y: x == y)
    return list(check.isomorphisms_iter())


def lift(a, b, makers, keep=None):
    mapped = dict(keep or {})
    for host, group in a.pools.items():
        wanted = b.pools[tuple(sorted(makers[i] for i in host))]
        assigned = {mapped[n] for n in group if n in mapped}
        assert assigned <= set(wanted)
        mapped.update(zip((n for n in group if n not in mapped),
                          (n for n in wanted if n not in assigned), strict=True))
    assert set(mapped[n] for n in a.rows[0]) == set(b.rows[0])
    assert {frozenset(mapped[n] for n in row) for row in a.rows} == set(map(frozenset, b.rows))
    return mapped


def witness_for_pair(inc, mappings, old, new):
    for mapping in mappings:
        for order in (new, new[::-1]):
            if all(mapping[inc.owner[a]] == inc.owner[b] for a, b in zip(old, order)):
                return lift(inc, inc, mapping, dict(zip(old, order)))
    raise AssertionError((old, new))


def full_mapping(a, b, internal):
    actual = {n for row in a.roster for n in row}
    mapped = {n: internal.get(n, n) for n in actual}
    assert {frozenset(mapped[n] for n in row) for row in a.roster} == set(map(frozenset, b.roster))
    return mapped


def independent_full_read(arms):
    for tape in arms:
        replay.raw_agreement(tape)


def menu(arms, part):
    scopes = set(part.owner)
    assert all(scopes <= t.live for t in arms)
    results = []
    for tape in arms:
        missing = tape.dd.negate(tape.allowed)
        results.append({p for p in part.all_input_pairs() if replay.has_offer(tape.dd, missing, *p)})
    return results


def summary(menus):
    a, b = menus
    return {"two_crosses": len(a), "two_doubles": len(b), "common": len(a & b),
            "only_cross_history": len(a - b), "only_double_history": len(b - a),
            "equal": a == b}


def trial(arms, proposed, menus):
    reports = [replay.trial_verdict(t, proposed) for t in arms]
    assert reports == [[proposed in m, True, True] for m in menus]
    return reports


def fixture():
    seed = archive.initial()
    _, q, _ = archive.first_round(seed)
    assert len(seed[0].roster) == len(seed[1].roster) == 7
    independent_full_read(seed)
    u = tuple(range(seed[0].last + 1, seed[0].last + 7))
    ordinary = [q[:2], pair(q[2], u[0]), pair(q[3], u[1]), q[4:]]
    stages = [(seed, Internal((q,)))]
    for proposed in ordinary:
        old, part = stages[-1]
        next_arms = archive.copy_arms(old)
        fresh = step(next_arms, proposed, "ordinary internal birth")
        stages.append((next_arms, Internal((*part.rows, (*proposed, *fresh)))))
    return stages, ordinary


def common_even_pins(arms, boundary):
    d = archive.Diagram()
    roots = [d.negate(t.dd.copy_to(t.allowed, d)) for t in arms]
    pins = dict(zip(boundary, (1, 1, 0, 0, 0, 0)))
    share = d.all(archive.fixed(d, root, pins) for root in roots)
    outside = sorted(arms[0].live - set(boundary))
    assert share != 0
    return dict(zip(outside, map(int, d.example(share, outside))))


def same_at_pins(arms, pinned):
    dd = archive.Diagram()
    a, b = [archive.fixed(dd, tape.dd.copy_to(tape.allowed, dd), pinned) for tape in arms]
    assert a == b and a not in (0, 1)


def one_odd_outside_witness(stages):
    seed, boundary = stages[0]
    old = seed[1]
    q = boundary.rows[0]
    outside = sorted(old.live - set(q))
    dd = old.dd
    chosen = archive.fixed(dd, dd.negate(old.allowed), dict(zip(q, (1, 0, 0, 0, 0, 0))))
    assert chosen
    held = dict(zip(outside, map(int, dd.example(chosen, outside))))
    final, part = stages[-1]
    w = tuple(n for n in part.rows[3] if n in part.owner)
    v = tuple(n for n in part.rows[4] if n in part.owner)
    a, b = w[0], v[0]
    recent = archive.Diagram()
    crossed, doubled = [archive.fixed(recent, recent.negate(t.dd.copy_to(t.allowed, recent)), held)
                        for t in final]
    assert crossed == 0 and doubled != 0
    for bit in (0, 1):
        low = archive.fixed(recent, doubled, {a: 0, b: bit})
        high = archive.fixed(recent, doubled, {a: 1, b: 1 - bit})
        candidates = recent.both(low, high)
        if candidates:
            break
    else:
        raise AssertionError("no cross witness with the selected outside word")
    unmarked = sorted(final[0].live - set(held) - {a, b})
    chosen = held | dict(zip(unmarked, map(int, recent.example(candidates, unmarked))))
    words = (chosen | {a: 0, b: bit}, chosen | {a: 1, b: 1 - bit})
    possible = []
    for t in final:
        clauses = [[-n if bit else n for n, bit in zip(row, w)]
                   for row in t.roster for w in archive.FORBIDDEN]
        with archive.Solver(name="cadical153", bootstrap_with=clauses) as sat:
            possible.append([sat.solve(assumptions=[n if state[n] else -n for n in sorted(t.live)])
                             for state in words])
    assert possible == [[True, True], [False, False]]
    return {"outside_ones": sorted(n for n in held if held[n]),
            "names_that_flip": (a, b),
            "two_exterior_words_in_name_order": ["".join(str(state[n]) for n in sorted(final[0].live))
                                                 for state in words],
            "exterior_name_order": sorted(final[0].live),
            "physical_SAT_verdicts_in_cross_then_double_order": possible}


def hidden_orders(seed, prior, state, final):
    orders = {}
    for h, row in enumerate(state.rows[1:], 1):
        if len(set(row) & set(state.owner)) != 6:
            continue
        other = tuple(row for i, row in enumerate(state.rows) if i != h)
        older = Internal(other)
        numbering = [i for i in range(len(state.rows)) if i != h]
        for bodies in permutations_of_knots(prior, older):
            prefix = tuple(numbering[bodies[i]] for i in range(1, len(prior.rows)))
            variants = [prefix]
            if len(prefix) == 3:
                variants.append((prefix[0], prefix[2], prefix[1]))
            for possible in variants:
                orders.setdefault((*possible, h), lift(prior, older, bodies))
    assert tuple(range(1, len(state.rows))) in orders
    for arranged, carried in sorted(orders.items()):
        arms = archive.copy_arms(seed)
        named = {q: carried[q] for q in prior.rows[0]}
        inverse = {v: k for k, v in named.items()}
        for i in arranged:
            row = state.rows[i]
            inputs = tuple(sorted(inverse[n] for n in row if n in inverse))
            new = step(arms, inputs, "compatible extra and ordinary order")
            targets = sorted(set(row) - inverse.keys())
            named.update(zip(new, targets, strict=True))
            inverse.update(zip(targets, new, strict=True))
        for a, b in zip(arms, final):
            assert replay.equivalent(a, b, full_mapping(a, b, named))
    return {"order_of_internal_rows_before_and_including_H": sorted(orders),
            "H_candidates": sorted({order[-1] for order in orders})}


def same_enlargement(state, final, reference, expected):
    mappings = permutations_of_knots(state, reference)
    if not mappings:
        return False
    named = lift(state, reference, mappings[0])
    for a, b in zip(final, expected):
        assert replay.equivalent(a, b, full_mapping(a, b, named))
    return True


def census(stages, plan, even, pilot):
    census_rows = []
    for slot, (arms, part) in enumerate(stages[:-1]):
        before = menu(arms, part)
        expected, reference = stages[slot + 1]
        common = before[0] & before[1]
        nominated = set()
        results = []
        shape_groups = []
        count = 0
        for proposed, orbit, holders in part.input_orbits():
            for found in before:
                assert not orbit.intersection(found) or orbit <= found
            verdict = trial(arms, proposed, before)
            imitation = tuple(plan[slot]) in orbit
            if imitation:
                nominated = orbit
            if proposed not in common:
                continue
            count += 1
            if pilot and not imitation:
                continue
            final = archive.copy_arms(arms)
            h = step(final, proposed, "extra internal birth")
            state = Internal((*part.rows, (*proposed, *h)))
            independent_full_read(final)
            same_at_pins(final, even)
            overlap = same_enlargement(state, final, reference, expected)
            assert overlap == imitation
            for group, representative in enumerate(shape_groups):
                if permutations_of_knots(representative, state):
                    shape = group
                    break
            else:
                shape = len(shape_groups)
                shape_groups.append(state)

            ready_old = set(part.owner)
            used_in_suffix = {n for remaining in plan[slot:] for n in remaining if n in ready_old}
            still_pair_choices = {candidate for candidate in orbit if not set(candidate).intersection(plan[slot])}
            no_old_input_taken = {candidate for candidate in still_pair_choices if not set(candidate) & used_in_suffix}
            results.append({
                "extra_pair": proposed, "input_orbit_size": len(orbit), "different_holding_knots_in_orbit": holders,
                "physical_trial_K1_K2_K3_in_cross_then_double_order": verdict,
                "post_internal_menu": summary(menu(final, state)),
                "same_unmarked_roster_as_ordinary_next": overlap,
                "unmarked_enlarged_record_class_zero_based": shape,
                "compatible_orders": hidden_orders(stages[0][0], part, state, final),
                "labeled_interruptions_leaving_the_next_literal_pair_unused": len(still_pair_choices),
                "labeled_interruptions_leaving_all_original_suffix_inputs_unused": len(no_old_input_taken),
                "one_extra_with_all_original_suffix_inputs_unused": min(no_old_input_taken, default=None),
            })
        assert nominated
        if not pilot:
            assert sum(r["input_orbit_size"] for r in results) == len(common)
        census_rows.append({"position_before_ordinary_birth_one_based": slot + 1,
                            "available_names": len(part.owner), "before": summary(before),
                            "ordinary_pair_orbit_size_on_the_boundary_record": len(nominated),
                            "common_input_orbits": count, "unmarked_enlargements_checked": len(shape_groups),
                            "equal_post_menu_orbits_checked": sum(r["post_internal_menu"]["equal"] for r in results),
                            "unequal_post_menu_orbits_checked": sum(not r["post_internal_menu"]["equal"] for r in results),
                            "class_details": results})
    assert [row["ordinary_pair_orbit_size_on_the_boundary_record"] for row in census_rows] == [15, 24, 15, 1]
    return census_rows


def across(arms, left, right):
    return [result["cross_group_offers"] for label, result in archive.compare(
        arms, left, right, expected=(None, None)
    ).items() if label in archive.ARM_NAMES]


def literal_suffix(stages, plan, slot, extra, even):
    initial, part = stages[slot]
    arms = archive.copy_arms(initial)
    extra_group = step(arms, extra, "extra before literal schedule")
    mapped = {n: n for row in part.rows for n in row}
    new_groups = {}
    completed = []
    for index, prescribed in enumerate(plan[slot:], slot):
        actual = tuple(sorted(mapped[n] for n in prescribed))
        if not set(actual) <= arms[0].live:
            return {"extra": extra, "written": completed, "stop": "literal_inputs_already_spent",
                    "ordinary_slot": index + 1, "literal_inputs": actual,
                    "spent_inputs": sorted(set(actual) - arms[0].live)}
        verdict = [replay.trial_verdict(t, actual) for t in arms]
        if not all(result == [True, True, True] for result in verdict):
            return {"extra": extra, "written": completed, "stop": "literal_pair_not_common_legal",
                    "ordinary_slot": index + 1, "literal_inputs": actual,
                    "physical_trials_K1_K2_K3": verdict}
        fresh = step(arms, actual, "literal ordinary suffix")
        reference = stages[index + 1][1].rows[-1]
        nominal = tuple(n for n in reference if n not in prescribed)
        mapped.update(zip(nominal, fresh, strict=True))
        new_groups[index] = fresh
        completed.append(actual)

    w_nominal = stages[3][1].rows[-1]
    w = new_groups.get(2) or tuple(mapped[n] for n in w_nominal if n not in plan[2])
    v = new_groups[3]
    whole = set(w) <= arms[0].live
    same_at_pins(arms, even)
    observed = across(arms, w, v) if whole else None
    return {"extra": extra, "extra_group": extra_group, "written": completed,
            "stop": "literal_suffix_completed", "W_wholly_available": whole,
            "both_named_comparison_groups_born_after_H": bool(2 in new_groups),
            "W_V_cross_offers_in_cross_then_double_order": observed,
            "literal_comparison_distinguishes": observed == [0, 36]}


def multiple_doubles(stages, q):
    seed, _ = stages[0]
    arms = archive.copy_arms(seed)
    u = step(arms, q[:2], "ordinary double")
    h = step(arms, q[2:4], "extra double")
    leftovers = q[4:]
    state = Internal((q, (*q[:2], *u), (*q[2:4], *h)))
    answers = menu(arms, state)
    candidate_pairs = [{pair(a, b) for a, b in product(leftovers, side)} for side in (u, h)]
    assert all(candidates <= answers[0] & answers[1] for candidates in candidate_pairs)
    assert (0, 2, 1) in [tuple(a[i] for i in range(3)) for a in state.automorphisms()]
    v = step(arms, leftovers, "third double on original Q")
    crosses = [across(arms, first, second) for first, second in combinations((u, h, v), 2)]
    assert crosses == [[36, 36]] * 3
    groups = u, h, v
    availability = {}
    for label, t in zip(archive.ARM_NAMES, arms):
        dd = t.dd
        missing = dd.negate(t.allowed)
        availability[label] = [w for w in product((0, 1), repeat=3)
                               if dd.all((missing, *(dd.parity(s, k) for s, k in zip(groups, w))))]
    assert availability["two_crosses"] == [(0, 0, 1), (0, 1, 0), (1, 0, 0)]
    assert len(availability["two_doubles"]) == 7
    independent_full_read(arms)
    return {"two_doubles_give_two_equivalent_candidates_for_old_U": True,
            "later_Q_cross_is_common_legal_with_each_of_12_choices_on_both_groups": True,
            "after_three_doubles_cannot_distinguish_by_any_pair_of_the_three_groups": crosses,
            "attainable_parity_triples_of_missing_words": availability}


def ordinary_reports(stages, even, pilot):
    finish, shape = stages[-1]
    pair_of_groups = tuple(tuple(n for n in seq if n in shape.owner) for seq in shape.rows[-2:])
    counts = across(finish, *pair_of_groups)
    assert counts == [0, 36]
    odd = [bool(t.dd.both(t.dd.negate(t.allowed), t.dd.parity(pair_of_groups[-1], 1))) for t in finish]
    assert odd == [False, True]
    # The first member can be T or W once their order is erased.
    possible_reports = sorted({pair(m[3], m[4]) for m in shape.automorphisms()})
    assert possible_reports == [(2, 4), (3, 4)]
    for first, second in possible_reports:
        groups = [tuple(n for n in shape.rows[i] if n in shape.owner) for i in (first, second)]
        assert across(finish, *groups) == counts
    imitations = {}
    for extra in range(1, 5):
        imitations[extra] = {"literal_last_pair_strictly_after_H": 3 > extra,
                             "whole_comparison_class_strictly_after_H": all(min(r) > extra for r in possible_reports),
                             "can_follow_ordinary_next_shapes": True}

    reports = [{"last_birth_count_since_D": 4, "groups": pair_of_groups,
                "cross_offers": counts, "odd_parity_on_last_six_in_missing_word": odd}]
    if pilot:
        return {"first_physical_report_alternatives": possible_reports, "imitations": imitations,
                "scheduled_reports": reports}
    arms = archive.copy_arms(finish)
    q = pair_of_groups[-1]
    for block in range(2, 4):
        u = step(arms, q[:2], "next scheduled double")
        step(arms, (q[2], u[0]), "next scheduled first cross")
        w = step(arms, (q[3], u[1]), "next scheduled second cross")
        v = step(arms, q[4:], "next scheduled terminal double")
        report = across(arms, w, v)
        assert report == [0, 36]
        odd = []
        for t in arms:
            dd = t.dd
            odd.append(bool(dd.both(dd.negate(t.allowed), dd.parity(v, 1))))
        assert odd == [False, True]
        same_at_pins(arms, even)
        reports.append({"last_birth_count_since_D": 4 * block, "groups": (w, v),
                        "cross_offers": report, "odd_parity_on_last_six_in_missing_word": odd,
                        "previous_report_last_group_used": q[:2]})
        q = v
    independent_full_read(arms)
    return {"first_physical_report_alternatives": possible_reports,
            "imitations": imitations, "scheduled_reports": reports}


def suffix_examples(stages, plan, table, even):
    witnessed = []
    for slot, row in enumerate(table):
        for item in row["class_details"]:
            proposed = item["one_extra_with_all_original_suffix_inputs_unused"]
            if proposed:
                witnessed.append(literal_suffix(stages, plan, slot, proposed, even))
    q = stages[0][1].rows[0]
    t = tuple(n for n in stages[3][1].rows[2] if n not in plan[1])
    w = tuple(n for n in stages[3][1].rows[-1] if n not in plan[2])
    next_survives = literal_suffix(stages, plan, 1, q[3:5], even)
    assert len(next_survives["written"]) > 0 and next_survives["stop"] == "literal_inputs_already_spent"
    wrong_shape = literal_suffix(stages, plan, 3, w[:2], even)
    assert wrong_shape["stop"] == "literal_suffix_completed" and not wrong_shape["W_wholly_available"]
    same_shape = literal_suffix(stages, plan, 3, t[:2], even)
    assert same_shape["stop"] == "literal_suffix_completed" and same_shape["W_wholly_available"]
    assert same_shape["literal_comparison_distinguishes"]
    pre, internal = stages[3]
    edited = []
    for interruption in (t[:2], w[:2]):
        arms = archive.copy_arms(pre)
        added = step(arms, interruption, "matched extra on one cross output")
        edited.append((arms, Internal((*internal.rows, (*interruption, *added)))))
    assert same_enlargement(edited[0][1], edited[0][0], edited[1][1], edited[1][0])
    return {"one_full_literal_suffix_per_input_orbit_where_possible": witnessed,
            "next_pair_is_legal_but_a_later_input_is_spent": next_survives,
            "same_unmarked_interruption_on_T_and_W": {
                "extra_on_T": same_shape, "extra_on_W": wrong_shape,
                "exact_same_internal_shape_and_full_projected_readings_after_transport": True,
            }}


def main(pilot):
    stages, plan = fixture()
    seed, root = stages[0]
    even = common_even_pins(seed, root.rows[0])
    for arms, _ in stages:
        same_at_pins(arms, even)
    result = {
        "ordinary_inputs_in_order": plan,
        "Q_boundary_names": root.rows[0],
        "common_even_outside_word": {"name_order": sorted(even),
                                     "word": "".join(str(even[n]) for n in sorted(even))},
        "ordinary_prefixes_and_interruptions": census(stages, plan, even, pilot),
        "ordinary_report_schedule": ordinary_reports(stages, even, pilot),
    }
    if not pilot:
        result["literal_suffix_and_lost_roles"] = suffix_examples(
            stages, plan, result["ordinary_prefixes_and_interruptions"], even
        )
        result["multiple_doubles_on_Q_control"] = multiple_doubles(stages, root.rows[0])
        result["witness_with_one_fixed_odd_outside_word"] = one_odd_outside_witness(stages)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(main(args.pilot), sort_keys=True, separators=(",", ":")))
