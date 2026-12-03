"""Rebuild the three stages and check their minimum break counts."""

import argparse
import json
import resource
from itertools import product
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
RESEARCH = STUDY.parent
P6 = tuple((i, i, j) for i in range(3) for j in (i, (i + 1) % 3))
SEVEN = ((0, 0, 1), (0, 1, 2), (0, 2, 1), (0, 2, 2), (1, 1, 0), (1, 1, 2), (2, 2, 2))
THREE_BITS = tuple(product((0, 1), repeat=3))


def compose_words(outer, inner, width):
    return {tuple(width * a + b for a, b in zip(t, u)) for t, u in product(outer, inner)}


def tied_words():
    """Use the written exchange on equal-index crossings and seven knots on the others."""
    words = set()
    for i in range(3):
        unshifted = compose_words([(i, i, i)], set(P6) - {(0, 0, 0)}, 3)
        joining = compose_words([((i - 1) % 3, i, i)], product((0,), (1, 2), (1, 2)), 3)
        shifted = compose_words([(i, i, (i + 1) % 3)], SEVEN, 3)
        words.update(unshifted | joining | shifted)
    return words


def names(words, height):
    return sorted(tuple(g * 3**height + u for g, u in enumerate(word)) for word in words)


def stages():
    tied = tied_words()
    plain_two = compose_words(P6, P6, 3)
    yield "the tied layer S2 (height 2)", names(tied, 2), 2
    yield "P6^4 (height 4, control)", names(compose_words(plain_two, plain_two, 9), 4), 4
    yield "rule B, S2 (x) S2 (height 4)", names(compose_words(tied, tied, 9), 4), 4


def groups_of_three(values):
    return zip(values[::3], values[1::3], values[2::3])


def read_state(state, height):
    readings = {height: state}
    for layer in range(height - 1, -1, -1):
        readings[layer] = tuple(int(sum(triple) >= 2) for triple in groups_of_three(readings[layer + 1]))
    return readings


def broken_knots(state, knots):
    return [k for k in knots if state[k[0]] == state[k[1]] == state[k[2]]]


def rejecting_literals(variables, bits):
    return [(-variable if bit else variable) for variable, bit in zip(variables, bits)]


class BreakFormula:
    def __init__(self, knots, height):
        self.knots = knots
        self.height = height
        self.size = 3 ** (height + 1)
        self.clauses = []
        next_var = self.size + 1
        current = list(range(1, next_var))
        while len(current) > 3:
            next_level = []
            for triple in groups_of_three(current):
                for bits in THREE_BITS:
                    result = next_var if sum(bits) >= 2 else -next_var
                    self.clauses.append([*rejecting_literals(triple, bits), result])
                next_level.append(next_var)
                next_var += 1
            current = next_level
        self.top = current

        self.breaks = {}
        for knot in knots:
            triple = [x + 1 for x in knot]
            self.breaks[knot] = next_var
            for bits in THREE_BITS:
                result = next_var if len(set(bits)) == 1 else -next_var
                self.clauses.append([*rejecting_literals(triple, bits), result])
            next_var += 1

    def solver(self, maximum, top_equal):
        solver = Solver(name="mc", bootstrap_with=self.clauses)
        if top_equal:
            a, b, c = self.top
            for clause in ((-a, b), (a, -b), (-b, c), (b, -c)):
                solver.add_clause(clause)
        solver.add_atmost(list(self.breaks.values()), maximum)
        return solver

    def witness(self, solver):
        positive = set(solver.get_model())
        state = tuple(int(x in positive) for x in range(1, self.size + 1))
        broken = broken_knots(state, self.knots)
        assert broken == [k for k, flag in self.breaks.items() if flag in positive]
        return state, broken


def checked_witness(formula, solver):
    state, broken = formula.witness(solver)
    readings = read_state(state, formula.height)
    assert len(set(readings[0])) == 1
    width = 3**formula.height
    result = {
        "broken_knots": broken,
        "state_by_group": ["".join(map(str, state[i : i + width])) for i in range(0, len(state), width)],
        "top": readings[0],
    }
    if formula.height == 4:
        result["height_two_readings"] = readings[2]
    return result


def check_margin(formula, recorded):
    checks = []
    independent = None
    least = None
    for maximum in range(3):
        t0 = perf_counter()
        with formula.solver(maximum, top_equal=True) as solver:
            exists = solver.solve()
            checks.append({"maximum": maximum, "exists": exists, "seconds": perf_counter() - t0})
            if exists:
                independent = checked_witness(formula, solver)
                assert len(independent["broken_knots"]) == maximum
                least = maximum
                break

    named = sorted(map(tuple, recorded["one such set"]))
    t0 = perf_counter()
    named_witness = None
    if all(k in formula.breaks for k in named):
        with formula.solver(len(named), top_equal=True) as solver:
            if solver.solve(assumptions=[formula.breaks[k] for k in named]):
                named_witness = checked_witness(formula, solver)
                assert named_witness["broken_knots"] == named

    return {
        "knots": len(formula.knots),
        "least_break_count": least,
        "bounds_checked": checks,
        "independent_witness": independent,
        "recorded_witness": named_witness,
        "seconds_to_check_recorded_witness": perf_counter() - t0,
        "recorded_counts_match": {
            "knots": len(formula.knots) == recorded["knots"],
            "least_break_count": least == recorded["fewest knots a top-equal state breaks"],
            "one_such_set": named_witness is not None,
        },
    }


def check_forcing(formula, limit):
    start = perf_counter()
    forced = []
    asked = formula.knots[:limit]
    with formula.solver(1, top_equal=False) as solver:
        build_seconds = perf_counter() - start
        start = perf_counter()
        for knot in asked:
            if solver.solve(assumptions=[formula.breaks[knot]]):
                _, broken = formula.witness(solver)
                assert broken == [knot]
            else:
                forced.append(knot)
        query_seconds = perf_counter() - start
    return {
        "tested": len(asked),
        "forced": len(forced),
        "single_break_witnesses_checked": len(asked) - len(forced),
        "build_seconds": build_seconds,
        "query_seconds": query_seconds,
        "untested": len(formula.knots) - len(asked),
    }


def decode_product(knot, height):
    width = 3**height
    return {
        "parent": tuple(x // width for x in knot),
        "copy_knot": tuple(g * width + x % width for g, x in enumerate(knot)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="time the full stage checks and a 96-knot forcing prefix")
    parser.add_argument("--forcing-limit", type=int, default=2304)
    args = parser.parse_args()
    start = perf_counter()
    raw = json.loads((STUDY / "out" / "measure.json").read_text())
    log_lines = (STUDY / "out" / "measure.log").read_text().splitlines()
    rows = {}
    for (name, knots, height), line in zip(stages(), log_lines, strict=True):
        t0 = perf_counter()
        formula = BreakFormula(knots, height)
        build_seconds = perf_counter() - t0
        recorded = raw[name]
        row = check_margin(formula, recorded)
        row["build_seconds"] = build_seconds
        row["recorded_cumulative_seconds"] = recorded["seconds"]
        row["recorded_row_matches_log"] = line == (
            f"{name} {recorded['knots']} {recorded['fewest knots a top-equal state breaks']} "
            f"{recorded['one such set']} {recorded['seconds']}"
        )
        if name.startswith("rule B"):
            pair = recorded["one such set"]
            row["pair_decoded"] = [decode_product(knot, 2) for knot in pair]
            left, right = row["pair_decoded"]
            row["distinctions_shared_by_parents"] = sorted(set(left["parent"]) & set(right["parent"]))
            tied = names(tied_words(), 2)
            row["decoded_knots_in_tied_layer"] = all(
                item["parent"] in tied and item["copy_knot"] in tied for item in row["pair_decoded"]
            )
            for witness_key in ("recorded_witness", "independent_witness"):
                witness = row[witness_key]
                if witness:
                    witness["height_two_knots_broken"] = broken_knots(witness["height_two_readings"], tied)
                    witness["knots_decoded"] = [decode_product(knot, 2) for knot in witness["broken_knots"]]
            limit = min(96, args.forcing_limit) if args.pilot else args.forcing_limit
            row["forced_by_others"] = check_forcing(formula, limit)
            previous = RESEARCH / "TIE-EVERY-20261203-001" / "referee-R1" / "structural_counts.json"
            prior = json.loads(previous.read_text())["all law deletions"]
            row["earlier_forced_count"] = prior["knots tested"] - prior["single violations checked against original laws"]
            if row["forced_by_others"]["untested"] == 0:
                row["forced_count_matches_earlier"] = row["forced_by_others"]["forced"] == row["earlier_forced_count"]
        rows[name] = row
    assert rows.keys() == raw.keys()
    results = {
        "rows": rows,
        "peak_memory_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "wall_seconds": perf_counter() - start,
    }
    if not args.pilot:
        (HERE / "margin_counts.json").write_text(json.dumps(results, indent=2) + "\n")
    for name, row in rows.items():
        named = row["recorded_witness"]
        print(name, row["knots"], row["least_break_count"], named["broken_knots"] if named else None)
        print("build seconds", row["build_seconds"], "bounds", row["bounds_checked"])
        print("recorded witness seconds", row["seconds_to_check_recorded_witness"])
        if "forced_by_others" in row:
            print("forcing", row["forced_by_others"])
    print("wall seconds", results["wall_seconds"], "peak memory KiB", results["peak_memory_kib"])


if __name__ == "__main__":
    main()
