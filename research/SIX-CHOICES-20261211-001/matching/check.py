"""Check which matching the common cross reveals on literal six-name knots."""

import argparse
import hashlib
import importlib.util
import json
import pathlib
import random
import sys
from collections import Counter, defaultdict
from itertools import combinations, product

from pysat.solvers import Solver

ROOT = pathlib.Path(__file__).resolve().parents[3]
SOURCE = ROOT / "research" / "LIVE-READING-20261211-001" / "census" / "check.py"
SPEC = importlib.util.spec_from_file_location("six_closed_word_tools", SOURCE)
TOOLS = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = TOOLS
SPEC.loader.exec_module(TOOLS)

HEAD = (0, 1, 2, 3)
TAIL = (4, 5, 6, 7)
FORBIDDEN = frozenset((2, 4))


def all_matchings(labels):
    if not labels:
        yield ()
        return
    first, *others = labels
    for i, second in enumerate(others):
        for rest in all_matchings((*others[:i], *others[i + 1:])):
            yield ((first, second), *rest)


def assemble(pairs):
    """Make at each step on two available names of the newest knot."""
    t = len(pairs)
    # Hidden double inputs have fixed names, disjoint from the public labels.
    links = [(100 + 2 * i, 101 + 2 * i) for i in range(t + 1)]
    seed = (*HEAD, *links[0])
    interior = [(*links[i], *pair, *links[i + 1]) for i, pair in enumerate(pairs)]
    exterior = (*links[-1], *TAIL)
    raw = (seed, *interior, exterior)
    fresh = tuple(range(8 + 2 * t, 12 + 2 * t))
    cross = (HEAD[0], TAIL[0], *fresh)
    assert all(len(set(row)) == 6 for row in (*raw, cross))
    return raw, cross


def available(rows):
    count = Counter(v for row in rows for v in row)
    assert all(num <= 2 for num in count.values())
    return tuple(sorted(v for v, num in count.items() if num == 1))


def physical(rows, names):
    """Exact projection, using only occurrences and each physical word's weight."""
    positions = {name: i for i, name in enumerate(names)}
    hidden_incident = defaultdict(list)
    for i, row in enumerate(rows):
        for name in row:
            if name not in positions:
                hidden_incident[name].append(i)

    # Only the weight of names with exactly the same incidences can matter.
    # Every weight of a class is realized by an assignment of its own names.
    classes = Counter(map(tuple, hidden_incident.values()))
    visible_masks = []
    n = len(names)
    for row in rows:
        indices = tuple(sorted(positions[v] for v in row if v in positions))
        by_weight = TOOLS.weight_masks(n, indices)
        visible_masks.append(tuple(sum(mask for j, mask in enumerate(by_weight) if j + w not in FORBIDDEN)
                                   for w in range(7 - len(indices))))

    out = 0
    for hidden in product(*(range(size + 1) for size in classes.values())):
        totals = [0] * len(rows)
        for row_indices, weight in zip(classes, hidden, strict=True):
            for i in row_indices:
                totals[i] += weight
        accepted = TOOLS.full(n)
        for masks, weight in zip(visible_masks, totals, strict=True):
            accepted &= masks[weight]
            if not accepted:
                break
        out |= accepted
        if out == TOOLS.full(n):
            break
    return out


def literal_sat(rows, names):
    """Cross-check without grouping any shared distinctions or weights."""
    all_vars = set(names) | {v for row in rows for v in row}
    index = {name: i + 1 for i, name in enumerate(sorted(all_vars))}
    clauses = [tuple(-index[v] if bit else index[v] for v, bit in zip(row, bits, strict=True))
               for row in rows for bits in product((0, 1), repeat=6) if sum(bits) in FORBIDDEN]
    n = len(names)
    packed = bytearray(((1 << n) + 7) // 8)
    with Solver(name="minisat22", bootstrap_with=clauses) as solver:
        for bits in range(1 << n):
            signed = [index[v] if (bits >> i) & 1 else -index[v] for i, v in enumerate(names)]
            if solver.solve(assumptions=signed):
                packed[bits // 8] |= 1 << (bits % 8)
    return int.from_bytes(packed, "little")


def group_mask(names, group, weights):
    n = len(names)
    positions = tuple(sorted(names.index(v) for v in group))
    masks = TOOLS.weight_masks(n, positions)
    return sum(masks[w] for w in weights)


def expected_before(names, pairs):
    groups = (HEAD, *pairs, TAIL)
    normal = [group_mask(names, g, (len(g) // 2,)) for g in groups]
    other = [group_mask(names, g, (len(g) // 2 - 1, len(g) // 2 + 1)) for g in groups]
    result = 0
    for exceptional, mask in enumerate(other):
        for i, ordinary in enumerate(normal):
            if i != exceptional:
                mask &= ordinary
        result |= mask
    return result


def expected_after(names, pairs, cross):
    remaining = (HEAD[1:], TAIL[1:], cross[2:])
    ordinary = TOOLS.full(len(names))
    for pair in pairs:
        ordinary &= group_mask(names, pair, (1,))
    for group in remaining:
        ordinary &= group_mask(names, group, range(1, len(group)))
    outside = tuple(v for group in remaining for v in group)
    return ordinary & group_mask(names, outside, range(0, len(outside) + 1, 2))


def flip(mask, width, i):
    yes = TOOLS.true_rows(width, i)
    return ((mask & yes) >> (1 << i)) | ((mask & (TOOLS.full(width) ^ yes)) << (1 << i))


def menu(allowed, names):
    width = len(names)
    missing = TOOLS.full(width) ^ allowed
    once = [flip(missing, width, i) for i in range(width)]
    return {tuple(sorted((names[i], names[j]))) for i, j in combinations(range(width), 2)
            if missing & flip(once[i], width, j)}


def make_trial(rows, pair):
    new = max(max(row) for row in rows) + 1
    assert set(pair) <= set(available(rows))
    return (*rows, (*pair, *range(new, new + 4)))


def trial(rows, pair, raw_sat):
    extended = make_trial(rows, pair)
    names = available(extended)
    relation = physical(extended, names)
    if raw_sat:
        assert relation == literal_sat(extended, names)
    verdict = TOOLS.verdict(relation, names)
    assert verdict["K2"] and verdict["K3"]
    return {"pair": pair, "projected": summary(relation, names, keep_mask=raw_sat), "offered": verdict["offer"],
            "literal_sat": raw_sat}


def summary(relation, names, *, keep_mask=False):
    width = len(names)
    count = relation.bit_count()
    encoded = relation.to_bytes(((1 << width) + 7) // 8, "little")
    data = {"names_low_bit_first": names, "allowed": count, "missing": (1 << width) - count,
            "allowed_sha256": hashlib.sha256(encoded).hexdigest()}
    if keep_mask:
        data["allowed_hex"] = format(relation, "x")
    return data


def representatives(rows):
    names = set(available(rows))
    live_by_maker = [tuple(sorted(names & set(row))) for row in rows]
    for i, fresh in enumerate(live_by_maker):
        if len(fresh) > 1:
            yield fresh[:2]
        if fresh:
            for other in live_by_maker[i + 1:]:
                if other:
                    yield tuple(sorted((fresh[0], other[0])))


def omissions(rows, visible, raw_sat):
    outcomes = []
    for i in range(len(rows)):
        other = (*rows[:i], *rows[i + 1:])
        table = physical(other, visible)
        assert table == TOOLS.full(len(visible))
        if raw_sat:
            assert table == literal_sat(other, visible)
        outcomes.append({"omitted": rows[i], "allowed": table.bit_count(), "literal_sat": raw_sat})
    return outcomes


def example(pairs, before, cross, prior, later, prior_menu, later_menu):
    t = len(pairs)
    after = (*before, cross)
    names_old, names_new = available(before), available(after)
    if t == 3:
        assert prior == literal_sat(before, names_old)
        assert later == literal_sat(after, names_new)

    # On the representative order, verify each successive physical joint read.
    order_checks = []
    if t <= 4:
        for i in range(1, len(after)):
            old = after[:i]
            pair = tuple(sorted(after[i][:2]))
            assert pair in menu(physical(old, available(old)), available(old))
            order_checks.append(pair)
    controls = {"before": [], "after": []}
    if t <= 2:
        for name, raw, offered in (("before", before, prior_menu), ("after", after, later_menu)):
            for pair in representatives(raw):
                measured = trial(raw, pair, raw_sat=True)
                assert measured["offered"] == (pair in offered)
                controls[name].append(measured)

    result = {"physical_knots_before": before, "common_cross": cross, "order_verified": order_checks,
              "before": summary(prior, names_old, keep_mask=t <= 3), "after": summary(later, names_new, keep_mask=t <= 3),
              "before_offers": sorted(prior_menu), "after_offers": sorted(later_menu),
              "literal_before_and_after_SAT": t <= 3, "physical_trial_controls": controls}
    if t <= 4:
        result["before_individual_omissions"] = omissions(before, names_old, raw_sat=t <= 2)
        result["after_individual_omissions"] = omissions(after, names_new, raw_sat=t <= 2)
    if t == 0:
        result["canonical_first_double_use"] = TOOLS.canonical_check(before, names_old, FORBIDDEN, prior)
        result["canonical_after_cross"] = TOOLS.canonical_check(after, names_new, FORBIDDEN, later)
        drop = next(iter(names_new))
        keep = tuple(v for v in names_new if v != drop)
        projection = physical(after, keep)
        assert projection == literal_sat(after, keep) == TOOLS.full(len(keep))
        result["proper_part_after_cross"] = {"forgotten": drop, "allowed": projection.bit_count()}
    return result


def test_permutation(pairs, before, cross, prior, later, before_menu, after_menu):
    labels = sorted({v for p in pairs for v in p})
    moved = labels[:]
    random.Random(622174590 + len(labels)).shuffle(moved)
    change = dict(zip(labels, moved, strict=True))
    for row in (*before, cross):
        for name in row:
            change.setdefault(name, name)
    ordered_before = tuple(tuple(change[v] for v in reversed(row)) for row in reversed(before))
    after = (*before, cross)
    ordered_after = tuple(tuple(change[v] for v in reversed(row)) for row in reversed(after))
    for rows, renamed, original, offered in ((before, ordered_before, prior, before_menu),
                                              (after, ordered_after, later, after_menu)):
        old_names, new_names = available(rows), available(renamed)
        mapped = menu(physical(renamed, new_names), new_names)
        assert mapped == {tuple(sorted((change[u], change[v]))) for u, v in offered}
        old_missing = TOOLS.full(len(old_names)) ^ original
        destination = [new_names.index(change[v]) for v in old_names]
        new_missing = 0
        while old_missing:
            bit = old_missing & -old_missing
            old_missing -= bit
            index = bit.bit_length() - 1
            image = sum(((index >> i) & 1) << j for i, j in enumerate(destination))
            new_missing |= 1 << image
        assert new_missing == TOOLS.full(len(new_names)) ^ physical(renamed, new_names)
    return sorted(zip(labels, moved, strict=True))


def run(t, exhaustive):
    labels = tuple(range(8, 8 + 2 * t))
    index_set = set(labels)
    expected_prior = set(combinations(sorted((*HEAD, *TAIL, *labels)), 2))
    seen = set()
    entries = []
    same_cross = None
    same_latest = None
    first_example = None
    perm = None
    for pairs in all_matchings(labels):
        before, cross = assemble(pairs)
        after = (*before, cross)
        if same_cross is None:
            same_cross, same_latest = cross, before[-1]
        assert cross == same_cross and before[-1] == same_latest
        names_old, names_new = available(before), available(after)
        prior = physical(before, names_old)
        later = physical(after, names_new)
        assert TOOLS.verdict(prior, names_old)["offer"] and TOOLS.verdict(later, names_new)["offer"]
        if t <= 2:
            assert prior == literal_sat(before, names_old)
            assert later == literal_sat(after, names_new)
        assert TOOLS.full(len(names_old)) ^ prior == expected_before(names_old, pairs)
        assert TOOLS.full(len(names_new)) ^ later == expected_after(names_new, pairs, cross)
        prior_offer, after_offer = menu(prior, names_old), menu(later, names_new)
        assert prior_offer == expected_prior
        assert tuple(sorted(cross[:2])) in prior_offer
        interior_offer = frozenset(p for p in after_offer if set(p) <= index_set)
        rest = sorted(set(names_new) - index_set)
        assert interior_offer == frozenset(pairs) and after_offer == set(combinations(rest, 2)) | interior_offer
        same_maker = {tuple(sorted(part)) for row in before if len(part := set(row) & index_set) == 2}
        assert same_maker == set(pairs)
        assert interior_offer not in seen
        seen.add(interior_offer)
        entries.append({"pair_labels": pairs, "recovered_on_old_interior": sorted(interior_offer),
                        "literal_before_and_after_SAT": t <= 2 or (t == 3 and first_example is None),
                        "before": summary(prior, names_old), "after": summary(later, names_new)})
        if first_example is None:
            first_example = example(pairs, before, cross, prior, later, prior_offer, after_offer)
            perm = None if t > 4 else test_permutation(pairs, before, cross, prior, later, prior_offer, after_offer)
        if not exhaustive:
            break
    expected = 1
    for i in range(1, t + 1):
        expected *= 2 * i - 1
    assert len(entries) == (expected if exhaustive else 1)
    return {"interior_pairs": t, "interior_public_labels": labels, "all_matchings": exhaustive,
            "number_checked": len(entries), "distinct_recovered_menus": len(seen),
            "identical_ending_knot_and_cross": [same_latest, same_cross], "before_menu_always_complete": True,
            "one_permutation_verified": perm, "matching_results": entries, "example": first_example}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    plan = ((0, True), (2, True)) if args.pilot else [*((t, True) for t in range(5)), (6, False)]
    print(json.dumps([run(t, exhaustive) for t, exhaustive in plan], sort_keys=True, separators=(",", ":")))
