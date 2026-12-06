"""Authenticate the supplied birth-99 stage and its seventeen comparisons."""

from functools import cache
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = "FREE-READING-AFTER-65-20261205-001"
sys.path.append(str(ROOT / "research" / PARENT / "independent"))

from origin389 import MARK as OLD_MARK, Q, R, S, S_WORDS, WORDS, origin as fork_65
from clock389 import path as b389_path
from chronology370 import names, replay
from payment381 import audit_layout, matched_N
from relations370 import digest, git_bytes, read_at, require, stages
from replay379 import native
from replay385 import equal
from replay389 import RENAMED as PRIOR_RENAMED
from retained_originals import Comparison, gate
from score385 import born_clock
from source_parent import array_prefix


TICKET = HERE.parent.name
PARENT_SEAL = "3a2e1cbab25a078bbb4dba20ecf5b9d5881c5b4e"
B389_SCIENCE = "87dabfb2345147d5e59880035831f36cfa614038"
TIP_RECEIPT = f"research/{PARENT}/next_payment/result.json"
DETAIL_RECEIPT = f"research/{PARENT}/next_payment/receipts.json.gz"
INCUMBENT_GROUP = 7
ACTUAL_END, MARK, CAP = 98, 99, 47
GROUPS = tuple(range(8))
T, T_WORDS = (46, 4, 44, 58), ("0000", "1111")
SLOT = 1
GROWN = (46, 44, 58)
Y, PAIR, THIRD = (25, 46, 58), (25, 58), 46
BEFORE_SHA = "cb9698c31e83396e09354bee1404f6d2bc975da76a17dee3694917d6313da5fd"
STAGE_SHA = "a047cf9794b4808c2de135cb2bacb1910541d0a4a23beb90ac55f9fc40830f90"


def scheduled(g):
    require(type(g) is int and g in GROUPS, "The seed is outside the registered order")
    return 202612053391000 + g


def save(name, obj, *, compressed=False):
    raw = (json.dumps(obj, indent=None if compressed else 2, separators=(",", ":") if compressed else None) + "\n").encode()
    raw = gzip.compress(raw, mtime=0) if compressed else raw
    (HERE / name).write_bytes(raw)
    return {"file": name, "sha256": sha256(raw).hexdigest()}


@cache
def origin():
    past = fork_65()
    locator = b389_path(INCUMBENT_GROUP, "physical")
    archived = git_bytes(PARENT_SEAL, locator)
    require(archived == git_bytes(B389_SCIENCE, locator), "The closed prefix through 98 differs from its scientific tape")
    original = archived.decode("ascii")
    take = ACTUAL_END - OLD_MARK
    births = tuple(map(tuple, array_prefix(original, "births", take)))
    addressed = array_prefix(original, "accepted_events", take)
    raw = array_prefix(original, "raw", addressed[-1]["raw_draw"])
    refuse = array_prefix(original, "refusals", sum(r[5] == "rejected" for r in raw))
    seed = 202612052389007
    checked = replay(past["stage"], births, raw, refuse, seed, 0.9)
    summary = read_at(PARENT_SEAL, TIP_RECEIPT)["evidence"]
    payload = gzip.decompress(git_bytes(PARENT_SEAL, DETAIL_RECEIPT))
    require(sha256(payload).hexdigest() == summary["receipts_gzip_payload_sha256"], "The licensed tip proof has a different detail digest")
    detailed = json.loads(payload)
    before = past["stage"]
    prior = {label: a.clone() for label, a in past["roots"].items()}
    observed, actual_payers = [], []
    real_raw = [r for r in raw if r[5] == "accepted"]
    for i, (k, event, row) in enumerate(zip(births, addressed, real_raw, strict=True), 1):
        absolute, p = OLD_MARK + i, tuple(event["held_pair"])
        donors = [j for j, law in enumerate(before) if set(p) < set(law)]
        require(donors and donors == event["payer_roster_indices"] and event["birth"] == event["absolute_birth"] == absolute
                and event["local_birth"] == i and event["stage_sha256"] == digest(before + (k,))
                and row == [event["raw_draw"], i, list(p), event["third"], list(k), "accepted", event["gate_reason"]],
                "A recorded inherited birth changes age, identity or actual paying pair")
        choices = {label: a.write(absolute, k, p, exact=True) for label, a in prior.items()}
        require(all(v["uses_recorded_payer"] for v in choices.values()), "One original paid lineage already stopped before the licensed tip")
        observed.append({"birth": absolute, "knot": k, "actual_pair": p, "comparison_steps": choices})
        actual_payers.append(p)
        before += (k,)
    stage = before + (Y,)
    upper = past["births"] + births + (Y,)
    donors = [j for j, law in enumerate(before) if set(PAIR) < set(law)]
    available = tuple(p for p in ((25, 46), PAIR, (46, 58)) if any(set(p) < set(law) for law in before))
    require(len(upper) == MARK and len(raw) == 142 and len(births) == 33 and donors == [127] and before[127] == (25, 32, 58)
            and available == (PAIR,) and Y not in before and born_clock(past["base"], upper)[58] == 94
            and digest(before) == BEFORE_SHA == summary["recorded_prefix_sha256"] == checked["terminal_roster_sha256"]
            and digest(stage) == STAGE_SHA == summary["licensed_tip"]["stage_sha256"]
            and names(before) == names(stage) == set(range(60)) and summary["new_proposal_draws"] == summary["after_tip_growth"] == 0,
            "The source proof alters the actual 98-stage or the one unoffered lawful write")
    paid = {label: arm.write(MARK, Y, PAIR, exact=True) for label, arm in prior.items()}
    require(len(paid) == 14 and all(v["uses_recorded_payer"] and v["gate"]["passes"] for v in paid.values()),
            "An earlier lineage refuses the licensed b99 offer")
    for label, p in detailed["earlier_tip_payments"].items():
        name = PRIOR_RENAMED.get(label, label)
        o = paid[name]
        equal((o["law"], o["payer"], o["before_sha256"], o["passes"], digest(prior[name].arm.paid)),
              (p["mapped_knot"], p["required_payer"], p["before_sha256"], p["passes"], p["gate"]["ordered_stage_sha256"]),
              "the previously verified licensed tip and all fourteen earlier payments")
    local, found = matched_N(before, Y, PAIR, past["source"], past["repeated"], T)
    require(local and len(found["ranked"]) == summary["local_preparation"]["eligible_count"] == 54
            and len(found["attempts"]) == 2 and found["attempts"][0]["anchors"] == (0, 2)
            and not found["attempts"][0]["written"][0]["passes"]
            and found["first_success"]["anchors"] == (0, 10) and found["first_success"]["actual_third"] == THIRD
            and local["fresh_null"].paid[-1] == (46, 60, 61), "The first legal prepared pair for b99 changed")
    roots = prior | {"bare_Y": Comparison(local["omit_N"]), "framed_Y_true": Comparison(local["fresh_true"]),
                     "framed_Y_neutral": Comparison(local["fresh_null"])}
    require(len(roots) == 17 and all(gate(a.arm.paid)["passes"] for a in roots.values()),
            "One of the seventeen exact starting stages fails")
    lifts = {label: audit_layout(a.arm) for label, a in roots.items()}
    shape = stages(before, Y, T)
    require(len(shape["before"]) == 16 and len(shape["after"]) == 14 and tuple(shape["newly_lost"]) == T_WORDS,
            "The two exact source word exclusions do not reproduce")
    n = native(T, shape["after"], 3)
    inherited = past["source_evidence"]["archived_upper_raw_offers"] + len(raw)
    require(inherited == summary["inherited_actual_offers"] == 340 and len(past["base"]) == 34 and len(stage) == 133,
            "The two supplied laws were counted as actual proposal births")
    result = {"source_seal": PARENT_SEAL, "recorded_through": ACTUAL_END, "actual_upper_records": ACTUAL_END - 1,
              "licensed_upper_records": (OLD_MARK, MARK), "archived_raw_attempts": inherited,
              "current_licensed_stage_sha256": STAGE_SHA, "physical_archive": locator, "physical_archive_sha256": sha256(archived).hexdigest(),
              "actual_before_y_clock": checked, "actual_events_66_to_98_sha256": digest(addressed), "actual_raw_66_to_98_sha256": digest(raw),
              "previous_stage_sha256": BEFORE_SHA, "retained_actual_66_to_98": observed,
              "fourteen_previous_tips": paid, "seventeen_gates_and_real_projections": lifts,
              "sponsor_rank_and_whole_stage_tests": found, "source_T": shape, "native_T_K1_K3": n,
              "licensed_tip_detailed_payload_sha256": sha256(payload).hexdigest()}
    return past | {"stage": stage, "births": upper, "payers": past["payers"] + tuple(actual_payers) + (PAIR,),
                   "roots": roots, "T": T, "T_words": T_WORDS, "source391": result}
