"""Verify the two fixed no-payer cases in the already released first replicate."""

import argparse
import gzip
from itertools import combinations
import json

from origin402 import HERE, ROLES, erase, load, write_output
from payment381 import old
from pilot394 import spellings
from relations370 import digest, read_at, require
from replay402 import ARTIFACT
from replay385 import equal
from retained_originals import Comparison


def confirmed_layouts(group):
    saved = load(group, "receiving-source.json.gz")
    stage = tuple(map(tuple, saved["stage"]))
    calibrated = json.loads(gzip.decompress((HERE / "origins402.json.gz").read_bytes()))
    proof, = (item for item in calibrated["sources"] if item["source_group"] == group)
    require(proof["reference"]["roster_sha256"] == digest(stage), "The example has not been independently enrolled")
    arms = {}
    for label, q in saved["paid"].items():
        pivot, offset = (q["shifts"] or [(proof["initial_names"], 0)])[0]
        a = old.Arm(erase(stage, saved["cuts"][label]), tuple(map(tuple, q["roster"])), pivot, offset, tuple(map(tuple, q["private_bits"])))
        require(proof["full_projection_gate_and_lifts"][label]["roster_sha256"] == digest(a.paid), "One role differs from independently paid enrollment")
        arms[label] = Comparison(a)
    return proof, arms


def endpoint(group, seal):
    path = f"{ARTIFACT}/suffixes/rep-0-group-{group}"
    tape = read_at(seal, f"{path}/physical.json.gz")
    known = read_at(seal, f"{path}/readings.json.gz")
    proof, arms = confirmed_layouts(group)
    steps = tape["absolute_accepted_events"]
    earlier = {4: (69, "omit_D", (1, 22), ()), 5: (75, "omit_M", (25, 29), ((25, 44),))}[group]
    failures = []
    for event in steps:
        age = event["birth"]
        law, actual = tuple(event["knot"]), tuple(event["held_pair"])
        for role in ROLES:
            a = arms[role]
            paid0 = a.arm.paid
            mapping = spellings(paid0)
            physical_alias = [pair for pair in combinations(law, 2) if a.arm.names(pair) in mapping]
            tried = a.write(age, law, actual, exact=True)
            if tried["passes"]:
                continue
            require(not tried["donors"] and tried["reason"] == "drawn_pair_unavailable" and age == steps[-1]["birth"],
                    "A first failure is a different gate or was skipped before the endpoint")
            stored = known["first_failures"][role]
            expected_aliases = [tuple(row["held_pair"]) for row in stored["aliases"]]
            equal((tried["payer"], tried["before_sha256"], list(map(a.arm.names, physical_alias)), role, age),
                  (stored["required_payer"], stored["before_sha256"], expected_aliases, earlier[1], earlier[0]),
                  "the exact frozen paid roster, unavailable payer and each remaining physical alias")
            equal((age, role, actual, physical_alias), earlier, "independent proof of the early chronological closure")
            failures.append({"age": age, "real_raw_draw": event["raw_draw"], "role": role, "knot": law, "actual_payer": actual,
                             "mapped_payer": tried["payer"], "mapped_donors": tried["donors"], "alternative_physical_spelling": physical_alias,
                             "whole_prestage_sha256": digest(paid0), "root_sha256": proof["reference"]["roster_sha256"]})
    require(len(failures) == 1, "A frozen comparison failure is missing or changed role")
    return {"group": group, "irreversible": failures[0]}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--seal", required=True)
    seal = cli.parse_args().seal
    body = {"scientific_seal": seal, "fresh_draws": 0, "first_replicate": [endpoint(group, seal) for group in (4, 5)]}
    print(write_output("early_failures402.json", body))
    print(body)
