"""Enumerate the odd rosters and read only their anonymous comparisons."""

import argparse
import hashlib
import json
import random
from collections import Counter, defaultdict
from itertools import combinations
from math import gcd, isqrt
from pathlib import Path
from time import monotonic

from pysat.solvers import Solver


STEPS = {61: (1, 2, 11, 22), 73: (1, 2, 19, 27), 193: (1, 2, 31, 54, 65, 81)}
EXPECTED_CLASSES = {61: 1, 73: 5, 193: 1}


def normalize(word, p):
    return word ^ ((1 << p) - 1) if word & 1 else word


def shift(word, steps, p):
    return ((word << steps) | (word >> (p - steps))) & ((1 << p) - 1)


def progression_knots(p):
    return sorted({tuple(sorted((x, (x + s) % p, (x + 2 * s) % p))) for x in range(p) for s in STEPS[p]})


def clauses(rows):
    return [tuple(sign * (n + 1) for n in row) for row in rows for sign in (1, -1)]


def word_model(solver):
    return sum((1 << (literal - 1)) for literal in solver.get_model() if literal > 0)


def block(word, p):
    return tuple(-(i + 1) if word & (1 << i) else i + 1 for i in range(p))


def roster(p, check_individual):
    begin = monotonic()
    raw = progression_knots(p)
    body = clauses(raw)
    found = set()
    seeds = []
    with Solver(name="glucose4", bootstrap_with=[(-1,), *body]) as solver:
        while solver.solve():
            anchor = word_model(solver)
            orbit = {normalize(shift(anchor, s, p), p) for s in range(p)}
            assert len(orbit) == p and found.isdisjoint(orbit)
            found.update(orbit)
            seeds.append(min(orbit))
            for word in sorted(orbit):
                solver.add_clause(block(word, p))
    assert len(seeds) == EXPECTED_CLASSES[p]
    all_bits = (1 << p) - 1
    for w in found:
        for a, b, c in raw:
            pattern = tuple((w >> i) & 1 for i in (a, b, c))
            assert 0 < sum(pattern) < 3
        assert all(normalize(w ^ (1 << i), p) not in found for i in range(p))

    separate = None
    if check_individual:
        begin_single = monotonic()
        individuals = set()
        with Solver(name="cadical153", bootstrap_with=body) as solver:
            while solver.solve(assumptions=[-1]):
                word = word_model(solver)
                assert word not in individuals
                individuals.add(word)
                solver.add_clause(block(word, p))
        assert individuals == found
        separate = round(monotonic() - begin_single, 6)

    # Supply indexed representatives only to the translation controls, not to any recognizer.
    seeds.sort()
    words = tuple(normalize(shift(word, s, p), p) for word in seeds for s in range(p))
    assert set(words) == found and all((word ^ all_bits) not in found for word in found)
    digest = hashlib.sha256("\n".join(format(w, f"0{p}b") for w in sorted(found)).encode()).hexdigest()
    return words, {"physical_knots": len(raw), "classes": len(seeds), "paired_alternatives": len(words),
                   "finite_words": 2 * len(words), "class_seed_low_bit_is_position_zero": [format(s, 'x') for s in seeds],
                   "roster_sha256": digest, "second_model_at_a_time_seconds": separate,
                   "enumeration_seconds": round(monotonic() - begin, 6)}


def distances(words, p):
    def smaller(first, second):
        disagreements = (first ^ second).bit_count()
        return min(disagreements, p - disagreements)

    return tuple(tuple(smaller(first, second) for second in words) for first in words)


def adjacency(distance, threshold):
    return tuple(sum(1 << j for j, d in enumerate(row) if i != j and d <= threshold)
                 for i, row in enumerate(distance))


def edge(adj, first, second):
    return (adj[first] >> second) & 1


def neighbors(adj, vertex):
    remaining = adj[vertex]
    while remaining:
        low = remaining & -remaining
        yield low.bit_length() - 1
        remaining ^= low


def labels(keys):
    palette = {key: i for i, key in enumerate(sorted(set(keys)))}
    return tuple(palette[key] for key in keys)


def groups(colors):
    blocks = defaultdict(list)
    for vertex, color in enumerate(colors):
        blocks[color].append(vertex)
    return tuple(tuple(blocks[color]) for color in sorted(blocks))


def counts(colors):
    return sorted(map(len, groups(colors)))


def refinement(adj, initial):
    colors = initial
    trace = []
    while True:
        before = groups(colors)
        masks = tuple(sum(1 << v for v in block) for block in before)
        new = labels(tuple((color, *((adj[v] & mask).bit_count() for mask in masks))
                           for v, color in enumerate(colors)))
        if len(set(new)) == len(before):
            return new, trace
        trace.append(counts(new))
        colors = new


def histogram(values):
    return tuple(sorted(Counter(values).items()))


def common_counts(adj):
    return tuple(tuple((left & right).bit_count() for right in adj) for left in adj)


def node_colors(adj, common):
    by_degree = labels(tuple(row.bit_count() for row in adj))
    degree_final, degree_steps = refinement(adj, by_degree)
    signatures = []
    for v, row in enumerate(common):
        signatures.append((by_degree[v], histogram(row[w] for w in neighbors(adj, v)),
                           histogram(row[w] for w in range(len(adj)) if w != v and not edge(adj, v, w))))
    by_common = labels(tuple(signatures))
    common_final, common_steps = refinement(adj, by_common)
    return {"degree": by_degree, "degree_refined": degree_final,
            "common_counts": by_common, "common_refined": common_final}, (degree_steps, common_steps)


def pair_reading(adj, core, common, final_colors):
    candidates = (("adjacency", {edge(adj, x, y) for x, y in combinations(core, 2)}),
                  ("number_of_common_neighbors", {common[x][y] for x, y in combinations(core, 2)}))
    for name, values in candidates:
        if len(values) > 1:
            return name, sorted(values)
    masks = tuple(sum(1 << v for v in block) for block in groups(final_colors))
    values = {tuple((adj[x] & adj[y] & mask).bit_count() for mask in masks) for x, y in combinations(core, 2)}
    return ("common_neighbor_counts_by_color", sorted(values)) if len(values) > 1 else (None, [])


def anchors(adj, common, color, core_by_label, use_common):
    fixed = {v: i for i, v in enumerate(core_by_label)}
    if use_common:
        initial = labels(tuple((0, fixed[v]) if v in fixed else (1, color[v], *(common[v][w] for w in core_by_label))
                               for v in range(len(adj))))
    else:
        initial = labels(tuple((0, fixed[v]) if v in fixed else (1, color[v]) for v in range(len(adj))))
    return refinement(adj, initial)


def check_core(adj, common, core, source, final_colors):
    read, values = pair_reading(adj, core, common, final_colors)
    core_mask = sum(1 << v for v in core)
    outside = tuple(v for v in range(len(adj)) if not core_mask & (1 << v))
    patterns = {adj[v] & core_mask for v in outside}
    count_profiles = {tuple(common[v][w] for w in core) for v in outside}
    frozen, steps = anchors(adj, common, final_colors, core, False)
    if len(set(frozen)) == len(adj):
        improved = None
        count_steps = []
    else:
        improved, count_steps = anchors(adj, common, final_colors, core, True)
    faithful = len(set(frozen if improved is None else improved)) == len(adj)
    return {"found_by": source, "representative": core[0], "induced_binary_degree": (adj[core[0]] & core_mask).bit_count(),
            "core_pair_reading": read, "core_pair_reading_values": values,
            "outside_binary_profiles": len(patterns), "outside_common_count_profiles": len(count_profiles),
            "outside_profiles_to_cover": len(outside), "singleton_colors_after_anchoring": counts(frozen).count(1),
            "anchor_refinement_color_counts": [len(x) for x in steps],
            "common_anchor_refinement_color_counts": [len(x) for x in count_steps],
            "pointwise_fix_certified": faithful, "successful": bool(read) and faithful}


def permutation_preserves(adj, perm):
    return all(edge(adj, v, w) == edge(adj, perm[v], perm[w]) for v, w in combinations(range(len(adj)), 2))


def block_shift(p, n, blocks=None):
    return tuple((v // p) * p + ((v + 1) % p) if blocks is None or v // p in blocks else v for v in range(n))


def failure_witness(adj, p):
    n = len(adj)
    shift_all = block_shift(p, n)

    def breaks_group(perm):
        mapped_shift = perm[shift_all[0]] % p - perm[0] % p
        return perm[shift_all[0]] // p != perm[0] // p or any(
            perm[shift_all[v]] // p != perm[v] // p or (perm[shift_all[v]] - perm[v]) % p != mapped_shift % p
            for v in range(n))

    # A twin transposition preserves the binary observation. It need not preserve the designated translations.
    for a, b in combinations(range(n), 2):
        if (adj[a] ^ adj[b]) & ~(1 << a | 1 << b) == 0:
            candidate = tuple(b if v == a else a if v == b else v for v in range(n))
            if breaks_group(candidate):
                assert permutation_preserves(adj, candidate)
                return {"kind": "swap_twins", "vertices": (a, b)}
    if n > p:
        for block in range(n // p):
            perm = tuple(p * block + (-v % p) if v // p == block else v for v in range(n))
            if permutation_preserves(adj, perm) and breaks_group(perm):
                return {"kind": "reverse_only_one_constructed_orbit", "orbit": block}
    return None


def observe(adj, p):
    common = common_counts(adj)
    colors_by, refinement_steps = node_colors(adj, common)
    final = colors_by["common_refined"]
    already = set()
    cores = []
    eligible = []
    for method, colors in colors_by.items():
        for vertices in groups(colors):
            if len(vertices) == p and vertices not in already:
                already.add(vertices)
                row = check_core(adj, common, vertices, method, final)
                cores.append(row)
                if row["successful"]:
                    eligible.append(vertices)
    return {"edge_count": sum(row.bit_count() for row in adj) // 2,
            "degree_histogram": histogram(row.bit_count() for row in adj),
            "partition_sizes": {method: counts(c) for method, c in colors_by.items()},
            "gcd_of_stable_class_sizes": gcd(*counts(final)),
            "new_refinement_counts": [[len(step) for step in trace] for trace in refinement_steps],
            "prime_blocks_tested": len(cores), "certified_blocks": len(eligible),
            "tests": cores}, (eligible[0] if eligible else None), (common, final)


def affine_action(p, core, pair_colors, extend):
    """Enumerate maps of the form x -> ax on the distinguished orbit, then test extension."""
    ordered = tuple(sorted(core))
    assert ordered[0] % p == 0 and all(ordered[s] == ordered[0] + s for s in range(p))
    out = []
    candidates = []
    for a in range(1, p):
        if any(pair_colors(ordered[0], ordered[s]) != pair_colors(ordered[0], ordered[(s * a) % p])
               for s in range(1, p)):
            continue
        candidates.append(a)
        target = tuple(ordered[(s * a) % p] for s in range(p))
        perm = extend(ordered, target)
        if perm is not None:
            assert all(perm[(v // p) * p + (v + 1) % p] == (perm[v] // p) * p + (perm[v] + a) % p
                       for v in range(len(perm)))
            out.append({"multiplier": a, "action_on_constructed_orbits": [
                {"target_orbit": perm[i] // p, "shift_of_representative": perm[i] % p}
                for i in range(0, len(perm), p)]})
    return candidates, out


def threshold_multipliers(p, adj, core, common, global_colors):
    def extend(before, after):
        original, _ = anchors(adj, common, global_colors, before, True)
        target, _ = anchors(adj, common, global_colors, after, True)
        if len(set(target)) != len(adj):
            return None
        inverse = {key: i for i, key in enumerate(target)}
        perm = tuple(inverse[key] for key in original)
        if tuple(perm[v] for v in before) != after or not permutation_preserves(adj, perm):
            return None
        return perm

    masks = tuple(sum(1 << v for v in block) for block in groups(global_colors))

    def color(a, b):
        return (edge(adj, a, b), tuple((adj[a] & adj[b] & m).bit_count() for m in masks))

    return affine_action(p, core, color, extend)


def two_mark_group(p, adj, core, common, global_colors, affine_extensions):
    """Certify the whole stabilizer of a core vertex without using primeness."""
    size = len(adj)
    origin = core[0]
    targets = tuple(v for v in core if edge(adj, origin, v))
    marked = targets[0]
    original, _ = anchors(adj, common, global_colors, (origin, marked), False)
    assert len(set(original)) == size
    checked = []
    valid = []
    for image in targets:
        refined, steps = anchors(adj, common, global_colors, (origin, image), False)
        assert len(set(refined)) == size
        inverse = {key: v for v, key in enumerate(refined)}
        perm = tuple(inverse[key] for key in original)
        preserves = perm[origin] == origin and perm[marked] == image and permutation_preserves(adj, perm)
        checked.append({"possible_second_image_offset": image - origin, "singleton_colors": size,
                        "refinement_rounds": len(steps), "extends": preserves})
        if preserves:
            valid.append(image - origin)
    assert sorted(valid) == sorted((entry["multiplier"] * (marked - origin)) % p for entry in affine_extensions)
    return {"marked_core_neighbor_offset": marked - origin, "tested_all_core_neighbor_images": checked,
            "origin_stabilizer_order": len(valid), "order_with_transitive_shift": p * len(valid)}


def full_counts(p, distance):
    color = labels(tuple(histogram(row[w] for w in range(len(distance)) if w != v) for v, row in enumerate(distance)))
    size = counts(color)
    core, = (vertices for vertices in groups(color) if len(vertices) == p)
    profiles = {tuple(row[v] for v in core): i for i, row in enumerate(distance)}
    assert len(profiles) == len(distance)
    assert len(set(distance[core[0]][v] for v in core if v != core[0])) > 1

    def extend(before, after):
        matches = dict(zip(after, before))
        projected = []
        for row in distance:
            pattern = tuple(row[matches[v]] for v in core)
            if pattern not in profiles:
                return None
            projected.append(profiles[pattern])
        if len(set(projected)) != len(distance) or any(distance[a][b] != distance[projected[a]][projected[b]]
                                                       for a, b in combinations(range(len(distance)), 2)):
            return None
        return tuple(projected)

    mults, action = affine_action(p, core, lambda a, b: distance[a][b], extend)
    nearest = Counter()
    for v, row in enumerate(distance):
        if v not in core:
            ordered = sorted(row[w] for w in core)
            nearest[ordered[0], ordered.count(ordered[0])] += 1
    return {"histogram_partition_sizes": size, "core_first": core[0], "all_unique_profiles": len(profiles),
            "within_core_distance_counts": histogram(distance[core[0]][w] for w in core if w != core[0]),
            "affine_multipliers_before_extension": mults, "affine_extensions": action,
            "nearest_core_choice_counts": sorted((*shape, amount) for shape, amount in nearest.items())}


def rename_control(words, p, distance, tested, expected_core, seed=20261211):
    rng = random.Random(seed + p)
    shuffled = list(range(len(words)))
    columns = list(range(p))
    rng.shuffle(shuffled)
    rng.shuffle(columns)
    full = (1 << p) - 1
    changes = [rng.randrange(2) for _ in shuffled]
    renamed = tuple(sum(((words[v] >> i) & 1) << j for j, i in enumerate(columns)) ^ (full if flipped else 0)
                    for v, flipped in zip(shuffled, changes))
    new = distances(renamed, p)
    assert all(new[i][j] == distance[v][w] for i, v in enumerate(shuffled) for j, w in enumerate(shuffled))
    control, core, _ = observe(adjacency(new, tested), p)
    assert core is not None and sorted(shuffled[i] for i in core) == list(expected_core)
    return {"seed": seed + p, "complemented_alternatives": sum(changes),
            "all_counts_equal_under_relabeling": True, "threshold_recovered": tested,
            "number_of_recognized_core_blocks": control["certified_blocks"], "recognized_core_labels": sorted(shuffled[i] for i in core)}


def midpoint_control(p, distance, adj, core, action):
    """Certify the alignment defined by the unordered pair of core neighbors."""
    if len(adj) == p:
        return None
    origin = core[0]
    core_set = set(core)
    midpoint = {v: v % p for v in core}
    basepoints = []
    for v in range(len(adj)):
        if v in core_set:
            continue
        selected = [w for w in core if edge(adj, v, w)]
        assert len(selected) == 2
        least = min(distance[v][u] for u in core)
        assert set(selected) == {w for w in core if distance[v][w] == least}
        u, w = selected
        midpoint[v] = ((u + w) * ((p + 1) // 2)) % p
        if v % p == 0:
            basepoints.append({"orbit": v // p, "core_neighbors": selected,
                               "matched_core_vertex": origin + midpoint[v]})
    for v, matched in midpoint.items():
        assert midpoint[(v // p) * p + (v + 1) % p] == (matched + 1) % p
    for entry in action:
        a = entry["multiplier"]
        orbit_data = entry["action_on_constructed_orbits"]
        for v, matched in midpoint.items():
            destination = orbit_data[v // p]
            image = p * destination["target_orbit"] + (a * (v % p) + destination["shift_of_representative"]) % p
            assert midpoint[image] == a * matched % p
    sizes = Counter(midpoint.values())
    assert set(sizes.values()) == {len(adj) // p}
    alignments = [[v for v in sorted(midpoint) if midpoint[v] == x] for x in range(p)]
    assert all({w // p for w in row} == set(range(len(adj) // p)) for row in alignments)
    return {"two_core_neighbors_on_all_outside_vertices": True, "also_two_nearest_in_full_counts": True,
            "outer_orbit_representatives": basepoints, "aligned_at_core_origin": alignments[0],
            "every_phase_has_one_member_per_orbit": True, "translation_and_multiplier_equivariance_checked": True}


def investigate(p, check_individual):
    words, counts_record = roster(p, check_individual)
    distance = distances(words, p)
    common_shift = block_shift(p, len(words))
    assert all(distance[v][w] == distance[common_shift[v]][common_shift[w]] for v, w in combinations(range(len(words)), 2))
    threshold_results = []
    first = None
    for threshold in range(p // 2 + 1):
        adj = adjacency(distance, threshold)
        row, core, invariants = observe(adj, p)
        details = row.pop("tests")
        row["threshold"] = threshold
        if core is None:
            known = failure_witness(adj, p)
            row["judgment"] = "extra_symmetry" if known else "unresolved_by_tests"
            if known is not None:
                row["explicit_failure"] = known
        else:
            assert core == tuple(core[0] + s for s in range(p))
            row["judgment"] = "certified"
            if first is None:
                multiplier_candidates, action = threshold_multipliers(p, adj, core, *invariants)
                first = {"threshold": threshold, "details_for_core_tests": details, "core_first": core[0],
                         "gcd_of_intrinsic_class_sizes": row["gcd_of_stable_class_sizes"],
                         "affine_multipliers_before_extension": multiplier_candidates, "affine_extensions": action,
                         "adjacent_counts_on_core_for_outside_orbits": [
                             sum(edge(adj, i, j) for j in core) for i in range(0, len(adj), p) if i not in core]}
                first["midpoint_alignment"] = midpoint_control(p, distance, adj, core, action)
                first["independent_two_mark_group_certificate"] = two_mark_group(p, adj, core, *invariants, action)
        threshold_results.append(row)
    assert first is not None and first["gcd_of_intrinsic_class_sizes"] == p
    binary_first = first["threshold"]
    inferred = first["gcd_of_intrinsic_class_sizes"]
    assert all(inferred % i for i in range(2, isqrt(inferred) + 1))
    again, recognized, _ = observe(adjacency(distance, binary_first), inferred)
    assert again["certified_blocks"] > 0 and recognized[0] == first["core_first"]
    first["using_period_inferred_from_binary_comparison"] = inferred
    counts_record.update({"p": p, "thresholds": threshold_results, "first_success": first,
                          "full_counts": full_counts(p, distance),
                          "rename_and_sign": rename_control(words, p, distance, binary_first, recognized),
                          "all_shift_edges_checked_via_full_counts": True})
    return counts_record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    start = monotonic()
    sizes = (61,) if args.pilot else (61, 73, 193)
    records = [investigate(p, check_individual=True) for p in sizes]
    lines = Path("/proc/self/status").read_text().splitlines()
    rss = int(next(line.split()[1] for line in lines if line.startswith("VmHWM:")))
    print(json.dumps({"periods": records, "seconds": round(monotonic() - start, 6), "peak_kib": rss}, indent=2))


if __name__ == "__main__":
    main()
