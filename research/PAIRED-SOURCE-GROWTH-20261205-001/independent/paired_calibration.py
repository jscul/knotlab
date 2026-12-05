"""Calibrate the raw M/K test using the immutable earlier group-6 case."""

import json

from paired_reader import HERE, Project, require, double_cut_liveness, earliest_repeat, independent_loss, read_after_repeat
from audit_later import read_selected_source
from direct_inputs import path, read_at
from joint_omissions_diagnostic import DONORS, SOURCES, OUTCOMES


def known_case():
    base = tuple(map(tuple, read_at(DONORS, path("donors", 6))["base"]))
    source = read_selected_source(read_at(SOURCES, path("enrollment", 6)))
    tape = read_at(OUTCOMES, path("later", 6))
    births = tuple(map(tuple, tape["births"][:99]))
    first, signs = earliest_repeat(base, births[:22], source)
    require(first["birth"] == 22 and first["knot"] == (6, 13, 21), "The historical pair source changed")
    live = double_cut_liveness(base, births, source, first)
    require(live["first_subsequent_exclusion"] is None, "The old words close again before the known archival use")
    q = (0, 1, 45, 10)
    with Project(base + births[:-1]) as pre, Project(base + births) as post:
        panel = {"axes": q, "holder": 45, "slot": 2, "before": list(pre.table(q)), "after": list(post.table(q))}
    result = independent_loss(base, births, 99, source, first, panel, "0111")
    require(result["raw_full_direct"] and all(r["surviving_inputs"] == r["inputs_before"] == 34 for r in result["cohorts"].values()),
            "The historical calibration fails the joint, D and J signed cuts or exact original survival")
    contrast = read_after_repeat(base, births[:35], source, first, only_direct=True)
    miss, = (v for v in contrast["losses"] if v["birth"] == 35 and v["axes"] == (28, 1, 6, 10))
    require(miss["cuts"]["omit_J"]["both_restore"] and not miss["cuts"]["omit_J"]["exclusive_via_Q"] and not miss["raw_full_direct"],
            "The historical direct b35 bypass is incorrectly credited")
    return {"only_archived": True, "source": source, "first_replacement": first, "source_prefix_signs": signs,
            "literal_double_cut_live_through": 99, "known_direct_result": result, "archived_b35_with_allowed_Q_bypass": miss}


if __name__ == "__main__":
    data = known_case()
    (HERE / "paired_calibration.json").write_text(json.dumps(data, indent=2) + "\n")
    print("Archive matches M 18, K 22, N 99, both signs and 34 originals per sign")
