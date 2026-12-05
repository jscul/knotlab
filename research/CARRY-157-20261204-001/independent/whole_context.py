"""Check the saved stopping birth's full-original projection and four same-input tables."""

import argparse
from collections import Counter
from hashlib import sha256
import json

from pysat.solvers import Cadical195

from carry_referee import (FULL_INPUT_MASK,HERE,INPUTS,SOURCE_USE,TERMINAL,TERMINAL_SEAL,TERMINAL_SHA,
                           admitted,atomic_record,clauses,exact,git_bytes,model,pins,project,require)
from issued_check import FAMILY


def whole(stage,axes):
    columns=INPUTS+axes
    entries={}
    with Cadical195(bootstrap_with=list(clauses(stage))) as solver:
        while solver.solve():
            state=model(solver)
            original=state&FULL_INPUT_MASK
            port=int(exact.as_word(state,axes),2)
            old=entries.get(original,0)
            require(not old&(1<<port) and all(admitted(state,k) for k in stage),"A whole-state contextual model is repeated or invalid")
            entries[original]=old|(1<<port)
            solver.add_clause(tuple(-lit for lit in pins(columns,exact.as_word(state,columns))))
    require(all(v==sum(1<<(w^7) for w in range(8) if entries[k^FULL_INPUT_MASK]>>w&1) for k,v in entries.items()),
            "The full contextual table and its complemented original inputs disagree")
    return entries


def marginal(mask,bit):
    return frozenset((w>>bit)&1 for w in range(8) if mask>>w&1)


def check_small_prior_truth():
    counts={}
    for sign in (0,1):
        results=Counter()
        forbidden=3*sign
        for mask in range(16):
            values={w for w in range(4) if mask>>w&1}
            if forbidden not in values:
                verdict="no joint loss"
            else:
                rest=values-{forbidden}
                if not rest:
                    verdict="original erased"
                else:
                    drops=sum(len({v>>i&1 for v in values})==2 and len({v>>i&1 for v in rest})==1 for i in (0,1))
                    verdict=f"newly fixed partners: {drops}"
            results[verdict]+=1
        counts[str(sign)]=dict(results)
    return counts


def run(seal=None):
    asset=FAMILY/"context.json"
    raw=git_bytes(asset,seal) if seal else asset.read_bytes()
    supplied=json.loads(raw)
    audit=json.loads((HERE/"carry_receipt.json").read_text())
    age=audit["first_marginal_return_birth"]
    found=audit["scored_uses"][-1]
    report_rows=found["signed_original_rows"]
    require(age==audit["accepted_cutoff"]==found["birth"]==supplied["target"] and found["role_order"]==supplied["triple_order"],"A contextual check has another use or port order")
    axes=tuple(found["role_order"])
    record=json.loads(git_bytes(TERMINAL,TERMINAL_SEAL,TERMINAL_SHA))
    base,births=exact.raw_knots(record["base"]),exact.raw_knots(record["births"][:age])
    pre,post=(base+births[:n] for n in (age-1,age))
    before,after=(whole(t,axes) for t in (pre,post))
    require(after.keys()==before.keys() and all(after[raw]==a&~129 for raw,a in before.items()),"The marginal and joint changes do not equal the actual one-law restriction")
    rows=[[raw,a,after[raw]] for raw,a in sorted(before.items())]
    require(rows==supplied["all_original_rows_before_and_after_3bit_masks"],"A contextual full-original truth table differs")
    observed_counts={}
    newly_fixed={}
    for name,bit in zip(axes,(2,1,0),strict=True):
        delta=Counter()
        newly=[]
        for original,a,b in rows:
            m,n=marginal(a,bit),marginal(b,bit)
            require(n<=m,"The new knot creates a previously impossible marginal sign")
            delta[(len(m),len(n))]+=1
            if len(m)==2 and len(n)==1:
                newly.append([hex(original),*n])
        observed_counts[str(name)]=[[a,b,n] for (a,b),n in sorted(delta.items())]
        newly_fixed[str(name)]=newly
    winners={hex(r["original"]) for r in report_rows for p in r["partners"] if p["name"]==156 and p.get("lost_sign_returns_omitting_397")}
    require(observed_counts==supplied["all_origin_changes_in_number_of_signs"] and winners=={raw for raw,_ in newly_fixed["156"]},
            "The audited main wins are not exactly the global new 156 determinations")
    targets={r["original"]:r["inherited_157"] for r in report_rows if set(r["before"])!=set(r["after"])}
    auxiliary={}
    for n in (age-1,age):
        for omit in (False,True):
            slate=base+tuple(k for i,k in enumerate(births[:n],1) if not (omit and i==SOURCE_USE))
            key=f"{n}_{'without' if omit else 'with'}_397"
            projected=project(slate,targets,axes)
            displayed={f"0x{r:07x}":list(words) for r,words in projected.items()}
            require(displayed==supplied["four_tables_only_on_actual_lost_equal_inputs"][key],"A fixed exact original's four-way signed table disagrees")
            auxiliary[key]=displayed
    cardinality={"before":len(before),"after":len(after),"survived_with_loss":sum(a!=b for _,a,b in rows),"unchanged":sum(a==b for _,a,b in rows)}
    tuple_counts={label:sum(bits.bit_count() for bits in table.values()) for label,table in (("before",before),("after",after))}
    require(cardinality==supplied["all_feasible_originals"] and tuple_counts==supplied["all_original_and_triple_rows"]
            and check_small_prior_truth()==supplied["partner_criterion_all_16_prior_tables_per_sign"],"The finite marginal classification or context totals differ")
    outcome={"producer_seal":seal,"context_sha256":sha256(raw).hexdigest(),"use":age,"total_complete_original_counts":cardinality,
             "total_projection_words":tuple_counts,"ordered_independent_projection_sha256":exact.stamp(rows),"marginal_transitions":observed_counts,
             "new_global_fixings_of_156_with_sign":newly_fixed["156"],"these_are_exactly_the_winners":True,
             "four_fixed_original_tables":auxiliary}
    atomic_record(HERE/"context_receipt.json",outcome)
    print(json.dumps(outcome,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal")
    run(parser.parse_args().seal)
