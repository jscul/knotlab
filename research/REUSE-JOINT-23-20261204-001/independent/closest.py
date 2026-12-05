"""Exact certificates for the existing near loss, spent pair, and first obstruction."""

import argparse
import json

from archived_source import (ANCHORS, HERE, LOWER_INDEX, ORIGINAL_PINS, PAIR, SOURCE_BIRTH, admitted, clauses, exact,
                             names, pins, read, require, stable_bin)
from issued_growth import FAMILY, obtain
from screen import classify_loss, solve


def double_cut(base,births,age):
    return base[:LOWER_INDEX]+base[LOWER_INDEX+1:]+births[:SOURCE_BIRTH-1]+births[SOURCE_BIRTH:age]


def obstruction(base,births,accepted):
    require(births[33]==(12,17,22),"The saved cutoff is a different actual birth")
    chain=((5,12,24),(6,17,24),(12,17,22))
    require(all(k in double_cut(base,births,34) for k in chain) and chain[0] in base and chain[1] in base,
            "A proposed old-pair exclusion uses a removed or unwritten law")
    by_age={}
    for age in (33,34,len(births)):
        stage=double_cut(base,births,age)
        words=stable_bin(stage,PAIR,detailed=True)
        for row,(_,t) in zip(words,ANCHORS,strict=True):
            expect=["00","01","10","11"]
            if age>=34:
                expect.remove(str(t)*2)
            require(row["words"]==expect,"A signed double-omission pair table differs at its exact boundary or cap")
        by_age[age]=words
    proofs=[]
    for j,(anchor,t) in enumerate(ANCHORS):
        exact_fixed=pins(ORIGINAL_PINS,exact.as_word(anchor,ORIGINAL_PINS))+pins(PAIR,str(t)*2)
        at_33=int(by_age[33][j]["states"][str(t)*2],16)
        require(not admitted(at_33,births[33]),"An old complete witness already satisfies the next actual knot")
        values={x:(anchor>>x)&1 for x in ORIGINAL_PINS}|{5:t,24:t}
        steps=[]
        for k,out in zip(chain[:2],(12,17),strict=True):
            a,b=[x for x in k if x!=out]
            require(values[a]==values[b]==t,"The short forcing law lacks its two identical fixed inputs")
            values[out]=1-values[a]
            steps.append({"law":k,"deduced_distinction":out,"value":values[out]})
        require(all(values[x]==1-t for x in chain[-1]),"The three retained forcing laws permit the old equal pair")
        minimal=solve(tuple(clauses(chain)),exact_fixed,prove=True)
        full=solve(tuple(clauses(double_cut(base,births,34))),exact_fixed,prove=True)
        require("state_hex" not in minimal and "state_hex" not in full,"The checked three-law or complete cutoff formula admits the sector")
        proofs.append({"anchor_hex":hex(anchor),"licensed_source_sign":t,"before_34_double_cut_complete_state":hex(at_33),
                       "short_antecedents":steps,"last_knot_all_its_values":str(1-t)*3,"checked_short_exclusion":minimal["unsat"],
                       "checked_full_cut_exclusion":full["unsat"]})
    return {"actual_birth":34,"selected_raw_offer":accepted[33],"literal_pair_tables_on_double_omission":by_age,
            "both_signed_three_law_proofs":proofs,"permanence":"Each later cut stage retains these three knots and has the same pins on the old raw names."}


def funding_reuse(base,births,accepted):
    selected=accepted[26]
    require(selected[:6]==[selected[0],27,[5,30],33,[5,30,33],"accepted"] and births[26]==(5,30,33),
            "The saved first reuse of the old funding is a different sampled offer")
    cut=base+births[:26]
    sponsor=[(i if i<len(base) else i-len(base)+1,k) for i,k in enumerate(cut) if {5,30}<=set(k)]
    require(sponsor==[(23,(5,24,30))] and 33==max(names(cut))+1,"The raw paying pair was already held by another law or the next name is not fresh")
    examples=[]
    for anchor,t in ANCHORS:
        fixed=pins(ORIGINAL_PINS,exact.as_word(anchor,ORIGINAL_PINS))
        raw=int(solve(tuple(clauses(cut)),fixed)["state_hex"],16)
        after=raw|((1-((raw>>5)&1))<<33)
        require(all(admitted(after,k) for k in cut+births[26:27]) and exact.as_word(after,names(cut))==exact.as_word(raw,names(cut)),
                "A fresh-h extension changes an older value")
        examples.append({"anchor_hex":hex(anchor),"source_t":t,"same_old_state_hex":hex(raw),"fresh_extension_hex":hex(after)})
    return {"actual_birth":27,"raw_offer":selected,"unique_earlier_funder":sponsor[0],
            "universal_extension":"Set fresh 33 opposite to 5. All earlier values stay fixed, and the later knot is mixed regardless of 30.",
            "two_literal_extensions":examples}


def run(revision):
    base,births,raw,_,coverage=obtain(revision)
    accepted=[row for row in raw if row[5]=="accepted"]
    result=read(FAMILY/"result.json",revision)
    nearest=result["reader"]["nearest"]["one_cut_release"]
    require(nearest["use"]==28 and nearest["target"]==28 and nearest["partner"]==8 and nearest["lost_by_bin"]==["10","01"],
            "The archived closest one-cut outcome is not the selected live loss")
    proof=classify_loss(base,births,28,(28,8),"10",prove=True)
    for row in proof["bins"]:
        require(not row["omit_23"]["restored"] and row["omit_lower_13"]["restored"] and row["omit_lower_13"]["equal_source_pair_restores"]
                and not row["omit_lower_13"]["all_restorations_require_equal_source_pair"],"The nearest actual case has different cut or bypass behavior")
    issued={"science_seal":revision,"history_sha256":coverage["history_sha256"],"closest_later_old_choice_loss":proof,
            "real_funding_without_new_old_choice_loss":funding_reuse(base,births,accepted),"first_pair_obstruction_under_both_cuts":obstruction(base,births,accepted)}
    (HERE/"closest_and_obstruction.json").write_text(json.dumps(issued,indent=2)+"\n")
    print("Verified birth 27 exact payment, birth 28 nearest two-bin table, and birth 34 double-cut obstruction through 623.")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--seal",required=True)
    run(cli.parse_args().seal)
