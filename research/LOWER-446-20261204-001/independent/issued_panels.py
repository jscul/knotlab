"""Verify the sealed actual and private lower panels and literal raw witnesses."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
from itertools import combinations
import json

from pysat.solvers import Cadical195

from replay_446 import AGE,ALL,FULL_INPUT_MASK,HOLDER,OLD_SIGNATURE,PORTS,ROOT,SOURCE_USE,admitted,atomic_record,clauses,exact,frozen_prefix,git,git_bytes,model,names,pins,require,HERE
from private_446 import audit_compared_rosters


FAMILY=ROOT/"artifacts/LOWER-446-20261204-001/LOWER-446-20261204-001-E001_starting_knots"


def signed_complete(encoded,stage,support,anchor,roles,word):
    state=int(encoded,16)
    require(state>=0 and state.bit_length()<=1+max(names(stage))
            and exact.as_word(state,support)==exact.as_word(anchor,support) and exact.as_word(state,roles)==word
            and all(admitted(state,k) for k in stage),"A sealed full-state witness violates a current or copied law or pin")
    return state


def check_actual(base,births,support,own,panel,artifact):
    require(panel["support"]==list(support) and exact.raw_knots(panel["base"])==base and panel["retained_grown_births_per_cut"]==AGE
            and panel["releasing_start_indices"]==own["releasing_starting_laws"]==[],"The actual lower panel uses another support or changes any grown law")
    ref=base+births[:SOURCE_USE]
    counts=Counter()
    for row,paired,ours in zip(panel["cut_rows"],artifact["raw_single_deletion_stage_tables"],own["all_33_starting_laws"],strict=True):
        i=ours["zero_based_starting_law"]
        require(row["deleted_start_indices"]==[i] and paired["deletion"]==i and row["removed"]==paired["removed"]==list(base[i])
                and row["equal_word_allowed"]==[x["released"] for x in ours["signed_checks"]],"A single actual cut is duplicated, swapped or scored differently")
        stages={label:base[:i]+base[i+1:]+prefix for label,prefix in (("before",births[:-1]),("after",births))}
        table=paired["literal_tables"]
        for stage_label,stage in stages.items():
            require(table["stage_sha256"][stage_label]==exact.stamp(stage),"A factored actual table has a differing lower deletion roster")
            with Cadical195(bootstrap_with=list(clauses(stage))) as solver:
                for idx,((raw,t),saved) in enumerate(zip(OLD_SIGNATURE.items(),table["bins"],strict=True)):
                    fixed=pins(support,exact.as_word(raw,support))
                    words=[w[0]+str(t)+w[1:] for w in ALL if solver.solve(assumptions=fixed+pins(PORTS,w))]
                    joint=saved[stage_label]["joint"]
                    require(words==joint["words"] and set(words)==set(joint["states_by_word"]) and len(words)+len(joint["unsat_words"])==16
                            and {w[0]+str(1-t)+w[1:] for w in ALL}<=set(joint["unsat_words"]),"A sealed independent 397 joint cell differs")
                    if stage_label=="after":
                        require(sorted({w[1:] for w in words})==ours["exclusive_pinned_word_tables_after_drop"][idx],"An actual post-cut copied word differs")
                    for w,v in joint["states_by_word"].items():
                        signed_complete(v["actual_hex"],stage,support,raw,PORTS,w[0]+w[2:])
                        signed_complete(v["reference_hex"],ref,support,raw,(HOLDER,),w[1])
                    counts.update({"literal_positive_state_pairs":len(words),"literal_negative_cells":len(joint["unsat_words"])})
    return dict(counts)


def check_admitted_originals(base,births,support,ours,issued):
    require(issued["support"]==list(support) and issued["omissions_allowing_any_new_state_in_bin"]==ours["indices_with_any_new_raw_state"]
            and issued["omissions_allowing_opposite_physical_157"]==ours["indices_with_opposite_physical_157"],"The raw state effect census differs")
    found={}
    for row,checked in zip(issued["rows"],ours["all_33_exact_raw_state_change_cells"],strict=True):
        i=checked["zero_based_starting_law"]
        require(row["starting_index_zero_based"]==i and tuple(row["omitted_knot"])==base[i],"A raw effect is attached to the wrong sole omitted knot")
        if i not in (8,25):
            require(all(not arm["new_original_words"] and arm["state_with_opposite_157"] is None for arm in row["bins"]),"A raw effect exists outside the measured two")
            continue
        stage=base[:i]+base[i+1:]+births
        exact_arms=[]
        for (anchor,t),report in zip(OLD_SIGNATURE.items(),row["bins"],strict=True):
            distinct={}
            for equal in ("000","111"):
                fixed=pins(support,exact.as_word(anchor,support))+pins(base[i],equal)
                with Cadical195(bootstrap_with=list(clauses(stage))) as solver:
                    while solver.solve(assumptions=fixed):
                        raw=model(solver)
                        orig=raw&FULL_INPUT_MASK
                        require(orig not in distinct and not admitted(raw,base[i]) and all(admitted(raw,k) for k in stage)
                                and (raw>>HOLDER)&1==t,"A new full original reappears or violates a retained knot or inherited sign")
                        distinct[orig]=hex(raw)
                        solver.add_clause(tuple(-v for v in pins(tuple(range(27)),exact.as_word(orig,tuple(range(27))))))
            require(len(distinct)==4 and sorted(distinct)==sorted(int(v,16) for v in report["new_original_words"])
                    and report["state_with_opposite_157"] is None,"The four claimed distinct newly admitted full original inputs differ")
            exact_arms.append({"sign":t,"distinct_new_originals":list(map(hex,sorted(distinct))),"full_witnesses":distinct})
        found[i]=exact_arms
    return found


def recover_core(base,births,support,issued):
    source=base+births[:SOURCE_USE]
    require(issued["order"]=="descending" and issued["source_age"]==SOURCE_USE and issued["source_digest"]==exact.stamp(source)
            and issued["support"]==list(support),"An issued private core must be first in the fixed 397 order")
    guards=tuple(range(max(names(source))+2,max(names(source))+2+len(source)))
    terms=[(-g,*term) for g,law in zip(guards,source,strict=True) for term in clauses((law,))]
    keep=set(range(len(source)))
    with Cadical195(bootstrap_with=terms) as solver:
        for i in reversed(range(len(source))):
            trial=keep-{i}
            active=tuple(guards[x] for x in sorted(trial))
            if not any(solver.solve(assumptions=active+pins(support,exact.as_word(raw,support))+pins((HOLDER,),str(1-t))) for raw,t in OLD_SIGNATURE.items()):
                keep=trial
    require(sorted(keep)==issued["source_indices"],"The independent descending source copy has a different roster")
    names_private={int(a):b for a,b in issued["fresh_name_map"].items()}
    return names_private,exact.raw_knots(issued["private_laws"])


def verify_funding(base,births,core,source_ids,arm,final,sponsors,support):
    actual=base+births[:-1]
    previously={p for k in actual for p in combinations(k,2)}
    prior_pairs=set(previously)
    present=set(names(actual))
    q=arm["q"]
    private_rows=[]
    for i,k in zip(source_ids,core,strict=True):
        sponsor=sorted(prior_pairs.intersection(combinations(k,2)))
        fresh=sorted(set(k)-present)
        paid=bool(sponsor) and (not fresh or fresh==[max(present)+1])
        private_rows.append({"source_index":i,"law":list(k),"held_pairs_before":[list(p) for p in sponsor],"fresh_names":fresh,"funded_with_next_fresh_rule":paid})
        prior_pairs.update(combinations(k,2))
        present.update(k)
    details=arm["constructed_source_funding"]
    require(details["rows"]==private_rows and all(not previously.intersection(combinations(k,2)) for k in core)
            and details["cannot_be_paid_even_reordering_these_source_laws"]==source_ids,
            "The private written core's recorded support or possible first native birth differs")
    require(not prior_pairs.intersection(combinations(final,2)) and sponsors==((75,104,q),) and (75,104) in prior_pairs,
            "The first translated sponsor is not the first eligible registered diagnostic")
    held_since=next(i for i,k in enumerate(births[:-1],1) if {75,104}<=set(k))
    require(held_since==208 and births[350]==(75,104,HOLDER) and arm["all_sponsor_offers_funded"],"The privately reused raw sponsor lacks actual held support")
    prior_pairs.update(combinations(sponsors[0],2))
    require(arm["ledger"]==[{"law":list(sponsors[0]),"held_pairs_before":[[75,104]]},
                            {"law":list(final),"held_pairs_before":[list(x) for x in sorted(prior_pairs.intersection(combinations(final,2)))]}],
            "A written prefunding or final join uses a different native pair")
    with Cadical195(bootstrap_with=list(clauses(actual+core))) as solver:
        for raw,t in OLD_SIGNATURE.items():
            fixed=pins(support,exact.as_word(raw,support))+pins((75,104,q),str(t)*3)
            require(not solver.solve(assumptions=fixed),"The translated sponsor loses a raw state on an intact bin")
    return {"written_source_core_laws":len(core),"written_source_laws_with_a_held_pair":sum(bool(r["held_pairs_before"]) for r in private_rows),
            "written_source_laws_also_meeting_next_fresh_rule":sum(r["funded_with_next_fresh_rule"] for r in private_rows),
            "any_native_first_source_offer":False,"sponsor_and_join_natively_funded":True,"translated_sponsor_universally_extends_both_intact_bins":True}


def source_robustness(base,births,support,descending,ascending):
    source=base+births[:SOURCE_USE]

    def signs(stage):
        certainty=[]
        with Cadical195(bootstrap_with=list(clauses(stage))) as solver:
            for raw,t in OLD_SIGNATURE.items():
                fixed=pins(support,exact.as_word(raw,support))
                states={}
                for bit in (0,1):
                    if solver.solve(assumptions=fixed+pins((HOLDER,),str(bit))):
                        state=model(solver)
                        require(all(admitted(state,k) for k in stage) and exact.as_word(state,support)==exact.as_word(raw,support),
                                "A full 397 source witness violates a retained law or chosen input bin")
                        states[bit]=hex(state)
                require(set(states)=={t},"An actual source core or the common-cut counterfactual no longer holds its original sign")
                certainty.append(states)
        return certainty

    cores=[]
    for variant in (descending,ascending):
        require(variant["source_digest"]==exact.stamp(source) and variant["support"]==list(support),"The conditional source proof uses another original core")
        roster=tuple(source[j] for j in variant["source_indices"])
        cores.append({"order":variant["order"],"original_names_cores":[i for i in variant["source_indices"] if i<len(base)],
                      "signed_full_witnesses":signs(roster)})
    overlap=set(cores[0]["original_names_cores"]).intersection(cores[1]["original_names_cores"])
    require(overlap=={26} and base[26]==(6,16,19),"The two original core obstruction sets intersect at a different starting knot")
    exceptional=base[:26]+base[27:]+births[:SOURCE_USE]
    return {"original_names_source_cores":cores,"only_common_starting_index":26,"common_starting_knot":base[26],
            "four_literal_sign_queries_with_only_26_omitted_at_397":signs(exceptional),
            "starting_deletions_certified_to_keep_source_sign_before_446":len(base)}


def run(seal,source_proof_seal):
    actual_independent=json.loads((HERE/"observed_receipt.json").read_text())
    git("merge-base","--is-ancestor",actual_independent["deletion_authority"]["revision"],seal)
    _,base,births=frozen_prefix()
    actual=actual_independent["actual_starting_single_tests"]
    support=tuple(actual["cut"])
    hashes={}

    def load(name,expected=None):
        path=FAMILY/name
        raw=git_bytes(path,seal,expected)
        hashes[name]=sha256(raw).hexdigest()
        return json.loads(gzip.decompress(raw) if path.suffix==".gz" else raw)

    actual_panel=load("actual/deletions.json")
    main=check_actual(base,births,support,actual,actual_panel,load("actual/deletion_states.json.gz",actual_panel["all_full_states"]["sha256"]))
    effects=check_admitted_originals(base,births,support,actual,load("single_deletion_effects.json"))
    selection=load("control/selection.json")
    require(selection["matched"] and selection["actual_release_states_to_match"]==0 and selection["full_state_matching_empty"]
            and selection["actual_panel_sha256"]==hashes["actual/deletions.json"] and len(selection["candidate_order"])==1,
            "A reported match must qualify on the first registered candidate, with no raw release witness invented")
    chosen=selection["selected"]
    arm=load("control/"+chosen["arm_file"],chosen["arm_sha256"])
    core=load("control/cores/"+chosen["core_file"],chosen["core_sha256"])
    name_map,source_core=recover_core(base,births,support,core)
    sponsors=exact.raw_knots(arm["sponsor_laws"])
    final=tuple(arm["upper"])
    require(arm["context"]=="full raw 445" and arm["sponsor_kind"]=="translated 351"
            and arm["pre_sha256"]==exact.stamp(base+births[:-1]+source_core+sponsors)
            and arm["post_sha256"]==exact.stamp(base+births[:-1]+source_core+sponsors+(final,)),"The selected full-context diagnostic changes raw identities")
    funding=verify_funding(base,births,source_core,core["source_indices"],arm,final,sponsors,support)
    control=audit_compared_rosters(base,births,support,births[:-1],SOURCE_USE,core["source_indices"],name_map,source_core,sponsors,final,actual["all_33_starting_laws"])
    require(control["full_match"] and not control["full_releases_comparison"] and arm["same_cut_complete_states"]==[]
            and control["written_prefix_gates"]["prefixes_certified_including_start"]-1==arm["all_written_prefixes"]["prefixes_certified"]
            and control["private_repeated_pairs"]==[[r["fresh_pair"],len(r["source_indices"])] for r in core["q_component_repeated_pairs"]],
            "The no-release match, repeated private pairs or prefix gate differs")
    private=load("control/deletions.json")
    require(private["arm_sha256"]==chosen["arm_sha256"] and private["actual_panel_sha256"]==hashes["actual/deletions.json"]
            and not private["q_and_physical_157_pinned"] and private["omitted_only_actual_starting_knots"]==len(base),"A private score uses a differing arm or pins an actual or copied output")
    for issued,replayed in zip(private["rows"],control["all_33_private_single_deletions"],strict=True):
        require(issued["deleted_start_index"]==replayed["zero_based_starting_law"] and issued["knot"]==list(replayed["starting_law"]),"A private single omitted the wrong actual knot")
        for checked,other,baseline in zip(replayed["signed_checks"],issued["bins"],control["same_joint_tables"][1],strict=True):
            returned=checked["released"]
            expected=sorted(set(baseline)|({checked["equal_word"]} if returned else set()))
            require(returned is other["equal_returned"] and expected==other["substituted_triples"],"A private exact projected deletion does not match the sealed row")
    asc=load("control/cores/core-397-ascending.json")
    robust=source_robustness(base,births,support,core,asc)
    git("merge-base","--is-ancestor",seal,source_proof_seal)
    proof_blob=git_bytes(FAMILY/"source_protection.json",source_proof_seal)
    proof=json.loads(proof_blob)
    require(proof["panel_seal"]==seal and proof["support"]==list(support) and proof["anchors"]==list(OLD_SIGNATURE),
            "The sealed source-protection proof refers to a differing panel or source")
    for given,checked,variant in zip(proof["sufficient_subsets_from_the_private_source_construction_read_on_original_names"],
                                     robust["original_names_source_cores"],(core,asc),strict=True):
        require(given["source_indices"]==variant["source_indices"] and given["original_starting_indices"]==checked["original_names_cores"]
                and given["number_of_laws"]==len(variant["source_indices"])
                and given["physical_157_per_bin"]==[list(r) for r in checked["signed_full_witnesses"]],"The certified source core proof limits differ")
    special=proof["remaining_registered_single_omission_at_the_source"]
    require(proof["shared_starting_indices"]==[robust["only_common_starting_index"]] and special["starting_index"]==robust["only_common_starting_index"]
            and tuple(special["law"])==robust["common_starting_knot"] and special["source_birth"]==SOURCE_USE
            and special["physical_157_per_bin"]==[list(r) for r in robust["four_literal_sign_queries_with_only_26_omitted_at_397"]],
            "The single necessary intersection proof differs at its exceptional 397 query")
    robust.update({"scientific_source_proof_seal":source_proof_seal,"sealed_source_protection_sha256":sha256(proof_blob).hexdigest()})
    receipt={"scientific_seal":seal,"verified_actual_deletion_omissions":len(actual_panel["cut_rows"]),"actual_full_positive_negative_states":main,
             "verified_private_deletion_omissions":len(private["rows"]),"private_releases":private["number_of_releasing_knots"],
             "old_raw_release_states_present_for_matching":0,"proved_four_new_full_originals_each_on_8_and_25":effects,
             "all_starting_law_source_resistance":robust,
             "native_funding_of_constructed_core_and_two_later_offers":funding,"independent_control_replay":control,"sealed_record_hashes":hashes}
    atomic_record(HERE/"sealed_panels_receipt.json",receipt)
    print(json.dumps({k:v for k,v in receipt.items() if k not in ("independent_control_replay","proved_four_new_full_originals_each_on_8_and_25","sealed_record_hashes")},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal",required=True)
    parser.add_argument("--source-proof-seal",required=True)
    options=parser.parse_args()
    run(options.seal,options.source_proof_seal)
