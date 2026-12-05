"""Combine the two registered outcomes and the single post-cap payer sensitivity."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import sys

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
STUDY = FAMILY.parent.name
sys.path.insert(0,str(FAMILY))
import further

RECORD = ROOT / "research" / STUDY
OUT = further.OUT
TAPES = "1bf063ebf602413cba3251bb4f72175bc6d577b6"
get = further.archived


def store(path, obj):
    if path.exists():
        assert get(path) == json.loads(json.dumps(obj))
    else:
        with path.open("x") as f:
            json.dump(obj,f,indent=2)
            f.write("\n")


def run():
    checker = further.module("canonical_fixed_words", ROOT/"research/DIRECT-DEEP-REUSE-20261205-001/native_readings.py")
    def gate_row(axes, lost, slot):
        words = tuple(word for word in further.read.WORDS if word not in lost)
        verdict = checker.verified(words, slot)
        assert verdict["is_knot"]
        return {"axes":axes, "lost":lost,"contact":axes[slot],"check":verdict}
    natives = [{"birth":51, "role":"common reading", **gate_row(further.R, further.R_LOST, 2)}]
    keys = ("birth","holder","axes","words","slot","law","payer","direct","original_survival","raw_local","primary","ancestry_raw")
    stats = Counter()
    census, matches = [], []
    for i in range(8):
        phy = OUT/"physical"/f"group-{i}.json"
        seen = OUT/"readings"/f"group-{i}.json.gz"
        further.check_seal(TAPES, (phy,seen))
        group, tape = get(seen), get(phy)
        stats.update(group["tally"])
        assert group["end_local"] == 96 and not group["winner"]
        near = []
        for case in group["losses"]:
            slot,axes,words=case["slot"],case["axes"],case["words"]
            natives.append({"group":i,"birth":case["birth"],"role":"target",**gate_row(axes,words,slot)})
            cut = case["cuts"]["omit_51"]
            stats["original_survival_direct"] += case["direct"] and case["original_survival"]
            stats["both_restore_at_51_cut"] += cut["restores"]
            stats["restores_only_through_R_at_51_cut"] += cut["only_R"]
            stats["direct_restored"] += case["direct"] and cut["restores"]
            stats["raw_local"] += case["raw_local"]
            stats["registered_paid"] += case["primary"]
            if case["raw_local"] or (case["direct"] and case["original_survival"] and (cut["restores"] or case["ancestry_raw"])):
                compact = {k:case[k] for k in keys}
                compact.update(supports={row["word"]:row["counts"] for row in case["cohorts"]},
                               omit51_restores=cut["restores"], omit51_only_R=cut["only_R"],
                               restores_per_sign={w:len(v) for w,v in cut.get("returning_inputs",{}).items()})
                near.append(compact)
                if case["raw_local"]:
                    matches.append(dict(group=i,**compact))
        census.append({"group":i,"seed":tape["seed"],"births":group["end_local"],"raw_draws":group["draws"],
                       "counts":group["tally"],"bare_failure":group["bare_failure"] and group["bare_failure"]["age"],
                       "private_failures":{k:(v or {}).get("birth") for k,v in group["fresh_pair"]["first_refusal"].items()},
                       "closest":near})
    independent = get(RECORD/"independent_further/further_checked.json")
    for k,v in independent["counts"].items():
        assert stats[k] == v
    store(RECORD/"native_readings.json", natives)
    fixed = get(RECORD/"request/receipt.json.gz")
    assert fixed["paid_passes"] and fixed["all_controls_augmented"]["passes"]
    signed = fixed["primary_target"]["intact_original_inputs"]
    assert all(x["before"] == x["survives"] for x in signed.values())
    cal = get(RECORD/"one_change/result.json.gz")
    audit = get(RECORD/"calibration/one_change.json.gz")
    assert cal["local_paid"] == audit["endpoint"]["local_paid_under_one_changed_pair"]
    assert cal["ancestry_raw"] == audit["endpoint"]["ancestry_passes"]
    timing = get(RECORD/"source_windows.json")
    files = [FAMILY/"contract.json", FAMILY/"branches.py", FAMILY/"further.py", FAMILY/"fresh_pair.py", FAMILY/"request.py",
             RECORD/"preregistration.md",RECORD/"request/source.json.gz",RECORD/"request/receipt.json.gz",
             RECORD/"independent_request/source_replay.json.gz",RECORD/"independent_request/later_replay.json.gz",
             RECORD/"independent_request/further_ancestry_0_1_2_3_4_5_6_7.json.gz", RECORD/"request/ancestry.json.gz",
             RECORD/"independent_further/further_checked.json",RECORD/"independent_further/ancestral_timing.json",
             RECORD/"one_change/plan.md",RECORD/"one_change/result.json.gz",RECORD/"calibration/one_change.json.gz",
             RECORD/"native_readings.json",RECORD/"source_windows.json"]
    row = {"schema_version":1,"ticket":STUDY,"experiment_id":STUDY+"-E001","closed":True,
           "evidence_class":"Independent finite computations, a known-source payment replay and an eight-stream conditional sample. One separately fixed single-payer sensitivity on a known near miss.",
           "preregistration":further.PLAN,"source_lock":"c2546362d29c8423c29a0393013d2d131738a925",
           "fresh_code":"26ae6d9941b86ff7fbf46e8e8e016c25e1862bd6","scientific_seal":TAPES,
           "post_cap_design":cal["plan"],
           "stop":"Historical request reached 51. Eight conditional continuations each reached 96 new accepted births. The one-payer sensitivity ended at 101.",
           "request":{"status":fixed["status"],"selected_pair":fixed["selected_disposition"]["pair"],"actual_request":fixed["request"],
                      "target":fixed["target_birth"],"histories":list(fixed["primary_chronology"]),
                      "original_inputs_per_sign":{w:len(v["survives"]) for w,v in signed.items()},
                      "uniform_all_six":fixed["all_controls_augmented"]["passes"]},
           "further":{"census":census,"totals":dict(stats), "new_births":sum(g["births"] for g in census),
                      "raw_draws":sum(g["raw_draws"] for g in census), "raw_local":matches},
           "sensitivity":{"local_paid":cal["local_paid"],"ancestral":cal["ancestry_raw"],"age75":cal["change"],
                          "cohorts":{v["word"]:v["cohort"] for v in cal["signed_fixed_input"]},
                          "restorations":{w:len(v) for w,v in cal["literal_51_restoring_inputs"].items()},
                          "whole_stage_certificates_in_independent_replay":audit["all_distinct_whole_stage_tests"]},
           "original_source_window":{"eligible_prefixes":timing["births_with_all_four_open"],"eligible_direct_panels":timing["direct_panels_with_all_four_open"],
                                     "third_group_first_loss":timing["groups"][2]["first_loss_of_R_in_each_cut"]},
           "canonical_relations_checked":len(natives),"assumptions":["A397","A398","A399"],
           "sha256":{str(path.relative_to(ROOT)):sha256(path.read_bytes()).hexdigest() for path in files}}
    store(OUT/"terminal.json",row)
    print(len(natives),row["further"]["new_births"],row["further"]["raw_draws"],row["further"]["totals"])


if __name__ == "__main__":
    run()
