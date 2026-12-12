"""Exact census of signed four-place tables and literal matching controls."""

import argparse
import json
import sys
from collections import Counter
from itertools import combinations, permutations, product
from pathlib import Path
from subprocess import run


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "COLOURED-COUNTS-20261211-001" / "controls"))
from incidence import bipartite, checked_insert, closed_checks, color_counts, components, seed


COLORS = tuple(range(4))
WORDS = tuple(range(16))
FULL = (1 << len(WORDS)) - 1
LOW = tuple(sum(1 << w for w in WORDS if not (w >> c & 1)) for c in COLORS)
PLACE_SETS = tuple(i for width in (1, 2) for i in combinations(COLORS, width))


def bit_mask(predicate):
    return sum(1 << w for w in WORDS if predicate(w))


AFFINE = tuple(bit_mask(lambda w: (a & w).bit_count() % 2 != b) for a, b in product(WORDS, range(2)))
EVEN = bit_mask(lambda w: w.bit_count() % 2 == 0)
ODD_AND_CONSTANTS = bit_mask(lambda w: w.bit_count() % 2 == 1 or w in (0, 15))
REPRESENTATIVES = {
    "even_positive": (EVEN, 0),
    "even_pair_phase": (EVEN, EVEN & bit_mask(lambda w: w & 3 == 3)),
    "even_half_weight_phase": (EVEN, bit_mask(lambda w: w.bit_count() == 2)),
    "odd_constants_opposite": (ODD_AND_CONSTANTS, 1 << 15),
}


def supported(missing):
    # K2 tests each pair of words related by flipping one bit. K1 excludes
    # missing=0. K3 follows from K2 and is also checked by the choice of range.
    return all(not (missing & (missing >> (1 << c)) & LOW[c]) for c in COLORS)


def subsets(mask):
    yield mask
    small = mask
    while small:
        small = (small - 1) & mask
        yield small


def rename_maps():
    for order, flip in product(permutations(COLORS), WORDS):
        yield tuple(1 << (flip ^ sum(((w >> c) & 1) << order[c] for c in COLORS)) for w in WORDS)


def rename(mask, mapping):
    answer = 0
    while mask:
        b = mask & -mask
        answer |= mapping[b.bit_length() - 1]
        mask ^= b
    return answer


def basis(support):
    by_pivot = {}
    for row in (a & support for a in AFFINE):
        while row:
            i = row.bit_length() - 1
            if i not in by_pivot:
                by_pivot[i] = row
                break
            row ^= by_pivot[i]
    free = support ^ sum(1 << i for i in by_pivot)
    assert len({a & support for a in AFFINE}) == 1 << len(by_pivot)
    return free, tuple(by_pivot[i] for i in sorted(by_pivot, reverse=True))


def normalized(negative, rows):
    for row in rows:
        if negative & (1 << (row.bit_length() - 1)):
            negative ^= row
    return negative


def table(support, negative):
    return tuple(1 - 2 * int(bool(negative & 1 << w)) if support & 1 << w else 0 for w in WORDS)


def coordinates(group):
    return tuple(w for w in WORDS if all(not (w >> c & 1) for c in COLORS if c not in group))


def prepare(places):
    other = tuple(c for c in COLORS if c not in places)
    rows, cols = coordinates(places), coordinates(other)
    layout = tuple(tuple(a | b for b in cols) for a in rows)
    traces = tuple((c, tuple((b, b | (1 << j)) for b in range(len(cols)) if not b >> j & 1))
                   for j, c in enumerate(other))
    return layout, traces


LAYOUTS = {places: prepare(places) for places in PLACE_SETS}


def gram(u, v):
    return sum(a * b for a, b in zip(u, v))


def inside(f, af, traces):
    """The upper half of the symmetric 2-by-2 exposed table."""
    return tuple(sum(u[a[i]] * v[a[j]] for a in traces for u, v in zip(f, af))
                 for i, j in ((0, 0), (0, 1), (1, 1)))


def trace(a, b):
    return a[0] * b[0] + 2 * a[1] * b[1] + a[2] * b[2]


def placements(values, place_sets=PLACE_SETS):
    for places in place_sets:
        layout, traces = LAYOUTS[places]
        f = tuple(tuple(values[w] for w in row) for row in layout)
        a = tuple(tuple(gram(x, y) for y in f) for x in f)
        af = tuple(tuple(gram(row, column) for column in zip(*f)) for row in a)
        for c, pairs in traces:
            c0 = inside(f, f, pairs)
            c1 = inside(f, af, pairs)
            c2 = inside(af, af, pairs)
            one_side = trace(c2, c0)
            separate = trace(c1, c1)
            assert one_side >= separate
            yield places, c, one_side, separate


def norm_gap(values, places, c):
    """Independent integer computation of twice the gap as a squared norm."""
    layout, traces = LAYOUTS[places]
    f = tuple(tuple(values[w] for w in row) for row in layout)
    a = tuple(tuple(gram(x, y) for y in f) for x in f)
    pairs = dict(traces)[c]
    accum = 0
    for b, d in product(pairs, repeat=2):
        m = tuple(tuple(sum(x[i] * y[j] for i, j in zip(b, d)) for y in f) for x in f)
        for i, j in product(range(len(f)), repeat=2):
            am = gram(a[i], (r[j] for r in m))
            ma = gram(m[i], (r[j] for r in a))
            accum += (am - ma) ** 2
    return accum


def expanded_orbit(support, negative, maps):
    orbit = set()
    for mapping in maps:
        s, n = rename(support, mapping), rename(negative, mapping)
        orbit.update((s, n ^ (a & s)) for a in AFFINE)
    return orbit


def describe(support, negative):
    return {"support_mask": support, "negative_mask": negative,
            "coefficients_in_bit_order_0000_1000_through_1111": table(support, negative)}


def census(pilot):
    support_set = {FULL ^ m for m in range(1, FULL) if supported(m)}
    supports_by_size = Counter(s.bit_count() for s in support_set)
    maps = tuple(rename_maps())
    assert len(set(maps)) == 384
    support_remaining = support_set.copy()
    passed = []
    near_misses = {}
    paired_mismatch = Counter()
    orbit_size_histogram = Counter()
    support_orbits = []
    limit = 40 if pilot else None
    tests = 0
    literal_placement_count = 0
    while support_remaining and tests != limit:
        support = min(support_remaining)
        mapped = [(rename(support, mapping), mapping) for mapping in maps]
        support_orbit = {s for s, _ in mapped}
        assert support_orbit <= support_remaining
        support_remaining -= support_orbit
        stabilizer = [g for s, g in mapped if s == support]
        assert len(support_orbit) * len(stabilizer) == len(maps)
        free, rows = basis(support)
        free_signs = set(subsets(free))
        gauge = 1 << len(rows)
        orbit_count = 0
        while free_signs and tests != limit:
            negative = min(free_signs)
            permuted = {normalized(rename(negative, g), rows) for g in stabilizer}
            assert permuted <= free_signs
            free_signs -= permuted
            weight = len(support_orbit) * gauge * len(permuted)
            values = table(support, negative)
            verified = tuple(placements(values))
            assert len(verified) == 24
            literal_placement_count += len(verified)
            failed = [v for v in verified if v[-2] != v[-1]]
            fail_single = sum(len(v[0]) == 1 for v in failed)
            fail_pair = len(failed) - fail_single
            paired_mismatch[fail_single, fail_pair] += weight
            orbit_size_histogram[weight] += 1
            orbit_count += 1
            tests += 1
            if failed:
                if fail_single == 0:
                    near_misses.setdefault("pair_failure_witness", (support, negative, failed[0]))
                if fail_pair == 0:
                    near_misses.setdefault("single_failure_witness", (support, negative, failed[0]))
            else:
                passed.append((support, negative, weight))
        support_orbits.append({"representative": support, "support_size": support.bit_count(),
                               "distinct_supports": len(support_orbit), "affine_gauge_size": gauge,
                               "stabilizer_size": len(stabilizer), "sign_orbits_checked": orbit_count})
    total = sum(count * (1 << k) for k, count in supports_by_size.items())
    covered = sum(paired_mismatch.values())
    data = {"support_count": len(support_set), "support_counts_by_size": dict(sorted(supports_by_size.items())),
            "K1_K2_K3_signed_count": total, "signed_tables_represented": covered,
            "support_orbits": support_orbits, "signed_orbits_checked": tests,
            "orbit_size_histogram": dict(sorted(orbit_size_histogram.items())),
            "literal_integer_placements_on_representatives": literal_placement_count,
            "counts_by_number_of_failed_single_and_pair_placements": [
                [a, b, count] for (a, b), count in sorted(paired_mismatch.items())],
            "single_survivors": sum(n for (a, _), n in paired_mismatch.items() if a == 0),
            "pair_survivors": sum(n for (_, b), n in paired_mismatch.items() if b == 0),
            "combined_survivors": paired_mismatch[0, 0]}
    if not pilot:
        assert len(support_remaining) == 0 and covered == total
        assert sum(x["distinct_supports"] for x in support_orbits) == len(support_set)
        assert sum(size * count for size, count in orbit_size_histogram.items()) == total
        single_failed = sum(a * count for (a, _), count in paired_mismatch.items())
        pair_failed = sum(b * count for (_, b), count in paired_mismatch.items())
        assert single_failed % 12 == pair_failed % 12 == 0
        data["signed_tables_failing_one_fixed_comparison"] = {"single": single_failed // 12, "pair": pair_failed // 12}
        data["raw_recheck_placements_on_every_survivor"] = 0
        survivors = {}
        raw = set()
        predicted = {name: expanded_orbit(*rep, maps) for name, rep in REPRESENTATIVES.items()}
        for support, negative, weight in passed:
            expanded = expanded_orbit(support, negative, maps)
            assert len(expanded) == weight and expanded.isdisjoint(raw)
            raw |= expanded
            matched = [name for name, orbit in predicted.items() if orbit == expanded]
            name = matched[0] if matched else f"additional_orbit_{len(survivors)}"
            survivors[name] = {"raw_orbit_size": weight,
                               "support_count": len({s for s, _ in expanded}),
                               "raw_signings_per_support": len({n for s, n in expanded if s == support}),
                               "canonical": describe(support, negative),
                               "representative": describe(*REPRESENTATIVES.get(name, (support, negative)))}
            for s, n in expanded:
                for _, _, left, right in placements(table(s, n)):
                    assert left == right
                    data["raw_recheck_placements_on_every_survivor"] += 1
        assert len(raw) == paired_mismatch[0, 0]
        data["survivor_orbits"] = survivors
        data["expected_survivor_orbits_confirmed"] = set(survivors) == set(REPRESENTATIVES)
        data["witnesses_passing_one_entire_family_of_tests"] = {
            name: describe(s, n) | {"first_failing_placement": v} for name, (s, n, v) in near_misses.items()
        }
    return data, near_misses


def unsigned_projection_check(support):
    labels = [f"x{c}" for c in COLORS]
    clauses = "; ".join(" ".join(f"{'~' if w >> i & 1 else ''}{label}" for i, label in enumerate(labels))
                        for w in WORDS if not (support >> w & 1))
    found = json.loads(run([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", clauses,
                           "--loops", *labels[:3], "--contact", labels[3], "--json"],
                          capture_output=True, text=True, check=True).stdout)
    words = {"".join(str(w >> i & 1) for i in COLORS) for w in WORDS if support >> w & 1}
    assert set(found["allowed"]) == words
    verdict = [found[key] for key in ("binding", "loss_on_erasure", "coexistence")]
    assert verdict == [True, True, True]
    return verdict


def at_base(c):
    return checked_insert(seed(4), set(COLORS) - {c}, {c: 0})


def build_matched(places, c):
    init = at_base(c)
    shared = set(COLORS) - set(places)
    left = checked_insert(init, shared, dict.fromkeys(places, 0))
    together = checked_insert(left, shared, dict.fromkeys(places, 0))
    split = checked_insert(left, shared, dict.fromkeys(places, 2))
    assert color_counts(together) == color_counts(split)
    for g in (together, split):
        assert all(chi == 2 and orientable for _, _, chi, orientable in closed_checks(g))
    return together, split


def literal(graph, cases):
    m = len(graph[0])
    names = [(u, v, 1 << c) for c, match in enumerate(graph) for u, v in enumerate(match) if u < v]
    assert len(names) == 2 * m
    allowed = {s: [0] * m for s, _ in cases.values()}
    counts = Counter()
    unsigned = Counter()
    rows = [0] * m
    for k in range(1 << len(names)):
        if k:
            u, v, bit = names[(k & -k).bit_length() - 1]
            rows[u] ^= bit
            rows[v] ^= bit
        present, odd = 0, 0
        for row in rows:
            present |= 1 << row
            odd ^= 1 << row
        for support, projections in allowed.items():
            if not present & ~support:
                for i, row in enumerate(rows):
                    projections[i] |= 1 << row
        for name, (s, n) in cases.items():
            if not present & ~s:
                unsigned[name] += 1
                counts[name] += 1 - 2 * ((odd & n).bit_count() % 2)
    return {"physical_names": len(names), "signed_counts": dict(counts), "unsigned_counts": dict(unsigned),
            "local_supports_at_all_knots": allowed}


def flat_triangle_read(graph):
    """Literal transformed rows of the flat representative, with residual signs."""
    m = len(graph[0])
    b_groups = components(graph, (1,))
    c_groups = components(graph, (2, 3))
    phase_counts = [0, 0]
    for row in product(range(2), repeat=len(b_groups) + len(c_groups)):
        b = {v: bit for part, bit in zip(b_groups, row) for v in part}
        c = {v: bit for part, bit in zip(c_groups, row[len(b_groups):]) for v in part}
        d = {v: b[v] ^ c[v] for v in range(m)}
        if all(d[u] == d[v] for u, v in enumerate(graph[0])):
            phase_counts[sum(b[v] * d[v] for v in range(m)) % 2] += 1
    v0 = len(components(graph, (1, 2, 3)))
    v1 = len(components(graph, (0, 2, 3)))
    g01 = len(components(graph, (0, 1)))
    return {"factor_from_color_0_names": 1 << (m // 2), "residual_positive_and_negative": phase_counts,
            "triangle_complex_vertex_count": v0 + v1 + g01}


def physical_controls(pilot, near_misses):
    cases = REPRESENTATIVES | {"odd_constants_unsigned_negative_control": (ODD_AND_CONSTANTS, 0)}
    checked = {}
    nonbipartite = ((1, 0, 3, 2), (2, 3, 0, 1), (3, 2, 1, 0), (1, 0, 3, 2))
    residual_negative = (*nonbipartite[:3], nonbipartite[2])
    for label, graph in {"two_knot_seed": seed(4), "four_knot_preparation": at_base(1),
                         "four_knot_nonbipartite_matching": nonbipartite,
                         "four_knot_negative_residual_matching": residual_negative}.items():
        m = len(graph[0])
        sample = literal(graph, cases)
        for support in (EVEN, ODD_AND_CONSTANTS):
            assert sample["local_supports_at_all_knots"][support] == [support] * m
        assert sample["signed_counts"]["even_positive"] == 2 ** (m + 1)
        assert sample["signed_counts"]["even_half_weight_phase"] == (2 ** (m + 1) if bipartite(graph) else 0)
        assert sample["signed_counts"]["odd_constants_opposite"] == 2 * 5 ** (m // 2)
        flat = flat_triangle_read(graph)
        good, bad = flat["residual_positive_and_negative"]
        assert flat["factor_from_color_0_names"] * (good - bad) == sample["signed_counts"]["even_pair_phase"]
        checked[label] = sample | {"bipartite": bipartite(graph), "color_matchings": graph,
                                   "closed_checks": closed_checks(graph), "transformed_flat_reading": flat}
    assert not bipartite(nonbipartite)
    assert checked["four_knot_negative_residual_matching"]["transformed_flat_reading"][
        "residual_positive_and_negative"] == [4, 4]
    checked["knotlab_local_K1_K2_K3"] = {s: unsigned_projection_check(s) for s in (EVEN, ODD_AND_CONSTANTS)}
    if pilot:
        return checked
    settings = {((0,), 1), ((0, 1), 2)}
    for name, (s, n, placement) in near_misses.items():
        cases[name] = (s, n)
        settings.add(placement[:2])
    checked["eight_knot_matched"] = []
    for places, c in sorted(settings):
        graphs = build_matched(places, c)
        results = [literal(g, cases) for g in graphs]
        for name, role in cases.items():
            values = table(*role)
            one, two = next((one, two) for i, j, one, two in placements(values, (places,)) if j == c)
            assert (one, two) == tuple(read["signed_counts"][name] for read in results)
            assert norm_gap(values, places, c) == 2 * (one - two)
        for read in results:
            for support in (EVEN, ODD_AND_CONSTANTS):
                assert read["local_supports_at_all_knots"][support] == [support] * 8
        for graph, read in zip(graphs, results):
            flat = flat_triangle_read(graph)
            good, bad = flat["residual_positive_and_negative"]
            assert bad == 0 and good == 1 << (flat["triangle_complex_vertex_count"] - 1)
            assert flat["factor_from_color_0_names"] * good == read["signed_counts"]["even_pair_phase"]
            read["transformed_flat_reading"] = flat
        checked["eight_knot_matched"].append({"insertion_places": places, "first_place": c,
                                             "common_color_component_counts": color_counts(graphs[0]),
                                             "literal_results": results, "color_matchings": graphs})
    return checked


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--pilot", action="store_true")
    options = p.parse_args()
    counts, witnesses = census(options.pilot)
    print(json.dumps({"census": counts, "physical_controls": physical_controls(options.pilot, witnesses)}, indent=2))
