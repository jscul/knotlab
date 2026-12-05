"""Verify the two signed tables and universal full-state extension after admission."""

import argparse
from hashlib import sha256
from itertools import combinations, product
import json
from math import comb
import sys

from gate_replay import FAMILY, HERE, OFFERS, ROOT, THREE_REVIEW, frozen_assembly

sys.path.insert(0,str(THREE_REVIEW))
from private_replay import MATCH, MATCH_SEAL, MATCH_SHA, mirrored
from static_three import (ALL,FULL_INPUT_MASK,HOLDER,MIXED,OLD_SIGNATURE,PINS,PORTS,THREE,admitted,archive,atomic_record,
                          clauses,exact,git,git_bytes,issued,names,pins,require,solve,within)
sys.path.pop(0)


Q=227
H=228
OLDER=ROOT/"artifacts/THREE-AT-446-20261204-001/THREE-AT-446-20261204-001-E001_three_starting_knots"
OLDER_SEAL="a944963921eb7db392eb1d48142850a35f2f5065"
OLDER_TABLE_SHA="99b422b00951390c0915409628b0e05633cc7b0f892763f2c2d3349deceae7f4"
OLDER_STATES_SHA="c894232da1791a4e370838b128d95183c651554443bf2ff539382d2bc3f59cc4"
SOURCE_CORE_SHA="c0eac377b6c34df641d19f35d0749243ba86bf5775d8267c88e3024fd8e3cb39"
RELATION_ORDER=("reference 157","private 227","fresh 228","physical 157",75,156)
ALL_SIX=tuple("".join(word) for word in product("01",repeat=len(RELATION_ORDER)))


def by_sign(roster,holder):
    formula=tuple(clauses(roster))
    table={}
    for anchor,t in OLD_SIGNATURE.items():
        held=pins(PINS,exact.as_word(anchor,PINS))
        yes=solve(formula,held+pins((holder,),str(t)))
        no=solve(formula,held+pins((holder,),str(1-t)),prove=True)
        require("state_hex" in yes and "state_hex" not in no,"An isolated source fails one of the independently supplied licensed signs")
        state=int(yes["state_hex"],16)
        require(within(state,names(roster),roster) and (state>>holder)&1==t and exact.as_word(state,PINS)==exact.as_word(anchor,PINS),
                "An isolated source model changes the asserted licensed sign or pins")
        table[t]={"actual_source_model_hex":hex(state),"opposite_unsat_certificate":no["unsat"]}
    return table


def signed_relation(stage,reference,expected):
    coexist,width,mirror=mirrored(stage,reference)
    axes=(mirror[HOLDER],Q,H,*PORTS)
    rows=[]
    for anchor,t in OLD_SIGNATURE.items():
        support_word=exact.as_word(anchor,PINS)
        held=pins(PINS,support_word)
        states={}
        for word in ALL_SIX:
            got=solve(coexist,held+pins(axes,word))
            if "state_hex" not in got:
                continue
            current=int(got["state_hex"],16)&((1<<width)-1)
            source=sum(1<<x for x,y in mirror.items() if int(got["state_hex"],16)>>y&1)
            validate_joint(state=(current,source),stage=stage,reference=reference,anchor=anchor,word=word)
            states[word]={"actual_and_private_hex":hex(current),"separate_intact_reference_hex":hex(source)}
        projected={
            "reference_75_156":sorted({w[0]+w[4:] for w in states}),
            "private_q_75_156":sorted({w[1]+w[4:] for w in states}),
            "physical_157_75_156":sorted({w[3]+w[4:] for w in states}),
        }
        target=[w for w in expected if int(w[0])==t]
        require(projected["reference_75_156"]==projected["private_q_75_156"]==target
                and set(names(stage))&set(mirror.values())==set(PINS),
                "Signed substituted and private-holder projections do not give the same prescribed words")
        no_equal=None
        if expected==MIXED:
            absent=solve(coexist,held+pins((mirror[HOLDER],*PORTS[1:]),str(t)*3),prove=True)
            require("state_hex" not in absent,"A same-pin equal reference word is newly allowed after joining")
            no_equal=absent["unsat"]
        rows.append({"anchor_hex":hex(anchor),"signed_reference":t,"joint_six_states":states,"joint_six_excluded_words":64-len(states),
                     "absent_equal_word_proof":no_equal,**projected})
    raw_formula=tuple(clauses(stage))
    raw_cells={w:solve(raw_formula,pins((Q,*PORTS[1:]),w),prove=(w not in expected)) for w in ALL}
    unrestricted=[w for w in ALL if "state_hex" in raw_cells[w]]
    require(unrestricted==list(expected),"The unconditioned private-holder table restores or loses a word")
    require({w.translate(str.maketrans("01","10")) for w in rows[0]["joint_six_states"]}==set(rows[1]["joint_six_states"]),
            "The two private signed bins do not complement exactly")
    return {"roster_sha256":exact.stamp(stage),"unconditioned_q_75_156":unrestricted,"unconditioned_cells":raw_cells,"rows":rows}


def validate_joint(state,stage,reference,anchor,word):
    current,source=state
    held=exact.as_word(anchor,PINS)
    require(within(current,names(stage),stage) and within(source,names(reference),reference)
            and exact.as_word(current,PINS)==exact.as_word(source,PINS)==held
            and exact.as_word(source,(HOLDER,))+exact.as_word(current,(Q,H,*PORTS))==word,
            "A six-name witness breaks the exact literal word, pinned bin or ordered roster")


def examples(manifest):
    table=issued(OLDER/"control/tables.json",OLDER_SEAL,manifest,OLDER_TABLE_SHA)
    examples=issued(OLDER/"control/supplied_witnesses.json",OLDER_SEAL,manifest,OLDER_STATES_SHA)
    cases=[]
    for bin_row,(anchor,t) in zip(table["actual_release_sponsor_sectors"],OLD_SIGNATURE.items(),strict=True):
        require(int(bin_row["anchor_hex"],16)==anchor and bin_row["t"]==t,"The old sponsor bins changed their sign")
        for row,bit in zip(bin_row["classes"],(1-t,t),strict=True):
            require(row["possible"] and row["104"]==bit,"The two old-sponsor classes are not known in each sign")
            cases.append(("104 class",anchor,t,row["witness"]))
    for row,(anchor,t) in zip(examples["rows"],OLD_SIGNATURE.items(),strict=True):
        require(int(row["anchor_hex"],16)==anchor and row["t"]==t,"The two issued original release witnesses changed")
        cases.append(("issued actual state",anchor,t,row))
    require(len(cases)==6,"A fixed required actual example has been lost")
    return cases


def constrain_full_old(stage,reference,old_names,raw,ref):
    formula,_,mirror=mirrored(stage,reference)
    source_names=names(reference)
    held=pins(old_names,exact.as_word(raw,old_names))+pins(tuple(mirror[x] for x in source_names),exact.as_word(ref,source_names))
    return formula,held


def full_comparison(initial,actual_post,reference,private,rosters,signs,cases):
    old=names(actual_post)
    raw_mask=(1<<len(old))-1
    core_mask=sum(1<<x for x in names(private) if x not in PINS)
    require(old==tuple(range(201)) and len(names(reference))==180 and set(names(private))&set(old)==set(PINS),
            "The complete current and earlier reference labels were not preserved")
    records=[]
    for label,anchor,t,item in cases:
        raw,ref=(int(item[key],16) for key in ("actual_raw_hex","reference_hex"))
        held=exact.as_word(anchor,PINS)
        bit=(raw>>104)&1
        require(within(raw,old,actual_post) and within(ref,names(reference),reference)
                and exact.as_word(raw,PINS)==exact.as_word(ref,PINS)==held
                and exact.as_word(ref,(HOLDER,))==str(t) and exact.as_word(raw,PORTS)==str(1-t)+str(t)*2
                and bit==item["raw_104"] and item["sponsor_compatible"]==(bit!=t),
                "A locked old comparison state is not an actual equal-word release under the same licensed reading")
        private_source=int(signs[t]["actual_source_model_hex"],16)
        extension=raw|(private_source&core_mask)|((1-t)<<H)
        before_staged=rosters["fresh_before"]
        require(extension&raw_mask==raw and (extension>>H)&1==1-t and (extension>>Q)&1==t
                and all(admitted(extension,k) for k in before_staged) and not admitted(extension,OFFERS[-1][0]),
                "The universal construction does not preserve the old raw assignment or a required before law")
        outcomes={}
        for name,stage in rosters.items():
            formula,held_all=constrain_full_old(stage,reference,old,raw,ref)
            compared=solve(formula,held_all,prove=True)
            exists="state_hex" in compared
            expected=name=="fresh_before" or name=="translated_before" and bit!=t
            require(exists==expected,"Full actual and reference pinning contradicts the registered fresh or translated sponsorship result")
            outcomes[name]={"extends_with_all_current_and_reference_values_pinned":exists,"separate_unsat_certificate":compared.get("unsat")}
        formula,pinned=constrain_full_old(before_staged,reference,old,raw,ref)
        fixed=solve(formula,pinned+pins((Q,H),str(t)+str(1-t)))
        require("state_hex" in fixed and all(admitted(raw,law) for law in initial),"One pre-join matched state needs changed old values or helper signs")
        records.append({"source":label,"original_hex":hex(raw&FULL_INPUT_MASK),"t":t,"104":bit,"h":1-t,
                        "full_raw_hex":hex(raw),"full_reference_hex":hex(ref),"constructive_before_hex":hex(extension),
                        "full_value_profiles":outcomes})
    return records


def check_issued(record,before,after,profiles,reference,private,actual_stages):
    require(record["previous_control_sha256"]==MATCH_SHA and record["frozen_source_core_sha256"]==SOURCE_CORE_SHA and record["earlier_sector_sha256"]==OLDER_TABLE_SHA
            and record["earlier_examples_sha256"]==OLDER_STATES_SHA and record["kept_starting_indices"]==list(THREE)
            and record["source_pins"]==list(PINS) and record["q"]==Q and record["h"]==H and record["six_name_order"]==list(RELATION_ORDER)
            and record["private_before_sha256"]==before["roster_sha256"] and record["private_after_sha256"]==after["roster_sha256"],
            "The sealed comparison names a different sequence, report alphabet or source")
    counts={"verified_issued_joint_states":0,"verified_issued_complete_examples":0}
    for anchor,t in OLD_SIGNATURE.items():
        state=int(record["one_private_model_per_sign"][str(t)],16)
        require(within(state,names(private),private) and (state>>Q)&1==t and exact.as_word(state,PINS)==exact.as_word(anchor,PINS),
                "An issued standalone core model does not prove the signed before-extension formula")
    for name,current in (("before",before),("after",after)):
        stage=actual_stages[f"fresh_{name}"]
        for given,checked,(anchor,t) in zip(record[name],current["rows"],OLD_SIGNATURE.items(),strict=True):
            require(int(given["anchor_hex"],16)==anchor and given["t"]==t
                    and sorted(given["all_six"])==sorted(checked["joint_six_states"])
                    and given["reference_75_156_with_q_h_157_free"]==checked["reference_75_156"],
                    "A sealed six-name table disagrees with the independent complete projection")
            for word,state in given["all_six"].items():
                validate_joint((int(state["current_hex"],16),int(state["reference_hex"],16)),stage,reference,anchor,word)
                counts["verified_issued_joint_states"]+=1
    old_mask=(1<<201)-1
    for expected,other in zip(profiles,record["complete_examples"],strict=True):
        require(all(expected[k]==other[k] for k in ("source","t","104","h"))
                and all(int(expected[k],16)==int(other[k],16) for k in ("original_hex","full_raw_hex","full_reference_hex"))
                and not other["post_with_q_h_free"],"The issued complete example compares a different old assignment")
        witness=int(other["constructed_pre_join_extension"],16)
        require(witness&old_mask==int(expected["full_raw_hex"],16) and (witness>>Q)&1==expected["t"] and (witness>>H)&1==expected["h"]
                and within(witness,names(actual_stages["fresh_before"]),actual_stages["fresh_before"])
                and not admitted(witness,OFFERS[-1][0]),"The issued before extension changes an old variable or a sponsor condition")
        counts["verified_issued_complete_examples"]+=1
    return counts


def check_gate_artifacts(revision,freeze,manifest,gate,lower,births,private):
    summary=issued(FAMILY/"gate/gates.json",revision,manifest)
    require(summary["design"]["commit"]==freeze and summary["all_three_pass"] and summary["first_failure"] is None
            and not summary["new_offers_not_scored"] and summary["held_raw_names"]==201,
            "The issued unpinned calibration does not admit all three chronological offers")
    supplied=lower+births[:-1]+private
    blocks=("reduced_raw_445","supplied_predecessor","first_sponsor","second_sponsor","final_join")
    for key,own in zip(blocks,gate["registered_stage_order_checked"],strict=True):
        other=summary["gates"][key]
        triples=comb(own["names"],3)
        require(other["passes"]==own["gate"]["passes"] and other["laws"]==own["laws"] and other["names"]==own["names"]
                and other["stage_sha256"]==own["roster_sha256"] and other["distinct_triples"]==triples
                and other["required_signed_triple_words"]==8*triples-2*own["laws"],"A sealed gate attests a different roster or incomplete table")
    for index,((law,pair),row) in enumerate(zip(OFFERS,summary["chronological_new_offers"],strict=True),1):
        before=supplied+tuple(k for k,_ in OFFERS[:index-1])
        old=set(names(before))
        donors=[k for k in before if set(pair)<=set(k)]
        all_pairs=sorted({p for k in before for p in combinations(k,2)}&set(combinations(law,2)))
        require(row["position"]==index and row["law"]==list(law) and row["registered_pair"]==list(pair)
                and row["third"]==next(x for x in law if x not in pair) and row["fresh_names"]==sorted(set(law)-old)
                and row["all_held_pairs_in_law"]==[list(p) for p in all_pairs] and row["funded"] and not row["was_duplicate"]
                and row["next_fresh"]==max(old)+1 and [tuple(s["law"]) for s in row["prior_written_sponsors"]]==donors
                and row["stage_gate"]==summary["gates"][blocks[index+1]],"A recorded native sponsor or next fresh distinction changes the gate sequence")
    prefix_path=FAMILY/"gate/prefix_states.json.gz"
    prefix_link=summary["all_written_prefixes"]
    require(prefix_link["path"]==str(prefix_path.relative_to(ROOT)),"The gate prefix witnesses address an unrelated file")
    prefixes=issued(prefix_path,revision,manifest,prefix_link["sha256"])
    written=births[:-1]+private+tuple(k for k,_ in OFFERS)
    saved={row["next_index"]:row for row in prefixes["all_precursor_equal_witnesses"]}
    require(len(saved)==len(prefixes["all_precursor_equal_witnesses"]) and exact.raw_knots(prefixes["base"])==lower
            and prefixes["number_of_laws_added_to_supplied_three_knot_base"]==len(written)==478,
            "The prefix ledger repeats a precursor or switches starting rosters")
    counted=0
    known=set(names(lower))
    for j,law in enumerate(written,1):
        if set(law)<=known:
            row=saved[j]
            state=int(row["all_zero_before_state_hex"],16)
            stage=lower+written[:j-1]
            require(row["triple"]==list(law) and within(state,known,stage) and exact.as_word(state,law)=="000",
                    "A saved full predecessor witness fails a retained earlier law or its then-unwritten equal word")
            counted+=1
        known.update(law)
    require(counted==len(saved)==269 and prefixes["checker_summary"]=={"prefixes_certified":478,"future_laws_tested":269,"failures":[]},
            "A relevant future law is absent from the exact whole-prefix certificate")
    return {"issued_gate_records_checked":5,"written_prefixes_after_supplied_base_certified":478,
            "precursor_full_state_certificates_verified":counted,"audited_native_funding_for_the_three_registered_offers":True}


def run(freeze,revision):
    if revision is not None:
        git("merge-base","--is-ancestor",freeze,revision)
    gate_path=HERE/"gate_replay.json"
    gate=json.loads(gate_path.read_text())
    require(gate["frozen_design"]==freeze and gate["comparison_eligible"] and len(gate["registered_stage_order_checked"])==5,
            "No signed comparison is admitted before every registered raw gate passes")
    base,births,reference,manifest,_,_=archive()
    initial=tuple(base[i] for i in THREE)+births[:-1]
    actual_post=initial+(births[-1],)
    private=frozen_assembly(base,births,manifest)
    supplied=initial+private
    fresh_before=supplied+tuple(k for k,_ in OFFERS[:2])
    fresh_after=fresh_before+(OFFERS[-1][0],)
    translated_before=supplied+((75,104,Q),)
    translated_after=translated_before+(OFFERS[-1][0],)
    rosters={"fresh_before":fresh_before,"fresh_after":fresh_after,"translated_before":translated_before,"translated_after":translated_after}
    require([g["roster_sha256"] for g in gate["registered_stage_order_checked"]]==[exact.stamp(stage) for stage in
            (initial,supplied,supplied+(OFFERS[0][0],),fresh_before,fresh_after)],"The signed comparison rosters missed an independently admitted stage")
    licenses=by_sign(private,Q)
    immutable=by_sign(reference,HOLDER)
    declared_cases=examples(manifest)
    profiles=full_comparison(initial,actual_post,reference,private,rosters,licenses,declared_cases)
    before=signed_relation(fresh_before,reference,ALL)
    after=signed_relation(fresh_after,reference,MIXED)
    canonical=exact.canonical((Q,*PORTS[1:]),MIXED)
    checked=None
    if revision is not None:
        record=issued(FAMILY/"control/comparison.json",revision,manifest)
        checked=check_issued(record,before,after,profiles,reference,private,rosters)
        checked.update(check_gate_artifacts(revision,freeze,manifest,gate,tuple(base[i] for i in THREE),births,private))
    receipt={"frozen_design":freeze,"scientific_revision":revision,"checked_gate_receipt_sha256":sha256(gate_path.read_bytes()).hexdigest(),
             "scientific_inputs":manifest,"fixed_three_original_knots":THREE,"actual_old_names_fixed":201,"separate_intact_reference_names_fixed":180,
             "shared_reading_pins":PINS,"private_holder":Q,"new_name":H,
             "pure_reference_signed_witnesses":immutable,"private_core_signed_witnesses":licenses,"before":before,"after":after,
             "all_six_immutable_example_matches":profiles,"canonical_pooled_mixed_words":canonical,"issued_artifact_checks":checked,
             "universal_extension":"On either pinned bin, the isolated private core supplies q=t. Its only shared names are the fixed pins, so combine its model with every released complete raw and separate reference state. Setting h=1−t makes both sponsors mixed for either 104. The last knot then forbids 75=156=q=t with q,h free.",
             "negative_control":"The old translated sponsor makes the same raw state impossible before the final join exactly when 104=t."}
    atomic_record(HERE/("sealed_replay.json" if revision else "signed_replay.json"),receipt)
    print(json.dumps({"admitted":True,"sealed_against":revision,"fresh_complete_matches_before_after":[sum(p["full_value_profiles"][k]["extends_with_all_current_and_reference_values_pinned"] for p in profiles) for k in ("fresh_before","fresh_after")],
                      "negative_control_matches_before_after":[sum(p["full_value_profiles"][k]["extends_with_all_current_and_reference_values_pinned"] for p in profiles) for k in ("translated_before","translated_after")],
                      "joint_before_after_by_sign":[[len(b["joint_six_states"]) for b in t["rows"]] for t in (before,after)],"issued":checked},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze",required=True)
    parser.add_argument("--seal")
    options=parser.parse_args()
    run(options.freeze,options.seal)
