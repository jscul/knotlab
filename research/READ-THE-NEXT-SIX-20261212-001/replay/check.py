"""Read independent mixed-even sixes from the whole missing relation."""

import argparse
import importlib.util
import json
from functools import cache
from itertools import combinations, product
from pathlib import Path
from time import monotonic


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "CHOICE-FROM-CHOICE-20261212-001/replay/check.py"
SPEC = importlib.util.spec_from_file_location("named_choice_replay", SOURCE)
REPLAY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REPLAY)
DIAGRAM = REPLAY.PHYSICAL.Diagram


def meeting_pairs(d, root, names):
    """Read all pairs in one pass over common prefixes and paired suffixes."""
    names = tuple(sorted(names))
    size = len(names)

    def split(node, name):
        var, low, high = d.nodes[node]
        assert var >= name
        return (low, high) if var == name else (node, node)

    @cache
    def common_key(a, b):
        if a == 0 or b == 0 or d.complements.get(a) == b:
            return False
        if a == 1 or b == 1 or a == b:
            return True
        var = min(d.nodes[a][0], d.nodes[b][0])
        al, ah = split(a, var)
        bl, bh = split(b, var)
        return common(al, bl) or common(ah, bh)

    def common(a, b):
        return common_key(min(a, b), max(a, b))

    @cache
    def one_change_key(a, b, index):
        if a == 0 or b == 0 or index == size:
            return 0
        if a == b == 1:
            return (1 << size) - (1 << index)
        name = names[index]
        al, ah = split(a, name)
        bl, bh = split(b, name)
        found = one_change(al, bl, index + 1) | one_change(ah, bh, index + 1)
        if common(al, bh) or common(ah, bl):
            found |= 1 << index
        return found

    def one_change(a, b, index):
        return one_change_key(min(a, b), max(a, b), index)

    offers = set()
    prefix = {root} if root else set()
    for i, name in enumerate(names):
        after = set()
        partners = 0
        for a in prefix:
            low, high = split(a, name)
            after.update((low, high))
            partners |= one_change(low, high, i + 1)
        prefix = after - {0}
        offers.update((name, other) for j, other in enumerate(names) if partners & (1 << j))
    common_key.cache_clear()
    one_change_key.cache_clear()
    return offers


def components(names, offers):
    adj = {n: set() for n in names}
    for i, j in offers:
        adj[i].add(j)
        adj[j].add(i)
    remaining = set(names)
    groups = []
    while remaining:
        group = {remaining.pop()}
        frontier = set(group)
        while frontier:
            frontier = set().union(*(adj[n] for n in frontier)) - group
            group.update(frontier)
            remaining.difference_update(frontier)
        groups.append(tuple(sorted(group)))
    return sorted(groups)


def exchangeable(d, root, i, j):
    """Compare the 01 and 10 cofactors without constructing them."""
    last = max(i, j)

    def fixed_pair(node, i_bit):
        var, low, high = d.nodes[node]
        while var in (i, j):
            bit = i_bit if var == i else 1 - i_bit
            node = high if bit else low
            var, low, high = d.nodes[node]
        return node

    @cache
    def same(a, b):
        a = fixed_pair(a, 0)
        b = fixed_pair(b, 1)
        u, al, ah = d.nodes[a]
        v, bl, bh = d.nodes[b]
        if min(u, v) > last:
            return a == b
        if u < v:
            bl = bh = b
        if v < u:
            al = ah = a
        return same(al, bl) and same(ah, bh)

    result = same(root, root)
    same.cache_clear()
    return result


def exchange_classes(d, root, names):
    # If i and j are each exchangeable with the first name, they are
    # exchangeable with one another by composition of the transpositions.
    remaining = set(names)
    classes = []
    while remaining:
        first = min(remaining)
        group = {n for n in remaining - {first} if exchangeable(d, root, first, n)} | {first}
        classes.append(tuple(sorted(group)))
        remaining.difference_update(group)
    return classes


def mixed_even_factor(d, root, group):
    exterior = root
    for name in group:
        exterior = d.hide(exterior, name)
    product_root = d.both(exterior, d.weight(group, (2, 4)))
    return root == product_root


def read(source, allowed, names):
    """The reader is given only a projected relation and its available names."""
    d = DIAGRAM()
    root = d.negate(source.copy_to(allowed, d))
    assert {d.nodes[k][0] for k in d.reachable(root)} <= set(names)
    offers = meeting_pairs(d, root, names)
    groups = components(names, offers)
    sixes = [(g, mixed_even_factor(d, root, g)) for g in groups if len(g) == 6]
    return {"components": groups, "transposition_classes": exchange_classes(d, root, names),
            "six_name_product_tests": sixes, "offers": offers}


def exchanged_names(names, parts):
    mapping = dict(zip(names, names))
    moved = set()
    for first, second in parts:
        assert len(first) == len(second) and not (set(first) | set(second)) & moved
        assert set(first).isdisjoint(second) and set(first + second) <= set(mapping)
        moved.update(first + second)
        for a, b in zip(first, second):
            mapping[a] = b
            mapping[b] = a
    return mapping


def observe(state, step, intended=()):
    # Only this call performs recognition. Birth roles are private to the audit.
    outcome = read(state.dd, state.allowed, state.live)
    usable = [g for g, ok in outcome["six_name_product_tests"] if ok]
    assert len(outcome["offers"]) == sum(len(g) * (len(g) - 1) // 2 for g in outcome["components"])
    assert all(set(g) <= state.live for g in intended)
    comparisons = []
    for target in intended:
        target = tuple(sorted(target))
        rivals = []
        if target in usable:
            for rival in usable:
                if rival == target:
                    continue
                mapping = exchanged_names(state.live, [(target, rival)])
                assert REPLAY.PHYSICAL.equivalent(state, state, mapping)
                rivals.append(rival)
        comparisons.append({"historical_target": target, "recognized": target in usable,
                            "other_usable_groups": [g for g in usable if g != target],
                            "rivals_reached_by_full_relation_symmetry": rivals})
    outcome["offer_count"] = len(outcome.pop("offers"))
    return {"cut": step, "available_names": len(state.live), "component_sizes": sorted(map(len, outcome["components"])),
            "usable_sixes": usable, "historical_comparisons": comparisons, **outcome}


def attempt(state, role, pair, first_fresh):
    birth = REPLAY.Birth(role, pair, tuple(range(first_fresh, first_fresh + 6)))
    return state.attempt(birth)


def recoding_check(state):
    result = read(state.dd, state.allowed, state.live)
    names = sorted(state.live)
    # Reverse each consecutive five positions and use a new range of labels.
    # This changes the diagram's variable order as well as the names.
    reordered = [n for p in range(0, len(names), 5) for n in reversed(names[p:p + 5])]
    mapping = dict(zip(reordered, range(7000, 7000 + 3 * len(names), 3)))
    d = DIAGRAM()
    root = REPLAY.PHYSICAL.translated(state.dd, state.allowed, mapping, d)
    renamed = read(d, root, set(mapping.values()))

    def recode(group):
        return tuple(sorted(mapping[n] for n in group))

    for key in ("components", "transposition_classes", "offers"):
        assert {recode(g) for g in result[key]} == set(renamed[key])
    assert {(recode(g), ok) for g, ok in result["six_name_product_tests"]} == set(renamed["six_name_product_tests"])
    return {"renaming": mapping, "transported_all_offers_components_transpositions_and_six_tests": True}


def wrong_tests(state, group):
    names = set(state.live)
    d = DIAGRAM()
    physical = state.dd.copy_to(state.allowed, d)
    missing = d.negate(physical)
    local = physical
    for n in sorted(names - set(group), reverse=True):
        local = d.hide(local, n)
    assert local == 1
    assert mixed_even_factor(d, missing, group)
    assert not mixed_even_factor(d, physical, group)

    exterior = missing
    for n in group:
        exterior = d.hide(exterior, n)
    with_constants = d.both(exterior, d.weight(group, (0, 2, 4, 6)))
    true_result = read(d, physical, names)
    false_result = read(d, d.negate(with_constants), names)
    assert true_result["components"] == false_result["components"]
    assert true_result["offers"] == false_result["offers"]
    assert true_result["transposition_classes"] == false_result["transposition_classes"]
    assert (group, True) in true_result["six_name_product_tests"]
    assert (group, False) in false_result["six_name_product_tests"]
    return {"observed_group": group, "allowed_words_on_six_alone": d.count(local, group),
            "product_check_on_allowed_relation": False,
            "synthetic_even_factor_with_constants_same_offers_components_transpositions": True,
            "synthetic_even_factor_with_constants_rejected_by_exact_mixed_even_test": True}


def unordered_swap(state, births, unchosen, fresh_t, fresh_w):
    written = {b.role: b for b in births}

    def birth(role):
        return written[f"first.{role}"]

    a, source = birth("A"), birth(unchosen)
    p, s, t, w = [birth(f"{unchosen}.{k}").output for k in ("P", "S", "T", "W")]
    e = birth("E").output
    parts = [(a.pair, source.pair), (a.output, source.output), (birth("C").output, p),
             (e, s), (fresh_t, t), (fresh_w, w)]
    mapping = exchanged_names({n for row in state.roster for n in row}, parts)
    assert {frozenset(mapping[n] for n in row) for row in state.roster} == set(map(frozenset, state.roster))
    assert REPLAY.PHYSICAL.equivalent(state, state, mapping)
    assert {mapping[n] for n in s} == set(e)
    return {"simultaneously_swapped_groups": parts, "maps_intended_S_onto_unrelated_E": [s, e],
            "same_unordered_physical_roster": True, "preserves_whole_projected_relation": True}


def controls(state, births, target, unchosen):
    single, single_receipt = attempt(state, "extra_cross", (49, 57), 129)
    assert single is not None
    e = next(b.output for b in births if b.role == "first.E")
    single_read = observe(single, "unrelated_cross_49_57", [target])
    assert e in single_read["usable_sixes"] and e in single_read["historical_comparisons"][0][
        "rivals_reached_by_full_relation_symmetry"]
    eligibility = []
    for group in (target, e):
        _, trial = attempt(single, "eligibility_trial_only", group[:2], 135)
        assert trial["whole_K1_K2_K3"] == [True] * 3
        eligibility.append(trial)

    t_state, at_t = attempt(state, "unrelated_T", (57, 58), 129)
    assert t_state is not None
    w_state, at_w = attempt(t_state, "unrelated_W", (49, 59), 135)
    assert w_state is not None
    double_read = observe(t_state, "unrelated_double_57_58", [target])
    double_then_cross_read = observe(w_state, "unrelated_double_then_cross_49_59", [target])
    assert e in double_then_cross_read["usable_sixes"]
    return {"single_cross_trial": single_receipt, "single_cross_reading": single_read,
            "eligible_trial_in_original_and_unrelated_six": eligibility, "double_then_cross_trials": [at_t, at_w],
            "after_unrelated_double": double_read, "after_unrelated_double_then_cross": double_then_cross_read,
            "unordered_physical_symmetry": unordered_swap(w_state, births, unchosen, at_t["fresh_output"], at_w["fresh_output"])}


def branch(first, births, sides, chosen, earlier_crosses):
    unchosen = "D" if chosen == "B" else "B"
    old_target = sides[unchosen].intact_S
    after_x, first_trial = attempt(first, "X", sides[chosen].offer, 123)
    assert after_x is not None
    after_x_read = observe(after_x, "after_X", [old_target])
    preparation, next_sides = REPLAY.prepare(old_target, 129, "second")
    x = REPLAY.Birth("X", sides[chosen].offer, tuple(range(123, 129)))
    y = REPLAY.Birth("Y", next_sides["B"].offer, tuple(range(207, 213)))
    z = REPLAY.Birth("Z", next_sides["D"].offer, tuple(range(213, 219)))
    both_targets = [next_sides["B"].intact_S, next_sides["D"].intact_S]
    immediate, _ = REPLAY.write_all(after_x, preparation)
    withheld, _ = REPLAY.write_all(first, preparation)
    after_moved, moved_receipt = attempt(withheld, "X", sides[chosen].offer, 123)
    assert after_moved is not None
    exact_moved = REPLAY.compare_whole(immediate, after_moved)
    reads = [after_x_read, observe(immediate, "immediate_prepared", both_targets),
             observe(withheld, "withheld_prepared", both_targets)]
    tests = []
    renamed = None
    for choice, other, target in ((y, z, next_sides["D"].intact_S), (z, y, next_sides["B"].intact_S)):
        immediate_next, first_later = immediate.attempt(choice)
        withheld_next, withheld_first = withheld.attempt(choice)
        assert immediate_next is not None and withheld_next is not None
        _, blocked = immediate_next.attempt(other)
        both_later, admitted = withheld_next.attempt(other)
        assert (blocked["status"] == "refused") == earlier_crosses
        assert both_later is not None
        _, postponed_trial = both_later.attempt(x)
        assert postponed_trial["status"] == ("refused" if earlier_crosses else "written")
        reads.extend([observe(immediate_next, f"immediate_after_{choice.role}", [target]),
                      observe(withheld_next, f"withheld_after_{choice.role}", [target]),
                      observe(both_later, f"withheld_after_{choice.role}{other.role}", [sides[chosen].intact_S])])
        tests.append({"immediate": [first_later, blocked], "withheld": [withheld_first, admitted, postponed_trial]})
        if chosen == "B" and choice.role == "Y":
            renamed = recoding_check(immediate_next)
    data = {"first_choice": first_trial, "moved_first_choice": moved_receipt, "matched_cut_equality": exact_moved,
            "readings": reads, "matched_trials": tests, "recoding": renamed}
    if earlier_crosses:
        data["additional_14_name_controls"] = controls(after_x, births, old_target, unchosen)
    if earlier_crosses and chosen == "B":
        data["negative_factor_controls"] = wrong_tests(after_x, old_target)
    return data


def replay():
    start = REPLAY.MATCHED.start()
    births, sides = REPLAY.prepare(start.Q, 45, "first")
    result = {}
    for name, old, crosses in zip(("earlier_crosses", "earlier_doubles"), start.tapes, (True, False)):
        initial = REPLAY.State.initial(old)
        first, _ = REPLAY.write_all(initial, births)
        result[name] = {"beginning": observe(initial, "seven_knot_beginning", [start.Q]),
                        "first_prepared": observe(first, "first_prepared", [s.intact_S for s in sides.values()]),
                        "branches": {chosen: branch(first, births, sides, chosen, crosses) for chosen in ("B", "D")}}
    print(json.dumps(result, sort_keys=True, indent=2))


def pilot():
    start = REPLAY.MATCHED.start()
    first, sides = REPLAY.prepare(start.Q, 45, "first")
    look, _ = REPLAY.write_all(REPLAY.State.initial(start.tapes[0]), first)
    look, _ = look.attempt(REPLAY.Birth("X", sides["B"].offer, tuple(range(123, 129))))
    next_steps, next_sides = REPLAY.prepare(sides["D"].intact_S, 129, "second")
    look, _ = REPLAY.write_all(look, next_steps)
    look, _ = look.attempt(REPLAY.Birth("Y", next_sides["B"].offer, tuple(range(207, 213))))
    begin = monotonic()
    result = read(look.dd, look.allowed, look.live)
    elapsed = monotonic() - begin
    base = DIAGRAM()
    source = base.negate(look.dd.copy_to(look.allowed, base))
    begin = monotonic()
    independently = {p for p in combinations(sorted(look.live), 2) if REPLAY.PHYSICAL.has_offer(base, source, *p)}
    assert independently == result["offers"]
    elapsed_again = monotonic() - begin
    # Check the suffix recursion and transpositions when some variables are skipped.
    small = DIAGRAM()
    letters = tuple(range(1, 7))
    skipped = small.both(small.weight((1, 3, 6), (1,)), small.weight((2, 5), (0, 2)))
    assignments = [dict(zip(letters, bits)) for bits in product((0, 1), repeat=6)]
    for i, j in combinations(letters, 2):
        assert exchangeable(small, skipped, i, j) == all(
            small.evaluate(skipped, w) == small.evaluate(skipped, w | {i: w[j], j: w[i]}) for w in assignments)
    assert meeting_pairs(small, skipped, letters) == {
        (i, j) for i, j in combinations(letters, 2) if any(
            small.evaluate(skipped, w) and small.evaluate(skipped, w | {i: 1 - w[i], j: 1 - w[j]}) for w in assignments)}
    print(json.dumps({"feasibility_only": True, "available_names": len(look.live),
                      "reachable_diagram_nodes": len(look.dd.reachable(look.allowed)),
                      "reader_seconds": elapsed, "independent_pair_seconds": elapsed_again}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    if parser.parse_args().pilot:
        pilot()
    else:
        replay()
