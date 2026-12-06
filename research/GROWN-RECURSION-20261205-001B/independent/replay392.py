"""Independent replay of the first-mark window on the eight closed B392 tapes."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
from subprocess import run
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREDECESSOR = "FREE-READING-FROM-58-20261205-001"
sys.path.append(str(ROOT / "research" / PREDECESSOR / "independent"))

from origin387 import CAP, GROUPS, MARK, OLD_STAGE, OLD_WIDTH, origin
from clock387 import source_checked
from chronology370 import names, replay
from read387 import candidate_histogram, measured
from relations370 import digest, git_bytes, read_at, require
from replay385 import equal
from replay387 import first_fork, live_payment_records, reconcile_count, winner


TICKET = HERE.parent.name
FAMILY = f"{TICKET}/{TICKET}-E001_free"
ARTIFACT = f"artifacts/{FAMILY}"
REGISTERED_SOURCE = "3a2e1cbab25a078bbb4dba20ecf5b9d5881c5b4e"


def path(stream, kind):
    suffix = ".gz" if kind in ("first_readings", "pre_offer_menus") else ""
    return f"{ARTIFACT}/streams/stream-{stream}/{kind}.json{suffix}"


def save(filename, payload, *, compressed=False):
    buf = (json.dumps(payload, separators=(",", ":") if compressed else None, indent=None if compressed else 2) + "\n").encode("utf-8")
    if compressed:
        buf = gzip.compress(buf, mtime=0)
    (HERE / filename).write_bytes(buf)
    return {"file": filename, "sha256": sha256(buf).hexdigest()}


def seed(g):
    require(type(g) is int and g in GROUPS, "A seed lies outside the eight registered choices")
    return 202612053392000 + g


def frozen_inputs(design, code, science):
    for a, b in ((design, code), (code, science)):
        run(["git", "merge-base", "--is-ancestor", a, b], cwd=ROOT, check=True)
    fixed = read_at(design, f"experiments/{FAMILY}/contract.json")
    require(fixed["ticket"] == TICKET and fixed["status"] == "Frozen" and fixed["input_revision"] == REGISTERED_SOURCE,
            "The active physical input differs from the frozen history and calibrated witnesses")
    equal(fixed["schedule"], {"first_birth": MARK + 1, "per_stage_accepted_cap": CAP,
                              "proposal_seeds": [seed(i) for i in GROUPS], "present_third_weight": 0.9},
          "the first window, seed order, age limits and weighting")
    out = {}
    for loc, want in fixed["input_sha256"].items():
        rev = design if loc == fixed["preregistration"] else REGISTERED_SOURCE
        actual = sha256(git_bytes(rev, loc)).hexdigest()
        require(actual == want, "An immutable reading or condition changes its byte identity")
        out[loc] = actual
    return out


def checked(case, g, tape, stop):
    suffix = tuple(map(tuple, tape["births"]))
    raw, cp = tape["raw"], tape["checkpoint"]
    actual = tape["accepted_events"]
    require(stop["stream"] == tape["group"] == g and seed(g) == stop["seed"] == tape["seed"]
            and stop["start"] == tape["birth_offset"] == tape["window_start_birth"] == MARK
            and tape["window"] == "first" and tape["first_mark_birth"] is None
            and tape["starting_accepted_position"] == 0 and tape["resumed_from_sha256"] is None
            and tape["requested_absolute_cap"] == stop["end"] == tape["terminal_absolute_birth"] == MARK + CAP
            and tape["requested_local_cap"] == len(suffix) == tape["terminal_birth"] == tape["terminal_local_birth"] == stop["new_births"] == CAP
            and stop["stop"] == "first_47_birth_cap" and tape["stop"] == "cap"
            and all(stop[k] is None for k in ("first_primary", "preparation_status", "second_primary", "winner"))
            and tape["decision"] is None and stop["menu_disagreements"] == 0,
            "A released stream shifts its random clock, includes an enrollment, or launches a second window")
    source_checked(case, tape)
    require(case["stage"][-1] == (6, 15, 44) and len(case["base"]) == 34 and len(case["births"]) == MARK
            and len(names(case["stage"])) == OLD_WIDTH and digest(case["stage"]) == OLD_STAGE,
            "The first window starts from anything other than the wholly observed source 58")
    equal(tape["raw_columns"], ["raw_draw", "accepted_position", "held_pair", "third", "knot", "verdict", "gate_reason"],
          "the exact raw proposal fields")
    equal(actual, tape["new_accepted_events"], "no inherited writes included on the fresh tape")
    verified = replay(case["stage"], suffix, raw, tape["refusals"], seed(g), 0.9)
    counts, outcomes = tape["counts"], verified["dispositions"]
    require(stop["new_offers"] == counts["raw_offers"] == len(raw) == verified["raw_draws"]
            and counts["accepted_births"] == outcomes["accepted"] == CAP
            and counts["rejected_offers"] == outcomes.get("rejected", 0)
            and counts["repeat_offers"] == outcomes.get("repeat", 0)
            and tape["raw_sha256"] == digest(raw)
            and tape["stage_sha256"] == stop["stage_sha256"] == verified["terminal_roster_sha256"] == digest(case["stage"] + suffix)
            and cp["rng_state_sha256"] == verified["rng_state_sha256"] == digest(cp["rng_state"])
            and digest(cp["gate_bank"]) == cp["gate_bank_sha256"] and cp["at_birth"] == CAP and cp["at_raw_draw"] == len(raw)
            and tape["accepted_gate_checks"]["individual_prefixes"]["prefixes_certified"] == CAP,
            "The independently reconstructed physical clock or required gate disagrees with the issued record")
    payers = []
    for i, (law, event, row) in enumerate(zip(suffix, actual, (r for r in raw if r[5] == "accepted"), strict=True), 1):
        earlier = case["stage"] + suffix[:i - 1]
        payer = tuple(event["held_pair"])
        sponsor = [j for j, k in enumerate(earlier) if set(payer) < set(k)]
        require(sponsor and sponsor == event["payer_roster_indices"] and event["birth"] == event["absolute_birth"] == MARK + i
                and event["local_birth"] == i and event["birth_offset"] == MARK and event["verdict"] == "accepted"
                and tuple(event["knot"]) == tuple(sorted((*payer, event["third"]))) == law and event["stage_sha256"] == digest(earlier + (law,))
                and row == [event["raw_draw"], i, list(payer), event["third"], list(law), "accepted", event["gate_reason"]],
                "An issued actual birth changes its held-pair alias, complete donor indices or chronological position")
        payers.append(payer)
    return suffix, tuple(payers), verified | {"absolute_start": MARK, "absolute_end": MARK + CAP, "all_actual_payer_indices_checked": len(payers)}


def one(case, seal, g, stop):
    source = read_at(seal, path(g, "physical"))
    claims = read_at(seal, path(g, "first_readings"))
    suffix, payers, time = checked(case, g, source, stop)
    actual = measured(case, suffix, payers, collect_source=False)
    require(winner(actual) is None and claims["decision"] is None and claims["end"] == stop["end"],
            "An actual first mark or second-window enrollment was missed")
    first_fork(case, claims)
    counts, signs = reconcile_count(claims, actual)
    evidence = live_payment_records(case, suffix, claims, actual)
    changed = []
    for raw_event, stage, split in zip(source["accepted_events"], actual["same_actual_payer_by_birth"], claims["prefixes"], strict=True):
        require(raw_event["birth"] == stage["birth"] == split["birth"], "The reading ledger advances past an actual birth")
        for panel, other in zip(stage["panels"], split["panels"], strict=True):
            equal((panel["holder"], panel["slot"], panel["before_mask"], panel["after_mask"]),
                  (other["holder"], other["slot"], other["before_mask"], other["after_mask"]), "all exact actual holder/slot projections")
            if other["words_lost"]:
                changed.append({"birth": raw_event["birth"], "native_write": raw_event["knot"], "payer": raw_event["held_pair"], "panel": other})
    refs = {loc: sha256(git_bytes(seal, loc)).hexdigest() for loc in (path(g, k) for k in ("physical", "first_readings", "stop"))}
    saved = save(f"stream-{g}-referee.json.gz", {"stream": g, "seal": seal, "archive": refs, "stop": stop, "clock": time,
                 "exact_first_read": actual, "counts": counts, "signed": signs, "validated_witnesses": evidence}, compressed=True)
    return {"stream": g, "clock": {k: time[k] for k in ("raw_draws", "dispositions", "all_refusals_verified", "rng_state_sha256")},
            "receipt": saved, "histogram": candidate_histogram(actual), "counts": counts, "signed": signs, "issued_evidence": evidence,
            "source_closures": actual["first_literal_source_closures"], "payment_refusals": actual["first_paid_failures"],
            "changed": changed, "exact_cases": actual["exact_rows"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal", required=True)
    opts = parser.parse_args()
    release = opts.seal
    stops = [read_at(release, path(g, "stop")) for g in GROUPS]
    design, code = stops[0]["design_seal"], stops[0]["code_seal"]
    inputs = frozen_inputs(design, code, release)
    case = origin()
    summaries = []
    combined, signed, hist, exact_checks = Counter(), Counter(), Counter(), Counter()
    raw = Counter()
    tally = read_at(release, f"{ARTIFACT}/summary.json")
    for g, stop in zip(GROUPS, stops, strict=True):
        require((design, code) == (stop["design_seal"], stop["code_seal"]), "A new history changes the frozen code or schedule")
        result = one(case, release, g, stop)
        combined.update(result["counts"])
        signed.update(result["signed"])
        hist.update(result["histogram"])
        exact_checks.update(result["issued_evidence"])
        raw.update(result["clock"]["dispositions"])
        summaries.append(result)
        print(g, result["histogram"], dict(result["issued_evidence"]), result["receipt"], flush=True)
    core = {"streams": len(summaries), "first_marks": combined["primary"], "second_marks": 0, "new_offers": sum(raw.values()),
            "births": combined["physical_births"], "rejected": raw["rejected"], "accepted": raw["accepted"], "repeat": raw["repeat"],
            "first_panels": sum(hist.values()), "first_changed": combined["changed"], "first_exact": combined["exact"]}
    equal({k: tally["counts"][k] for k in core}, core, "all physical and first-read aggregate results")
    print(save("replay_referee.json", {"science_seal": release, "design_seal": design, "executed_seal": code, "inputs": inputs,
                                     "headline": core, "paid_and_read_counts": combined, "signed": signed, "shape_histogram": hist,
                                     "verified_issued_evidence": exact_checks,
                                     "localized_scope": "Physical offers and first-stage reading. Separate referee owns pre-offer menus.",
                                     "streams": summaries, "new_random_draws": 0}))
    print(core, dict(exact_checks))


if __name__ == "__main__":
    main()
