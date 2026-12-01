"""Enumerate every crossing family on nine independently variable readings."""

import argparse
from collections import Counter
from itertools import combinations, permutations
from math import comb, prod
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter

from crossing_sets import HERE, PERMITS_ZERO, SLOTS, ZERO_MASK, count_stage, top_zero


def full_image(family):
    """An independent literal check on all nine readings, including unused slots."""
    images = set()
    for word in range(512):
        parts = [tuple((word >> (3 * g + s)) & 1 for s in range(3)) for g in range(3)]
        if all(len({parts[g][s] for g, s in enumerate(law)}) > 1 for law in family):
            images.add("".join(str(int(sum(part) >= 2)) for part in parts))
    return sorted(images)


def sign_free(laws):
    partner = [[sum(a == b for a, b in zip(x, y)) != 1 for y in laws] for x in laws]
    counts = Counter()
    binding = Counter()
    fours = Counter()
    representatives = {}

    def walk(chosen, options):
        size = len(chosen)
        counts[size] += 1
        sample = tuple(laws[i] for i in chosen)
        if not top_zero(sample):
            binding[size] += 1
        if size == 4:
            degrees = [sum(sum(a == b for a, b in zip(x, y)) == 2 for y in sample)
                       for x in sample]
            fours[tuple(sorted(degrees))] += 1
        representatives.setdefault(size, sample)
        for j, i in enumerate(options):
            walk((*chosen, i), [k for k in options[j + 1:] if partner[i][k]])

    walk((), list(range(len(laws))))
    return {"by_size": dict(counts), "binding_by_size": dict(binding),
            "size_four_degrees_counting_two_shared_slots": [
                {"sorted_degrees": d, "families": n} for d, n in sorted(fours.items())],
            "largest_example": representatives[max(representatives)],
            "largest_example_literal_image": full_image(representatives[max(representatives)])}


def all_sizes(laws):
    # Pack a polynomial in one integer. Each coefficient is at most 2^27.
    width = 28
    families = {ZERO_MASK: 1}
    for law in laws:
        previous = families
        families = dict(previous)
        for remaining, coefficients in previous.items():
            mask = remaining & PERMITS_ZERO[law]
            families[mask] = families.get(mask, 0) + (coefficients << width)
    packed = families.get(0, 0)
    by_size = {k: (packed >> (k * width)) & ((1 << width) - 1) for k in range(len(laws) + 1)}
    total = sum(families.values())
    assert all((total >> (k * width)) & ((1 << width) - 1) == comb(len(laws), k)
               for k in range(len(laws) + 1))
    return {"examined": 2 ** len(laws), "binding_by_size": by_size}


def held(family):
    return sum(len({l[g] for l in family}) for g in range(3))


def small_sizes(laws, max_size):
    counts, minimal = Counter(), Counter()
    representatives = {}
    four_parity = Counter()
    four_signed_nonbinding = 0
    for size in range(4, min(max_size, len(laws)) + 1):
        for family in combinations(laws, size):
            if top_zero(family):
                if size == 4 and any(sum(a == b for a, b in zip(x, y)) == 1
                                     for x, y in combinations(family, 2)):
                    four_signed_nonbinding += 1
                continue
            key = size, held(family)
            counts[key] += 1
            if size == 4:
                pair_shares = sorted(sum(a == b for a, b in zip(x, y)) for x, y in combinations(family, 2))
                four_parity[tuple(pair_shares)] += 1
            if all(top_zero(family[:i] + family[i + 1:]) for i in range(size)):
                minimal[key] += 1
                representatives.setdefault(key, family)
    rows = [{"laws": k[0], "held": k[1], "binding": counts[k], "minimal": minimal[k]}
            for k in sorted(counts)]
    choices = [
        {"laws": k[0], "held": k[1], "crossings": family,
         "literal_image": full_image(family),
         "top_zero_counts_after_each_deletion": [top_zero(family[:i] + family[i + 1:]).bit_count()
                                                  for i in range(len(family))]}
        for k, family in sorted(representatives.items())
    ]
    return {"counts": rows, "minimal_examples": choices,
            "four_law_binding_pair_agreements": [
                {"six_pair_agreements": k, "families": n} for k, n in four_parity.items()],
            "four_law_sets_with_sign_allowing_equal_top": four_signed_nonbinding}


def literal_rosters():
    """Compare subset searches to all 280 full partitions of nine disjoint lower blocks."""
    cases = {
        "four-law parity": [(0, 3, 6), (0, 4, 7), (1, 3, 7), (1, 4, 6)],
        "four, sign-free": [(0, 3, 6), (0, 3, 7), (1, 4, 8), (1, 5, 8)],
        "six laws, seven held slots": [(0, 3, 6), (0, 3, 7), (0, 4, 6),
                                       (0, 4, 7), (1, 3, 6), (2, 4, 7)],
        "disjoint triples and repeated pairs": [(0, 3, 6), (1, 4, 7), (2, 5, 8),
                                                (0, 3, 7), (0, 3, 8), (0, 4, 7)],
        "three laws with conflicting group assignments": [(0, 1, 2), (0, 1, 3), (0, 2, 3)],
    }
    result = {}
    for name, laws in cases.items():
        catalog = {}
        partitions = 0
        for other in combinations(range(1, 9), 2):
            a = (0, *other)
            rest = sorted(set(range(9)).difference(a))
            for more in combinations(rest[1:], 2):
                b = (rest[0], *more)
                c = tuple(sorted(set(rest).difference(b)))
                partitions += 1
                slots = {block: (g, s) for g, grp in enumerate((a, b, c)) for s, block in enumerate(grp)}
                crossing = {}
                for i, law in enumerate(laws):
                    readings = sorted(slots[v] for v in law)
                    if [g for g, s in readings] == [0, 1, 2]:
                        crossing[i] = tuple(s for g, s in readings)
                for size in range(1, len(crossing) + 1):
                    for subset in combinations(crossing, size):
                        binds = not top_zero(crossing[i] for i in subset)
                        catalog[subset] = catalog.get(subset, False) or binds
        assert partitions == 280
        expected_bound, with_sign, without_sign = Counter(), Counter(), Counter()
        for f, binds in catalog.items():
            if binds:
                expected_bound[len(f)] += 1
            has_sign = any(len(set(laws[i]).intersection(laws[j])) == 1 for i, j in combinations(f, 2))
            (with_sign if has_sign else without_sign)[len(f)] += 1
        stage = [tuple(7 << (3 * b) for b in law) for law in laws]
        count = count_stage(stage)
        assert dict(expected_bound) == count["binding_families_by_size"], name
        assert dict(with_sign) == count["compatible_families_with_sign_by_size"], name
        assert {k: n for k, n in count["compatible_families_without_sign_by_size"].items() if n} == without_sign, name
        result[name] = {"partitions": partitions, "with_sign": dict(with_sign),
                        "without_sign": dict(without_sign), "binding": dict(expected_bound)}
    return result


def few_sign_slots(laws):
    """Group and slot permutations identify masks with the same three occupancy counts."""
    lookup = [[0] * len(laws) for _ in laws]
    for j, t in enumerate(laws):
        for i, s in enumerate(laws[:j]):
            places = [3 * g + x for g, (x, y) in enumerate(zip(t, s)) if x == y]
            if len(places) == 1:
                lookup[i][j] = lookup[j][i] = 1 << places[0]
    shapes = [(0, 0, 0), (1, 0, 0), (2, 0, 0), (1, 1, 0),
              (3, 0, 0), (2, 1, 0), (1, 1, 1)]
    out = []
    for shape in shapes:
        allowed = sum(1 << (3 * g + j) for g, used in enumerate(shape) for j in range(used))
        totals = Counter()
        example = None

        def extend(chosen, candidates, sign_mask, zero):
            nonlocal example
            if sign_mask == allowed:
                totals["all"] += 1
                if not zero:
                    totals["binding"] += 1
                    if example is None:
                        example = [laws[i] for i in chosen]
            for k, j in enumerate(candidates):
                new = sign_mask
                for i in chosen:
                    new |= lookup[i][j]
                tail = [i for i in candidates[k + 1:] if not (lookup[j][i] & ~allowed)]
                extend((*chosen, j), tail, new, zero & PERMITS_ZERO[laws[j]])

        extend((), list(range(len(laws))), 0, ZERO_MASK)
        copies = len(set(permutations(shape))) * prod(comb(3, used) for used in shape)
        out.append({"exact_sign_slots_per_group_up_to_permutation": shape,
                    "equivalent_masks_on_full_roster": copies,
                    "families_per_representative_mask": totals["all"],
                    "binding_per_representative_mask": totals["binding"], "binding_example": example})
    return out


def canonical_readings():
    """Give the canonical checker the crossing laws and the three majority definitions."""
    groups = [tuple(f"{name}{i}" for i in range(3)) for name in ("a", "b", "c")]
    tops = ("A", "B", "k")
    definitions = []
    for group, top in zip(groups, tops):
        for a, b in combinations(group, 2):
            definitions.extend((f"~{a} ~{b} {top}", f"{a} {b} ~{top}"))
    cases = {
        "four, sign-free": [(0, 0, 0), (0, 0, 1), (1, 1, 2), (1, 2, 2)],
        "four, binding": [(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0)],
        "six, two sign-bearing slots": [(a, i, i) for a in (0, 1) for i in range(3)],
    }
    checked = {}
    for name, family in cases.items():
        clauses = list(definitions)
        for law in family:
            columns = [g[i] for g, i in zip(groups, law)]
            clauses.extend((" ".join(columns), " ".join("~" + c for c in columns)))
        env = dict(os.environ, PYTHONPATH=str(HERE.parents[2] / "tools"))
        call = subprocess.run(
            [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", "; ".join(clauses),
             "--loops", "A", "B", "--contact", "k", "--witnesses", *sum(groups, ()), "--json"],
            env=env, capture_output=True, text=True, check=True)
        verdict = json.loads(call.stdout)
        assert verdict["allowed"] == full_image(family), name
        assert verdict["is_knot"] == (not top_zero(family)), name
        checked[name] = {k: verdict[k] for k in ("allowed", "is_knot", "binding", "invisible_in_parts", "coexistence")}
    return checked


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("--laws", type=int, default=27)
    p.add_argument("--through", type=int, default=6)
    args = p.parse_args()
    t0 = perf_counter()
    laws = SLOTS[:args.laws]
    results = {"laws": len(laws), "sign_free": sign_free(laws), "literal_grouping_controls": literal_rosters(),
               "all": all_sizes(laws), "small": small_sizes(laws, args.through)}
    results["families_with_at_most_three_sign_slots"] = few_sign_slots(laws)
    results["canonical_checks"] = canonical_readings()
    if len(laws) == 27:
        signs = results["sign_free"]
        assert signs["by_size"] == {0: 1, 1: 27, 2: 189, 3: 387, 4: 162}
        assert not signs["binding_by_size"]
        assert signs["size_four_degrees_counting_two_shared_slots"] == [
            {"sorted_degrees": (1, 1, 1, 1), "families": 162}]
        assert results["all"]["binding_by_size"][4] == 54
    results["wall_seconds"] = round(perf_counter() - t0, 4)
    args.output.write_text(json.dumps(results, indent=2) + "\n")
    print(args.output, results["wall_seconds"], "s")


if __name__ == "__main__":
    main()
