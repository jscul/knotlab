"""Check two successive payment comparisons directly on the eight-name law."""

from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "THREE-INPUTS-20261214-001" / "referee-R1"))
from literal_three import (  # noqa: E402
    Birth, Diagram, SEED, Solver, append_birth, physical_clauses,
    truth_table_validation, witness,
)


def pair_set(diagram, root, names):
    return {pair for pair in combinations(sorted(names), 2) if diagram.meet(root, pair)}


def parts_from_pairs(names, pairs):
    menus = {x: {x} for x in names}
    for x, y in pairs:
        menus[x].add(y)
        menus[y].add(x)
    result = sorted({tuple(sorted(part)) for part in menus.values()})
    assert sum(map(len, result)) == len(names)
    return result


def missing_parities(diagram, root, names):
    even, odd = 1, 0
    for name in sorted(names, reverse=True):
        even, odd = diagram.node(name, even, odd), diagram.node(name, odd, even)
    missing = diagram.negate(root)
    return [bit for bit, condition in enumerate((even, odd))
            if diagram.and_(missing, condition) != 0]


def check(tape, queries):
    diagram = Diagram()
    root = diagram.primitive(SEED)
    live = set(SEED)
    rank = {name: name for name in range(1, 9 + 6 * len(tape))}
    with Solver(name="g4", bootstrap_with=list(physical_clauses(SEED))) as physical:
        for index, pair in enumerate(tape):
            assert set(pair) <= live
            assert witness(diagram, root, pair, live, rank, physical) is not None
            fresh = tuple(range(9 + 6 * index, 15 + 6 * index))
            root = append_birth(diagram, root, Birth(pair, fresh), rank, physical)
            live.difference_update(pair)
            live.update(fresh)
        answers = {}
        for pair in queries:
            assert set(pair) <= live
            ones = witness(diagram, root, pair, live, rank, physical)
            assert diagram.meet(root, pair) == (ones is not None)
            answers[str(pair)] = {"legal": ones is not None, "ones_in_missing_word": ones}
    return {
        "paid": tape,
        "parts_from_all_literal_two_flips": parts_from_pairs(live, pair_set(diagram, root, live)),
        "parities_of_surviving_names_21_to_26_in_missing_words":
            missing_parities(diagram, root, live & set(range(21, 27))),
        "queries": answers,
    }


def main():
    start = perf_counter()
    common = ((1, 2), (3, 4), (5, 6), (7, 9))
    g1, r1 = (10, 11), (8, 15)
    g2, r2 = (21, 33), (12, 16)
    final_read = (22, 39)
    old_read = (12, 21)
    control = truth_table_validation()
    before = check(common, (g1, r1, old_read, (8, 21), (15, 21)))
    gate1 = check(common + (g1,), (g2, r2, old_read, (12, 22), (16, 22)))
    rival1 = check(common + (r1,), (g2, old_read))
    gate2 = check(common + (g1, g2), (final_read,))
    rival2 = check(common + (g1, r2), (final_read,))
    assert len(before["parts_from_all_literal_two_flips"]) == 1
    assert len(gate1["parts_from_all_literal_two_flips"]) == 1
    for stage, expected in ((before, True), (gate1, True), (rival1, False),
                            (gate2, True), (rival2, False)):
        assert all(item["legal"] == expected for item in stage["queries"].values())
    for stage in (rival1, rival2):
        assert stage["parities_of_surviving_names_21_to_26_in_missing_words"] in ([0], [1])
    print(json.dumps({"seed_and_first_payment_control": control, "common": before,
                      "first_gate": gate1, "first_rival": rival1, "second_gate": gate2,
                      "second_rival": rival2, "seconds": perf_counter() - start}, indent=2))


if __name__ == "__main__":
    main()
