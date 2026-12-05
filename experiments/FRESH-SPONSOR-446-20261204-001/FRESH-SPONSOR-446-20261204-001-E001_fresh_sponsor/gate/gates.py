"""Unpinned registered gate and literal held-pair funding for the three frozen offers."""
from itertools import combinations
from math import comb
import argparse
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Minisat22


HERE=Path(__file__).resolve().parent
FAMILY=HERE.parent
ROOT=FAMILY.parents[2]
OUT=ROOT/"artifacts"/FAMILY.parent.name/FAMILY.name/"gate"
THREE_ID="THREE-AT-446-20261204-001"
THREE_FAMILY=Path(THREE_ID)/(THREE_ID+"-E001_three_starting_knots")
sys.path.insert(0,str(ROOT/"experiments"/THREE_FAMILY/"actual"))
import three_start as previous
SRC=previous.SRC
SAT=previous.S
ARCH=previous.PREV_ART
OLDER=next((ROOT/"experiments"/"LOWER-AND-REPEAT-20261204-001").glob("*/lower"))
sys.path.insert(0,str(OLDER))
import comparator as native

FROZEN="96eb9738214d2c00da15c1f1084de720715fc9bd"
REDUCED=(1,4,7)
PINS=(0,9,10,11)
OFFERS=((75,104,228),(75,227,228),(75,156,227))
PAIRS=((75,104),(75,228),(75,227))
THIRDS=(228,227,156)
LABELS=("first_sponsor","second_sponsor","final_join")


def names(stage):
    return set().union(*stage)


def inputs():
    core_path=ARCH/"control/rank-003/cores/core-397-ascending.json"
    arm_path=ARCH/"control/rank-003/arms/001.json"
    selected_path=ARCH/"control/rank-003/selection.json"
    SRC.seal(previous.EXPLANATION_SEAL,(core_path,arm_path,selected_path))
    base,births,authority=previous.sources()
    core=SRC.read(core_path)
    arm=SRC.read(arm_path)
    old=SRC.read(selected_path)["selected"]
    assert old["order"]==core["order"]=="ascending" and old["core_sha256"]==SRC.ref(core_path)["sha256"]==arm["core_sha256"]
    assert old["arm_sha256"]==SRC.ref(arm_path)["sha256"]
    raw=births[:445]
    retained=tuple(base[i] for i in REDUCED)
    copied=tuple(map(tuple,core["private_laws"]))
    prior_sponsor=tuple(map(tuple,arm["sponsor_laws"]))
    prior_join=tuple(arm["upper"])
    assert retained==((0,9,23),(1,9,19),(1,11,20))
    assert len(raw)==445 and births[445]==(75,156,157) and len(copied)==30 and core["q"]==arm["q"]==227
    assert names(retained+raw)==set(range(201))
    assert names(copied)&names(retained+raw)==set(PINS)
    assert names(copied)-set(PINS)==set(range(201,228))
    assert prior_sponsor==((75,104,227),) and prior_join==OFFERS[-1]
    return base,raw,retained,copied,prior_sponsor+(prior_join,),arm,{
        "raw_source":authority["selection"],"source_actual_end_446_sha256":authority["complete_446_sha256"],
        "selected_core":SRC.ref(core_path),"published_old_arm":SRC.ref(arm_path),"private_selection":SRC.ref(selected_path),
        "raw_retained_start_indices":REDUCED,"supplied_private_order":"ascending","q":227,"h":228,"shared_pins":PINS}


def lock():
    prereg=ROOT/"research"/FAMILY.parent.name/"preregistration.md"
    contract=FAMILY/"contract.json"
    SRC.seal(FROZEN,(prereg,contract))
    design=SRC.read(contract)
    assert design["status"]=="Frozen" and tuple(map(tuple,design["candidate"]))==OFFERS
    paths=tuple(ROOT/k for k in design["input_sha256"])
    SRC.seal(design["input_revision"],paths)
    assert all(SRC.ref(p)["sha256"]==design["input_sha256"][str(p.relative_to(ROOT))] for p in paths)
    return {"commit":FROZEN,"contract":SRC.ref(contract),"preregistration":SRC.ref(prereg),"authority_revision":design["input_revision"]}


def canonical(stage):
    stage=tuple(stage)
    assert len(stage)==len(set(stage)) and all(tuple(sorted(k))==k and len(set(k))==3 for k in stage)
    gate=native.whole_gate(stage)
    gate["stage_sha256"]=SRC.digest(stage)
    gate["distinct_triples"]=comb(len(names(stage)),3)
    gate["required_signed_triple_words"]=8*gate["distinct_triples"]-2*len(stage)
    return gate


def pilot():
    base,raw,retained,private,old_offers,old,_=inputs()
    historical=base+raw+private+old_offers
    assert SRC.digest(historical)==old["post_sha256"]
    started=perf_counter()
    gate=canonical(historical)
    secs=round(perf_counter()-started,6)
    assert all(gate[k]==v for k,v in old["whole_after"].items())
    record=OUT/"pilot.json"
    if not record.exists():
        SRC.store(record,{"old_translated_sponsor_and_full_start":True,"published_gate":old["whole_after"],"replay":gate,"seconds":secs})
    return record


def funding(stage,law,pair,third,prior_provenance,ordinal):
    assert len(stage)==len(prior_provenance)
    before=names(stage)
    previously_held=[p for p in combinations(law,2) if any(set(p)<=set(k) for k in stage)]
    sponsors=[{"law":k,**tag} for k,tag in zip(stage,prior_provenance,strict=True) if set(pair)<=set(k)]
    fresh=sorted(set(law)-before)
    next_fresh=max(before)+1
    ok=(tuple(sorted((*pair,third)))==law and len(set(law))==3 and law not in stage and pair in previously_held
        and (fresh==[third]==[next_fresh] if ordinal==1 else not fresh and third in before))
    return {"law":law,"registered_pair":pair,"third":third,"all_held_pairs_in_law":previously_held,
            "prior_written_sponsors":sponsors,"fresh_names":fresh,"next_fresh":next_fresh,
            "was_duplicate":law in stage,"funded":bool(ok)}


def picked_extension(stage,triple,word):
    """Full preceding raw state, optionally extended on the first fresh name."""
    width=max(max(names(stage)),max(triple))+1
    pins=[SAT.literal(v,b) for v,b in zip(triple,word,strict=True)]
    cnf=list(SAT.clauses(stage))+[[width,-width]]
    with Minisat22(bootstrap_with=cnf) as sol:
        if not sol.solve(assumptions=pins):
            return None
        w=SAT.packed(sol,width)
        assert all(SAT.allows(w,k) for k in stage) and all(w>>v&1==b for v,b in zip(triple,word))
        return hex(w)


def show_failure(stage,previous_stage,verdict):
    triple=tuple(verdict["missing_names"])
    word=verdict["missing_word"]
    assert len(triple)==len(set(triple))==3 and triple in combinations(sorted(triple),3)
    assert triple not in stage or len(set(word))>1
    pre=picked_extension(previous_stage,triple,word) if previous_stage else None
    checked=[]
    with Minisat22(bootstrap_with=SAT.clauses(stage)) as sol:
        for test in (word,[1-b for b in word]):
            assert not sol.solve(assumptions=[SAT.literal(v,b) for v,b in zip(triple,test,strict=True)])
            checked.append(test)
    return {"missing_triple":triple,"written":triple in stage,"missing_words_checked":checked,
            "previous_stage_state_if_possible":pre,
            "previous_word_status":"SAT" if pre is not None else "UNSAT" if previous_stage else "not_checked"}


def annotate(stage,kind,indices=None):
    out=[]
    for j,law in enumerate(stage):
        n=indices[j] if indices is not None else j+1
        out.append({"origin":kind,"index":n})
    return tuple(out)


def prefix_certificates(base,additions,endpoint):
    """Full-stage coverage handles mixed words and permanently unwritten triples of every prefix."""
    assert endpoint["passes"]
    ref=native.archived("SECOND-BINDING-20261203-001","referee.py")
    independently=ref.certified_prefixes(base,additions,endpoint)
    held=names(base)
    stage=list(base)
    verified=[]
    with Minisat22(bootstrap_with=SAT.clauses(base)) as sol:
        for n,k in enumerate(additions,1):
            if set(k)<=held:
                assert sol.solve(assumptions=[-v-1 for v in k])
                a=SAT.packed(sol,max(held)+1)
                assert all(SAT.allows(a,law) for law in stage) and not any(a>>v&1 for v in k)
                verified.append({"next_index":n,"triple":k,"all_zero_before_state_hex":hex(a)})
            for clause in SAT.clauses((k,)): sol.add_clause(clause)
            held.update(k)
            stage.append(k)
    assert len(verified)==independently["future_laws_tested"] and independently["prefixes_certified"]==len(additions)
    return {"proof":"The final states project to every earlier stage, including every mixed word and every word of a permanently unwritten triple. For each later law on previously present names, the saved state immediately before its addition supplies its still-required equal-word class on all earlier stages where those names exist, with its complement for the other sign.",
            "base":base,"number_of_laws_added_to_supplied_three_knot_base":len(additions),"checker_summary":independently,
            "all_precursor_equal_witnesses":verified}


def run():
    design=lock()
    historical=pilot()
    old_base,births,lower,core,old_offers,old,origin=inputs()
    raw=lower+births
    supplied=raw+core
    labels=annotate(lower,"starting_index",REDUCED)+annotate(births,"actual_birth")+annotate(core,"supplied_private_source_position")
    gates={}
    reached={}
    offers=[]
    failure=None
    pre=canonical(supplied)
    gates["supplied_predecessor"]=pre
    reached["supplied_predecessor"]=supplied
    observed_raw=canonical(raw)
    gates["reduced_raw_445"]=observed_raw
    reached["reduced_raw_445"]=raw
    if not pre["passes"]:
        failure={"stage":"supplied_predecessor",**show_failure(supplied,raw,pre)}
        q=tuple(failure["missing_triple"])
        bit=failure["missing_words_checked"][0]
        inherited=show_failure(supplied+(OFFERS[0],),supplied,pre)
        failure["first_offer_persistence"]={"offered":OFFERS[0],"triple_ever_written_by_frozen_offers":q in OFFERS,
            "word_required_after_first":q not in supplied+(OFFERS[0],) or len(set(bit))>1,"literal_check":inherited}
    stage=supplied
    for n,(label,k,p,t) in enumerate(zip(LABELS,OFFERS,PAIRS,THIRDS,strict=True),1):
        if failure: break
        row=funding(stage,k,p,t,labels,n)
        if not row["funded"]:
            failure={"stage":label,"reason":"unfunded or repeated","evidence":row}
            offers.append(row)
            break
        candidate=stage+(k,)
        verdict=canonical(candidate)
        gates[label]=verdict
        reached[label]=candidate
        row["stage_gate"]=verdict
        row["position"]=n
        offers.append(row)
        if not verdict["passes"]:
            failure={"stage":label,**show_failure(candidate,stage,verdict)}
            break
        stage=candidate
        labels+=({"origin":"new_offer","index":n},)
    steps=len(offers)
    prefix_path=None
    if failure is None:
        assert steps==3 and all(g["passes"] for g in gates.values())
        prefix=prefix_certificates(lower,births+core+OFFERS,gates["final_join"])
        prefix_path=SRC.store(OUT/"prefix_states.json.gz",prefix)
    result={"design":design,"origin":origin,"old_pilot":SRC.ref(historical),"held_raw_names":len(names(raw)),
            "whole_stage_scope":"All present names with no input, holder, or reference pins; written triples require six mixed words, every unwritten triple all eight.",
            "supplied_rows":{"actual_start":lower,"actual_births":len(births),"private_laws":core},
            "funding_scope":"The three prescribed new offers use a prior held pair, with an unused next name or an already held third. The actual history and private source are supplied.",
            "chronological_new_offers":offers,"gates":gates,"first_failure":failure,"all_three_pass":failure is None and steps==3,
            "new_offers_not_scored":list(OFFERS[steps:]),"all_written_prefixes":SRC.ref(prefix_path) if prefix_path else None,
            "source_code":[SRC.ref(Path(__file__)),SRC.ref(Path(native.__file__))]}
    return SRC.store(OUT/"gates.json",result)


if __name__=="__main__":
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("mode",choices=("pilot","run"))
    a=arg.parse_args()
    ts=perf_counter()
    p=pilot() if a.mode=="pilot" else run()
    d=SRC.read(p)
    print(json.dumps({"record":SRC.ref(p),"all_three_pass":d.get("all_three_pass"),"seconds":round(perf_counter()-ts,6)}))
