"""Count complete assignments and compare both sampling protocols exactly."""

import argparse
import base64
import hashlib
import importlib.util
import json
import pathlib
import struct
import sys
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, product

from pysat.solvers import Solver

ROOT = pathlib.Path(__file__).resolve().parents[3]
SOURCE = ROOT / "research" / "LIVE-READING-20261211-001" / "census" / "check.py"
SPEC = importlib.util.spec_from_file_location("closed_canonical_reader", SOURCE)
TOOLS = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = TOOLS
SPEC.loader.exec_module(TOOLS)

LEND, REND = tuple(range(4)), tuple(range(4, 8))
FORBIDDEN, PARITY = frozenset((2, 4)), frozenset((0, 2, 4, 6))
FULL_STATES = tuple(range(4))
MATCH_FLOOR, ADJACENT_FLOOR = Fraction(1, 32), Fraction(1, 250)
ONES = [tuple(i for i in range(8) if word >> i & 1) for word in range(256)]


def chain(pairs):
    m = len(pairs)
    hidden = [(100 + 2 * i, 101 + 2 * i) for i in range(m + 1)]
    rows = ((*LEND, *hidden[0]), *[(*hidden[i], *pair, *hidden[i + 1]) for i, pair in enumerate(pairs)],
            (*hidden[-1], *REND))
    cross = (0, 4, *range(8 + 2 * m, 12 + 2 * m))
    return rows, cross


def available(rows):
    counts = Counter(v for row in rows for v in row)
    return tuple(sorted(v for v, n in counts.items() if n == 1))


@cache
def ones_at(width, i):
    stride = 1 << i
    on = ((1 << stride) - 1) << stride
    length = 2 * stride
    while length < 1 << width:
        on |= on << length
        length *= 2
    return on


def complete_counts(rows, visible, forbidden):
    """Mark every named physical assignment, then count over its visible word."""
    hidden = sorted({v for row in rows for v in row} - set(visible))
    variables = (*visible, *hidden)
    n = len(variables)
    full = (1 << (1 << n)) - 1
    valid = full
    masks = {v: ones_at(n, i) for i, v in enumerate(variables)}
    for row in rows:
        weights = [full]
        for v in row:
            yes, no = masks[v], full ^ masks[v]
            weights = [((weights[k] & no) if k < len(weights) else 0)
                       | ((weights[k - 1] & yes) if k else 0) for k in range(len(weights) + 1)]
        valid &= sum(mask for k, mask in enumerate(weights) if k not in forbidden)
    physical = valid.to_bytes((1 << n) // 8, "little")
    boundary = 1 << len(visible)
    counts = [0] * boundary
    for byte, assignment in enumerate(physical):
        start = (byte << 3) & (boundary - 1)
        for i in ONES[assignment]:
            counts[start + i] += 1
    assert sum(counts) == valid.bit_count() and all(c == counts[boundary - i - 1] for i, c in enumerate(counts))
    return counts


def projected_sat(rows, visible, forbidden):
    all_names = sorted({v for row in rows for v in row})
    index = {v: i + 1 for i, v in enumerate(all_names)}
    clauses = [tuple(-index[v] if bit else index[v] for v, bit in zip(row, bits, strict=True))
               for row in rows for bits in product((0, 1), repeat=6) if sum(bits) in forbidden]
    labels = [index[v] for v in visible]
    allowed = bytearray((1 << len(visible)) // 8)
    with Solver(name="minisat22", bootstrap_with=clauses) as solver:
        for word in range(1 << len(visible)):
            fixed = [name if (word >> j) & 1 else -name for j, name in enumerate(labels)]
            if solver.solve(assumptions=fixed):
                allowed[word // 8] |= 1 << (word % 8)
    return int.from_bytes(allowed, "little")


def support_as_int(counts):
    bits = bytearray(len(counts) // 8)
    for w, c in enumerate(counts):
        if c:
            bits[w // 8] |= 1 << (w % 8)
    return int.from_bytes(bits, "little")


def offer_menu(table, visible):
    width = len(visible)
    full = (1 << (1 << width)) - 1
    missing = full ^ table

    def flip(mask, i):
        yes = ones_at(width, i)
        return ((mask & yes) >> (1 << i)) | ((mask & (full ^ yes)) << (1 << i))

    assert table and missing
    first = [flip(missing, i) for i in range(width)]
    assert all(not (m & missing) for m in first)
    return {tuple(sorted((visible[i], visible[j]))) for i, j in combinations(range(width), 2)
            if missing & flip(first[i], j)}


def avoid(k, forbidden):
    return int(k not in forbidden)


def dot(u, v):
    return sum(x * y for x, y in zip(u, v, strict=True))


def apply(matrix, vector):
    return tuple(dot(row, vector) for row in matrix)


def vectors(matrix, v, n):
    values = [v]
    for _ in range(n):
        values.append(apply(matrix, values[-1]))
    return values


def powers(matrix, v, k):
    for _ in range(k):
        v = apply(matrix, v)
    return v


def local_tables(forbidden):
    def interior(s, t, signs):
        return sum((-1) ** sum((visible >> j) & 1 for j in signs)
                   * avoid(s.bit_count() + t.bit_count() + visible.bit_count(), forbidden)
                   for visible in range(4))

    def end(s, signs):
        return sum((-1) ** sum((visible >> j) & 1 for j in signs)
                   * avoid(s.bit_count() + visible.bit_count(), forbidden) for visible in range(16))

    t, d, q = (tuple(tuple(interior(s, u, signs) for u in FULL_STATES) for s in FULL_STATES)
               for signs in ((), (0,), (0, 1)))
    # Each signed product uses two letters. Negating both single-letter
    # observables changes no reported two-letter moment.
    l, g, h = (tuple(end(s, signs) for s in FULL_STATES) for signs in ((), (0,), (0, 1)))
    return t, d, q, l, g, h


def transfer_counts(visible, order, forbidden):
    pos = {v: i for i, v in enumerate(visible)}
    masks = [sum(1 << pos[v] for v in group) for group in (LEND, *order, REND)]
    at_end = [tuple(avoid(k + u.bit_count(), forbidden) for u in FULL_STATES) for k in range(5)]
    at_middle = [tuple(tuple(avoid(k + u.bit_count() + v.bit_count(), forbidden) for v in FULL_STATES)
                       for u in FULL_STATES) for k in range(3)]

    @cache
    def retained(profile):
        left, *center, right = profile
        current = at_end[left]
        for k in center:
            current = apply(at_middle[k], current)
        return dot(current, at_end[right])

    return [retained(tuple((w & mask).bit_count() for mask in masks)) for w in range(1 << len(visible))]


def walsh(counts):
    w = counts[:]
    span = 1
    while span < len(w):
        for start in range(0, len(w), 2 * span):
            for i in range(start, start + span):
                x, y = w[i], w[i + span]
                w[i], w[i + span] = x + y, x - y
        span *= 2
    return w


def signed_products(visible, counts):
    transformed = walsh(counts)
    assert all(transformed[1 << i] == 0 for i in range(len(visible)))
    return {tuple(sorted((visible[i], visible[j]))): transformed[(1 << i) | (1 << j)]
            for i, j in combinations(range(len(visible)), 2)}


def predicted_products(order, tables):
    t, d, q, left, g, h = tables
    m = len(order)
    p = vectors(t, left, m)
    result = {}

    def add(group, other, val):
        for a, b in product(group, other):
            if a != b:
                result[tuple(sorted((a, b)))] = val

    add(LEND, LEND, dot(h, p[m]))
    add(REND, REND, dot(h, p[m]))
    add(LEND, REND, dot(g, powers(t, g, m)))
    for i, pair in enumerate(order):
        add(pair, pair, dot(p[i], apply(q, p[m - 1 - i])))
        add(LEND, pair, dot(g, powers(t, apply(d, p[m - 1 - i]), i)))
        add(pair, REND, dot(p[i], apply(d, powers(t, g, m - 1 - i))))
        for j in range(i + 1, m):
            add(pair, order[j], dot(apply(d, p[i]), powers(t, apply(d, p[m - 1 - j]), j - i - 1)))
    return dot(left, p[m]), result


def recover(visible, signed, total):
    interior = sorted(set(visible) - set(LEND) - set(REND))
    mates = {pair for pair in combinations(interior, 2) if Fraction(signed[pair], total) > MATCH_FLOOR}
    assert sorted(v for pair in mates for v in pair) == interior
    reps = sorted(pair[0] for pair in mates)
    neighbors = {v: set() for v in reps}
    for a, b in combinations(reps, 2):
        if Fraction(signed[(a, b)], total) > ADJACENT_FLOOR:
            neighbors[a].add(b)
            neighbors[b].add(a)

    def nearest(end):
        values = {v: signed[tuple(sorted((end, v)))] for v in reps}
        best, = (v for v, numerator in values.items() if numerator == max(values.values()))
        return best

    start, end = nearest(LEND[0]), nearest(REND[0])
    for named, other, nearest_rep in ((LEND[0], REND[0], start), (REND[0], LEND[0], end)):
        connected = {v for v in (*reps, other) if Fraction(signed[tuple(sorted((named, v)))], total) > ADJACENT_FLOOR}
        assert connected == {nearest_rep}
    route = [start]
    while route[-1] != end:
        nxt, = neighbors[route[-1]] - set(route)
        route.append(nxt)
    assert sorted(route) == reps
    return tuple(next(pair for pair in mates if pair[0] == v) for v in route)


def fraction_summary(x):
    return {"numerator": x.numerator, "denominator": x.denominator, "decimal": float(x)}


def larger(m):
    t, d, q, left, g, _ = local_tables(FORBIDDEN)
    p = vectors(t, left, m)
    total = dot(left, p[m])
    assert apply(t, g) == g
    normal = []
    adjacent = []
    next_nearest = []
    for i in range(m):
        r = p[m - i - 1]
        assert apply(d, r) == tuple(r[0] * b for b in g)
        normal.append(dot(p[i], apply(q, r)))
        if i + 1 < m:
            adjacent.append(2 * p[i][0] * p[m - i - 2][0])
        if i + 2 < m:
            next_nearest.append(2 * p[i][0] * p[m - i - 3][0])
    assert all(x[0] > y[0] for x, y in zip(p[1:], p))
    assert min(normal) * MATCH_FLOOR.denominator > total * MATCH_FLOOR.numerator
    assert max(adjacent) * MATCH_FLOOR.denominator < total * MATCH_FLOOR.numerator
    assert min(adjacent) * ADJACENT_FLOOR.denominator > total * ADJACENT_FLOOR.numerator
    assert max(next_nearest, default=0) * ADJACENT_FLOOR.denominator < total * ADJACENT_FLOOR.numerator
    assert 2 * p[m - 1][0] * ADJACENT_FLOOR.denominator > total * ADJACENT_FLOOR.numerator
    assert 2 * p[m - 2][0] * ADJACENT_FLOOR.denominator < total * ADJACENT_FLOOR.numerator
    center = (m - 1) // 2
    return {"m": m, "physical_assignments": total, "min_mate": fraction_summary(Fraction(min(normal), total)),
            "min_adjacent": fraction_summary(Fraction(min(adjacent), total)),
            "max_adjacent": fraction_summary(Fraction(max(adjacent), total)),
            "max_nonadjacent": fraction_summary(Fraction(max(next_nearest, default=0), total)),
            "middle_adjacent": fraction_summary(Fraction(adjacent[center], total)),
            "left_closest": fraction_summary(Fraction(2 * p[m - 1][0], total)),
            "left_second": fraction_summary(Fraction(2 * p[m - 2][0], total))}


def show_counts(counts):
    packed = struct.pack(f"<{len(counts)}H", *counts)
    return {"distinct": sum(c > 0 for c in counts), "complete": sum(counts),
            "extension_histogram": sorted(Counter(counts).items()),
            "packed_counts_u16_little_endian": base64.b64encode(packed).decode("ascii"),
            "counts_sha256": hashlib.sha256(packed).hexdigest()}


def compare(order, forbidden):
    rows, cross = chain(order)
    visible = available(rows)
    counts = complete_counts(rows, visible, forbidden)
    assert counts == transfer_counts(visible, order, forbidden)
    projected = support_as_int(counts)
    assert projected == projected_sat(rows, visible, forbidden)
    assert offer_menu(projected, visible) == set(combinations(visible, 2))
    post = (*rows, cross)
    names_after = available(post)
    after = projected_sat(post, names_after, forbidden)
    after_menu = offer_menu(after, names_after)
    old_interior = {v for pair in order for v in pair}
    recovered = {pair for pair in after_menu if set(pair) <= old_interior}
    if forbidden == FORBIDDEN:
        assert recovered == set(order)
    else:
        assert after_menu == set(combinations(names_after, 2))

    uniform = [int(c > 0) for c in counts]
    physical_rhos = signed_products(visible, counts)
    distinct_rhos = signed_products(visible, uniform)
    predicted_total, predicted_rhos = predicted_products(order, local_tables(forbidden))
    assert predicted_total == sum(counts) and predicted_rhos == physical_rhos
    if forbidden == FORBIDDEN:
        physical_order = recover(visible, physical_rhos, predicted_total)
        assert physical_order == order
        interior_names = sorted(v for pair in order for v in pair)
        mate_sum = (1 << len(order)) * (24 + 36 * len(order))
        for pair in combinations(interior_names, 2):
            assert distinct_rhos[pair] == (mate_sum if pair in order else 0)
    else:
        physical_order = None
        multiplicity = 1 << (len(order) + 1)
        assert all(c == (multiplicity if w.bit_count() % 2 == len(rows) % 2 else 0) for w, c in enumerate(counts))
        assert all(bool(after & (1 << w)) == (w.bit_count() % 2 == len(post) % 2)
                   for w in range(1 << len(names_after)))
        assert set(physical_rhos.values()) == set(distinct_rhos.values()) == {0}
    result = {"physical_rows": rows, "visible_names_low_bit_first": visible, "order": order,
              "counts": show_counts(counts), "all_counts_match_transfer": True,
              "raw_SAT_support_agrees": True, "all_signed_physical_moments_match_transfer": True,
              "distinct_word_signed_sums": [[*pair, rho] for pair, rho in sorted(distinct_rhos.items())],
              "physical_signed_sums": [[*pair, rho] for pair, rho in sorted(physical_rhos.items())],
              "observed_cross": cross, "before_menu_complete": True,
              "after_projected": {"names": names_after, "allowed": after.bit_count(),
                                  "interior_menu": sorted(recovered), "all_offers": len(after_menu)},
              "recovered_order_from_exact_physical_moments": physical_order}
    return result, counts, after


def matchings(labels):
    if not labels:
        yield ()
        return
    first, *others = labels
    for pos, next_name in enumerate(others):
        for continuation in matchings((*others[:pos], *others[pos + 1:])):
            yield ((first, next_name), *continuation)


def intersection_prediction(order, rival):
    common = set(order) & set(rival)
    edges = (set(order) | set(rival)) - common
    vertices = {v for p in edges for v in p}
    lengths = []
    while vertices:
        start = min(vertices)
        pending = {start}
        component = set()
        while pending:
            name = pending.pop()
            component.add(name)
            pending.update(v for edge in edges if name in edge for v in edge if v not in component)
        vertices -= component
        assert len(component) % 2 == 0
        lengths.append(len(component) // 2)
    return (1 << (len(common) + len(lengths))) * (96 + 36 * (len(common) + sum(k * k for k in lengths))), sorted(lengths)


def wrong_pairings(order, counts, visible):
    source = [v for pair in order for v in pair]
    pos = {v: i for i, v in enumerate(visible)}
    old_missing = [i for i, c in enumerate(counts) if not c]
    old_missing_set = set(old_missing)
    support = len(counts) - len(old_missing)
    total = sum(counts)
    output = []
    for rival in matchings(tuple(sorted(source))):
        if set(rival) == set(order):
            continue
        target = [v for pair in rival for v in pair]
        rename = dict(zip(source, target, strict=True))
        destination = [pos[rename.get(v, v)] for v in visible]
        rival_missing = {sum(((w >> i) & 1) << j for i, j in enumerate(destination)) for w in old_missing}
        rejected = [w for w in rival_missing if counts[w]]
        assert rejected
        overlap = len(rival_missing & old_missing_set)
        expected, cycles = intersection_prediction(order, rival)
        assert overlap == expected
        output.append({"wrong_pairs": rival, "shared_missing_words": overlap, "alternating_cycle_half_sizes": cycles,
                       "recognizing_example": word(min(rejected), len(visible)),
                       "distinct_word_rejection": fraction_summary(Fraction(len(rejected), support)),
                       "physical_word_rejection": fraction_summary(Fraction(sum(counts[w] for w in rejected), total))})
    return output


def word(value, n):
    return "".join(str((value >> i) & 1) for i in range(n))


def confirm_next_trials(order):
    rows, cross = chain(order)
    raw = (*rows, cross)
    fresh = max(max(row) for row in raw) + 1
    cases = []
    for pair, should_offer in ((order[0], True), ((order[0][0], order[1][0]), False)):
        trial = (*raw, (*pair, *range(fresh, fresh + 4)))
        names = available(trial)
        relation = projected_sat(trial, names, FORBIDDEN)
        status = TOOLS.verdict(relation, names)
        assert status["offer"] == should_offer
        cases.append({"pair": pair, "actual_added_knot": trial[-1], "allowed_after": relation.bit_count(),
                      "visible_width": len(names), "K1_K2_K3": [status[k] for k in ("K1", "K2", "K3")],
                      "offered": status["offer"]})
    return cases


def size(m):
    order = tuple((8 + 2 * i, 9 + 2 * i) for i in range(m))
    orders = [order, order[::-1]]
    if m == 3:
        orders.append((order[1], order[0], order[2]))
    baseline, counts, menu = compare(order, FORBIDDEN)
    assert len(counts) - baseline["counts"]["distinct"] == 2 ** m * (36 * m + 96)
    variations = []
    for reordered in orders[1:]:
        record, altered_counts, after = compare(reordered, FORBIDDEN)
        assert support_as_int(counts) == support_as_int(altered_counts) and menu == after
        assert baseline["distinct_word_signed_sums"] == record["distinct_word_signed_sums"]
        assert baseline["physical_signed_sums"] != record["physical_signed_sums"]
        changed = next(w for w, c in enumerate(counts) if altered_counts[w] != c)
        record["same_support_and_next_menu"] = True
        record["different_multiplicity_witness"] = {"word": word(changed, len(baseline["visible_names_low_bit_first"])),
                                                    "base_count": counts[changed], "reordered_count": altered_counts[changed]}
        variations.append(record)
    parity, _, _ = compare(order, PARITY)
    result = {"m": m, "original": baseline, "same_support_reorderings": variations,
              "parity_only": parity, "wrong_pairings": wrong_pairings(order, counts, baseline["visible_names_low_bit_first"])}
    if m == 2:
        result["literal_next_trial_checks"] = confirm_next_trials(order)
    return result


def canonical_small():
    observations = []
    for m in (0, 1):
        rows, cross = chain(tuple((8 + 2 * i, 9 + 2 * i) for i in range(m)))
        visible = available(rows)
        projected = projected_sat(rows, visible, FORBIDDEN)
        observations.append({"m": m, "visible": visible, "knots": rows, "allowed": projected.bit_count(),
                             "canonical": TOOLS.canonical_check(rows, visible, FORBIDDEN, projected)})
        if m == 0:
            rows = (*rows, cross)
            visible = available(rows)
            projected = projected_sat(rows, visible, FORBIDDEN)
            observations.append({"m": m, "after_cross": True, "visible": visible, "knots": rows,
                                 "allowed": projected.bit_count(),
                                 "canonical": TOOLS.canonical_check(rows, visible, FORBIDDEN, projected)})
    return observations


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot", action="store_true")
    args = p.parse_args()
    t, d, q, l, g, h = local_tables(FORBIDDEN)
    # The sign convention is (-1)^b. Both reported signs are negated if
    # the other convention is chosen, leaving every product unchanged.
    assert t == ((3, 2, 2, 2), (2, 2, 2, 2), (2, 2, 2, 2), (2, 2, 2, 3))
    assert l == (9, 8, 8, 9) and g == (1, 0, 0, -1)
    result = {"literal_cases": [size(m) for m in ((2,) if args.pilot else (2, 3))],
              "T": t, "single_interior_sign": d, "pair_interior_sign": q,
              "end": l, "single_end_sign": g, "pair_end_sign": h,
              "larger_exact_transfer": [larger(m) for m in ((3, 8) if args.pilot else (3, 8, 32, 128, 1024))],
              "canonical_small": [] if args.pilot else canonical_small()}
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
