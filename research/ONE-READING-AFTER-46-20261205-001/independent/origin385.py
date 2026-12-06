"""Bind the independent replay to the actual physical stage through birth 46."""

from functools import cache
from hashlib import sha256
from pathlib import Path
import gzip
import json
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARCHIVED_REFEREE = ROOT / "research/FREE-FROM-BIRTH-24-20261205-001/independent"
sys.path.append(str(ARCHIVED_REFEREE))

from clock383 import check_phase as replay_old_K
from fixed383 import fixed as fixed_M, locator as archived_path
from near58 import GROUP as OLD_GROUP, SEAL as OLD_SCIENCE
from relations370 import digest, git_bytes, read_at, require, stages
from retained_originals import ancestor_arms, local_arms
from repeat_as_intermediate import R, SIGNS


TICKET = HERE.parent.name
FAMILY = f"{TICKET}/{TICKET}-E001_free"
ARTIFACT = f"artifacts/{FAMILY}"
MARK = 46
HOLDER = 29
GROUPS = tuple(range(8))
CAP = 47
ARCHIVED_INDEPENDENT = "eb22dff295ee96e165d36b9864cd193c9cf065a6"
OLD_STAGE = "559a2caaec74abb867b9374a4ae2b321952e80febce3a52e37a8deb88ee9d1c1"


def scheduled(group):
    require(type(group) is int and group in GROUPS, "The group is outside the registered fresh seeds")
    return 202612052385000 + group


def save(name, obj, *, compressed=False):
    data = (json.dumps(obj, indent=None if compressed else 2, separators=(",", ":") if compressed else None) + "\n").encode()
    data = gzip.compress(data, mtime=0) if compressed else data
    (HERE / name).write_bytes(data)
    return {"file": name, "sha256": sha256(data).hexdigest()}


@cache
def origin():
    prior = fixed_M()
    base, source = prior["base"], prior["source"]
    k_file = archived_path("K", OLD_GROUP)
    raw = read_at(OLD_SCIENCE, k_file)
    births, payers, old_trace = replay_old_K(OLD_GROUP, "K", raw)
    stage = base + births
    require(len(births) == MARK and digest(stage) == OLD_STAGE == raw["stage_sha256"]
            and births[-1] == (4, 13, 29) and payers[-1] == (13, 29)
            and raw["decision"]["birth"] == MARK and raw["markers"] == {"M": 24, "K": MARK},
            "The physical origin is different from the sealed seventh stream through K46")
    source_matches = read_at(OLD_SCIENCE, archived_path("source", OLD_GROUP, compressed=True))
    prior_arms, old_laws = ancestor_arms(base, births, payers, source, source_matches)
    nearby, local_laws = local_arms(stage[:-1], stage[-1], payers[-1])
    formed = stages(stage[:-1], stage[-1], R)
    require(len(formed["before"]) == 16 and tuple(formed["newly_lost"]) == SIGNS and len(formed["after"]) == 14
            and all(formed["after_shape"].values()) and all(s.first_failure is None for s in prior_arms.values())
            and local_laws["selected_anchor"] == (0, 10), "The inherited R reading or paid source comparisons differ")
    evidence = {"ordered_physical_roster_sha256": digest(stage), "B383_science": OLD_SCIENCE, "B383_independent": ARCHIVED_INDEPENDENT,
                "fixed_prefix_record_sha256": sha256(git_bytes(OLD_SCIENCE, k_file)).hexdigest(), "inherited_K46_clock": old_trace,
                "old_M_D_J_comparison": old_laws, "local_matched_source": local_laws, "R_formation": formed}
    return {"base": base, "births": births, "payers": payers, "stage": stage, "source": source,
            "repeated": {"birth": MARK, "knot": births[-1]}, "R": R, "R_words": SIGNS, "retained_grown": HOLDER,
            "roots": nearby | prior_arms, "origin_evidence": evidence}
