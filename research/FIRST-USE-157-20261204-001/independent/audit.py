"""Check the first recorded use of 157 and same-original restoration if exposed."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import takewhile
import json
from pathlib import Path
import sys

from pysat.solvers import Cadical195


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PRIOR=ROOT/"research/SAME-INPUT-397-20261204-001/independent"
sys.path.insert(0,str(PRIOR))
from same_input_audit import ANCHORS,ANCHOR,FLIP,FULL_INPUT_MASK,INPUTS,TERMINAL,TERMINAL_SEAL,TERMINAL_SHA
from same_input_audit import admitted,atomic_record,clauses,exact,git,git_bytes,model,names,old_source,pins,prefix_gates,ref,require
from replay_core import RAW_OFFSET,independent_raw,restore_archived
sys.path.pop(0)


SOURCE_USE=397
HOLDER=157
LIMIT=798
OLDER_SOURCE_LAW=(21,30,157)
PRIOR_RESULTS=ROOT/"artifacts/SAME-INPUT-397-20261204-001/SAME-INPUT-397-20261204-001-E001_source_and_use/replay/primary.json"
PRIOR_RESULTS_SEAL="8ee42b2f2d32219ae50d925a1b07b5ebd6588b63"
PRIOR_RESULTS_SHA="6780fd67a38365bb2a0fc97de9380d4ef6bc5cb1541b0a1867f73faea5dc330e"
COHORT_SHA="5af3bfcea5ade4fb201ebb7aad46564d79b4851afc6b78ba329747d917457423"


def pinned_cohort():
    prior=PRIOR/"same_input_receipt.json"
    explanatory=PRIOR/"successor_receipt.json"
    files={path.name:path.read_bytes() for path in (prior,explanatory)}
    old=json.loads(files[prior.name])
    support=json.loads(files[explanatory.name])
    require(old["raw_history_sha256"]==TERMINAL_SHA and old["reference_copied_only_on_27_original_names"] and old["ports"]==[30,21,157],
            "The fixed twelve must originate in the approved same-original recursion")
    actual=old["result"]
    tracked=set(actual["identities_with_same_input_restoration_and_intact_survival"])
    joint=support["both_bits_normalized_by_intact_source_sign"]
    require(len(tracked)==len(actual["equal_before_identities"])==12 and set(ANCHORS)<=tracked
            and joint["396_intact"]["normalized_30_157"]==["00","01"]
            and joint["397_intact"]["normalized_30_157"]==["01"]
            and joint["397_without_198"]["normalized_30_157"]==["01","10","11"],"The saved 12 outcomes are not a transition to a single, source-sensitive 157 sign")
    rows={r["original"]:1-r["source_sign"] for r in actual["signed_records"] if r["original"] in tracked}
    packed=json.loads(git_bytes(PRIOR_RESULTS,PRIOR_RESULTS_SEAL,PRIOR_RESULTS_SHA))
    require(len(rows)==12 and all(rows[raw^FULL_INPUT_MASK]==1-sign for raw,sign in rows.items())
            and dict((int(raw,16),1-s) for raw,s in packed["overlapping_inputs_and_licensed_signs"])==rows
            and exact.stamp(list(rows.items()))==COHORT_SHA,"The fixed signed cohort fails its frozen identity or complement symmetry")
    return rows,{"previous_record_sha256":{name:sha256(raw).hexdigest() for name,raw in files.items()},
                 "signed_cohort_sha256":exact.stamp(list(rows.items())),"fixed_source_birth":SOURCE_USE,
                 "archived_source_primary_sha256":PRIOR_RESULTS_SHA,"archived_source_primary_seal":PRIOR_RESULTS_SEAL,
                 "source_sign_157_on_both_named_inputs":[[hex(raw),rows[raw]] for raw in ANCHORS],"registered_originals":len(rows)}


def first_only():
    """Inspect accepted knots and raw offers only up to the first qualifying incidence."""
    record=json.loads(git_bytes(TERMINAL,TERMINAL_SEAL,TERMINAL_SHA))
    base=exact.raw_knots(record["base"])
    _,initial=old_source()
    require(record["terminal_birth"]==LIMIT and len(base)==33 and len(record["births"])==LIMIT
            and exact.raw_knots(record["births"][:ANCHOR])==initial
            and tuple(record["births"][SOURCE_USE-1])==OLDER_SOURCE_LAW,"The supplied stream does not preserve birth 397 on 157")
    cut=SOURCE_USE
    candidate=None
    for cut in range(SOURCE_USE+1,LIMIT+1):
        law=tuple(record["births"][cut-1])
        if HOLDER in law:
            candidate=law
            break
    births=exact.raw_knots(record["births"][:cut])
    suffix=ref(record["phase_trace"],TERMINAL_SEAL)
    rows=[]
    for row in suffix["rows"]:
        rows.append(row)
        if row[1]==cut and row[5]=="accepted":
            break
    require(rows[-1][1]==cut and rows[-1][5]=="accepted","The raw stop is missing from the sealed accepted record")
    draw=rows[-1] if candidate else None
    counts=Counter(r[5] for r in rows)
    reasons=Counter(r[5]+"_"+r[6] for r in rows if r[6] is not None)
    replay_counts={"raw_offers":len(rows),"repeat_offers":counts["repeat"],"rejected_offers":counts["rejected"],"accepted_births":counts["accepted"]}
    replay_counts.update({key:reasons[key] for key in ("accepted_fresh","accepted_word_scan","rejected_three_held_laws","rejected_word_scan")})
    refusal=ref(record["phase_refusals"],TERMINAL_SEAL)["records"]
    trimmed={**suffix,"rows":rows,"raw_sha256_compact_json":exact.stamp(rows),"counts":replay_counts,
             "refusals":list(takewhile(lambda r:r["raw_draw"]<=rows[-1][0],refusal))}
    stream,reference_base,reference_births,restored=restore_archived()
    require((reference_base,reference_births)==(base,initial),"Independent proposer restoration uses another lower stage")
    raw_check=independent_raw(stream,births[ANCHOR:],trimmed,ANCHOR,RAW_OFFSET)
    after_source=[r for r in rows if r[1]>SOURCE_USE]
    on_holder=[r for r in after_source if HOLDER in r[4]]
    gates=prefix_gates(base,births,0)
    clock={"stopped_accepted_birth":cut,"first_use":cut if candidate else None,"raw_stop_draw":rows[-1][0],"raw_acceptance":draw,
           "complete_accepted_prefixes":gates,"checked_raw_prefix":raw_check,"inherited_raw_counts":restored["archived_raw_counts"],
           "complete_stage_sha256":exact.stamp(base+births),
           "last_phase_raw_through_cut_sha256":exact.stamp(rows),
           "post_397_raw_range":[after_source[0][0],after_source[-1][0]],
           "post_397_raw_dispositions":dict(Counter(r[5] for r in after_source)),"post_397_raw_rows_naming_157":on_holder,
           "post_397_157_rejection_receipts":[r for r in trimmed["refusals"] if r["raw_draw"] in {row[0] for row in on_holder if row[5]=="rejected"}]}
    if candidate is not None:
        previous=base+births[:-1]
        held=set(names(previous))
        new=set(candidate)-held
        pair,third=tuple(draw[2]),draw[3]
        donors=[(0 if i<len(base) else i-len(base)+1,law) for i,law in enumerate(previous) if set(pair)<=set(law)]
        require(draw[4]==list(candidate) and donors and set(pair)<=held and (not new or new=={third}=={max(held)+1}),
                "The reported raw use has no held sponsor or an unregistered fresh third")
        clock.update({"native_held_pair":pair,"first_prior_pair_sponsor":donors[0],"fresh_third":next(iter(new),None),
                      "knot":candidate,"ports":(HOLDER,*[name for name in candidate if name!=HOLDER]),
                      "intervening_accepted_births":cut-SOURCE_USE-1,
                      "first_name_births":[[name,0 if name in INPUTS else next(i for i,law in enumerate(births,1) if name in law)] for name in candidate]})
    return base,births,clock


def enumerate_ports(stage,quoted,ports,source=None):
    """Block only realized boundary words with every original value held."""
    width=max(max(names(stage)),max(ports))+1
    current=ports
    source_map=None
    formula=stage
    if source is not None:
        source_map={x:x if x in INPUTS else width+x for x in names(source)}
        require(set(source_map.values()) & set(names(stage))==set(INPUTS),"The intact 397 reference shares a grown distinction with the current system")
        formula=stage+tuple(tuple(source_map[x] for x in law) for law in source)
        current=(HOLDER,source_map[HOLDER],*ports[1:])
    guard0=max(max(names(formula)),*current)+2
    table={}
    with Cadical195(bootstrap_with=list(clauses(formula))) as solver:
        for j,(raw,sign) in enumerate(quoted.items()):
            fixed=pins(INPUTS,exact.as_word(raw,INPUTS))
            guard=guard0+j
            models={}
            while solver.solve(assumptions=fixed+(guard,)):
                merged=model(solver)
                physical=merged & ((1<<width)-1)
                word=exact.as_word(merged,current)
                require(physical&FULL_INPUT_MASK==raw and word not in models and all(admitted(physical,k) for k in stage),
                        "A projected state repeats, changes the original or violates a retained law")
                proof={"actual_state_hex":hex(physical)}
                if source_map is not None:
                    reference=sum(1 << x for x,y in source_map.items() if merged >> y & 1)
                    require(reference&FULL_INPUT_MASK==raw and word[1]==str(sign) and all(admitted(reference,k) for k in source),
                            "A literal copied source changes the frozen sign or original input")
                    proof["intact_397_reference_state_hex"]=hex(reference)
                models[word]=proof
                solver.add_clause((-guard,*(-lit for lit in pins(current,word))))
            solver.add_clause((-guard,))
            table[raw]=dict(sorted(models.items()))
    require(all({w.translate(FLIP) for w in models}==set(table[raw^FULL_INPUT_MASK]) for raw,models in table.items()),
            "An exact complementary projection has a missing opposite word")
    return table


def check_source_reading(base,births,cohort):
    source=base+births[:SOURCE_USE]
    older=base+births[:SOURCE_USE-1]
    omit198=base+births[:ANCHOR-1]+births[ANCHOR:SOURCE_USE]
    before,after,reopened=(enumerate_ports(stage,cohort,(HOLDER,)) for stage in (older,source,omit198))
    require(all(set(before[w])==set(reopened[w])=={"0","1"} and set(after[w])=={str(t)} for w,t in cohort.items()),
            "The twelve archived originals do not have the fixed-and-reopened source signature")
    return [{"original":raw,"before_397":before[raw],"after_397":after[raw],"prior_intervention_omit_198":reopened[raw]} for raw in cohort]


def read_use(base,births,clock,cohort):
    use=clock["first_use"]
    join=clock["knot"]
    ports=clock["ports"]
    pre,post=(base+births[:age] for age in (use-1,use))
    before,after=(enumerate_ports(stage,cohort,ports) for stage in (pre,post))
    data={}
    exposed={}
    totals=Counter()
    for raw,sign in cohort.items():
        old,new=before[raw],after[raw]
        equal=str(sign)*3
        require(all(w[0]==str(sign) for w in old) and set(new)==set(old)-{"000","111"},
                "The intact new law changes an inherited sign or removes a mixed boundary word")
        differs=bool(set(old)-set(new))
        if differs:
            require(equal in old,"A recorded loss is not the licensed equal tuple of this original word")
            exposed[raw]=sign
        status=("absent_before_use" if not old else "entire_original_erased_at_use" if not new else
                "survivor_loses_equal_word" if differs else "survivor_unchanged")
        totals[status]+=1
        changes=[]
        for idx,name in enumerate(ports[1:],1):
            prior={w[idx] for w in old}
            future={w[idx] for w in new}
            if old and new:
                if name==clock["fresh_third"]:
                    require(prior=={"0","1"},"A fresh coordinate was implicitly constrained before its birth")
                    kind="fresh_fixed_at_birth" if len(future)==1 else "fresh_born_open"
                elif len(future)<len(prior):
                    kind="old_partner_newly_fixed"
                else:
                    kind="old_partner_already_fixed" if len(future)==1 else "old_partner_still_open"
                changes.append({"name":name,"classification":kind,"values_before":sorted(prior),"values_after":sorted(future)})
        if clock["fresh_third"] is not None:
            idx=ports.index(clock["fresh_third"])
            require({w[:idx]+w[idx+1:] for w in old}=={w[:idx]+w[idx+1:] for w in new},
                    "A fresh birth removed an earlier old joint word rather than assigning its extension")
        data[raw]={"original":raw,"original_hex":hex(raw),"source_sign_157":sign,"before":old,"after":new,"effect":status,"partner_marginals":changes}
    released=[]
    opens_only=[]
    if exposed:
        read=base+births[:SOURCE_USE]
        omission=base+births[:SOURCE_USE-1]+births[SOURCE_USE:use]
        changed=enumerate_ports(omission,exposed,ports,source=read)
        for raw,t in exposed.items():
            table=changed[raw]
            key=str(1-t)+str(t)*3
            row=data[raw]
            row["literal_omit_397_four_port_words"]=table
            row["same_copied_equal_word_released"]=key in table
            row["partner_marginals_after_omit_only_397"]= [sorted({w[i] for w in table}) for i in (2,3)]
            if key in table:
                proof=table[key]
                physical=int(proof["actual_state_hex"],16)
                require((physical>>HOLDER)&1==1-t and admitted(physical,join) and not admitted(physical,OLDER_SOURCE_LAW),
                        "A reported restoration does not keep the later use and violate only the omitted source knot")
                prior_state=int(before[raw][str(t)*3]["actual_state_hex"],16)
                single=prior_state^(1<<HOLDER)
                by_single=hex(single) if all(admitted(single,k) for k in omission) and not admitted(single,OLDER_SOURCE_LAW) else None
                released.append(raw)
                row["complete_restoration_witness"]={**proof,"original_sign_in_intact_reference":t,
                   "physical_join_word":exact.as_word(physical,ports),"omitted_source_knot_word":exact.as_word(physical,OLDER_SOURCE_LAW),
                   "pre_use_state_hex":hex(prior_state),"restored_by_changing_only_157_hex":by_single}
            elif any(w[0]==str(1-t) for w in table):
                opens_only.append(raw)
    obstructed=[raw for raw,row in data.items() if row["before"] and raw not in exposed and
                all(any(w[i]!=str(row["source_sign_157"]) for i in (1,2)) for w in row["before"])]
    return {"same_original_effect_counts":dict(totals),"counts_by_partner_effect":dict(Counter((f"{r['name']} {r['classification']}" for row in data.values() for r in row["partner_marginals"]))),
            "observed_exposed_originals":list(exposed),"preexisting_partner_obstruction_in_surviving_inputs":obstructed,
            "omit_397_applies":bool(exposed),"restored_copied_equal_word_same_input":released,
            "restored_with_original_surviving_intact_use":[raw for raw in released if after[raw]],
            "restored_equal_and_original_word_erased_intact_use":[raw for raw in released if not after[raw]],
            "omission_opens_physical_157_without_restoring_equal":opens_only,
            "named_full_anchors":[data[raw] for raw in ANCHORS],"complete_signed_rows":list(data.values())}


def run(design):
    git_bytes(HERE.parent/"preregistration.md",design,check_worktree=False)
    git("merge-base","--is-ancestor",PRIOR_RESULTS_SEAL,design)
    cohort,source=pinned_cohort()
    base,births,clock=first_only()
    source["exact_fixed_original_source_witnesses"]=check_source_reading(base,births,cohort)
    current=read_use(base,births,clock,cohort) if clock["first_use"] is not None else None
    literal_obstruction = sum((raw>>21)&1!=sign for raw,sign in cohort.items()) if clock.get("ports",())[1:2]==(21,) else None
    receipt={"design_seal":design,"history_sha256":TERMINAL_SHA,"source":source,"clock":clock,"fixed_original_21_opposite_to_licensed_157":literal_obstruction,"result":current}
    atomic_record(HERE/"receipt.json",receipt)
    print(json.dumps({"use":clock["first_use"],"knot":clock.get("knot"),"literal_21_obstruction":literal_obstruction,
                      "result":{k:v for k,v in current.items() if k not in ("named_full_anchors","complete_signed_rows")} if current else None},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--design",required=True)
    run(parser.parse_args().design)
