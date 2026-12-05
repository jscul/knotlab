"""Independently verify a two-bin determination and its actual later conditional use."""

import argparse
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
import sys

from pysat.solvers import Glucose4


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FOLLOW = ROOT / "research/FOLLOW-HOLDER-30-20261204-001/independent"
sys.path.insert(0,str(FOLLOW))
from companion_reading import TERMINAL_SEAL, TERMINAL_SHA
from issued import TERMINAL
from replay_core import (ANCHOR, FOLLOWUP_SEAL, FOLLOWUP_SHA, FULL_INPUT_MASK, HOLDER, INPUTS, OLD_ARTIFACT,
                         admitted, atomic_record, clauses, exact, git, git_bytes, model, names, pins, prefix_gates, ref, require)
sys.path.pop(0)


USE = 348
JOIN = (30,44,74)
TARGETS = (0x003a53f, 0x7fc5ac0)
ALL = tuple("".join(bits) for bits in product("01",repeat=3))
MIXED = tuple(w for w in ALL if w not in ("000","111"))


def source():
    initial = json.loads(git_bytes(OLD_ARTIFACT / "replication/followup.json", FOLLOWUP_SEAL, FOLLOWUP_SHA))
    terminal = json.loads(git_bytes(TERMINAL, TERMINAL_SEAL, TERMINAL_SHA))
    base, births = exact.raw_knots(terminal["base"]), exact.raw_knots(terminal["births"])
    require(base == exact.raw_knots(initial["base"]) and births[:ANCHOR] == exact.raw_knots(initial["births"])
            and len(base) == 33 and len(births) == 798 and births[USE-1] == JOIN and TARGETS[0] ^ TARGETS[1] == FULL_INPUT_MASK,
            "The selected old determination and later incidence do not belong to the same ordered 33-knot archive")
    earlier = base + births[:USE-1]
    require(not any(HOLDER in law for law in births[ANCHOR:USE-1]) and set(JOIN) <= set(names(earlier)),
            "The supposed first later incidence skips a law or introduces an unheld name")
    offers = ref(terminal["phase_trace"], TERMINAL_SEAL)["rows"]
    step = [r for r in offers if r[1] == USE and r[5] == "accepted"]
    require(step == [[1287,USE,[30,44],74,list(JOIN),"accepted","word_scan"]]
            and any(set(step[0][2]) <= set(law) for law in earlier),
            "A different recorded draw or unsupported pair was supplied as the actual use")
    return base,births,step[0]


def read_mask(solver, support, original):
    fixed = pins(support,exact.as_word(original,support))
    return sum(1 << sign for sign in (0,1) if solver.solve(assumptions=fixed + pins((HOLDER,),str(sign))))


def both_masks(solver, support):
    masks = [read_mask(solver,support,w) for w in TARGETS]
    require(masks[1] == (masks[0] >> 1) + 2 * (masks[0] & 1), "The two complementary words must have complementary signs")
    return masks


def greedy(base, births):
    """Select exclusively against the signed effect at birth 198."""
    before, after = (base + births[:i] for i in (ANCHOR-1,ANCHOR))
    schedules = []
    with (Glucose4(bootstrap_with=list(clauses(before))) as open_solver,
          Glucose4(bootstrap_with=list(clauses(after))) as fixed_solver):
        require(both_masks(open_solver,INPUTS) == [3,3] and both_masks(fixed_solver,INPUTS) == [1,2],
                "The original intact witnesses do not show the stated two-way determination at 198")
        for order in (INPUTS,tuple(reversed(INPUTS))):
            keep = INPUTS
            steps = []
            for name in order:
                candidate = tuple(x for x in keep if x != name)
                before_mask = both_masks(open_solver,candidate)
                after_mask = both_masks(fixed_solver,candidate)
                require(before_mask == [3,3] and after_mask in ([1,2],[3,3]), "Greedy broadening erased an intact feasible sign")
                accepted = after_mask == [1,2]
                steps.append({"removed_name":name,"prior_masks":before_mask,"later_masks":after_mask,"dropped":accepted})
                if accepted:
                    keep = candidate
            necessary = {}
            for name in keep:
                narrower_pins = tuple(x for x in keep if x != name)
                scenarios = []
                for b, raw in enumerate(TARGETS):
                    reduced = pins(narrower_pins,exact.as_word(raw,narrower_pins))
                    losing = str(1-b)
                    require(fixed_solver.solve(assumptions=reduced + pins((HOLDER,),losing)), "An allegedly necessary retained original name is redundant")
                    state = model(fixed_solver)
                    require(state & (1 << name) != raw & (1 << name) and all(admitted(state, law) for law in after),
                            "The opposite-sign minimality witness fails the residual pin or an intact original law")
                    scenarios.append(hex(state))
                necessary[name] = scenarios
            require(keep and both_masks(fixed_solver,keep) == [1,2], "The preserved two-bin signed relation is no longer functional or nonconstant")
            schedules.append({"order": "ascending" if order == INPUTS else "descending", "support":keep,"steps":steps,"minimality_witnesses":necessary})
    return schedules


def project(solver, stage, support=(), original=0):
    """Enumerate projected actual join words without scanning the eight candidate pins."""
    fixed = pins(support,exact.as_word(original,support))
    rows = {}
    while solver.solve(assumptions=fixed):
        state = model(solver)
        word = exact.as_word(state,JOIN)
        require(word not in rows and exact.as_word(state,support) == exact.as_word(original,support)
                and all(admitted(state, law) for law in stage), "A projected join word has a repeated or invalid state")
        rows[word] = hex(state)
        solver.add_clause(tuple(-x for x in pins(JOIN,word)))
    return dict(sorted(rows.items()))


def observe(stage, support):
    by_bin = []
    for raw in TARGETS:
        with Glucose4(bootstrap_with=list(clauses(stage))) as solver:
            by_bin.append(project(solver,stage,support,raw))
    require(set(by_bin[1]) == {w.translate(str.maketrans("01","10")) for w in by_bin[0]},
            "Reduced-bin word sets do not respect global bit complement")
    for b, table in enumerate(by_bin):
        require(table and {row[0] for row in table} == {str(b)}, "An original bin vanished or lost its inherited value before reuse")
    return by_bin


def copied_projection(stage, source_stage, support):
    """Eliminate a literal private copy of source birth 198 by exact boundary blockers."""
    width = max(names(stage)) + 1
    source_names = names(source_stage)
    mapping = {x:x if x in support else x+width for x in source_names}
    private_source = tuple(tuple(mapping[x] for x in law) for law in source_stage)
    require(set(mapping.values()) & set(names(stage)) == set(support), "The intact old reading shares a name beyond the actual source pins")
    ports = (mapping[HOLDER],*JOIN[1:])
    rows = []
    for raw in TARGETS:
        fixed = pins(support,exact.as_word(raw,support))
        bin_rows = {}
        with Glucose4(bootstrap_with=list(clauses(stage+private_source))) as solver:
            while solver.solve(assumptions=fixed):
                state = model(solver)
                word = exact.as_word(state,ports)
                actual_state = state & ((1 << width) - 1)
                copied = sum(1 << x for x in source_names if state >> mapping[x] & 1)
                require(word not in bin_rows and word == exact.as_word(actual_state,JOIN) and
                        all(admitted(actual_state,law) for law in stage) and all(admitted(copied,law) for law in source_stage)
                        and exact.as_word(copied,support) == exact.as_word(actual_state,support) == exact.as_word(raw,support),
                        "The literal substituted projection fails the copied sign, shared input or retained law")
                bin_rows[word] = {"actual_state_hex":hex(actual_state),"literal_intact_198_source_state_hex":hex(copied)}
                solver.add_clause(tuple(-x for x in pins(ports,word)))
        rows.append(dict(sorted(bin_rows.items())))
    return rows


def test_all_selected(before,after,ordered):
    """Exact separate signed SAT checks on every admitted broadest bin."""
    rows = []
    complement = str.maketrans("01","10")
    with (Glucose4(bootstrap_with=list(clauses(before))) as pre,
          Glucose4(bootstrap_with=list(clauses(after))) as post):
        for order,support in enumerate(ordered):
            earlier, later = [], []
            for raw in TARGETS:
                bin_pins = pins(support,exact.as_word(raw,support))
                earlier.append(tuple(w for w in ALL if pre.solve(assumptions=bin_pins+pins(JOIN,w))))
                later.append(tuple(w for w in ALL if post.solve(assumptions=bin_pins+pins(JOIN,w))))
            old, new = (tuple(sorted(set().union(*each))) for each in (earlier,later))
            require(all(bin_words and all(w[0] == str(b) for w in bin_words) for b,bin_words in enumerate(earlier))
                    and tuple(sorted(w.translate(complement) for w in earlier[0])) == earlier[1]
                    and tuple(sorted(w.translate(complement) for w in later[0])) == later[1]
                    and new == tuple(w for w in old if w in MIXED), "An admissible bin lost its prior output role or does not follow the actual observed join")
            rows.append({"index":order,"support":support,"before":old,"after":new,"eligible":old==ALL})
    counts = Counter((r["before"],r["after"]) for r in rows)
    return {"tested":len(rows),"eligible":sum(r["eligible"] for r in rows),"first_eligible":next((r for r in rows if r["eligible"]),None),
            "32_signed_sat_queries_per_support":32*len(rows),"rows":rows,
            "projection_class_counts":[{"before":a,"after":b,"supports":n} for (a,b),n in sorted(counts.items())]}


def compact_obstruction(stage, support, missing):
    """Return a small inclusion-minimal intact law certificate for one missing word."""
    b = int(missing[0])
    fixed = pins(support,exact.as_word(TARGETS[b],support)) + pins(JOIN,missing)
    # Assumptions on positive law switches enable an incremental unsat-core extraction.
    hot = max(names(stage)) + 2
    guards = tuple(range(hot,hot+len(stage)))
    terms = [(-guard,*term) for guard,law in zip(guards,stage,strict=True) for term in clauses((law,))]
    with Glucose4(bootstrap_with=terms) as solver:
        require(not solver.solve(assumptions=fixed + guards), "The proposed obstruction word is available on its literal bin")
        reduced = set(solver.get_core())
        surviving = [g for g in guards if g in reduced]
        retained_pins = [p for p in fixed if p in reduced]
        for g in tuple(surviving):
            trial = [x for x in surviving if x != g]
            if not solver.solve(assumptions=retained_pins + trial):
                surviving = trial
        for p in tuple(retained_pins):
            trial = [x for x in retained_pins if x != p]
            if not solver.solve(assumptions=trial + surviving):
                retained_pins = trial
    chosen = [g-hot for g in surviving]
    laws = tuple(stage[i] for i in chosen)
    with Glucose4(bootstrap_with=list(clauses(laws))) as separate:
        require(not separate.solve(assumptions=retained_pins), "The printed obstruction does not certify the missing projection word")
    return {"absent_join_word":missing,"retained_signed_pin_literals":retained_pins,
            "retained_laws":[{"zero_based_roster_index":i,"birth":i-32 if i>=33 else None,"knot":stage[i]} for i in chosen]}


def selection_and_gate(ordered=None):
    base,births,draw = source()
    before, after = (base + births[:i] for i in (USE-1,USE))
    source_stage = base + births[:ANCHOR]
    with (Glucose4(bootstrap_with=list(clauses(before))) as pre,
          Glucose4(bootstrap_with=list(clauses(after))) as post):
        require(both_masks(pre,INPUTS) == both_masks(post,INPUTS) == [1,2], "The exact original anchors do not survive to both sides of the observed use")
        full_words = [project(pre,before),project(post,after)]
        require(tuple(full_words[0]) == ALL and tuple(full_words[1]) == MIXED, "The actual unrestricted knot lacks its expected eight-to-six projection")
    schedules = greedy(base,births)
    if ordered is None:
        ordered = list(dict.fromkeys(s["support"] for s in schedules))
    exhaustive = test_all_selected(before,after,ordered)
    row_by_support = {r["support"]:r for r in exhaustive["rows"]}
    detailed = list(dict.fromkeys(s["support"] for s in schedules))
    if exhaustive["first_eligible"] is not None and exhaustive["first_eligible"]["support"] not in detailed:
        detailed.append(exhaustive["first_eligible"]["support"])
    checks = []
    for support in detailed:
        old, new = observe(before,support), observe(after,support)
        old_copy,new_copy = (copied_projection(stage,source_stage,support) for stage in (before,after))
        require([list(p) for p in old_copy] == [list(p) for p in old] and [list(p) for p in new_copy] == [list(p) for p in new],
                "The read from the actual holder differs from the literal separate source copy")
        old_union, new_union = (tuple(sorted(set().union(*row))) for row in (old,new))
        require((old_union,new_union) == (row_by_support[support]["before"],row_by_support[support]["after"]),
                "The separate exact signed stage and model-blocked projection do not agree")
        absent = [w for w in ALL if w not in old_union]
        first = next((w for w in absent if w[0] == "0"),None)
        gates = {"cut":support,"signed_surviving_input_bins":[exact.as_word(raw,support) for raw in TARGETS],
                 "source_holder_values":[0,1],"before_states_by_bin":old,"after_states_by_bin":new,
                 "before_literal_substituted_states_by_bin":old_copy,"after_literal_substituted_states_by_bin":new_copy,
                 "words_before":old_union,"words_after":new_union,"eligible":not absent,"missing_pre_words":absent,
                 "obstruction":compact_obstruction(before,support,first) if first else None}
        checks.append(gates)
    exact_anchor_before,exact_anchor_after = (observe(stage,INPUTS) for stage in (before,after))
    return base,births,{"archive_seal":TERMINAL_SEAL,"archive_sha256":TERMINAL_SHA,"determination_birth":ANCHOR,"use_birth":USE,
                       "raw_sponsored_use":draw,"intact_target_words_through_use":list(map(hex,TARGETS)),"cut_selection":schedules,
                       "unrestricted_before_and_after_witnesses":full_words,"conditioned_use_panels":checks,
                       "full_original_anchor_words_before":[list(p) for p in exact_anchor_before],
                       "full_original_anchor_words_after":[list(p) for p in exact_anchor_after],
                       "all_frozen_minimum_support_rows":exhaustive,
                       "whole_stage_gate_through_actual_use":prefix_gates(base,births[:USE],0)}


def actual_panel(base,births,case,maximum):
    """Remove lower laws in the current roster. The intact copied relation is eliminated exactly."""
    require(case["eligible"] and maximum in (1,2), "Expected an eligible case and a frozen deletion order")
    support = case["cut"]
    current = base + births[:USE]
    source_stage = base + births[:ANCHOR]
    width = max(names(current)) + 1
    guards = tuple(range(width + 1,width + 1 + len(base)))
    conditional_clauses = [(-guard,*term) for guard,law in zip(guards,base,strict=True) for term in clauses((law,))]
    schedule = [choice for length in range(1,maximum+1) for choice in combinations(range(len(base)),length)]
    results, singles = [], {0:set(),1:set()}
    references = []
    old_exact_read = []
    with Glucose4(bootstrap_with=list(clauses(source_stage))) as solver:
        require(both_masks(solver,support) == [1,2], "The intact reading does not eliminate its private copy to the two signed bins")
        for i, raw in enumerate(TARGETS):
            fixed = pins(support,exact.as_word(raw,support)) + pins((HOLDER,),str(i))
            require(solver.solve(assumptions=fixed), "A source bin unexpectedly lost its preserved sign")
            references.append(hex(model(solver)))
    without_determining_law = base + births[:ANCHOR-1] + births[ANCHOR:USE-1]
    with Glucose4(bootstrap_with=list(clauses(without_determining_law))) as solver:
        masks = both_masks(solver,INPUTS)
        for i, raw in enumerate(TARGETS):
            fixed = pins(INPUTS,exact.as_word(raw,INPUTS))
            examples = {}
            for sign in (0,1):
                if solver.solve(assumptions=fixed+pins((HOLDER,),str(sign))):
                    state = model(solver)
                    require(state & FULL_INPUT_MASK == raw and all(admitted(state,law) for law in without_determining_law),
                            "The leave-one-grown-knot-out model violates a retained law or a fixed original value")
                    examples[str(sign)] = hex(state)
            old_exact_read.append({"original_input_hex":hex(raw),"holder_mask":masks[i],"valid_models_by_sign":examples})
    with Glucose4(bootstrap_with=list(clauses(births[:USE])) + conditional_clauses) as solver:
        for dropped in schedule:
            flags = tuple(-g if i in dropped else g for i,g in enumerate(guards))
            reinstated = []
            for i, raw in enumerate(TARGETS):
                # The copy's output in bin i is exactly i. The actual join uses the physical 30.
                copied_equal_word = str(i)*3
                fixed = pins(support,exact.as_word(raw,support)) + pins(JOIN[1:],copied_equal_word[1:])
                if not solver.solve(assumptions=flags + fixed):
                    continue
                state = model(solver) & ((1 << width) - 1)
                violated = tuple(j for j, law in enumerate(base) if not admitted(state,law))
                only_pair = len(dropped) == 2 and not any(j in singles[i] for j in dropped)
                require(violated and set(violated) <= set(dropped) and (not only_pair or violated == dropped)
                        and all(admitted(state,law) for law in births[:USE]) and (state >> HOLDER) & 1 == 1-i
                        and exact.as_word(state,support) == exact.as_word(raw,support)
                        and exact.as_word(state,JOIN[1:]) == copied_equal_word[1:] and all(set(base[j]) <= set(INPUTS) for j in violated),
                        "A released copied word fails retained laws or its declared minimum withdrawal order")
                if len(dropped) == 1:
                    singles[i].add(dropped[0])
                reinstated.append({"copied_equal_word":copied_equal_word,"actual_state_hex":hex(state),"literal_lower_violations":violated,
                                    "intact_198_source_state_hex":references[i],"actual_join_word_with_physical_holder":exact.as_word(state,JOIN),
                                    "original_input_hex":hex(state & FULL_INPUT_MASK),"original_input_possible_in_intact_lower_layer":False,
                                    "needs_both_missing_knots":only_pair})
            require(len(reinstated) in (0,2), "A simultaneous complement fails to reopen the other released sign")
            if reinstated:
                results.append({"deleted_original_indices":dropped,"released":reinstated})
    return {"support":support,"exact_source_copy_witnesses":references,"lower_sets_tested":len(schedule),
            "positive_sets":results,"canonical_join":exact.canonical(JOIN,MIXED),
            "birth_198_removal_rest_of_pre_use_stage_intact":{"removed_knot":births[ANCHOR-1],"exact_targets":old_exact_read}}


def run(design_seal, maximum, selection_path=None, selection_seal=None, selection_key=None):
    frozen = HERE.parent / "preregistration.md"
    git_bytes(frozen,design_seal,check_worktree=False)
    git("merge-base","--is-ancestor",TERMINAL_SEAL,design_seal)
    from support_census import closed_selection
    ordered, selection_audit = closed_selection()
    if selection_path is not None:
        git("merge-base","--is-ancestor",design_seal,selection_seal)
        source = json.loads(git_bytes(selection_path,selection_seal))
        source_order = [tuple(x for x in INPUTS if row >> x & 1) for row in source[selection_key]]
        require(source_order == ordered and source["minimal_support_count"] == len(ordered)
                and source["count_of_all_source_qualifying_supports"] == selection_audit["count_of_all_qualifying_supports"],
                "The separately sealed supports or all-support count differ from complete independent selection")
        selection_audit["opened_upper_after_selection"] = {"seal":selection_seal,"path":str(selection_path)}
    base,births,receipt = selection_and_gate(ordered)
    receipt["design_seal"] = design_seal
    receipt["support_selection_audit"] = selection_audit
    chosen = receipt["all_frozen_minimum_support_rows"]["first_eligible"]
    receipt["actual_lower_tests"] = None
    if chosen is not None:
        case = next(p for p in receipt["conditioned_use_panels"] if p["cut"] == chosen["support"])
        receipt["actual_lower_tests"] = actual_panel(base,births,case,maximum)
    atomic_record(HERE / "conditional_receipt.json",receipt)
    for panel in receipt["conditioned_use_panels"]:
        print(panel["cut"],panel["words_before"],panel["words_after"],panel["obstruction"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--design-seal",required=True)
    parser.add_argument("--max-withdrawal",type=int,choices=(1,2),required=True)
    parser.add_argument("--selection",type=Path)
    parser.add_argument("--selection-seal")
    parser.add_argument("--selection-ranking-field")
    opt = parser.parse_args()
    require((opt.selection is None) == (opt.selection_seal is None) == (opt.selection_ranking_field is None),
            "Pass all three seal, file and field arguments for a comparator ranking")
    run(opt.design_seal,opt.max_withdrawal,opt.selection.resolve() if opt.selection is not None else None,
        opt.selection_seal,opt.selection_ranking_field)
