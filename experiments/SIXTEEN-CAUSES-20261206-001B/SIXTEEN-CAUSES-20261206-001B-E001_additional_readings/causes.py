"""Literal cut witnesses and bounded physical attribution for a different reading."""

from collections import Counter
from contextlib import ExitStack

from pysat.solvers import Cadical195

from views import FLIP, complement_reps, cnf, pins


def agrees(stage, state):
    return all(len({state >> name & 1 for name in law}) == 2 for law in stage)


def truth_model(board, width):
    return sum(1 << (entry - 1) for entry in board.get_model() if 0 < entry <= width)


class CutProbe:
    def __init__(self, history):
        self.history = history
        self.width = 1 + max(history.present)
        self.guards = tuple(range(self.width + 1, self.width + len(history.base) + 1))
        held = [[-self.guards[i], *row] for i, law in enumerate(history.base) for row in cnf((law,))]
        self.solver = Cadical195(bootstrap_with=held + cnf(history.actual))
        self.parent_cuts = {}
        for parent in history.direct:
            age = parent["mark"]
            edited = history.actual[:age - 1] + history.actual[age:]
            self.parent_cuts[age] = Cadical195(bootstrap_with=cnf(history.base + edited))

    def close(self):
        self.solver.delete()
        for solver in self.parent_cuts.values():
            solver.delete()

    def probe(self, axes, word):
        forced = pins(axes, word)
        present = list(self.guards)
        mask = (1 << self.width) - 1
        seen = []
        for index, name in enumerate(self.guards):
            present[index] = -name
            if self.solver.solve(assumptions=present + list(forced)):
                state = truth_model(self.solver, self.width)
                erased = self.history.base[index]
                assert len({state >> v & 1 for v in erased}) == 1
                assert all((state >> v & 1) == int(bit) for v, bit in zip(axes, word, strict=True))
                seen.append({"lower_index": index, "removed": erased,
                             "witnesses": (hex(state), hex(mask ^ state))})
            present[index] = name
        named = []
        for age, solver in self.parent_cuts.items():
            if solver.solve(assumptions=list(forced)):
                state = truth_model(solver, self.width)
                erased = self.history.actual[age - 1]
                assert len({state >> v & 1 for v in erased}) == 1
                named.append({"upper_birth": age, "removed": erased,
                              "witnesses": (hex(state), hex(mask ^ state))})
        return {"words": (word, word.translate(FLIP)), "literal_original_returns": seen,
                "literal_parent_returns": named}


def spectroscopy(history, scored):
    named = {i for i, _ in history.cuts.values() if i is not None}
    result, histogram = [], Counter()
    with ExitStack() as close:
        board = CutProbe(history)
        close.callback(board.close)
        for row_index in scored["same_close_new_loss"]:
            panel = scored["swaps"][row_index]
            rows = []
            for word in complement_reps(panel["newly_missing"]):
                threshold = board.probe(tuple(panel["axes"]), word)
                restored = {x["lower_index"] for x in threshold["literal_original_returns"]}
                rows.append(threshold | {"matches_archived_eight_exactly": restored == named,
                                         "all_archived_eight": named <= restored,
                                         "both_literal_parent_returns": len(threshold["literal_parent_returns"]) == 2,
                                         "additional_literal_lower_causes": sorted(restored - named)})
            union = {x["lower_index"] for row in rows for x in row["literal_original_returns"]}
            joint = {x["lower_index"] for x in rows[0]["literal_original_returns"]}
            for row in rows[1:]:
                joint.intersection_update(x["lower_index"] for x in row["literal_original_returns"])
            result.append({"swap_index": row_index, "literal": rows, "across_new_pairs_union": sorted(union),
                           "across_new_pairs_intersection": sorted(joint),
                           "max_literal_for_one_pair": max(len(x["literal_original_returns"]) for x in rows)})
            histogram[len(union)] += 1
    return result, histogram
