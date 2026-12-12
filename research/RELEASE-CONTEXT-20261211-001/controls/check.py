"""Exact distances and letter weightings on fixed eight-place histories."""

import argparse
from collections import Counter, deque
from fractions import Fraction
from functools import cache
from itertools import product
import json
from math import comb, prod
import os
from pathlib import Path
import subprocess
import sys


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001" / "replay"))
from diagram import Diagram, physical_read


ODD = (1, 3, 5, 7)
E8 = (0, *ODD, 8)
SEED = (tuple(range(8)),)


class Reading(Diagram):
    def __init__(self, weights=E8):
        super().__init__()
        self.local_weights = weights

    def physical_knot(self, names):
        assert len(names) == 8 and len(set(names)) == 8
        return self.weight(names, self.local_weights)


def append(rows, pair):
    start = max(max(row) for row in rows) + 1
    assert set(pair) <= set(exterior(rows)) and len(set(pair)) == 2
    return (*rows, (*pair, *range(start, start + 6)))


def exterior(rows):
    counts = Counter(n for row in rows for n in row)
    assert set(counts.values()) <= {1, 2}
    return tuple(sorted(n for n, count in counts.items() if count == 1))


def paired_chain(size):
    rows = SEED
    for _ in range(size - 1):
        rows = append(rows, rows[-1][-2:])
    return rows


def release():
    rows = append(SEED, (0, 1))
    for i in range(4):
        rows = append(rows, (2 + i, 8 + i))
    return rows


def allowed_exterior(dd, rows, live=None):
    if live is None:
        live = exterior(rows)
    allowed = physical_read(dd, rows, live)
    assert allowed not in (0, 1)
    assert all(dd.hide(allowed, name) == 1 for name in live)
    return allowed


def balls(dd, target, names):
    """The closed Hamming neighborhoods of an exact projected relation."""
    assert target != 0
    layers = [target]
    while layers[-1] != 1:
        previous = layers[-1]
        grown = dd.any(dd.hide(previous, name) for name in names)
        assert grown != previous
        layers.append(grown)
    return layers


def verify_prefix_distances(rows, target_pair=None, weights=E8):
    """Look for an assignment on a whole extension giving a distance decrease."""
    checked = 0
    for i in range(1, len(rows)):
        before = rows[:i]
        after = rows[:i + 1]
        earlier_live, later_live = exterior(before), exterior(after)
        dd = Reading(weights)
        earlier, later = (dd.negate(allowed_exterior(dd, prefix)) for prefix in (before, after))
        if target_pair is None:
            old_names, new_names = earlier_live, later_live
        elif set(target_pair) <= set(later_live) & set(earlier_live):
            old_names = tuple(n for n in earlier_live if n not in target_pair)
            new_names = tuple(n for n in later_live if n not in target_pair)
            for name in target_pair:
                earlier, later = dd.hide(earlier, name), dd.hide(later, name)
        else:
            continue
        old_layers, new_layers = (balls(dd, target, names)
                                  for target, names in ((earlier, old_names), (later, new_names)))
        last_knot = dd.physical_knot(after[-1])
        for r in range(max(len(old_layers), len(new_layers))):
            b = old_layers[min(r, len(old_layers) - 1)]
            a = new_layers[min(r, len(new_layers) - 1)]
            assert dd.all((a, dd.negate(b), last_knot)) == 0
        checked += 1
    return checked


def weighted_count(dd, root, names, inputs, weights):
    """Count complete assignments with exact sequential weights, scaled."""
    if weights == ODD:
        return dd.count(root, names)
    starts = {min(pair): 1 << i for i, pair in enumerate(inputs)}
    stops = {max(pair): 1 << i for i, pair in enumerate(inputs)}
    assert len(set(starts) | set(stops)) == 2 * len(inputs)

    @cache
    def recurse(i, at, pending):
        if at == 0:
            return 0
        if i == len(names):
            assert at == 1 and pending == 0
            return 1
        name = names[i]
        top, low, high = dd.nodes[at]
        assert top >= name
        if top > name:
            low = high = at
        if name in starts:
            return recurse(i + 1, low, pending) + recurse(i + 1, high, pending | starts[name])
        if name in stops:
            mark = stops[name]
            incoming = bool(pending & mark)
            remaining = pending & ~mark
            lo_mass, hi_mass = (33, 32) if incoming else (32, 33)
            return lo_mass * recurse(i + 1, low, remaining) + hi_mass * recurse(i + 1, high, remaining)
        return recurse(i + 1, low, pending) + recurse(i + 1, high, pending)

    return recurse(0, root, 0)


def measures(dd, observed_rows, horizon_rows=None):
    if horizon_rows is None:
        horizon_rows = observed_rows
    observed_names = exterior(observed_rows)
    all_names = tuple(sorted({n for row in horizon_rows for n in row}))
    inputs = [row[:2] for row in horizon_rows[1:]]
    present_allowed = allowed_exterior(dd, observed_rows, observed_names)
    physical_allowed = dd.all(dd.physical_knot(row) for row in horizon_rows)

    def distinct(event):
        return dd.count(dd.both(present_allowed, event), observed_names)

    def complete(event):
        return dd.count(dd.both(physical_allowed, event), all_names)

    def successive(event):
        return weighted_count(dd, dd.both(physical_allowed, event), all_names, inputs, dd.local_weights)

    expected = 128 * 32 ** len(inputs) if dd.local_weights == ODD else 130 * 1056 ** len(inputs)
    assert successive(1) == expected
    return {"distinct": distinct, "physical": complete, "successive": successive}


def histogram(layers, query):
    cumulative = [query(root) for root in layers]
    result = [n - p for p, n in zip((0, *cumulative), cumulative)]
    assert all(n >= 0 for n in result)
    return result


def fixed(dd, root, pins):
    for name, value in pins.items():
        root = dd.fix(root, name, value)
    return root


def context_check(rows, pair, cutoffs):
    dd = Reading()
    live = exterior(rows)
    assert set(pair) <= set(live)
    rest = tuple(n for n in live if n not in pair)
    allowed = allowed_exterior(dd, rows, live)
    missing = dd.negate(allowed)
    cofactors = [fixed(dd, allowed, dict(zip(pair, bits))) for bits in product((0, 1), repeat=2)]
    context = dd.negate(dd.all(cofactors))
    assert context not in (0, 1)
    equal = dd.parity(pair, 0)
    assert missing == dd.both(context, dd.negate(equal))
    context_layers, word_layers = balls(dd, context, rest), balls(dd, missing, live)
    assert len(word_layers) == len(context_layers) + 1
    for r, layer in enumerate(word_layers):
        mixed_radius = context_layers[min(r, len(context_layers) - 1)]
        equal_radius = context_layers[r - 1] if r else 0
        assert layer == dd.either(dd.both(mixed_radius, dd.negate(equal)), dd.both(equal_radius, equal))
    n_contexts = dd.count(context, rest)
    result = {}
    for name, horizon in cutoffs.items():
        tallies = {}
        for law, query in measures(dd, rows, horizon).items():
            normalizer = query(1)
            forced = query(context)
            full_equal = query(dd.both(dd.negate(context), equal))
            tallies[law] = {
                "normalizer": normalizer, "forced": forced, "free_equal": full_equal,
                "forced_probability": str(Fraction(forced, normalizer)),
                "equal_given_free_probability": str(Fraction(full_equal, normalizer - forced)),
                "marginal_pair_sign_mean": str(Fraction(2 * (forced + full_equal), normalizer) - 1),
                "context_distance_counts": histogram(context_layers, query),
                "exterior_distance_counts": histogram(word_layers, query),
            }
        result[name] = tallies
    for statistics in result.values():
        assert statistics["distinct"] == result["present"]["distinct"]
        current, present = statistics["successive"], result["present"]["successive"]
        for metric in ("forced_probability", "equal_given_free_probability"):
            assert current[metric] == present[metric]
        for metric in ("context_distance_counts", "exterior_distance_counts"):
            assert [Fraction(n, current["normalizer"]) for n in current[metric]] == [
                Fraction(n, present["normalizer"]) for n in present[metric]
            ]
    assert result["present"]["distinct"]["forced"] == 2 * n_contexts
    assert result["present"]["distinct"]["equal_given_free_probability"] == "1/2"
    pins = dict(zip(rest, map(int, dd.example(context, rest))))
    extra = rest[0]
    del pins[extra]
    shown = (*pair, extra)
    conditioned = fixed(dd, allowed, pins)
    knotlab = check_three_name_reading(rows, shown, pins)
    assert knotlab["allowed"] == [
        "".join(map(str, bits)) for bits in product((0, 1), repeat=3)
        if dd.evaluate(conditioned, dict(zip(shown, bits)))
    ]
    assert len(knotlab["allowed"]) == 6
    return {"pair": pair, "forcing_contexts": n_contexts, "all_contexts": 1 << len(rest),
            "rows": rows, "horizon_results": result,
            "three_name_check": {"shown": shown, "pinned_ones": sorted(n for n in pins if pins[n]),
                                 "knotlab": knotlab}}


def check_three_name_reading(rows, names, pins):
    clauses = []
    for row in rows:
        unfixed = tuple(n for n in row if n not in pins)
        baseline = sum(pins.get(n, 0) for n in row)
        for bits in product((0, 1), repeat=len(unfixed)):
            if baseline + sum(bits) not in E8:
                clauses.append(" ".join(f"{'~' if b else ''}x{n}" for n, b in zip(unfixed, bits)))
    witness = sorted({n for row in rows for n in row} - set(pins) - set(names))
    root = Path(__file__).resolve().parents[3]
    command = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", "; ".join(clauses),
               "--loops", *(f"x{n}" for n in names[:2]), "--contact", f"x{names[2]}",
               "--witnesses", *(f"x{n}" for n in witness), "--json"]
    result = subprocess.run(command, cwd=root, env={**os.environ, "PYTHONPATH": str(root / "tools")},
                            capture_output=True, text=True, check=True)
    quiz = json.loads(result.stdout)
    assert quiz["is_knot"]
    return quiz


def tests_for_distance(dd, rows, live, missing, layers, queries, paired):
    observed = [tuple(sorted(set(row) & set(live))) for row in rows]
    if paired:
        groups = [(observed[0],)] if len(rows) == 1 else [(observed[0],), (observed[-1],)]
        groups += [(observed[i], observed[i + 1]) for i in range(1, len(rows) - 2, 2)]
    else:
        groups = [(group,) for group in observed]
    tests = []
    input_cases = 0
    index_by_group = {group: i for i, group in enumerate(observed)}
    for test in groups:
        for values in product((0, 1), repeat=len(test)):
            pins = {n: bit for group, bit in zip(test, values) for n in group}
            assert fixed(dd, missing, pins) == 0
        for group in test:
            i = index_by_group[group]
            if i == 0:
                continue
            fresh = rows[i][2:]
            assert set(group) <= set(fresh)
            for inputs in product((0, 1), repeat=2):
                bit = inputs[0] if len(test) == 1 and len(group) == 6 and inputs[0] == inputs[1] else 0
                assert any(sum(inputs) + sum(out) in E8 and
                           all(out[fresh.index(n)] == bit for n in group)
                           for out in product((0, 1), repeat=6))
                input_cases += 1
        tests.append(dd.all(dd.weight(group, (0, len(group))) for group in test))
    assert len({n for group in groups for holder in group for n in holder}) == sum(
        len(holder) for group in groups for holder in group
    )
    if paired and len(rows) >= 4:
        assert fixed(dd, missing, dict.fromkeys(observed[1], 0)) != 0
    active = [1]
    for test in tests:
        old = active
        active = [dd.either(dd.both(at, dd.negate(test)), dd.both(prior, test))
                  for at, prior in zip((*old, 0), (0, *old))]
    for k, mask in enumerate(active[1:], 1):
        assert dd.both(mask, layers[min(k - 1, len(layers) - 1)]) == 0
    result = {law: [measure(mask) for mask in active] for law, measure in queries.items()}
    return {"test_names": groups, "active_test_counts": result,
            "tested_incoming_word_cases": input_cases}


def distance_check(rows, paired=True, weights=E8):
    dd = Reading(weights)
    live = exterior(rows)
    missing = dd.negate(allowed_exterior(dd, rows, live))
    layers = balls(dd, missing, live)
    queries = measures(dd, rows)
    row = {"exterior_names": len(live), "missing_words": dd.count(missing, live),
           "counts_by_distance": {law: histogram(layers, q) for law, q in queries.items()}}
    if weights == E8:
        row["pinned_certificates"] = tests_for_distance(dd, rows, live, missing, layers, queries, paired)
    else:
        assert missing == dd.parity(live, (len(rows) - 1) % 2)
        assert len(layers) == 2
        assert all(counts[0] == 0 and counts[1] > 0 for counts in row["counts_by_distance"].values())
        two = live[:2]
        allowed = dd.negate(missing)
        assert dd.all(fixed(dd, allowed, dict(zip(two, bits))) for bits in product((0, 1), repeat=2)) == 0
        row["any_free_pair_contexts"] = 0
    return row


def literal_histograms(rows):
    """Enumerate complete histories and find shortest changes by direct search."""
    names = exterior(rows)
    count = [0] * (1 << len(names))
    scaled = count.copy()

    def extend(i, assignment, weight):
        if i == len(rows):
            word = sum(((assignment >> n) & 1) << j for j, n in enumerate(names))
            count[word] += 1
            scaled[word] += weight
            return
        a, b, start, *_ = rows[i]
        already = ((assignment >> a) & 1) + ((assignment >> b) & 1)
        factor = 33 if already == 1 else 32
        for out in range(64):
            if already + out.bit_count() in E8:
                extend(i + 1, assignment | (out << start), weight * factor)

    for seed in range(256):
        if seed.bit_count() in E8:
            extend(1, seed, 1)
    distance = [-1] * len(count)
    pending = deque()
    for word, ways in enumerate(count):
        if not ways:
            distance[word] = 0
            pending.append(word)
    while pending:
        word = pending.popleft()
        for bit in range(len(names)):
            changed = word ^ (1 << bit)
            if distance[changed] < 0:
                distance[changed] = distance[word] + 1
                pending.append(changed)
    data = {law: [0] * (max(distance) + 1) for law in ("distinct", "physical", "successive")}
    for d, ways, weight in zip(distance, count, scaled):
        data["distinct"][d] += bool(ways)
        data["physical"][d] += ways
        data["successive"][d] += weight
    return data


def literal_release_counts(rows, pair, expected):
    """Visit every shared assignment, grouping exterior words by holder weight."""
    live = set(exterior(rows))
    groups = [tuple(n for n in row if n in live) for row in rows]
    widths = [len(group) for group in groups]
    index = next(i for i, group in enumerate(groups) if set(group) == set(pair))
    hidden = sorted({n for row in rows for n in row} - live)
    masks = {n: 1 << i for i, n in enumerate(hidden)}
    held_by_row = [sum(masks[n] for n in row if n in masks) for row in rows]
    input_masks = [masks[a] | masks[b] for a, b, *_ in rows[1:]]
    complete, successive = Counter(), Counter()
    for h in range(1 << len(hidden)):
        visible_options = []
        for mask, width in zip(held_by_row, widths):
            hidden_weight = (h & mask).bit_count()
            visible_options.append([w for w in range(width + 1) if w + hidden_weight in E8])
        weight = prod(33 if (h & mask).bit_count() == 1 else 32 for mask in input_masks)
        for scores in product(*visible_options):
            complete[scores] += 1
            successive[scores] += weight

    laws = ("distinct", "physical", "successive")
    totals = {law: Counter() for law in (*laws, "physical_after_spend")}
    directions = {law: Counter() for law in laws}
    limits = {law: {} for law in laws}
    other_groups = (*groups[:index], *groups[index + 1:])
    other_widths = (*widths[:index], *widths[index + 1:])
    forced_contexts = 0
    for context in product(*(range(width + 1) for width in other_widths)):
        multiplicity = prod(comb(n, w) for n, w in zip(other_widths, context))
        settings = [(*context[:index], j, *context[index:]) for j in range(3)]
        rows_count = [complete[setting] for setting in settings]
        assert rows_count[0] and rows_count[2]
        forces = rows_count[1] == 0
        forced_contexts += multiplicity * forces
        for law, counts in zip(laws, ([bool(x) for x in rows_count], rows_count,
                                     [successive[setting] for setting in settings])):
            eq = counts[0] + counts[2]
            writes = eq + 2 * counts[1]
            totals[law]["normalizer"] += multiplicity * writes
            if law == "physical":
                totals["physical_after_spend"]["normalizer"] += multiplicity * (33 * eq + 64 * counts[1])
            if forces:
                totals[law]["forced"] += multiplicity * writes
                if law == "physical":
                    totals["physical_after_spend"]["forced"] += multiplicity * 33 * eq
            else:
                totals[law]["free_equal"] += multiplicity * eq
                if law == "physical":
                    totals["physical_after_spend"]["free_equal"] += multiplicity * 33 * eq
                probability = Fraction(eq, writes)
                sign = "mixed" if eq < 2 * counts[1] else "equal" if eq > 2 * counts[1] else "tie"
                directions[law][sign] += multiplicity
                for bound, better in (("least", min), ("greatest", max)):
                    old = limits[law].get(bound)
                    if old is None or better(Fraction(old["probability"]), probability) != Fraction(old["probability"]):
                        ones = sorted(n for group, weight in zip(other_groups, context) for n in group[:weight])
                        limits[law][bound] = {"probability": str(probability), "context_ones": ones}

    assert forced_contexts == expected["forcing_contexts"]
    for law in totals:
        result = expected["horizon_results"]["present"][law] if law in laws else (
            expected["horizon_results"]["released_pair_spent"]["physical"]
        )
        assert all(result[field] == value for field, value in totals[law].items())
    assert all(sum(counts.values()) + forced_contexts == expected["all_contexts"]
               for counts in directions.values())
    final_child_example = tuple(int(i == len(widths) - 1) for i in range(len(widths)))
    example_keys = [(*final_child_example[:index], w, *final_child_example[index + 1:])
                    for w in (0, 1, 1, 2)]
    example_complete = [complete[key] for key in example_keys]
    example_successive = [successive[key] for key in example_keys]
    assert example_complete == [61, 60, 60, 57]
    assert example_successive == [2190698496, 2180039168, 2180039168, 2053335040]
    return {"hidden_assignments_tried": 1 << len(hidden), "forced_contexts": forced_contexts,
            "free_contexts_by_preference": directions, "conditional_equality_extremes": limits,
            "only_final_child_has_weight_one": {"context_ones": groups[-1][:1],
                                               "physical": example_complete,
                                               "successive": example_successive}}


def main(pilot):
    control = paired_chain(2 if pilot else 8)
    literal_sizes = range(1, 3 if pilot else 4)
    for n in literal_sizes:
        assert literal_histograms(control[:n]) == distance_check(control[:n])["counts_by_distance"]
    paired = {n: distance_check(control[:n]) for n in range(1, len(control) + 1)}
    result = {"literal_distance_checks_at_knots": list(literal_sizes), "paired_chain": paired,
              "paired_monotone_writes": verify_prefix_distances(control)}
    if pilot:
        return result

    rows = release()
    pair, other = (12, 13), (6, 7)
    extra = append(rows, other)
    later = append(extra, extra[-1][-2:])
    spent = append(rows, pair)
    estimates = context_check(rows, pair, {"present": rows, "disjoint_two_writes": later,
                                           "released_pair_spent": spent})
    result.update({
        "release": estimates,
        "independent_release_counts": literal_release_counts(rows, pair, estimates),
        "release_distance_certificate": distance_check(rows, paired=False),
        "release_monotone_writes": verify_prefix_distances(later),
        "release_pair_context_monotone_writes_after_release": verify_prefix_distances(
            later, target_pair=pair
        ) - verify_prefix_distances(rows, target_pair=pair),
        "pure_parity_control": distance_check(control[:6], weights=ODD),
    })
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(main(args.pilot), sort_keys=True, separators=(",", ":")))
