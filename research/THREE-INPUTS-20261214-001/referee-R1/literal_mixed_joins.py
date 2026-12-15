"""Locate the first failed payment on a four-seed-birth matching."""

import argparse
from itertools import product
import json
from pathlib import Path

from literal_three import Diagram, SEED, Solver, append_birth, match_history, physical_clauses, tree_tape, witness


def replay_history(tape, history, limit=None):
    recorded = {"prelude": [birth.pair for birth in tape.prelude], "tape": [birth.pair for birth in tape.common]}
    order = sorted(tape.groups, key=lambda name: (tape.groups[name], name))
    rank = {name: index for index, name in enumerate(order, 1)}
    diagram = Diagram()
    root = diagram.primitive(tuple(map(rank.__getitem__, SEED)))
    live = set(SEED)
    queries = []
    with Solver(name="g4", bootstrap_with=list(physical_clauses(SEED))) as physical:
        for index, (birth, _) in enumerate(match_history(tape, recorded, history), 1):
            assert set(birth.pair) <= live, (index, birth)
            initial_miss = witness(diagram, root, birth.pair, live, rank, physical)
            queries.append({"index": index, "pair": birth.pair, "legal": initial_miss is not None,
                            "initial_witness_ones": initial_miss})
            if initial_miss is None or index == limit:
                break
            root = append_birth(diagram, root, birth, rank, physical)
            live.difference_update(birth.pair)
            live.update(birth.fresh)
    return queries


def replay():
    joins = [(13, 19), (14, 20), (25, 31), (26, 32)]
    tape = tree_tape(4, seed_births=4, joined_pairs=joins)
    history = "AABB"
    queries = replay_history(tape, history)
    assert queries[-1]["index"] == 28 and queries[-1]["pair"] == (104, 159) and not queries[-1]["legal"]
    assert all(row["legal"] for row in queries[:27])
    assert [row["pair"] for row in queries[12:16]] == joins
    join_checks = {}
    for ways in product("AB", repeat=4):
        label = "".join(ways)
        last = replay_history(tape, label, limit=16)[-1]
        join_checks[label] = {"last_queried_payment": last["index"], "legal": last["legal"]}
    return {"history": history, "first_join_reserved_for_probe": True, "joins": joins, "queries": queries,
            "join_checks_for_all_histories": join_checks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = replay()
    with args.output.open("x") as file:
        file.write(json.dumps(result, indent=2) + "\n")
    print("Legal payments:", len(result["queries"]) - 1)
    print("First failed payment:", result["queries"][-1])
    print("Histories with all four joins legal:",
          [label for label, last in result["join_checks_for_all_histories"].items() if last["legal"]])


if __name__ == "__main__":
    main()
