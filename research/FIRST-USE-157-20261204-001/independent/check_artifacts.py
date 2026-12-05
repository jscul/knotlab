"""Cross-check the issued first-use statements and saved full-state witnesses."""

import argparse
import gzip
from hashlib import sha256
from itertools import product
import json

from audit import (ANCHORS,COHORT_SHA,FULL_INPUT_MASK,HERE,HOLDER,PRIOR_RESULTS_SEAL,PRIOR_RESULTS_SHA,ROOT,SOURCE_USE,TERMINAL_SHA,
                   admitted,atomic_record,exact,first_only,git_bytes,names,require)


FAMILY=ROOT/"artifacts/FIRST-USE-157-20261204-001/FIRST-USE-157-20261204-001-E001_first_later_use"


def valid_state(encoded,stage,raw,columns,word):
    state=int(encoded,16)
    require(0<=state<1<<(max(names(stage))+1) and (raw is None or state&FULL_INPUT_MASK==raw) and exact.as_word(state,columns)==word
            and all(admitted(state,k) for k in stage),"An issued full state disagrees with its original, joint bits or retained law")


def compare_primary(base,births,clock,observed,chron,primary,witnesses):
    use=clock["first_use"]
    ports=clock["ports"]
    require(chron["selected"]==chron["accepted_through"]==use==primary["selected_birth"] and chron["last_raw_row"]==clock["raw_acceptance"]
            and chron["complete_stage_sha256"]==clock["complete_stage_sha256"] and chron["sealed_chronology"]["sha256"]==TERMINAL_SHA
            and chron["post_397_raw_range"]==clock["post_397_raw_range"] and chron["post_397_raw_verdicts"]==clock["post_397_raw_dispositions"]
            and chron["all_germane_post_397_raw_rows_through_stop"]==clock["post_397_raw_rows_naming_157"]
            and chron["all_germane_post_397_refusal_certificates"]==clock["post_397_157_rejection_receipts"],"The issued replay uses a differing first use or raw prefix")
    prefix=clock["checked_raw_prefix"]["draw_and_disposition_counts"]
    inherited=clock["inherited_raw_counts"]
    require(chron["all_raw_verdicts"]=={name:prefix[k]+inherited[k] for name,k in (("accepted","accepted_births"),("rejected","rejected_offers"),("repeat","repeat_offers"))}
            and chron["accepted_between_source_and_endpoint_excluding_endpoint"]==clock["intervening_accepted_births"],"The issued disposition counts change an archived draw")
    require(primary["triple_order"]==witnesses["triple_order"]==list(ports) and not primary["fresh_at_use"]
            and primary["source_originals"]==len(observed) and primary["omission_397"]["status"]=="inapplicable"
            and not primary["omission_397"]["one_bit_restoration_tested"],"The issued primary applies a different conditional comparison")
    ordinary=["".join(s) for s in product("01",repeat=3)]
    pre,post=base+births[:-1],base+births
    models=0
    negatives=0
    for stage,key,available in ((pre,"before",ordinary),(post,"after",ordinary[1:-1])):
        raw=witnesses[f"unconditioned_{key}"]
        require(witnesses[f"{key}_stage"]["ordered_stage_sha256"]==exact.stamp(stage) and list(raw["full_state_hex_by_word"])==available
                and list(raw["unsatisfiable_words"])==[w for w in ordinary if w not in available],"The issued unconditional gate differs")
        for word,encoded in raw["full_state_hex_by_word"].items():
            valid_state(encoded,stage,None,ports,word)
            models+=1
        negatives+=len(raw["unsatisfiable_words"])
    for actual,report,(raw,ours) in zip(witnesses["physical_tuples_by_original"],primary["originals_and_marginals"],observed.items(),strict=True):
        require(actual["original"]==report["original"]==raw and report["licensed_157"]==ours["source_sign_157"]
                and not report["both_partners_could_jointly_equal_licensed_157"],"An issued exact primary row differs")
        for stage,key in ((pre,"before"),(post,"after")):
            part=actual[key]
            available=list(ours[key])
            require(report[key]==list(part["full_state_hex_by_word"])==available
                    and part["unsatisfiable_words"]==[word for word in ordinary if word not in available],"The decisive positive or negative allowed-word cell differs")
            for word,encoded in part["full_state_hex_by_word"].items():
                valid_state(encoded,stage,raw,ports,word)
                models+=1
            negatives+=len(part["unsatisfiable_words"])
    return {"primary_complete_models_verified":models,"primary_negative_cells_checked_against_independent_exact_tables":negatives,
            "all_ordinal_and_raw_dispositions_matched":True,"registered_omit_397_inapplicable":True}


def run(seal=None):
    paths={}

    def load(asset):
        path=FAMILY/asset
        body=git_bytes(path,seal) if seal else path.read_bytes()
        paths[asset]=sha256(body).hexdigest()
        return json.loads(gzip.decompress(body) if path.suffix==".gz" else body)

    receipt=json.loads((HERE/"receipt.json").read_text())
    base,births,clock=first_only()
    require(exact.stamp(clock)==exact.stamp(receipt["clock"]),"The earlier independent first-use receipt changed")
    use=clock["first_use"]
    observed={row["original"]:row for row in receipt["result"]["complete_signed_rows"]}
    source=load("replay/source.json")
    mechanism=load("mechanism/first_use.json")
    require(source["source_birth"]==SOURCE_USE and source["source"]["sha256"]==PRIOR_RESULTS_SHA and source["source_seal"]==PRIOR_RESULTS_SEAL
            and source["original_and_sign_157_sha256"]==COHORT_SHA and source["named_originals"]==list(ANCHORS)
            and source["source_397_stage_sha256"]==exact.stamp(base+births[:SOURCE_USE]),"The issued source roster has a different complete-word select")
    for row,(raw,ours) in zip(source["selected"],observed.items(),strict=True):
        require(row["original"]==raw and row["sign_157"]==ours["source_sign_157"]==1-row["sign_30"],"An issued original sign differs")
        valid_state(row["actual_397_hex"],base+births[:SOURCE_USE],raw,(HOLDER,),str(row["sign_157"]))
    require(mechanism["history_sha256"]==TERMINAL_SHA and mechanism["first_later_use"]==mechanism["end"]==use
            and mechanism["using_knot"]==list(clock["knot"]) and mechanism["other_ports"]==list(clock["ports"][1:])
            and not mechanism["genuinely_new_other_names"],"The issued mechanism switches the use or a held name")
    exact_witnesses=0
    for row,(raw,ours) in zip(mechanism["rows"],observed.items(),strict=True):
        t=ours["source_sign_157"]
        require(raw==int(row["original"],16) and t==row["held_157"] and row["individually_missing_equal"]==[21],
                "A mechanism certificate refers to a different original sign or obstruction")
        for stage,states,prior in [(base+births[:-1],row["pre_pair_states"],ours["before"]),
                                   (base+births,row["post_pair_states"],ours["after"])]:
            require({str(t)+word for word in states}==set(prior), "An independently exhaustive boundary table differs from the issued reading")
            for word,value in states.items():
                valid_state(value,stage,raw,clock["ports"],str(t)+word)
                exact_witnesses+=1
    primary=compare_primary(base,births,clock,observed,load("replay/chronology.json"),load("replay/primary.json"),load("replay/states.json.gz"))
    report={"artifact_seal":seal,"sha256":paths,"source_complete_models_verified":len(observed),"use_complete_models_verified":exact_witnesses,
            "exact_before_and_after_tables_per_stage":len(observed),"independent_actual_use_birth":use,
            "every_complete_original_has_fixed_21_opposite_to_157":True,"primary":primary}
    atomic_record(HERE/"issued_receipt.json",report)
    print(json.dumps(report,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal")
    run(parser.parse_args().seal)
