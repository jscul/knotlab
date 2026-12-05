"""Three prescribed actual starting rosters, with a separate unmodified 397 reference."""
import argparse
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Cadical195, Minisat22


HERE=Path(__file__).resolve().parent
FAMILY=HERE.parent
ROOT=FAMILY.parents[2]
OUT=ROOT/"artifacts"/FAMILY.parent.name/FAMILY.name/"actual"
PREV_ID="ALL-READINGS-446-20261204-001"
PREV=Path(PREV_ID)/(PREV_ID+"-E001_remaining_readings")
sys.path.insert(0,str(ROOT/"experiments"/PREV/"actual"))
import panel_scan as P

E,R,S,SRC=P.E,P.R,P.S,P.SRC
PREV_ART=ROOT/"artifacts"/PREV
WIN=PREV_ART/"actual/rank-0003"
SEAL="35e75447b13ed485d5cc97757984accf8a0456bd"
EXPLANATION_SEAL="375dd9248b02275347364621ba2646ea0e8f7ea6"
THREE=(1,4,7)
FOUR=(1,2,4,7)
PINS=(0,9,10,11)
AGES=(396,397,445,446)


def sources():
    paths=(WIN/"selection.json",WIN/"deletions.json",WIN/"literal_baseline.json.gz")
    SRC.seal(SEAL,paths)
    assert SRC.ref(paths[0])["sha256"]=="da3892fbe1d6af4c1c256dd10e27e7e4ab6859bbd9eb687960cf77420c45694e"
    assert SRC.ref(paths[1])["sha256"]=="e15802ff3db7bfc2c45f31d34499d25f83bb4e4cb3fb6b6a1f9b5b785e8b4810"
    selected=SRC.read(paths[0])
    assert selected["rank"]==3 and tuple(selected["support"])==PINS
    assert tuple(selected["anchors"])==R.ANCHORS and tuple(selected["licensed_signs"])==R.SIGNS
    assert tuple(selected["triple_order"])==E.AXES
    base=tuple(map(tuple,selected["base"]))
    births=tuple(map(tuple,selected["births"]))
    assert (len(base),len(births))==(33,446)
    assert [base[i] for i in FOUR]==[(0,9,23),(0,9,20),(1,9,19),(1,11,20)]
    assert SRC.digest(base+births)==selected["complete_stage_sha256"]
    assert SRC.digest(base+births[:397])==selected["source_stage_sha256"]
    cuts=SRC.read(paths[1])
    assert tuple(cuts["releasing_start_indices"])==THREE
    explanation=PREV_ART/"source_and_use.json"
    SRC.seal(EXPLANATION_SEAL,(explanation,))
    lower=SRC.read(explanation)
    assert tuple(lower["verified_positive_source_cuts"])==THREE
    assert min(len(x["starting_indices"]) for x in lower["sufficient_source_subsets"])==4
    assert any(tuple(x["starting_indices"])==FOUR for x in lower["sufficient_source_subsets"])
    return base,births,{"selection":SRC.ref(paths[0]),"intact_baseline":SRC.ref(paths[2]),"singleton_upper_witnesses":SRC.ref(paths[1]),
                        "singleton_source_proof_and_sufficient_four":SRC.ref(explanation),"selection_seal":SEAL,
                        "explanation_seal":EXPLANATION_SEAL,"source_397_sha256":selected["source_stage_sha256"],
                        "complete_446_sha256":selected["complete_stage_sha256"]}


def missing_starts(state,base,indices):
    missing=[i for i,k in enumerate(base) if not S.allows(state,k)]
    assert not set(indices).intersection(missing)
    return missing


def original_hex(value):
    return f"0x{value&R.FULL:07x}"


def physical(stage,indices,base):
    width=max(map(max,stage))+1
    rows=[]
    with Cadical195(bootstrap_with=S.clauses(stage)) as sol, Minisat22(bootstrap_with=S.clauses(stage)) as cross:
        for j,(w,t) in enumerate(zip(R.ANCHORS,R.SIGNS)):
            fixed=P.earlier.pin_support(PINS,w)
            states={}
            for value in (0,1):
                q=fixed+[S.literal(157,value)]
                ok=sol.solve(assumptions=q)
                assert ok==cross.solve(assumptions=q)
                if ok:
                    a=S.packed(sol,width)
                    assert all(S.allows(a,k) for k in stage) and a>>157&1==value
                    assert all((a>>n&1)==(w>>n&1) for n in PINS)
                    assert cross.solve(assumptions=[S.literal(n,a>>n&1) for n in range(width)])
                    states[str(value)]={"actual_hex":hex(a),"actual_original_hex":original_hex(a),
                                        "violated_omitted_start_indices":missing_starts(a,base,indices)}
            assert str(t) in states
            rows.append({"bin_index":j,"anchor":original_hex(w),"reference_157":t,"allowed":list(map(int,states)),
                         "actual_models":states})
    assert sorted(1-v for v in rows[0]["allowed"])==rows[1]["allowed"]
    return {"knots":len(stage),"width":width,"stage_sha256":SRC.digest(stage),"bins":rows}


def opportunity(actual_hex,reference_hex,bin_index,indices,base,births,stage,reference,after):
    a,b=int(actual_hex,16),int(reference_hex,16)
    w,t=R.ANCHORS[bin_index],R.SIGNS[bin_index]
    assert all(S.allows(a,k) for k in stage) and all(S.allows(b,k) for k in reference)
    assert all(a>>n&1==b>>n&1==w>>n&1 for n in PINS)
    assert a>>75&1==a>>156&1==b>>157&1==t
    raw=a>>157&1
    satisfies_final=S.allows(a,births[-1])
    assert satisfies_final==(raw!=t)
    if after:
        assert satisfies_final and raw==1-t
    violated=missing_starts(a,base,indices)
    if after:
        assert violated and (a&R.FULL) not in R.ANCHORS
    return {"bin_index":bin_index,"anchor":original_hex(w),"support_word":P.earlier.physical_bits(w,PINS),
            "reference_holder":t,"actual_holder":raw,"equal_word":str(t)*3,"actual_join_word":P.earlier.physical_bits(a,E.AXES),
            "actual_state_hex":hex(a),"reference_state_hex":hex(b),"actual_original_word_hex":original_hex(a),
            "reference_original_word_hex":original_hex(b),"satisfies_final_446":satisfies_final,
            "violated_omitted_start_indices":violated,
            "violated_omitted_start_knots":[base[i] for i in violated]}


def source_on_restored_original(word,stages,base,indices):
    records={}
    for age in (396,397):
        stage=stages[age]
        with Cadical195(bootstrap_with=S.clauses(stage)) as sol, Minisat22(bootstrap_with=S.clauses(stage)) as cross:
            checked={}
            for sign in (0,1):
                pins=S.pins(word)+[S.literal(157,sign)]
                ok=sol.solve(assumptions=pins)
                assert ok==cross.solve(assumptions=pins)
                if ok:
                    state=S.packed(sol,max(map(max,stage))+1)
                    assert state&R.FULL==word and state>>157&1==sign and all(S.allows(state,k) for k in stage)
                    checked[str(sign)]={"actual_hex":hex(state),"violated_omitted_start_indices":missing_starts(state,base,indices)}
            assert checked
            records[str(age)]={"physical_signs":list(map(int,checked)),"full_states":checked}
    return records


def arm(label,indices,base,births):
    raw_start=tuple(base[i] for i in indices)
    stages={age:raw_start+births[:age] for age in AGES}
    reference=base+births[:397]
    assert all(stage[len(indices):]==births[:age] for age,stage in stages.items())
    signs={str(age):physical(stage,indices,base) for age,stage in stages.items()}
    exact=E.dual.analyze(reference,stages[445],stages[446],PINS,R.ANCHORS,holder=157,ports=(75,156))
    assert exact["unconditioned_raw"]["before"]["words"]==list(E.RAWWORDS)
    assert exact["unconditioned_raw"]["after"]["words"]==list(E.RAWWORDS[1:-1])
    outcomes=[]
    for j,(w,t) in enumerate(zip(R.ANCHORS,R.SIGNS)):
        bin_data=exact["bins"][j]
        equal=str(t)*3
        info={"bin_index":j,"anchor":original_hex(w),"reference_157":t}
        for label_phase,age in (("before",445),("after",446)):
            local=bin_data[label_phase]
            audited=P.earlier.check_factored(stages[age],reference,PINS,w,t,local,label_phase)
            raw=local["raw"]["words"]
            sub=local["substituted"]["words"]
            assert {int(k[0]) for k in raw}==set(signs[str(age)]["bins"][j]["allowed"])
            assert {int(k[0]) for k in sub}=={t}
            equal_states=[]
            for word4,witness in local["joint"]["states_by_word"].items():
                if word4[1:]==equal:
                    full=opportunity(witness["actual_hex"],witness["reference_hex"],j,indices,base,births,
                                     stages[age],reference,label_phase=="after")
                    assert str(full["actual_holder"])+equal==word4
                    if label=="three" and label_phase=="after":
                        original=int(full["actual_original_word_hex"],16)
                        full["physical_157_on_this_complete_original"]=source_on_restored_original(original,stages,base,indices)
                    equal_states.append(full)
            info[label_phase]={"physical":raw,"reference_and_actual_ports":sub,"joint":local["joint"]["words"],
                               "equal_opportunities":equal_states,"independently_replayed":audited}
        assert info["before"]["equal_opportunities"]
        info["released_after"]=bool(info["after"]["equal_opportunities"])
        if not info["released_after"]:
            assert all(not x["satisfies_final_446"] for x in info["before"]["equal_opportunities"])
        outcomes.append(info)
    assert outcomes[0]["released_after"]==outcomes[1]["released_after"]
    preserves_source=all(r["allowed"]==[r["reference_157"]] for r in signs["397"]["bins"])
    preserves_use=exact["binding"]
    assert all(r["allowed"]==[0,1] for r in signs["396"]["bins"])
    assert preserves_use==not_any_release(outcomes)
    details=SRC.store(OUT/f"{label}_full_states.json.gz",{"physical157":signs,"literal_two_copy":exact,
                       "shared_original_names":PINS,"source_reference_sha256":SRC.digest(reference)})
    return {"label":label,"retained_start_indices":indices,"retained_start_knots":raw_start,
            "omitted_start_indices":[i for i in range(len(base)) if i not in indices],"retained_all_grown_prefixes":AGES,
            "physical_157_by_age_and_bin":{age:[r["allowed"] for r in tab["bins"]] for age,tab in signs.items()},
            "source_at_397_preserved":preserves_source,"substituted_eight_to_six_preserved":preserves_use,
            "pooled_before":exact["pooled"]["before"]["substituted"]["words"],"pooled_after":exact["pooled"]["after"]["substituted"]["words"],
            "signed_use":outcomes,"full_states":SRC.ref(details)}


def not_any_release(outcomes):
    return not any(r["released_after"] for r in outcomes)


def pilot():
    ts=perf_counter()
    base,births,origin=sources()
    table=arm("intact",tuple(range(33)),base,births)
    known=SRC.read(WIN/"literal_baseline.json.gz")
    assert table["source_at_397_preserved"] and table["substituted_eight_to_six_preserved"]
    assert table["pooled_after"]==known["pooled"]["after"]["substituted"]["words"]
    stored=SRC.store(OUT/"intact.json",table)
    p=OUT/"pilot.json"
    if not p.exists():
        SRC.store(p,{"intact_only":True,"prior":origin["intact_baseline"],"reproduced":SRC.ref(stored),"seconds":round(perf_counter()-ts,6)})
    return p


def run(commit):
    prereg=ROOT/"research"/FAMILY.parent.name/"preregistration.md"
    contract=FAMILY/"contract.json"
    SRC.seal(commit,(prereg,contract))
    assert SRC.read(contract)["status"]=="Frozen"
    p=pilot()
    base,births,origin=sources()
    four=arm("four",FOUR,base,births)
    three=arm("three",THREE,base,births)
    checked_four=four["source_at_397_preserved"] and four["substituted_eight_to_six_preserved"]
    bounds={}
    for key in ("source_at_397_preserved","substituted_eight_to_six_preserved"):
        bounds[key]=3 if three[key] else 4 if four[key] else None
    result={"frozen_design":{"commit":commit,"declaration":SRC.ref(prereg),"contract":SRC.ref(contract)},
            "source":origin,"source_rank":3,"pins":PINS,"anchors":R.ANCHORS,"source_signs":R.SIGNS,
            "physical_axes":E.AXES,"substituted_axes":["intact source 157","actual 75","actual 156"],
            "intact":SRC.ref(OUT/"intact.json"),"pilot":SRC.ref(p),"four":four,"three":three,
            "known_four_pass_both":checked_four,"minimum_number_of_starting_knots_with_all_grown_laws":bounds,
            "bound_reason":"The predecessor's single-deletion witnesses force each of indices 1, 4 and 7 in any sufficient starting subset. Restoring a violation after deleting one necessary index remains possible on every smaller subset lacking it. Thus only their common triple can realize size three. The tested four supply the upper bound when they pass.",
            "producers":[SRC.ref(Path(__file__)),SRC.ref(Path(E.dual.__file__)),SRC.ref(Path(P.earlier.__file__))]}
    return SRC.store(OUT/"primary.json",result)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("pilot","run"))
    parser.add_argument("--freeze")
    arg=parser.parse_args()
    t=perf_counter()
    if arg.mode=="pilot":
        p=pilot()
    else:
        if not arg.freeze: parser.error("--freeze is required")
        p=run(arg.freeze)
    report=SRC.read(p)
    print(json.dumps({"record":SRC.ref(p),"minima":report.get("minimum_number_of_starting_knots_with_all_grown_laws"),
                      "seconds":round(perf_counter()-t,6)}),flush=True)
