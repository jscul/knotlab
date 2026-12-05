"""Reconstruct the one winning chronological private comparison independently."""

import argparse
import json
import sys

from pysat.solvers import Glucose4

from census import (ANCHORS,DESIGN,FAMILY,HERE,LOWER_INDEX,ORIGINAL_PINS,PAIR,ROOT,SOURCE_HOLDER,WIDTH,WIN_RANK,WORDS,
                    admitted,artifact,classify_loss,clauses,exact,issued,names,offer_menu,original_source,pins,require)

sys.path.insert(0,str(ROOT/"research/REPEAT-FREE-USE-20261204-001/independent"))
from issued_control import core_check,private_prefixes
sys.path.pop(0)
sys.path.insert(0,str(ROOT/"research/FRESH-SPONSOR-446-20261204-001/independent"))
from gate_replay import native_offer,solve,whole_gate
sys.path.pop(0)

sys.path.insert(0,str(ROOT/"research/REUSE-JOINT-23-20261204-001/independent"))
from archived_source import OLD_CANDIDATE,OLD_FAMILY,SOURCE_SEAL,read as read_prior
sys.path.pop(0)


OFFER=(5,22,28)
OFFER_PAIR=(5,22)
TARGET=(28,24)
WORD_LOST=("01","10")
PAID=((5,24,59),(5,58,59),(5,24,58))
PAIRS=((5,24),(5,59),(5,58))
Q=58
H=59


def copy_from_source(base,births):
    older=read_prior(OLD_FAMILY/"result.json",SOURCE_SEAL)["controls"][0]
    folder=ROOT/older["directory"]
    register=read_prior(folder/"cores"/older["source_registry_file"],SOURCE_SEAL,older["source_registry_sha256"])
    option,=[r for r in register["orders"] if r["order"]=="full"]
    path=folder/"cores"/option["file"]
    core=read_prior(path,SOURCE_SEAL,option["sha256"])
    source=base+births[:21]
    private,q,eligible,standalone,_=core_check(core,source,base+births[:-1],SOURCE_HOLDER,ORIGINAL_PINS,ANCHORS)
    require(len(private)==53 and q==Q and eligible and set(names(private))&set(names(base+births))==set(ORIGINAL_PINS)
            and max(names(private))==Q and old_source_match(older,folder),"The supplied private copy differs from the verified source on the earlier actual use")
    return source,private,standalone,option["sha256"]


def old_source_match(older,folder):
    selected=read_prior(folder/"selection.json",SOURCE_SEAL,older["selected_sha256"])
    return selected["matched"] and tuple(tuple(r["law"]) for r in selected["selected"]["paid_chain"])==PAID


def join_reference(stage,source,offset=None):
    offset=offset if offset is not None else max(names(stage))+1
    remap={v:v if v in ORIGINAL_PINS else v+offset for v in names(source)}
    require(set(remap.values()).intersection(names(stage))==set(ORIGINAL_PINS),"A reference label aliases a raw or privately copied distinction")
    return tuple(tuple(remap[x] for x in k) for k in source),remap


def projected(stage,source):
    axes=tuple(dict.fromkeys((*PAIR,*TARGET)))
    mirror,remap=join_reference(stage,source)
    observed=[]
    with Glucose4(bootstrap_with=list(clauses(stage+mirror))) as sat:
        for anchor,t in ANCHORS:
            fixed=pins(ORIGINAL_PINS,exact.as_word(anchor,ORIGINAL_PINS))
            sig=[w for w in WORDS[1] if sat.solve(assumptions=fixed+pins((remap[SOURCE_HOLDER],),w))]
            require(sig==[str(t)],"A counterfactual omits the whole original bin or changes the licensed source sign")
            words=[w for w in WORDS[len(axes)] if sat.solve(assumptions=fixed+pins(axes,w))]
            image=sorted({"".join(w[axes.index(x)] for x in TARGET) for w in words})
            observed.append({"t":t,"reference_signs":sig,"observable":image,"physical_pair_and_observable":words})
    return {"raw_name_order":list(axes),"bins":observed}


def table_sets(before,source):
    return {"pre":projected(before,source),"post":projected(before+(OFFER,),source)}


def gate_context(base,births,private,cut,certificate):
    raw=tuple(k for i,k in enumerate(base) if i!=cut)+births[:-1]
    supplied=raw+private
    paid=[]
    for j,(law,pair) in enumerate(zip((*PAID,OFFER),(*PAIRS,OFFER_PAIR),strict=True)):
        known=supplied+(*PAID,OFFER)[:j]
        funding=native_offer(known,law,pair,j==0)
        result=whole_gate(known+(law,))
        require(result["passes"],"A chronological private sponsor or the reused actual nominee lacks a fully unpinned allowed table")
        paid.append({**funding,"exact_gate":result})
    complete=private_prefixes(raw,private,PAID+(OFFER,))
    require(complete["verified_written_additions"]==57 and tuple(paid[-1]["specified_held_pair"])==OFFER_PAIR
            and paid[-1]["existing_sponsor_knots"]==[(5,12,22)] and certificate["passes"] and certificate["cut"]==cut
            and certificate["last_certified_stage_sha256"]==exact.stamp(supplied+PAID+(OFFER,)),"One credited chronological private context uses a different funding pair or final gate")
    return {"deletion":cut,"checked_initial_supplied_stage":whole_gate(supplied),"all_written_prefixes":complete,"paid_offers":paid}


def entire_states(received,candidate,stage,source,private_standalone):
    lookup={(r["omitted"],r["bin_index"]):r for r in candidate["actual_witnesses"]}
    require(len(lookup)==len(received)==4,"Missing one of the four distinct complete restoration assignments")
    results=[]
    for record in received:
        label,i,t=record["omitted"],record["bin"],record["reference_sign"]
        witness=lookup[label,i]
        a,licensed=ANCHORS[i]
        old=int(record["raw_state_hex"],16)
        ref=int(record["reference_state_hex"],16)
        expected=stage["raw_omit_23" if label=="birth23" else "raw_lower13"]+(OFFER,)
        omitted=(5,24,30) if label=="birth23" else (3,14,22)
        world="private_intact" if label=="birth23" else "private_cut13"
        off=stage[f"{world}_off"]+(OFFER,)
        on=stage[f"{world}_on"]+(OFFER,)
        ref_copy,alias=join_reference(on,source)
        used=int(record["private_substitute_absent"]["complete_joint_state_hex"],16)
        assert_pin=exact.as_word(a,ORIGINAL_PINS)
        require(t==licensed and old==int(witness["actual_state_hex"],16) and ref==int(witness["reference_state_hex"],16)
                and record["all_raw_names_fixed"]==record["all_reference_names_fixed"]==WIDTH and old.bit_length()<=WIDTH and ref.bit_length()<=WIDTH
                and all(admitted(old,k) for k in expected) and not admitted(old,omitted) and all(admitted(ref,k) for k in source)
                and exact.as_word(old,ORIGINAL_PINS)==exact.as_word(ref,ORIGINAL_PINS)==assert_pin and (ref>>SOURCE_HOLDER)&1==t
                and exact.as_word(old,TARGET)==WORD_LOST[i] and exact.as_word(old,PAIR)==record["raw_pair"]==str(t)*2,
                "A supposedly exact control sample does not restore the same complete state of the actual raw cut")
        raw_names=tuple(range(WIDTH))
        incoming=tuple(alias[x] for x in raw_names)
        pinned=pins(raw_names,exact.as_word(old,raw_names))+pins(incoming,exact.as_word(ref,raw_names))
        pre=solve(tuple(clauses(off+ref_copy)),pinned+pins((Q,H),str(t)+str(1-t)))
        post=solve(tuple(clauses(on+ref_copy)),pinned,prove=True)
        overlay=old|(private_standalone[t]&~((1<<WIDTH)-1))|((1-t)<<H)
        require("state_hex" in pre and "state_hex" not in post and record["matches"]
                and record["private_substitute_absent"]["extends"] and not record["private_substitute_present_q_h_free"]["extends"]
                and all(admitted(overlay,k) for k in off) and not admitted(overlay,PAID[-1])
                and all(admitted(used,k) for k in off+ref_copy)
                and exact.as_word(used,raw_names)==exact.as_word(old,raw_names)
                and exact.as_word(used,incoming)==exact.as_word(ref,raw_names) and exact.as_word(used,(Q,H))==str(t)+str(1-t),
                "Keeping all actual and independent reference labels fails the precise private join switch")
        results.append({"omission":label,"bin":i,"complete_actual_and_reference_names_fixed":[WIDTH,WIDTH],"before_state_hex":pre["state_hex"],
                        "after_with_private_names_free":post["unsat"]})
    return results


def run(revision):
    base,births,_,_,_=original_source()
    manifest={}
    read=artifact(revision,manifest)
    result=read(FAMILY/"result.json")
    winner=result["winner"]
    nominated=issued(winner["raw"],read)
    paid=issued(winner["comparison"],read)
    standalone=json.loads((HERE/"census_replay.json").read_text())
    require(standalone["scientific_seal"]==revision and standalone["sole_raw_positive"]["rank"]==winner["rank"]==WIN_RANK
            and exact.raw_knots(nominated["base"])==base and exact.raw_knots(nominated["births"])==births+(OFFER,)
            and tuple(paid["actual_law"])==OFFER and tuple(paid["observable"])==TARGET and tuple(paid["lost_by_bin"])==WORD_LOST
            and paid["qualified"] and paid["qualified_placement"]=="chronological" and paid["placements"]["fixed_endpoint"] is None,
            "The sealed comparator is not the first recorded actual signed nominee")
    old,_=offer_menu(base,births)
    only=old[WIN_RANK-1]
    require(only["aliases"]==nominated["payer_aliases"]==[{"held_pair":[5,22],"third":28,"donors":[{"origin":"start","index":18,"knot":[5,12,22]}]}]
            and paid["selected_paying_pair"]==list(OFFER_PAIR),"The paid control reports the wrong actual donor or omits an initial alias")
    source,copy,signs,copy_digest=copy_from_source(base,births)
    setting=paid["placements"]["chronological"]
    checked,=setting["aliases"]
    require(checked["passes"] and setting["common_semantics"]["passes"] and checked["held_pair"]==list(OFFER_PAIR)
            and checked["third"]==28 and checked["actual_donor_knots"]==[[5,12,22]],"The unique actual alias fails on a chronological branch")
    gates=[gate_context(base,births,copy,cut,checked["gates_by_lower_context"][key]) for cut,key in ((None,"intact"),(LOWER_INDEX,"cut13"))]
    require(all(g["checked_initial_supplied_stage"]["passes"] for g in gates),"An initial private cut is unfaithful")
    raw_lower=base[:LOWER_INDEX]+base[LOWER_INDEX+1:]
    layouts={"raw_intact":base+births,"raw_omit_23":base+births[:-1],"raw_lower13":raw_lower+births}
    for label,lower in (("private_intact",base),("private_cut13",raw_lower)):
        supplied=lower+births[:-1]+copy
        layouts[f"{label}_off"]=supplied+PAID[:-1]
        layouts[f"{label}_on"]=supplied+PAID
    truth={key:table_sets(stage,source) for key,stage in layouts.items()}
    public=setting["common_semantics"]
    require({k:truth[k] for k in truth if k.startswith("private_")}==public["private_tables"]
            and paid["actual_signed_tables"]=={out:truth[local] for out,local in (("intact","raw_intact"),("omit_birth23","raw_omit_23"),("omit_lower13","raw_lower13"))}
            and truth["raw_intact"]==truth["private_intact_on"] and truth["raw_omit_23"]==truth["private_intact_off"],
            "Exact joined pair-and-holder tables disagree with their published physical and private switches")
    for label in ("private_intact","private_cut13"):
        left,right=(truth[f"{label}_{mode}"] for mode in ("off","on"))
        for j,(_,t) in enumerate(ANCHORS):
            lost=WORD_LOST[j]
            require(lost in left["post"]["bins"][j]["observable"] and lost in right["pre"]["bins"][j]["observable"]
                    and lost not in right["post"]["bins"][j]["observable"],"The target word does not move with both the actual-birth and private-join switches")
            for phase in ("pre","post"):
                prior=left[phase]["bins"][j]["physical_pair_and_observable"]
                actual=right[phase]["bins"][j]["physical_pair_and_observable"]
                require(actual==[w for w in prior if w[:2]!=str(t)*2],"The private join changes an unrelated old sector or fails to impose the old equal-pair prohibition")
    proof=classify_loss(base,births+(OFFER,),24,TARGET,WORD_LOST[0],prove=True)
    require(proof["both_necessary_through_old_pair"],"The sole actual nominee uses a bypass outside the old signed pair")
    samples=entire_states(public["full_states"],nominated,layouts,source,signs)
    stage=base+births
    unpinned=whole_gate(stage+(OFFER,))
    require(unpinned["passes"],"The independently reconstructed real winning stage fails its gate")
    seal_info={"science_seal":revision,"design":DESIGN,"checked_science_sha256":manifest,"private_copy_sha256":copy_digest,
               "tested_rank":WIN_RANK,"actual_offer":OFFER,"sole_actual_paying_pair":[OFFER_PAIR,only["aliases"][0]["donors"][0]],
               "new_exact_joint_reading":TARGET,"lost_signed_words":WORD_LOST,"actual_gate":unpinned,"separate_actual_omissions":proof,
               "chronological_paid_winner_gates":gates,"signed_actual_and_private_tables":truth,"complete_raw_and_separate_reference_matches":samples,
               "universal_extension":"With q=t established by the 53-law private copy, h opposite to raw 5 always extends both sponsors without changing a raw or reference label. Its final join rejects precisely raw 5=24=t on these pins.",
               "fixed_context_fallback_tested":False}
    (HERE/"paid_replay.json").write_text(json.dumps(seal_info,indent=2)+"\n")
    print(json.dumps({"winning_rank":WIN_RANK,"private_prefixes":[g["all_written_prefixes"]["verified_written_additions"] for g in gates],
                      "full_signed_state_matches":len(samples),"qualified_placement":"chronological"},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal",required=True)
    run(parser.parse_args().seal)
