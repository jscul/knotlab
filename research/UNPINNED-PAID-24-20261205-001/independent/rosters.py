"""Reconstruct the saved chronology with the same unpinned private identities."""

import argparse
import json
from pathlib import Path
import sys


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PREVIOUS=ROOT/"research/IMMEDIATE-JOINT-23-20261204-001/independent"
sys.path.insert(0,str(PREVIOUS))
from census import (FAMILY as EARLIER_FAMILY,LOWER_INDEX,ORIGINAL_PINS,WIN_RANK,artifact,exact,issued,names,original_source,require)
from paid_replay import (H,OFFER,OFFER_PAIR,PAID,Q,copy_from_source,gate_context,join_reference,whole_gate)
sys.path.pop(0)


SCIENTIFIC_INPUT="1844850f5bc5d19baea3e481e50096bd73b65d08"
PRIOR_REFEREE_SEAL="b0a5a7d19bdc47bd41254891ebb9314b117a3270"
AXES=(3,22,28,24)
BASE_REAL_23=(5,24,30)
BASE_LOWER_13=(3,14,22)


def reconstruction(recheck_gates=True):
    """Use only published gates and the selected construction, never another offer."""
    base,births,_,_,origin=original_source()
    sealed={}
    load=artifact(SCIENTIFIC_INPUT,sealed)
    referee=artifact(PRIOR_REFEREE_SEAL,sealed)(PREVIOUS/"paid_replay.json")
    results=load(EARLIER_FAMILY/"result.json")
    chosen=results["winner"]
    selected=issued(chosen["raw"],load)
    comparison=issued(chosen["comparison"],load)
    require(births[-1]==BASE_REAL_23 and base[LOWER_INDEX]==BASE_LOWER_13 and exact.raw_knots(selected["base"])==base
            and exact.raw_knots(selected["births"])==births+(OFFER,) and selected["arm_rank"]==WIN_RANK==referee["tested_rank"]==chosen["rank"]
            and comparison["qualified"] and comparison["qualified_placement"]=="chronological"
            and tuple(comparison["actual_law"])==OFFER and tuple(comparison["selected_paying_pair"])==OFFER_PAIR
            and comparison["placements"]["fixed_endpoint"] is None and referee["science_seal"]==SCIENTIFIC_INPUT,
            "The frozen data uses a different offer, control, native funding pair, or actual source")
    reference,copy,_signed_old_states,source_digest=copy_from_source(base,births)
    require(len(copy)==len(reference)==53 and source_digest==referee["private_copy_sha256"]
            and set(names(copy))&set(names(base+births))==set(ORIGINAL_PINS) and not set(copy)&set(base+births),
            "The unchanged private core secretly intersects another raw identity or uses a changed source")
    lower=base[:LOWER_INDEX]+base[LOWER_INDEX+1:]
    actual={"actual_intact":base+births,"actual_omit_birth23":base+births[:-1],"actual_omit_lower13":lower+births}
    transplanted={}
    for kind,retained in (("intact",base),("lower13",lower)):
        supplied=retained+births[:-1]+copy
        transplanted[f"private_{kind}_off"]=supplied+PAID[:-1]
        transplanted[f"private_{kind}_on"]=supplied+PAID
    stages={**actual,**transplanted}
    require(all(set(AXES)<=set(names(stage)) and OFFER not in stage for stage in stages.values())
            and all(BASE_REAL_23 not in k for k in transplanted.values()) and BASE_REAL_23 in actual["actual_omit_lower13"]
            and all(set(join_reference(stage,reference)[1].values())&set(names(stage))==set(ORIGINAL_PINS) for stage in stages.values()),
            "A paid comparison has lost a needed axis or added physical birth 23 or shared a nonselected reference name")
    native=actual["actual_intact"]
    actual_donors=[(i,k) for i,k in enumerate(native) if set(OFFER_PAIR)<=set(k)]
    require(actual_donors==[(18,(5,12,22))],"The independent reconstruction has a different unique actual paying knot")
    saved_paid,=comparison["placements"]["chronological"]["aliases"]
    inherited={}
    for cut,context in ((None,"intact"),(LOWER_INDEX,"cut13")):
        signed=saved_paid["gates_by_lower_context"][context]
        related="intact" if cut is None else "lower13"
        stage=stages["private_"+related+"_on"]+(OFFER,)
        require(signed["last_certified_stage_sha256"]==exact.stamp(stage) and signed["passes"],
                "The saved chronological private on-stage does not exactly match its unpinned gate")
        recovered=gate_context(base,births,copy,cut,signed) if recheck_gates else None
        if recovered:
            ref_row,=[x for x in referee["chronological_paid_winner_gates"] if x["deletion"]==cut]
            require(json.loads(json.dumps(recovered))==ref_row,"The rechecked unpinned private funding and full chronology differ from prior independent evidence")
        inherited[related]={"full_written_roster_sha256":exact.stamp(stage),"source_static_cut":cut,
                             "previous_whole_and_prefix_gate_verified":True,"private_chronological_checks":recovered}
    previously=whole_gate(native+(OFFER,)) if recheck_gates else referee["actual_gate"]
    require(previously==referee["actual_gate"] and previously["passes"],"The original lawful actual offer fails the archived unpinned gate")
    evidence={"sealed_physical_and_private_inputs":sealed,"archived_seed_evidence":origin,"raw_source_digest":exact.stamp(reference),
              "attached_private_core_sha256":source_digest,"scope_axes":AXES,"shared_identities":ORIGINAL_PINS,"actual_old_holder":30,
              "private_source_holder":Q,"private_helper":H,"actual_paid_pair":OFFER_PAIR,"actual_paying_knot":actual_donors[0],
              "actual_with_24_whole_stage_gate":previously,"archived_private_both_contexts":inherited,
              "counts_without_24":{key:len(stage) for key,stage in stages.items()}}
    return stages,reference,evidence


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-recheck",action="store_true")
    payload=reconstruction(not parser.parse_args().no_recheck)[2]
    print(json.dumps(payload,indent=2))
