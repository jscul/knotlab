"""Replay an alternating X3, H, X3, H line and check its earlier rivals."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
import json
from math import comb
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "AFTER-RESET-20261214-001/panels"))
from retirement import Diagram, Numbering, Replay, Row, literal_play, names_mask, rows_as_data
from study import pair_weight
from passive import EVEN_ENTRY, word_filter


class Tape:
    def __init__(self):
        self.number = Numbering()
        self.labels = []

    @property
    def rows(self):
        return tuple(self.number.tape)

    def pay(self, label, x, y):
        self.labels.append(label)
        return self.number.pay(x, y)

    def double_all(self, label, six):
        return tuple(self.pay(f"{label} {i // 2 + 1}", *six[i:i + 2]) for i in (0, 2, 4))

    def filter_odd(self, label, six, retire_last):
        a = self.pay(f"{label} double one", *six[:2])
        b = self.pay(f"{label} double two", *six[2:4])
        self.pay(f"{label} cross", a[0], b[0])
        c = self.pay(f"{label} last test", six[4], a[1])
        if retire_last:
            self.pay(f"{label} spend last original", six[5], c[0])


@dataclass(frozen=True)
class Cross:
    rank: int
    a: tuple
    b: tuple
    c: tuple
    receipt: tuple
    spectator_slot: int

    @property
    def rival(self):
        return tuple(n for i, n in enumerate(self.c) if i != self.spectator_slot)[:2]

    @property
    def watch(self):
        return self.c[self.spectator_slot], self.b[1]


@dataclass(frozen=True)
class Guard:
    rank: int
    u: tuple
    v: tuple
    s: int
    b: tuple
    receipt: tuple

    @property
    def rival(self):
        return self.u[0], self.u[2]

    @property
    def watch(self):
        return self.v[0], self.u[1]


def take_cross(tape, label, source, spectator_slot=2):
    a, b, c = tape.double_all(f"{label} entrance double", source)
    w = tape.pay(label, a[0], b[0])
    return Cross(len(tape.rows), a, b, c, w, spectator_slot)


def take_guard(tape, label, entrance, full):
    tape.filter_odd(f"{label} odd filter", entrance.receipt, full)
    u = tape.pay(f"{label} first A double", *entrance.a[1:3])
    v = tape.pay(f"{label} second A double", *entrance.a[3:5])
    b = entrance.b[1:]
    receipt = tape.pay(label, u[0], b[0])
    return Guard(len(tape.rows), u, v, entrance.a[5], b, receipt)


def matched_tape(full, finish=True):
    tape = Tape()
    for i, pair in enumerate(EVEN_ENTRY, 1):
        even = tape.pay(f"seed entry {i}", *pair)
    first = take_cross(tape, "X3", even)
    guard = take_guard(tape, "H", first, full)
    if not finish:
        return tape, even, (first, guard)
    tape.double_all("spend original spectator C", first.c)
    i = tape.pay("B double for I", *guard.b[1:3])
    tape.pay("B double for L", *guard.b[3:5])
    tape.pay("use old singleton against I", guard.s, i[0])
    tape.double_all("spend H receipt", guard.receipt)
    renewed = take_cross(tape, "X3 again", guard.v, 0)
    p = tape.pay("spend outside U pair one", *guard.u[1:3])
    tape.pay("spend outside U pair two", *guard.u[3:5])
    tape.pay("spend outside U last", guard.u[5], p[0])
    next_guard = take_guard(tape, "H again", renewed, full)
    return tape, even, (first, guard, renewed, next_guard)


def even_or_odd_section(diagram, truth, marker, parity, alone=False, setting=1):
    missing = diagram.negate(truth[0])
    wanted = word_filter(diagram, marker, parity, True)
    exterior = diagram.exists(diagram.and_(diagram.and_(missing, wanted), setting), set(marker))
    assert exterior != 0
    product = diagram.and_(wanted, exterior)
    if alone:
        assert product == missing
    else:
        assert diagram.and_(missing, product) == product


def snapshots(tape):
    cuts = [Replay.start()]
    for row in tape.rows:
        cuts.append(cuts[-1].pay(row))
    return cuts


def old_losses(before, after, row):
    part = before.state.part_of(row.x)
    survivors = part.names.difference((row.x, row.y))
    return comb(len(survivors), 2) - sum(comb(len(p.names & survivors), 2) for p in after.state.parts)


def replace_row(tape, rank, pair):
    original = tape.rows[rank - 1]
    return Row(*pair, original.fresh, names_mask(original.fresh))


def literal_start(diagram, even):
    return diagram.negate(word_filter(diagram, even, 0, True)), frozenset(even)


def full_marked_type(diagram, truth, stage):
    missing = diagram.negate(truth[0])
    if isinstance(stage, Cross):
        groups = stage.a, stage.b, stage.c
        names = stage.a + stage.b + stage.c
        expected = 0
        for odd in range(3):
            term = 1
            for i, group in enumerate(groups):
                term = diagram.and_(term, word_filter(diagram, group, int(odd == i), True))
            expected = diagram.negate(diagram.and_(diagram.negate(expected), diagram.negate(term)))
    else:
        groups = stage.u, stage.v, stage.b
        names = (stage.s, *stage.u, *stage.v, *stage.b)
        expected = word_filter(diagram, names, 1, False)
        for g in groups:
            expected = diagram.and_(expected, word_filter(diagram, g, None, True))
        both_odd = diagram.and_(word_filter(diagram, stage.u, 1, False), word_filter(diagram, stage.v, 1, False))
        expected = diagram.and_(expected, diagram.negate(both_odd))
    exterior = diagram.exists(missing, set(names))
    assert diagram.and_(expected, exterior) == missing
    nonlocal_names = truth[1].difference(names)
    assert (diagram.exists(missing, nonlocal_names) if nonlocal_names else missing) == expected
    return frozenset(names)


def actual_types(tape, even, stages, cuts):
    diagram = Diagram()
    truth = literal_start(diagram, even)
    begin = len(EVEN_ENTRY)
    missing = diagram.negate(truth[0])
    assert cuts[begin].state.part_of(even[0]).names == frozenset(even)
    seed_truth = literal_play(diagram, diagram.primitive(range(1, 9)), frozenset(range(1, 9)), tape.rows[:begin])
    projected = diagram.negate(seed_truth[0])
    assert diagram.exists(projected, seed_truth[1].difference(even)) == missing
    assert diagram.and_(missing, diagram.exists(projected, even)) == projected
    by_rank = {stage.rank: stage for stage in stages}
    records = []
    for rank, row in enumerate(tape.rows[begin:], begin + 1):
        stage = by_rank.get(rank)
        if stage:
            names = full_marked_type(diagram, truth, stage)
            field = cuts[rank - 1].state.part_of(row.x)
            assert field.names == names
            assert diagram.meet(truth[0], stage.watch)
        truth = literal_play(diagram, *truth, (row,))
        if stage:
            assert not diagram.meet(truth[0], stage.watch)
            assert old_losses(cuts[rank - 1], cuts[rank], row) > 0
            if isinstance(stage, Guard):
                assert cuts[rank].state.part_of(stage.v[0]).names == frozenset(stage.v)
                even_or_odd_section(diagram, truth, stage.v, 0, True)
            records.append({"rank": rank, "label": tape.labels[rank - 1], "watch": stage.watch,
                            "payers": (row.x, row.y), "issue": row.fresh, "literal_type_verified": True,
                            "pre_part_names": sorted(names), "post_part_sizes": sorted(map(len, cuts[rank].state.parts))})
    return records


def family_prices(tape, even, cuts):
    live = frozenset(even)
    global_mass = family_mass = Fraction(1)
    entry_price = Fraction(1)
    start = len(EVEN_ENTRY)
    for before, row in zip(cuts[:start], tape.rows[:start], strict=True):
        entry_price *= pair_weight(before.state, (row.x, row.y))
    rows = []
    for rank, row in enumerate(tape.rows[start:], start + 1):
        assert {row.x, row.y} <= live
        acting = len(cuts[rank - 1].state.part_of(row.x))
        global_unit = pair_weight(cuts[rank - 1].state, (row.x, row.y))
        family_unit = Fraction(2, len(live) * (acting - 1))
        global_mass *= global_unit
        family_mass *= family_unit
        rows.append({"birth": rank, "global": global_unit, "family": family_unit, "part_size": acting,
                     "family_size": len(live)})
        live = live.difference((row.x, row.y)).union(row.fresh)
    return {"steps": rows, "global_from_even_six": global_mass, "family_from_even_six": family_mass,
            "global_seed_to_even_six": entry_price, "global_seed_to_end": entry_price * global_mass}


def named_edge(tape, even, cuts, source, target, rival_pair=None):
    diagram = Diagram()
    start = len(EVEN_ENTRY)
    r = replace_row(tape, source.rank, rival_pair or source.rival)
    truth = literal_start(diagram, even)
    prefix = literal_play(diagram, *truth, tape.rows[start:source.rank - 1])
    assert diagram.meet(prefix[0], source.watch)
    after_rival = literal_play(diagram, *prefix, (r,))
    assert diagram.meet(after_rival[0], source.watch)
    current = cuts[source.rank - 1].pay(r)
    assert current.state.can_meet(*source.watch)
    if isinstance(source, Guard):
        even_or_odd_section(diagram, after_rival, source.v, 1)
    a = after_rival
    family = 6 + 4 * (source.rank - 1 - start)
    actual_cost = Fraction(1)
    rival_cost = Fraction(1)
    rival_sizes = []
    conditional_filter_checks = []
    for rank in range(source.rank, target.rank):
        actual_row = tape.rows[rank - 1]
        if rank == source.rank:
            control_size = len(cuts[rank - 1].state.part_of(r.x))
        else:
            control_size = len(current.state.part_of(actual_row.x))
            current = current.pay(actual_row)
            a = literal_play(diagram, *a, (actual_row,))
        if isinstance(source, Guard) and (tape.labels[rank - 1] == "use old singleton against I" or rank == target.rank - 4):
            i = tape.rows[tape.labels.index("B double for I")].fresh
            l = tape.rows[tape.labels.index("B double for L")].fresh
            setting = diagram.and_(word_filter(diagram, l, 0, True), word_filter(diagram, i[1:], None, True))
            even_or_odd_section(diagram, a, source.v, 1, setting=setting)
            conditional_filter_checks.append({"birth": rank, "even_L": l, "mixed_I_tail": i[1:]})
        actual_size = len(cuts[rank - 1].state.part_of(actual_row.x))
        rival_sizes.append(control_size)
        actual_cost *= Fraction(2, family * (actual_size - 1))
        rival_cost *= Fraction(2, family * (control_size - 1))
        family += 4
    assert current.state.can_meet(*target.watch) and diagram.meet(a[0], target.watch)
    final = tape.rows[target.rank - 1]
    control_size = len(current.state.part_of(final.x))
    actual_size = len(cuts[target.rank - 1].state.part_of(final.x))
    actual_cost *= Fraction(2, family * (actual_size - 1))
    rival_cost *= Fraction(2, family * (control_size - 1))
    rival_sizes.append(control_size)
    compared = current.pay(final)
    a = literal_play(diagram, *a, (final,))
    assert diagram.meet(a[0], target.watch) and compared.state.can_meet(*target.watch)
    return {
        "source": source.rank, "target": target.rank, "rival": (r.x, r.y),
        "own_watch_saved": source.watch, "later_watch_saved": target.watch,
        "rival_acting_sizes": rival_sizes, "actual_family_price": actual_cost, "rival_family_price": rival_cost,
        "odd_section_with_even_L_and_mixed_I_tail": conditional_filter_checks,
    }


def spending_checks(tape, cuts, stages, full):
    x, h, x2, h2 = stages
    older_x = cuts[x.rank - 1].state.part_of(tape.rows[x.rank - 1].x).names
    older_h = cuts[h.rank - 1].state.part_of(tape.rows[h.rank - 1].x).names
    checks = []
    for label, names, before in (
        ("all original X3 distinctions", older_x, x2.rank),
        ("all original H distinctions", older_h, h2.rank),
        ("H issue", h.receipt, x2.rank),
        ("X3 issue", x.receipt, x2.rank),
        ("renewed X3 issue", x2.receipt, h2.rank),
    ):
        live = sorted(n for n in names if cuts[before - 1].state.part_of(n) is not None)
        assert not live or (not full and label in ("X3 issue", "renewed X3 issue") and len(live) == 1)
        checks.append({"set": label, "before_birth": before, "physical_roster": sorted(names), "still_available": live})
    outer_leftovers = older_h.intersection(h.u[1:])
    spent_outside = set()
    x2_family = frozenset((*x2.a[1:], *x2.b[1:], *x2.c, *x2.receipt))
    for rank in range(x2.rank + 1, h2.rank):
        row = tape.rows[rank - 1]
        pair = row.x, row.y
        if tape.labels[rank - 1].startswith("spend outside U"):
            spent_outside.update(outer_leftovers.intersection(pair))
            assert cuts[rank - 1].state.part_of(row.x).names.isdisjoint(x2_family)
        else:
            assert set(pair) <= x2_family
            x2_family = x2_family.difference(pair).union(row.fresh)
    assert spent_outside == outer_leftovers
    return checks


def literal_shortcut(tape, even, source, target, pair):
    diagram = Diagram()
    if source <= len(EVEN_ENTRY):
        start = 0
        names = tuple(range(1, 9))
        truth = diagram.primitive(names), frozenset(names)
    else:
        start = len(EVEN_ENTRY)
        truth = literal_start(diagram, even)
    sequence = (*tape.rows[start:source - 1], replace_row(tape, source, pair), *tape.rows[source:target.rank - 1])
    truth = literal_play(diagram, *truth, sequence)
    assert diagram.meet(truth[0], target.watch)
    truth = literal_play(diagram, *truth, tape.rows[target.rank - 1:target.rank])
    assert diagram.meet(truth[0], target.watch)


def test_alternative(tape, cuts, source, target, pair):
    state = cuts[source - 1].state.copy()
    replace_row(tape, source, pair).pay(state)
    for rank in range(source + 1, target.rank + 1):
        row = tape.rows[rank - 1]
        if any(state.part_of(n) is None for n in (row.x, row.y)):
            return "missing", rank
        if not state.can_meet(row.x, row.y):
            return "refused", rank
        if rank == target.rank:
            if any(state.part_of(n) is None for n in target.watch):
                return "watch_input_missing", rank
            if not state.can_meet(*target.watch):
                return "prior_loss", rank
        row.pay(state)
    return ("restored" if state.can_meet(*target.watch) else "loses_watch"), target.rank


def shortcuts(tape, even, cuts, targets):
    losses = [i for i, row in enumerate(tape.rows, 1) if old_losses(cuts[i - 1], cuts[i], row)]
    results = []
    by_rank = {s.rank: s for s in targets}
    for target in targets:
        paths = []
        for source in losses:
            if source >= target.rank:
                break
            part = cuts[source - 1].state.part_of(tape.rows[source - 1].x)
            actual_pair = frozenset((tape.rows[source - 1].x, tape.rows[source - 1].y))
            later = {}
            for rank, row in enumerate(tape.rows[source:target.rank], source + 1):
                for n in row.x, row.y:
                    later.setdefault(n, rank)
            for n in target.watch:
                later.setdefault(n, target.rank)
            counts = Counter()
            examples = {}
            saved = []
            for pair in combinations(sorted(part.names), 2):
                if set(pair) == actual_pair:
                    continue
                if any(n in later for n in pair):
                    result, rank = "uses_required_input", min(later[n] for n in pair if n in later)
                else:
                    result, rank = test_alternative(tape, cuts, source, target, pair)
                counts[result] += 1
                examples.setdefault(result, {"pair": pair, "birth": rank})
                if result == "restored":
                    saved.append(pair)
            assert sum(counts.values()) == comb(len(part), 2) - 1
            if saved:
                literal_shortcut(tape, even, source, target, saved[0])
            own = []
            if source in by_rank:
                for rival in saved:
                    once = cuts[source - 1].state.copy()
                    replace_row(tape, source, rival).pay(once)
                    if once.can_meet(*by_rank[source].watch):
                        own.append(rival)
            paths.append({"source_birth": source, "source_name": tape.labels[source - 1],
                          "old_meetings_lost_at_source": old_losses(cuts[source - 1], cuts[source], tape.rows[source - 1]),
                          "rivals": dict(counts), "example_by_result": examples, "all_saved_rivals": saved})
            if source in by_rank:
                paths[-1]["saved_both_designated_watches"] = own
        results.append({"target_birth": target.rank, "earlier_losses": paths})
    return results


def run(full, pilot):
    tape, even, stages = matched_tape(full, not pilot)
    cuts = snapshots(tape)
    physical = actual_types(tape, even, stages, cuts)
    checks = [named_edge(tape, even, cuts, a, b) for a, b in zip(stages, stages[1:])]
    details = {
        "retire_last_filter_slot": full, "labeled_history": list(zip(tape.labels, rows_as_data(tape.rows), strict=True)),
        "stages": physical, "named_edges": checks, "prices": family_prices(tape, even, cuts),
    }
    if not pilot:
        details["spent"] = spending_checks(tape, cuts, stages, full)
        details["earlier_rival_census"] = shortcuts(tape, even, cuts, stages)
    return details


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--only-full-spending", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    tests = (True,) if args.only_full_spending else (False, True)
    result = [run(full, args.pilot) for full in tests]
    text = json.dumps(result, indent=2, default=str) + "\n"
    if args.output is None:
        print(text, end="")
    else:
        with args.output.open("x") as stream:
            stream.write(text)


if __name__ == "__main__":
    main()
