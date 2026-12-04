"""Close the gap before all original knots have a persistent nearby member."""

import json

from milestones import DATA, HERE, measure_stage


def main():
    selection = json.loads((DATA / "growth" / "selection.json").read_text())
    milestones = json.loads((HERE / "milestones.json").read_text())
    bound = json.loads((HERE / "persistent_short_bonds.json").read_text())
    first = milestones["first_appears"]
    limit = bound["all_knots_excluded_from"]
    if limit is None or not first <= limit <= selection["use"]:
        raise ValueError("missing certified bound")
    # This is a reproduction of the bounded gap in this sealed history.
    if limit - first > 16:
        raise ValueError("the earlier interval is larger than this recorded gap")
    early = {milestones["stages"][0]["after_birth"]: milestones["stages"][0]}
    for i in range(first, limit):
        if i not in early:
            early[i] = measure_stage(selection["base"],selection["births"],selection["holder"],i)
    if any(v["unresolved_knot_indices"] for v in early.values()):
        raise ValueError("at least one earlier whole-knot verdict remains open")
    by_birth = {i: d["all_four_knot_indices"] for i, d in sorted(early.items())}
    needed = set(selection["needed_start"])
    record = {"from_birth": first, "persistent_exclusions_from": limit, "through_birth": selection["use"]-1,
              "whole_distance_four_by_birth": by_birth,
              "last_birth_with_whole_distance_four": max((i for i,orig in by_birth.items() if orig),default=None),
              "later_indispensable_and_wholly_four_by_birth": {i:sorted(needed.intersection(orig)) for i,orig in by_birth.items()},
              "additional_stage_certificates": [early[i] for i in sorted(early) if i != first]}
    (HERE / "early_interval.json").write_text(json.dumps(record,indent=2)+"\n")
    print(json.dumps({k:v for k,v in record.items() if k!="additional_stage_certificates"}))


if __name__ == "__main__":
    main()
