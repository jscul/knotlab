"""Literal five-distinction tables for the physical 446 roster and the single omission of 198."""
import argparse
import json
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Cadical195, Minisat22


HERE=Path(__file__).resolve().parent
FAMILY=HERE.parent
ROOT=FAMILY.parents[2]
OUT=ROOT/"artifacts"/FAMILY.parent.name/FAMILY.name/"replay"
PREV_ID="CARRY-157-20261204-001"
PREV=Path(PREV_ID)/(PREV_ID+"-E001_remaining_uses")
sys.path.insert(0,str(ROOT/"experiments"/PREV/"replay"))
import certify as prior

SRC=prior.C.SRC
S=prior.C.SAT
ARCHIVE=ROOT/"artifacts"/PREV/"replay"
SEAL="6026234f43b1290701cfedabf5855bef6f6b1bc6"
PRIMARY_SHA="bb1677e51e5432fad510d57c95806804555677e04c63d1e9360eab7f8ef1c09b"
STAGE_SHA="281f96ae601931f73620213f0f18c81558ab43471b18421aae07014af59ef182"
WORDS=(0x003e73f,0x7fc18c0)
AXES=(30,157,75,156,172)
TABLE=tuple(f"{i:05b}" for i in range(32))
FLIP=str.maketrans("01","10")
OMITTED=(11,55,58)
CLOCK={198:OMITTED,397:(21,30,157),442:(21,157,172),446:(75,156,157)}


def source_stage():
    primary=ARCHIVE/"primary.json"
    scan=ARCHIVE/"scan.json"
    chronology=ARCHIVE/"validated_chronology.json"
    SRC.seal(SEAL,(primary,scan,chronology,ARCHIVE/"scanned_raw.json.gz"))
    source=SRC.read(primary)
    assert SRC.ref(primary)["sha256"]==PRIMARY_SHA and source["stop"]==446
    assert source["exact_gate_and_refusal_replay"]==SRC.ref(chronology)
    winners=source["grown_partner_outcomes"]
    assert [(int(r["original_hex"],16),r["lost_value"]) for r in winners]==list(zip(WORDS,(1,0)))
    assert all(r["partner"]==156 and r["birth"]==446 and r["lost_partner_value_returned"] for r in winners)
    stopped,z=prior.stopped_roster()
    base,births=z["base"],z["births"]
    assert len(base)==33 and len(births)==446 and tuple(sorted(set().union(*base)))==tuple(range(27))
    assert all(births[n-1]==k for n,k in CLOCK.items()) and births.count(OMITTED)==1
    stage=base+births
    historical=SRC.read(chronology)
    assert historical["complete_stage_sha256"]==stopped["ordered_stage_sha256"]==SRC.digest(stage)==STAGE_SHA
    gate=historical["exact_gates_and_prefix_checks"]["446"]
    assert gate["endpoint"]["passes"] and gate["individual_prefixes"]["prefixes_certified"]==446
    assert not gate["individual_prefixes"]["failures"] and not gate["held_pair_support"]["failures"]
    assert WORDS[0]^S.ORIGINAL_MASK==WORDS[1]
    return stage,{"sealed_commit":SEAL,"source":SRC.ref(primary),"clock":SRC.ref(chronology),
                  "raw_through_446":SRC.ref(ARCHIVE/"scanned_raw.json.gz"),"stage_sha256":STAGE_SHA,
                  "starting_knots":len(base),"accepted_births":len(births),"registered_endpoint_gate":gate,
                  "born_indices":CLOCK,"birth_198_zero_based_roster_index":len(base)+198-1,
                  "stage_name_count":max(map(max,stage))+1,"last_raw_draw":historical["last_raw_row"][0]}


def at(stage, words):
    clauses=list(S.clauses(stage))
    width=max(map(max,stage))+1
    results=[]
    with Cadical195(bootstrap_with=clauses) as solver, Minisat22(bootstrap_with=clauses) as check:
        for w in words:
            base_pins=S.pins(w)
            cells={}
            for bits in TABLE:
                assumptions=base_pins+[S.literal(n,int(s)) for n,s in zip(AXES,bits,strict=True)]
                passed=solver.solve(assumptions=assumptions)
                assert passed==check.solve(assumptions=assumptions)
                value=None
                if passed:
                    state=S.packed(solver,width)
                    assert state & S.ORIGINAL_MASK==w and all(S.allows(state,k) for k in stage)
                    assert all(state>>v&1==int(s) for v,s in zip(AXES,bits,strict=True))
                    literal_model=[S.literal(i,state>>i&1) for i in range(width)]
                    assert check.solve(assumptions=literal_model)
                    value=hex(state)
                cells[bits]=value
            yes=[k for k,state in cells.items() if state is not None]
            marginals=[sorted({int(k[j]) for k in yes}) for j in range(len(AXES))]
            for i,n in enumerate(AXES):
                for v in (0,1):
                    assert check.solve(assumptions=base_pins+[S.literal(n,v)])==(v in marginals[i])
            assert solver.solve(assumptions=base_pins)==bool(yes)
            results.append({"original":w,"hex":f"0x{w:07x}","allowed":yes,
                            "mask_lsb_is_00000":sum(1<<int(k,2) for k in yes),
                            "marginals_in_axis_order":marginals,"full_state_or_null_by_tuple":cells})
    return {"ordered_stage_sha256":SRC.digest(stage),"cnf_sha256":SRC.digest(clauses),
            "knots":len(stage),"width":width,"axis_order":AXES,"rows":results}


def complements(stage,data):
    a,b=data["rows"]
    assert a["original"]^b["original"]==S.ORIGINAL_MASK
    assert {bits.translate(FLIP) for bits in a["allowed"]}==set(b["allowed"])
    for row,mirror in ((a,b),(b,a)):
        for bits in row["allowed"]:
            state=int(row["full_state_or_null_by_tuple"][bits],16)^((1<<data["width"])-1)
            assert state&S.ORIGINAL_MASK==mirror["original"] and all(S.allows(state,k) for k in stage)
            assert all(state>>v&1==int(s) for v,s in zip(AXES,bits.translate(FLIP),strict=True))


def pilot():
    started=perf_counter()
    stage,meta=source_stage()
    t=perf_counter()
    old=at(stage,WORDS)
    complements(stage,old)
    assert [r["marginals_in_axis_order"][3] for r in old["rows"]]==[[0],[1]]
    duration=round(perf_counter()-t,6)
    path=OUT/"intact_446.json"
    SRC.store(path,old)
    record={"source_only":True,"source":meta,"physical_intact":SRC.ref(path),
            "whole_words":len(WORDS),"five_bit_cells_per_backend":64,
            "panel_seconds":duration,"total_seconds":round(perf_counter()-started,6)}
    if not (OUT/"pilot.json").exists():
        SRC.store(OUT/"pilot.json",record)
    return record


def design(commit):
    prereg=ROOT/"research"/FAMILY.parent.name/"preregistration.md"
    contract=FAMILY/"contract.json"
    SRC.seal(commit,(prereg,contract))
    assert SRC.read(contract)["status"]=="Frozen"
    return {"commit":commit,"declaration":SRC.ref(prereg),"contract":SRC.ref(contract)}


def source_fixing(stage):
    scan=SRC.read(ARCHIVE/"scan.json")
    evidence=ARCHIVE/"use_states.json.gz"
    SRC.seal(SEAL,(evidence,))
    assert scan["use_states"]==SRC.ref(evidence)
    event,=SRC.read(evidence)["uses"]
    assert event["birth"]==446 and event["axes"]==[157,75,156]
    records={}
    for word,before,after in event["by_original"]:
        if word not in WORDS:
            continue
        arms={}
        for label,table,laws in (("445",before,stage[:-1]),("446",after,stage)):
            values={}
            for bits,hex_state in table["full_state_hex_by_word"].items():
                state=int(hex_state,16)
                assert state&S.ORIGINAL_MASK==word and all(S.allows(state,k) for k in laws)
                assert all(state>>n&1==int(b) for n,b in zip(event["axes"],bits,strict=True))
                values[str(state>>156&1)]=hex_state
            arms[label]=values
        assert set(arms["445"])=={"0","1"} and set(arms["446"])=={str(WORDS.index(word))}
        records[f"0x{word:07x}"]=arms
    assert len(records)==2
    return {"source":SRC.ref(evidence),"physical_156_models_by_sign":records}


def run(commit):
    locked=design(commit)
    stage,meta=source_stage()
    i=meta["birth_198_zero_based_roster_index"]
    reduced=stage[:i]+stage[i+1:]
    assert stage[i]==OMITTED and len(reduced)==478 and len(stage)==479
    assert reduced[:33]==stage[:33] and set(stage)-set(reduced)=={OMITTED}
    assert len(set(reduced))==len(reduced) and set().union(*stage)==set().union(*reduced)
    assert all(k in reduced for age,k in CLOCK.items() if age!=198)
    intact=at(stage,WORDS)
    assert SRC.compact(intact)==SRC.compact(SRC.read(OUT/"intact_446.json"))
    fixed=source_fixing(stage)
    changed=at(reduced,WORDS)
    complements(stage,intact)
    complements(reduced,changed)
    changes=[]
    for pre,post,lost in zip(intact["rows"],changed["rows"],(1,0),strict=True):
        assert set(pre["allowed"])<=set(post["allowed"])
        new=sorted(set(post["allowed"])-set(pre["allowed"]))
        for bits in new:
            witness=int(post["full_state_or_null_by_tuple"][bits],16)
            assert len({witness>>v&1 for v in OMITTED})==1 and not S.allows(witness,OMITTED)
            assert {k for k in stage if not S.allows(witness,k)}=={OMITTED}
        recovery=[b for b in post["allowed"] if int(b[3])==lost]
        predicted="10111" if lost==1 else "01000"
        w=post["original"]
        assert lost not in pre["marginals_in_axis_order"][3]
        changes.append({"original":w,"hex":post["hex"],"lost_physical_156":lost,
                        "intact_allowed":pre["allowed"],"omitted_allowed":post["allowed"],"new_tuples":new,
                        "restored":bool(recovery),"all_tuples_with_restored_156":recovery,
                        "predicted_necessary_tuple":predicted,"all_restorations_match_prediction":set(recovery)<={predicted},
                        "new_witnesses_violating_only_198":{b:post["full_state_or_null_by_tuple"][b] for b in new},
                        "omitted_198_values_in_new_witnesses":{b:[int(post["full_state_or_null_by_tuple"][b],16)>>v&1 for v in OMITTED] for b in new}})
    assert changes[0]["restored"]==changes[1]["restored"]
    target=SRC.store(OUT/"omitted_198.json",changed)
    out={"design":locked,"source":meta,"source_445_446_control":fixed,"pilot":SRC.ref(OUT/"pilot.json"),"intact":SRC.ref(OUT/"intact_446.json"),
         "omitted":SRC.ref(target),"physical_only":True,"shared_input_coordinates":list(range(27)),
         "changed_laws":[{"birth":198,"knot":OMITTED}],"retained_accepted_births":445,
         "stage_omitted_sha256":SRC.digest(reduced),"axis_order":AXES,"outcomes":changes,
         "returned_physical_156_values":sum(r["restored"] for r in changes),
         "both_complements_tested_literally_and_by_full_state":True,"producers":[SRC.ref(Path(__file__))]}
    return SRC.store(OUT/"primary.json",out)


if __name__=="__main__":
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("mode", choices=("pilot","run"))
    arg.add_argument("--freeze")
    args=arg.parse_args()
    start=perf_counter()
    if args.mode=="pilot":
        record=pilot()
        print(json.dumps(record),flush=True)
    else:
        if not args.freeze:
            arg.error("--freeze must identify the committed design")
        result=run(args.freeze)
        data=SRC.read(result)
        print(json.dumps({"result":SRC.ref(result),"outcomes":data["outcomes"],"seconds":round(perf_counter()-start,6)}),flush=True)
