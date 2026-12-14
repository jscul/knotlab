"""Replay plain weighting with the earlier referee's independent birth law."""

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from math import prod
from pathlib import Path
from random import Random
from resource import RUSAGE_SELF, getrusage
import sys
from time import perf_counter


STUDY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(STUDY.parent / "DEEP-PARTS-20261214-001" / "referee-R1"))
from draw import record_step
from law import seed_part


def fresh_six(birth):
    first = 9 + 6 * (birth - 1)
    return tuple(range(first, first + 6))


def ordered_conditions(parts, *, exact_products=False):
    return sorted(((part, factor) for part in parts for block in part.blocks
                   for factor in (block.factor() if exact_products else (block,)) if factor.joint),
                  key=lambda item: (len(item[1].names), item[1].word_count), reverse=True)


def after_payment(parts, part, x, y, birth):
    successors = record_step(part, x, y, fresh_six(birth))
    expected = set(part.names) - {x, y} | set(fresh_six(birth))
    actual = tuple(name for new in successors for name in new.names)
    assert len(actual) == len(expected) and set(actual) == expected
    return tuple(other for other in parts if other is not part) + tuple(successors)


def study_start():
    seed = seed_part()
    once = after_payment((seed,), seed, 1, 2, 1)
    (part,) = once
    start = after_payment(once, part, 3, 4, 2)
    (part,) = start
    ((_, condition),) = ordered_conditions(start)
    assert set(condition.names) == set(range(5, 9)) | set(range(15, 21))
    group_bit = 1 << next(i for i, group in enumerate(condition.groups) if len(group) == 6)
    remaining = 31 ^ group_bit
    assert set(condition.words) == {w for w in range(32)
                                    if not w & group_bit or (w & remaining) not in (0, remaining)}
    assert len(part.names) == 16 and len(part.blocks) == 2 and len(condition.factor()) == 1
    return start


def limit_argument(part, x, y):
    """Track the measured explicit-word storage check at each touched group."""
    xidx, yidx = part._by_name[x], part._by_name[y]
    arities = {idx: len(part.blocks[idx].groups) for idx in {xidx, yidx}}
    xgroup = next(group for group in part.blocks[xidx].groups if x in group)
    if xidx == yidx and y in xgroup:
        return arities[xidx] + len(xgroup) - 3
    bound = 0
    for name, idx in ((x, xidx), (y, yidx)):
        group = next(group for group in part.blocks[idx].groups if name in group)
        if len(group) > 1:
            bound = max(bound, arities[idx] + 1)
            arities[idx] += int(len(group) > 3)
    return bound


def chance_arguments(parts, conditions):
    if not conditions:
        return 0, 1
    part, block = conditions[0]
    width = len(block.names)
    live = sum(len(p.names) for p in parts)
    return width * (width - 1), live * (len(part.names) - 1)


def exact_initial_prefix(start):
    condition_part, condition = ordered_conditions(start)[0]
    first = Fraction(*chance_arguments(start, [(condition_part, condition)]))
    cases = Counter()
    for x, y in combinations(condition.names, 2):
        parts = after_payment(start, condition_part, x, y, 3)
        next_conditions = ordered_conditions(parts)
        next_part, next_condition = next_conditions[0]
        odds = Fraction(*chance_arguments(parts, next_conditions))
        cases[len(next_part.names), len(next_condition.names), odds] += 1
    per_pair = Fraction(2, len(condition_part.names) * (len(condition_part.names) - 1))
    second = per_pair * sum(odds * count for (_, _, odds), count in cases.items())
    assert first == per_pair * cases.total()
    bound = second * prod(Fraction(10 + 4 * t, 16 + 4 * t) for t in range(2, 10))
    return {"first": str(first), "first_two": str(second), "first_two_share": float(second),
            "cases_after_first_inside_birth": [
                {"part_width": p, "condition_width": w, "conditional_chance": str(odds), "pairs": count}
                for (p, w, odds), count in sorted(cases.items())],
            "first_ten_upper_bound_if_initial_mixed_six_stays_plain": str(bound),
            "first_ten_upper_bound_share": float(bound)}


def replay(start, samples, steps, seed):
    rng = Random(seed)
    record = []
    record_exact_reading = []
    by_birth = [Counter() for _ in range(steps)]
    chances = [Counter() for _ in range(steps)]
    audits = Counter()
    product_examples = []
    for i in range(samples):
        parts = start
        conditions = ordered_conditions(parts)
        exact = conditions
        trajectory = []
        exact_trajectory = []
        for t in range(1, steps + 1):
            where = {name: part for part in parts for name in part.names}
            names = tuple(where)
            x = names[rng.randrange(len(names))]
            part = where[x]
            y = x
            while y == x:
                y = part.names[rng.randrange(len(part.names))]

            checked_size = limit_argument(part, x, y)
            audits["peak_limit_argument"] = max(audits["peak_limit_argument"], checked_size)
            if checked_size > 22:
                trajectory.append({"t": t - 1, "end": "size limit"})
                exact_trajectory.append(trajectory[-1])
                break

            inside = bool(conditions and x in conditions[0][1].names and y in conditions[0][1].names)
            exact_inside = bool(exact and x in exact[0][1].names and y in exact[0][1].names)
            chance = chance_arguments(parts, conditions)
            chances[t - 1][chance] += 1
            by_birth[t - 1]["inside"] += int(inside)
            by_birth[t - 1]["observed"] += 1
            if conditions:
                by_birth[t - 1]["holding_condition_before"] += 1
                widest = conditions[0][1]
                tied = [block for _, block in conditions
                        if len(block.names) == len(widest.names) and block.word_count == widest.word_count]
                if len(tied) > 1:
                    audits["births_with_tied_widest"] += 1
                    audits["extra_inside_if_any_tied_counts"] += int(
                        not inside and any(x in b.names and y in b.names for b in tied[1:]))

            parts = after_payment(parts, part, x, y, t + 2)
            conditions = ordered_conditions(parts)
            next_width = len(conditions[0][1].names) if conditions else 0
            reducible = []
            for _, block in conditions:
                audits["joint_blocks_observed"] += 1
                nvars = len(block.groups)
                audits["widest_by_compressed_variables"] = max(audits["widest_by_compressed_variables"], nvars)
                audits["joint_blocks_over_eight_variables"] += int(nvars > 8)
                factors = block.factor()
                if len(factors) > 1:
                    reducible.append({"width": len(block.names), "variables": nvars,
                                      "factors": [list(factor.names) for factor in factors]})
            audits["joint_blocks_with_product"] += len(reducible)
            exact = ordered_conditions(parts, exact_products=True) if reducible else conditions
            exact_width = len(exact[0][1].names) if exact else 0
            if reducible:
                product_examples.append({"trial": i + 1, "birth": t, "stored_width": next_width,
                                         "exact_width": exact_width, "products": reducible})
            audits["rows_with_changed_width"] += int(next_width != exact_width)
            audits["rows_with_changed_inside"] += int(inside != exact_inside)
            trajectory.append({"t": t, "inside": inside, "width": next_width})
            exact_trajectory.append({"t": t, "inside": exact_inside, "width": exact_width})
        record.append(trajectory)
        record_exact_reading.append(exact_trajectory)
    for t, counts in enumerate(chances):
        total = sum((Fraction(*pair) * count for pair, count in counts.items()), start=Fraction(0))
        by_birth[t]["predicted_inside_given_live_families"] = float(total)
    return record, record_exact_reading, by_birth, audits, product_examples


def summarize(record, steps):
    bins, peaks, peaks_with_start = Counter(), Counter(), Counter()
    peaks_stopping_at_zero = Counter()
    losses, regrowth = 0, 0
    for trial in record:
        observed = [row for row in trial if "inside" in row]
        prefix = next((i for i, row in enumerate(observed) if not row["inside"]), len(observed))
        bins[prefix] += 1
        widths = [row["width"] for row in observed]
        peak = max(widths, default=0)
        peaks[peak] += 1
        peaks_with_start[max(10, peak)] += 1
        first_zero = next((i for i, width in enumerate(widths) if not width), len(widths))
        peaks_stopping_at_zero[max(widths[:first_zero], default=0)] += 1
        if first_zero < len(widths):
            losses += 1
            regrowth += int(any(widths[first_zero:]))
    return {
        "completed_trials": sum(len(trial) == steps and "end" not in trial[-1] for trial in record),
        "endings": dict(Counter(trial[-1]["end"] for trial in record if trial and "end" in trial[-1])),
        "observed_births": sum("inside" in row for trial in record for row in trial),
        "inside_births": sum(row.get("inside", False) for trial in record for row in trial),
        "initial_inside_streak_histogram": dict(sorted(bins.items())),
        "initial_inside_streak_at_least": {k: sum(n for size, n in bins.items() if size >= k)
                                          for k in (1, 2, 3, 5, 10)},
        "peak_width_histogram_after_births": dict(sorted(peaks.items())),
        "peak_width_histogram_including_start": dict(sorted(peaks_with_start.items())),
        "peak_width_histogram_if_stopped_at_first_absence": dict(sorted(peaks_stopping_at_zero.items())),
        "trials_below_50_after_births": sum(n for width, n in peaks.items() if width < 50),
        "trials_below_50_if_stopped_at_first_absence": sum(n for width, n in peaks_stopping_at_zero.items() if width < 50),
        "trials_with_no_condition_at_least_once": losses,
        "trials_with_a_condition_after_absence": regrowth,
    }


def compare(record, source):
    saved = json.loads(source.read_text())
    differences = []
    wrong = 0
    compared_rows = 0
    for i, (replayed, stored) in enumerate(zip(record, saved, strict=False)):
        row_count = max(len(replayed), len(stored))
        compared_rows += row_count
        for j in range(row_count):
            left = replayed[j] if j < len(replayed) else None
            right = stored[j] if j < len(stored) else None
            if left != right:
                wrong += 1
                if len(differences) < 10:
                    differences.append({"trial": i + 1, "row": j + 1, "stored": right, "replayed": left})
    return {"source": source.name, "source_sha256": sha256(source.read_bytes()).hexdigest(),
            "source_trials": len(saved), "compared_trials": min(len(saved), len(record)),
            "compared_rows": compared_rows, "different_rows": wrong, "examples": differences}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples", type=int, default=2000)
    parser.add_argument("--steps", type=int, default=30)
    parser.add_argument("--seed", type=int, default=13)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.samples < 1 or args.steps < 1:
        parser.error("at least one trial and one birth are required")

    began = perf_counter()
    start = study_start()
    initial_prefix = exact_initial_prefix(start)
    record, exact, by_birth, audits, products = replay(start, args.samples, args.steps, args.seed)
    summary = summarize(record, args.steps)
    result = {"seed": args.seed, "samples": args.samples, "steps": args.steps,
              "exact_initial_prefix": initial_prefix, "summary": summary, "audits": dict(audits),
              "by_birth": by_birth, "exact_products_same_payments": summarize(exact, args.steps),
              "reducible_stored_blocks": products,
              "replay_sha256": sha256(json.dumps(record, separators=(",", ":")).encode()).hexdigest(),
              "comparison": compare(record, args.source) if args.source else None,
              "elapsed_seconds": round(perf_counter() - began, 3),
              "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss}
    if args.output:
        with args.output.open("x") as handle:
            json.dump(result, handle, indent=2)
            handle.write("\n")
    print(json.dumps({k: v for k, v in result.items()
                      if k not in ("by_birth", "reducible_stored_blocks", "exact_products_same_payments")}))


if __name__ == "__main__":
    main()
