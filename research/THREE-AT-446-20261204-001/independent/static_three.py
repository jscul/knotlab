"""Literal independent tables for the fixed three-starting-knot test at birth 446."""

import argparse
from itertools import product
import json
from pathlib import Path
import sys

from pysat.solvers import Kissat404, Lingeling


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PRIOR=ROOT/"research/ALL-READINGS-446-20261204-001/independent"
sys.path.insert(0,str(PRIOR))
from issued_actual import ACTUAL, ACTUAL_SEAL, FAMILY as PRIOR_EVIDENCE, issued, verify_release, within
from literal_scan import (AGE, ALL, FULL_INPUT_MASK, HOLDER, MIXED, OLD_SIGNATURE, PORTS, SOURCE_USE,
                          admitted, atomic_record, clauses, exact, frozen_prefix, git, git_bytes, names, pins, require)
sys.path.pop(0)


PRIOR_SEAL="375dd9248b02275347364621ba2646ea0e8f7ea6"
PINS=(0,9,10,11)
THREE=(1,4,7)
FOUR=(1,2,4,7)
ALL_FOUR=tuple("".join(w) for w in product("01",repeat=4))
STUDY=HERE.parent/"preregistration.md"


def satisfying_state(solver):
    return sum(1<<(lit-1) for lit in solver.get_model() if lit>0)


def archive():
    """Replay only our immutable lower-bound witnesses, not a new three-law outcome."""
    git("merge-base","--is-ancestor",ACTUAL_SEAL,PRIOR_SEAL)
    _,base,births=frozen_prefix()
    reference=base+births[:SOURCE_USE]
    manifest={}
    selected=issued(ACTUAL/"rank-0003/selection.json",ACTUAL_SEAL,manifest)
    panel=issued(ACTUAL/"rank-0003/deletions.json",ACTUAL_SEAL,manifest)
    proof=issued(PRIOR_EVIDENCE/"source_and_use.json",PRIOR_SEAL,manifest)
    require(len(base)==33 and len(births)==446 and births[396]==(21,30,157) and births[445]==(75,156,157)
            and exact.raw_knots(selected["base"])==base and exact.raw_knots(selected["births"])==births
            and selected["rank"]==panel["rank"]==3 and tuple(selected["support"])==tuple(panel["support"])==tuple(proof["support"])==PINS
            and selected["anchors"]==list(OLD_SIGNATURE)==[0x003e73f,0x7fc18c0] and selected["licensed_signs"]==list(OLD_SIGNATURE.values())==[1,0]
            and (selected["anchors"][0]^selected["anchors"][1])==FULL_INPUT_MASK
            and exact.stamp(reference)==selected["source_stage_sha256"] and exact.stamp(base+births)==selected["complete_stage_sha256"],
            "The fixed support, anchor ordering, source or actual roster changed")
    lower=[]
    for record in panel["release_witnesses"]:
        checked=verify_release(record,base,births,reference,PINS)
        i,t=checked["starting_index"],checked["sign"]
        require(record in selected["actual_witnesses"] and i in THREE,"A necessary starting knot has no originally issued single-withdrawal witness")
        earlier=base[:i]+base[i+1:]+births[:SOURCE_USE]
        physical=int(record["actual_state_hex"],16)&((1<<(max(names(earlier))+1))-1)
        require(within(physical,names(earlier),earlier) and (physical>>HOLDER)&1==1-t and exact.as_word(physical,PINS)==record["support_word"],
                "The same released state fails to project to an opposite physical holder at the earlier source")
        lower.append({"index":i,"licensed_sign":t,"returned_equal_word":record["equal_word"],
                      "verified_actual_state_hex":record["actual_state_hex"],"verified_reference_state_hex":record["reference_state_hex"],
                      "same_witness_restricted_to_actual_397_hex":hex(physical),"opposite_physical_holder_at_397":1-t})
    require(len(lower)==6 and {(row["index"],row["licensed_sign"]) for row in lower}==set(product(THREE,(0,1)))
            and tuple(panel["releasing_start_indices"])==tuple(proof["common_starting_indices"])==THREE,
            "There are not exactly two issued complement witnesses for each of the three necessary original knots")
    short,long=proof["sufficient_source_subsets"]
    require(short["order"]=="descending" and tuple(short["starting_indices"])==FOUR and short["law_count"]==14
            and sorted(set(short["starting_indices"])&set(long["starting_indices"]))==list(THREE),
            "The fixed four-knot control does not contain the archived sufficient starting set")
    four_source=tuple(base[i] for i in short["starting_indices"])+tuple(births[j-1] for j in short["grown_births"])
    return base,births,reference,manifest,lower,four_source


def unit_conflict(formula,assumptions=()):
    """Test one RUP addition by direct unit propagation."""
    assignment=set(assumptions)
    if any(-literal in assignment for literal in assignment):
        return True
    pending=list(formula)
    while True:
        still=[]
        units=set()
        for clause in pending:
            if assignment.intersection(clause):
                continue
            rest=tuple(lit for lit in clause if -lit not in assignment)
            if not rest:
                return True
            if len(rest)==1:
                units.add(rest[0])
            else:
                still.append(rest)
        if any(-literal in units for literal in units):
            return True
        if not units:
            return False
        assignment.update(units)
        pending=still


def checked_unsat(formula):
    """Certify a decisive negative independently of Kissat's non-proof answer."""
    digest=exact.stamp(formula)
    if unit_conflict(formula):
        return {"method":"direct_unit_propagation","formula_sha256":digest}
    with Lingeling(bootstrap_with=formula,with_proof=True) as second:
        require(not second.solve(),"Kissat's decisive negative has a satisfying assignment under Lingeling")
        steps=second.get_proof() or []
    roster=set(frozenset(c) for c in formula)
    additions=deletions=0
    for step in steps:
        items=step.split()
        require(items and items[-1]=="0","Malformed Lingeling proof step")
        delete=items[0]=="d"
        clause=frozenset(map(int,items[1:-1] if delete else items[:-1]))
        if delete:
            roster.discard(clause)
            deletions+=1
            continue
        if not unit_conflict(roster,(-lit for lit in clause)):
            return {"method":"independent_Lingeling_unsat_RUP_not_checked","formula_sha256":digest,
                    "reason":"A proof step is outside the independent RUP check","proof_prefix_length":additions+deletions}
        roster.add(clause)
        additions+=1
        if not clause:
            return {"method":"Lingeling_DRUP_checked_by_unit_propagation","formula_sha256":digest,"proof_sha256":exact.stamp(steps),
                    "additions_through_empty":additions,"deletions_through_empty":deletions}
    return {"method":"independent_Lingeling_unsat_RUP_not_checked","formula_sha256":digest,"reason":"proof omitted empty clause"}


def solve(formula,held=(),prove=False):
    formula=tuple(formula)+tuple((v,) for v in held)
    with Kissat404(bootstrap_with=formula) as solver:
        if solver.solve():
            state=satisfying_state(solver)
            require(all(any(((state>>(abs(v)-1))&1)==(v>0) for v in c) for c in formula),"A fresh reopened query produced an invalid full model")
            return {"state_hex":hex(state)}
    return {"unsat":checked_unsat(formula) if prove else None}


def sign_table(stage,stage_kept,phase):
    result=[]
    terms=tuple(clauses(stage))
    for anchor,signed in OLD_SIGNATURE.items():
        support_word=exact.as_word(anchor,PINS)
        held=pins(PINS,support_word)
        table={}
        for bit in (0,1):
            row=solve(terms,held+pins((HOLDER,),str(bit)),prove=True)
            if "state_hex" in row:
                state=int(row["state_hex"],16)
                require(within(state,names(stage),stage) and exact.as_word(state,PINS)==support_word and (state>>HOLDER)&1==bit,
                        "The independently read physical source changes its signed pins")
            table[str(bit)]=row
        admitted_bits=[int(bit) for bit,row in table.items() if "state_hex" in row]
        require(signed in admitted_bits,"A starting-law subtraction lost an intact physical source witness")
        result.append({"anchor_hex":hex(anchor),"pinned_word":support_word,"reference_sign":signed,"physical_157_values":admitted_bits,"states_or_proofs":table})
    return {"starting_knot_indices":stage_kept,"phase_birth":phase,"raw_stage_sha256":exact.stamp(stage),"bins":result}


def joined_relation(current,reference,phase):
    known=set(names(current))
    ref_vars=names(reference)
    raw_old_width=max(known)+1
    other={x:x if x in PINS else x+raw_old_width for x in ref_vars}
    copied=tuple(tuple(other[x] for x in law) for law in reference)
    require(set(other.values()).intersection(known)==set(PINS) and len(other)==len(set(other.values())),
            "The literal intact reference has shared an unpinned original or a grown distinction")
    ref_holder=other[HOLDER]
    exposed=(HOLDER,ref_holder,*PORTS[1:])
    results=[]
    raw_formula=tuple(clauses(current))
    formulas=raw_formula+tuple(clauses(copied))
    for anchor,t in OLD_SIGNATURE.items():
        bin_word=exact.as_word(anchor,PINS)
        held=pins(PINS,bin_word)
        cells={}
        for joint in ALL_FOUR:
            equal_candidate=(joint[1:]==str(t)*3 and phase==AGE)
            row=solve(formulas,held+pins(exposed,joint),prove=equal_candidate)
            if "state_hex" in row:
                both=int(row["state_hex"],16)
                raw=both&((1<<raw_old_width)-1)
                source=sum(1<<x for x,new in other.items() if (both>>new)&1)
                require(within(raw,known,current) and within(source,ref_vars,reference)
                        and exact.as_word(raw,PINS)==exact.as_word(source,PINS)==bin_word and (source>>HOLDER)&1==t
                        and exact.as_word(raw,(HOLDER,))+exact.as_word(source,(HOLDER,))+exact.as_word(raw,PORTS[1:])==joint,
                        "The literal co-witness changes a retained law, source sign, shared pin or actual partner")
                row={"actual_state_hex":hex(raw),"separate_397_reference_state_hex":hex(source),"complete_actual_original_hex":hex(raw&FULL_INPUT_MASK)}
            cells[joint]=row
        present={w for w,r in cells.items() if "actual_state_hex" in r}
        physical=sorted({w[0]+w[2:] for w in present})
        substituted=sorted({w[1:] for w in present})
        expected=[w for w in (ALL if phase==AGE-1 else MIXED) if int(w[0])==t]
        require(set(expected)<=set(substituted)<=set(expected)|{str(t)*3},"The comparison lost an intact opportunity or gained a wrong-sign readout")
        results.append({"anchor_hex":hex(anchor),"signed_397_reading":t,"pinned_word":bin_word,"physical_words":physical,
                        "literal_four_bit_words":sorted(present),"substituted_words":substituted,"four_bit_cells":cells})
    require({w.translate(str.maketrans("01","10")) for w in results[0]["literal_four_bit_words"]}==set(results[1]["literal_four_bit_words"]),
            "The signed joined projection fails the exact complementation control")
    unconditioned=[w for w in ALL if "state_hex" in solve(raw_formula,pins(PORTS,w))]
    return {"absolute_birth":phase,"ordered_actual_stage_sha256":exact.stamp(current),"ordered_intact_reference_sha256":exact.stamp(reference),
            "exact_shared_names":sorted(set(other.values())&known),"raw_holder":HOLDER,"independently_named_reference_holder":ref_holder,
            "actual_partners":PORTS[1:],"unconditioned_physical_words":unconditioned,"bins":results,
            "pooled_substituted_words":sorted({w for r in results for w in r["substituted_words"]})}


def compare(base,births,reference,kept):
    lower=tuple(base[i] for i in kept)
    require(len(lower)==len(set(kept)) and set(births).isdisjoint(lower) and names(lower+births)==names(base+births),
            "The fixed lower deletion loses a held raw name, alters the accepted growth or repeats a knot")
    source_before=sign_table(lower+births[:SOURCE_USE-1],kept,SOURCE_USE-1)
    source_final=sign_table(lower+births[:SOURCE_USE],kept,SOURCE_USE)
    require([r["physical_157_values"] for r in source_before["bins"]]==[[0,1],[0,1]],"A fixed before-source comparison loses original openness")
    prior,post=(joined_relation(lower+births[:j],reference,j) for j in (AGE-1,AGE))
    require(prior["pooled_substituted_words"]==list(ALL) and prior["unconditioned_physical_words"]==list(ALL)
            and post["unconditioned_physical_words"]==list(MIXED),"The fixed cut loses the raw opportunity or final unconditional knot")
    binding=post["pooled_substituted_words"]==list(MIXED)
    return {"starting_knots":[[i,base[i]] for i in kept],"same_source_reading":source_final,"source_before_last_knot":source_before,
            "opportunity_before_446":prior,"literal_post_446":post,"rank_three_reading_remains_a_knot":binding}


def explain_release_states(result,base,births,kept):
    stage=tuple(base[i] for i in kept)+births[:SOURCE_USE]
    checked=[]
    for row in result["literal_post_446"]["bins"]:
        t=row["signed_397_reading"]
        for word,cell in row["four_bit_cells"].items():
            if word[1:]!=str(t)*3 or "actual_state_hex" not in cell:
                continue
            state=int(cell["actual_state_hex"],16)
            original=state&FULL_INPUT_MASK
            full_pins=pins(tuple(range(27)),exact.as_word(original,tuple(range(27))))
            resolved=[bit for bit in (0,1) if "state_hex" in solve(tuple(clauses(stage)),full_pins+pins((HOLDER,),str(bit)),prove=True)]
            broken=[i for i,law in enumerate(base) if not admitted(state,law)]
            require(broken and not set(kept)&set(broken) and 1-t in resolved and word[0]==str(1-t),"A reopened equal state fails its one exact earlier original or violates a kept lower knot")
            checked.append({"reference_sign":t,"literal_four_bit_word":word,"actual_state_hex":hex(state),
                            "complete_actual_original_hex":hex(original),"physical_157_at_397_same_original":resolved,
                            "violated_omitted_starting_indices":broken})
    return checked


def run(freeze):
    git_bytes(STUDY,freeze)
    git("merge-base","--is-ancestor",PRIOR_SEAL,freeze)
    base,births,reference,files,necessary,four_proof=archive()
    received=[len(reference),len(births)]
    require(received==[430,446],"The immutable reference or actual chronology was extended or truncated")
    four_sufficient=sign_table(four_proof,FOUR,SOURCE_USE)
    require([r["physical_157_values"] for r in four_sufficient["bins"]]==[[1],[0]],"The named raw four-knot subproof does not force the old reading")
    old,three,four=(compare(base,births,reference,choice) for choice in (tuple(range(len(base))),THREE,FOUR))
    same_reading=lambda table:[r["physical_157_values"] for r in table["same_source_reading"]["bins"]]==[[1],[0]]
    require(all(two["rank_three_reading_remains_a_knot"] and same_reading(two) for two in (old,four)),
            "The intact or named four-knot control misses the original source or binding")
    minimums={"source_397":3 if same_reading(three) else 4,"substituted_binding_446":3 if three["rank_three_reading_remains_a_knot"] else 4}
    receipt={"frozen_design":freeze,"prior_source_seal":PRIOR_SEAL,"prior_files":files,"pins":PINS,
             "chronological_births_retained":len(births),"ordered_original_anchors_and_licensed_signs":list(OLD_SIGNATURE.items()),
             "observed_join":births[-1],"literal_word_order":["physical_157","intact_copied_157","actual_75","actual_156"],
             "global_necessary_starting_knots":THREE,"six_monotone_single_cut_certificates":necessary,
             "fixed_four_starting_knots":FOUR,"four_subproof":four_sufficient,"intact":old,"three":three,"four":four,
             "three_released_equal_word_explanations":explain_release_states(three,base,births,THREE),
             "scoped_minima":minimums,"unique_minimum_proved":{name:m==3 for name,m in minimums.items()},
             "scope":"All starting-law subsets with the same physical grown laws, final knot, retained original pins and independent intact-397 reference."}
    atomic_record(HERE/"actual_replay.json",receipt)
    print(json.dumps({"minima":minimums,"unique_minimum":receipt["unique_minimum_proved"],
                      "three_physical_source_397":[r["physical_157_values"] for r in three["same_source_reading"]["bins"]],
                      "three_reading_445":[r["substituted_words"] for r in three["opportunity_before_446"]["bins"]],
                      "three_reading_446":[r["substituted_words"] for r in three["literal_post_446"]["bins"]]},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze",required=True)
    run(parser.parse_args().freeze)
