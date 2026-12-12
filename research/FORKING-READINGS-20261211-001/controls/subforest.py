"""Literal projections and fixed-list interventions on retained physical knots."""

from itertools import combinations, product
import json
from subprocess import run
import sys

from pysat.solvers import Solver

from literal import E8, WEIGHTS, bound, loose, proof_clauses, read, signed
from monitor import Monitor, actual_uniform, controlled_tape
from orders import graph, predicted_orientation, seed_component, signature, topological_count


def rows(roster, ids):
    return tuple(roster[i] for i in sorted(ids))


def connected(ids, adj):
    active = {min(ids)}
    todo = list(active)
    while todo:
        current = todo.pop()
        following = (adj[current] & ids) - active
        active.update(following)
        todo.extend(following)
    return active == ids


def scout(retained, roster, pilot):
    graph_names = {i: set(roster[i]) for i in retained}
    adj = {i: {j for j in retained - {i} if graph_names[i] & graph_names[j]} for i in retained}
    assert sum(len(n) for n in adj.values()) == 2 * (len(retained) - 1)
    assert all(len(graph_names[i] & graph_names[j]) == 1 for i in adj for j in adj[i])
    assert connected(retained, adj)
    all_sets = [frozenset(group) for n in range(1, len(retained) + 1)
                for group in combinations(sorted(retained), n) if connected(set(group), adj)]
    if pilot:
        all_sets = all_sets[:2] + all_sets[-1:]
    profiles = []
    mentioned = []
    unused_id = max(n for knot in roster for n in knot) + 1
    for ids in all_sets:
        part = rows(roster, ids)
        names = loose(part)
        used = {n for row in part for n in row}
        dd = E8()
        local = read(dd, part, names)
        assert local == read(dd, roster, names) and bound(dd, local, names)
        assert len(names) == 6 * len(ids) + 2
        hole = dd.example(dd.negate(local), names)
        all_pins = signed(names, hole)
        with Solver(name="cadical153", bootstrap_with=proof_clauses(roster)) as solver:
            assert not solver.solve(assumptions=all_pins)
            for offset in range(len(all_pins)):
                assert solver.solve(assumptions=[*all_pins[:offset], -all_pins[offset], *all_pins[offset + 1:]])
        for i in ids:
            assert read(E8(), roster[:i] + roster[i + 1:], names) == 1
        shared = used - set(names)
        for n in shared:
            later = max(i for i in ids if n in roster[i])
            mutation = tuple(unused_id if x == n else x for x in roster[later])
            split = (*roster[:later], mutation, *roster[later + 1:])
            assert read(E8(), split, names) == 1
        profiles.append({"selected": sorted(ids), "measured_names": names,
                         "allowed_words": dd.count(local, names), "one_missing_word": hole,
                         "omission_controls": len(ids), "split_controls": len(shared)})
        mentioned.append(used)

    independent = []
    for i, j in combinations(range(len(all_sets)), 2):
        if mentioned[i] & mentioned[j]:
            continue
        left, right = rows(roster, all_sets[i]), rows(roster, all_sets[j])
        a, b = loose(left), loose(right)
        dd = E8()
        product = dd.both(read(dd, left, a), read(dd, right, b))
        observed = read(dd, roster, (*a, *b))
        assert product == observed
        independent.append((sorted(all_sets[i]), sorted(all_sets[j])))
    universe = {n for k in roster for n in k}
    assert all(sum(n == x for n in k) in WEIGHTS for x in universe for k in roster)
    return {"chosen_tree": sorted(retained), "tested_connected_subsets": profiles,
            "separated_pairs_with_exact_product": independent, "single_name_flips_at_zero": len(universe)}


def production(roster, event, horizon):
    born = event["born"]
    a, b = event["used"]
    main, added = rows(roster, event["before"]), rows(roster, event["side"])
    names_main, names_added = loose(main), loose(added)
    assert a in names_main or b in names_main
    assert not (set(n for k in main for n in k) & set(n for k in added for n in k))
    dd = E8()
    old = read(dd, roster[:born], (*names_main, *names_added))
    left, right = read(dd, main, names_main), read(dd, added, names_added)
    assert bound(dd, left, names_main) and bound(dd, right, names_added) and old == dd.both(left, right)
    after = dd.hide(dd.hide(dd.both(old, dd.physical_knot(roster[born])), a), b)
    shown = tuple(sorted((set(names_main) | set(names_added) | set(roster[born][2:])) - {a, b}))
    assert shown == loose(rows(roster, event["selected"]))
    assert after == read(dd, roster[:born + 1], shown) == read(dd, horizon, shown) and bound(dd, after, shown)
    return {"birth_knot": born + 1, "old_widths": [len(names_main), len(names_added)], "new_width": len(shown),
            "new_allowed_words": dd.count(after, shown)}


def canonical_join_slice(roster, event):
    origin = tuple(roster[i] for i in event["selected"])
    all_names = loose(origin)
    dd = E8()
    hole = dd.example(dd.negate(read(dd, roster, all_names)), all_names)
    left = loose(rows(roster, event["before"]))
    right = loose(rows(roster, event["side"]))
    displayed = (next(n for n in left if n in all_names), next(n for n in right if n in all_names), roster[event["born"]][2])
    labels = [f"v{x}" for x in displayed]
    fixed = {n: int(bit) for n, bit in zip(all_names, hole) if n not in displayed}
    good, bad = set(), []
    with Solver(name="cadical153", bootstrap_with=proof_clauses(roster)) as solver:
        for word in product((0, 1), repeat=3):
            if solver.solve(assumptions=[*signed(fixed, fixed.values()), *signed(displayed, word)]):
                good.add("".join(map(str, word)))
            else:
                bad.append(" ".join(("~" if bit else "") + name for name, bit in zip(labels, word)))
    command = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", "; ".join(bad),
               "--loops", *labels[:2], "--contact", labels[2], "--json"]
    report = json.loads(run(command, text=True, capture_output=True, check=True).stdout)
    assert set(report["allowed"]) == good
    assert all(report[key] for key in ("binding", "loss_on_erasure", "coexistence"))
    return {"shown": displayed, "fixed": fixed, "allowed": sorted(good), "K1_K2_K3": [True, True, True]}


def reordering_sample(roster):
    matrix = graph(roster)
    options = {}
    n = len(matrix)
    parents = seed_component(matrix)
    for seed in range(n):
        made = [seed]
        waiting = set(range(n)) - {seed}
        while waiting:
            following = next((v for v in sorted(waiting) if sum(matrix[v][p] for p in made) == 2), None)
            if following is None:
                break
            made.append(following)
            waiting.remove(following)
        if not waiting:
            options[seed] = made
    assert set(options) == set(parents)
    # Each witness order is checked as a sequence of literal projections, not only as a graph.
    options_count = {}
    checked = set()
    for seed, ordering in options.items():
        assert signature(matrix, ordering) == predicted_orientation(matrix, parents, seed)
        options_count[seed] = topological_count(n, signature(matrix, ordering))
        for length in range(1, n + 1):
            considered = frozenset(ordering[:length])
            if considered in checked:
                continue
            checked.add(considered)
            chosen = rows(roster, considered)
            dd = E8()
            remaining = loose(chosen)
            assert bound(dd, read(dd, chosen, remaining), remaining)
    return {"possible_seeds": options, "total_orders_per_seed": options_count, "literal_prefix_sets": len(checked)}


def check_queue(pilot):
    roster, launch, fork = controlled_tape()
    control = Monitor(roster[:launch], supplied=1)
    for row in roster[launch:]:
        control.read_birth(row)
    events = [e for e in control.events if "born" in e]
    assert [e["event"] for e in events] == ["head_first_child", "advance_nonhead", "head_second_child"]
    assert [e["knots_seen"] for e in events] == list(range(launch + 1, fork + 1))
    assert any(e.get("reason") == "two waiting inputs" for e in control.events)
    selected = set(events[-1]["selected"])
    control.labels.verify(roster)
    expected_chosen = {1, 9, 10, 11, 12, 13, 14}
    assert selected == expected_chosen
    fork_parts = [({events[0]["born"]} | set(events[0]["side"])), ({events[2]["born"]} | set(events[2]["side"]))]
    assert not (fork_parts[0] & fork_parts[1]) and all(1 not in p for p in fork_parts)
    leaf_names = [set(n for i in s for n in roster[i]) for s in fork_parts]
    assert leaf_names[0].isdisjoint(leaf_names[1])
    chosen_to_audit = set(events[0]["selected"]) if pilot else selected
    checked = events[:1] if pilot else events
    forks = {"roster": roster, "monitored_events": control.events,
             "physical_join_checks": [production(roster, e, roster) for e in checked],
             "physical_subforests": scout(chosen_to_audit, roster, pilot),
             "knotlab_on_conditional_join": canonical_join_slice(roster, events[0]),
             "sibling_new_contributions": [sorted(s) for s in fork_parts], "shared_earlier_maker": 1}

    uniform, refused, snapshots = actual_uniform(8 if pilot else 22, save=(17,))
    reader = Monitor()
    for i, row in enumerate(uniform[1:], 1):
        reader.read_birth(row)
        if i in (3, 7, 11, 16):
            reader.labels.verify(uniform[:i + 1], snapshots.get(i + 1))
    recorded = [e for e in reader.events if "born" in e]
    first_production = production(uniform, recorded[0], uniform) if recorded and not pilot else None
    return {"finite_supplied_queue_control": forks,
            "uniform_tape": {"seed": 418, "roster": uniform, "rejected_proposals": refused,
                             "monitored_events": reader.events, "first_accepted_use_physical_check": first_production},
            "seed_reordering_at_the_larger_control": None if pilot else reordering_sample(roster)}
