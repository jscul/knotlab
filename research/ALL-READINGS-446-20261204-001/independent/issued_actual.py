"""Check the sealed birth-446 stop and every issued actual state and table."""

import argparse
import gzip
from hashlib import sha256
from itertools import product
import json
import sys

from pysat.solvers import Glucose4

from literal_scan import (AGE, ALL, FULL_INPUT_MASK, HERE, HOLDER, MIXED, OLD_SIGNATURE, PORTS, PRIOR_REVIEW,
                          RANK_ORDER_SHA, ROOT, SOURCE_USE, admitted, atomic_record, clauses, exact, frozen_prefix,
                          git, git_bytes, known_ranks, names, pins, require)

sys.path.insert(0,str(PRIOR_REVIEW))
from replay_446 import audit_raw_to_stop
sys.path.pop(0)


FAMILY=ROOT/"artifacts/ALL-READINGS-446-20261204-001/ALL-READINGS-446-20261204-001-E001_remaining_readings"
ACTUAL=FAMILY/"actual"
DESIGN="f86cd75e348159379de9eb95f2365d5c9baa456f"
ACTUAL_SEAL="35e75447b13ed485d5cc97757984accf8a0456bd"
ALL_FOUR=tuple("".join(w) for w in product("01",repeat=4))


def issued(path,revision,manifest,digest=None):
    payload=git_bytes(path,revision,digest)
    manifest[str(path.relative_to(ROOT))]=sha256(payload).hexdigest()
    return json.loads(gzip.decompress(payload) if path.suffix==".gz" else payload)


def relative(path,reference):
    require(reference["path"]==str(path.relative_to(ROOT)),"An issued panel refers to a different archived file")
    return reference["sha256"]


def within(state,columns,stage):
    return state>=0 and state.bit_length()<=max(columns)+1 and all(admitted(state,k) for k in stage)


def word_record(table,words,alphabet):
    require(table["words"]==list(words) and table["mask"]==sum(1<<int(w,2) for w in words),
            "A stored projected word list or bit mask disagrees with an independent sign query")
    if "unsat_words" in table:
        require(table["unsat_words"]==[w for w in alphabet if w not in words]
                and table["sat_queries"]==len(words) and table["unsat_queries"]==len(alphabet)-len(words),
                "An issued SAT or UNSAT count disagrees with its complete finite table")


def verify_tables(report,pre,post,reference,support):
    """Factor through pins already held fixed, then check joined words and both full models."""
    require(tuple(report["support"])==support and tuple(report["joining"])==PORTS and report["holder"]==HOLDER
            and report["stage_sha256"]=={k:exact.stamp(stage) for k,stage in (("reference",reference),("before",pre),("after",post))},
            "A full issued table instead uses mismatched names or ordered rosters")
    reference_names=names(reference)
    actual_names=names(post)
    require(report["state_name_counts"]=={"reference":len(reference_names),"actual_before":len(names(pre)),"actual_after":len(actual_names)}
            and report["joint_word_order"]==["actual_holder","copied_holder","actual_port0","actual_port1"],
            "An issued table changes state width or projected word order")
    counts={"full_joined_witnesses":0,"negative_joined_cells":0,"unconditioned_witnesses":0}
    by_phase={phase:{k:set() for k in ("joint","raw","substituted")} for phase in ("before","after")}
    by_bin=[]
    with Glucose4(bootstrap_with=list(clauses(reference))) as fixed_reference:
        for row,(anchor,t) in zip(report["bins"],OLD_SIGNATURE.items(),strict=True):
            support_word=exact.as_word(anchor,support)
            held=pins(support,support_word)
            require(int(row["target_hex"],16)==anchor and row["support_word"]==support_word
                    and [s for s in (0,1) if fixed_reference.solve(assumptions=held+pins((HOLDER,),str(s)))]==[t],
                    "The intact 397 source does not supply exactly the identified signed bin")
            phases={}
            for phase,stage in (("before",pre),("after",post)):
                with Glucose4(bootstrap_with=list(clauses(stage))) as current:
                    physical=tuple(w for w in ALL if current.solve(assumptions=held+pins(PORTS,w)))
                joined=tuple(w[0]+str(t)+w[1:] for w in physical)
                translated=tuple(sorted({w[1:] for w in joined}))
                values={"joint":joined,"raw":physical,"substituted":translated}
                phases[phase]=values
                block=row[phase]
                for k,words in values.items():
                    word_record(block[k],words,ALL_FOUR if k=="joint" else ALL)
                    by_phase[phase][k].update(words)
                stored=block["joint"]["states_by_word"]
                require(set(stored)==set(joined),"Issued states do not cover every satisfiable four-bit word")
                for word,item in stored.items():
                    actual,copy=(int(item[k],16) for k in ("actual_hex","reference_hex"))
                    require(within(actual,actual_names,stage) and within(copy,reference_names,reference)
                            and exact.as_word(actual,support)==exact.as_word(copy,support)==support_word
                            and exact.as_word(actual,(HOLDER,))+exact.as_word(copy,(HOLDER,))+exact.as_word(actual,PORTS[1:])==word,
                            "An issued complete witness changes a retained law, shared pin or observed bit")
                counts["full_joined_witnesses"]+=len(joined)
                counts["negative_joined_cells"]+=16-len(joined)
            by_bin.append(phases)
    for phase,stage,words in (("before",pre,ALL),("after",post,MIXED)):
        for k,union in by_phase[phase].items():
            word_record(report["pooled"][phase][k],tuple(sorted(union)),ALL_FOUR if k=="joint" else ALL)
        with Glucose4(bootstrap_with=list(clauses(stage))) as raw_solver:
            checked=tuple(w for w in ALL if raw_solver.solve(assumptions=pins(PORTS,w)))
        require(checked==words,"The unconditioned physical offer does not give the full 8 to 6 table")
        unconditioned=report["unconditioned_raw"][phase]
        word_record(unconditioned,checked,ALL)
        require(set(unconditioned["states_by_word"])==set(checked),"An unconditional word lacks its full state")
        for word,item in unconditioned["states_by_word"].items():
            state=int(item["actual_hex"],16)
            require(within(state,actual_names,stage) and exact.as_word(state,PORTS)==word,
                    "An unconditioned full-state certificate changes its word or breaks a retained knot")
        counts["unconditioned_witnesses"]+=len(checked)
    return counts,by_bin


def verify_release(record,base,births,source,support):
    i,=record["deleted_start_indices"]
    actual,reference=(int(record[k],16) for k in ("actual_state_hex","reference_state_hex"))
    raw,t=list(OLD_SIGNATURE.items())[record["bin_index"]]
    current=base[:i]+base[i+1:]+births
    actual_original,source_original=(state&FULL_INPUT_MASK for state in (actual,reference))
    require(record["reference_holder"]==t and record["anchor"]==raw and record["equal_word"]==str(t)*3
            and within(actual,names(base+births),current) and within(reference,names(source),source)
            and record["deleted_knot"]==list(base[i]) and [j for j,k in enumerate(base) if not admitted(actual,k)]==[i]
            and record["violated_start_indices"]==[i] and not record["actual_full_original_word_feasible_intact"]
            and actual_original==int(record["actual_original_word_hex"],16) and source_original==int(record["reference_original_word_hex"],16)
            and exact.as_word(actual,support)==exact.as_word(reference,support)==exact.as_word(raw,support)==record["support_word"]
            and actual_original!=raw and record["actual_holder"]==1-t and (reference>>HOLDER)&1==t
            and exact.as_word(actual,PORTS)==record["actual_join_word"]==str(1-t)+str(t)*2,
            "An issued release cannot be reconstructed from the same signed source and one exact current starting omission")
    return {"starting_index":i,"sign":t,"actual_original_hex":hex(actual_original),"issued_original_is_forbidden_by_omitted_knot":True,
            "actual_bits_held_fixed_for_control":len(names(base+births)),"equal_substituted_word":record["equal_word"]}


def run(revision):
    git("merge-base","--is-ancestor",ACTUAL_SEAL,revision)
    git("merge-base","--is-ancestor",DESIGN,revision)
    raw,base,births=frozen_prefix()
    source=base+births[:SOURCE_USE]
    local=json.loads((HERE/"first_physical_scan_receipt.json").read_text())
    choices,prior=known_ranks()
    manifest={}
    rank_dir=ACTUAL/"rank-0003"
    chosen=issued(rank_dir/"selection.json",revision,manifest)
    scan=issued(ACTUAL/"scan-after-0001.json.gz",revision,manifest,relative(ACTUAL/"scan-after-0001.json.gz",chosen["raw_scan"]))
    panel=issued(rank_dir/"deletions.json",revision,manifest,
                 digest=None)
    relative(rank_dir/"selection.json",panel["selection"])
    require(panel["selection"]["sha256"]==manifest[str((rank_dir/"selection.json").relative_to(ROOT))],"The cut panel refers to a different positive selection")
    baseline=issued(rank_dir/"literal_baseline.json.gz",revision,manifest,relative(rank_dir/"literal_baseline.json.gz",panel["literal_baseline"]))
    complete=issued(rank_dir/"deletion_states.json.gz",revision,manifest,relative(rank_dir/"deletion_states.json.gz",panel["all_full_states"]))
    require(local["design_seal"]==chosen["design"]["commit"]==scan["design"]["commit"]==DESIGN
            and scan["frozen_remaining_eligible_order_sha256"]==prior["remaining_rank_order_sha256"]==RANK_ORDER_SHA
            and scan["initial_previous_rank"]==1 and scan["terminal_positive_rank"]==scan["last_rank_visited"]==chosen["rank"]==panel["rank"]==3
            and scan["number_of_complete_actual_cut_panels"]==2 and local["examined_registered_ranks"]==[2,3]
            and exact.raw_knots(chosen["base"])==exact.raw_knots(panel["base"])==base and exact.raw_knots(chosen["births"])==births
            and chosen["complete_stage_sha256"]==panel["complete_stage_sha256"]==exact.stamp(base+births)
            and chosen["source_stage_sha256"]==panel["reference_stage_sha256"]==exact.stamp(source)
            and chosen["anchors"]==panel["anchors"]==list(OLD_SIGNATURE) and chosen["licensed_signs"]==panel["licensed_signs"]==list(OLD_SIGNATURE.values())
            and chosen["use"]==panel["use_birth"]==AGE and chosen["pre_use"]==AGE-1 and chosen["source_birth"]==panel["reference_birth"]==SOURCE_USE,
            "The registered stop, selected source, actual clock, or ordered roster has changed")
    for (rank,support),comparison,reported in zip(choices[:2],local["complete_prefix_of_scored_panels"],scan["panels"],strict=True):
        rows=reported["signed_equal_allowed_by_zero_based_start_index"]
        masks=[sum(1<<i for i,r in enumerate(rows) if r[k]) for k in (0,1)]
        require(reported["rank"]==comparison["ranking_ordinal"]==rank and tuple(reported["support"])==tuple(comparison["retained_originals"])==support
                and len(rows)==33 and masks==comparison["release_masks_per_sign_bin"] and all(a==b for a,b in rows)
                and reported["releasing_start_indices"]==[i for i,r in enumerate(rows) if r[0]],
                "A complete issued ordered panel differs from the independent 66 signed tests")
    clock=audit_raw_to_stop(raw,base,births)
    last,=clock["actual_accepted_use_clocks"][-1:]
    require(last["raw_row"]==chosen["raw_clock"]["final_offer"] and last["raw_row"][:4]==[1621,446,[75,157],156]
            and last["first_held_sponsor"]==(351,(75,104,157)) and chosen["raw_clock"]["sponsor"]==[{"birth":351,"knot":[75,104,157]}],
            "The selected use is no longer the actual supported proposal at the saved raw clock")
    support=tuple(chosen["support"])
    tally,_=verify_tables(baseline,base+births[:-1],base+births,source,support)
    require(baseline["binding"] and baseline["canonical_knot"]["is_knot"],"The exact intact conditioned table fails the recorded knot criterion")
    for i,(extra,summary) in enumerate(zip(complete["raw_single_deletion_stage_tables"],panel["cut_rows"],strict=True)):
        current=base[:i]+base[i+1:]
        require(extra["deletion"]==i and summary["deleted_start_indices"]==[i] and extra["removed"]==summary["removed"]==list(base[i])
                and summary["physical_stage_sha256"]==exact.stamp(current+births),"A cut row replaces a different law")
        counts,tables=verify_tables(extra["literal_tables"],current+births[:-1],current+births,source,support)
        observed=[]
        for j,((_,t),phase,b) in enumerate(zip(OLD_SIGNATURE.items(),tables,summary["bins"],strict=True)):
            equal=str(t)*3 in phase["after"]["substituted"]
            observed.append(equal)
            require(b["bin_index"]==j and b["reference_holder"]==t and b["released"]==equal
                    and b["reference_and_ports_before"]==list(phase["before"]["substituted"])
                    and b["reference_and_ports_after"]==list(phase["after"]["substituted"])
                    and b["physical_triple_before"]==list(phase["before"]["raw"]) and b["physical_triple_after"]==list(phase["after"]["raw"])
                    and b["joint_after"]==list(phase["after"]["joint"]),"An issued summary changes its certified physical or copied table")
        require(observed==summary["equal_word_allowed"]==scan["panels"][-1]["signed_equal_allowed_by_zero_based_start_index"][i],
                "The exact issue and stopping panels do not agree on a signed release")
        for k,v in counts.items():
            tally[k]+=v
    releases=panel["release_witnesses"]
    require(releases==chosen["actual_witnesses"]==scan["panels"][-1]["release_witnesses"] and len(releases)==6
            and chosen["qualifying_raw_cut_indices"]==panel["releasing_start_indices"]==[1,4,7],"An issued matched-control input was omitted or changed")
    checked=[verify_release(r,base,births,source,support) for r in releases]
    require({(r["starting_index"],r["sign"]) for r in checked}==set(product((1,4,7),(0,1))),"The six literal release identities repeat or omit a cell")
    receipt={"actual_seal":revision,"original_stopping_seal":ACTUAL_SEAL,"design_seal":DESIGN,"issued_files":manifest,
             "registered_rank_order_sha256":RANK_ORDER_SHA,"available_remaining_ranks":300,"visited_remaining_ranks":[2,3],
             "unread_remaining_ranks":298,"actual_signed_cells":132,"rank_3_pins":support,"rank_3_literal_rows":tally,
             "rank_3_releasing_indices":[1,4,7],"verified_release_states":checked,"actual_raw_offer":last,"exact_prior_prefix_gates":local["actual_prefix_gate_check"]}
    atomic_record(HERE/"issued_actual_receipt.json",receipt)
    print(json.dumps(receipt,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal",default=ACTUAL_SEAL)
    run(parser.parse_args().seal)
