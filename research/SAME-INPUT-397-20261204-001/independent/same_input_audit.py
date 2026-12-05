"""Replay a fixed full-original reading at the saved 397 incidence."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from pysat.solvers import Cadical195, Minisat22


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PREVIOUS=ROOT/"research/FOLLOW-HOLDER-30-20261204-001/independent"
sys.path.insert(0,str(PREVIOUS))
from companion_reading import TERMINAL_SEAL, TERMINAL_SHA
from issued import TERMINAL
from replay_core import (ANCHOR,FOLLOWUP_SEAL,FOLLOWUP_SHA,FULL_INPUT_MASK,HOLDER,INPUTS,OLD_ARTIFACT,admitted,atomic_record,
                         clauses,exact,git,git_bytes,model,names,pins,prefix_gates,ref,require)
sys.path.pop(0)


AGE=397
JOIN=(21,30,157)
PORTS=(30,21,157)
ANCHORS=(0x003a53f,0x7fc5ac0)
FLIP=str.maketrans("01","10")
COHORT_SHA="3a3ee1abc1df2be92c89f7876de9ec4478f06eb37978ebd3fb30232d9cc68e48"
ORIGIN_CENSUS_SHA="7e04fce2f1ee68ac1591c676cf26c29b181b779557dcaacef67cd920db00e596"


def old_source():
    archive=json.loads(git_bytes(OLD_ARTIFACT/"replication/followup.json",FOLLOWUP_SEAL,FOLLOWUP_SHA))
    base,births=(exact.raw_knots(archive[key]) for key in ("base","births"))
    require(len(base)==33 and len(births)==ANCHOR==archive["terminal_birth"] and archive["holder"]==HOLDER
            and births[-1]==(11,55,58) and exact.stamp(base+births)==archive["stage_sha256"],"Wrong sealed original-identity transition")
    return base,births


def full_original_signs(stage):
    columns=INPUTS+(HOLDER,)
    checked={}
    with Minisat22(bootstrap_with=list(clauses(stage))) as solver:
        while solver.solve():
            state=model(solver)
            original,sign=state&FULL_INPUT_MASK, (state>>HOLDER)&1
            seen=checked.setdefault(original,{})
            require(sign not in seen and all(admitted(state,k) for k in stage),"A completed original word was repeated or violates a raw law")
            seen[sign]=hex(state)
            solver.add_clause(tuple(-lit for lit in pins(columns,exact.as_word(state,columns))))
    return checked


def source_cohort(base,births):
    prior,at=(full_original_signs(base+births[:age]) for age in (ANCHOR-1,ANCHOR))
    masks = lambda values: sum(1 << v for v in values)
    origin_census=(OLD_ARTIFACT/"replication/endpoint_census.json").read_bytes()
    require(sha256(origin_census).hexdigest()==ORIGIN_CENSUS_SHA,"The previously issued complete original-word census changed")
    recorded=json.loads(origin_census)["observations"]
    ledger=[[x,masks(v),masks(at[x])] for x,v in sorted(prior.items())]
    require(prior.keys()==at.keys() and len(prior)==754 and exact.stamp(ledger)==recorded["ordered_projection_sha256"],
            "The full joint-sign identities differ from the archived birth-198 endpoint")
    cohort={raw:{"original":raw,"original_hex":hex(raw),"source_sign":next(iter(model_at)),"original_21":(raw>>21)&1,
                 "before_source_models":prior[raw],"intact_reference_state_hex":next(iter(model_at.values()))}
            for raw,model_at in sorted(at.items()) if len(prior[raw])==2 and len(model_at)==1}
    require(len(cohort)==54 and all(cohort[raw^FULL_INPUT_MASK]["source_sign"]==1-row["source_sign"] for raw,row in cohort.items())
            and [cohort[raw]["source_sign"] for raw in ANCHORS]==[0,1]
            and exact.stamp([[x,row["source_sign"]] for x,row in cohort.items()])==COHORT_SHA,
            "The complete newly determined cohort, signed hash, or its complement pairing differs")
    return cohort,{"reference_seal":FOLLOWUP_SEAL,"reference_sha256":FOLLOWUP_SHA,"cohort_identities_sha256":exact.stamp(list(cohort)),
                   "frozen_signed_cohort_sha256":COHORT_SHA,"archived_full_census_sha256":ORIGIN_CENSUS_SHA,
                   "newly_determined_full_originals":len(cohort),"complement_pairs":len(cohort)//2,
                   "original_21_agrees_with_reference_in_source":sum(r["original_21"]==r["source_sign"] for r in cohort.values())}


def full_stream(base,initial):
    record=json.loads(git_bytes(TERMINAL,TERMINAL_SEAL,TERMINAL_SHA))
    births=exact.raw_knots(record["births"])
    earlier=base+births[:AGE-1]
    require(exact.raw_knots(record["base"])==base and initial==births[:ANCHOR] and births[AGE-1]==JOIN
            and set(JOIN)<=set(names(earlier)),"The target is a differing stream, roster, or fresh member")
    history=[i for i,k in enumerate(births[:AGE],1) if i>ANCHOR and HOLDER in k]
    require(history==[348,397],"The numbered target is not the next accepted use after 348")
    trace=ref(record["phase_trace"],TERMINAL_SEAL)["rows"]
    accepted=[row for row in trace if row[1]==AGE and row[5]=="accepted"]
    require(accepted==[[1474,AGE,[21,30],157,list(JOIN),"accepted","word_scan"]],"The registered target uses a different raw draw")
    sponsor=next((i,k) for i,k in enumerate(births[:AGE-1],1) if {21,30}<=set(k))
    require(sponsor==(24,(2,21,30)),"The recorded held pair has a different original sponsor")
    return births,{"raw_acceptance":accepted[0],"first_sponsor":sponsor,"prior_uses_in_window":history[:-1],
                   "earliest_held_name_births":[[name,next(i for i,k in enumerate(births,1) if name in k) if name not in INPUTS else 0] for name in JOIN]}


def projection(stage,cohort,ports,source=None):
    """Enumerate only realized port words while preserving every complete original identity."""
    held=names(stage)
    width=max(held)+1
    form=stage
    mapping=None
    if source is not None:
        mapping={x:x if x in INPUTS else width+x for x in names(source)}
        require(set(mapping.values()) & set(held)==set(INPUTS),"The intact 198 reference shares a nonoriginal value")
        form=stage+tuple(tuple(mapping[x] for x in law) for law in source)
        ports=(HOLDER,mapping[HOLDER],*PORTS[1:])
    guard0=max(names(form))+2
    rows={}
    with Cadical195(bootstrap_with=list(clauses(form))) as solver:
        for i, (raw, origin) in enumerate(cohort.items()):
            fixed=pins(INPUTS,exact.as_word(raw,INPUTS))
            guard=guard0+i
            seen={}
            while solver.solve(assumptions=fixed+(guard,)):
                big=model(solver)
                state=big & ((1 << width) - 1)
                word=exact.as_word(state,ports) if mapping is None else exact.as_word(big,ports)
                require(state&FULL_INPUT_MASK==raw and word not in seen and all(admitted(state,k) for k in stage),
                        "A complete-input projected model is invalid or repeated")
                witness={"actual_state_hex":hex(state)}
                if mapping is not None:
                    copied=sum(1 << x for x,y in mapping.items() if big >> y & 1)
                    require(copied&FULL_INPUT_MASK==raw and all(admitted(copied,k) for k in source) and word[1]==str(origin["source_sign"]),
                            "The copied side changes an original identity, source sign or intact law")
                    witness["reference_state_hex"]=hex(copied)
                seen[word]=witness
                solver.add_clause((-guard,*(-x for x in pins(ports,word))))
            solver.add_clause((-guard,))
            rows[raw]=dict(sorted(seen.items()))
    for raw,table in rows.items():
        require({w.translate(FLIP) for w in table}==set(rows[raw^FULL_INPUT_MASK]),"Projection under the two complete complementary inputs disagrees")
    return rows


def absence_reason(stage,raw,required):
    """Point to an independently sufficient set of retained laws for a failed same-input state."""
    fixed=pins(INPUTS,exact.as_word(raw,INPUTS))+pins(PORTS,required)
    offset=max(names(stage))+2
    guards=tuple(offset+i for i in range(len(stage)))
    terms=[(-g,*clause) for g,law in zip(guards,stage,strict=True) for clause in clauses((law,))]
    with Minisat22(bootstrap_with=terms) as solver:
        require(not solver.solve(assumptions=fixed+guards),"A supposedly obstructed exact word survives")
        core=set(solver.get_core())
        active=[g for g in guards if g in core]
        retained=list(dict.fromkeys(lit for lit in fixed if lit in core))
        for g in tuple(active):
            smaller=[v for v in active if v!=g]
            if not solver.solve(assumptions=retained+smaller):
                active=smaller
        for lit in tuple(retained):
            smaller=[v for v in retained if v!=lit]
            if not solver.solve(assumptions=smaller+active):
                retained=smaller
    selected=[(g-offset,stage[g-offset]) for g in active]
    with Cadical195(bootstrap_with=list(clauses(tuple(k for _,k in selected)))) as checker:
        require(not checker.solve(assumptions=retained),"The compact signed obstruction does not directly certify absence")
    return {"required_physical_tuple":required,"core_signed_literals":retained,"roster_positions_and_knots":selected}


def complete_context(before_stage,after_stage,focus):
    """Project the finite whole original domain at each registered upper stage."""
    def read(stage):
        columns=tuple(dict.fromkeys(INPUTS+PORTS))
        by_original={}
        with Minisat22(bootstrap_with=list(clauses(stage))) as solver:
            while solver.solve():
                state=model(solver)
                raw=state&FULL_INPUT_MASK
                projected=exact.as_word(state,PORTS)
                table=by_original.setdefault(raw,set())
                require(projected not in table and all(admitted(state,k) for k in stage),"The whole saved upper projection repeats or violates a law")
                table.add(projected)
                solver.add_clause(tuple(-lit for lit in pins(columns,exact.as_word(state,columns))))
        require(all({v.translate(FLIP) for v in words}==by_original[raw^FULL_INPUT_MASK] for raw,words in by_original.items()),
                "The whole original domain fails complement symmetry")
        return by_original

    before,after=map(read,(before_stage,after_stage))
    require(after.keys()<=before.keys() and all(after.get(raw,set()) == ws-{"000","111"} for raw,ws in before.items()),
            "The exact whole upper context conflicts with the local effect of a single NAE knot")
    observed=[]
    for raw,table in sorted(before.items()):
        remains=after.get(raw,set())
        if table != remains:
            withheld_signs=sorted({w[0] for w in table}-{w[0] for w in remains})
            observed.append({"original_hex":hex(raw),"in_frozen_54":raw in focus,"removed_words":sorted(table-remains),
                             "original_survives":bool(remains),"removed_holder_signs":withheld_signs})
    for raw, row in focus.items():
        require(set(row["before_396"])==before.get(raw,set()) and set(row["after_397"])==after.get(raw,set()),
                "Per-input queries disagree with the independent whole-domain projection")
    return {"feasible_complete_originals_before_after":[len(before),len(after)],
            "original_and_tuple_rows_before_after":[sum(map(len,d.values())) for d in (before,after)],
            "original_and_tuple_projection_sha256":[exact.stamp([[raw,sorted(words)] for raw,words in sorted(d.items())]) for d in (before,after)],
            "original_ids_losing_a_tuple":len(observed), "original_ids_outside_frozen_54_losing_a_tuple":sum(not a["in_frozen_54"] for a in observed),
            "entire_original_words_erased_by_397":len(before)-len(after),
            "identities_losing_any_holder_sign":sum(bool(a["removed_holder_signs"]) for a in observed),"exact_affected_inputs":observed}


def audit_upper(base,births,cohort):
    stages=[base+births[:a] for a in (AGE-1,AGE)]
    before, after=(projection(stage,cohort,PORTS) for stage in stages)
    overlaps={}
    counts=Counter()
    rows=[]
    for raw,row in cohort.items():
        sign=row["source_sign"]
        equal=str(sign)*3
        p,q=before[raw],after[raw]
        require(all(w[0]==str(sign) for w in p) and all(w[1]==str(row["original_21"]) for w in p)
                and set(q)==set(p)-{"000","111"},"An original sign regrew, or the actual upper knot changed more than the equal port words")
        if not p:
            outcome="no_longer_feasible_at_396"
        elif equal not in p:
            outcome="no_equal_triple_at_396"
        elif not q:
            outcome="equal_triple_removed_and_entire_original_erased"
        else:
            outcome="equal_triple_removed_on_surviving_original"
        if equal in p:
            overlaps[raw]=row
        counts[outcome]+=1
        prior_obstruction=None
        if outcome=="no_equal_triple_at_396":
            prior_obstruction="fixed_original_21_differs" if row["original_21"]!=sign else "no_157_agreement_in_any_completion"
        rows.append({**row,"before_396":p,"after_397":q,"outcome":outcome,"prior_equal_word_obstruction":prior_obstruction})
    source_stage=base+births[:ANCHOR]
    omitted=base+births[:ANCHOR-1]+births[ANCHOR:AGE]
    alternatives=projection(omitted,overlaps,PORTS,source=source_stage)
    restored=[]
    open_only=[]
    remained_fixed=[]
    by_input={r["original"]:r for r in rows}
    for raw,row in overlaps.items():
        sign=row["source_sign"]
        sought=str(1-sign)+str(sign)*3
        possible=alternatives[raw]
        restored_equal=sought in possible
        target=by_input[raw]
        target["omit_198_after_397_literal_four_port_words"]=possible
        target["omitted_copy_equal_restored"]=restored_equal
        if restored_equal:
            proof=possible[sought]
            actual=int(proof["actual_state_hex"],16)
            require(not admitted(actual,births[ANCHOR-1]) and admitted(actual,JOIN) and exact.as_word(actual,PORTS)==sought[0]+sought[2:],
                    "A restored copied equal word does not observe the actual upper knot or violate exactly the older removed law")
            restored.append(raw)
            target["released_copied_equal_witness"]={**proof,"physical_word":exact.as_word(actual,PORTS),
                     "copied_boundary_word":sought[1:],"violation_on_omitted_198":exact.as_word(actual,births[ANCHOR-1])}
        else:
            target["exact_obstruction_to_restored_equal"]=absence_reason(omitted,raw,sought[0]+sought[2:])
            if any(word[0]==str(1-sign) for word in possible):
                open_only.append(raw)
            else:
                remained_fixed.append(raw)
    for raw,status in by_input.items():
        comp=by_input[raw^FULL_INPUT_MASK]
        require((status["outcome"],status.get("omitted_copy_equal_restored"))==(comp["outcome"],comp.get("omitted_copy_equal_restored")),
                "Complementary originals do not agree in their 397/counterfactual classification")
    return {"counts":dict(counts),"complete_originals_surviving_before_after":[sum(bool(t) for t in arm.values()) for arm in (before,after)],
            "no_equal_triple_mechanisms":dict(Counter(r["prior_equal_word_obstruction"] for r in rows if r["prior_equal_word_obstruction"])),
            "source_words_by_bit_21_and_pre_use_acceptance":[[align,alive,n] for (align,alive),n in
                sorted(Counter((r["original_21"]==r["source_sign"],bool(r["before_396"])) for r in rows).items())],
            "equal_before_identities":list(overlaps),"released_same_input_after_omitting_only_198":restored,
            "opposite_holder_sign_without_restoring_same_equal_tuple":open_only,"no_opposite_sign_after_omitting_198":remained_fixed,
            "identities_with_same_input_restoration_and_intact_survival":[raw for raw in restored if after[raw]],
            "exact_full_anchors":[by_input[raw] for raw in ANCHORS],"signed_records":rows,
            "whole_upper_context":complete_context(*stages,by_input)}


def run(design=None):
    base,initial=old_source()
    cohort,provenance=source_cohort(base,initial)
    if design is None:
        atomic_record(HERE/"old_source_receipt.json",{"provenance":provenance,"cohort":list(cohort.values())})
        print(provenance)
        return
    git_bytes(HERE.parent/"preregistration.md",design,check_worktree=False)
    git("merge-base","--is-ancestor",TERMINAL_SEAL,design)
    births,trace=full_stream(base,initial)
    upper=audit_upper(base,births,cohort)
    receipt={"design_seal":design,"terminal_seal":TERMINAL_SEAL,"raw_history_sha256":TERMINAL_SHA,"source":provenance,
             "actual_offer_and_sponsor":trace,"ports":PORTS,"reference_copied_only_on_27_original_names":True,
             "prefix_gate_through_397":prefix_gates(base,births[:AGE],0),"result":upper}
    atomic_record(HERE/"same_input_receipt.json",receipt)
    brief={k:v for k,v in upper.items() if k not in ("signed_records","exact_full_anchors")}
    print(json.dumps(brief,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--design",help="Git seal authorizing the saved 396/397 target queries")
    run(parser.parse_args().design)
