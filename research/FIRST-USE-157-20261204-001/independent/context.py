"""Replay the complete finite joint table at the selected use of 157."""

import argparse
from collections import Counter
from hashlib import sha256
import json

from pysat.solvers import Glucose4

from audit import (FULL_INPUT_MASK,HERE,HOLDER,INPUTS,SOURCE_USE,admitted,atomic_record,clauses,exact,
                   first_only,git_bytes,model,pins,require)
from check_artifacts import FAMILY


def project_all(stage,output):
    columns=INPUTS+output
    records={}
    with Glucose4(bootstrap_with=list(clauses(stage))) as solver:
        while solver.solve():
            full=model(solver)
            raw=full&FULL_INPUT_MASK
            word=int(exact.as_word(full,output),2)
            bit=1<<word
            present=records.get(raw,0)
            require(not (present&bit) and all(admitted(full,k) for k in stage),"A context model repeats or violates a retained knot")
            records[raw]=present|bit
            solver.add_clause(tuple(-s for s in pins(columns,exact.as_word(full,columns))))
    limit=(1<<len(output))-1
    require(all(mask==sum(1<<(i^limit) for i in range(limit+1) if records[raw^FULL_INPUT_MASK]>>i&1) for raw,mask in records.items()),
            "A complete projected input fails its complemented truth table")
    return records


def marginal(mask,bit):
    return frozenset((i>>bit)&1 for i in range(4) if mask>>i&1)


def run(seal):
    receipt=json.loads((HERE/"receipt.json").read_text())
    base,births,clock=first_only()
    use=clock["first_use"]
    require(use==442 and clock["knot"]==(21,HOLDER,172),"The context must use the first recorded later incidence")
    asset=FAMILY/"context.json"
    blob=git_bytes(asset,seal) if seal else asset.read_bytes()
    produced=json.loads(blob)
    require(produced["selection"]=={"source":SOURCE_USE,"triple":list(clock["knot"]),"use":use},"The supplied contextual record uses another event")
    pre,post=(project_all(base+births[:age],(HOLDER,172)) for age in (use-1,use))
    require(post.keys()<=pre.keys() and all(post.get(raw,0)==mask&~(1<<(3*((raw>>21)&1))) for raw,mask in pre.items()),
            "The complete fixed-original projection is inconsistent with the declared three-place law")
    rows=[[raw,before,post.get(raw,0)] for raw,before in sorted(pre.items())]
    require(rows==produced["rows"],"An independently exhausted joint original/157/172 word differs")
    before397,after397=(project_all(base+births[:age],(HOLDER,)) for age in (SOURCE_USE-1,SOURCE_USE))
    new157={raw for raw,mark in after397.items() if before397.get(raw)==3 and mark in (1,2)}
    selected={r["original"] for r in receipt["result"]["complete_signed_rows"]}
    require(len(new157)==112 and selected<=new157,"The previously newly determined 157 group has different complete identities")
    source_disagreement=sum(after397[raw]==1<<(1-((raw>>21)&1)) for raw in new157)
    require(source_disagreement==len(new157),"A newly fixed 157 keeps the same value as its original operand 21")
    affected={raw for raw,initial,final in rows if initial!=final}

    def group_roster(group):
        return {"at_source":len(group),"before":len(group&pre.keys()),"after":len(group&post.keys()),"losing_a_triple":len(group&affected)}

    totals={"original_and_pair_rows_before":sum(mask.bit_count() for mask in pre.values()),"original_and_pair_rows_after":sum(mask.bit_count() for mask in post.values()),
            "originals_before":len(pre),"originals_after":len(post),"originals_erased":len(pre.keys()-post.keys()),"originals_losing_a_triple":len(affected)}
    require(totals==produced["total"] and group_roster(new157)==produced["all_inputs_first_fixing_157_at_397"]
            and group_roster(selected)==produced["twelve_primary_inputs"],"A source population, erasure or joint table count differs")
    marginal_counts={}
    literal_changes={}
    for name,bit in ((HOLDER,1),(172,0)):
        tally=Counter((len(marginal(a,bit)),len(marginal(b,bit))) for _,a,b in rows)
        marginal_counts[str(name)]=[[a,b,n] for (a,b),n in sorted(tally.items())]
        literal_changes[str(name)]=[hex(raw) for raw,a,b in rows if marginal(a,bit)!=marginal(b,bit)]
    require(marginal_counts==produced["number_of_signs_before_after_and_count"],"The two exact marginal count tables differ")
    shapes=Counter((a,b) for _,a,b in rows if a!=b)
    result={"source_seal":seal,"issued_context_sha256":sha256(blob).hexdigest(),"independent_ordered_table_sha256":exact.stamp(rows),
            "complete_context":totals,"complete_397_newly_157_cohort":group_roster(new157),"twelve_primary_inputs":group_roster(selected),
            "complete_source_cohort_157_opposes_original_21":source_disagreement,
            "complete_source_cohort_signed_sha256":exact.stamp([[w,after397[w]>>1] for w in sorted(new157)]),
            "source_cohort_original_words_absent_by_441":list(map(hex,sorted(new157-pre.keys()))),
            "changed_joint_rows_in_complete_source_cohort":sorted(new157&affected),
            "paired_masks_changed":[[a,b,n] for (a,b),n in sorted(shapes.items())],"marginal_count_tables":marginal_counts,
            "exact_originals_with_changed_marginal_bit_values":literal_changes}
    atomic_record(HERE/"context_receipt.json",result)
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal")
    run(parser.parse_args().seal)
