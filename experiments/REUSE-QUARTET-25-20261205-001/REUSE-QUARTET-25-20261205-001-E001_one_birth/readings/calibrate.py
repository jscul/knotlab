"""Replay the known birth-24 quartet and its own two earlier omissions."""
from contextlib import ExitStack
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Cadical195

import reader


def run():
    roster = reader.Reader()
    baseline = roster.baseline()
    before24 = roster.stage[:-1]
    with ExitStack() as stack:
        before = stack.enter_context(Cadical195(bootstrap_with=reader.clauses(before24)))
        after = stack.enter_context(Cadical195(bootstrap_with=reader.clauses(roster.stage)))
        roster.pre[reader.Q] = reader.projection(before, reader.Q, reader.laws_masks(before24))
        post = reader.projection(after, reader.Q, reader.laws_masks(roster.stage))
        assert len(roster.pre[reader.Q]) == 16
        assert [word for word in reader.WORDS if word not in post] == list(reader.OLD_MISSING)
        assert all(reader.row_checks(post)[key] for key in ("K1", "K2", "K3"))
        archived_cuts = {}
        for label, stage, removed in (
            ("birth24", roster.cuts["birth24"], roster.births[-1]),
            ("lower13", roster.cuts["lower13"], roster.base[reader.LOWER]),
        ):
            formula = list(reader.clauses(stage))
            archived_cuts[label] = {
                "roster": stage, "removed": removed, "masks": reader.laws_masks(stage),
                "raw": stack.enter_context(Cadical195(bootstrap_with=formula)),
                "reimposed": stack.enter_context(Cadical195(bootstrap_with=formula + list(reader.REIMPOSE))),
            }
        known = roster.loss(reader.Q, 0, post, roster.births[-1], archived_cuts, "0001")
        assert known["outcome"] == "strict_both_cut_release"
        # The archived word itself is the calibration here. This says nothing
        # about a new readout or offer on the birth-24 parent.
        law = roster.births[-1]
        roster.stage = before24
        witnesses = roster.check_strict(archived_cuts, law, {"axes": reader.Q, **known})
    assert len(witnesses) == 4
    old_report = reader.canonical(tuple(post), 0)
    missing_before = [row for row in baseline["readings"] if not row["before_free"]]
    assert len(missing_before) == 1 and missing_before[0]["axes"] == (30, 22, 28, 24)
    a = {"source_stage_sha256": baseline["sealed_parent_sha256"],
         "known_reading": reader.Q, "known_before_24": list(reader.WORDS), "known_after_24": list(post),
         "archived_cut_witnesses": witnesses, "archived_canonical_report": old_report,
         "later_reading_precondition": baseline["readings"], "birth25_nominees_scored": 0}
    return reader.store(reader.OUTPUT / "archived_calibration.json", a)


def time_projection_only(repeats=100):
    roster = reader.Reader()
    masks = reader.laws_masks(roster.stage)
    start = perf_counter()
    for _ in range(repeats):
        with Cadical195(bootstrap_with=reader.clauses(roster.stage)) as solver:
            for _, _, axes in reader.AXES:
                replay = reader.projection(solver, axes, masks)
                assert tuple(replay) == tuple(roster.pre[axes])
    return (perf_counter() - start) / repeats


if __name__ == "__main__":
    print(json.dumps({"receipt": run(), "archived_seconds_per_twelve_projections": time_projection_only()}))
