"""Independent checks of the small retirement census and its certificates."""

import argparse
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from functools import cache
import gc
from itertools import combinations
import json
from math import comb
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
SAMPLE = HERE.parent / "sample"
sys.path[:0] = [str(RESEARCH / "PASS-THE-ODDS-20261214-001/repeat"), str(SAMPLE)]
from replay import Decisions as Literal, apply, offers, seed, six, truth
from transmission import State, census, independent_host, new_six, old_odd_host, part_parity


def play(diagram, stage, rows):
    for a, b, fresh in rows:
        assert offers(diagram, stage, (a, b))
        stage = apply(diagram, stage, (a, b), tuple(fresh))
    return stage


def component(diagram, stage, anchor):
    return frozenset([anchor] + [other for other in stage.live if other != anchor
                                 and offers(diagram, stage, (anchor, other))])


def local_missing(diagram, stage, names):
    whole = diagram.negate(stage.allowed)
    outside = set(stage.live).difference(names)
    root = diagram.forget(whole, outside)
    return root, diagram.conjoin(root, diagram.forget(whole, names)) == whole


def flat_truth(diagram, root, order):
    """Bit masks representing the truth table in an explicit physical matching."""
    total = (1 << (1 << len(order))) - 1
    where = {name: i for i, name in enumerate(order)}
    stripes = []
    for i in range(len(order)):
        width = 1 << i
        stripes.append((((1 << width) - 1) << width) * (total // ((1 << (2 * width)) - 1)))

    @cache
    def read(node):
        if node < 2:
            return total if node else 0
        name, lo, hi = diagram.nodes[node]
        stripe = stripes[where[name]]
        return read(lo) & (total ^ stripe) | read(hi) & stripe

    return read(root)


def ordered_slots(whole, residual, fresh):
    residual = set(residual).difference(fresh)
    rest = set(whole).difference(residual, fresh)
    return tuple(sorted(residual)) + tuple(sorted(rest)) + tuple(sorted(fresh))


def host_check(record):
    panel = record["physical_host"]
    d = Literal()
    prefix = play(d, seed(d), panel["ordered_common_prefix"])
    original = None
    targets = []
    for schedule, fresh, residual in zip(panel["alternative_final_orders"], panel["fresh_marks"],
                                         panel["residual_marks"], strict=True):
        stage = prefix
        price = Fraction(1)
        for a, b, issue in schedule["ordered_suffix"]:
            local = component(d, stage, a)
            assert b in local
            price *= Fraction(2, len(stage.live) * (len(local) - 1))
            stage = play(d, stage, [(a, b, issue)])
        assert price == Fraction(schedule["global_price"])
        assert set(fresh) == set(stage.knots[-1].issued)
        same_present = stage.allowed, frozenset(stage.live)
        original = same_present if original is None else original
        assert same_present == original
        group = component(d, stage, fresh[0])
        order = ordered_slots(group, residual, fresh)
        predicate, independent = local_missing(d, stage, group)
        assert independent
        targets.append((group, order, flat_truth(d, predicate, order), stage, d))
    remaining = set(stage.live)
    parts = []
    while remaining:
        part = component(d, stage, min(remaining))
        assert part <= remaining
        remaining.difference_update(part)
        parts.append(len(part))
    assert sorted(parts) == panel["global_sizes"]
    older = panel["interchangeable_older_issue_in_old_old"]
    group, _, expected, _, _ = targets[2]
    order = ordered_slots(group, panel["residual_marks"][2], older)
    assert flat_truth(d, local_missing(d, stage, group)[0], order) == expected
    return targets


def guard_check(record, targets):
    checks = []
    for supplied, (_, order, target, _, _) in zip(record["guarded_release"], targets, strict=True):
        d = Literal()
        rows = supplied["prescribed_prefix"]
        stage = play(d, seed(d), rows)
        a, b, c, old = (row[2] for row in rows[4:8])
        body_groups = (a[1:], b[1:], c)
        private = set(supplied["new_part"])
        fresh = supplied["unspent_mark"]
        outside = set(stage.live).difference(private, *body_groups)
        exterior_groups = [tuple(n for n in k.issued if n in outside) for k in stage.knots]
        exterior_groups = [g for g in exterior_groups if g]
        s = len(stage.live)
        assert component(d, stage, fresh[0]) == set(stage.live)
        assert len(outside) == 18 and sum(map(len, body_groups)) == 16
        assert Fraction(16 * 18, comb(s, 2)) == Fraction(supplied["all_guard_body_to_ordinary_exterior_chance"])
        assert Fraction(1, comb(s, 2)) == Fraction(supplied["specified_release_chance"])
        missing = d.negate(stage.allowed)
        assert all(d.conjoin(missing, truth(d, private, range(parity, len(private) + 1, 2))) for parity in (0, 1))
        target_order = ordered_slots(private, set(old) & private, fresh)
        assert len(target_order) == len(order)
        for g in body_groups:
            for h in exterior_groups:
                release = (g[0], h[0], tuple(supplied["release"][2]))
                after = play(d, stage, [release])
                predicate, independent = local_missing(d, after, private)
                assert independent and component(d, after, fresh[0]) == private
                assert flat_truth(d, predicate, target_order) == target
        checks.append(len(body_groups) * len(exterior_groups))
    return checks


def parity_piece(diagram, part):
    """Translate table equations to a literal projected relation."""
    network = part._network
    rel = 1
    auxiliary = {link: 2000 + i for i, link in enumerate(network.links)}
    for table in network.tables.values():
        variables = tuple(sorted(table.names | table.links))
        names = [auxiliary.get(v, v) for v in variables]
        term = truth(diagram, names, range(table.parity, len(variables) + 1, 2))
        for forbidden in table.excluded:
            assignment = 1
            for v, name in zip(variables, names, strict=True):
                assignment = diagram.conjoin(assignment, diagram.node(name, int(v not in forbidden), int(v in forbidden)))
            term = diagram.conjoin(term, diagram.negate(assignment))
        rel = diagram.conjoin(rel, term)
    return diagram.forget(rel, set(auxiliary.values()))


def all_first_payments(starts, targets):
    counts = []
    for start, (part, _, _, whole, d) in zip(starts, targets, strict=True):
        assert start.part.names == part
        root, independent = local_missing(d, whole, part)
        assert independent and parity_piece(d, start.part) == root
        local = replace(whole, allowed=d.negate(root), live=tuple(sorted(part)))
        fresh = new_six(759)
        native = State.from_parts((start.part,))
        result = Counter()
        for pair in combinations(sorted(part), 2):
            assert offers(d, local, pair)
            after = apply(d, local, pair, fresh)
            reduced = native.copy()
            reduced.step(*pair, fresh)
            remaining = start.fresh.difference(pair)
            anchor = min(remaining) if remaining else fresh[0]
            reduced_part = reduced.part_of(anchor)
            found = component(d, after, anchor)
            assert found == reduced_part.names and remaining <= found
            missing, independent = local_missing(d, after, found)
            assert independent and parity_piece(d, reduced_part) == missing
            result[len(found), len(remaining), part_parity(reduced_part)] += 1
        counts.append({"pairs": sum(result.values()), "shapes": sorted(result.items())})
    return counts


def odd_check(record):
    source = json.loads((RESEARCH / "READ-THE-NEXT-SIX-20261212-001/exchange/roles.json").read_text())
    d = Literal()
    stage = play(d, seed(d), [(a, b, six(9 + 6 * i)) for i, (a, b) in enumerate(source["pairs"])])
    old = tuple(record["older_odd_source"]["source_names"])
    assert len(source["pairs"]) == 41 and len(stage.live) == 172
    predicate, separate = local_missing(d, stage, old)
    assert separate and predicate == truth(d, old, (1, 3, 5))
    starts, _ = old_odd_host()
    assert parity_piece(d, starts[0].part) == predicate
    fresher = record["older_odd_source"]["actual_later_new_issues"]
    first = play(d, stage, [(*old[:2], fresher[0])])
    for idx, pair in enumerate((None, old[2:4], (old[2], fresher[0][0]), fresher[0][:2])):
        local = first if pair is None else play(d, first, [(*pair, fresher[idx])])
        part = starts[idx + 1].part
        projected, separated = local_missing(d, local, part.names)
        assert separated and part.names == component(d, local, fresher[idx][0])
        assert parity_piece(d, part) == projected
    return True


def alternating_log(z):
    """Enclose log(1+z) by adjoining its next series term, for 0 <= z <= 1/2."""
    assert 0 <= z <= Fraction(1, 2)
    value = Fraction()
    term = z
    for j in range(1, 25):
        value += term / j if j % 2 else -term / j
        term *= z
    return value, value + term / 25


def log_endpoint(m):
    if m <= Fraction(3, 2):
        return alternating_log(m - 1)
    a, b = alternating_log(Fraction(1, 2))
    c, d = alternating_log(m * Fraction(2, 3) - 1)
    return a + c, b + d


@cache
def endpoint(index):
    m = Fraction(index, 4096)
    lo, hi = log_endpoint(m)
    low_2, high_2 = log_endpoint(Fraction(2))
    return lo / high_2, hi / low_2


@cache
def log2_upper(value):
    exp = value.numerator.bit_length() - value.denominator.bit_length()
    m = value * Fraction(2) ** -exp
    if m < 1:
        m *= 2
        exp -= 1
    assert 1 <= m < 2
    hi = endpoint(int(4096 * m) + 1)[1] + exp
    scale = 1 << 24
    return Fraction(-(-hi.numerator * scale // hi.denominator), scale)


def certify(rows, reference):
    output = [Fraction()] * len(reference)
    for row in rows:
        weight = sum(p * q for p, q in zip(row, reference, strict=True))
        for i, p in enumerate(row):
            if p:
                output[i] += p * log2_upper(p / weight)
    return output


def certificate_checks(record, cells):
    width = len(next(iter(cells.values())))
    rows = [tuple(map(Fraction, row)) for row in cells.values()]
    assert [sum(row[i] for row in rows) for i in range(width)] == [1] * width
    assert len(rows) == record["even_fresh"]["output_cells"]
    for name, num in (("uniform_five", 5), ("uniform_five_plus_one_older", 6)):
        stats = record["even_fresh"][name]
        even = tuple(map(Fraction, cells["('even',)"][:num]))
        open_mass = tuple(sum(Fraction(v[i]) for k, v in cells.items() if k.startswith("('unresolved',"))
                          for i in range(num))
        assert tuple(map(Fraction, stats["confirmed_even"])) == even
        assert tuple(map(Fraction, stats["unresolved"])) == open_mass
        assert Fraction(stats["matched_output_or_future_mass"]) == sum(min(v[:num]) for v in rows)
        assert Fraction(stats["sum_of_outputwise_maxima"]) == sum(max(v[:num]) for v in rows)
    a = record["even_fresh"]
    answer = {}
    for name, cols in (("optimized_five_reference", 5), ("optimized_six_reference", 6)):
        published = a[name]
        prior = tuple(map(Fraction, published["rational_reference_mixture"]))
        assert sum(prior) == 1
        values = certify((r[:cols] for r in rows), prior)
        assert all(x <= Fraction(y) for x, y in zip(values, published["row_relative_entropy_upper_bits"], strict=True))
        answer[name] = float(max(values))
    for name in ("uniform_five", "uniform_five_plus_one_older", "given_guard_release"):
        section = a[name]
        p = tuple(map(Fraction, section["prior"]))
        upper = sum(x * y for x, y in zip(p, certify((r[:len(p)] for r in rows), p), strict=True))
        assert upper <= Fraction(section["full_output_upper_bits_for_prior"])
        answer[name] = float(upper)
    releases = [Fraction(r["all_guard_body_to_ordinary_exterior_chance"]) for r in record["guarded_release"]]
    guard_rows = [tuple(p * q for p, q in zip(row[:5], releases, strict=True)) for row in rows]
    guard_rows += [tuple(1 - releases[i] if i == j else Fraction() for i in range(5)) for j in range(5)]
    uniform_result = sum(certify(guard_rows, (Fraction(1, 5),) * 5)) / 5
    assert uniform_result <= Fraction(a["guarded_starts_full_information_upper_bits"])
    answer["guarded_full_uniform"] = float(uniform_result)
    open_rows = [tuple(map(Fraction, v)) for k, v in cells.items() if k.startswith("('unresolved',")]
    clamped = [sum(r[i] for r in open_rows) for i in range(width)]
    even = tuple(map(Fraction, cells["('even',)"]))
    for i, j in combinations(range(width), 2):
        shared = sum(min(row[i], row[j]) for row in open_rows)
        assert even[i] - even[j] - clamped[j] + shared < 0 < even[i] - even[j] + clamped[i] - shared
    return answer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--fresh-cells", type=Path)
    args = parser.parse_args()
    record = json.loads((SAMPLE / "results.json").read_text())
    starts, older, _ = independent_host()
    targets = host_check(record)
    payment_rows = all_first_payments(starts[:1], targets[:1]) if args.pilot else all_first_payments(starts, targets)
    output = {"same_literal_host": True, "all_first_payments": payment_rows}
    if not args.pilot:
        output["guard_classes_per_role"] = guard_check(record, targets)
        output["odd_source_and_four_fresh_controls"] = odd_check(record)
    del targets
    gc.collect()
    if not args.pilot or args.fresh_cells:
        if args.fresh_cells:
            cells = json.loads(args.fresh_cells.read_text())["cells"]
        else:
            found, _ = census([*starts, older], "fresh", 7)
            cells = {repr(k): [str(row.get(i, 0)) for i in range(6)] for k, row in found.items()}
        output["independent_fresh_certificate_upper_bits"] = certificate_checks(record, cells)
    print(json.dumps(output, separators=(",", ":")))


if __name__ == "__main__":
    main()
