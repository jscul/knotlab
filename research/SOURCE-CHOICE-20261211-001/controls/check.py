"""Literal six-name controls for free continuations and finite changes."""

import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from subprocess import run
import sys
from time import monotonic

from pysat.card import ITotalizer
from pysat.solvers import Solver

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001/replay"))
from diagram import Diagram


SEED = tuple(range(1, 7))
PAIR_WORDS = {(0, 1), (1, 0)}
CAP = 12


@dataclass(frozen=True)
class Fixture:
    kind: str
    knots: tuple
    cuts: tuple
    mixed: dict
    attachment: tuple
    followed_pairs: tuple
    first_tie: int | None


def paired(names):
    assert len(names) % 2 == 0
    return tuple(zip(names[::2], names[1::2]))


def put_pairs(values, pairs):
    for a, b in pairs:
        assert a not in values and b not in values
        values[a], values[b] = 0, 1


def make(kind, layers):
    knots = [SEED]
    values = {}
    followed = []

    def birth(pair):
        first_fresh = max(knots[-1]) + 1
        newcomers = tuple(range(first_fresh, first_fresh + 4))
        knots.append((*pair, *newcomers))
        return newcomers

    if kind == "cross_makers":
        first = birth((1, 2))
        attachment = (3, first[0])
        front = paired(birth(attachment))
        values.update(zip(range(1, 11), (0, 1, 0, 1, 1, 0, 1, 0, 0, 1)))
        put_pairs(values, front)
        first_tie = 2
        followed.append(attachment)
    else:
        seed_pairs = paired(SEED)
        put_pairs(values, seed_pairs)
        attachment = seed_pairs[0]
        front = (attachment,) if kind == "permanent_free" else seed_pairs
        first_tie = None if kind == "permanent_free" else 1

    cuts = []
    for generation in range(1, layers + 1):
        followed.extend(front)
        nxt = []
        for pair in front:
            children = paired(birth(pair))
            put_pairs(values, children)
            nxt.extend(children[:1] if kind == "permanent_free" else children)
        front = tuple(nxt)
        if generation >= 2:
            cuts.append((generation, len(knots), front))

    assert all(sum(values[n] for n in knot) == 3 for knot in knots)
    return Fixture(kind, tuple(knots), tuple(cuts), values, attachment, tuple(followed), first_tie)


def available(knots):
    occurs = Counter(n for row in knots for n in row)
    assert all(d in (1, 2) for d in occurs.values())
    return tuple(sorted(n for n, degree in occurs.items() if degree == 1))


def verify_every_birth(knots):
    diagram = Diagram()
    allowed = diagram.physical_knot(knots[0])
    seen = set(knots[0])
    present = seen.copy()
    for step, row in enumerate(knots, 1):
        if step > 1:
            a, b, *fresh = row
            assert {a, b} <= present and not seen.intersection(fresh)
            joint = diagram.both(allowed, diagram.physical_knot(row))
            allowed = diagram.hide(diagram.hide(joint, a), b)
            seen.update(fresh)
            present.difference_update((a, b))
            present.update(fresh)
        assert present == set(available(knots[:step]))
        assert allowed not in (0, 1)
        assert all(diagram.hide(allowed, n) == 1 for n in present)
    return {"checked_prefixes": len(knots), "BDD_nodes": len(diagram.nodes)}


def clauses(knots):
    result = []
    for row in knots:
        assert len(set(row)) == 6
        for weight in (2, 4):
            for ones in combinations(row, weight):
                result.append(tuple(-name if name in ones else name for name in row))
    return result


def physical(knots, assignment):
    return all(sum(assignment[n] for n in row) in (0, 1, 3, 5, 6) for row in knots)


def pins(mapping):
    return [n if value else -n for n, value in mapping.items()]


def read(solver, names, fixed=()):
    return {row for row in product((0, 1), repeat=len(names))
            if solver.solve(assumptions=[*fixed, *pins(dict(zip(names, row)))])}


def properties(words, width):
    return [len(words) < 1 << width,
            all(len({word[:i] + word[i + 1:] for word in words}) == 1 << (width - 1) for i in range(width)),
            bool(words)]


def row_codes(words):
    return sorted("".join(map(str, row)) for row in words)


def describe(words, width):
    text = row_codes(words)
    return {"word_count": len(words), "K1_K2_K3": properties(words, width),
            "sha256_sorted_words": sha256("\n".join(text).encode()).hexdigest()}


def canonical(names, words):
    missing = set(product((0, 1), repeat=len(names))) - words
    labels = [f"v{n}" for n in names]
    cnf = "; ".join(" ".join(("~" if bit else "") + label for label, bit in zip(labels, row))
                    for row in sorted(missing))
    args = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf,
            "--loops", *labels[:-1], "--contact", labels[-1], "--json"]
    out = json.loads(run(args, capture_output=True, text=True, check=True).stdout)
    assert sorted(out["allowed"]) == row_codes(words)
    verdict = [out[k] for k in ("binding", "loss_on_erasure", "coexistence")]
    assert verdict == properties(words, len(names))
    return verdict


def opposite(pairs):
    return [row for a, b in pairs for row in ((a, b), (-a, -b))]


def cutoff_readings(fixture, generation, end, tail, early, check_canon):
    knots = fixture.knots[:end]
    tail_names = {n for pair in tail for n in pair}
    unit_zero = pins(dict.fromkeys(tail_names, 0))
    unit_mixed = pins({n: fixture.mixed[n] for n in tail_names})
    base = clauses(knots)
    records, later_pairs = [], []
    with Solver(name="cadical153", bootstrap_with=base) as free, \
            Solver(name="cadical153", bootstrap_with=base + opposite(tail)) as mixed_parity:
        for step in early:
            prefix = knots[:step]
            shown = available(prefix)
            assert not set(shown) & tail_names
            with Solver(name="cadical153", bootstrap_with=clauses(prefix)) as initial:
                prior = read(initial, shown)
            loose = read(free, shown)
            zero = read(free, shown, unit_zero)
            mixed = read(free, shown, unit_mixed)
            parity = read(mixed_parity, shown)
            assert prior == loose == zero
            assert mixed == parity and mixed <= prior
            outcome = properties(mixed, len(shown))
            tie = fixture.first_tie is not None and step >= fixture.first_tie
            assert outcome == ([True, False, True] if tie else [True, True, True])
            summary = {"old_knots": step, "observed_physical_names": shown,
                       "prefix_free_continuation_and_zero": describe(zero, len(shown)),
                       "pinned_mixed_and_mixed_pair_parity": describe(mixed, len(shown)),
                       "first_three_words_lost": row_codes(prior - mixed)[:3]}
            if check_canon and step == (fixture.first_tie or 2):
                summary["knotlab_ordinary"] = canonical(shown, prior)
                summary["knotlab_pinned_mixed"] = canonical(shown, mixed)
            if fixture.kind == "permanent_free":
                a, b = tail[0]
                for x, y in product((0, 1), repeat=2):
                    assert read(free, shown, pins({a: x, b: y})) == prior
                summary["all_four_terminal_pair_words_preserve_full_projection"] = True
            records.append(summary)

        if fixture.first_tie is not None:
            for step in range(fixture.first_tie, end):
                shown = set(available(knots[:step]))
                pair = next(pair for pair in fixture.followed_pairs if set(pair) <= shown - tail_names)
                assert read(free, pair) == set(product((0, 1), repeat=2))
                assert read(free, pair, unit_mixed) == read(mixed_parity, pair) == PAIR_WORDS
                later_pairs.append({"old_knots": step, "observed_pair": pair,
                                    "words_after_finite_zero_pins": row_codes(read(free, pair, unit_zero))})
    return {"attachment_generations": generation, "physical_knots": end, "fixed_pairs": tail,
            "full_word_tables": records, "every_later_list_has_a_proper_tied_pair": later_pairs}


def shortest(solver, totalizer, assumptions, reference, knots):
    if not solver.solve(assumptions=assumptions):
        return None
    for cost, rhs in enumerate(totalizer.rhs):
        if solver.solve(assumptions=[*assumptions, -rhs]):
            positive = set(lit for lit in solver.get_model() if lit > 0)
            values = {n: int(n in positive) for n in reference}
            changes = [n for n, bit in reference.items() if values[n] != bit]
            assert len(changes) == cost and physical(knots, values)
            assert all(values[abs(lit)] == (lit > 0) for lit in assumptions)
            return changes
    raise AssertionError("feasible change exceeds the control bound")


def flips(fixture):
    _, _, tail = fixture.cuts[-1]
    knots = fixture.knots
    names = tuple(sorted(fixture.mixed))
    tail_names = {n for pair in tail for n in pair}
    base = clauses(knots)
    records = {}
    for tag, reference in (("zero", dict.fromkeys(names, 0)), ("mixed", fixture.mixed)):
        changed = pins({n: 1 - value for n, value in reference.items()})
        fixed = pins({n: reference[n] for n in tail_names})
        with ITotalizer(lits=changed, ubound=CAP, top_id=max(names)) as totalizer, \
                Solver(name="cadical153", bootstrap_with=base + totalizer.cnf.clauses) as solver, \
                Solver(name="cadical153", bootstrap_with=base + totalizer.cnf.clauses + opposite(tail)) as paired_tail:
            assert solver.solve(assumptions=pins(reference))
            rows = []
            for n in names:
                forced = [n if not reference[n] else -n]
                free = shortest(solver, totalizer, forced, reference, knots)
                frozen = shortest(solver, totalizer, fixed + forced, reference, knots)
                if tag == "zero":
                    assert free == [n] and frozen == (None if n in tail_names else [n])
                else:
                    want = 3 if fixture.kind == "cross_makers" and n in fixture.attachment else 2
                    assert len(free) == want
                    assert (frozen is None) if n in tail_names else len(frozen) == want
                row = {"physical_name": n, "free_tail": free, "fixed_tail": frozen}
                if tag == "mixed":
                    preserving = shortest(paired_tail, totalizer, forced, reference, knots)
                    assert len(preserving) == want
                    if n in tail_names:
                        assert set(preserving) in [set(pair) for pair in tail]
                    row["tail_pairs_still_opposite"] = preserving
                rows.append(row)
            records[tag] = rows
    return records


def equal_pair_costs(fixture, generation, end, tail):
    knots = fixture.knots[:end]
    names = sorted({n for knot in knots for n in knot})
    reference = {n: fixture.mixed[n] for n in names}
    change_lits = pins({n: 1 - bit for n, bit in reference.items()})
    a, b = fixture.attachment
    plan = () if fixture.kind != "cross_makers" else (tail[0],)
    base = clauses(knots)
    with ITotalizer(lits=change_lits, ubound=CAP, top_id=max(names)) as total:
        base += total.cnf.clauses
        modes = {"free": (), "all_tail_pairs_mixed": tail}
        if plan:
            modes["one_pair_released"] = tuple(pair for pair in tail if pair not in plan)
        examples = {}
        for mode, preserved in modes.items():
            with Solver(name="cadical153", bootstrap_with=base + opposite(preserved)) as solver:
                examples[mode] = {str(bit) * 2: shortest(solver, total, pins({a: bit, b: bit}), reference, knots)
                                  for bit in (0, 1)}
    intact = examples["all_tail_pairs_mixed"].values()
    if fixture.kind == "permanent_free":
        assert all(intact)
    else:
        assert all(value is None for value in intact)
        for change in examples["free"].values():
            assert any(len(set(pair).intersection(change)) == 1 for pair in tail)
    if plan:
        assert all(examples["one_pair_released"].values())
    return {"attachment_generations": generation, "attachment_pair": fixture.attachment,
            "released_tail_pair": plan, "minimum_changes_making_attachment_equal": examples}


def zero_extensions(fixture, steps):
    _, _, final_pairs = fixture.cuts[-1]
    explored = []
    for step in steps:
        prefix = fixture.knots[:step]
        names = sorted({n for knot in prefix for n in knot})
        old_available = available(prefix)
        checked, largest_addition = 0, 0
        for word in product((0, 1), repeat=len(names)):
            values = dict(zip(names, word))
            if not physical(prefix, values):
                continue
            added = 0
            for a, b, c, d, e, f in fixture.knots[step:]:
                bit = values[a] * values[b]
                values.update({c: bit, d: 0, e: 0, f: 0})
                added += bit
            assert physical(fixture.knots, values) and tuple(values[n] for n in names) == word
            assert all(values[n] == 0 for pair in final_pairs for n in pair)
            assert added <= sum(values[n] for n in old_available)
            largest_addition = max(largest_addition, added)
            checked += 1
        explored.append({"prefix_knots": step, "physical_assignments_extended": checked,
                         "most_fresh_ones_needed_by_this_repair": largest_addition})
    return explored


def permanent_repairs(fixture):
    occurrences = Counter(n for knot in fixture.knots for n in knot)
    assignments = 0
    for knot in fixture.knots[1:]:
        assert all(occurrences[n] == 1 for n in knot[-2:])
        with Solver(name="cadical153", bootstrap_with=clauses([knot])) as solver:
            for word in product((0, 1), repeat=5):
                assert solver.solve(assumptions=pins(dict(zip(knot[:5], word))))
                assignments += 1
    return {"five_letter_assignments_repaired_using_one_permanent_name": assignments}


def check(pilot):
    start = monotonic()
    kinds = ("all_paired", "cross_makers", "permanent_free")
    records = []
    for kind in kinds:
        layers = (4 if pilot else 7) if kind == "permanent_free" else (2 if pilot else 3)
        fixture = make(kind, layers)
        last = fixture.cuts[-1][0]
        selected = fixture.cuts if kind != "permanent_free" else (fixture.cuts[-1],)
        out = {"kind": kind, "knots": fixture.knots, "fixed_solution_mixed": fixture.mixed,
               "every_birth_legal": verify_every_birth(fixture.knots), "first_tied_list": fixture.first_tie}
        readings = []
        for g, end, tail in selected:
            max_early = min(2 if pilot else 4, end - 1)
            if g == 2:
                max_early = min(max_early, 1 if kind == "all_paired" else 3)
            readings.append(cutoff_readings(fixture, g, end, tail, range(1, max_early + 1), g == last))
        out["cutoff_readings"] = readings
        out["all_physical_name_flips"] = flips(fixture)
        out["equalizing_attachment"] = [equal_pair_costs(fixture, g, end, tail) for g, end, tail in selected]
        steps = ((1,) if kind == "all_paired" else (2,)) if pilot else (2, 3)
        out["zero_repairs_full_physical_words"] = zero_extensions(fixture, steps)
        if kind == "permanent_free":
            out["arbitrary_background_repairs"] = permanent_repairs(fixture)
        records.append(out)
    rss = next(row for row in Path("/proc/self/status").read_text().splitlines() if row.startswith("VmHWM:"))
    return {"pilot": pilot, "fixtures": records, "seconds": round(monotonic() - start, 5),
            "peak_kib": int(rss.split()[1])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(check(parser.parse_args().pilot), indent=2))


if __name__ == "__main__":
    main()
