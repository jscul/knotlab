"""Independent same-input, same-roster removal of only birth 198 at saved birth 446."""

import argparse
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

from pysat.solvers import Glucose4, Minisat22


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PREVIOUS=ROOT/"research/CARRY-157-20261204-001/independent"
sys.path.insert(0,str(PREVIOUS))
from carry_referee import (AFTER,ANCHOR,FULL_INPUT_MASK,INPUTS,SOURCE_USE,TERMINAL,TERMINAL_SEAL,TERMINAL_SHA,
                           admitted,atomic_record,audit_raw_to_stop,clauses,exact,git,git_bytes,model,names,pins,prefix_gates,require)
sys.path.pop(0)


AGE=446
REMOVE=(11,55,58)
JOIN=(75,156,157)
AXES=(30,157,75,156,172)
ORIGINALS=(0x003e73f,0x7fc18c0)
OLD_SIGNATURE={ORIGINALS[0]:1,ORIGINALS[1]:0}
ALL_WORDS=tuple("".join(bits) for bits in product("01",repeat=len(AXES)))
BIT_SWAP=str.maketrans("01","10")
PRECURSOR=ROOT/"artifacts/CARRY-157-20261204-001/CARRY-157-20261204-001-E001_remaining_uses"
PRECURSOR_SEAL="6026234f43b1290701cfedabf5855bef6f6b1bc6"
PRECURSOR_PRIMARY_SHA="bb1677e51e5432fad510d57c95806804555677e04c63d1e9360eab7f8ef1c09b"
PRECURSOR_STATES_SHA="0acae7039b99474df0e738a42bde975289546825be272aa63a1355d8269ecae1"
CHAIN=(33,35,63,160,175,234)


def frozen_prefix():
    source=json.loads(git_bytes(PRECURSOR/"replay/primary.json",PRECURSOR_SEAL,PRECURSOR_PRIMARY_SHA))
    require(source["stop"]==AGE and source["reason"]=="first_marginal_return" and source["last_raw_draw_read"]==1621
            and source["returned_partner_marginals_with_equal_tuple_return"]==2 and source["genuinely_returned_lost_marginals"]==2,
            "The issued precursor does not identify the planned actual use and both old partner returns")
    selected={int(r["original_hex"],16):r["lost_value"] for r in source["grown_partner_outcomes"] if r["partner"]==156 and r["lost_partner_value_returned"]}
    require(selected==OLD_SIGNATURE and ORIGINALS[0]^ORIGINALS[1]==FULL_INPUT_MASK,"The fixed same-input marginal signs or exact complement differ")
    raw=json.loads(git_bytes(TERMINAL,TERMINAL_SEAL,TERMINAL_SHA))
    base,births=exact.raw_knots(raw["base"]),exact.raw_knots(raw["births"][:AGE])
    require(len(base)==33 and len(births)==AGE and births[ANCHOR-1]==REMOVE and births[-1]==JOIN
            and births[SOURCE_USE-1]==(21,30,157) and births[AFTER-1]==(21,157,172)
            and all(x in names(base+births) for x in AXES),"The selected raw endpoint does not retain the actual sequence and every port")
    return raw,base,births


def independent_75_chain(births):
    archive=git_bytes(PRECURSOR/"mechanism/explanation.json",PRECURSOR_SEAL)
    source=json.loads(archive)
    moves=source["source_chain_steps"]["75_equals_held"]
    require(tuple(step["birth"] for step in moves)==CHAIN and all(tuple(step["knot"])==births[step["birth"]-1] for step in moves)
            and ANCHOR not in CHAIN,"The source certificate uses a different or omitted actual law")
    rows=[]
    for raw,t in OLD_SIGNATURE.items():
        known={x:(raw>>x)&1 for x in INPUTS}
        inferred=[]
        for step in moves:
            out=step["infer"]
            law=births[step["birth"]-1]
            other=[x for x in law if x!=out]
            require(len(other)==2 and all(x in known for x in other) and known[other[0]]==known[other[1]],
                    "The precursor's asserted coordinate implication lacks two fixed equal antecedents")
            value=1-known[other[0]]
            require(out not in known or known[out]==value,"A same-input forced value is inconsistent")
            known[out]=value
            inferred.append({"inference_birth":step["birth"],"retained_knot":law,"name":out,"value":value})
        require(known[75]==t,"The six retained knots do not force 75 to the source sign")
        rows.append({"original_hex":hex(raw),"fixed_75":t,"forced_bits_in_order":inferred})
    return {"source_mechanism_sha256":sha256(archive).hexdigest(),"fixed_partner_certificates":rows}


def verify_before_446(base,births):
    upstream=git_bytes(PRECURSOR/"replay/use_states.json.gz",PRECURSOR_SEAL,PRECURSOR_STATES_SHA)
    predecessor,=json.loads(gzip.decompress(upstream))["uses"]
    boundary=(157,75,156)
    stage=base+births[:-1]
    require(predecessor["birth"]==AGE and predecessor["axes"]==list(boundary)
            and predecessor["before_meta"]["ordered_stage_sha256"]==exact.stamp(stage),"The prior 445 witnesses use a differing saved endpoint")
    results=[]
    for raw,table,_ in predecessor["by_original"]:
        if raw not in OLD_SIGNATURE:
            continue
        shapes=table["full_state_hex_by_word"]
        require({w[2] for w in shapes}=={"0","1"},"A previously lost 156 sign lacked an actual pre-use witness")
        for word,encoded in shapes.items():
            state=int(encoded,16)
            require(state&FULL_INPUT_MASK==raw and exact.as_word(state,boundary)==word and all(admitted(state,k) for k in stage),
                    "A literal saved pre-use model changes a fixed original, port or actual law")
        results.append({"original_hex":hex(raw),"pre_446_156_values":[0,1],"prior_actual_445_witnesses":shapes})
    require(len(results)==len(OLD_SIGNATURE),"A genuine prior 156 marginal certificate is missing")
    return results


def read_projection(stage,raw):
    width=max(names(stage))+1
    fixed=pins(INPUTS,exact.as_word(raw,INPUTS))
    projected={}
    with Minisat22(bootstrap_with=list(clauses(stage))) as solver:
        while solver.solve(assumptions=fixed):
            state=model(solver)
            word=exact.as_word(state,AXES)
            require(0<=state<1<<width and state&FULL_INPUT_MASK==raw and word not in projected and all(admitted(state,k) for k in stage),
                    "An exact full-state projection repeats or violates its raw roster")
            projected[word]=hex(state)
            solver.add_clause(tuple(-lit for lit in pins(AXES,word)))
    with Glucose4(bootstrap_with=list(clauses(stage))) as second:
        separate=tuple(word for word in ALL_WORDS if second.solve(assumptions=fixed+pins(AXES,word)))
    require(tuple(sorted(projected))==separate,"Two independent exact encodings disagree on an allowed five-place word")
    return dict(sorted(projected.items()))


def check_signed_arms(base,births):
    intact=base+births
    omitted=base+births[:ANCHOR-1]+births[ANCHOR:]
    require(set(intact)-set(omitted)=={REMOVE} and not set(omitted)-set(intact) and len(intact)==len(omitted)+1
            and names(omitted)==names(intact) and omitted[:len(base)]==base and all(births[j-1] in omitted for j in (SOURCE_USE,AFTER,AGE)),
            "The comparison must remove exactly birth 198 and retain all other accepted and lower laws")
    chain=independent_75_chain(births)
    formulations={"actual_446":intact,"omit_only_198":omitted}
    all_rows={}
    for raw,sign in OLD_SIGNATURE.items():
        by_arm={label:read_projection(stage,raw) for label,stage in formulations.items()}
        direct,static=by_arm.values()
        require(direct and direct.keys()<=static.keys() and {word[3] for word in direct}=={str(1-sign)},
                "The same original input fails monotonicity or the registered fixed 156 claim")
        returns={word:state for word,state in static.items() if word[3]==str(sign)}
        physical_expected="".join(str(x) for x in (sign,1-sign,sign,sign,sign))
        returns_with_violation={}
        for word,value in returns.items():
            state=int(value,16)
            omitted_word=exact.as_word(state,REMOVE)
            require((state>>21)&1==1-sign and omitted_word==str(1-sign)*3
                    and not admitted(state,REMOVE) and all(admitted(state,k) for k in omitted),
                    "A restored 156 sign lacks the literal sole removed-knot violation")
            returns_with_violation[word]={"full_physical_state_hex":value,"bit_21":1-sign,"omitted_actual_birth_198_word":omitted_word,
                                           "fully_matches_predicted_route":word==physical_expected}
        all_rows[raw]={"original":raw,"original_hex":hex(raw),"previously_lost_156":sign,"original_21":1-sign,
                       "before_omission_156_values":sorted({int(w[3]) for w in direct}),"after_omission_156_values":sorted({int(w[3]) for w in static}),
                       "allowed_ports_by_arm":by_arm,"same_lost_156_sign_returns":bool(returns),
                       "measured_75_values_by_arm":{label:sorted({int(w[2]) for w in arm}) for label,arm in by_arm.items()},
                       "all_boundary_words_with_returned_156_and_full_witnesses":returns_with_violation}
    for arm,stage in formulations.items():
        mask=(1<<(max(names(stage))+1))-1
        for raw,row in all_rows.items():
            other=all_rows[raw^FULL_INPUT_MASK]
            for word,encoded in row["allowed_ports_by_arm"][arm].items():
                state=int(encoded,16)^mask
                opposite=word.translate(BIT_SWAP)
                require(opposite in other["allowed_ports_by_arm"][arm] and state&FULL_INPUT_MASK==raw^FULL_INPUT_MASK
                        and exact.as_word(state,AXES)==opposite and all(admitted(state,k) for k in stage),
                        "The full opposite-state certificate, observed original or boundary word differs")
    return {"actual_kept_base_laws":len(base),"actual_total_laws":len(intact),"omitted_total_laws":len(omitted),
            "omitted_only_actual_birth_198":REMOVE,"same_201_names":len(names(intact)),
            "held_knot_ordinals_after_omission":[SOURCE_USE,AFTER,AGE],"ordered_stage_sha256":{k:exact.stamp(v) for k,v in formulations.items()},
            "six_law_fixed_75_certificate":chain,"verified_previous_445_marginal_witnesses":verify_before_446(base,births),
            "each_arm_complete_32_signed_queries_for_each_original":4*len(ALL_WORDS),
            "same_input_marginal_returns":sum(r["same_lost_156_sign_returns"] for r in all_rows.values()),
            "both_originals_complete_complement_check":True,"two_signed_original_rows":list(all_rows.values())}


def run(seal):
    git_bytes(HERE.parent/"preregistration.md",seal,check_worktree=False)
    git("merge-base","--is-ancestor",PRECURSOR_SEAL,seal)
    archive,base,births=frozen_prefix()
    chronology=audit_raw_to_stop(archive,base,births)
    require(chronology["actual_accepted_use_clocks"][-1]["birth"]==AGE and chronology["actual_accepted_use_clocks"][-1]["raw_row"][0]==1621,
            "The same frozen endpoint has been paired with a different proposal clock")
    gates=prefix_gates(base,births,0)
    result=check_signed_arms(base,births)
    receipt={"design_seal":seal,"archived_prefix_seal":TERMINAL_SEAL,"archived_prefix_sha256":TERMINAL_SHA,
             "precursor_seal":PRECURSOR_SEAL,"precursor_primary_sha256":PRECURSOR_PRIMARY_SHA,"endpoint":AGE,
             "measured_ports":AXES,"first_complete_raw_archive_replayed_to_446":chronology,"native_prefix_gates":gates,"result":result}
    atomic_record(HERE/"end_to_end_receipt.json",receipt)
    brief={"signed_marginal_returns":result["same_input_marginal_returns"],"all_allowed_words_by_arm":
           {r["original_hex"]:{k:list(v) for k,v in r["allowed_ports_by_arm"].items()} for r in result["two_signed_original_rows"]}}
    print(json.dumps(brief,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--design",required=True)
    run(parser.parse_args().design)
