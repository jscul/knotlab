"""Verify issued source and same-input witnesses against the checked raw history."""

import argparse
import gzip
from hashlib import sha256
import json

from pysat.solvers import Glucose4

from same_input_audit import (AGE,ANCHOR,ANCHORS,COHORT_SHA,FOLLOWUP_SHA,FULL_INPUT_MASK,HERE,HOLDER,INPUTS,JOIN,ORIGIN_CENSUS_SHA,PORTS,
                              ROOT,TERMINAL_SHA,admitted,atomic_record,clauses,exact,full_stream,git_bytes,old_source,pins,projection,require)


FAMILY=ROOT/"artifacts/SAME-INPUT-397-20261204-001/SAME-INPUT-397-20261204-001-E001_source_and_use"


def check_model(state,stage,raw,sign):
    require(state&FULL_INPUT_MASK==raw and (state>>HOLDER)&1==sign and all(admitted(state,k) for k in stage),
            "An issued raw state changes the complete original input, reported sign or a kept law")


def inspect_source(origin,base,births,cohort):
    require(origin["origin"]["sha256"]==FOLLOWUP_SHA and origin["named_originals"]==list(ANCHORS)
            and origin["base_knots"]==len(base) and origin["source_word_sign_sha256"]==COHORT_SHA,
            "The issued source selects a different case")
    require(origin["stage_197_sha256"]==exact.stamp(base+births[:-1]) and origin["stage_198_sha256"]==exact.stamp(base+births),
            "The issued source reads different accepted rosters")
    for reported,(raw,own) in zip(origin["selected"],cohort.items(),strict=True):
        require(reported["original"]==raw and reported["licensed"]==own["source_sign"] and reported["bit_21"]==own["original_21"],
                "At least one issued signed source row differs")
        for sign,value in enumerate(reported["signed_states_197"]):
            check_model(int(value,16),base+births[:-1],raw,sign)
        for sign,value in enumerate(reported["signed_states_198"]):
            if sign==own["source_sign"]:
                check_model(int(value,16),base+births,raw,sign)
            else:
                require(value is None,"The issued source reports an opposing sign after resolution")
    return {"signed_source_inputs_checked":len(cohort),"full_source_state_witnesses_checked":3*len(cohort)}


def inspect_source_mechanism(issued,base,births,cohort):
    require(issued["source_sha256"]==FOLLOWUP_SHA and issued["input_census_sha256"]==ORIGIN_CENSUS_SHA
            and all(tuple(law)==births[int(i)-1] for i,law in issued["source_births"].items()),
            "The source mechanism is attached to a different initial roster")
    before,after,without104=base+births[:-1],base+births,base+births[:103]+births[104:]
    original_signs={}
    for row in issued["rows"]:
        raw=int(row["original"],16)
        sign=row["source_holder"]
        original_signs[raw]=sign
        require(sign==cohort[raw]["source_sign"] and row["value_21"]==((raw>>21)&1)
                and exact.as_word(raw,(5,10,11,22))==str(1-sign)*2+str(sign)*2
                and len(set(exact.as_word(raw,(2,21))))==2,"An original-word role fails the reported paired dependence")
        loser,winner,freed=(int(row[k],16) for k in ("opposing_pre198_state","surviving_198_state","restored_losing_state_without_104"))
        check_model(loser,before,raw,1-sign)
        check_model(winner,after,raw,sign)
        check_model(freed,without104,raw,1-sign)
        require(exact.as_word(loser,births[103])==str(1-sign)*2+str(sign)
                and exact.as_word(loser,births[197])==str(sign)*3 and exact.as_word(freed,births[103])==str(1-sign)*3,
                "A mechanism witness does not demonstrate the opposing demands on 55 at the original determination")
    require(len(issued["rows"])==len(original_signs)==len(cohort),"A source-mechanism proof omits or duplicates a complete original input")
    return {"inputs_checked":len(cohort),"full_source_mechanism_witnesses_checked":3*len(cohort),
            "direct_source_knots":{i:births[i-1] for i in (104,198)}}


def inspect_actual(primary,literal,full,base,births,audit):
    context=audit["whole_upper_context"]
    require(primary["clock"]["history"]["sha256"]==TERMINAL_SHA and primary["triple_order"]==full["triple_order"]==list(PORTS)
            and [[int(raw,16),s] for raw,s in primary["overlapping_inputs_and_licensed_signs"]]==
                [[r["original"],r["source_sign"]] for r in audit["signed_records"] if r["original"] in audit["equal_before_identities"]]
            and primary["all_affected_originals"]==context["original_ids_losing_a_tuple"],"The primary issued crossing differs from the independent evidence")
    stages=(base+births[:AGE-1],base+births[:AGE])
    checked=0
    for source,joint in zip(literal["complete_source_rows_in_numerical_order"],audit["signed_records"],strict=True):
        raw=joint["original"]
        require((source["original"],source["licensed_sign"],source["bit_21"])==(raw,joint["source_sign"],joint["original_21"])
                and source["before_words"]==list(joint["before_396"]) and source["after_words"]==list(joint["after_397"]),
                "A separately issued exact original cohort tuple differs")
        for t, rows in zip(stages,(source["exact_396_states"],source["exact_397_states"]),strict=True):
            for word,state in rows.items():
                actual=int(state,16)
                check_model(actual,t,raw,int(word[0]))
                require(exact.as_word(actual,PORTS)==word,"A supplied exact subcohort state does not show its declared old-port values")
                checked+=1
    global_checked=0
    for index,(t,label) in enumerate(zip(stages,("intact_396_full_models","intact_397_full_models"),strict=True)):
        seen={}
        for raw,rows in full[label]:
            require(raw not in seen,"The issued global table repeats a complete input")
            seen[raw]=sorted(rows)
            for word,state in rows.items():
                actual=int(state,16)
                check_model(actual,t,raw,int(word[0]))
                require(exact.as_word(actual,PORTS)==word,"A supplied global state has a different exact tuple")
                global_checked+=1
        require(exact.stamp([[raw,words] for raw,words in sorted(seen.items())])==context["original_and_tuple_projection_sha256"][index],
                "The full set of realized original and tuple words differs from a separate blocking enumeration")
    return {"complete_source_rows":len(audit["signed_records"]),"full_source_to_use_state_witnesses_checked":checked,
            "global_exact_projection_state_witnesses_checked":global_checked}


def inspect_omission(issued,base,births,audit):
    ref198=base+births[:ANCHOR]
    stages={"reference198":ref198,"actual396":base+births[:AGE-1],"actual397":base+births[:AGE],
            "omitted_actual397":base+births[:ANCHOR-1]+births[ANCHOR:AGE]}
    require(issued["stage_sha256"]=={name:exact.stamp(laws) for name,laws in stages.items()} and issued["holder"]==HOLDER
            and issued["ports"]==list(PORTS[1:]) and issued["shared_originals"]==list(INPUTS) and issued["omitted_knot"]==list(births[ANCHOR-1]),
            "The issued omission uses a different source, change, or shared variables")
    subjects={r["original"]:r for r in audit["signed_records"] if r["original"] in audit["equal_before_identities"]}
    queries,checked=0,0
    for raw,row in zip(subjects,issued["rows"],strict=True):
        expected=subjects[raw]
        licensed=expected["source_sign"]
        require((row["word"],row["licensed_sign"],row["released"])==(raw,licensed,expected["omitted_copy_equal_restored"]),
                "An exact full original or restoration label differs")
        ref_pos=row["reference198"][str(licensed)]
        ref_neg=row["reference198"][str(1-licensed)]
        require(ref_pos["sat"] and not ref_neg["sat"],"Reference no longer uniquely supplies the intact licensed sign")
        check_model(int(ref_pos["reference_hex"],16),ref198,raw,licensed)
        queries+=2
        checked+=1
        for label, claimed in row["by_roster"].items():
            if label=="actual396":
                table=list(expected["before_396"])
            elif label=="actual397":
                table=list(expected["after_397"])
            else:
                table=[w[0]+w[2:] for w in expected["omit_198_after_397_literal_four_port_words"]]
            for bit in (0,1):
                for kind in ("raw","equal"):
                    entry=claimed[kind][str(bit)]
                    can=any(w[0]==str(bit) and (kind=="raw" or w[1:]==str(licensed)*2) for w in table)
                    require(entry["sat"] is can,"An issued exact query result differs from its complete projected table")
                    queries+=1
                    if not can:
                        continue
                    witness=int(entry["actual_hex"],16)
                    check_model(witness,stages[label],raw,bit)
                    checked+=1
                    if kind=="equal":
                        require(exact.as_word(witness,PORTS[1:])==str(licensed)*2,"The issued full extension changes an actual partner value")
                        check_model(int(entry["reference_hex"],16),ref198,raw,licensed)
                        checked+=1
                        if label=="omitted_actual397":
                            require(not admitted(witness,births[ANCHOR-1]) and admitted(witness,JOIN),"The released complete state fails its one-law omission")
    return {"complete_inputs":len(subjects),"all_reported_query_outcomes_rechecked_from_exact_projections":queries,"full_state_witnesses_checked":checked}


def inspect_partners(report,base,births,audit):
    partners=(75,104)
    sponsor=[[i,list(k)] for i,k in enumerate(births[:AGE],1) if 157 in k]
    require(report["history_sha256"]==TERMINAL_SHA and report["births_containing_157_through_397"]==sponsor
            and sponsor==[[351,[75,104,157]],[397,list(JOIN)]],"The new distinction has a different earlier pairing")
    subjects={r["original"]:r for r in audit["signed_records"] if r["original"] in audit["equal_before_identities"]}
    before,after=(base+births[:age] for age in (AGE-1,AGE))
    actual=projection(before,subjects,partners)
    earliest_both=max(next(i for i,k in enumerate(births,1) if name in k) for name in partners)
    ages={}
    solo=0
    for r in report["all_source_inputs"]:
        raw=int(r["original"],16)
        if raw not in subjects:
            continue
        sig=subjects[raw]["source_sign"]
        require(sig==r["source_sign"] and set(actual[raw])==set(r["partner_table_75_104_before_use"]) <= {"01","10"},
                "A saved same-original partner word is different or equal before use")
        transition=r["first_obligatory_partner_disagreement"]
        age=transition["birth"]
        require(transition["earliest_possible_pair_age"]==earliest_both<=age-1 and tuple(transition["knot"])==births[age-1],
                "The stated early partner timing uses a different actual birth")
        older=base+births[:age-1]
        existing=int(transition["prior_equal_pair_state"],16)
        check_model(existing,older,raw,(existing>>HOLDER)&1)
        require(exact.as_word(existing,partners)==transition["prior_pair_word"] in ("00","11"),"The immediate predecessor has no equal partner witness")
        fixed=pins(INPUTS,exact.as_word(raw,INPUTS))
        with Glucose4(bootstrap_with=list(clauses(older+(births[age-1],)))) as solver:
            require(not any(solver.solve(assumptions=fixed+pins(partners,word)) for word in ("00","11")),
                    "An older pair can still agree after the claimed first mandatory disagreement")
        ages[raw]=age
        pre,post=(int(r[k],16) for k in ("before_use_equal_state","surviving_by_flipping_only_157"))
        check_model(pre,before,raw,sig)
        check_model(post,after,raw,sig)
        require(pre^post==1<<157 and exact.as_word(pre,PORTS)==str(sig)*3,"The stated successor can only be read by changing other names too")
        solo+=1
    require(set(ages)==set(subjects) and solo==report["before_states_whose_single_157_flip_satisfies_397"],"A same-word successor case is missing")
    return {"older_and_current_157_laws":sponsor,"exact_prior_partner_tables_checked":len(ages),
            "adjacent_first_disagreement_boundaries":sorted(ages.items()),"actual_witnesses_changing_only_157":solo}


def run(seal=None):
    base,early=old_source()
    births,_=full_stream(base,early)
    receipt=json.loads((HERE/"same_input_receipt.json").read_text())
    cohort={r["original"]:r for r in receipt["result"]["signed_records"]}
    source_digests={}

    def load(asset):
        path=FAMILY/asset
        raw=git_bytes(path,seal) if seal else path.read_bytes()
        source_digests[asset]=sha256(raw).hexdigest()
        return json.loads(gzip.decompress(raw) if path.suffix==".gz" else raw)

    result={"artifact_seal":seal,"source":inspect_source(load("replay/source.json"),base,early,cohort),
            "source_mechanism":inspect_source_mechanism(load("mechanism/source.json"),base,early,cohort),
            "actual":inspect_actual(load("replay/primary.json"),load("replay/source_to_use.json.gz"),load("replay/all_originals.json.gz"),base,births,receipt["result"]),
            "single_omission":inspect_omission(load("replay/static_omission.json"),base,births,receipt["result"]),
            "same_use_partner_mechanism":inspect_partners(load("mechanism/partners.json"),base,births,receipt["result"]),"source_digests":source_digests}
    atomic_record(HERE/"issued_witnesses_receipt.json",result)
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal")
    run(parser.parse_args().seal)
