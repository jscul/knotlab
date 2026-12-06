"""Reconstruct the archived sixty-four writes and one licensed, unoffered tip."""

from functools import cache
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = "FREE-READING-FROM-58-20261205-001"
sys.path.append(str(ROOT / "research" / PARENT / "independent"))

from origin387 import MARK as OLD_MARK, Q, R, WORDS, origin as fork_58
from clock387 import path as b387_path
from chronology370 import names, replay
from payment381 import audit_layout, matched_N
from relations370 import digest, git_bytes, read_at, require, stages
from replay379 import native
from replay385 import NATIVE, equal
from retained_originals import Comparison, gate
from score385 import born_clock
from source_parent import array_prefix


TICKET = HERE.parent.name
PARENT_SEAL = "311ac657c4a46d35f66fc054f17dffd50480d119"
B387_SCIENCE = "da45a66aab45f7ddc8043217a3207efe41bd1021"
TIP_RECEIPT = f"research/{PARENT}/next_payment/result.json"
DETAIL_RECEIPT = f"research/{PARENT}/next_payment/receipts.json.gz"
INCUMBENT_GROUP = 3
ACTUAL_END, MARK, CAP = 64, 65, 47
GROUPS = tuple(range(8))
S, S_WORDS = (46, 4, 44, 25), ("0001", "1110")
SLOTS = (1, 3)
X, PAIR, THIRD = (3, 44, 46), (3, 46), 44
BEFORE_SHA = "f13fbfe394e91c04e2ca2c7aa8f3415e0c8833306db15ec33de1336679f00b13"
STAGE_SHA = "8a1fc17b1cfc84d9096aaf02fc892845bffa9680f0ca6b4fa32572b659c75988"


def scheduled(g):
    require(type(g) is int and g in GROUPS, "The seed does not belong to the ordered fresh study")
    return 202612052389000 + g


def save(name, value, *, compressed=False):
    data = (json.dumps(value, indent=None if compressed else 2, separators=(",", ":") if compressed else None) + "\n").encode()
    data = gzip.compress(data, mtime=0) if compressed else data
    (HERE / name).write_bytes(data)
    return {"file": name, "sha256": sha256(data).hexdigest()}


@cache
def origin():
    past = fork_58()
    loc = b387_path(INCUMBENT_GROUP, "physical")
    tape = git_bytes(PARENT_SEAL, loc)
    require(tape == git_bytes(B387_SCIENCE, loc), "The recorded stages through 64 differ from the original scientific tape")
    text = tape.decode("ascii")
    needed = ACTUAL_END - OLD_MARK
    upper = tuple(map(tuple, array_prefix(text, "births", needed)))
    events = array_prefix(text, "accepted_events", needed)
    raw = array_prefix(text, "raw", events[-1]["raw_draw"])
    require(len(raw) == 14 and len(upper) == 6, "The inherited physical prefix has a different offer count")
    refused = array_prefix(text, "refusals", sum(r[5] == "rejected" for r in raw))
    first_seed = 202612052387003
    clock = replay(past["stage"], upper, raw, refused, first_seed, 0.9)
    received = read_at(PARENT_SEAL, TIP_RECEIPT)["evidence"]
    payload = gzip.decompress(git_bytes(PARENT_SEAL, DETAIL_RECEIPT))
    require(received["receipts_gzip_payload_sha256"] == sha256(payload).hexdigest(), "The sealed detail digest for the licensed offer differs")
    detail = json.loads(payload)
    accepted = [r for r in raw if r[5] == "accepted"]
    common, observed = past["stage"], []
    prior = {name: arm.clone() for name, arm in past["roots"].items()}
    for i, (k, e, row) in enumerate(zip(upper, events, accepted, strict=True), 1):
        age = OLD_MARK + i
        p = tuple(e["held_pair"])
        supporters = [j for j, law in enumerate(common) if set(p) < set(law)]
        require(supporters and supporters == e["payer_roster_indices"] and e["birth"] == e["absolute_birth"] == age
                and e["local_birth"] == i and e["stage_sha256"] == digest(common + (k,))
                and row == [e["raw_draw"], i, list(p), e["third"], list(k), "accepted", e["gate_reason"]],
                "An inherited raw row changes the actual payer, stage or ordered birth")
        per_role = {name: arm.write(age, k, p, exact=True) for name, arm in prior.items()}
        require(all(v["uses_recorded_payer"] for v in per_role.values()), "The archived before-stage lost an earlier paid branch")
        observed.append({"age": age, "knot": k, "payer": p, "checks": per_role})
        common += (k,)
    base = past["base"]
    births = past["births"] + upper + (X,)
    stage = common + (X,)
    aliases = tuple(p for p in ((3, 44), PAIR, (44, 46)) if any(set(p) < set(k) for k in common))
    require(len(base) == 34 and len(births) == MARK and stage == base + births and len(names(common)) == len(names(stage)) == 48
            and born_clock(base, births)[46] == 61 and aliases == (PAIR,)
            and [j for j, law in enumerate(common) if set(PAIR) < set(law)] == [94] and common[94] == (3, 26, 46)
            and X not in common and digest(common) == BEFORE_SHA == clock["terminal_roster_sha256"] == received["actual_prefix_sha256"]
            and digest(stage) == STAGE_SHA == received["hypothetical_tip"]["stage_sha256"]
            and received["new_proposal_draws"] == received["after_tip_growth"] == 0,
            "The legal but undrawn tip changes the registered physical source or paying pair")
    tips = {name: arm.write(MARK, X, PAIR, exact=True) for name, arm in prior.items()}
    require(all(v["uses_recorded_payer"] and v["gate"]["passes"] for v in tips.values()), "An ancestor branch refuses the licensed triplet")
    for role, receipt in detail["older_payments_at_tip"].items():
        name = NATIVE.get(role, role)
        got = tips[name]
        require(receipt["passes"] and receipt["drawn_used"], "The issued source claims a refused inherited comparison")
        equal([receipt["before_sha256"], receipt["mapped_knot"], receipt["required_payer"], receipt["gate"]["ordered_stage_sha256"]],
              [got["before_sha256"], got["law"], got["payer"], digest(prior[name].arm.paid)],
              "licensed write's translated predecessor, payer, and entire post-gate roster")
    local, attempts = matched_N(common, X, PAIR, past["source"], past["repeated"], S)
    require(local and len(attempts["ranked"]) == received["local_preparation"]["eligible_count"] == 54
            and len(attempts["attempts"]) == 2 and attempts["attempts"][0]["anchors"] == (0, 2)
            and not attempts["attempts"][0]["written"][0]["passes"] and attempts["first_success"]["anchors"] == (0, 10)
            and attempts["first_success"]["actual_third"] == THIRD
            and local["fresh_null"].paid[-1] == (44, 48, 49),
            "The matched birth-65 fresh pair differs from the first lawful recorded preparation")
    roots = prior | {"bare_X": Comparison(local["omit_N"]), "framed_X_true": Comparison(local["fresh_true"]),
                     "framed_X_neutral": Comparison(local["fresh_null"])}
    require(len(roots) == 14 and all(gate(arm.arm.paid)["passes"] for arm in roots.values()),
            "One of the fourteen fork gates fails")
    fixed_checks = {key: audit_layout(arm.arm) for key, arm in roots.items()}
    formed = stages(common, X, S)
    require(tuple(formed["newly_lost"]) == S_WORDS and len(formed["before"]) == 16 and len(formed["after"]) == 14,
            "The licensed knot changes a different signed source relation")
    established = native(S, formed["after"], 0)
    inherited_draws = past["origin_evidence"]["physical"]["clock"]["raw_draws"] + past["origin_evidence"]["physical"]["original_draws_before_stream_6"]
    require(inherited_draws + len(raw) == 198, "The static alternative was inadvertently counted as another archived draw")
    reference = {"physical_reference": loc, "archive_source_seal": PARENT_SEAL, "actual_b387_stage_64": BEFORE_SHA,
                 "actual_prefix_draws_sha256": digest(raw), "actual_prefix_draws_counts": clock["dispositions"],
                 "actual_prefix_events_sha256": digest(events), "archived_upper_raw_offers": inherited_draws + len(raw),
                 "recorded_upper_births": ACTUAL_END, "licensed_writes": 1, "licensed_draws": 0, "licensed_tip_roster_sha256": STAGE_SHA,
                 "sealed_summary_sha256": sha256(git_bytes(PARENT_SEAL, TIP_RECEIPT)).hexdigest(),
                 "verified_details_payload_sha256": sha256(payload).hexdigest(), "actual_59_through_64": observed,
                 "independent_clock_59_through_64": clock, "all_older_licensed_payers": tips, "local_sponsor_gate_audit": attempts,
                 "fourteen_exact_layouts_and_root_gates": fixed_checks, "formed_source": formed, "native_source_K1_K3": established}
    return past | {"births": births, "stage": stage, "payers": past["payers"] + tuple(tuple(e["held_pair"]) for e in events) + (PAIR,),
                   "roots": roots, "older_58": R, "older_58_words": WORDS, "S": S, "S_words": S_WORDS,
                   "source_evidence": reference}
