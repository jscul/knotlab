"""Verify the issued five-place endpoint arms, source controls and full physical states."""

import argparse
import gzip
from hashlib import sha256
import json

from pysat.solvers import Glucose4

from end_to_end import (AGE,ALL_WORDS,ANCHOR,AXES,FULL_INPUT_MASK,HERE,INPUTS,OLD_SIGNATURE,PRECURSOR_PRIMARY_SHA,
                        PRECURSOR_SEAL,PRECURSOR_STATES_SHA,REMOVE,ROOT,admitted,atomic_record,clauses,exact,frozen_prefix,git,git_bytes,names,pins,require)


FAMILY=ROOT/"artifacts/END-TO-END-156-20261204-001/END-TO-END-156-20261204-001-E001_omit_first_birth"


def confirm_state(encoded,stage,original,columns,word):
    state=int(encoded,16)
    require(0<=state<1<<(max(names(stage))+1) and state&FULL_INPUT_MASK==original and exact.as_word(state,columns)==word
            and all(admitted(state,k) for k in stage),"An issued full-state certificate changes a literal original, port or law")
    return state


def check_cells(stage,issued,label,ours):
    require(issued["ordered_stage_sha256"]==exact.stamp(stage) and issued["knots"]==len(stage) and issued["width"]==len(names(stage))
            and issued["axis_order"]==list(AXES),"An issued arm changes the literal ordered roster or port identities")
    models=0
    blocked=0
    for row,expect in zip(issued["rows"],ours,strict=True):
        original=expect["original"]
        projected=expect["allowed_ports_by_arm"][label]
        allowed=list(projected)
        require(row["original"]==original and row["allowed"]==allowed and row["mask_lsb_is_00000"]==sum(1<<int(w,2) for w in projected)
                and row["marginals_in_axis_order"]==[sorted({int(w[i]) for w in projected}) for i in range(len(AXES))]
                and list(row["full_state_or_null_by_tuple"])==list(ALL_WORDS),"A full-issued truth table or marginal does not match independent solves")
        for word,model in row["full_state_or_null_by_tuple"].items():
            require((model is not None)==(word in projected),"An issued five-place cell differs from our two exact encodings")
            if model is not None:
                confirm_state(model,stage,original,AXES,word)
                models+=1
            else:
                blocked+=1
    return models,blocked


def check_outcome(primary,intact,omitted,ours,raw):
    src=primary["source"]
    require(src["sealed_commit"]==PRECURSOR_SEAL and src["source"]["sha256"]==PRECURSOR_PRIMARY_SHA and src["accepted_births"]==AGE
            and src["last_raw_draw"]==1621 and src["stage_sha256"]==raw["complete_ordered_roster_sha256"]
            and src["registered_endpoint_gate"]["endpoint"]["passes"] and primary["retained_accepted_births"]==AGE-1
            and primary["changed_laws"]==[{"birth":ANCHOR,"knot":list(REMOVE)}]
            and primary["shared_input_coordinates"]==list(INPUTS) and primary["physical_only"],"The issued endpoint recites a different raw stream or omission")
    require(primary["stage_omitted_sha256"]==exact.stamp(omitted) and primary["axis_order"]==list(AXES)
            and primary["returned_physical_156_values"]==sum(r["same_lost_156_sign_returns"] for r in ours),"A primary summary disagrees with the independent exact word tables")
    controls=primary["source_445_446_control"]
    require(controls["source"]["sha256"]==PRECURSOR_STATES_SHA, "The stated pre-use both-sign control refers elsewhere")
    validated_new=0
    certified_early=0
    for item,report in zip(primary["outcomes"],ours,strict=True):
        original=report["original"]
        sign=OLD_SIGNATURE[original]
        arm_before,arm_after=report["allowed_ports_by_arm"].values()
        added=sorted(set(arm_after)-set(arm_before))
        returned=list(report["all_boundary_words_with_returned_156_and_full_witnesses"])
        require(item["original"]==original and item["lost_physical_156"]==sign and item["intact_allowed"]==list(arm_before)
                and item["omitted_allowed"]==list(arm_after) and item["new_tuples"]==added and item["all_tuples_with_restored_156"]==returned
                and item["restored"]==bool(returned),"The sealed comparison reports a differing original, marginal or physical route")
        for word,encoded in item["new_witnesses_violating_only_198"].items():
            state=confirm_state(encoded,omitted,original,AXES,word)
            require(word in added and not admitted(state,REMOVE),"An added tuple's full witness does not violate only knot 198")
            validated_new+=1
        for age,stage,expected in ((AGE-1,intact[:-1],{'0','1'}),(AGE,intact,{str(1-sign)})):
            closed=controls["physical_156_models_by_sign"][f"0x{original:07x}"][str(age)]
            require(set(closed)==expected,"An earlier control does not document exactly the required old 156 signs")
            for v,encoded in closed.items():
                confirm_state(encoded,stage,original,(156,),v)
                certified_early+=1
    return {"complete_new_five_place_witnesses_with_literal_198_violation":validated_new,"complete_precursor_control_states":certified_early}


def check_mechanism(report,rules,base,births,rows):
    intact=base+births
    omit=base+births[:ANCHOR-1]+births[ANCHOR:]
    axes=tuple(report["port_order"])
    require(all(tuple(k)==births[int(i)-1] for i,k in report["cited_births"].items())
            and report["intact_laws"]==len(intact) and report["remaining_laws"]==len(omit)
            and rules["axis_order"]==list(AXES),"The five-place rule or paired-law witness refers to another roster")
    output=[]
    with (Glucose4(bootstrap_with=list(clauses(intact))) as complete,
          Glucose4(bootstrap_with=list(clauses(omit))) as altered):
        for idea,own in zip(report["rows"],rows,strict=True):
            raw,t=own["original"],own["previously_lost_156"]
            s=1-t
            require(int(idea["original"],16)==raw and idea["regained_156"]==t,"The paired-state witness uses a different intact and return case")
            local=rules["rows"][idea["original"]]
            require(local["intact_446"]==list(own["allowed_ports_by_arm"]["actual_446"])
                    and local["omitted_198"]==list(own["allowed_ports_by_arm"]["omit_only_198"]),"The stated local rules and independently solved rows disagree")
            pair=idea["closest_complete_pair"]
            older_word,new_word=pair["port_words_intact_recovered"]
            before=confirm_state(pair["intact_446_hex"],intact,raw,axes,older_word)
            after=confirm_state(pair["without_only_198_hex"],omit,raw,axes,new_word)
            moved=[v for v in names(intact) if (before^after)>>v&1]
            require(moved==pair["exact_changed_names"]==[30,55,156,157] and (after>>156)&1==t and (before^after)>>172&1==0
                    and exact.as_word(after,REMOVE)==str(s)*3,"The claimed four-change pair does not retain 172 and only violate the omitted knot")
            fixed=pins(INPUTS,exact.as_word(raw,INPUTS))
            before_pins={30:s,55:t,156:s,157:t}
            after_pins={30:t,55:s,156:t,157:s}
            conditions=[(complete,(),before_pins),(altered,pins((156,),str(t)),after_pins)]
            for solver,extra,expect in conditions:
                for x,y in expect.items():
                    require(solver.solve(assumptions=fixed+extra+pins((x,),str(y)))
                            and not solver.solve(assumptions=fixed+extra+pins((x,),str(1-y))),
                            "The claimed lower-bound coordinate is not forced on every completion of its arm")
            for solver in (complete,altered):
                for x,y in ((58,s),(75,t)):
                    require(solver.solve(assumptions=fixed+pins((x,),str(y))) and
                            not solver.solve(assumptions=fixed+pins((x,),str(1-y))),"A claimed shared source coordinate is not fixed in both arms")
            output.append({"original_hex":hex(raw),"checked_pair_exactly_changes_names":moved,"proved_minimum_full_states":len(moved),
                           "unchanged_172_value":(before>>172)&1,"forced_bits_intact":before_pins,"forced_bits_after_return":after_pins})
    return output


def check_direct_refutations(summary,issued,primary_sha,arms):
    require(summary["primary"]["sha256"]==issued["primary"]["sha256"]==primary_sha,"The negative proof sheet refers to a different positive/negative panel")
    counted={}
    for label,(stage,table) in arms.items():
        proof=issued["arms"][label]["receipt"]
        expected=[(row["original"],w) for row in table["rows"] for w in ALL_WORDS if row["full_state_or_null_by_tuple"][w] is None]
        require(proof["stage_sha256"]==exact.stamp(stage) and proof["axes"]==list(AXES)
                and [(cell["original"],cell["word"]) for cell in proof["cells"]]==expected
                and proof["pinned_cells_sha256"]==exact.stamp([AXES,expected])
                and summary["negative_cells"][label]==len(expected),"A negative proof sheet changed a prohibited original/word or the ordered roster")
        formula=list(clauses(stage))
        for cell,(raw,word) in zip(proof["cells"],expected,strict=True):
            units=pins(INPUTS,exact.as_word(raw,INPUTS))+pins(AXES,word)
            evidence=cell["proof"]
            require(cell["unit_literals"]==list(units) and cell["formula_sha256"]==exact.stamp(formula+[(x,) for x in units])
                    and cell["status"]=="proved" and evidence["additions"]==[[]]
                    and evidence["additions_sha256"]==exact.stamp(evidence["additions"]),"An issued unit refutation has different assumptions or proof contents")
            values={abs(lit)-1:int(lit>0) for lit in units}
            conflict=False
            while not conflict:
                changed=False
                for triple in stage:
                    assigned=[values[v] for v in triple if v in values]
                    if len(assigned)==3 and len(set(assigned))==1:
                        conflict=True
                        break
                    if len(assigned)==2 and assigned[0]==assigned[1]:
                        values[next(v for v in triple if v not in values)]=1-assigned[0]
                        changed=True
                require(conflict or changed,"An issued empty clause is not an independent unit refutation on these exact NAE laws")
        counted[label]=len(expected)
    return counted


def run(seal):
    own=json.loads((HERE/"end_to_end_receipt.json").read_text())
    git("merge-base","--is-ancestor",own["design_seal"],seal)
    identified={}

    def read(path,ref=None):
        asset=FAMILY/path
        raw=git_bytes(asset,seal,None if ref is None else ref["sha256"])
        identified[path]=sha256(raw).hexdigest()
        return json.loads(gzip.decompress(raw) if asset.suffix==".gz" else raw)

    _,base,births=frozen_prefix()
    intact=base+births
    omitted=base+births[:ANCHOR-1]+births[ANCHOR:]
    primary=read("replay/primary.json")
    require(primary["design"]["commit"]==own["design_seal"],"The scientific receipt uses a differing frozen declaration")
    rowset=own["result"]["two_signed_original_rows"]
    intact_table=read("replay/intact_446.json",primary["intact"])
    omitted_table=read("replay/omitted_198.json",primary["omitted"])
    arms={"actual_446":check_cells(intact,intact_table,"actual_446",rowset),"omit_only_198":check_cells(omitted,omitted_table,"omit_only_198",rowset)}
    pilot=read("replay/pilot.json",primary["pilot"])
    require(pilot["source_only"] and pilot["source"]==primary["source"] and pilot["whole_words"]==len(rowset)
            and pilot["physical_intact"]==primary["intact"],"The pilot ran beyond the permitted actual control")
    mechanism=check_mechanism(read("mechanism/explanation.json"),read("reading_rules.json"),base,births,rowset)
    proof_sheet=read("replay/proof_receipt.json")
    direct=check_direct_refutations(proof_sheet,read("replay/negative_proofs.json.gz",proof_sheet["proofs"]),identified["replay/primary.json"],
                                    {"intact":(intact,intact_table),"omitted":(omitted,omitted_table)})
    report={"scientific_seal":seal,"matched_actual_and_omission_cells":sum(m+n for m,n in arms.values()),
            "full_allowed_state_positives":sum(m for m,_ in arms.values()),"independently_checked_excluded_cells":sum(n for _,n in arms.values()),
            "endpoint_and_source_controls":check_outcome(primary,intact,omitted,rowset,own["first_complete_raw_archive_replayed_to_446"]),
            "literal_minimum_change_and_reading_rules":mechanism,
            "independent_unit_refutations_of_issued_negative_cells":direct,
            "inputs_sha256":identified}
    atomic_record(HERE/"issued_receipt.json",report)
    print(json.dumps(report,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal",required=True)
    run(parser.parse_args().seal)
