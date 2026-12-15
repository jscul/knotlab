"""Bound what the next local passive issue can reveal about small preparations."""

from argparse import ArgumentParser
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
import json
from math import comb, log2
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "AFTER-RESET-20261214-001/panels"))
from retirement import Numbering, Replay, State, Diagram, SEED, literal_play, new_six, part_parity
from retirement import pair_types, rows_as_data, table_tree_key
from study import ordinary_stock, physical_parts, pair_weight
from passive import word_filter


ROLES = ("bare", "first_double", "old_old", "old_new", "new_new")
STAGES = (0, 1, 2, 2, 2)


@dataclass(frozen=True)
class Start:
    part: object
    fresh: frozenset
    residual: frozenset


def source_after(cut, fresh, old):
    part = cut.state.part_of(fresh[0])
    return Start(part, frozenset(fresh), frozenset(old) & part.names)


def second_pair(kind, original, issued):
    if kind == "old_old":
        return original[2], original[3]
    if kind == "old_new":
        return original[2], issued[0]
    assert kind == "new_new"
    return issued[0], issued[1]


def independent_host():
    maker = Numbering()
    stock = [tuple(range(3, 9)), maker.pay(1, 2)]
    ready = []
    for _ in range(3):
        left, right, *stock = stock
        stock.extend(maker.pay(left[i], right[i]) for i in range(4))
        ready.extend((left[4:], right[4:]))

    roots = [None] + [maker.pay(*pair) for pair in ready[:4]]
    initially_issued = [None, None]
    for root in roots[2:]:
        initially_issued.append(maker.pay(*root[:2]))
    pending = [maker.row(*ready[4]), maker.row(*roots[1][:2])]
    for kind, root, issued in zip(ROLES[2:], roots[2:], initially_issued[2:], strict=True):
        pending.append(maker.row(*second_pair(kind, root, issued)))
    roots[0] = pending[0].fresh

    before, _ = Replay.start().play(maker.tape)
    diagram = Diagram()
    allowed, live = literal_play(diagram, diagram.primitive(SEED), frozenset(SEED), before.tape)
    starts = []
    baseline = None
    prefixes = []
    for last, old in zip(pending, roots, strict=True):
        suffix = tuple(row for row in pending if row != last) + (last,)
        after, price = before.play(suffix)
        assert after.tape[-1].fresh == last.fresh
        assert sorted(map(len, after.state.parts)) == [2, 6, 10, 14, 14, 14, 48]
        relation = literal_play(diagram, allowed, live, suffix)
        baseline = relation if baseline is None else baseline
        assert relation == baseline
        starts.append(source_after(after, last.fresh, old))
        prefixes.append({"ordered_suffix": rows_as_data(suffix), "global_price": price})

    older = frozenset(initially_issued[2])
    assert older <= starts[2].part.names
    assert table_tree_key(starts[2].part, older) == table_tree_key(starts[2].part, starts[2].fresh)
    main = after.state.part_of(stock[0][0])
    assert main.names == frozenset(n for group in stock for n in group)
    assert len({table_tree_key(main, frozenset(group)) for group in stock}) == 1
    assert starts[0].part.names == starts[0].fresh and part_parity(starts[0].part) == 0
    assert [len(s.residual) for s in starts] == [6, 4, 2, 3, 4]
    evidence = {
        "ordered_common_prefix": rows_as_data(before.tape), "alternative_final_orders": prefixes,
        "global_sizes": [2, 6, 10, 14, 14, 14, 48],
        "fresh_marks": [tuple(sorted(x.fresh)) for x in starts],
        "residual_marks": [tuple(sorted(x.residual)) for x in starts],
        "interchangeable_older_issue_in_old_old": sorted(older),
        "older_ordinary_issues_in_other_part": stock,
    }
    older_main = Start(main, frozenset(stock[0]), frozenset(stock[0]))
    return starts, older_main, evidence


def old_odd_host():
    source = RESEARCH / "READ-THE-NEXT-SIX-20261212-001/exchange/roles.json"
    record = json.loads(source.read_text())
    old_names = tuple(record["groups"][0]["names"])
    maker = Numbering()
    for pair in record["pairs"]:
        maker.pay(*pair)
    cut, _ = Replay.start().play(maker.tape)
    part = cut.state.part_of(old_names[0])
    assert part.names == frozenset(old_names)
    diagram = Diagram()
    allowed, live = literal_play(diagram, diagram.primitive(SEED), frozenset(SEED), cut.tape)
    missing = diagram.negate(allowed)
    inside = diagram.exists(missing, live.difference(old_names))
    assert inside == word_filter(diagram, old_names, 1, True)
    assert missing == diagram.and_(inside, diagram.exists(missing, old_names))
    assert len({(n - 9) // 6 if n > 8 else -1 for n in old_names}) == 6
    starts = [source_after(cut, old_names, old_names)]
    first = maker.row(*old_names[:2])
    after = cut.pay(first)
    starts.append(source_after(after, first.fresh, old_names))
    for kind in ROLES[2:]:
        row = maker.row(*second_pair(kind, old_names, first.fresh))
        starts.append(source_after(after.pay(row), row.fresh, old_names))
    assert [len(s.part) for s in starts] == [6, 10, 14, 14, 14]
    assert [len(s.residual) for s in starts] == [6, 4, 2, 3, 4]
    return starts, {"source_names": old_names, "source_live_count": len(live),
                    "source_births": len(cut.tape), "mixed_odd_projection": True,
                    "actual_later_new_issues": [tuple(sorted(s.fresh)) for s in starts[1:]]}


def guarded_release(expected):
    evidence = []
    for role, target in zip(ROLES, expected, strict=True):
        maker, stock = ordinary_stock(3)
        source, outside, _ = stock
        a = maker.pay(*source[:2])
        b = maker.pay(*source[2:4])
        c = maker.pay(a[0], b[0])
        old = maker.pay(*source[4:])
        fresh = old
        private_group = set(old)
        private_births = 0
        if role != "bare":
            pair = old[:2]
            fresh = maker.pay(*pair)
            private_group.difference_update(pair)
            private_group.update(fresh)
            private_births += 1
        if role not in ("bare", "first_double"):
            pair = second_pair(role, old, fresh)
            fresh = maker.pay(*pair)
            private_group.difference_update(pair)
            private_group.update(fresh)
            private_births += 1
        inside = (set(a[1:]) | set(b[1:]) | set(c))
        before, _ = Replay.start().play(maker.tape)
        assert before.tape[-1].fresh == fresh
        part = before.state.part_of(fresh[0])
        exterior = part.names.difference(private_group, inside)
        assert len(part) == 40 + 4 * private_births and len(exterior) == 18
        diagram = Diagram()
        allowed, live = literal_play(diagram, diagram.primitive(SEED), frozenset(SEED), before.tape)
        missing = diagram.negate(allowed)
        assert all(diagram.and_(missing, word_filter(diagram, private_group, q ^ (private_births % 2), False))
                   for q in (0, 1))
        release = maker.row(a[1], outside[0])
        after = before.pay(release)
        _, live_after = literal_play(diagram, allowed, live, (release,))
        assert set(fresh) <= live_after and set(fresh).isdisjoint((release.x, release.y))
        detached = after.state.part_of(fresh[0])
        assert detached.names == private_group
        assert table_tree_key(detached, frozenset(fresh)) == table_tree_key(target.part, target.fresh)
        assert part_parity(detached) == private_births % 2
        full_scope = sorted(map(len, before.state.parts))
        assert len(full_scope) == 1
        evidence.append({
            "role": role, "prescribed_prefix": rows_as_data(before.tape),
            "release": (release.x, release.y, release.fresh), "new_part": sorted(private_group),
            "unspent_mark": fresh, "even_and_odd_entrance_before_release": True,
            "specified_release_chance": pair_weight(before.state, (release.x, release.y)),
            "all_guard_body_to_ordinary_exterior_chance": Fraction(len(inside) * len(exterior), comb(len(part), 2)),
        })
    return evidence


EVEN = ("even",)
ODD = ("odd",)


def add_vector(to, mass, scale=Fraction(1)):
    for index, weight in mass.items():
        to[index] += weight * scale


def add_open(frontier, part, mark, mass, weight=Fraction(1)):
    key = table_tree_key(part, mark)
    if key not in frontier:
        frontier[key] = (part, mark, defaultdict(Fraction))
    add_vector(frontier[key][2], mass, weight)


def census(starts, mark_type, horizon):
    """Use actual service timing, one step whenever the marked part is drawn."""
    frontier = {}
    output = defaultdict(lambda: defaultdict(Fraction))
    sizes = []
    for stage in range(horizon + 1):
        for index, birth in enumerate((*STAGES, 2) if len(starts) == 6 else STAGES):
            if stage == birth:
                start = starts[index]
                add_open(frontier, start.part, getattr(start, mark_type), {index: Fraction(1)})
        if stage == horizon:
            break
        next_frontier = {}
        proposals = 0
        fresh = new_six(609 + 6 * stage)
        for part, tracked, mass in frontier.values():
            origin = State.from_parts((part,))
            pair_count = comb(len(part), 2)
            seen = 0
            for pair, multiplicity in pair_types(part, tracked):
                proposals += 1
                seen += multiplicity
                price = Fraction(multiplicity, pair_count)
                after = origin.copy()
                after.step(*pair, fresh)
                remaining = tracked.difference(pair)
                if not remaining:
                    current = after.part_of(fresh[0])
                    if len(current) == 6:
                        key = EVEN if part_parity(current) == 0 else ODD
                    else:
                        key = ("retired", table_tree_key(current, frozenset(fresh)))
                    add_vector(output[key], mass, price)
                else:
                    current = after.part_of(min(remaining))
                    assert remaining <= current.names
                    if len(current) == 2:
                        # The next service there spends both old names and settles the result.
                        key = EVEN if part_parity(current) == 1 else ODD
                        add_vector(output[key], mass, price)
                    else:
                        add_open(next_frontier, current, remaining, mass, price)
            assert seen == pair_count
        frontier = next_frontier
        sizes.append({"stage": stage + 1, "local_pair_types": proposals, "open_relations": len(frontier)})

    for key, (_, _, mass) in frontier.items():
        add_vector(output[("unresolved", key)], mass)
    assert [sum(row.get(i, 0) for row in output.values()) for i in range(len(starts))] == [1] * len(starts)
    return output, sizes


GRID = 256
LOG_SCALE = 1 << 20


def ln_interval(x):
    z = (x - 1) / (x + 1)
    square = z * z
    power = z
    lower = Fraction()
    for j in range(10):
        lower += 2 * power / (2 * j + 1)
        power *= square
    upper = lower + 2 * power / (21 * (1 - square))
    return lower, upper


@cache
def log2_endpoint(index):
    low, high = ln_interval(Fraction(index, GRID))
    two_low, two_high = ln_interval(Fraction(2))
    return low / two_high, high / two_low


@cache
def log2_bounds(x):
    """Enclose a log using integer mantissa ranges and the positive atanh series."""
    assert x > 0
    n, d = x.numerator, x.denominator
    e = n.bit_length() - d.bit_length()
    m = x / (1 << e) if e >= 0 else x * (1 << -e)
    if m < 1:
        e -= 1
        m *= 2
    index = int(m * GRID)
    assert GRID <= index < 2 * GRID
    a, _ = log2_endpoint(index)
    _, b = log2_endpoint(index + 1)
    low = (e + a) * LOG_SCALE
    high = (e + b) * LOG_SCALE
    return Fraction(low.numerator // low.denominator, LOG_SCALE), Fraction(-(-high.numerator // high.denominator), LOG_SCALE)


def calculate_bounds(output, prior, columns):
    rows = [tuple(p.get(i, Fraction(0)) for i in columns) for p in output.values()]
    overlap = sum(min(row) for row in rows)
    envelope = sum(max(row) for row in rows)
    info = Fraction()
    upper_reference = [Fraction()] * len(prior)
    individual_even = [output.get(EVEN, {}).get(i, Fraction()) for i in columns]
    individual_open = [
        sum(p.get(i, Fraction()) for key, p in output.items() if key[0] == "unresolved")
        for i in columns
    ]
    for row in rows:
        mean = sum(p * r for p, r in zip(prior, row, strict=True))
        if not mean:
            continue
        for i, p in enumerate(row):
            if p:
                _, hi = log2_bounds(p / mean)
                upper_reference[i] += p * hi
                info += prior[i] * p * hi
    _, entropy = log2_bounds(Fraction(len(prior)))
    _, log_envelope = log2_bounds(envelope)
    lower = Fraction()
    for i in range(len(prior)):
        for j in range(len(prior)):
            gap = individual_even[i] - individual_even[j] - individual_open[j]
            if gap > 0:
                # Binary Pinsker in bits is at least 2 times the squared gap.
                lower = max(lower, 2 * prior[i] * prior[j] * gap**2 / (prior[i] + prior[j]))
    return {
        "prior": prior, "columns": columns, "confirmed_even": individual_even,
        "unresolved": individual_open, "matched_output_or_future_mass": overlap,
        "sum_of_outputwise_maxima": envelope, "full_output_lower_bits": lower,
        "full_output_upper_bits_for_prior": min(info, (1 - overlap) * entropy),
        "full_output_upper_bits_any_prior_on_columns": min(max(upper_reference), log_envelope, (1 - overlap) * entropy),
    }


def reference_certificate(output, columns):
    """Choose a reference numerically, then bound its information radius with rational arithmetic."""
    rational_rows = [tuple(p.get(i, Fraction()) for i in columns) for p in output.values()]
    rows = [tuple((i, float(p)) for i, p in enumerate(row) if p) for row in rational_rows]
    prior = [1.0 / len(columns)] * len(columns)
    best = prior[:]
    best_radius = float("inf")
    for _ in range(40):
        divergences = [0.0] * len(columns)
        for row in rows:
            if not row:
                continue
            reference = sum(prior[i] * p for i, p in row)
            for i, p in row:
                divergences[i] += p * log2(p / reference)
        radius = max(divergences)
        if radius < best_radius:
            best = prior[:]
            best_radius = radius
        proposed = [p * 2**d for p, d in zip(prior, divergences, strict=True)]
        prior = [p / sum(proposed) for p in proposed]

    weights = [max(1, round(2**20 * p)) for p in best]
    exact = [Fraction(w, sum(weights)) for w in weights]
    upper = [Fraction() for _ in columns]
    for row in rational_rows:
        reference = sum(p * q for p, q in zip(row, exact, strict=True))
        for i, p in enumerate(row):
            if p:
                _, hi = log2_bounds(p / reference)
                upper[i] += p * hi
    return {"rational_reference_mixture": exact, "row_relative_entropy_upper_bits": upper,
            "full_output_upper_bits_any_prior": max(upper)}


def prespecified_mix():
    return (Fraction(2, 15), Fraction(8, 15), Fraction(1, 3))


def summarize(starts, mark_type, horizon, releases=None):
    output, layers = census(starts, mark_type, horizon)
    all_five = tuple(range(5))
    result = {"layers": layers, "output_cells": len(output),
              "uniform_five": calculate_bounds(output, (Fraction(1, 5),) * 5, all_five)}
    if len(starts) == 6:
        result["uniform_five_plus_one_older"] = calculate_bounds(output, (Fraction(1, 6),) * 6, tuple(range(6)))
        result["optimized_five_reference"] = reference_certificate(output, all_five)
        result["optimized_six_reference"] = reference_certificate(output, tuple(range(6)))
    if releases is not None:
        posterior = tuple(p / sum(releases) for p in releases)
        result["given_guard_release"] = calculate_bounds(output, posterior, all_five)
        flagged = {
            ("guard_release", *key): {i: p.get(i, 0) * releases[i] for i in all_five}
            for key, p in output.items()
        }
        for i, probability in enumerate(releases):
            flagged["all_other_first_draws", i] = {i: 1 - probability}
        result["unresolved_without_guard_release"] = [1 - p for p in releases]
        result["guarded_starts_full_information_upper_bits"] = calculate_bounds(
            flagged, (Fraction(1, 5),) * 5, all_five,
        )["full_output_upper_bits_for_prior"]
    if mark_type == "residual":
        weights = prespecified_mix()
        for cell in output.values():
            assert cell.get(0, 0) == cell.get(1, 0)
            assert cell.get(0, 0) == sum(w * cell.get(i, 0) for i, w in zip((2, 3, 4), weights, strict=True))
        result["uniform_three_mixture_vertices"] = calculate_bounds(output, (Fraction(1, 3),) * 3, (2, 3, 4))
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--horizon", type=int, default=5)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--skip-odd", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    horizon = 3 if args.pilot else args.horizon
    assert horizon >= 2
    even, older, host = independent_host()
    guarded = guarded_release(even)
    release_probabilities = tuple(x["all_guard_body_to_ordinary_exterior_chance"] for x in guarded)
    report = {
        "service_horizon_from_bare_entrance": horizon,
        "roles": ROLES,
        "physical_host": host,
        "even_fresh": summarize([*even, older], "fresh", horizon, release_probabilities),
        "even_residual": summarize(even, "residual", horizon),
        "guarded_release": guarded,
    }
    if not args.skip_odd:
        odd, evidence = old_odd_host()
        report["older_odd_source"] = evidence
        report["odd_older_or_fresh"] = summarize(odd, "fresh", horizon)
        report["odd_residual"] = summarize(odd, "residual", horizon)
    rendered = json.dumps(report, indent=2, default=str) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        with args.output.open("x") as stream:
            stream.write(rendered)


if __name__ == "__main__":
    main()
