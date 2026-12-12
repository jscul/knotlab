"""Deletion-minimal missing assignments and the distinct full K2 support test."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, product
import json
from math import comb
from subprocess import run
import sys

from pysat.solvers import Solver

from literal import Physical, accepts, bound, clause_table, fresh, loose, read, signed
from bookkeeping import Incidences, bits


def literal_assignments(roster):
    names = tuple(sorted({n for knot in roster for n in knot}))
    positions = {n: i for i, n in enumerate(names)}
    integer_masks = [sum(1 << positions[n] for n in k) for k in roster]
    r = len(roster[0])
    allowed = [m for m in range(1 << len(names)) if all(accepts((m & k).bit_count(), r) for k in integer_masks)]
    return names, allowed


def enumerate_words(roster):
    """At the first inconsistency, check every one-pin deletion; never grow a missing word."""
    names, assignments = literal_assignments(roster)
    full = (1 << len(assignments)) - 1
    table = []
    for place in range(len(names)):
        ones = sum(1 << i for i, word in enumerate(assignments) if word & (1 << place))
        table.append((full ^ ones, ones))
    distribution, supports, checked = Counter(), set(), 0

    def explore(first, before, terms, support, size):
        nonlocal checked
        for i in range(first, len(names)):
            hit = 1 << i
            for value in table[i]:
                checked += 1
                common = before & value
                if common:
                    explore(i + 1, common, (*terms, (before, value)), support | hit, size + 1)
                else:
                    if not before:
                        raise AssertionError("missing predecessor")
                    suffix = value
                    minimal = True
                    for prefix, current in reversed(terms):
                        if not (prefix & suffix):
                            minimal = False
                            break
                        suffix &= current
                    if minimal:
                        distribution[size + 1] += 1
                        supports.add(support | hit)

    explore(0, full, (), 0, 0)
    inclusion_minimal = []
    for candidate in sorted(supports, key=lambda mask: (mask.bit_count(), mask)):
        if not any(candidate & p == p for p in inclusion_minimal):
            inclusion_minimal.append(candidate)
    local_bonds = {tuple(names[j - 1] for j in bits(support)) for support in inclusion_minimal}
    assert local_bonds == {tuple(bits(mask)) for mask in Incidences(roster).cuts()}
    return {"all_allowed_physical_assignments": len(assignments), "partial_pins_checked": checked,
            "minimal_missing_word_counts_by_width": dict(distribution),
            "maximum_width_of_minimal_missing_word": max(distribution),
            "exact_full_K2_supports": sorted(local_bonds),
            "maximum_full_K2_width": max(map(len, local_bonds))}


def component_upper(roster):
    incidence = Incidences(roster)
    adjacent = {i: {a for group in incidence.holders.values() if i in group for a in group if a != i}
                for i in range(len(roster))}
    best, maximum = (), 0
    for m in range(1, len(roster) + 1):
        for group in combinations(range(len(roster)), m):
            todo = [group[0]]
            seen = {group[0]}
            rest = set(group)
            for v in todo:
                new = (adjacent[v] & rest) - seen
                seen.update(new)
                todo.extend(new)
            if len(seen) < m:
                continue
            count = len({n for i in group for n in roster[i]}) - (m - 1)
            if count > maximum:
                maximum, best = count, group
    return {"upper_for_minimal_word_on_this_roster": maximum, "one_maximizing_connected_side": best}


def check_pinned_word(roster, pins):
    shown = tuple(sorted(pins))
    physical = sorted({n for row in roster for n in row})
    with Solver(name="cadical153", bootstrap_with=clause_table(roster)) as solver:
        assert not solver.solve(assumptions=signed(pins))
        evidence = []
        for forgotten in shown:
            held = {n: b for n, b in pins.items() if n != forgotten}
            assert solver.solve(assumptions=signed(held))
            positive = set(solver.get_model())
            assert (forgotten in positive) == (not pins[forgotten])
            assert all((n in positive) == bool(b) for n, b in held.items())
            assert all(accepts(sum(n in positive for n in row), len(row)) for row in roster)
            evidence.append({"erased_pin": forgotten, "allowed_full_witness": "".join(str(int(n in positive)) for n in physical)})
    dd = Physical()
    projected = read(dd, roster, shown)
    obstructed = [n for n in shown if dd.hide(projected, n) != 1]
    assert projected not in (0, 1)
    other_hole = None
    if obstructed:
        n = obstructed[0]
        rest = tuple(x for x in shown if x != n)
        word = dd.example(dd.negate(dd.hide(projected, n)), rest)
        assert word != "".join(str(pins[x]) for x in rest)
        other_hole = {"erased_name": n, "remaining_names": rest, "different_missing_word": word}
    omissions = []
    for index in range(len(roster)):
        remaining = roster[:index] + roster[index + 1:]
        with Solver(name="cadical153", bootstrap_with=clause_table(remaining)) as solver:
            assert solver.solve(assumptions=signed(pins))
            omissions.append(index)
    return {"pins": pins, "word_width": len(pins), "physical_names_in_witness_word_order": physical,
            "every_single_pin_deletion_admits_this_word": evidence,
            "single_name_projections_that_remain_constrained": obstructed,
            "example_failure_of_full_K2": other_hole, "holder_omissions_that_admit_the_word": omissions,
            "full_projected_K1_K2_K3": [True, not obstructed, True],
            "allowed_words_on_pinned_support_before_pinning": dd.count(projected, shown), **component_upper(roster)}


def canonical(roster, shown, expected):
    labels = [f"v{n}" for n in shown]
    good, bad = set(), []
    with Solver(name="cadical153", bootstrap_with=clause_table(roster)) as solver:
        for word in product((0, 1), repeat=len(shown)):
            if solver.solve(assumptions=signed(dict(zip(shown, word)))):
                good.add("".join(map(str, word)))
            else:
                bad.append(" ".join(("~" if b else "") + label for label, b in zip(labels, word)))
    args = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", "; ".join(bad), "--loops", *labels[:-1],
            "--contact", labels[-1], "--json"]
    out = json.loads(run(args, capture_output=True, text=True, check=True).stdout)
    assert set(out["allowed"]) == good
    assert [out[k] for k in ("binding", "loss_on_erasure", "coexistence")] == expected
    return {"observed": shown, "allowed_words": len(good), "K1_K2_K3": expected}


def two_holder_word_histogram(r):
    """Count labeled pins by the zeros and ones fixed among each holder's private names."""
    private = r - 2
    profiles = tuple((z, o) for z in range(private + 1) for o in range(private + 1 - z))

    @lru_cache(maxsize=None)
    def possible(left, right, shared):
        options = [(0, 1) if pin is None else (pin,) for pin in shared]
        for inputs in product(*options):
            total = sum(inputs)
            if all(any(accepts(total + ones + extra, r) for extra in range(private - zeros - ones + 1))
                   for zeros, ones in (left, right)):
                return True
        return False

    counts = Counter()
    for left, right, shared in product(profiles, profiles, product((None, 0, 1), repeat=2)):
        if possible(left, right, shared):
            continue
        deletions = []
        for side, profile in enumerate((left, right)):
            for bit, number in enumerate(profile):
                if number:
                    reduced = tuple(x - (i == bit) for i, x in enumerate(profile))
                    deletions.append((reduced, right, shared) if side == 0 else (left, reduced, shared))
        for i, pin in enumerate(shared):
            if pin is not None:
                freed = tuple(None if j == i else x for j, x in enumerate(shared))
                deletions.append((left, right, freed))
        if all(possible(*case) for case in deletions):
            width = sum(left) + sum(right) + sum(x is not None for x in shared)
            ways = 1
            for zeros, ones in (left, right):
                ways *= comb(private, zeros) * comb(private - zeros, ones)
            counts[width] += ways
    return dict(counts)


def two_knots(r, use_canonical, enumerate_all=True):
    seed = tuple(range(1, r + 1))
    z, other = seed[:2]
    second = fresh([seed], (z, other))
    roster = (seed, second)
    pins = {n: 0 for n in loose(roster)}
    pins[second[2]] = 1
    pins[z] = 1
    report = check_pinned_word(roster, pins)
    assert report["word_width"] == len(loose(roster)) + 1 == report["upper_for_minimal_word_on_this_roster"]
    assert report["single_name_projections_that_remain_constrained"] == [z]
    exact = enumerate_words(roster) if enumerate_all else None
    by_weight = two_holder_word_histogram(r)
    if exact is not None:
        assert exact["maximum_width_of_minimal_missing_word"] == len(pins)
        assert exact["maximum_full_K2_width"] == len(loose(roster))
        assert exact["minimal_missing_word_counts_by_width"] == by_weight
    result = {"physical_roster": roster, "fixed_word": report, "exhaustive_search": exact,
              "independent_histogram_from_pinned_weights": by_weight}
    if use_canonical:
        result["canonical_bond"] = canonical(roster, loose(roster), [True, True, True])
        result["canonical_larger_support"] = canonical(roster, tuple(sorted(pins)), [True, False, True])
    return result


def alternating(r, length):
    if length < 3:
        raise ValueError("The alternating construction starts at three holders; use two_knots for two.")
    roster = [tuple(range(1, r + 1))]
    roster.append(fresh(roster, roster[0][:2]))
    skips = []
    for i in range(2, length):
        unused = set(loose(roster))
        a, b = (next(n for n in roster[previous] if n in unused) for previous in (i - 2, i - 1))
        roster.append(fresh(roster, (a, b)))
        skips.append(a)
    return tuple(roster), set(skips) | set(roster[-1][:2])


def check_alternating(r, length, enumerate_all=False):
    roster, hidden = alternating(r, length)
    dd = Physical()
    for end in range(1, len(roster) + 1):
        shown = loose(roster[:end])
        assert bound(dd, read(dd, roster[:end], shown), shown)
    exterior = set(loose(roster))
    base = {n: 0 for k in roster for n in k if n not in hidden}
    for k in roster[:-1]:
        base[next(n for n in k if n in exterior)] = 1
    internal_pins = sorted(set(base) - exterior)
    assert len(internal_pins) == len(hidden) == length - 1
    reports = []
    for selected in internal_pins:
        pins = base | {selected: 1}
        result = check_pinned_word(roster, pins)
        assert len(pins) == len(exterior) + length - 1 == result["upper_for_minimal_word_on_this_roster"]
        reports.append(result)
    exact = enumerate_words(roster) if enumerate_all else None
    if exact is not None:
        assert exact["maximum_width_of_minimal_missing_word"] == len(base)
    return {"physical_roster": roster, "hidden_physical_names": sorted(hidden), "all_choices_for_one_internal_one": reports,
            "exhaustive_search": exact}
