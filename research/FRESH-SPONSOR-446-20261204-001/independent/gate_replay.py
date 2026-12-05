"""Independent sequential admissibility gate for the single fixed sponsor sequence."""

import argparse
from itertools import combinations
import json
from math import comb
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Glucose4


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
THREE_REVIEW=ROOT/"research/THREE-AT-446-20261204-001/independent"
sys.path.insert(0,str(THREE_REVIEW))
from private_replay import MATCH, MATCH_SEAL, MATCH_SHA
from static_three import (AGE, ALL, HOLDER, PINS, PORTS, SOURCE_USE, THREE, admitted, archive, atomic_record, clauses,
                          exact, git, git_bytes, issued, names, pins, require, satisfying_state, solve)
sys.path.pop(0)


PREVIOUS_CLOSE="d36eb884ee1b14f826745f25cdcf5c6a4eb58e5a"
FAMILY=ROOT/"artifacts/FRESH-SPONSOR-446-20261204-001/FRESH-SPONSOR-446-20261204-001-E001_fresh_sponsor"
OFFERS=(((75,104,228),(75,104)),((75,227,228),(75,228)),((75,156,227),(75,227)))


def frozen_assembly(base,births,manifest):
    picked=issued(MATCH/"selection.json",MATCH_SEAL,manifest,MATCH_SHA)["selected"]
    core=issued(MATCH/"cores"/picked["core_file"],MATCH_SEAL,manifest,picked["core_sha256"])
    arm=issued(MATCH/picked["arm_file"],MATCH_SEAL,manifest,picked["arm_sha256"])
    old=base+births[:-1]
    source=base+births[:SOURCE_USE]
    private=exact.raw_knots(core["private_laws"])
    relabel={int(v):new for v,new in core["fresh_name_map"].items()}
    require(picked["context"]=="full raw 445" and picked["order"]=="ascending" and picked["sponsor_kind"]=="translated 351"
            and core["source_digest"]==exact.stamp(source) and core["raw_pre_use_digest"]==exact.stamp(old)
            and core["source_age"]==397 and arm["q"]==core["q"]==relabel[HOLDER]==227 and len(private)==30
            and set(names(private))&set(names(old))==set(core["support"])==set(PINS) and not set(private)&set(old)
            and private==tuple(tuple(sorted(relabel.get(x,x) for x in source[i])) for i in core["source_indices"])
            and max(names(old+private))+1==OFFERS[0][0][-1] and arm["upper"]==list(OFFERS[-1][0])
            and arm["pre_sha256"]==exact.stamp(old+private+((75,104,227),)) and births[207]==(75,80,104),
            "The inherited private assembly changed its source, label identities, or accepted sponsor")
    return private


def whole_gate(stage):
    """Glucose model bitsets, completed by the exact solver on all uncovered words."""
    roster=set(stage)
    known=names(stage)
    require(len(roster)==len(stage),"A repeated law does not constitute a new offer")
    positions={x:0 for x in known}
    samples=0
    all_lanes=0
    rng=Random(7835021)
    formula=tuple(clauses(stage))
    decisions=0
    inspected=0
    with Glucose4(bootstrap_with=formula) as solver:
        def retain(state):
            nonlocal samples,all_lanes
            require(all(admitted(state,law) for law in stage),"An independent model column violates a retained law")
            lane=1<<samples
            all_lanes|=lane
            for x in known:
                if state>>x&1:
                    positions[x]|=lane
            samples+=1

        for _ in range(132):
            solver.set_phases([x+1 if rng.getrandbits(1) else -x-1 for x in known])
            if not solver.solve():
                return {"passes":False,"reason":"no_allowed_state"}
            retain(satisfying_state(solver))
        for triple in combinations(known,3):
            inspected+=1
            a,b,c=triple
            rel_b,rel_c=positions[a]^positions[b],positions[a]^positions[c]
            for word,x,y in (("000",all_lanes^rel_b,all_lanes^rel_c),("001",all_lanes^rel_b,rel_c),
                             ("010",rel_b,all_lanes^rel_c),("011",rel_b,rel_c)):
                if x&y or word=="000" and triple in roster:
                    continue
                held=pins(triple,word)
                decisions+=1
                if not solver.solve(assumptions=held):
                    return {"passes":False,"triple":triple,"missing_word":word,"laid":triple in roster,
                            "inspected_through_first_failure":inspected,"uncovered_word_queries":decisions,"retained_models":samples}
                state=satisfying_state(solver)
                require(exact.as_word(state,triple)==word,"A solver returned a model for a different uncovered word")
                retain(state)
                # This triple's remaining words can still be checked with the
                # older bitsets above; extra SAT calls cannot create a false pass.
    require(inspected==comb(len(known),3),"The independent ordered triple census was incomplete")
    return {"passes":True,"all_triple_projections":inspected,"uncovered_word_queries":decisions,"retained_models":samples}


def restricted_gate(stage,certified_superset,removed):
    require(set(stage)==set(certified_superset)-set(removed.values()) and names(stage)==names(certified_superset),
            "The inherited gate lemma needs only law subtraction on the same names")
    formula=tuple(clauses(stage))
    allowed=0
    for i,law in removed.items():
        explicit=solve(formula,pins(law,"000"),prove=True)
        if "state_hex" not in explicit:
            return {"passes":False,"triple":law,"missing_word":"000","laid":False,"first_failed_omitted_index":i,
                    "used_prior_positives":allowed,"independent_unsat_certificate":explicit["unsat"]}
        allowed+=1
    return {"passes":True,"removed_originals_checked":allowed,"all_triple_projections":comb(len(names(stage)),3),
            "exact_positive_basis":"Every other required word survives from the certified full roster. The removed equal words were checked directly, up to global complement."}


def fresh_gate(stage,knot,pair):
    """Characterize a single genuinely fresh extension of a faithful roster."""
    h,=set(knot)-set(pair)
    source=set(stage)
    common=[]
    for a,b in combinations([v for v in names(stage) if v not in pair],2):
        if all(tuple(sorted((a,b,x))) in source for x in pair):
            common.append((a,b,h))
    if common:
        return {"passes":False,"triple":common[0],"missing_word":"001","laid":False,"method":"fresh_extension_double_incidence"}
    return {"passes":True,"method":"fresh_extension_double_incidence","old_pair_candidates_examined":comb(len(names(stage))-2,2),
            "all_triple_projections":comb(len(names(stage))+1,3),"reason":"Every old realization extends. For any required word with h, a donor can take the opposite sign unless both are fixed to agree with h by two written laws on the same other pair."}


def explanatory_unit_trace(stage,triple,word):
    values=dict(zip(triple,map(int,word),strict=True))
    antecedents={}
    changed=True
    while changed:
        changed=False
        for law in stage:
            fixed=[x for x in law if x in values]
            if len(fixed)==3 and len({values[x] for x in fixed})==1:
                used=set(fixed)
                for x,(p,_) in reversed(list(antecedents.items())):
                    if x in used:
                        used.update(p)
                return {"hypothetical_pins":dict(zip(triple,map(int,word),strict=True)),
                        "inferences":[{"law":k,"name":x,"value":values[x]} for x,(p,k) in antecedents.items() if x in used],
                        "contradicted_knot":law,"all_its_values":exact.as_word(sum(v<<x for x,v in values.items()),law)}
            if len(fixed)==2 and values[fixed[0]]==values[fixed[1]]:
                fresh,=set(law)-set(fixed)
                values[fresh]=1-values[fixed[0]]
                antecedents[fresh]=(tuple(fixed),law)
                changed=True
    return None


def satisfy_table(stage,failure):
    triple=tuple(failure["triple"])
    word=failure["missing_word"]
    require((triple in stage)==failure["laid"] and (word not in ("000","111") or triple not in stage),
            "A reported gate counterexample is in fact excluded by the expected laid table")
    formula=tuple(clauses(stage))
    results={w:solve(formula,pins(triple,w),prove=True) for w in ALL}
    require("state_hex" not in results[word],"The promised absent word has a concrete allowed assignment")
    note=explanatory_unit_trace(stage,triple,word)
    return {"triple":triple,"laid":triple in stage,"complete_allowed_word_table":[w for w,r in results.items() if "state_hex" in r],
            "missing_word":word,"full_models_or_unsat_proofs":results,"human_checkable_nae_steps":note}


def native_offer(stage,law,pair,expected_new):
    known=set(names(stage))
    previous=[k for k in stage if set(pair)<=set(k)]
    introduced=sorted(set(law)-known)
    require(law not in stage and tuple(sorted(law))==law and set(pair)<set(law) and previous
            and introduced==([max(known)+1] if expected_new else []),"The fixed offer is repeated, unfunded or introduces an illicit fresh name")
    return {"proposal":law,"specified_held_pair":pair,"introduces":introduced,"existing_sponsor_knots":previous}


def run(freeze):
    git_bytes(HERE.parent/"preregistration.md",freeze)
    git("merge-base","--is-ancestor",PREVIOUS_CLOSE,freeze)
    base,births,_,manifest,_,_=archive()
    raw=base+births[:-1]
    lower=tuple(base[i] for i in THREE)
    removed={i:k for i,k in enumerate(base) if i not in THREE}
    stage=lower+births[:-1]
    results=[]
    ancestor=None

    def recorded(kind,current,status,funded=None):
        result={"stage":kind,"laws":len(current),"names":len(names(current)),"roster_sha256":exact.stamp(current),"gate":status}
        if funded is not None:
            result["native_offer"]=funded
        if not status["passes"] and "triple" in status:
            result["independent_failure_certificate"]=satisfy_table(current,status)
        results.append(result)
        return status["passes"]

    archived=whole_gate(raw)
    require(archived["passes"],"The intact historical comparison before dedication does not pass the gate")
    if recorded("reduced_actual_445",stage,restricted_gate(stage,raw,removed)):
        core=frozen_assembly(base,births,manifest)
        full=raw+core
        ancestor=whole_gate(full)
        require(ancestor["passes"],"Arbitrary mutation of the archived intact private core or inherited gate regression")
        stage+=core
        if recorded("reduced_raw_445_plus_archived_core",stage,restricted_gate(stage,full,removed)):
            for index,(law,pair) in enumerate(OFFERS):
                funded=native_offer(stage,law,pair,index==0)
                gate=whole_gate(stage+(law,))
                if index==0:
                    independent_criterion=fresh_gate(stage,law,pair)
                    require(gate["passes"]==independent_criterion["passes"],"The exact fresh-name gate and its incidence criterion disagree")
                    gate["fresh_extension_incidence_cross_check"]=independent_criterion
                if not recorded(("fresh_sponsor_first","fresh_sponsor_second","private_final_join")[index],stage+(law,),gate,funded):
                    break
                stage+=(law,)
    final=results[-1]
    require(not final["gate"]["passes"] or len(results)==5,"Stopped before all qualified stages were checked")
    verdict="all_qualification_gates_pass" if final["gate"]["passes"] else "stopped_at_first_failure"
    inherited=not final["gate"]["passes"] and len(results)<=2
    same_failure_rechecks=[]
    if inherited:
        if len(results)==1:
            stage+=frozen_assembly(base,births,manifest)
        cause=final["gate"]
        funded=native_offer(stage,*OFFERS[0],True)
        for label,trial in (("supplied_reduced_raw_plus_core",stage),("supplied_with_fixed_first_offer",stage+(OFFERS[0][0],))):
            failure=satisfy_table(trial,cause)
            same_failure_rechecks.append({"stage":label,"only_registered_cause_rechecked":True,"roster_sha256":exact.stamp(trial),
                                          "complete_same_triple_certificate":failure})
        same_failure_rechecks[-1]["native_offer"]=funded
    receipt={"frozen_design":freeze,"previous_calibration_scope_seal":PREVIOUS_CLOSE,"prior_artifact_hashes":manifest,"used_growth_births_at_control":AGE-1,
             "actual_base_indices":THREE,"source_pins":PINS,"earliest_hypothetical_failing_stage":None if final["gate"]["passes"] else final["stage"],
             "defect_inherited_before_new_offers":inherited,"intact_445_positive_gate":archived,"registered_same_triple_inheritance_rechecks":same_failure_rechecks,
             "intact_with_archived_core_positive_gate":ancestor,
             "registered_stage_order_checked":results,"status":verdict,"comparison_eligible":verdict=="all_qualification_gates_pass"}
    atomic_record(HERE/"gate_replay.json",receipt)
    print(json.dumps({"status":verdict,"initial_archived_gate":archived,"stages":[(r["stage"],r["gate"]["passes"]) for r in results],
                      "failure":final.get("independent_failure_certificate")},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze",required=True)
    run(parser.parse_args().freeze)
