"""Replay the exact populations and controls with an independent Python census."""

from argparse import ArgumentParser
from array import array
from collections import Counter, deque
from hashlib import sha256
from itertools import combinations, product
from json import dumps, loads
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from knotlab.knots import check_knot  # noqa: E402
from knotlab.relations import Relation  # noqa: E402
from knotlab.space import bonds  # noqa: E402


def faithful_models(width, laws):
    """Transpose compatible assignments to rosters, using one state per sign pair."""
    representatives = [(0, *state) for state in product((0, 1), repeat=width - 1)]
    words = [[0] * 4 for _ in laws]
    model_index = array("I", [0]) * (1 << len(laws))
    for i, state in enumerate(representatives):
        active = 0
        for j, (a, b, c) in enumerate(laws):
            letter = 4 * state[a] + 2 * state[b] + state[c]
            words[j][min(letter, 7 - letter)] |= 1 << i
            if letter not in (0, 7):
                active |= 1 << j
        roster = active
        while True:
            model_index[roster] |= 1 << i
            if roster == 0:
                break
            roster = active & (roster - 1)

    faithful = {}
    for roster, states in enumerate(model_index):
        for j, (constant, *mixed) in enumerate(words):
            written = bool(roster & (1 << j))
            if bool(constant & states) == written or not all(word & states for word in mixed):
                break
        else:
            faithful[roster] = states
    return representatives, faithful


def replayable(law_pairs, faithful):
    """Find every faithful roster reachable by forward writes from a single knot."""
    reached = {1 << i for i in range(len(law_pairs)) if 1 << i in faithful}
    waiting = deque(reached)
    while waiting:
        repertoire = waiting.popleft()
        held = set().union(*(pairs for i, pairs in enumerate(law_pairs) if repertoire & (1 << i)))
        for i, donors in enumerate(law_pairs):
            law = 1 << i
            enlarged = repertoire | law
            if enlarged in reached or enlarged not in faithful or not held.intersection(donors):
                continue
            reached.add(enlarged)
            waiting.append(enlarged)
    return reached


def distances(history, names):
    neighbors = {name: set() for name in names}
    for knot in history:
        for a, b in combinations(knot, 2):
            neighbors[a].add(b)
            neighbors[b].add(a)
    crossings = {}
    for start in names:
        discovered = {start: 0}
        waiting = deque([start])
        while waiting:
            current = waiting.popleft()
            for other in neighbors[current] - discovered.keys():
                discovered[other] = discovered[current] + 1
                waiting.append(other)
        crossings[start] = discovered
    return crossings


def bond_minimum(relation, pair):
    return min((len(axes) - 1 for axes in bonds(relation) if pair <= axes), default=None)


def summarize(width, full_controls):
    laws = tuple(combinations(range(width), 3))
    name_pairs = tuple(combinations(range(width), 2))
    law_pairs = [set(combinations(knot, 2)) for knot in laws]
    representatives, faithful = faithful_models(width, laws)
    paths = replayable(law_pairs, faithful)
    results = {
        key: Counter()
        for key in ("all_labelled", "all_old_names_written", "reachable_from_one_knot",
                    "all_old_names_written_and_reachable", "connected_on_written_old_names")
    }
    all_preroster_pairs = Counter()
    labels = tuple(range(width))
    new_labels = (*labels, width)
    legal_checked_for_new_bonds = 0
    started = perf_counter()
    for roster, states in faithful.items():
        present = tuple(i for i in range(len(laws)) if roster & (1 << i))
        history = [laws[i] for i in present]
        written = set(history)
        held = set().union(*(law_pairs[i] for i in present))
        active = sorted(set().union(*map(set, history)))
        connected = bool(active) and len(distances(history, active)[active[0]]) == len(active)
        reachable = roster in paths
        active_all = len(active) == width
        assert not reachable or connected
        classes = [results["all_labelled"]]
        if active_all:
            classes.append(results["all_old_names_written"])
        if reachable:
            classes.append(results["reachable_from_one_knot"])
        if active_all and reachable:
            classes.append(results["all_old_names_written_and_reachable"])
        if connected:
            classes.append(results["connected_on_written_old_names"])

        rows = frozenset(
            tuple(value ^ sign for value in state)
            for index, state in enumerate(representatives) if states & (1 << index)
            for sign in (0, 1)
        )
        before_min = {}
        for axes in bonds(Relation(labels, rows)):
            for pair in combinations(sorted(axes), 2):
                before_min[pair] = min(before_min.get(pair, width), len(axes) - 1)
        local = Counter(faithful_old_rosters=1, held_writes=len(held))
        all_preroster_pairs.update(str(before_min.get(pair, "unbonded")) for pair in name_pairs)
        for a, b in sorted(held):
            marked = [pair for pair in name_pairs if a not in pair and b not in pair]
            passes = not any(
                tuple(sorted((a, *pair))) in written and tuple(sorted((b, *pair))) in written
                for pair in marked
            )
            if not passes:
                local["refused_writes"] += 1
                continue
            local["faithful_writes"] += 1
            local["marked"] += len(marked)
            unbonded = [pair for pair in marked if pair not in before_min]
            eligible = [pair for pair in marked if before_min.get(pair, 0) >= 4]
            local["marked_before_unbonded"] += len(unbonded)
            local["eligible"] += len(eligible)
            local["marked_before_below_four"] += len(marked) - len(unbonded) - len(eligible)
            assert not eligible, "The finite five-/six-name arity bound failed"
            if unbonded and full_controls:
                child_rows = frozenset(
                    (*row, value) for row in rows for value in (0, 1)
                    if len({row[a], row[b], value}) > 1
                )
                child_bonds = bonds(Relation(new_labels, child_rows))
                local["unbonded_to_finite"] += sum(
                    any(set(pair) <= axes for axes in child_bonds) for pair in unbonded
                )
                legal_checked_for_new_bonds += 1
        for category in classes:
            category.update(local)
    return {
        "categories": results,
        "all_preroster_pair_distances": all_preroster_pairs,
        "unbonded_control_extensions_replayed": legal_checked_for_new_bonds,
        "seconds_after_roster_index": perf_counter() - started,
    }


def native_relation(laws, names):
    clauses = []
    for knot in laws:
        clauses.append(" ".join(map(str, knot)))
        clauses.append(" ".join(f"-{name}" for name in knot))
    return Relation.from_cnf(clauses, tuple(map(str, names)))


def ternary_gate(relation, history):
    written = set(history)
    failure = []
    for names in combinations(relation.variables, 3):
        observed = relation.project(names)
        row = tuple(map(int, names))
        if row in written:
            report = check_knot(observed, names[:2], names[2])
            expected = [(0, 0, 0), (1, 1, 1)]
            passes = report.is_knot and observed.excluded() == expected
        else:
            passes = observed.is_full()
        if not passes:
            failure.append({"names": row, "excluded": [word(bits) for bits in observed.excluded()]})
    return failure


def word(bits):
    return "".join(str(int(value)) for value in bits)


def verify_case(case, width):
    """Use chronological fresh labels and check each written and unwritten ternary word."""
    rename = {}
    old = case["old_replay"]
    proposed = [*old, {"law": [*case["payer"], width], "payer": case["payer"]}]
    chronology = []
    history = []
    before = None
    for i, step in enumerate(proposed):
        letter = tuple(step["law"])
        new = sorted(set(letter) - rename.keys())
        payer = step["payer"]
        assert len(new) <= 1 if i else len(new) == 3
        if payer is None:
            assert i == 0
            relabelled_payer = None
            donors = []
        else:
            relabelled_payer = tuple(sorted(rename[name] for name in payer))
            donors = [j for j, law in enumerate(history) if set(relabelled_payer) <= set(law)]
            assert donors
        for name in new:
            rename[name] = len(rename)
        law = tuple(sorted(rename[name] for name in letter))
        assert law not in history
        history.append(law)
        relation = native_relation(history, range(len(rename)))
        assert not ternary_gate(relation, history)
        if before is not None and new:
            assert relation.project(before.variables) == before
        chronology.append({"knot": law, "payer": relabelled_payer, "donor_prefix_indices": donors,
                           "complete_states": len(relation.rows),
                           "ternary_tables_checked": len(tuple(combinations(relation.variables, 3)))})
        if i < len(old):
            before = relation
    assert before is not None
    after = relation
    assert after.project(before.variables) == before
    mark = frozenset(str(rename[name]) for name in case["marked_pair"])
    before_min = bond_minimum(before, mark)
    after_min = bond_minimum(after, mark)
    assert (before_min, after_min) == (case["before"] if case["before"] != 99 else None, case["after"])
    before_steps = distances(history[:-1], tuple(map(int, before.variables)))
    after_steps = distances(history, tuple(map(int, after.variables)))
    assert all(before_steps[a].get(b) == after_steps[a].get(b)
               for a, b in combinations(map(int, before.variables), 2))
    final_bonds = []
    if after_min is not None:
        for axes in bonds(after):
            if mark <= axes and len(axes) == after_min + 1:
                names = sorted(axes)
                table = after.project(names)
                check = check_knot(table, names[:-1], names[-1])
                assert check.is_knot
                final_bonds.append({"names": list(map(int, names)), "missing": [word(x) for x in table.excluded()],
                                    "all_but_one_projections": [len(table.project(sorted(axes - {name})).rows)
                                                                for name in names],
                                    "allowed": len(table.rows)})
    return {
        "canonical_relabel": rename,
        "chronology": chronology,
        "marked_pair": sorted(map(int, mark)),
        "before_distance": before_min,
        "after_distance": after_min,
        "old_steps_both": [dict(names=[a, b], steps=before_steps[a].get(b))
                           for a, b in combinations(map(int, before.variables), 2)],
        "old_assignment_order": list(map(int, before.variables)),
        "before_allowed": [word(bits) for bits in sorted(before.rows)],
        "after_old_projection": [word(bits) for bits in sorted(after.project(before.variables).rows)],
        "after_allowed": [word(bits) for bits in sorted(after.rows)],
        "smallest_target_bonds_after": final_bonds,
    }


def fixture_controls():
    founder = [(0, 1, 2)]
    simple = native_relation(founder, range(3))
    assert not ternary_gate(simple, founder)
    blocked_old = [(0, 1, 2), (0, 1, 3), (1, 2, 3)]
    blocked_new = [*blocked_old, (2, 3, 4)]
    prior = native_relation(blocked_old, range(4))
    refused = native_relation(blocked_new, range(5))
    assert not ternary_gate(prior, blocked_old)
    observed = ternary_gate(refused, blocked_new)
    assert observed == [{"names": (0, 1, 4), "excluded": ["001", "110"]}]
    assert refused.project(prior.variables) == prior

    names = tuple("abcde")
    parity = Relation.from_predicate(names, lambda state: sum(state.values()) % 2 == 0)
    parity_extended = Relation((*names, "h"), frozenset((*row, row[0] ^ row[1]) for row in parity.rows))
    target = {"a", "b"}
    assert (bond_minimum(parity, target), bond_minimum(parity_extended, target)) == (4, 2)
    assert parity_extended.project(names) == parity
    return {
        "single_native_knot": {"states": len(simple.rows), "missing": [word(x) for x in simple.excluded()]},
        "native_gate_refusal": {"old_knots": blocked_old, "payer": [2, 3], "new_knot": blocked_new[-1],
                                 "failure": observed, "old_projection_preserved": True},
        "parity_detector_only": {"before": 4, "after": 2, "old_projection_preserved": True,
                                 "is_a_held_pair_ternary_history": False},
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--check-unbonded", action="store_true")
    args = parser.parse_args()
    receipt = loads(args.receipt.read_bytes())
    width = receipt["declared_old_names"]
    began = perf_counter()
    verified = summarize(width, args.check_unbonded)
    fields = ["faithful_old_rosters", "held_writes", "refused_writes", "faithful_writes", "marked",
              "marked_before_below_four", "marked_before_unbonded", "eligible"]
    if args.check_unbonded:
        fields.append("unbonded_to_finite")
    for category, counts in verified["categories"].items():
        for field in fields:
            assert counts[field] == receipt[category][field], (category, field, counts[field], receipt[category][field])
            counts[field] += 0
    result = {
        "source_sha256": sha256(args.receipt.read_bytes()).hexdigest(),
        "width": width,
        "verified_fields": fields,
        **verified,
        "fixtures": fixture_controls(),
    }
    for label in ("first_reachable_unbonded_to_finite_control", "first_reachable_distance_three_unchanged_control"):
        if receipt[label] is not None:
            result[label] = verify_case(receipt[label], width)
    result["wall_seconds"] = perf_counter() - began
    args.output.write_text(dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
