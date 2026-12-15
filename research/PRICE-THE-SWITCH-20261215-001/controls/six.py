"""Price the unmarked first services of a privately prepared even and odd six."""

from argparse import ArgumentParser
from collections import Counter
from functools import cache
from fractions import Fraction
import json
from math import prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
PRIOR = RESEARCH / "KEEP-THE-BLOCK-20261215-001/paired"
sys.path.insert(0, str(PRIOR))
from physical import Tape, literal_sizes, raw
from paired import compact, literal_parts, pay, prepayment_price


def from_saved():
    source = json.loads((PRIOR / "physical.json").read_text())
    tape = Tape()
    for row in source["all_prices"]:
        assert tape.spend(*row["paid"]) == tuple(row["new"])
        assert tape.rows[-1]["global_price"] == Fraction(row["global_price"])
    return tape, tuple(source["E"]), tuple(source["O"])


def odd_filter(tape, cohort):
    a = tape.spend(*cohort[:2])
    b = tape.spend(*cohort[2:4])
    tape.spend(a[0], b[0])
    tape.spend(cohort[4], a[1])


def from_private_six():
    tape = Tape()
    for pair in ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8)):
        initial = tape.spend(*pair)
    tape.confirm(initial, raw(tape.d, initial, (initial,), 0))
    a = tape.spend(*initial[:2])
    b = tape.spend(initial[2], a[0])
    c = tape.spend(a[1], b[0])
    d = tape.spend(a[2], b[1])
    groups = [c, d]
    triples = [initial[3:], a[3:]]
    # Remove the mixed four by its disjoint doubles and a cross of their issues.
    f = tape.spend(*b[2:4])
    g = tape.spend(*b[4:6])
    tape.spend(f[0], g[0])
    for _ in range(2):
        left, right, *groups = groups
        triples.extend((left[3:], right[3:]))
        groups.extend(tape.spend(x, y) for x, y in zip(left[:3], right[:3]))
    for cohort in groups:
        odd_filter(tape, cohort)
    evens = [tape.spend(*triple[:2]) for triple in triples]
    odd = tuple(triple[2] for triple in triples)
    assert len(tape.rows) == 41
    return tape, evens[0], odd


def local_table(diagram, state, names):
    missing = diagram.negate(state[0])
    outside = diagram.exists(missing, set(names))
    local = diagram.exists(missing, state[1] - set(names))
    assert diagram.and_(outside, local) == missing
    return local


def lowest_weight(diagram, root):
    @cache
    def visit(index):
        if index < 2:
            return 0 if index == 1 else float("inf")
        _, no, yes = diagram.nodes[index]
        return min(visit(no), 1 + visit(yes))

    return visit(root)


def part_spectra(diagram, state):
    census = Counter()
    for part in literal_parts(diagram, state):
        census[len(part), lowest_weight(diagram, local_table(diagram, state, part))] += 1
    return census


def rolling(tape, even, odd, count):
    tape.confirm(even, raw(tape.d, even, (even,), 0))
    tape.confirm(odd, raw(tape.d, odd, (), 1))
    baseline = part_spectra(tape.d, tape.state)
    n0 = len(tape.state[1])
    observed = {}
    for label, target, par, start_weight in (("even", even, 0, 2), ("odd", odd, 1, 1)):
        d, stored = compact(tape.d, {"state": tape.state})
        state = stored["state"]
        outside = (d.exists(d.negate(state[0]), set(target)), state[1] - set(target))
        rows = []
        current_names = set(target)
        old = target[2:]
        on_move = target[:2]
        latest = None
        for j in range(count):
            rank = len(tape.rows) + j
            new = tuple(range(9 + 6 * rank, 15 + 6 * rank))
            probability = prepayment_price(d, state, on_move)
            assert probability == Fraction(2, (n0 + 4 * j) * (5 + 4 * j))
            state, outcome = pay(d, state, on_move, new)
            assert outcome == "paid"
            current_names = (current_names - set(on_move)) | set(new)
            assert literal_sizes(d, state[0], current_names) == [len(current_names)]
            missing = d.negate(state[0])
            local = d.exists(missing, outside[1])
            assert d.and_(outside[0], local) == missing
            assert lowest_weight(d, local) == start_weight + j + 1
            dminus = baseline.copy()
            dminus[6, start_weight] -= 1
            dminus[10 + 4 * j, start_weight + j + 1] += 1
            assert d.and_(local, raw(d, current_names, (), 1 - ((par + j + 1) % 2))) == 0
            rows.append({"rank": rank + 1, "paid": on_move, "global_price": probability,
                         "active_name_count": len(current_names), "minimum_ones": start_weight + j + 1,
                         "spectrum": [[*key, val] for key, val in sorted((+dminus).items())]})
            if j == 0:
                on_move = (old[0], new[0])
            else:
                on_move = (latest[1], new[0])
            latest = new
            d, stored = compact(d, {"state": state, "outside": outside})
            state, outside = stored["state"], stored["outside"]
        observed[label] = rows

    def size_only(entries):
        counts = Counter()
        for size, _, multiplicity in entries:
            counts[size] += multiplicity
        return counts

    for left, right in zip(observed["even"], observed["odd"]):
        assert left["global_price"] == right["global_price"]
        assert left["active_name_count"] == right["active_name_count"]
        assert size_only(left["spectrum"]) == size_only(right["spectrum"])
        assert left["spectrum"] != right["spectrum"]
    return {"start_rank": len(tape.rows), "opening_N": n0, "even": even, "odd": odd,
            "both_global_prices": prod(row["global_price"] for row in observed["even"]), "observations": observed}


def run(pilot):
    first = rolling(*from_saved(), 1 if pilot else 4)
    if pilot:
        return {"saved_cut": first}
    tape, even, odd = from_private_six()
    result = rolling(tape, even, odd, 6)
    result["all_preparation_payments"] = tape.rows
    result["private_given_initial_even_six"] = prod(row["global_price"] * Fraction(32 + 4 * j, 6 + 4 * j)
                                                    for j, row in enumerate(tape.rows[6:]))
    result["all_preparation_global_price"] = prod(row["global_price"] for row in tape.rows)
    return {"saved_cut": first, "private_preparation": result}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2, default=str))
