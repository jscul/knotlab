#!/usr/bin/env python3
"""Enumerate Boolean tables and check physical coloured counts."""

import argparse
from collections import Counter
from itertools import combinations, permutations, product
import json
import os
from pathlib import Path
from subprocess import run
import sys

from incidence import (betti, binary_literal, bipartite, checked_insert, closed_checks, color_counts,
                       color_isomorphic, first_betti, matched, physical_names, rank, seed, unsigned_count_literal, valid)
from signed_control import signed_checks


def bit(word, at):
    return word >> at & 1


def local_k2(allowed, arity):
    return all(bit(allowed, word) or bit(allowed, word ^ (1 << i))
               for word in range(1 << arity) for i in range(arity))


def parity(arity, target):
    return sum(1 << word for word in range(1 << arity) if word.bit_count() % 2 == target)


def multiply(matrix, other):
    return tuple(sum(matrix[2 * i + k] * other[2 * k + j] for k in range(2)) for i, j in product(range(2), repeat=2))


def power(matrix, exponent):
    answer = (1, 0, 0, 1)
    for _ in range(exponent):
        answer = multiply(answer, matrix)
    return answer


def one_color_gram(allowed, arity, i):
    other = tuple(word for word in range(1 << arity) if not bit(word, i))
    return tuple(sum(bit(allowed, word | (a << i)) * bit(allowed, word | (b << i)) for word in other)
                 for a, b in product(range(2), repeat=2))


def pair_end(allowed, arity, i, j, repeats, gram):
    free = tuple(word for word in range(1 << arity) if not word & ((1 << i) | (1 << j)))
    through = power(gram, repeats)
    return tuple(sum(bit(allowed, word | (a << i) | (l << j)) * through[2 * a + b] *
                     bit(allowed, word | (b << i) | (r << j))
                     for a, b in product(range(2), repeat=2) for word in free)
                 for l, r in product(range(2), repeat=2))


def trace_count(allowed, arity, i, j, left, right, gram=None):
    gram = one_color_gram(allowed, arity, i) if gram is None else gram
    if i == j:
        combined = power(gram, 2 + left + right)
    else:
        combined = multiply(pair_end(allowed, arity, i, j, left, gram),
                            pair_end(allowed, arity, i, j, right, gram))
    return combined[0] + combined[3]


def census(arity):
    full = (1 << (1 << arity)) - 1
    candidates = [allowed for allowed in range(1, full) if local_k2(allowed, arity)]
    orders = tuple(permutations(range(arity), 2))
    all_equal, failed_counts, weakest_color = [], Counter(), Counter()
    first_witness = {}
    for allowed in candidates:
        per_color = Counter()
        records = []
        for i, j in orders:
            gram = one_color_gram(allowed, arity, i)
            together = trace_count(allowed, arity, i, j, 2, 0, gram)
            separate = trace_count(allowed, arity, i, j, 1, 1, gram)
            assert together >= separate
            if together != separate:
                per_color[i] += 1
                records.append((i, j, together, separate))
        failed_counts[len(records)] += 1
        if not records:
            all_equal.append(allowed)
        else:
            weakest_color[min(per_color[i] for i in range(arity))] += 1
            first_witness.setdefault(len(records), (allowed, records))
    if arity == 4:
        assert all_equal == sorted((parity(arity, 0), parity(arity, 1)))
        assert 0 not in weakest_color
    return {"arity": arity, "tables_examined": 1 << (1 << arity), "K1_K2_K3_tables": len(candidates),
            "ordered_matched_comparisons": len(orders) * len(candidates), "survivors_as_truth_table_masks": all_equal,
            "diagonal_comparisons_equal_by_the_same_cycle": arity * len(candidates),
            "mismatch_histogram": dict(sorted(failed_counts.items())),
            "min_mismatches_in_any_fixed_outer_color_nonparity": dict(sorted(weakest_color.items())),
            "one_witness_with_fewest_mismatches": first_witness[min(first_witness)] if first_witness else None}


def matched_moves():
    checks = []
    for i, j in product(range(4), repeat=2):
        together, separate = (matched(4, i, j, *repeats) for repeats in ((2, 0), (1, 1)))
        comp = color_counts(together)
        assert comp == color_counts(separate)
        same = color_isomorphic(together, separate)
        assert same == (i == j)
        for pair in combinations(range(4), 2):
            assert comp[sum(1 << c for c in pair)] == 1 + int(j not in pair) + 2 * int(i not in pair)
        for missing in range(4):
            assert comp[15 ^ (1 << missing)] == 1 + int(j == missing) + 2 * int(i == missing)
        assert all(bipartite(g) for g in (together, separate))
        assert all(chi == 2 and orientable for g in (together, separate) for _, _, chi, orientable in closed_checks(g))
        assert all(first_betti(g) == 0 and first_betti(g, 3) == 0 for g in (together, separate))
        checks.append({"outer_color": i, "first_insertion_color": j, "subset_component_counts": comp,
                       "color_isomorphic": same,
                       "together_triple_residues": closed_checks(together),
                       "separate_triple_residues": closed_checks(separate)})
    return checks


def literal_controls(pilot):
    arity = 3 if pilot else 4
    tests = []
    for r in range(3, arity + 1):
        nonparity = ((1 << (1 << r)) - 1) ^ 1
        tables = {"even": parity(r, 0), "odd": parity(r, 1), "all_except_zero": nonparity}
        if not pilot:
            more = 107 if r == 3 else 27135
            assert local_k2(more, r)
            tables["nonparity_less_detectable"] = more
        choices = ((0, 1),) if pilot else tuple(product(range(r), repeat=2))
        for i, j in choices:
            for left, right in ((2, 0), (1, 1)):
                graph = matched(r, i, j, left, right)
                already = color_counts(graph)
                counts = {}
                for label, table in tables.items():
                    physical = binary_literal(graph, table)
                    assert physical == trace_count(table, r, i, j, left, right)
                    if label in ("even", "odd"):
                        assert physical == 2**(len(physical_names(graph)) - len(graph[0]) + 1)
                    counts[label] = physical
                tests.append({"arity": r, "outer_color": i, "first_insertion_color": j,
                              "number_of_insertions_on_each_side": (left, right),
                              "physical_vertices": len(graph[0]), "subset_component_counts": already,
                              "counts": counts})
    if not pilot:
        nonparity = (1 << 16) - 2
        big = [matched(4, 0, 1, *shapes) for shapes in ((3, 0), (2, 1))]
        assert color_counts(big[0]) == color_counts(big[1])
        assert all(bipartite(g) and all(chi == 2 and orientable for _, _, chi, orientable in closed_checks(g)) for g in big)
        for graph, (left, right) in zip(big, ((3, 0), (2, 1))):
            physical = binary_literal(graph, nonparity)
            assert physical == trace_count(nonparity, 4, 0, 1, left, right)
            tests.append({"arity": 4, "outer_color": 0, "first_insertion_color": 1,
                          "number_of_insertions_on_each_side": (left, right),
                          "physical_vertices": len(graph[0]), "subset_component_counts": color_counts(graph),
                          "counts": {"all_except_zero": physical}})
    return tests


def knotlab(allowed, arity):
    names = tuple("c" + str(i) for i in range(arity))
    missing = [tuple(bit(word, j) for j in range(arity)) for word in range(1 << arity) if not bit(allowed, word)]
    cnf = "; ".join(" ".join(("~" if value else "") + name for name, value in zip(names, word)) for word in missing)
    tools = Path(__file__).resolve().parents[3] / "tools"
    args = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf, "--loops", *names[:-1],
            "--contact", names[-1], "--json"]
    found = json.loads(run(args, env={**os.environ, "PYTHONPATH": str(tools)}, capture_output=True, text=True, check=True).stdout)
    given = {"".join(str(bit(word, j)) for j in range(arity)) for word in range(1 << arity) if bit(allowed, word)}
    assert set(found["allowed"]) == given
    return [found[k] for k in ("binding", "loss_on_erasure", "coexistence")]


def knotlab_controls():
    graph = matched(4, 0, 1, 2, 0)
    tests = {}
    full = (1 << 16) - 1
    for label, table in (("even", parity(4, 0)), ("odd", parity(4, 1)), ("all_except_zero", full ^ 1)):
        projected = sum(bool(binary_literal(graph, table, removed=0, exposed=word)) << word for word in range(16))
        assert projected == (full if label == "all_except_zero" else table)
        closed_projection = projected & table
        assert closed_projection == table
        tests[label] = {"local": knotlab(table, 4), "rest_after_omitting_holder": knotlab(projected, 4),
                        "projection_onto_four_names_in_full_closed_record": knotlab(closed_projection, 4)}
    return tests


def normalizer_comparators():
    common = ((1, 0, 3, 2, 5, 4, 7, 6), (1, 0, 4, 6, 2, 7, 3, 5), (2, 3, 0, 1, 6, 7, 4, 5))
    orientable = common + ((5, 7, 3, 2, 6, 0, 4, 1),)
    other_orientation = common + ((7, 5, 3, 2, 6, 1, 4, 0),)
    expanded = seed(4)
    history = []
    for j in (1, 2, 3):
        new_shared = {0, j}
        expanded = checked_insert(expanded, new_shared, {c: 0 for c in set(range(4)) - new_shared})
        history.append({"internal_colors": sorted(new_shared), "subset_component_counts": color_counts(expanded),
                        "vertex_links": closed_checks(expanded), "first_Betti_F2": first_betti(expanded)})
        assert bipartite(expanded)
        assert all(chi == 2 and orientable for _, _, chi, orientable in closed_checks(expanded))
    comps = color_counts(expanded)
    assert comps == color_counts(orientable) == color_counts(other_orientation)
    result = {"shared_component_counts": comps, "seed_expansion": history, "aligned_presentations": {}}
    spectra = {}
    for description, graph in (("inflated_seed", expanded), ("orientable_nonzero_betti", orientable),
                               ("nonorientable_nonzero_betti", other_orientation)):
        assert valid(graph)
        assert len(closed_checks(graph)) == 4 and all(chi == 2 and flag for _, _, chi, flag in closed_checks(graph))
        names = physical_names(graph)
        matrix = [[int(v in (a, b)) for _, a, b in names] for v in range(len(graph[0]))]
        orientation = bipartite(graph)
        homology = tuple(betti(graph, p) for p in (2, 3))
        ranks = tuple(rank(matrix, p) for p in (2, 3))
        whole = [unsigned_count_literal(graph, 3, target) for target in range(3)]
        assert whole == [3**(len(names) - ranks[1])] * 3
        assert unsigned_count_literal(graph, 2, 0) == unsigned_count_literal(graph, 2, 1) == 2**(len(names) - ranks[0]) == 512
        info = {"color_mates": graph, "vertex_links": closed_checks(graph), "bipartite": orientation,
                "Betti_numbers_F2_and_F3": homology, "unsigned_rank_F2_F3": ranks, "ternary_closed_counts_s_0_1_2": whole,
                "binary_even_and_odd_counts": 512}
        for target in range(3):
            observed = unsigned_count_literal(graph, 3, target, removed=0)
            support = {word for word, m in observed.items() if m}
            ordinary = {word for word in product(range(3), repeat=4) if sum(word) % 3 == target}
            assert support == (ordinary if orientation else set(product(range(3), repeat=4)))
            projected = support & ordinary
            assert sum(observed[word] for word in projected) == whole[target]
            erasure = lambda s: all(len({word[:i] + word[i+1:] for word in s}) == 27 for i in range(4))
            assert erasure(support) and erasure(projected)
            spectra.setdefault(description, []).append({"target": target, "words_after_omitting_holder": len(support),
                                                         "words_in_closed_projection": len(projected),
                                                         "all_single_erasures_are_full": True,
                                                         "uniform_multiplicity_of_removed_support": sorted({observed[word] for word in support})})
        info["ternary_four_place_projection"] = spectra[description]
        result["aligned_presentations"][description] = info
    assert [x["bipartite"] for x in result["aligned_presentations"].values()] == [True, True, False]
    assert [x["Betti_numbers_F2_and_F3"] for x in result["aligned_presentations"].values()] == [
        ((1, 0, 0, 1), (1, 0, 0, 1)), ((1, 1, 1, 1), (1, 1, 1, 1)), ((1, 1, 1, 1), (1, 1, 0, 0))]
    result["alignment_with_different_triple_counts"] = noncontracted_alignment(expanded, orientable)
    return result


def noncontracted_alignment(first, second):
    palette = set(range(4))
    compared = [first, second]

    def move(side, cut):
        compared[side] = checked_insert(compared[side], palette - set(cut), {c: 0 for c in cut})
        assert bipartite(compared[side])
        assert all(chi == 2 and flag for _, _, chi, flag in closed_checks(compared[side]))
        assert first_betti(compared[side], 2) == side
        return {"side": side, "cut_colors": list(cut), "subset_counts": color_counts(compared[side])}

    # Start the alignment with differing triple counts and differing pair counts.
    for side, cut in ((0, (1,)), (0, (1,)), (1, (2,)), (1, (0, 1))):
        move(side, cut)
    starting = [color_counts(g) for g in compared]
    log = []
    for i in range(4):
        mask = 15 ^ (1 << i)
        left, right = (vector[mask] for vector in starting)
        side = int(right < left)
        for _ in range(abs(right - left)):
            log.append(move(side, (i,)))
    middle = [color_counts(g) for g in compared]
    for i in (1, 2, 3):
        pair_mask = 1 + (1 << i)
        a, b = (vector[pair_mask] for vector in middle)
        c, d = (vector[15 ^ pair_mask] for vector in middle)
        assert a - b == c - d
        side = int(b < a)
        for _ in range(abs(a - b)):
            log.append(move(side, (0, i)))
    final = [color_counts(g) for g in compared]
    assert final[0] == final[1]
    return {"initial_counts": starting, "after_matching_triples": middle, "aligned_counts": final[0],
            "moves": log, "first_Betti_F2_of_the_two_final_spaces": [first_betti(g) for g in compared]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = {"all_labelled_tables": [census(r) for r in ((3,) if args.pilot else (2, 3, 4))],
              "direct_physical_counts": literal_controls(args.pilot)}
    if not args.pilot:
        result.update(matched_moves=matched_moves(), normalization_and_ternary=normalizer_comparators(),
                      canonical_checker=knotlab_controls(), independent_signed_control=signed_checks())
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
