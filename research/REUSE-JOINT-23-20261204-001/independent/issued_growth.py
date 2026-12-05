"""Verify the continuation's exact proposal, omission certificates, and accepted clock."""

import argparse
from hashlib import sha256
import json
import sys

from archived_source import (HERE, OLD_FAMILY, REVIEW, ROOT, SOURCE_BIRTH, SOURCE_SEAL, START_SEED,
                             check_raw_trace, exact, git_bytes, known_joint_choice, linked, original_source, read, require)

sys.path.insert(0,str(REVIEW))
from chronology import all_accepted_gates
sys.path.pop(0)


FAMILY=ROOT/"artifacts/REUSE-JOINT-23-20261204-001/REUSE-JOINT-23-20261204-001-E001_later_free_use"
CAP=623
DESIGN="aff6b65a7b5c5adf08e54a64ebb6e78582a18e16"


def obtain(revision):
    frozen=HERE.parent/"preregistration.md"
    git_bytes(frozen,DESIGN)
    base,prefix,old_draws,old_refusals,source_replay=original_source()
    oldest=read(OLD_FAMILY/"growth/history.json",SOURCE_SEAL)
    file=FAMILY/"growth/history.json"
    history_bytes=git_bytes(file,revision)
    record=json.loads(history_bytes)
    births=exact.raw_knots(record["births"])
    require(record["frozen"]["commit"]==DESIGN and record["ancestor"]["seal"]==SOURCE_SEAL and record["seed"]==START_SEED
            and record["ancestor"]["checkpoint_state"]==oldest["checkpoint_state"]
            and record["ancestor"]["checkpoint_state"]["gate_bank_sha256"]==exact.stamp(oldest["checkpoint_state"]["gate_bank"])
            and exact.raw_knots(record["base"])==base and exact.stamp(base)==record["base_sha256"] and births[:SOURCE_BIRTH]==prefix
            and record["starting_accepted_position"]==SOURCE_BIRTH and record["terminal_birth"]==len(births)
            and SOURCE_BIRTH<len(births)<=record["hard_cap"]==CAP and record["additional_accepted_births"]==len(births)-SOURCE_BIRTH
            and record["old_probability"]==0.9 and record["cadence"]==1 and record["weighting"]=="W_pair"
            and record["stage_sha256"]==exact.stamp(base+births) and record["births_sha256"]==exact.stamp(births)
            and (record["stop"]=="observer" and record["decision"] is not None or record["stop"]=="cap" and len(births)==CAP and record["decision"] is None),
            "The continuation is not the precise registered one-stream extension or opened an extra accepted birth")
    added_trace=linked(record["raw_trace"],revision)
    added_rejects=linked(record["refusals"],revision)
    require(added_trace["seed"]==START_SEED and added_trace["raw_offset"]==len(old_draws)==52
            and added_trace["last_preceding_accepted_birth"]==SOURCE_BIRTH and added_trace["counts"]==record["segment_counts"]
            and added_rejects["raw_trace"]==record["raw_trace"],"The restored segment does not start at the same admitted raw offer")
    combined=old_draws+added_trace["rows"]
    refusals=old_refusals+added_rejects["records"]
    clock=check_raw_trace(base,births,START_SEED,combined,refusals)
    published=record["upper_raw_counts"]
    require(clock["raw_trace_digest"]==record["raw_sha256"] and clock["rng_state_sha256"]==record["checkpoint_state"]["rng_state_sha256"]
            and clock["raw_clock"]==published["raw_offers"] and clock["refusal_certificates_checked"]==published["rejected_offers"]
            and clock["accepted_clock"]==published["accepted_births"] and clock["dispositions"].get("repeat",0)==published["repeat_offers"]
            and all(clock["dispositions"].get(k,0)==v for k,v in published.items() if k.startswith(("accepted_","rejected_")) and k not in ("accepted_births","rejected_offers")),
            "The full restored RNG and required-word refusals differ from the issued raw ledger")
    gates=all_accepted_gates(base,births)
    older=known_joint_choice(base,prefix)
    details={"seal":revision,"frozen_design":DESIGN,"history_sha256":sha256(history_bytes).hexdigest(),"frozen_old_source":source_replay,
             "known_22_to_23":older,"raw_rng_draws_and_exact_refusals":clock,"every_single_actual_prefix":gates,
             "continuation_draws_from_53":len(added_trace["rows"]),"continuation_exact_refusals":len(added_rejects["records"]),
             "later_accepted_births":len(births)-SOURCE_BIRTH,"stop_age":len(births),"restored_old_gate_bank_byte_commitment":True}
    return base,births,combined,record,details


def run(revision):
    _,_,_,_,details=obtain(revision)
    (HERE/"issued_growth.json").write_text(json.dumps(details,indent=2)+"\n")
    print(json.dumps({k:details[k] for k in ("stop_age","later_accepted_births","continuation_draws_from_53","continuation_exact_refusals")},indent=2))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--seal",required=True)
    run(cli.parse_args().seal)
