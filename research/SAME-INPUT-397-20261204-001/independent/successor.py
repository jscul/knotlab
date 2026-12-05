"""Verify the two-value reading of 157 under the one sanctioned omission."""

import argparse
from collections import Counter
from hashlib import sha256
import json

from pysat.solvers import Minisat22

from check_issued import FAMILY, check_model
from same_input_audit import (AGE,ANCHOR,FULL_INPUT_MASK,HERE,HOLDER,INPUTS,TERMINAL_SHA,admitted,atomic_record,clauses,exact,
                              full_stream,git_bytes,model,old_source,pins,projection,require)


PORTS=(HOLDER,157)


def all_original_marginals(stage):
    columns=INPUTS+PORTS
    found={}
    with Minisat22(bootstrap_with=list(clauses(stage))) as solver:
        while solver.solve():
            state=model(solver)
            word=exact.as_word(state,PORTS)
            raw=state&FULL_INPUT_MASK
            group=found.setdefault(raw,set())
            require(word not in group and all(admitted(state,k) for k in stage),"The distinct global (original,30,157) witness is invalid")
            group.add(word)
            solver.add_clause(tuple(-lit for lit in pins(columns,exact.as_word(state,columns))))
    return found


def run(seal=None):
    asset=FAMILY/"successor_reading.json"
    raw=git_bytes(asset,seal) if seal else asset.read_bytes()
    issued=json.loads(raw)
    prior=json.loads((HERE/"same_input_receipt.json").read_text())["result"]
    cohort={r["original"]:r for r in prior["signed_records"] if r["original"] in prior["equal_before_identities"]}
    require(list(cohort)==issued["same_word_subjects"] and len(cohort)==12 and issued["source_birth"]==ANCHOR and issued["use"]==AGE
            and issued["input_order_for_2bit_masks"]==list(PORTS) and issued["source_history_sha256"]==TERMINAL_SHA
            and all(r["source_sign"]==r["original_21"] for r in cohort.values()),"The explanatory tables switch a full original word or port")
    base,early=old_source()
    births,_=full_stream(base,early)
    out={}
    requests={"396_without_198":(AGE-1,True,("00","01","10","11")),"396_intact":(AGE-1,False,("00","01")),
              "397_without_198":(AGE,True,("01","10","11")),"397_intact":(AGE,False,("01",))}
    for label,(age,omit,expected) in requests.items():
        stage=base+tuple(k for i,k in enumerate(births[:age],1) if not (omit and i==ANCHOR))
        direct=projection(stage,cohort,PORTS)
        states=[]
        for raw_input, reported in zip(cohort,issued["tables"][label]["literal_states"],strict=True):
            sign=cohort[raw_input]["source_sign"]
            observed={"".join(str(int(bit)^sign) for bit in word) for word in direct[raw_input]}
            require(reported["original"]==raw_input and reported["licensed"]==sign and observed==set(expected),
                    "The complete joint normalized reading differs on at least one fixed full original word")
            seen=[]
            for witness in reported["pairs"]:
                state=int(witness["state"],16)
                h,p=(witness[key] for key in ("holder_30","distinction_157"))
                check_model(state,stage,raw_input,h)
                require((state>>PORTS[1])&1==p,"An issued joint witness has a different 157 value")
                seen.append(str(h)+str(p))
            require(seen==list(direct[raw_input]),"An independently realized pair has no corresponding issued literal witness")
            states.append({"original":raw_input,"reference_sign":sign,"joint_witnesses":direct[raw_input]})
        require(issued["tables"][label]["normalized_table_counts"]==[[[[int(b) for b in w] for w in expected],len(cohort)]],
                "The stage's issued pattern summary differs")
        out[label]={"normalized_30_157":expected,"complete_originals":len(cohort),"witnesses":states}
    before,after=(all_original_marginals(base+births[:i]) for i in (AGE-1,AGE))
    require(before.keys()==after.keys() and len(before)==issued["complete_396_domain"]==issued["complete_397_domain"]==584,
            "The complete marginal domain disagrees")
    counts={}
    fixed157={}
    for index,name in enumerate(PORTS):
        changes=Counter()
        for word,old in before.items():
            first,last=({w[index] for w in states} for states in (old,after[word]))
            require(last<=first,"The new knot creates an outside marginal value")
            changes[(len(first),len(last))]+=1
            if name==157 and len(first)==2 and len(last)==1:
                fixed157[word]=int(next(iter(last)))
        counts[str(name)]=[[a,b,c] for (a,b),c in sorted(changes.items())]
    require(counts==issued["global_marginal_transitions_by_number_of_values"] and
            all(fixed157[word^FULL_INPUT_MASK]==1-sign for word,sign in fixed157.items()),
            "At least one summarized marginal count or complemented new reading differs")
    receipt={"artifact_seal":seal,"issued_sha256":sha256(raw).hexdigest(),"joint_complete_original_word_count":len(cohort),
             "complete_intact_original_domain":len(before),"global_marginal_counts":counts,"newly_fixed_157_signed_words":sorted(fixed157.items()),
             "both_bits_normalized_by_intact_source_sign":out}
    atomic_record(HERE/"successor_receipt.json",receipt)
    print(json.dumps({"normalized":{k:v["normalized_30_157"] for k,v in out.items()},"complete_domain":len(before),"marginal_counts":counts},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal")
    run(parser.parse_args().seal)
