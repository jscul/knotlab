"""Independent support selection, eligibility, and single starting-law assay at birth 446."""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys

from pysat.solvers import Glucose4, Minisat22


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OLD_END=ROOT/"research/END-TO-END-156-20261204-001/independent"
OLD_BINS=ROOT/"research/USE-CONDITIONAL-30-20261204-001/independent"
sys.path[:0]=[str(OLD_END),str(OLD_BINS)]
from end_to_end import (AGE,FULL_INPUT_MASK,INPUTS,OLD_SIGNATURE,PRECURSOR_PRIMARY_SHA,PRECURSOR_SEAL,SOURCE_USE,TERMINAL_SHA,
                         admitted,atomic_record,audit_raw_to_stop,clauses,exact,frozen_prefix,git,git_bytes,model,names,pins,prefix_gates,require)
from support_census import all_qualifying_count,minimum_supports,prove_coverage
sys.path[:2]=[]


HOLDER=157
PORTS=(157,75,156)
ALL=tuple("".join(w) for w in product("01",repeat=3))
MIXED=ALL[1:-1]
COMPLEMENT=str.maketrans("01","10")


def mask(names):
    return sum(1<<name for name in names)


def project_source(stage):
    columns=INPUTS+(HOLDER,)
    table={}
    with Minisat22(bootstrap_with=list(clauses(stage))) as solver:
        while solver.solve():
            state=model(solver)
            raw,read=state&FULL_INPUT_MASK,(state>>HOLDER)&1
            values=table.setdefault(raw,{})
            require(read not in values and all(admitted(state,k) for k in stage),"A source-state projection repeats or breaks a raw knot")
            values[read]=hex(state)
            word=exact.as_word(state,columns)
            solver.add_clause(tuple(-lit for lit in pins(columns,word)))
    return table


def source_only(base,births):
    earlier,at=(project_source(base+births[:age]) for age in (SOURCE_USE-1,SOURCE_USE))
    before,sealed={},{}
    for raw,t in OLD_SIGNATURE.items():
        require(set(earlier[raw])=={0,1} and set(at[raw])=={t},"A selected fully specified original did not newly fix 157 at 397")
        before[raw]=earlier[raw]
        sealed[raw]=at[raw]
    differences=[sorted({raw^anchor for raw,states in at.items() if 1-t in states}) for anchor,t in OLD_SIGNATURE.items()]
    require(differences[0]==differences[1] and 0 not in differences[0],"The exact source wrong-sign original lists are not complementary")
    raw=differences[0]
    sparse=[]
    for difference in sorted(raw,key=lambda x:(x.bit_count(),x)):
        if not any(prior&difference==prior for prior in sparse):
            sparse.append(difference)
    complete=minimum_supports(sparse)
    seal=prove_coverage(raw,complete)
    schedules=[]
    for order in (INPUTS,tuple(reversed(INPUTS))):
        names_held=INPUTS
        steps=[]
        for name in order:
            alternative=tuple(v for v in names_held if v!=name)
            candidate=mask(alternative)
            good=all(candidate&diff for diff in raw)
            steps.append([name,good])
            if good:
                names_held=alternative
        require(names_held in complete,"Greedy original filtering does not give an actual minimal support")
        schedules.append({"order":"ascending" if order==INPUTS else "descending","supports":names_held,"steps":steps})
    ranked=list(dict.fromkeys([r["supports"] for r in schedules]+complete))
    require(set(ranked)==set(complete) and len(ranked)==len(complete),"The independent source order omits a complete admissible minimum")
    populations=[]
    for support in ranked:
        kept=mask(support)
        rows=[]
        for anchor,t in OLD_SIGNATURE.items():
            before_group=[value for raw,value in earlier.items() if (raw^anchor)&kept==0]
            after_group=[value for raw,value in at.items() if (raw^anchor)&kept==0]
            require(set().union(*(set(values) for values in before_group))=={0,1} and after_group
                    and all(set(values)=={t} for values in after_group),"A source-valid pin set lacks its two exact reference capacities")
            rows.append({"sign":t,"originals_before_397":len(before_group),"originals_at_397":len(after_group),
                         "both_157_signs_at_396":sum(len(values)==2 for values in before_group)})
        populations.append(rows)
    proof={"reference_stage_397_sha256":exact.stamp(base+births[:SOURCE_USE]),"source_signature_before_by_original":before,
           "source_signature_after_by_original":sealed,"feasible_originals_at_397":len(at),"full_original_differences":len(raw),
           "indispensable_difference_sets":sparse,"minimal_support_total":len(complete),"all_qualifying_pins":all_qualifying_count(sparse),
           "exhaustive_minimum_coverage":seal,"two_greedy_orders":schedules,"ordered_minima":ranked,"populations_in_rank_order":populations}
    return ranked,proof


def independently_score_all_minima(before,after,ordered):
    outcomes=[]
    with (Glucose4(bootstrap_with=list(clauses(before))) as left,
          Glucose4(bootstrap_with=list(clauses(after))) as right):
        for rank,support in enumerate(ordered,1):
            joint=[]
            for solver in (left,right):
                bins=[]
                for raw,t in OLD_SIGNATURE.items():
                    fixed=pins(support,exact.as_word(raw,support))
                    checked=tuple(w for w in ALL if solver.solve(assumptions=fixed+pins(PORTS,w)))
                    require(checked and all(int(w[0])==t for w in checked),"A surviving original bin lost the exact prior reference sign")
                    bins.append(checked)
                require({v.translate(COMPLEMENT) for v in bins[0]}==set(bins[1]),"The two source pins fail complement symmetry at use")
                joint.append(bins)
            pre,post=joint
            pooled=[tuple(sorted(set().union(*group))) for group in joint]
            require(pooled[1]==tuple(w for w in pooled[0] if w in MIXED),"The actual 446 law changes more than the equal ternary words")
            outcomes.append({"rank":rank,"support":support,"before_bins":pre,"after_bins":post,"before":pooled[0],"after":pooled[1],
                             "qualifies":pooled==[ALL,MIXED]})
    return outcomes


def literal_projection(stage,reference,support):
    """Share only retained original bits with the separate full 397 source."""
    width=max(names(stage))+1
    upper=tuple(x if x in support else x+width for x in range(max(names(reference))+1))
    source_copy=tuple(tuple(upper[x] for x in law) for law in reference)
    require(set(names(stage)).intersection(names(source_copy))==set(support),"The intact readout copy shares a grown or extra original distinction")
    boundary=(upper[HOLDER],*PORTS[1:])
    exposure=[]
    for original,t in OLD_SIGNATURE.items():
        fixed=pins(support,exact.as_word(original,support))
        rows={}
        with Minisat22(bootstrap_with=list(clauses(stage+source_copy))) as solver:
            while solver.solve(assumptions=fixed):
                state=model(solver)
                joined=exact.as_word(state,boundary)
                actual=state&((1<<width)-1)
                copied=sum(1<<x for x in names(reference) if state>>upper[x]&1)
                require(joined not in rows and joined==exact.as_word(actual,PORTS) and all(admitted(actual,k) for k in stage)
                        and all(admitted(copied,k) for k in reference) and (copied>>HOLDER)&1==t
                        and exact.as_word(actual,support)==exact.as_word(copied,support)==exact.as_word(original,support),
                        "The literal substituted projection disagrees with the actual stage or inherited source")
                rows[joined]={"actual_state_hex":hex(actual),"intact_source_397_state_hex":hex(copied)}
                solver.add_clause(tuple(-lit for lit in pins(boundary,joined)))
        exposure.append(dict(sorted(rows.items())))
    return exposure


def actual_singles(base,births,chosen):
    require(chosen["qualifies"],"A starting-law withdrawal had no eligible same-reading upper use")
    support=chosen["support"]
    pre,post=base+births[:-1],base+births
    reference=base+births[:SOURCE_USE]
    before,after=(literal_projection(stage,reference,support) for stage in (pre,post))
    require([tuple(row) for row in before]==chosen["before_bins"] and [tuple(row) for row in after]==chosen["after_bins"],
            "The eligible literal copy does not give exactly the independent actual bins")
    width=max(names(post))+1
    guards=tuple(range(width+1,width+1+len(base)))
    formula=list(clauses(births))+[(-g,*term) for g,law in zip(guards,base,strict=True) for term in clauses((law,))]
    all_dropped=[]
    raw_new=[]
    with Glucose4(bootstrap_with=formula) as current:
        for i,law in enumerate(base):
            chosen_guards=tuple(-g if j==i else g for j,g in enumerate(guards))
            row=[]
            for (raw,t),copies in zip(OLD_SIGNATURE.items(),before,strict=True):
                target=str(t)*3
                fixed=pins(support,exact.as_word(raw,support))+pins(PORTS[1:],str(t)*2)
                if not current.solve(assumptions=chosen_guards+fixed):
                    row.append({"equal_copied_word":target,"released":False})
                    continue
                state=model(current)&((1<<width)-1)
                surviving=base[:i]+base[i+1:]+births
                source=int(copies[target]["intact_source_397_state_hex"],16)
                require(not admitted(state,law) and all(admitted(state,k) for k in surviving) and (state>>HOLDER)&1==1-t
                        and exact.as_word(state,PORTS[1:])==str(t)*2 and exact.as_word(state,support)==exact.as_word(source,support)==exact.as_word(raw,support)
                        and all(admitted(source,k) for k in reference),"An omitted-law witness breaks another starting law or a copied/actual held value")
                row.append({"equal_copied_word":target,"released":True,"actual_state_hex":hex(state),"reference_state_hex":hex(source),
                            "physical_word":exact.as_word(state,PORTS),"literal_violated_starting_law":law,"original_input_hex":hex(state&FULL_INPUT_MASK)})
            require(row[0]["released"]==row[1]["released"],"The single starting-law release fails to complement on the saved bins")
            full_table=[sorted(set(existing)|({r["equal_copied_word"]} if r["released"] else set())) for existing,r in zip(chosen["after_bins"],row,strict=True)]
            all_dropped.append({"zero_based_starting_law":i,"starting_law":law,"signed_checks":row,"exclusive_pinned_word_tables_after_drop":full_table})
            kept=base[:i]+base[i+1:]+births
            raw_bins=[]
            for raw,t in OLD_SIGNATURE.items():
                fixed=chosen_guards+pins(support,exact.as_word(raw,support))
                restored={}
                for word in ("000","111"):
                    if current.solve(assumptions=fixed+pins(law,word)):
                        state=model(current)&((1<<width)-1)
                        require(not admitted(state,law) and all(admitted(state,k) for k in kept)
                                and exact.as_word(state,support)==exact.as_word(raw,support),"An admitted raw completion does not witness the sole starting omission")
                        restored[word]={"actual_state_hex":hex(state),"physical_157":(state>>HOLDER)&1,"full_original_word_hex":hex(state&FULL_INPUT_MASK)}
                possible=current.solve(assumptions=fixed+pins((HOLDER,),str(1-t)))
                raw_bins.append({"source_sign":t,"raw_new_states_by_omitted_law_word":restored,"opposite_physical_157_exists":possible})
            require({w.translate(COMPLEMENT) for w in raw_bins[0]["raw_new_states_by_omitted_law_word"]}==set(raw_bins[1]["raw_new_states_by_omitted_law_word"])
                    and raw_bins[0]["opposite_physical_157_exists"]==raw_bins[1]["opposite_physical_157_exists"],"The extra raw completion census fails literal complementation")
            raw_new.append({"zero_based_starting_law":i,"bins":raw_bins})
    return {"cut":support,"rank":chosen["rank"],"all_33_starting_laws":all_dropped,
            "releasing_starting_laws":[r["zero_based_starting_law"] for r in all_dropped if r["signed_checks"][0]["released"]],
            "indices_with_any_new_raw_state":[r["zero_based_starting_law"] for r in raw_new if r["bins"][0]["raw_new_states_by_omitted_law_word"]],
            "indices_with_opposite_physical_157":[r["zero_based_starting_law"] for r in raw_new if r["bins"][0]["opposite_physical_157_exists"]],
            "all_33_exact_raw_state_change_cells":raw_new,
            "literal_independent_reference_before":before,"literal_independent_reference_after":after,
            "canonical":exact.canonical(PORTS,MIXED)}


def run(design,source_only_phase,ranked_record=None,rank_seal=None,rank_field="ranked_minimal_masks",baseline=None,baseline_seal=None):
    git_bytes(HERE.parent/"preregistration.md",design,check_worktree=False)
    git("merge-base","--is-ancestor",PRECURSOR_SEAL,design)
    archive,base,births=frozen_prefix()
    ranked,source=source_only(base,births)
    receipt={"design_seal":design,"precursor_446_sha256":PRECURSOR_PRIMARY_SHA,"raw_history_sha256":TERMINAL_SHA,"source_sealed_minimums":source}
    if source_only_phase:
        atomic_record(HERE/"source_only_receipt.json",receipt)
        print(json.dumps({k:v for k,v in source.items() if k not in ("source_signature_before_by_original","source_signature_after_by_original","ordered_minima","two_greedy_orders","populations_in_rank_order")},indent=2))
        return
    require(ranked_record is not None and rank_seal is not None,"An independently authorized upper read needs the frozen source order")
    git("merge-base","--is-ancestor",design,rank_seal)
    candidate=json.loads(git_bytes(ranked_record,rank_seal))
    reported=candidate[rank_field]
    ranking=[tuple(x for x in INPUTS if row>>x&1) if isinstance(row,int) else tuple(row["pins"] if isinstance(row,dict) else row) for row in reported]
    require(ranking==ranked and candidate["minimal_source_support_count"]==len(ranked)
            and candidate["all_source_valid_supports"]==source["all_qualifying_pins"],"The independently exact source selection differs from the first frozen producer order")
    for i,(issued,population) in enumerate(zip(reported,source["populations_in_rank_order"],strict=True),1):
        sources=[{"396":r["originals_before_397"],"397":r["originals_at_397"],"both_157_signs_at_396":r["both_157_signs_at_396"]} for r in population]
        require(issued["rank"]==i and issued["mask"]==mask(ranking[i-1]) and issued["source_populations"]==sources,
                "A frozen rank has a differing pair of exact source populations")
    receipt["upper_authority_source_seal"]={"revision":rank_seal,"path":str(ranked_record)}
    pre,post=base+births[:-1],base+births
    results=independently_score_all_minima(pre,post,ranked)
    chosen=next((row for row in results if row["qualifies"]),None)
    raw_clock=audit_raw_to_stop(archive,base,births)
    final=raw_clock["actual_accepted_use_clocks"][-1]
    require(final["birth"]==AGE and final["first_held_sponsor"]==(351,(75,104,157))
            and final["raw_row"][2]==[75,157],"The accepted upper use has a differing recorded sponsor")
    raw=independently_score_all_minima(pre,post,[INPUTS])[0]
    reference=base+births[:SOURCE_USE]
    greedy=[]
    for support in dict.fromkeys(r["supports"] for r in source["two_greedy_orders"]):
        before,after=(literal_projection(stage,reference,support) for stage in (pre,post))
        intended=next(r for r in results if r["support"]==support)
        require([tuple(r) for r in before]==intended["before_bins"] and [tuple(r) for r in after]==intended["after_bins"],"A greedy bin differs under literal 397 copy")
        greedy.append({"support":support,"literal_397_copy_before":before,"literal_397_copy_after":after})
    classes=Counter((row["before"],row["after"]) for row in results)
    receipt.update({"all_eligible_minimum_count":sum(row["qualifies"] for row in results),"same_source_minimum_replay":results,
                    "composition_classes":[[a,b,n] for (a,b),n in sorted(classes.items())],"rank_first_qualifier":chosen,
                    "full_original_winners_445_446":raw,"proof_literal_source_copy_two_greedy_ends":greedy,
                    "actual_prefix_gate":prefix_gates(base,births,0),"actual_chronology":raw_clock,
                    "selected_reference_projection_knotlab":exact.canonical(PORTS,MIXED) if chosen else None,"actual_starting_single_tests":None})
    if baseline is not None:
        git("merge-base","--is-ancestor",rank_seal,baseline_seal)
        declared=json.loads(git_bytes(baseline,baseline_seal))
        accepted=declared["selected_baseline"]
        require(chosen is not None and accepted["rank"]==chosen["rank"] and tuple(accepted["support"])==chosen["support"]
                and declared["eligible_ranks"]==[row["rank"] for row in results if row["qualifies"]]
                and exact.raw_knots(declared["base"])==base and exact.raw_knots(declared["births"])==births
                and [tuple(row["words"]) for row in accepted["before"]]==chosen["before_bins"]
                and [tuple(row["words"]) for row in accepted["after"]]==chosen["after_bins"],
                "The sealed upper baseline does not authorize the independently selected single-law comparison")
        receipt["deletion_authority"]={"revision":baseline_seal,"path":str(baseline)}
        receipt["actual_starting_single_tests"]=actual_singles(base,births,chosen)
    atomic_record(HERE/"observed_receipt.json",receipt)
    print(json.dumps({"complete_source_minima":len(ranked),"number_eligible":receipt["all_eligible_minimum_count"],"first":chosen,"composition_classes":receipt["composition_classes"],
                      "actual_releases":None if receipt["actual_starting_single_tests"] is None else receipt["actual_starting_single_tests"]["releasing_starting_laws"]},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--design",required=True)
    parser.add_argument("--source-only",action="store_true")
    parser.add_argument("--ranked-record",type=Path)
    parser.add_argument("--rank-seal")
    parser.add_argument("--rank-field",default="ranked_minimal_masks")
    parser.add_argument("--baseline-record",type=Path)
    parser.add_argument("--baseline-seal")
    args=parser.parse_args()
    require((args.ranked_record is None)==(args.rank_seal is None),"Supply both the exact frozen support record and its seal")
    require((args.baseline_record is None)==(args.baseline_seal is None),"Supply both the frozen eligible baseline and its seal for deletions")
    run(args.design,args.source_only,args.ranked_record.resolve() if args.ranked_record is not None else None,args.rank_seal,args.rank_field,
        args.baseline_record.resolve() if args.baseline_record is not None else None,args.baseline_seal)
