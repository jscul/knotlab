"""Physical replay of the four-child deadline obstruction and detached filler."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
import importlib.util
from itertools import combinations, permutations
import json
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Solver


OLD = Path(__file__).resolve().parents[2] / "INTRINSIC-FORKS-20261211-001" / "controls"
sys.path.insert(0, str(OLD))
spec = importlib.util.spec_from_file_location("ancestor_fork_replay", OLD / "check.py")
earlier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(earlier)
E8, Record, Tape = earlier.E8, earlier.Record, earlier.Tape
SLOTS = frozenset(range(4))


@dataclass
class Stage:
    dd: object
    relation: int
    available: frozenset
    present: frozenset
    written: int


def check_bound(dd, relation, available, written):
    assert relation not in (0, 1)
    # Verifying that one whole parity class remains possible gives the erasure test.
    assert dd.both(dd.negate(relation), dd.parity(available, written % 2)) == 0


def push(stage, row):
    old, new = set(row[:2]), set(row[2:])
    assert len(old) == 2 and len(new) == 6 and old <= stage.available and not (new & stage.present)
    dd = E8()
    before = stage.dd.copy_to(stage.relation, dd)
    relation = earlier.trial(dd, before, row)
    available = frozenset((stage.available - old) | new)
    check_bound(dd, relation, available, stage.written + 1)
    retained = E8()
    return Stage(retained, dd.copy_to(relation, retained), available,
                 stage.present | new, stage.written + 1)


def append_all(stage, rows):
    for row in rows:
        stage = push(stage, row)
    return stage


def verify_direct(stage, rows):
    dd = E8()
    recovered = earlier.direct_read(dd, rows, stage.available)
    assert recovered == stage.dd.copy_to(stage.relation, dd)
    assert earlier.bound(dd, recovered, stage.available)


def agree(a, b):
    assert (a.available, a.present, a.written) == (b.available, b.present, b.written)
    dd = E8()
    assert a.dd.copy_to(a.relation, dd) == b.dd.copy_to(b.relation, dd)


def fixture():
    tape = Tape()
    main = [tape.roster[0]]
    for _ in range(6):
        main.append(tape.twice(main[-1]))
    x = tape.from_each(main[0], main[1])
    y1 = tape.from_each(main[2], main[3])
    z = tape.from_each(main[4], main[5])
    y2 = tape.from_each(z, main[4])
    y3 = tape.from_each(z, main[6])
    w = tape.from_each(main[2], main[3])
    t = tape.from_each(w, main[6])
    y4 = tape.twice(t)
    base = tuple(tape.roster)
    sides = (y1, y2, y3, y4)
    dd = E8()
    init = Stage(dd, dd.physical_knot(main[0]), frozenset(main[0]), frozenset(main[0]), 1)
    start = append_all(init, base[1:])
    assert start.available == set(earlier.loose(base))
    assert start.dd.copy_to(start.relation, tape.dd) == tape.root
    assert all(len(start.available & set(row)) == 6 for row in (x, *sides))
    verify_antichain(base, (x, *sides))
    near_pair = tuple(n for n in main[2] if n in start.available)
    pair = tuple(n for n in main[3] if n in start.available)
    mixed_factor(start, near_pair, expected=False)
    mixed_factor(start, pair)
    children = tuple(reversed([tape.from_each(x, y) for y in reversed(sides)]))
    return base, x, sides, children, pair, near_pair, start


def verify_antichain(base, keep):
    makers = {}
    ancestors = {}
    for i, row in enumerate(base):
        parents = {makers[n] for n in row if n in makers}
        ancestors[i] = parents.union(*(ancestors[p] for p in parents))
        for n in row:
            makers.setdefault(n, i)
    physical = Record(base)
    vertices = tuple(physical.index(row) for row in keep)
    assert len(set(vertices)) == 5 and not (set(vertices) & physical.stops)
    assert all(a not in ancestors[b] and b not in ancestors[a] for a, b in combinations(vertices, 2))


def mixed_factor(stage, pair, expected=True):
    assert len(pair) == 2 and set(pair) <= stage.available
    dd = E8()
    missing = dd.negate(stage.dd.copy_to(stage.relation, dd))
    other = missing
    for name in pair:
        other = dd.hide(other, name)
    actual = other != 0 and missing == dd.both(dd.parity(pair, 1), other)
    assert actual == expected, pair
    if not expected:
        local = missing
        for name in sorted(stage.available - set(pair)):
            local = dd.hide(local, name)
        assert local == 1 and missing != dd.both(local, other)
    return dd.example(other, stage.available - set(pair))


def order_checks(start, children):
    zero = frozenset()
    prefixes = {zero: start}
    legal_edges = 0
    for length in range(4):
        for taken in combinations(range(4), length):
            taken = frozenset(taken)
            for next_child in sorted(SLOTS - taken):
                past = taken | {next_child}
                current = push(prefixes[taken], children[next_child])
                if past not in prefixes:
                    prefixes[past] = current
                else:
                    agree(current, prefixes[past])
                legal_edges += 1
    assert legal_edges == 32 and len(prefixes) == 16
    assert all(all(frozenset(order[:i]) in prefixes for i in range(5)) for order in permutations(range(4)))
    return prefixes


def rank_read(base, x, children, subsets):
    ranks = None
    selected = []
    for past in subsets:
        roster = (*base, *(children[j] for j in sorted(past)))
        view = Record(roster)
        decision = view.read(view.index(x))
        if past != SLOTS:
            assert not decision["levels"] and len(view.single_children(view.index(x))) == len(past)
        else:
            ranked = sorted((view.type(side), child) for child, side in view.single_children(view.index(x)))
            ranks = tuple((t[0], children.index(roster[j])) for t, j in ranked)
            assert ranks == ((3, 0), (4, 1), (5, 2), (6, 3))
            chosen = {view.holders[child] for _, child, _, _, _ in decision["levels"][0]}
            selected = [i for i, child in enumerate(children) if frozenset(child) in chosen]
            assert selected == [0, 1]
    assert ranks is not None
    when_due = tuple(4 - order.index(j) - 1 for order in permutations(range(4)) for j in selected)
    # The observable is ranked once all four immutable competitors exist.
    assert max(when_due) == 3 and when_due.count(3) == 12
    return {"co_parent_size_and_child_index_in_rank_order": ranks, "retained_child_indices": selected,
            "proper_prefix_subsets_releasing_no_level": len(subsets) - 1,
            "max_further_single_uses_waited": max(when_due),
            "retained_children_born_first_and_waiting_three_uses": when_due.count(3)}


def replace_siblings(base, sides, children, target, replaced):
    # Recycle only the physically absent child's allocated names and x input.
    reserve = sorted(set(sides[target]) & set(earlier.loose(base)) - {children[target][1]})
    other = sorted(SLOTS - {target})
    choices = dict(zip(other, reserve))
    return tuple((row[0], choices[j], *row[2:]) if j in replaced else row for j, row in enumerate(children))


def mappings(roster, child_indices):
    owners = defaultdict(list)
    for i, row in enumerate(roster):
        for n in row:
            owners[n].append(i)
    buckets = defaultdict(list)
    for n, found in owners.items():
        buckets[tuple(found)].append(n)
    for new_order in permutations(child_indices):
        perm = dict(zip(child_indices, new_order))
        moved = {}
        for original, labels in buckets.items():
            renamed = tuple(sorted(perm.get(i, i) for i in original))
            other = buckets[renamed]
            assert len(labels) == len(other)
            moved.update(zip(sorted(labels), sorted(other)))
        assert len(set(moved.values())) == len(owners)
        for i, row in enumerate(roster):
            assert {moved[n] for n in row} == set(roster[perm.get(i, i)])
        yield perm, moved


def exchanges(base, x, sides, children, start, pilot):
    known = {children: order_checks(start, children)}
    deadline_schedules = automorphisms = 0
    traces = []
    one_terminal = None
    for target in (range(1) if pilot else range(4)):
        opponents = SLOTS - {target}
        all_orders = tuple(permutations(sorted(opponents)))
        for replace_order in (all_orders[:1] if pilot else all_orders):
            taken = set()
            record = children
            steps = []
            for victim in replace_order:
                # The same established mark must be present in the target-first
                # presentation before its last, still unexchanged, sibling.
                for mid in permutations(sorted(SLOTS - {target, victim})):
                    order = (target, *mid, victim)
                    assert known[record][frozenset(order[:3])].written == len(base) + 3
                    deadline_schedules += 1
                taken.add(victim)
                record = replace_siblings(base, sides, children, target, taken)
                clones = tuple(sorted({target} | taken))
                if record not in known:
                    known[record] = order_checks(start, record)
                    checked = list(mappings((*base, *record), tuple(len(base) + k for k in clones)))
                    assert {m.get(len(base) + target) for m, _ in checked} == {len(base) + k for k in clones}
                    automorphisms += len(checked)
                steps.append({"replaced_child": victim, "now_exchangeable_indices": clones,
                              "new_physical_row": record[victim]})
            assert set(steps[-1]["now_exchangeable_indices"]) == SLOTS
            if one_terminal is None:
                one_terminal = (record, known[record][SLOTS])
            traces.append({"initial_mark": target, "exchange_order": replace_order, "steps": steps})
    original_subsets = known[children]
    if not pilot:
        assert len(known) == 29 and len(traces) == 24 and deadline_schedules == 144 and automorphisms == 192
    tested_orders = len(known) * 24
    return original_subsets, one_terminal, {"four_child_records": len(known),
                                          "chronological_orders_certified": tested_orders,
                                          "physical_prefix_edges_checked": len(known) * 32,
                                          "target_first_presentations_with_replaced_sibling_last": deadline_schedules,
                                          "explicit_clone_permutations": automorphisms,
                                          "all_exchange_traces": traces}


def filler_checks(start, base, x, sides, children, pair, terminal, lengths):
    m, victim = 0, 3
    first = (*base, children[m])
    early = tuple(children[i] for i in (m, 1, 2))
    anchor = append_all(start, early)
    exterior = tuple(sorted(anchor.available - set(pair)))
    outside_word = mixed_factor(anchor, pair)
    outer = dict(zip(exterior, map(int, outside_word)))
    rows = []
    new_name = max(n for row in (*base, *children) for n in row) + 1
    waiting = pair
    for _ in range(max(lengths)):
        fresh = tuple(range(new_name, new_name + 6))
        rows.append((*waiting, *fresh))
        new_name += 6
        waiting = fresh[:2]

    stable = Record((*base, *children))
    reference = stable.named(stable.read(stable.index(x)))
    different = replace_siblings(base, sides, children, m, {victim})[victim]
    checked = []
    for n in lengths:
        filler = tuple(rows[:n])
        after_three = append_all(anchor, filler)
        witness = outer.copy()
        if filler:
            for filler_row in filler[:-1]:
                witness.update(zip(filler_row[4:], (1, 0, 0, 0)))
            witness.update(zip(filler[-1][2:], (1, 1, 0, 0, 0, 0)))
        else:
            witness.update(zip(pair, (1, 0)))
        assert set(witness) == after_three.available
        assert not after_three.dd.evaluate(after_three.relation, witness)
        late = push(after_three, children[victim])
        old_order = append_all(start, (*early, children[victim], *filler))
        agree(late, old_order)
        fork = (*base, *early, *filler, children[victim])
        graph = Record(fork)
        assert graph.named(graph.read(graph.index(x))) == reference
        alternative = push(after_three, different)
        changed = (*base, *early, *filler, different)
        assert fork != changed
        new_positions = (len(base), len(changed) - 1)
        factor_letters = {p for row in filler for p in row}
        for _, names in mappings(changed, new_positions):
            assert all(names[n] == n for n in factor_letters)
        # Replay the deadline order itself, beyond matching its final roster.
        # Insert the unrelated births immediately after the marked child,
        # before its siblings. Extend that very same prefix with three clones.
        prefix = append_all(start, (children[m], *filler))
        agree(append_all(prefix, children[1:]), old_order)
        assert terminal[0] == children[m]
        agree(append_all(prefix, terminal[1:]), append_all(start, (*terminal, *filler)))
        padded_clones = (*first, *filler, *terminal[1:])
        clone_positions = (len(base), *range(len(first)+n, len(first)+n+3))
        for _, names in mappings(padded_clones, clone_positions):
            assert all(names[name] == name for name in factor_letters)
        assert alternative.written == late.written
        complete_clones = (*base, *filler, *terminal)
        clone_state = append_all(start, (*filler, *terminal))
        assert clone_state.written == len(complete_clones)
        for _, names in mappings(complete_clones, tuple(range(len(base) + n, len(base) + n + 4))):
            assert all(names[name] == name for name in factor_letters)
        checked.append({"filler_births": n, "roster_size_at_fourth_use": late.written,
                        "unchanged_rank_reading": True, "mixed_pin_certificate_before_fourth": len(witness),
                        "same_roster_after_reordering": True, "alternative_fourth_and_full_clone_fork_legal": True})
    return {"unchanged_birth_prefix_for_hypothetical_mark": first, "filler_starts_on_pair": pair,
            "filler_rows_in_order": rows, "reorder_checks": checked}


def rename_check(roster, x, stage, trials):
    model = Record(roster)
    decision = model.named(model.read(model.index(x)))
    rng = Random(20261211)
    shown = tuple(sorted(stage.available))
    word = stage.dd.example(stage.dd.negate(stage.relation), shown)
    names = sorted(stage.present)
    for _ in range(trials):
        moved = dict(zip(names, rng.sample(range(1000, 90000), len(names))))
        inverse = {b: a for a, b in moved.items()}
        relabeled = [tuple(rng.sample([moved[n] for n in row], len(row))) for row in roster]
        rng.shuffle(relabeled)
        view = Record(relabeled)
        recognized = view.read(view.index(tuple(moved[n] for n in x)))
        assert view.named(recognized, inverse) == decision
        with Solver(name="cadical153", bootstrap_with=earlier.proof_clauses(relabeled)) as solver:
            pins = earlier.signed(tuple(moved[n] for n in shown), word)
            assert not solver.solve(assumptions=pins)
            for j in range(len(pins)):
                assert solver.solve(assumptions=pins[:j] + [-pins[j]] + pins[j + 1:])
    return {"renamed_and_shuffled_rosters": trials, "pinned_physical_names": len(shown),
            "one_letter_neighbors_checked": trials * len(shown), "status_retained": decision["status"]}


def final_double(roster, x, stage):
    pair = tuple(n for n in x if n in stage.available)
    mixed_factor(stage, pair)
    before = Record(roster)
    ranks = before.named(before.read(before.index(x)))
    tape = Tape()
    tape.roster = list(roster)
    tape.dd, tape.root = stage.dd, stage.relation
    proof = earlier.actual_pair_exhaustion(tape, x)
    name = max(stage.present) + 1
    child = (*pair, *range(name, name + 6))
    continued = push(stage, child)
    assert not (set(x) & continued.available)
    after = Record((*roster, child))
    assert after.named(after.read(after.index(x))) == ranks
    return {"actual_pair_test": proof, "physical_double": child, "earlier_selection_unchanged": True}


def knotlab_slice(roster, stage):
    names = tuple(sorted(stage.available))
    missing = stage.dd.example(stage.dd.negate(stage.relation), names)
    return earlier.canonical_slice(roster, names, missing)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    base, x, sides, children, pair, near_pair, start = fixture()
    original, (last, final_clone), summary = exchanges(base, x, sides, children, start, args.pilot)
    for taken, state in original.items():
        mixed_factor(state, pair)
        mixed_factor(state, near_pair, expected=bool(taken))
    full = original[SLOTS]
    if not args.pilot:
        verify_direct(full, (*base, *children))
        verify_direct(final_clone, (*base, *last))
    rankings = rank_read(base, x, children, original)
    filler = filler_checks(start, base, x, sides, children, pair, last, (0, 2) if args.pilot else (0, 2, 6, 12))
    names = [rename_check(roster, x, state, 1 if args.pilot else 4)
             for roster, state in (((*base, *children), full), ((*base, *last), final_clone))]
    result = {"base_roster": base, "root_and_supplying_maker": x, "incomparable_co_parents": sides,
              "four_original_children_in_rank_order": children, "q3_rank_check": rankings,
              "q2_counterfactual_exchanges": summary, "last_four_clone_rows": last,
              "filler_control": filler, "other_spare_pair_separates_only_after_a_first_use": near_pair,
              "renaming_controls": names}
    if not args.pilot:
        result["q3_after_double_on_last_two_names"] = final_double((*base, *children), x, full)
        result["knotlab_conditional_slices"] = [knotlab_slice(roster, state)
                                               for roster, state in (((*base, *children), full),
                                                                     ((*base, *last), final_clone))]
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
