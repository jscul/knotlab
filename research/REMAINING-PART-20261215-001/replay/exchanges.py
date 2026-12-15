"""Verify the complete named present and the unseen past of the exchanges."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
import json
from math import comb, prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "FRESH-RETURNS-20261215-001/replay"))
from past import E_PREFIX, PREPARE, physical, rows_for
from replay import Diagram, Replay, Row, SEED, factor, literal_play, pair_weight

sys.setrecursionlimit(5000)
OFFSET = len(E_PREFIX)


def ledger(bits):
    """Keep local issue labels identical at every rank in all choices."""
    count = len(bits)
    length = 2 * count + 3
    payments = list(PREPARE[:4])
    names = {}
    sources = {}
    exchanges = []

    def pay(a, b, role=None):
        first_new = 7 + 6 * len(payments)
        payments.append((a, b))
        if role:
            names[role] = len(payments)
        return tuple(range(first_new, first_new + 6))

    pool = [tuple(range(19, 25)), tuple(range(25, 31))]
    h = []
    while len(pool) < length + 4:
        a, b, *pool = pool
        pool.extend(pay(a[q], b[q]) for q in range(3))
        h.extend((a, b))
    ordinary_prefix, ordinary_groups = tuple(payments), tuple(pool)
    s = pool[:length + 1]
    helper, p, q = pool[length + 1:]
    for group in s:
        helper = pay(group[2], helper[0])
    for i in (0, 1, length - 1, length):
        helper = pay(s[i][0], helper[0])
    helper = pay(s[0][1], helper[0])

    def retire(new):
        for i in (0, 2, 4):
            pay(new[i], new[i + 1])

    for i, bit in enumerate(bits, 1):
        first = 2 * i
        role = f"h{i}"
        selected, other = first + bit, first + 1 - bit
        receipt = pay(h[i - 1][3], s[selected][0], role)
        sources[role] = (h[i - 1], s[selected][0])
        helper = pay(s[other][0], helper[0], f"l{i}")
        exchanges.append((role, f"g{selected + 1}", f"g{other + 1}"))
        retire(receipt)
    for i in range(length):
        role = f"g{i + 1}"
        receipt = pay(s[i][3], s[i + 1][1], role)
        sources[role] = (s[i], s[i + 1][1])
        retire(receipt)
    observation = len(payments)
    last = f"g{length + 1}"
    pay(s[-1][3], helper[0], last)
    sources[last] = (s[-1], helper[0])
    return {
        "bits": bits, "pairs": tuple(payments), "births": names, "sources": sources, "exchanges": exchanges,
        "watch_outside": p[1], "rival": (p[0], q[0]), "observation": observation,
        "terminal": f"g{length}", "future": last, "future_three": s[-1][3:],
        "ordinary_prefix": ordinary_prefix, "ordinary_groups": ordinary_groups,
    }


def freeze(diagram, truth):
    nodes = [None, None]
    cached = {0: 0, 1: 1}

    def encode(i):
        if i not in cached:
            name, low, high = diagram.nodes[i]
            node = (name, encode(low), encode(high))
            cached[i] = len(nodes)
            nodes.append(node)
        return cached[i]

    root = encode(truth[0])
    return root, tuple(nodes), truth[1]


def thaw(frozen):
    root, nodes, live = frozen
    d = Diagram()
    d.nodes = list(nodes)
    d.unique = {row: i for i, row in enumerate(nodes) if i > 1}
    return d, (root, live)


def in_one(state, a, b):
    p = state.part_of(a)
    return p is not None and p is state.part_of(b)


def lost_rosters(before, after, row):
    survivors = before.part_of(row.x).names.difference((row.x, row.y))
    parts = {after.part_of(n).names for n in survivors}
    return tuple(p & survivors for p in parts)


def watch(ledger, role):
    six, _ = ledger["sources"][role]
    return physical((six[4], ledger["watch_outside"]))


def actual(case, expected=None):
    rows = rows_for(case["pairs"])
    d = Diagram()
    truth = d.primitive(SEED), frozenset(SEED)
    world = Replay.start()
    states, signatures, before_source = [world.state], {}, {}
    prices, seed_prices = [], []
    differing = []
    roles = {birth + OFFSET: name for name, birth in case["births"].items()}
    source_indices = {case["births"][name] + OFFSET for name in case["sources"]}
    for i, row in enumerate(rows, 1):
        name = roles.get(i)
        if i in source_indices:
            before_source[i] = freeze(d, truth)
            assert d.meet(truth[0], watch(case, name))
        part = world.state.part_of(row.x)
        total = len(truth[1])
        if i > OFFSET:
            family = 6 + 4 * (i - OFFSET - 1)
            prices.append((len(part), family, pair_weight(world.state, (row.x, row.y))))
            assert prices[-1][-1] == Fraction(2, total * (len(part) - 1))
        else:
            seed_prices.append(pair_weight(world.state, (row.x, row.y)))
        old_world = world
        truth = literal_play(d, *truth, (row,))
        world = world.pay(row)
        if i == OFFSET:
            factor(d, truth, physical(range(1, 7)), {2, 4})
        rost = lost_rosters(old_world.state, world.state, row)
        if i in source_indices:
            six, _ = case["sources"][name]
            pair = frozenset(physical(six[4:]))
            assert len(rost) == 2 and pair in rost
            factor(d, truth, pair, {1})
            assert not d.meet(truth[0], watch(case, name))
        elif i > OFFSET:
            assert len(rost) <= 1, (name, i, rost)
        states.append(world.state)
        signature = freeze(d, truth)
        if expected is not None:
            if signature != expected[i]:
                assert name is not None and name.startswith("h"), (name, i)
                differing.append(i - OFFSET)
        else:
            signatures[i] = signature
        if len(d.nodes) > 30000:
            d, truth = thaw(signature)
    return {
        "rows": rows, "states": states, "before_source": before_source, "signatures": signatures,
        "prices": prices, "seed_prices": seed_prices, "differing_from_zero_order_local_births": differing,
    }


def predecessors(case):
    """All possible earlier losses by the clean-fourth necessity."""
    actual_losses = {case["births"][role]: role for role in case["sources"]}
    parents = {}
    for role, (six, _) in case["sources"].items():
        cut = case["births"][role]
        hits = [(j, set(pair) & set(six)) for j, pair in enumerate(case["pairs"][:cut], 1) if set(pair) & set(six)]
        assert len(hits) == 4 and all(len(inputs) == 1 for _, inputs in hits)
        assert hits[-1] == (cut, {six[3]})
        parents[role] = tuple(actual_losses[j] for j, _ in hits[:-1] if j in actual_losses)
    return parents


def fixed_test(case, history, source, target, pair, saved):
    i, j = (case["births"][role] + OFFSET for role in (source, target))
    rows = history["rows"]
    d, truth = thaw(history["before_source"][i])
    changed = Row(*physical(pair), rows[i - 1].fresh, rows[i - 1].fresh_mask)
    own = watch(case, source)
    later = watch(case, target)
    state = history["states"][i - 1].copy()
    for birth, row in enumerate((changed, *rows[i:j]), i):
        assert in_one(state, row.x, row.y)
        if birth == j:
            assert set(rows[i - 1].fresh).isdisjoint(truth[1])
            assert d.meet(truth[0], later) and in_one(state, *later)
        row.pay(state)
        truth = literal_play(d, *truth, (row,))
        if birth == i:
            assert d.meet(truth[0], own) and in_one(state, *own)
        if birth == j:
            assert d.meet(truth[0], later) == saved == in_one(state, *later)
        if len(d.nodes) > 30000:
            d, truth = thaw(freeze(d, truth))
    return {"source": source, "target": target, "rival": pair, "own_watch_saved": True, "target_watch_saved": saved}


def omit(case, history, source, target):
    i, j = (case["births"][role] + OFFSET for role in (source, target))
    d, truth = thaw(history["before_source"][i])
    for b, row in enumerate(history["rows"][i:j], i + 1):
        absent = set((row.x, row.y)).difference(truth[1])
        if absent:
            return {"source": source, "target": target, "first_missing_local_birth": b - OFFSET,
                    "missing_physical_names": sorted(absent)}
        truth = literal_play(d, *truth, (row,))
    raise AssertionError("The omitted issue was not used")


def rooted_shape(parents, target):
    return "(" + "".join(sorted(rooted_shape(parents, p) for p in parents[target])) + ")"


def shape_stats(parents, root):
    seen, pending = set(), [root]
    while pending:
        node = pending.pop()
        if node not in seen:
            seen.add(node)
            pending.extend(parents[node])
    counts = Counter(len(parents[n]) for n in seen)
    edges = sum(len(parents[n]) for n in seen)
    assert edges == len(seen) - 1
    return {"ancestors": len(seen) - 1, "links": edges, "direct_parents": len(parents[root]),
            "parent_count_multiset_including_target": sorted(counts.items()), "unnamed_shape": rooted_shape(parents, root)}


def probabilities(case, history):
    family_factors = [Fraction(2, n * (s - 1)) for s, n, _ in history["prices"]]
    obs = case["observation"]
    before = history["states"][obs + OFFSET]
    f = history["rows"][obs + OFFSET]
    s = len(before.part_of(f.x))
    assert all(in_one(before, f.x, other) for other in physical(case["future_three"][1:]))
    n = sum(map(len, before.parts))
    assert obs == len(history["prices"]) - 1
    return {
        "named_family_probability_through_observation": prod(family_factors[:obs]),
        "named_full_system_probability_given_seed_preparation": prod(p for _, _, p in history["prices"][:obs]),
        "named_entire_seed_probability_through_observation": prod(history["seed_prices"]) * prod(p for _, _, p in history["prices"][:obs]),
        "family_price_each_local_payment": family_factors,
        "whole_system_price_each_local_payment": [p for _, _, p in history["prices"]],
        "designated_future_pair": (f.x, f.y), "future_paying_part_size": s, "whole_system_names_at_observation": n,
        "next_global_draw_designated_fourth": Fraction(2, n * (s - 1)),
        "next_global_draw_any_external_single_of_final_three": Fraction(6 * (s - 3), n * (s - 1)),
    }


def all_next(case, history, limit=None):
    """One-switch control on the whole actual menu and every saving rival."""
    i = case["births"][case["terminal"]] + OFFSET
    j = case["observation"] + OFFSET
    before = history["states"][j]
    rows = history["rows"]
    f = rows[j]
    u, w = watch(case, case["future"])
    t = set(physical(case["future_three"]))
    p, q = physical(case["rival"])
    pool = {}
    for pair in ((p, q), (p + 2, q), (p, q + 1)):
        previous = history["states"][i - 1].copy()
        e = rows[i - 1]
        Row(*pair, e.fresh, e.fresh_mask).pay(previous)
        assert in_one(previous, *watch(case, case["terminal"]))
        for row in rows[i:j]:
            assert in_one(previous, row.x, row.y)
            row.pay(previous)
        pool[pair] = previous
    total = sum(map(len, before.parts))
    main = before.part_of(u)
    s = len(main)
    counts = Counter()
    qualified_price = Fraction()
    for part in before.parts:
        for a, b in combinations(sorted(part.names), 2):
            if limit is not None and counts["local_or_global_pairs"] == limit:
                return counts
            counts["local_or_global_pairs"] += 1
            both_survive = u not in (a, b) and w not in (a, b)
            eventual_fourth = len(t.intersection((a, b))) == 1
            if eventual_fourth:
                counts["all_external_singles_of_T"] += 1
            if not both_survive:
                continue
            post = before.copy()
            Row(a, b, f.fresh, f.fresh_mask).pay(post)
            lost = not in_one(post, u, w)
            assert lost == eventual_fourth
            if not lost:
                continue
            counts["fixed_watch_losses"] += 1
            qualified_price += Fraction(2, total * (len(part) - 1))
            pair = (p + 2, q) if p in (a, b) else ((p, q + 1) if q in (a, b) else (p, q))
            copy = pool[pair].copy()
            assert in_one(copy, a, b) and in_one(copy, u, w)
            Row(a, b, f.fresh, f.fresh_mask).pay(copy)
            assert in_one(copy, u, w)
            counts["fixed_watch_saved_with_source_watch"] += 1
            if pair != (p, q):
                counts["changed_reserved_slot"] += 1
            if set((a, b)).intersection(range(f.y, f.y + 6)):
                counts["final_helper_subset"] += 1
    assert counts["local_or_global_pairs"] == sum(comb(len(p), 2) for p in before.parts)
    assert counts["all_external_singles_of_T"] == 3 * (s - 3)
    assert counts["fixed_watch_losses"] == counts["fixed_watch_saved_with_source_watch"] == 2 * (s - 4)
    assert qualified_price == Fraction(4 * (s - 4), total * (s - 1))
    assert counts["final_helper_subset"] == 12
    return {"counts": counts, "fixed_watch_loss_and_saved_price": qualified_price,
            "final_helper_subset_price": Fraction(24, total * (s - 1))}


def rival_audit(case, history, limit=None):
    """Labelled independent check on both ends of the first exchange."""
    source, selected, other = case["exchanges"][0]
    birth = case["births"][source] + OFFSET
    rows, states = history["rows"], history["states"]
    own = watch(case, source)
    e = rows[birth - 1]
    old = states[birth - 1]
    payers = set((e.x, e.y))
    targets = {}
    for role in (selected, other):
        n = case["births"][role] + OFFSET
        row = rows[n - 1]
        detached = frozenset(physical(case["sources"][role][0][4:]))
        remaining = states[n - 1].part_of(row.x).names.difference((row.x, row.y))
        all_watches = tuple(product(detached, remaining - detached))
        needed = {q for p in rows[birth:n] for q in (p.x, p.y)}
        targets[n] = (role, watch(case, role), all_watches, needed)
    counts = {v[0]: Counter() for v in targets.values()}
    for idx, pair in enumerate(combinations(sorted(old.part_of(e.x).names), 2)):
        if limit is not None and idx == limit:
            break
        if set(pair) == payers:
            continue
        wanted = {}
        for n, (name, fixed, all_watches, needed) in targets.items():
            if needed.intersection(pair):
                counts[name]["missing_required_input"] += 1
            else:
                wanted[n] = (name, fixed, all_watches)
        if not wanted:
            continue
        state = old.copy()
        Row(*pair, e.fresh, e.fresh_mask).pay(state)
        own_saved = in_one(state, *own)
        for n in range(birth + 1, max(wanted) + 1):
            r = rows[n - 1]
            if not in_one(state, r.x, r.y):
                for t in wanted:
                    if t >= n:
                        counts[wanted[t][0]]["refused_before_or_at_target"] += 1
                break
            if n in wanted:
                name, fixed, watches = wanted[n]
                early = tuple((a, b) for a, b in watches if in_one(state, a, b))
                fixed_early = in_one(state, *fixed)
            r.pay(state)
            if n in wanted:
                counter = counts[name]
                counter["complete"] += 1
                if any(in_one(state, a, b) for a, b in early):
                    counter["some_target_watch_saved"] += 1
                    if own_saved:
                        counter["fixed_source_and_some_target_saved"] += 1
                if fixed_early and in_one(state, *fixed):
                    counter["fixed_target_watch_saved"] += 1
                    if own_saved:
                        counter["both_fixed_watches_saved"] += 1
    if limit is None:
        population = comb(len(old.part_of(e.x)), 2) - 1
        for counter in counts.values():
            assert sum(counter[k] for k in ("complete", "missing_required_input", "refused_before_or_at_target")) == population
        assert counts[selected]["both_fixed_watches_saved"] > 0
        assert counts[other]["some_target_watch_saved"] == 0
    return counts


def one_length(k, pilot=False, audit=True):
    panels = []
    baseline = prices = None
    patterns = (tuple(0 for _ in range(k)),) if pilot else product((0, 1), repeat=k)
    for bits in patterns:
        case = ledger(bits)
        history = actual(case, baseline)
        exact = probabilities(case, history)
        if baseline is None:
            baseline = history["signatures"]
            prices = exact
        else:
            assert exact == prices
        parents = predecessors(case)
        terminal = shape_stats(parents, case["terminal"])
        future = shape_stats(parents, case["future"])
        assert terminal["ancestors"] == terminal["links"] == 3 * k + 2
        assert terminal["direct_parents"] == 1
        assert future["ancestors"] == future["links"] == 3 * k + 3
        assert future["direct_parents"] == 1
        fixed = [fixed_test(case, history, src, dst, case["rival"], True)
                 for dst, roots in parents.items() for src in roots]
        for src, selected, other in case["exchanges"]:
            assert src in parents[selected] and src not in parents[other]
            fixed.append(fixed_test(case, history, src, other, case["rival"], False))
            same_input = (case["rival"][0], case["sources"][src][1])
            fixed.append(fixed_test(case, history, src, selected, same_input, False))
        final_negative = (case["rival"][0], case["sources"][case["terminal"]][1])
        fixed.append(fixed_test(case, history, case["terminal"], case["future"], final_negative, False))
        omissions = [omit(case, history, source, selected) for source, selected, _ in case["exchanges"]]
        omissions.append(omit(case, history, case["terminal"], case["future"]))
        panels.append({
            "bits": bits, "local_pairs_and_issue_order": case["pairs"], "named_payment_births": case["births"],
            "named_loss_births": {role: case["births"][role] for role in case["sources"]},
            "parents": parents, "terminal": terminal, "future": future,
            "literal_cuts_differing_from_zero_history": history["differing_from_zero_order_local_births"],
            "fixed_checks": fixed, "literal_omissions": omissions,
            "labelled_first_exchange_all_rivals": rival_audit(case, history, 100 if pilot else None) if audit and k == 1 else None,
        })
    if not pilot:
        for cut in ("terminal", "future"):
            assert len({case[cut]["unnamed_shape"] for case in panels}) == len(panels)
            assert all({j: v for j, v in case[cut].items() if j != "unnamed_shape"} ==
                       {j: v for j, v in panels[0][cut].items() if j != "unnamed_shape"} for case in panels)
    return {"observation_local_birth": case["observation"], "same_prices_for_all_histories": prices,
            "complete_named_present_equal": True, "panels": panels}


def five_node_ledger(assigned_parents):
    stock = ledger((0,))
    payments = list(stock["ordinary_prefix"])
    s = stock["ordinary_groups"][:5]
    t, helper, p, q = stock["ordinary_groups"][5:]
    names = {}
    sources = {}
    slots = {}
    held = [0] * 5
    for child, parent in enumerate(assigned_parents):
        held[parent - 1] += 1
        assert parent - 1 > child and held[parent - 1] <= 3
        slots[child] = s[parent - 1][held[parent - 1] - 1]

    def pay(a, b, role=None):
        first = 7 + 6 * len(payments)
        payments.append((a, b))
        if role:
            names[role] = len(payments)
        return tuple(range(first, first + 6))

    for group, occupied in zip(s, held, strict=True):
        for name in group[occupied:3]:
            helper = pay(name, helper[0])
    for name in (t[0], t[2]):
        helper = pay(name, helper[0])
    for i, group in enumerate(s):
        role = f"g{i + 1}"
        received = slots[i] if i < len(slots) else t[1]
        y = pay(group[3], received, role)
        sources[role] = (group, received)
        for index in (0, 2, 4):
            pay(y[index], y[index + 1])
    obs = len(payments)
    pay(t[3], helper[0], "g6")
    sources["g6"] = (t, helper[0])
    assert obs == 58 and names["g5"] == 55
    return {
        "pairs": tuple(payments), "births": names, "sources": sources, "rival": (p[0], q[0]),
        "watch_outside": p[1], "terminal": "g5", "future": "g6", "observation": obs, "future_three": t[3:],
    }


def general_tree_panel(pilot=False):
    result = []
    baseline = prices = shape = None
    assignments = ((2, 4, 4, 5),) if pilot else ((2, 4, 4, 5), (3, 3, 4, 5))
    for assignment in assignments:
        case = five_node_ledger(assignment)
        history = actual(case)
        exact = probabilities(case, history)
        if baseline is None:
            baseline = history["signatures"]
            prices = exact
        else:
            assert exact == prices
            for cut in range(54 + OFFSET, 60 + OFFSET):
                assert history["signatures"][cut] == baseline[cut]
        parents = predecessors(case)
        for child, parent in enumerate(assignment, 1):
            assert f"g{child}" in parents[f"g{parent}"]
        terminal = shape_stats(parents, "g5")
        assert terminal["ancestors"] == terminal["links"] == 4 and terminal["direct_parents"] == 1
        if shape is not None:
            assert shape["unnamed_shape"] != terminal["unnamed_shape"]
            assert shape["parent_count_multiset_including_target"] == terminal["parent_count_multiset_including_target"]
        shape = terminal
        fixed = [fixed_test(case, history, src, dst, case["rival"], True)
                 for dst, roots in parents.items() for src in roots]
        fixed.append(fixed_test(case, history, "g1", "g4", case["rival"], False))
        pre_root = history["states"][54 + OFFSET]
        paying = history["rows"][54 + OFFSET].x
        result.append({
            "parent_array": assignment, "local_pairs": case["pairs"], "root_ancestor_counts_and_shape": terminal,
            "parents": parents, "fixed_checks": fixed, "root_and_further_local_births": (55, 59),
            "family_and_part_size_before_root": (222, len(pre_root.part_of(paying))),
        })
    return {"match_by_identity_from_local_cut": 54, "common_exact_prices": prices, "histories": result}


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--through", type=int, choices=(1, 2, 3), default=3)
    p.add_argument("--audit-future-only", action="store_true")
    p.add_argument("--general-tree-control", action="store_true")
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    if args.general_tree_control:
        result = general_tree_panel(args.pilot)
    elif args.audit_future_only:
        case = ledger((0,))
        result = all_next(case, actual(case), 100 if args.pilot else None)
    else:
        bound = 1 if args.pilot else args.through
        result = {k: one_length(k, args.pilot) for k in range(1, bound + 1)}
    text = json.dumps(result, indent=2, default=str) + "\n"
    if args.output:
        args.output.write_text(text)
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
