"""Small graph-class census and literal checks on extremal histories."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations, product

from literal import Physical, bound, fresh, loose, read, try_birth
from bookkeeping import Incidences, bits
from words import component_upper


def predicted(r, n):
    q, rem = divmod(n - 1, r - 3)
    return q * (r - 4) + (2 if r == 8 and rem == 4 else 0)


def matrix(roster):
    return tuple(tuple(len(set(a) & set(b)) if i != j else 0 for j, b in enumerate(roster))
                 for i, a in enumerate(roster))


@lru_cache(maxsize=32768)
def graph_key(graph):
    def encode(classes):
        table = {sig: k for k, sig in enumerate(sorted(set(classes)))}
        return tuple(table[sig] for sig in classes)

    colors = encode(tuple((row.count(1), row.count(2)) for row in graph))
    while True:
        new = encode(tuple((colors[i], tuple(sorted((n, colors[j]) for j, n in enumerate(row) if n)))
                           for i, row in enumerate(graph)))
        if new == colors:
            break
        colors = new
    parts = [[] for _ in set(colors)]
    for i, c in enumerate(colors):
        parts[c].append(i)
    slots = tuple(combinations(range(len(graph)), 2))
    return min(tuple(graph[order[a]][order[b]] for a, b in slots)
               for cells in product(*(tuple(permutations(group)) for group in parts))
               for order in (sum(cells, ()),))


def best_cut(roster):
    g = Incidences(roster)
    choices = g.cuts()
    chosen = min(choices, key=lambda x: (-x.bit_count(), x))
    return tuple(bits(chosen)), choices[chosen], len(choices)


def bitsets_crosscheck(roster, verification='candidates'):
    g = Incidences(roster)
    dd = Physical()
    cuts = g.cuts()
    for candidate, side in cuts.items():
        names = tuple(bits(candidate))
        actual = read(dd, roster, names)
        inside = tuple(roster[i] for i in side)
        assert bound(dd, actual, names) and actual == read(dd, inside, names)
    projections = 0
    if verification == 'maximal_free':
        full = dd.all(dd.physical_knot(row) for row in roster)
        for tree in g.trees():
            root = full
            for n in bits(tree):
                root = dd.hide(root, n)
            assert root == 1
            projections += 1
    return {"all_candidate_bonds_checked": len(cuts), "maximal_free_projections_checked": projections}


def snapshot(roster, dd=None):
    dd = Physical() if dd is None else dd
    chosen, included, count = best_cut(roster)
    answer = read(dd, roster, chosen)
    assert bound(dd, answer, chosen)
    return {"maximum_width": len(chosen), "one_widest_list": chosen, "omitted_indices": sorted(set(range(len(roster))) - included),
            "projected_bond_allowed_words": dd.count(answer, chosen),
            "cut_count": count, "once_used_width": len(loose(roster)), "maximum_excess": len(chosen) - len(loose(roster))}


def validate_failure(card):
    before, after = card["earlier_roster"], card["later_roster"]
    dd = Physical()
    a, b = snapshot(before, dd), snapshot(after, dd)
    old = a["one_widest_list"]
    assert read(dd, before, old) == read(dd, after, old)
    whole = dd.all(dd.physical_knot(k) for k in before)
    old_names = {n for k in before for n in k}
    assert read(dd, after, old_names) == whole
    return {**card, "earlier": a, "later": b, "all_earlier_physical_assignments_preserved": True}


def census(r, maximum):
    seed = (tuple(range(1, r + 1)),)
    prior = [(seed, r)]
    stats = [{"size": 1, "legal_graph_classes": 1, "excess_counts": {0: 1},
              "max_connected_component_bound_on_word_width": r}]
    flat_boundary, flat_maximum, strict_drop = None, None, None
    for n in range(2, maximum + 1):
        known = {}
        refused = 0
        transitions = Counter()
        for before, previous_max in prior:
            dd = Physical()
            shown = set(loose(before))
            root = read(dd, before, shown)
            ready = [tuple(n for n in row if n in shown) for row in before]
            for a, b in combinations_with_replacement(range(len(before)), 2):
                if not ready[a] or not ready[b] or (a == b and len(ready[a]) < 2):
                    continue
                use = ready[a][0], ready[b][int(a == b)]
                added = fresh(before, use)
                child = (*before, added)
                key = graph_key(matrix(child))
                if key not in known:
                    actual = try_birth(dd, root, added)
                    names = loose(child)
                    assert actual == read(dd, child, names) and actual != 0
                    if actual == 1:
                        known[key] = None
                        refused += 1
                    else:
                        assert bound(dd, actual, names)
                        result = snapshot(child, dd)
                        known[key] = (child, result["maximum_width"])
                if known[key] is None:
                    continue
                latest = len(shown) + r - 4
                new_max = known[key][1]
                assert new_max >= previous_max
                transitions["tested_legal_maker_pair_choices"] += 1
                for field, condition in [("once_used_ties_previous_maximum", latest == previous_max),
                                         ("once_used_narrower_than_previous_maximum", latest < previous_max),
                                         ("maximum_unchanged", new_max == previous_max)]:
                    if condition:
                        transitions[field] += 1
                card = {"size": n, "earlier_roster": before, "later_roster": child, "new_inputs": use}
                if latest <= previous_max and flat_boundary is None:
                    flat_boundary = validate_failure(card)
                if latest < previous_max and strict_drop is None:
                    strict_drop = validate_failure(card)
                if new_max == previous_max and flat_maximum is None:
                    flat_maximum = validate_failure(card)
        prior = [each for each in known.values() if each is not None]
        distribution = Counter(w - (r + (r - 4) * (n - 1)) for _, w in prior)
        assert max(distribution) == predicted(r, n)
        word_upper = max(component_upper(roster)["upper_for_minimal_word_on_this_roster"]
                         for roster, _ in prior)
        stats.append({"size": n, "legal_graph_classes": len(prior), "refused_graph_classes": refused,
                      "excess_counts": dict(distribution), "transition_counts": dict(transitions),
                      "max_connected_component_bound_on_word_width": word_upper})
    return {"arity": r, "statistics": stats, "first_once_used_failure": flat_boundary,
            "first_once_used_strictly_narrower": strict_drop, "first_stagnant_maximum": flat_maximum}


def independence_of_side(roster, name_list, omitted):
    dd = Physical()
    relation = read(dd, roster, name_list)
    assert bound(dd, relation, name_list)
    for i in range(len(roster)):
        expected = relation if i in omitted else 1
        assert read(dd, roster[:i] + roster[i + 1:], name_list) == expected
    return True


def repeated(r, maximum):
    start = tuple(range(1, r + 1))
    roster = [start]
    dd = Physical()
    current = dd.physical_knot(start)
    omitted = []
    profile = []
    previous_kept = None

    def write(pair):
        nonlocal dd, current
        new = fresh(roster, pair)
        available = set(loose(roster))
        assert set(pair) <= available
        next_dd = Physical()
        prior = dd.copy_to(current, next_dd)
        actual = try_birth(next_dd, prior, new)
        new_loose = available - set(pair) | set(new[2:])
        assert bound(next_dd, actual, new_loose)
        assert next_dd.hide(next_dd.physical_knot(new), new[2]) == 1
        roster.append(new)
        dd, current = next_dd, actual
        return new

    def report(partial=None):
        nonlocal previous_kept
        instance = tuple(roster)
        chosen = set(omitted)
        if partial is not None:
            chosen.add(partial)
        inside = set(range(len(roster))) - chosen
        inc = Incidences(instance)
        split = inc.boundary(inside)
        assert len(inc.components(inc.all_names ^ split)) == 2
        listed = tuple(bits(split))
        raw = read(dd, instance, listed)
        assert bound(dd, raw, listed)
        d = len(listed) - len(inc.boundary_names)
        assert d == predicted(r, len(roster))
        exact = len(best_cut(instance)[0])
        assert exact == len(listed)
        kept_test = None
        if previous_kept is not None:
            earlier, earlier_shown = previous_kept
            kept_test = read(dd, earlier, earlier_shown) == read(dd, instance, earlier_shown)
            assert kept_test
        previous_kept = (instance, listed)
        profile.append({"size": len(roster), "omitted_indices": sorted(chosen), "width": len(listed),
                        "witnessed_D": d, "exact_cut_maximum_if_checked": exact,
                        "prior_witness_preservation_directly_checked": kept_test})

    report()
    anchor = start
    while len(roster) < maximum:
        available = set(loose(roster))
        unused_at_anchor = (n for n in anchor if n in available)
        pair = tuple(next(unused_at_anchor) for _ in range(2))
        helper_index = len(roster)
        helper = write(pair)
        report()
        for step in range(1, r - 3):
            if len(roster) >= maximum:
                break
            available = set(loose(roster))
            pair = tuple(next(n for n in row if n in available) for row in (anchor, helper))
            anchor = write(pair)
            if step == r - 4:
                omitted.append(helper_index)
                report()
            elif r == 8 and step == 3:
                report(helper_index)
            else:
                report()

    return {"physical_roster": roster, "wide_list_at_each_prefix": profile}


def spend_released_pair(r, repeated_roster):
    before = tuple(repeated_roster[:r - 2])
    waiting = tuple(n for n in before[1] if n in loose(before))
    assert len(waiting) == 2
    end = (*before, fresh(before, waiting))
    dd = Physical()
    exposed = loose(end)
    assert bound(dd, read(dd, end, exposed), exposed)
    a, b = snapshot(before), snapshot(end)
    assert a["maximum_width"] == b["once_used_width"] == b["maximum_width"]
    assert independence_of_side(before, a["one_widest_list"], a["omitted_indices"])
    assert independence_of_side(end, exposed, ())
    return validate_failure({"earlier_roster": before, "later_roster": end, "new_inputs": waiting})
