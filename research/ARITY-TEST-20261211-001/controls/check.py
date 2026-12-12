"""Independently replay split tests and literal Boolean knot compositions."""

import argparse
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from subprocess import run


@cache
def cube(n):
    return tuple(product((0, 1), repeat=n))


def word(row):
    return "".join(map(str, row))


def list_words(rows):
    return [word(row) for row in sorted(rows)]


def proper_full(allowed, n):
    return all(len({row[:i] + row[i + 1:] for row in allowed}) == 1 << (n - 1) for i in range(n))


def local_tables(n):
    """Sweep every truth mask. K2 is an open projection for each deleted place."""
    points = cube(n)
    full = (1 << len(points)) - 1
    boundary_pairs = tuple(tuple((1 << a) | (1 << b) for a, b in combinations(range(len(points)), 2)
                                 if a ^ b == 1 << i) for i in range(n))
    return tuple(frozenset(w for i, w in enumerate(points) if mask >> i & 1)
                 for mask in range(1, full) if all(mask & pair for face in boundary_pairs for pair in face))


def physical(tables, n, pins=None):
    """Literal assignments, existentially forgetting each unmeasured free name."""
    pins = pins or {}
    hidden = sorted({i for names, _ in tables for i in names} - set(range(n)) - set(pins))
    result = set()
    for measured in cube(n):
        fixed = dict(enumerate(measured)) | pins
        for row in cube(len(hidden)):
            values = fixed | dict(zip(hidden, row))
            if all(tuple(values[i] for i in names) in allowed for names, allowed in tables):
                result.add(measured)
                break
    return frozenset(result)


@cache
def canonical(allowed, n):
    names = [f"x{i}" for i in range(n)]
    clauses = "; ".join(" ".join(f"{'~' if b else ''}{x}" for x, b in zip(names, row))
                        for row in sorted(set(cube(n)) - allowed)) or "; ".join(f"{x} ~{x}" for x in names)
    got = json.loads(run([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", clauses,
                          "--loops", *names[:-1], "--contact", names[-1], "--json"],
                         capture_output=True, text=True, check=True).stdout)
    assert set(got["allowed"]) == set(list_words(allowed))
    return tuple(got[k] for k in ("binding", "loss_on_erasure", "coexistence"))


def rectangles(missing, n, left):
    """Disjoint nonempty row fibers with disjoint right supports."""
    a = tuple(i for i in range(n) if left >> i & 1)
    b = tuple(i for i in range(n) if not left >> i & 1)
    fiber = defaultdict(set)
    for row in missing:
        fiber[tuple(row[i] for i in a)].add(tuple(row[i] for i in b))
    by_fiber = defaultdict(set)
    all_right = set()
    for head, tails in fiber.items():
        tailset = frozenset(tails)
        if tailset not in by_fiber:
            if tails & all_right or len(by_fiber) == 2:
                return None
            all_right |= tails
        by_fiber[tailset].add(head)
    return tuple((frozenset(heads), tails) for tails, heads in
                 sorted(by_fiber.items(), key=lambda item: min(item[1])))


def tests_four(ternary, pilot):
    """Compare all three splits separately against a literal two-knot assembly."""
    theoretical = local_tables(4)
    assert all(proper_full(t, 4) and t for t in theoretical)
    full = frozenset(cube(4))
    accepted = set()
    widths_by_n_missing = Counter()
    out = []
    direct_sample = None
    for left in ((0, 1), (0, 2), (0, 3)):
        right = tuple(i for i in range(4) if i not in left)
        tested_sources = ternary[:4] if pilot else ternary
        joins = Counter(physical([((*left, 4), l), ((*right, 4), r)], 4)
                        for l, r in product(tested_sources, repeat=2))
        assert all(proper_full(joined, 4) and joined for joined in joins)
        actual = set(joins) - {full}
        expected = {t for t in theoretical if rectangles(full - t, 4, sum(1 << i for i in left))}
        assert actual <= expected
        if not pilot:
            assert actual == expected
        accepted |= actual
        out.append({"left": left, "right": right, "pairs_examined": sum(joins.values()),
                    "full_joins": joins[full], "distinct_nontrivial_joins": len(actual),
                    "distinct_predicted": len(expected), "same_set": actual == expected,
                    "joined_allowed_word_counts": dict(sorted(Counter(len(t) for t in actual).items()))})
        if direct_sample is None:
            case = min(actual, key=lambda rows: (len(rows), sorted(rows)))
            assert canonical(case, 4) == (True, True, True)
            direct_sample = list_words(case)
    if not pilot:
        for relation in theoretical:
            widths_by_n_missing[4 - int(relation in accepted), 16 - len(relation)] += 1
            verify_case(full - relation, 4, 4 - int(relation in accepted), checked=False)
    return {"ternary_tables": len(ternary), "eligible_four_tables": len(theoretical),
            "splits": out, "distinct_accepted": len(accepted),
            "distinct_eligible_not_accepted": len(theoretical) - len(accepted) if not pilot else None,
            "histogram_arity_and_missing_size": [[a, m, k] for (a, m), k in sorted(widths_by_n_missing.items())],
            "sample_join_checked_by_knotlab": direct_sample,
            "all_eligible_reconstructed_and_reprojected": not pilot}


@cache
def partitions(mask):
    if not mask:
        return ((),)
    least = mask & -mask
    results = []
    for smaller in partitions(mask ^ least):
        results.append((least, *smaller))
        for i, part in enumerate(smaller):
            results.append((*smaller[:i], part | least, *smaller[i + 1:]))
    return tuple(results)


def best_tree(missing, n):
    """Exact minimum over all rooted partitions, with measured name 0 at the root."""
    full = (1 << n) - 1
    cuts = {k: rectangles(missing, n, k) for k in range(1, full) if not k & 1}

    @cache
    def sub(mask):
        if cuts[mask] is None:
            return n + 1, None
        if mask.bit_count() == 1:
            return 0, mask.bit_length() - 1
        best = (n + 1, None)
        for grouping in partitions(mask):
            if len(grouping) < 2:
                continue
            arms = [sub(part) for part in grouping]
            arity = max(len(arms) + 1, *(cost for cost, _ in arms))
            if arity < best[0]:
                best = (arity, tuple(branch for _, branch in arms))
        return best

    optimum, others = sub(full - 1)
    assert others is not None
    tree = (0, *others)
    counts = Counter(len(r) for r in cuts.values() if r)
    return optimum, tree, counts, cuts


def reconstruct(missing, n, tree, cuts, endpoint_flip=True):
    """Build the local missing tables from rectangle labels, flipping one endpoint."""
    output = []
    labels = {}

    def names(branch):
        return (branch,) if isinstance(branch, int) else sum((names(x) for x in branch), ())

    def visit(branch, incoming=None):
        positions = [] if incoming is None else [(incoming, int(endpoint_flip))]
        for child in branch:
            if isinstance(child, int):
                positions.append((child, 0))
            else:
                private = n + len(labels)
                label_names = tuple(sorted(names(child)))
                groups = cuts[sum(1 << i for i in label_names)]
                lookup = {row: flag for flag, (left, _) in enumerate(groups) for row in left}
                labels[private] = {row: lookup[tuple(row[i] for i in label_names)] for row in missing}
                positions.append((private, 0))
                visit(child, private)
        local_missing = {tuple((row[i] if i < n else labels[i][row]) ^ flip for i, flip in positions)
                         for row in missing}
        local = frozenset(cube(len(positions))) - local_missing
        assert 0 < len(local) < (1 << len(positions)) and proper_full(local, len(positions))
        output.append((tuple(i for i, _ in positions), local))

    visit(tree)
    names_count = Counter(name for places, _ in output for name in places)
    assert all(names_count[i] == 1 for i in range(n))
    assert all(names_count[i] == 2 for i in labels)
    return output


def verify_case(missing, n, expected, checked=True):
    assert 0 < len(missing) < 1 << n
    allowed = frozenset(cube(n)) - missing
    assert proper_full(allowed, n)
    got, tree, sizes, cuts = best_tree(missing, n)
    assert got == expected, (n, missing, got, expected)
    locals_ = reconstruct(missing, n, tree, cuts)
    assert got == max(len(names) for names, _ in locals_)
    assert physical(locals_, n) == allowed
    if checked:
        assert canonical(allowed, n) == (True, True, True)
        assert all(canonical(allowed_, len(names)) == (True, True, True) for names, allowed_ in locals_)
    return {"n": n, "minimum_arity": got, "tree_root_position": tree,
            "cuts_by_rectangle_count": dict(sorted(sizes.items())), "missing": list_words(missing),
            "physical_reconstruction": [{"names": places, "missing": list_words(set(cube(len(places))) - t)}
                                        for places, t in locals_], "canonical_checked": checked}


def by_weight(n, weights):
    return frozenset(row for row in cube(n) if sum(row) in weights)


def lifted_copies(missing, length):
    return frozenset((*row, *((row[0],) * (length - len(row)))) for row in missing)


def read_cases(pilot):
    even = by_weight(4, (0, 2, 4))
    weight2 = by_weight(4, (2,))
    entries = {"one_rectangle_four": (frozenset(((0,) * 4,)), 4, 3),
               "two_rectangles_four_even_missing": (even, 4, 3),
               "four_weight_two_missing": (weight2, 4, 4)}
    if not pilot:
        entries.update({"five_product_of_two_missing_factors": (
            frozenset((*a, *b) for a, b in product(((0, 0), (1, 1)), ((0, 0, 0), (1, 1, 1)))), 5, 3),
            "five_odd_or_constant_allowed": (by_weight(5, (2, 4)), 5, 5),
            "six_odd_or_constant_allowed": (by_weight(6, (2, 4)), 6, 6),
            "six_even_missing": (by_weight(6, (0, 2, 4, 6)), 6, 3),
            "eight_odd_or_constant_allowed": (by_weight(8, (2, 4, 6)), 8, 8),
            "eight_even_missing": (by_weight(8, (0, 2, 4, 6, 8)), 8, 3)})
        for n in range(5, 9):
            entries[f"even_missing_with_copies_{n}"] = (lifted_copies(even, n), n, 3)
            entries[f"weight_two_missing_with_copies_{n}"] = (lifted_copies(weight2, n), n, 4)
    checked = {label: verify_case(*case, checked=(pilot or "with_copies" not in label or label.endswith("_5")))
               for label, case in entries.items()}
    size_comparison = []
    for n in (4, 5, 6, 7, 8, 16, 32):
        a = lifted_copies(even, n)
        b = lifted_copies(weight2, n)
        assert a - b == {(0,) * n, (1,) * n} and b < a
        size_comparison.append({"n": n, "two_missing_sizes": [len(a), len(b)], "allowed_uniform_TV": str(Fraction(2, 2**n - len(b))),
                                "known_coordinate_all_zero_query_separates": True})
    return {"cases": checked, "sparse_competitor": size_comparison}


def pinned_and_parallel():
    even = by_weight(4, (0, 2, 4))
    odd = by_weight(4, (1, 3))
    assert physical([((0, 1, 4, 5), even), ((2, 3, 4, 5), even)], 4) == even
    assert physical([((0, 1, 4, 5), even), ((2, 3, 4, 6), even)], 4, {5: 0, 6: 1}) == odd
    p_even = by_weight(3, (0, 2))
    separate = physical([((0, 1, 2), p_even), ((3, 4, 5), p_even)], 6)
    assert not proper_full(separate, 6)
    m = frozenset(((0, 0, 0, 0),))
    _, tree, _, cuts = best_tree(m, 4)
    mistaken = physical(reconstruct(m, 4, tree, cuts, endpoint_flip=False), 4)
    assert mistaken == frozenset(cube(4))
    return {"two_parallel_hidden_names": {"measured_allowed": list_words(even), "minimum_arity": 3},
            "one_pinned_name_per_four_place_knot": {"measured_allowed": list_words(odd), "minimum_arity": 3},
            "two_disconnected_parity_factors": {"allowed": len(separate), "observed_K2": False},
            "one_rectangle_if_endpoint_flip_omitted": {"intended_allowed": 15, "actual_allowed": len(mistaken)}}


def path_profiles(ternary):
    end_options = {t: tuple(tuple(sum(1 << p for p in range(2) if (x, a, p) in t) for a in range(2))
                            for x in range(2)) for t in ternary}
    mid_options = {t: tuple(tuple(tuple(any((p, b, q) in t for p, q in cube(2) if u >> p & 1 and v >> q & 1)
                                        for v in range(1, 4)) for u in range(1, 4)) for b in range(2)) for t in ternary}
    return end_options, mid_options


def five_path(ternary, pilot):
    """One labelled five-name tree shape, all admissible pair compressions."""
    sources = ternary[:4] if pilot else ternary
    ends, mids = path_profiles(sources)
    realized = set()
    full = frozenset(cube(5))
    full_compositions = 0
    for left, middle, right in product(sources, repeat=3):
        p, m, q = ends[left], mids[middle], ends[right]
        allowed = frozenset((a, b, x, c, d) for a, b, x, c, d in cube(5) if m[x][p[a][b] - 1][q[c][d] - 1])
        if allowed == full:
            full_compositions += 1
        else:
            realized.add(allowed)
    reductions = 0
    counterexamples = 0
    example = None
    for allowed in realized:
        assert allowed and proper_full(allowed, 5)
        missing = full - allowed
        assert rectangles(missing, 5, 0b00011) and rectangles(missing, 5, 0b11000)
        for i, j in combinations(range(5), 2):
            info = rectangles(missing, 5, (1 << i) | (1 << j))
            if info:
                reductions += 1
                reduced = frozenset((b, *rest) for b, (_, tails) in enumerate(info) for rest in tails)
                if not any(rectangles(reduced, 4, 1 | 1 << k) for k in (1, 2, 3)):
                    counterexamples += 1
                    if example is None:
                        example = {"missing": list_words(missing), "compressed_pair": [i, j],
                                   "compressed_missing": list_words(reduced)}
    return {"ordered_ternary_triples": len(sources) ** 3, "full_compositions": full_compositions,
            "nontrivial_distinct": len(realized), "admissible_pair_compressions": reductions,
            "compressed_four_name_relation_requires_arity_four": counterexamples, "first_failure": example}


def duplicated_measured(ternary):
    """All three-knot paths with one measured name shared by the two ends."""
    end_options, mid_options = path_profiles(ternary)
    total_k2 = 0
    realized = set()
    obstruction = {}
    full = frozenset(cube(4))
    for left, middle, right in product(ternary, repeat=3):
        p, m, q = end_options[left], mid_options[middle], end_options[right]
        result = frozenset((x, a, b, c) for x, a, b, c in cube(4) if m[b][p[x][a] - 1][q[x][c] - 1])
        if not 0 < len(result) < 16 or not proper_full(result, 4):
            continue
        total_k2 += 1
        realized.add(result)
        if all(rectangles(full - result, 4, 1 | 1 << i) is None for i in (1, 2, 3)):
            obstruction.setdefault(result, (left, middle, right))
    data = {"three_place_paths_examined": len(ternary) ** 3, "paths_yielding_nontrivial_K2": total_k2,
            "distinct_nontrivial_K2": len(realized), "distinct_once_measured_arity_four": len(obstruction)}
    if obstruction:
        projected, (l, m, r) = min(obstruction.items(), key=lambda item: (len(item[0]), sorted(item[0])))
        tables = [((0, 1, 4), l), ((4, 2, 5), m), ((0, 3, 5), r)]
        assert physical(tables, 4) == projected
        assert canonical(projected, 4) == (True, True, True)
        assert all(canonical(t, 3) == (True, True, True) for _, t in tables)
        data["witness"] = {"observed_missing": list_words(full - projected),
                           "physical": [{"names": ix, "allowed": list_words(t)} for ix, t in tables],
                           "twice_measured_name": 0, "hidden_names": [4, 5]}
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    ternary = local_tables(3)
    assert len(ternary) == 34
    result = {"four_name_census": tests_four(ternary, args.pilot), "larger_controls": read_cases(args.pilot),
              "literal_five_name_ternary_path": five_path(ternary, args.pilot),
              "pinned_parallel_and_disconnected": pinned_and_parallel()}
    if not args.pilot:
        result["repeated_measured_name_control"] = duplicated_measured(ternary)
    print(json.dumps(result, indent=2))
