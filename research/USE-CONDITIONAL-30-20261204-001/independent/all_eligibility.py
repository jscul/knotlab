"""Refine the eligible minimum using exact full-original and join-word projections."""

import argparse
from functools import cache
from hashlib import sha256
from itertools import combinations
import json

from pysat.solvers import Minisat22

from conditional import (ALL,ANCHOR,FULL_INPUT_MASK,HERE,HOLDER,INPUTS,JOIN,TARGETS,TERMINAL_SHA,USE,admitted,atomic_record,
                         clauses,exact,git_bytes,model,pins,require,source,test_all_selected)


def mask_to_names(mask):
    return tuple(x for x in INPUTS if mask >> x & 1)


def name_mask(group):
    return sum(1 << x for x in group)


def full_projection(stage):
    projected = {}
    names = INPUTS+JOIN
    with Minisat22(bootstrap_with=list(clauses(stage))) as solver:
        while solver.solve():
            state = model(solver)
            word = exact.as_word(state,JOIN)
            full = state & FULL_INPUT_MASK
            row = projected.setdefault(full,{})
            require(word not in row and all(admitted(state,law) for law in stage), "A pooled full original tuple repeated or is not a model")
            row[word] = hex(state)
            solver.add_clause(tuple(-lit for lit in pins(names,exact.as_word(state,names))))
    return projected


def maxima(family):
    result = []
    for mask in sorted(set(family),key=lambda p:(-p.bit_count(),p)):
        if not any(other & mask == mask for other in result):
            result.append(mask)
    return tuple(sorted(result))


def count_downward_closed(family):
    @cache
    def count(current):
        if not current:
            return 0
        if len(current)==1:
            return 1 << current[0].bit_count()
        bit = current[0] ^ current[-1]
        bit &= -bit
        return count(maxima(x&~bit for x in current)) + count(maxima(x&~bit for x in current if x&bit))
    return count(maxima(family))


def projection_case(projection,kept,anchor):
    retained = {raw:row for raw,row in projection.items() if (raw^anchor)&kept==0}
    counts = [sum(w in row for row in retained.values()) for w in ALL]
    return {"counts_by_triple":counts,"mask":sum(1<<i for i,n in enumerate(counts) if n),"original_words":len(retained)}


def chronology(base,births,affected):
    first = next(i for i,law in enumerate(births,1) if HOLDER in law)
    receipts = []
    for changed in affected:
        raw = changed["original_word"]
        fixed = pins(INPUTS,exact.as_word(raw,INPUTS))
        by_age = {}
        direct_forcers = []
        for age,law in enumerate(births[:ANCHOR],1):
            other = tuple(x for x in law if x != HOLDER)
            if HOLDER in law and set(other)<=set(INPUTS) and exact.as_word(raw,other) in ("00","11"):
                direct_forcers.append({"birth":age,"knot":law,"other_original_values":exact.as_word(raw,other),"forced_holder":1-((raw>>other[0])&1)})
        with Minisat22(bootstrap_with=list(clauses(base+births[:first-1]))) as solver:
            for age in range(first,ANCHOR+1):
                for clause in clauses((births[age-1],)):
                    solver.add_clause(clause)
                models = {}
                for bit in (0,1):
                    if not solver.solve(assumptions=fixed+pins((HOLDER,),str(bit))):
                        continue
                    state = model(solver)
                    require(state&FULL_INPUT_MASK==raw and (state>>HOLDER)&1==bit
                            and all(admitted(state,k) for k in base+births[:age]),
                            "A holder-age witness does not realize the same full original word and every prior law")
                    models[bit] = hex(state)
                by_age[age] = models
        ages = list(by_age)
        require(all(by_age[age] for age in ages) and all(by_age[b].keys()<=by_age[a].keys() for a,b in zip(ages,ages[1:])),
                "The affected full original word vanished or added a sign outside the historical monotone law model")
        fixed_at = next(age for age,s in by_age.items() if len(s)==1)
        sign = next(iter(by_age[fixed_at]))
        require(sign == changed["bin"] and all(r["forced_holder"]==sign for r in direct_forcers),"An eventually affected original input was assigned the opposite sign")
        receipts.append({"original_word_hex":hex(raw),"read_holder_since_birth":first,"earliest_fixed_birth":fixed_at,
                         "actual_knot_at_first_fixed_birth":births[fixed_at-1],"fixed_sign":sign,
                         "explicit_models_immediately_before_fix":by_age.get(fixed_at-1),"exact_signs_at_197":list(by_age[197]),
                         "direct_original_pair_forcers_by_198":direct_forcers,"every_prefix_checked":len(ages)})
    return receipts


def run(seal=None):
    path = HERE / "conditional_receipt.json"
    prior = json.loads(path.read_text())
    require(prior["archive_sha256"]==TERMINAL_SHA and prior["all_frozen_minimum_support_rows"]["eligible"]==1,
            "The exhaustive refinement uses only the enabled minimum from the independently scored roster")
    chosen = prior["all_frozen_minimum_support_rows"]["first_eligible"]
    minimum = name_mask(chosen["support"])
    base,births,_ = source()
    earlier, later = base + births[:USE-1], base + births[:USE]
    before,after = full_projection(earlier),full_projection(later)
    require(before.keys()==after.keys() and all(set(after[w]) == set(before[w]) - {"000","111"} for w in before),
            "The actual single law does not exactly remove the forbidden equal words")
    candidates = (w for w in ALL if w[0]=="0")
    families = []
    for word in candidates:
        agreement = [FULL_INPUT_MASK^(raw^TARGETS[0]) for raw,row in before.items()
                     if word in row and (raw^TARGETS[0])&minimum==0]
        families.append(maxima(agreement))
    surviving = (FULL_INPUT_MASK,)
    for family in families:
        surviving = maxima(a&b for a in surviving for b in family)
    refined_count = count_downward_closed(tuple(p&~minimum for p in surviving))
    require(len(surviving)==1 and surviving[0]&minimum==minimum,"Expected one inclusive interval from the four independently exhausted word classes")
    extras = mask_to_names(surviving[0]&~minimum)
    concrete = [mask_to_names(minimum|name_mask(added)) for k in range(len(extras)+1) for added in combinations(extras,k)]
    direct = test_all_selected(earlier,later,concrete)
    require(direct["tested"]==direct["eligible"]==refined_count,"The symbolic hypercube count does not survive explicit independent pin checks")
    losses = []
    for raw,a in sorted(before.items()):
        for b, anchor in enumerate(TARGETS):
            if (raw^anchor)&minimum or a.keys() == after[raw].keys():
                continue
            losses.append({"original_word":raw,"original_mask_hex":hex(raw),"bin":b,"lost_join_words":sorted(set(a)-set(after[raw])),
                           "before_join_words":sorted(a),"after_join_words":sorted(after[raw]),"before_model_for_each_lost_word":{w:a[w] for w in set(a)-set(after[raw])}})
    producer_path = HERE.parents[2]/"artifacts/USE-CONDITIONAL-30-20261204-001/USE-CONDITIONAL-30-20261204-001-E001_birth_348/all_bindings.json"
    blob = git_bytes(producer_path,seal) if seal else producer_path.read_bytes()
    producer = json.loads(blob)
    require(producer["terminal_sha256"]==TERMINAL_SHA and producer["total_eligible_pin_sets_including_refinements"]==refined_count
            and producer["eligible_pin_intervals_inclusive"]==[[minimum,surviving[0]]]
            and producer["original_words_overall"]==[len(before),len(after)]
            and producer["original_and_triple_rows_overall"]==[sum(map(len,p.values())) for p in (before,after)],"The full-rank producer totals differ")
    minima = prior["all_frozen_minimum_support_rows"]["rows"]
    for claim, support in zip(producer["supports"],minima,strict=True):
        names = support["support"]
        mask = name_mask(names)
        checked = [[projection_case(p,mask,target) for target in TARGETS] for p in (before,after)]
        require(claim["pins"]==names and claim["pin_mask"]==mask and claim["eligible"]==support["eligible"]
                and [claim["before"],claim["after"]]==checked,"A saved per-bin full original outcome or multiplicity differs")
    receipt = {"source":str(producer_path),"source_sha256":sha256(blob).hexdigest(),"artifact_seal":seal,
               "all_minimum_per_bin_counts_replayed":len(minima),
               "source_qualifying_pins":prior["support_selection_audit"]["count_of_all_qualifying_supports"],
               "eligible_minimum":chosen,"full_eligible_pin_sets":concrete,"independently_solved_refinement_count":refined_count,
               "maximal_eligible_pin_names":mask_to_names(surviving[0]),"optional_refinement_names":extras,
               "full_projection_sizes":[sum(map(len,p.values())) for p in (before,after)],
               "original_words_losing_an_actual_join_word_in_selected_bins":losses,"original_domain_size_preserved":len(before),
               "separate_chronology_for_the_affected_original_words":chronology(base,births,losses)}
    atomic_record(HERE/"all_eligibility_receipt.json",receipt)
    print(json.dumps(receipt,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal")
    run(parser.parse_args().seal)
