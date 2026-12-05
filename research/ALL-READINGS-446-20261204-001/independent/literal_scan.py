"""Stop at the first literal-source release on the frozen remaining birth-446 readings."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

from pysat.solvers import Minisat22


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PRIOR_REVIEW=ROOT/"research/LOWER-446-20261204-001/independent"
sys.path.insert(0,str(PRIOR_REVIEW))
from replay_446 import (AGE,ALL,FULL_INPUT_MASK,HOLDER,MIXED,OLD_SIGNATURE,PORTS,SOURCE_USE,TERMINAL_SHA,
                        admitted,atomic_record,clauses,exact,frozen_prefix,git,git_bytes,model,names,pins,prefix_gates,require)
sys.path.pop(0)


PRIOR=ROOT/"artifacts/LOWER-446-20261204-001/LOWER-446-20261204-001-E001_starting_knots"
BASELINE_SEAL="bf89fceca2944ad22658bb967f318895b69c15c7"
PANEL_SEAL="573f28344d936e953aa0e5f204d7110954b7aad1"
BASELINE_SHA="ba9b978a76eb521039b6ae985148e05c0b13e1a2f6e22ff9924fed5923df057b"
PANEL_SHA="3888dabf5e9a3dea28c28163c3837006326f75ca404ab8c14bb6cbe92cb3df14"
RANK_ORDER_SHA="807003bbcebe0074f0fde74e361d75b50669ffa10b70a44b8ff93cc282ec51c7"


def known_ranks():
    path=PRIOR/"actual/selection.json"
    source=json.loads(git_bytes(path,BASELINE_SEAL,BASELINE_SHA))
    prior=json.loads(git_bytes(PRIOR/"actual/deletions.json",PANEL_SEAL,PANEL_SHA))
    require(source["rank"]==1 and source["eligible_count"]==301 and source["source_count"]==321
            and prior["selection"]["sha256"]==BASELINE_SHA and not prior["release_witnesses"]
            and prior["counts"]["singletons"]==33 and prior["releasing_start_indices"]==[],"The skipped rank lacks its sealed zero comparison")
    rank_path=ROOT/source["history"]["source_roster"]["path"]
    ranking=json.loads(git_bytes(rank_path,source["history"]["source_seal"],source["history"]["source_roster"]["sha256"]))
    require(ranking["anchors"]==list(OLD_SIGNATURE) and ranking["licensed_signs"]==list(OLD_SIGNATURE.values())
            and ranking["source_age"]==SOURCE_USE and ranking["holder"]==HOLDER,"The continuation switches to a different source reading")
    ranked={item["rank"]:tuple(item["pins"]) for item in ranking["ranked_minima"]}
    choices=[(r,ranked[r]) for r in source["eligible_ranks"] if r!=1]
    digest=sha256(json.dumps([rank for rank,_ in choices],separators=(",",":")).encode()).hexdigest()
    require(len(choices)==300 and choices==sorted(choices) and digest==RANK_ORDER_SHA,
            "The remaining eligible minima are incomplete or unordered")
    return choices,{"baseline_seal":BASELINE_SEAL,"baseline_sha256":BASELINE_SHA,"zero_panel_seal":PANEL_SEAL,"zero_panel_sha256":PANEL_SHA,
                    "frozen_eligible_ranks":source["eligible_ranks"],"source_roster_sha256":source["history"]["source_roster"]["sha256"],
                    "remaining_rank_order_sha256":digest}


def literal_compare(base,births,rank,support):
    """Parameterize only actual lower laws and the actual final 446 use."""
    raw_post=base+births
    raw_pre=base+births[:-1]
    source=base+births[:SOURCE_USE]
    old_names=set(names(raw_post))
    width=max(old_names)+1
    other={x:x if x in support else x+width for x in names(source)}
    source_copy=tuple(tuple(other[x] for x in law) for law in source)
    require(set(other.values()).intersection(old_names)==set(support),"A copied source shares a growing coordinate or an unpinned original")
    boundaries=(other[HOLDER],*PORTS[1:])
    first_guard=max(other.values())+2
    lower_guards=tuple(range(first_guard,first_guard+len(base)))
    join_guard=first_guard+len(base)
    pin_slots=lower_guards+(join_guard,)
    conditioned=[(-g,*formula) for g,law in zip(pin_slots,base+(births[-1],),strict=True) for formula in clauses((law,))]
    exact_formula=list(clauses(births[:-1]+source_copy))+conditioned
    both_bins=[]
    releases=[]
    cells=[]
    with Minisat22(bootstrap_with=exact_formula) as solver:
        for raw,sign in OLD_SIGNATURE.items():
            fixed=pins(support,exact.as_word(raw,support))
            prior,post=(tuple(w for w in ALL if solver.solve(assumptions=fixed+lower_guards+(flag,)+pins(boundaries,w)))
                        for flag in (-join_guard,join_guard))
            require(prior==tuple(w for w in ALL if int(w[0])==sign) and post==tuple(w for w in MIXED if int(w[0])==sign),
                    "A frozen eligible minimum fails its literal independent reference sign or conditional gate")
            for flag in (-join_guard,join_guard):
                require(not solver.solve(assumptions=fixed+lower_guards+(flag,)+pins((HOLDER,),str(1-sign))),
                        "An intact actual output disagrees with the old licensed sign")
            both_bins.append({"sign":sign,"source_original_hex":hex(raw),"before":prior,"after":post})
        for i,law in enumerate(base):
            active=tuple(-g if j==i else g for j,g in enumerate(lower_guards))+(join_guard,)
            decisions=[]
            for raw,sign in OLD_SIGNATURE.items():
                wanted=str(sign)*3
                support_word=exact.as_word(raw,support)
                fixed=pins(support,support_word)+pins(boundaries,wanted)
                yes=solver.solve(assumptions=active+fixed)
                decisions.append(yes)
                if not yes:
                    continue
                raw_model=model(solver)
                actual=raw_model&((1<<width)-1)
                reference=sum(1<<x for x in other if raw_model>>other[x]&1)
                survived=base[:i]+base[i+1:]+births
                require(all(admitted(actual,k) for k in survived) and not admitted(actual,law) and all(admitted(reference,k) for k in source)
                        and exact.as_word(actual,support)==exact.as_word(reference,support)==support_word
                        and exact.as_word(reference,(HOLDER,))+exact.as_word(actual,PORTS[1:])==wanted
                        and exact.as_word(actual,PORTS)==str(1-sign)+str(sign)*2,
                        "An actual starting-law witness fails a pins-only shared identity or another retained raw law")
                releases.append({"starting_index":i,"omitted_starting_knot":law,"source_sign":sign,"equal_copied_word":wanted,
                                 "actual_state_hex":hex(actual),"intact_397_state_hex":hex(reference),"full_actual_original_hex":hex(actual&FULL_INPUT_MASK),
                                 "literal_copy_port_order":boundaries,"physical_port_bits":exact.as_word(actual,PORTS)})
            require(decisions[0]==decisions[1],"The complete single-deletion panel loses complement symmetry")
            cells.append(decisions)
    return {"ranking_ordinal":rank,"retained_originals":support,"independent_literal_baseline":both_bins,
            "actual_before_445_sha256":exact.stamp(raw_pre),"actual_after_446_sha256":exact.stamp(raw_post),
            "intact_source_copied_397_sha256":exact.stamp(source),"release_masks_per_sign_bin":[sum(1<<i for i,row in enumerate(cells) if row[j]) for j in (0,1)],
            "actual_starting_singletons_checked":len(cells),"actual_signed_cells_checked":len(cells)*2,"releases":releases}


def run(design):
    git_bytes(HERE.parent/"preregistration.md",design,check_worktree=False)
    git("merge-base","--is-ancestor",PANEL_SEAL,design)
    choices,prior=known_ranks()
    _,base,births=frozen_prefix()
    verified=prefix_gates(base,births,0)
    canonical=exact.canonical(PORTS,MIXED)
    tried=[]
    positive=None
    for rank,support in choices:
        result=literal_compare(base,births,rank,support)
        tried.append(result)
        if result["releases"]:
            positive=rank
            break
    receipt={"design_seal":design,"history_sha256":TERMINAL_SHA,"source_history":prior,
             "original_cohort":list(OLD_SIGNATURE.items()),"selected_use":AGE,"actual_join":births[-1],
             "actual_prefix_gate_check":verified,"exact_canonical_projected_words":canonical,
             "examined_registered_ranks":[r["ranking_ordinal"] for r in tried],"first_actual_positive_rank":positive,
             "stopped_for_registered_comparator":positive is not None,
             "earlier_zero_ranks":sum(not r["releases"] for r in tried),"actual_singleton_cells_examined":sum(r["actual_signed_cells_checked"] for r in tried),
             "complete_prefix_of_scored_panels":tried}
    atomic_record(HERE/"first_physical_scan_receipt.json",receipt)
    print(json.dumps({"first_actual_positive_rank":positive,"signed_cells":receipt["actual_singleton_cells_examined"],
                      "rank_count":len(tried),"last_test":tried[-1] if positive else None},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--design",required=True)
    run(parser.parse_args().design)
