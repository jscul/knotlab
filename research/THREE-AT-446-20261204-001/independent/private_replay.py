"""Independent issued-artifact, sponsor-class, and full old-state checks."""

import argparse
from hashlib import sha256
from itertools import combinations, product
import json
import sys

from static_three import (AGE, ALL, FOUR, FULL_INPUT_MASK, HERE, HOLDER, MIXED, OLD_SIGNATURE, PINS, PORTS, PRIOR, PRIOR_EVIDENCE,
                          ROOT, SOURCE_USE, THREE, admitted, archive, atomic_record, clauses, exact, git, git_bytes, issued, names,
                          pins, require, solve, within)

sys.path.insert(0,str(PRIOR))
from issued_actual import relative, verify_tables
from issued_match import MATCH, MATCH_SEAL, MATCH_SHA
sys.path.pop(0)


FAMILY=ROOT/"artifacts/THREE-AT-446-20261204-001/THREE-AT-446-20261204-001-E001_three_starting_knots"
ORIGINALS=tuple(range(27))
AXES=("intact reference 157","private 227","physical 157",75,156)
WORDS_FIVE=tuple("".join(w) for w in product("01",repeat=len(AXES)))


def private_prefix(base,births,manifest):
    selected=issued(MATCH/"selection.json",MATCH_SEAL,manifest,MATCH_SHA)["selected"]
    control=issued(MATCH/selected["arm_file"],MATCH_SEAL,manifest,selected["arm_sha256"])
    core=issued(MATCH/"cores"/selected["core_file"],MATCH_SEAL,manifest,selected["core_sha256"])
    source=base+births[:SOURCE_USE]
    context=tuple(base[i] for i in THREE)+births[:-1]
    clone=exact.raw_knots(core["private_laws"])
    q=core["q"]
    old=names(context)
    rename={int(x):v for x,v in core["fresh_name_map"].items()}
    copied=tuple(tuple(sorted(rename.get(x,x) for x in source[i])) for i in core["source_indices"])
    sponsors=exact.raw_knots(control["sponsor_laws"])
    upper=tuple(control["upper"])
    require(selected["context"]=="full raw 445" and selected["order"]=="ascending" and selected["sponsor_kind"]=="translated 351"
            and q==rename[HOLDER]==227 and len(clone)==30 and clone==copied and len(old)==201 and old==names(base+births[:-1])
            and set(names(clone))&set(old)==set(PINS) and not set(clone)&set(base+births)
            and sponsors==((75,104,q),) and upper==(75,156,q) and births[207]==(75,80,104),
            "The three-knot control changes the fixed archived source, raw history, sponsor or old identities")
    for anchor,t in OLD_SIGNATURE.items():
        held=pins(PINS,exact.as_word(anchor,PINS))
        feasible=[bit for bit in (0,1) if "state_hex" in solve(tuple(clauses(clone)),held+pins((q,),str(bit)),prove=True)]
        require(feasible==[t],"The unchanged private copy fails to stand alone on a fixed licensed sign")
    held_pairs={p for k in context+clone for p in combinations(k,2)}
    require(set(combinations(sponsors[0],2))&held_pairs=={(75,104)} and set(combinations(upper,2))&held_pairs==set()
            and set(combinations(upper,2))&(held_pairs|set(combinations(sponsors[0],2)))=={(75,q)},
            "One of the actual held sponsors disappeared with removed lower laws")
    return old,q,context+clone+sponsors,upper,selected["arm_sha256"]


def mirrored(stage,reference):
    width=max(names(stage))+1
    rename={x:x if x in PINS else width+x for x in names(reference)}
    require(set(rename.values())&set(names(stage))==set(PINS),"The archival reference unexpectedly shares a private or current grown name")
    other=tuple(tuple(rename[x] for x in law) for law in reference)
    return tuple(clauses(stage+other)),width,rename


def verify_joint_states(rows,stage,reference,q):
    formula,_,rename=mirrored(stage,reference)
    projected=[]
    for row,(anchor,t) in zip(rows,OLD_SIGNATURE.items(),strict=True):
        signed=exact.as_word(anchor,PINS)
        measured=(rename[HOLDER],q,*PORTS)
        feasible=[w for w in WORDS_FIVE if "state_hex" in solve(formula,pins(PINS,signed)+pins(measured,w))]
        require(row["t"]==t and int(row["anchor_hex"],16)==anchor and sorted(row["joint"])==feasible
                and all(w[:2]==str(t)*2 for w in feasible),"Independent five-variable SAT disagrees with a complete signed private table")
        for word,item in row["joint"].items():
            current,copy=(int(item[key],16) for key in ("current_hex","reference_hex"))
            require(within(current,names(stage),stage) and within(copy,names(reference),reference)
                    and exact.as_word(current,PINS)==exact.as_word(copy,PINS)==signed
                    and exact.as_word(copy,(HOLDER,))+exact.as_word(current,(q,*PORTS))==word,
                    "A sealed private joint witness changes the pins, observed word or an actual or copied law")
        relations={key:sorted({w[i]+w[3:] for w in feasible}) for i,key in enumerate(("reference_75_156","q_75_156","physical157_75_156"))}
        require(all(row[k]==v for k,v in relations.items()),"An issued private projection differs when its other holders are left free")
        projected.append({"anchor_hex":hex(anchor),"licensed_sign":t,"joint_witnesses_verified":len(feasible),"impossible_five_bit_words":32-len(feasible),**relations})
    return projected


def pinned_profile(stored,raw_post,reference,old,q,pre,upper,anchor,t):
    raw,copy=(int(stored[k],16) for k in ("actual_raw_hex","reference_hex"))
    support_word=exact.as_word(anchor,PINS)
    bit=(raw>>104)&1
    require(within(raw,old,raw_post) and within(copy,names(reference),reference) and exact.as_word(raw,PINS)==exact.as_word(copy,PINS)==support_word
            and exact.as_word(copy,(HOLDER,))==str(t) and exact.as_word(raw,PORTS)==str(1-t)+str(t)*2
            and int(stored["original_hex"],16)==raw&FULL_INPUT_MASK and stored["raw_104"]==bit and stored["sponsor_compatible"]==(bit!=t),
            "A saved control comparison is not an actual same-pin released equal state")
    controls=[]
    for phase,stage in (("before",pre),("after",pre+(upper,))):
        terms,_,translate=mirrored(stage,reference)
        order=tuple(translate[x] for x in names(reference))
        held=pins(old,exact.as_word(raw,old))+pins(order,exact.as_word(copy,names(reference)))
        expected=(phase=="before" and bit!=t)
        found=[]
        for how,extra in (("with_q_t",pins((q,),str(t))),("with_q_free",())):
            outcome=solve(terms,held+extra,prove=True)
            verified=stored["private_extension"][phase][how]
            exists="state_hex" in outcome
            require(exists==bool(verified)==expected,"The exact complete control match changes after dropping its qualifier")
            if exists:
                ext,ref=(int(verified[k],16) for k in ("current_hex","reference_hex"))
                require(within(ext,names(stage),stage) and exact.as_word(ext,old)==exact.as_word(raw,old) and (ext>>q)&1==t and ref==copy,
                        "A saved extension changes a complete old or reference value")
            found.append({"private_holder_query":how,"exists":exists,"unsat_certificate":outcome.get("unsat")})
        controls.append({"phase":phase,"queries":found})
    return {"licensed_sign":t,"class_raw_104":bit,"raw_complete_state_hex":hex(raw),"all_201_old_and_all_reference_values_pinned":True,
            "full_original_word_hex":hex(raw&FULL_INPUT_MASK),"profiles":controls}


def sector_audit(rows,raw_post,reference,old,q,pre,upper):
    formula,_,rename=mirrored(raw_post,reference)
    output=[]
    for entry,(anchor,t) in zip(rows,OLD_SIGNATURE.items(),strict=True):
        require(int(entry["anchor_hex"],16)==anchor and entry["t"]==t,"The archived sponsor check swaps the comparison bins")
        signed=exact.as_word(anchor,PINS)
        held=pins(PINS,signed)+pins((rename[HOLDER],*PORTS[1:]),str(t)*3)
        ways=[]
        for c,bit in zip(entry["classes"],(1-t,t),strict=True):
            result=solve(formula,held+pins((104,),str(bit)),prove=True)
            possible="state_hex" in result
            require(c["104"]==bit and c["extends_translated_sponsor"]==(bit!=t) and possible==c["possible"]==bool(c["witness"]),
                    "A raw release class is incorrectly marked feasible or sponsor-compatible")
            audited=pinned_profile(c["witness"],raw_post,reference,old,q,pre,upper,anchor,t) if possible else None
            require(audited is None or audited["class_raw_104"]==bit,"A proposed release class witness changed 104")
            ways.append({"raw_104":bit,"exists":possible,"compatible_before":bit!=t,"issued_witness_replayed":audited,"independent_result":result})
        output.append({"anchor_hex":hex(anchor),"reference_sign":t,"classes":ways})
    return output


def solo_flip_at_397(base,births,sectors):
    """Replay both saved 104 classes and read the exact last-holder incidences."""
    lower=tuple(base[i] for i in THREE)
    stage=lower+births[:SOURCE_USE]
    numbered=[(j,k) for j,k in enumerate(births[:SOURCE_USE],1) if HOLDER in k]
    require(not any(HOLDER in k for k in lower) and numbered==[(351,(75,104,157)),(397,(21,30,157))]
            and births[6]==(0,10,21) and births[AGE-1]==(75,156,157),"The raw incidence or a law used in the holder-flip deduction differs")
    mask=(1<<(max(names(stage))+1))-1
    witnesses=[]
    for bin_row in sectors:
        t=bin_row["reference_sign"]
        anchor=int(bin_row["anchor_hex"],16)
        require(exact.as_word(anchor,(0,10))==str(t)*2,"Birth 7 does not have its fixed equal antecedent on both bins")
        for sector in bin_row["classes"]:
            prior=sector["issued_witness_replayed"]
            raw=int(prior["raw_complete_state_hex"],16)
            projected=raw&mask
            flipped=projected^(1<<HOLDER)
            bit=sector["raw_104"]
            require(exact.as_word(projected,(0,10,21,30))==str(t)*2+str(1-t)+str(t)
                    and exact.as_word(projected,PORTS)==str(1-t)+str(t)*2 and (projected>>104)&1==bit
                    and all(admitted(projected,k) for k in stage) and all(admitted(flipped,k) for k in lower),
                    "A saved actual release changes a fixed physical value or an applicable source law")
            violations=[j for j,k in enumerate(births[:SOURCE_USE],1) if not admitted(flipped,k)]
            require(violations==([351] if bit==t else []) and sector["compatible_before"]==(not violations),
                    "A saved release refutes the exact 104 condition for the source solo flip")
            witnesses.append({"reference_sign":t,"raw_104":bit,"same_397_assignment_hex":hex(projected),
                              "only_157_flipped_hex":hex(flipped),"violated_births_after_flip":violations})
    return {"physical_157_incidence_through_397":numbered,"birth_7":births[6],"birth_446":births[AGE-1],"saved_witnesses":witnesses,
            "deduction":"The same pins give 0=10=t. Birth 7 forces 21=1-t. The actual equal-word release has 75=156=t, so birth 446 forces 157=1-t. Birth 397 forces 30=t, and stays mixed after 157 alone changes to t. Birth 351 then holds exactly when 104=1-t."}


def verify_issued_actual(run,base,births,reference,manifest,ours,revision):
    minima=run["minimum_number_of_starting_knots_with_all_grown_laws"]
    require(run["frozen_design"]["commit"]==ours["frozen_design"] and run["source_rank"]==3 and run["pins"]==list(PINS)
            and run["anchors"]==list(OLD_SIGNATURE) and run["source_signs"]==list(OLD_SIGNATURE.values())
            and minima=={"source_at_397_preserved":ours["scoped_minima"]["source_397"],
                         "substituted_eight_to_six_preserved":ours["scoped_minima"]["substituted_binding_446"]},
            "The issued decision swaps pins, signed source, fixed comparison or endpoint minima")
    published_intact=issued(FAMILY/"actual/intact.json",revision,manifest,relative(FAMILY/"actual/intact.json",run["intact"]))
    total={"physical_full_states":0,"literal_joint_full_states":0,"negative_joint_queries":0,"unconditional_full_states":0}
    all_issued_releases=[]
    for label,kept,issued_panel in (("intact",tuple(range(33)),published_intact),("three",THREE,run["three"]),("four",FOUR,run["four"])):
        retained=tuple(base[i] for i in kept)
        source_after=ours[label]["same_source_reading"]["bins"]
        require(tuple(issued_panel["retained_start_indices"])==kept and exact.raw_knots(issued_panel["retained_start_knots"])==retained
                and tuple(issued_panel["omitted_start_indices"])==tuple(i for i in range(33) if i not in kept)
                and issued_panel["source_at_397_preserved"]==([r["physical_157_values"] for r in source_after]==[[1],[0]])
                and issued_panel["substituted_eight_to_six_preserved"]==ours[label]["rank_three_reading_remains_a_knot"],
                "The sealed actual record changes a static lower roster or scientific result")
        path=FAMILY/"actual"/f"{label}_full_states.json.gz"
        saved=issued(path,revision,manifest,relative(path,issued_panel["full_states"]))
        require(saved["shared_original_names"]==list(PINS) and saved["source_reference_sha256"]==exact.stamp(reference),"A stored table uses a different copied source")
        counts,_=verify_tables(saved["literal_two_copy"],retained+births[:-1],retained+births,reference,PINS)
        total["literal_joint_full_states"]+=counts["full_joined_witnesses"]
        total["negative_joint_queries"]+=counts["negative_joined_cells"]
        total["unconditional_full_states"]+=counts["unconditioned_witnesses"]
        for j,method in ((396,"source_before_last_knot"),(397,"same_source_reading"),(445,"opportunity_before_446"),(446,"literal_post_446")):
            stage=retained+births[:j]
            recorded=saved["physical157"][str(j)]
            require(recorded["knots"]==len(stage) and recorded["width"]==max(names(stage))+1
                    and exact.stamp(stage)==recorded["stage_sha256"],"A physical holder table comes from a different chronology")
            own_bins=ours[label][method]["bins"]
            signs=[b["physical_157_values"] for b in own_bins] if j<=397 else [sorted({int(w[0]) for w in b["physical_words"]}) for b in own_bins]
            require(signs==issued_panel["physical_157_by_age_and_bin"][str(j)],"A physical age/save table changes the source’s possible holder signs")
            for b,signs_i,(anchor,t) in zip(recorded["bins"],signs,OLD_SIGNATURE.items(),strict=True):
                require(int(b["anchor"],16)==anchor and b["reference_157"]==t and b["allowed"]==signs_i==sorted(map(int,b["actual_models"])),
                        "Wrong physical-holder sign table in the fixed original bin")
                for sign,state_data in b["actual_models"].items():
                    state=int(state_data["actual_hex"],16)
                    require(within(state,names(stage),stage) and (state>>HOLDER)&1==int(sign)
                            and exact.as_word(state,PINS)==exact.as_word(anchor,PINS) and state&FULL_INPUT_MASK==int(state_data["actual_original_hex"],16)
                            and state_data["violated_omitted_start_indices"]==[i for i,k in enumerate(base) if not admitted(state,k)],
                            "An issued physical full state breaks an actual law, signed bit or omitted starting-knot list")
                    total["physical_full_states"]+=1
        for i,(section,(anchor,t)) in enumerate(zip(issued_panel["signed_use"],OLD_SIGNATURE.items(),strict=True)):
            require(int(section["anchor"],16)==anchor and section["reference_157"]==t and section["bin_index"]==i,"Use projection splits or relabels a bin")
            for phase,own_stage in (("before","opportunity_before_446"),("after","literal_post_446")):
                row=ours[label][own_stage]["bins"][i]
                report=section[phase]
                require((report["physical"],report["reference_and_actual_ports"],report["joint"])
                        ==(row["physical_words"],row["substituted_words"],row["literal_four_bit_words"]),"Independent Kissat tables differ from the sealed phase")
                requested=retained+births[:AGE-(phase=="before")]
                for event in report["equal_opportunities"]:
                    actual,ref=(int(event[key],16) for key in ("actual_state_hex","reference_state_hex"))
                    original=actual&FULL_INPUT_MASK
                    violation=[i for i,k in enumerate(base) if not admitted(actual,k)]
                    require(within(actual,names(requested),requested) and within(ref,names(reference),reference)
                            and exact.as_word(actual,PINS)==exact.as_word(ref,PINS)==exact.as_word(anchor,PINS)
                            and event["equal_word"]==str(t)*3 and exact.as_word(ref,(HOLDER,))+exact.as_word(actual,PORTS[1:])==event["equal_word"]
                            and exact.as_word(actual,PORTS)==event["actual_join_word"] and bool(event["satisfies_final_446"])==admitted(actual,births[-1])
                            and int(event["actual_original_word_hex"],16)==original and int(event["reference_original_word_hex"],16)==ref&FULL_INPUT_MASK
                            and violation==event["violated_omitted_start_indices"] and [list(base[i]) for i in violation]==event["violated_omitted_start_knots"],
                            "An issued actual opportunity changes the substituted sign, final knot survival or removed starting laws")
                    if label=="three" and phase=="after":
                        all_issued_releases.append(event)
                        held=pins(ORIGINALS,exact.as_word(original,ORIGINALS))
                        for j in (396,397):
                            earlier=retained+births[:j]
                            section_on_original=event["physical_157_on_this_complete_original"][str(j)]
                            projected=[bit for bit in (0,1) if "state_hex" in solve(tuple(clauses(earlier)),held+pins((HOLDER,),str(bit)))]
                            require(projected==section_on_original["physical_signs"]==sorted(map(int,section_on_original["full_states"])),
                                    "A released full original does not have the reported source signs")
                            for bit,details in section_on_original["full_states"].items():
                                earlier_state=int(details["actual_hex"],16)
                                require(within(earlier_state,names(earlier),earlier) and earlier_state&FULL_INPUT_MASK==original
                                        and (earlier_state>>HOLDER)&1==int(bit) and details["violated_omitted_start_indices"]==violation,
                                        "A released full original certificate has the wrong earlier law, original values or holder sign")
    return total,all_issued_releases


def run(freeze,revision):
    git("merge-base","--is-ancestor",freeze,revision)
    ours=json.loads((HERE/"actual_replay.json").read_text())
    require(ours["frozen_design"]==freeze,"Independently replay actual cells on this exact design before comparing evidence")
    base,births,reference,manifest,_,_=archive()
    actual=issued(FAMILY/"actual/primary.json",revision,manifest)
    actual_hash=manifest[str((FAMILY/"actual/primary.json").relative_to(ROOT))]
    actual_counts,issued_releases=verify_issued_actual(actual,base,births,reference,manifest,ours,revision)
    old,q,pre,upper,arm_digest=private_prefix(base,births,manifest)
    completed=pre+(upper,)
    actual_post=tuple(base[i] for i in THREE)+births
    tables=issued(FAMILY/"control/tables.json",revision,manifest)
    require(tables["source_arm_sha256"]==arm_digest and tables["kept_starting_indices"]==list(THREE)
            and exact.raw_knots(tables["kept_starting_knots"])==tuple(base[i] for i in THREE) and tables["support"]==list(PINS)
            and tables["intact_reference_laws"]==len(reference) and tables["raw_names"]==len(old) and tables["q"]==q
            and tables["private_before_sha256"]==exact.stamp(pre) and tables["private_after_sha256"]==exact.stamp(completed)
            and tables["joint_ports"]==list(AXES),"The issued private control changes the fixed powers of the raw or copied source")
    before=verify_joint_states(tables["before"],pre,reference,q)
    after=verify_joint_states(tables["after"],completed,reference,q)
    require(sorted({w for row in before for w in row["reference_75_156"]})==list(ALL)
            and sorted({w for row in after for w in row["reference_75_156"]})==list(MIXED),"The fixed private control does not preserve exactly its mixed binding")
    sectors=sector_audit(tables["actual_release_sponsor_sectors"],actual_post,reference,old,q,pre,upper)
    selected=issued(FAMILY/"control/supplied_witnesses.json",revision,manifest)
    require(selected["actual_primary_sha256"]==actual_hash and selected["kept_starting_indices"]==list(THREE)
            and selected["tested"]==len(issued_releases)==len(selected["rows"]),"A supplied primary release state is missing from the private comparison")
    supplied=[]
    for row,original in zip(selected["rows"],issued_releases,strict=True):
        t=original["reference_holder"]
        require(int(row["actual_raw_hex"],16)==int(original["actual_state_hex"],16)
                and int(row["reference_hex"],16)==int(original["reference_state_hex"],16) and row["t"]==t,
                "The private matched-witness checks silently select different release witnesses")
        supplied.append(pinned_profile(row,actual_post,reference,old,q,pre,upper,int(row["anchor_hex"],16),t))
    pre_extensions=sum(profile["profiles"][0]["queries"][1]["exists"] for profile in supplied)
    post_extensions=sum(profile["profiles"][1]["queries"][1]["exists"] for profile in supplied)
    require(pre_extensions==selected["pre_join_extensions"] and post_extensions==selected["post_join_extensions_with_q_free"],
            "Published aggregate complete-state match differs from independent queries")
    plain_actual_receipt=HERE/"actual_replay.json"
    receipt={"scientific_revision":revision,"frozen_design":freeze,"solver":"Kissat 4.0.4 with independent unit propagation on decisive negatives, and Glucose 4 for stored actual model tables",
             "inputs_sha256":manifest,"independent_prior_actual_replay_sha256":sha256(plain_actual_receipt.read_bytes()).hexdigest(),
             "minima":ours["scoped_minima"],"actual_witness_census":actual_counts,"control_before":before,"control_after":after,
             "actual_release_classes_in_each_bin":sectors,"every_actual_assignment_matched_before_private_join":all(not c["exists"] or c["compatible_before"] for row in sectors for c in row["classes"]),
             "exact_pre_join_extension_condition":"104 equals 1 minus the licensed sign. The isolated q copy shares only the four fixed pins and gives q=t. The sponsor admits exactly the class with the opposite 104 value. No actual return survives the final private knot.",
             "supplied_complete_actual_witnesses":supplied,"supplied_extend_before":pre_extensions,"supplied_extend_after_q_free":post_extensions,
             "same_assignment_solo_flip_at_397":solo_flip_at_397(base,births,sectors)}
    atomic_record(HERE/"sealed_replay.json",receipt)
    print(json.dumps({"minima":receipt["minima"],"actual_witness_census":actual_counts,
                      "sponsor_classes":[[c["exists"] for c in b["classes"]] for b in sectors],
                      "supplied_extend_before":pre_extensions,"supplied_extend_after_q_free":post_extensions},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze",required=True)
    parser.add_argument("--seal",required=True)
    args=parser.parse_args()
    run(args.freeze,args.seal)
