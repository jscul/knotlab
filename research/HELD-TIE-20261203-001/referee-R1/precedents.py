"""Compare the earlier 44- and 39-knot witnesses and saved joined samples."""

import argparse
import json
from collections import Counter
from itertools import product
from pathlib import Path
from time import monotonic

from layers import P6, T7_SLOTS, pair_components, place_under, read_stage


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
TIED = RESEARCH / "TIED-COPIES-20261203-001"


def read_witness(knots, crossings):
    read = read_stage(knots, 2, {1: crossings}, all_reading_triples=True)
    bound = read["bound_readings_of_27"]
    return {"size": len(knots), "top_needed": read["top_needed"], "gate": read["gate"],
            "pair_components": read["pair_component_sizes"], "strict_for_its_roster": read["strict"],
            "bound_readings": bound, "p6_crossings_bound": sum(k in bound for k in P6)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    begin = monotonic()
    component_counts = Counter()
    one_work_group = Counter()
    examined = 0
    for path in sorted((TIED / "out").glob("near_P6_*.json")):
        batch = json.loads(path.read_text())
        if batch.get("touch", path.stem.endswith("_touch")):
            continue
        for row in batch["rows"]:
            if not (row["faithful"] and row["strict"] and row["joining kept"]):
                continue
            count = len(pair_components(tuple(map(tuple, row["knots list"]))))
            component_counts[count] += 1
            if len(row["groups"]) == 1:
                one_work_group[count] += 1
            examined += 1
            if args.pilot:
                break
        if args.pilot and examined:
            break

    saved = json.loads((RESEARCH / "STRICT-FORM-20261202-001/out/strict7_on_on.json").read_text())
    t7 = tuple(tuple(v + 3*g for g, v in enumerate(k)) for k in T7_SLOTS)
    pool = [place_under(k, suffix) for k in t7 for suffix in product(range(3), repeat=3)]
    prior_44 = read_witness(tuple(pool[i] for i in saved["stage"]), t7)
    earlier = json.loads((TIED / "referee-R1/proof_witness.json").read_text())["construction"]
    prior_39 = read_witness(earlier["height_two_39_knots_three_cyclic_replacements"], P6)
    result = {"previous_44_on_seven_crossings": prior_44, "previous_39_on_six_crossings": prior_39,
              "earlier_joined_rows_marked_strict_and_passing": examined,
              "number_of_pair_components_among_them": dict(sorted(component_counts.items())),
              "number_of_pair_components_in_the_one_work_group_rows": dict(sorted(one_work_group.items())),
              "seconds": round(monotonic() - begin, 3)}
    if args.pilot:
        print("Pilot seconds", result["seconds"])
    else:
        (HERE / "precedents.json").write_text(json.dumps(result, indent=1) + "\n")
        print(examined, "earlier rows;", component_counts[1], "with one shared-pair component")


if __name__ == "__main__":
    main()
