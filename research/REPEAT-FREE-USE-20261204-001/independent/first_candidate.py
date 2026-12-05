"""Verify the first sealed raw-positive pause without reading a later offer."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json

from pysat.solvers import Glucose4

from chronology import all_accepted_gates
from issued_history import derive_where, origin_states, partner_table, release_panel
from issued_origin import FAMILY
from prefix_reader import OriginalWindow, determining_pairs, register_candidates
from starting_layer import HERE, ORIGINAL_MASK, admitted, clauses, exact, git_bytes, names, require


def first_positive(base,births):
    active=defaultdict(list)
    cache=OriginalWindow()
    observed=Counter()
    source_ages=[]
    for age,law in enumerate(births,1):
        before=base+births[:age-1]
        pending=sorted((r for x in law for r in active[x]),key=lambda v:(v["source_birth"],v["holder"],v["source_rank"]))
        local=determining_pairs(base,births,age,cache=cache)
        observed["original_representatives_examined_across_prefixes"]+=local["screened"]
        observed["all_old_eligible_sources_prefixes"]+=int(bool(local["screened"]))
        for holder,pairs in local["first_pairs"].items():
            if not pairs:
                continue
            source_ages.append([age,holder,local["total_new_pairs_by_holder"][holder]])
            options=register_candidates(before+(law,),base,holder,pairs)
            for rank,r in enumerate(options["retained"],1):
                active[holder].append({"source_birth":age,"holder":holder,"source_rank":rank,**r})
                observed["registered_source_rows"]+=1
        if not set(law)<=set(names(before)):
            observed["fresh_partner_incidences"]+=len(pending)
            continue
        if not pending:
            continue
        with Glucose4(bootstrap_with=list(clauses(before))) as solver:
            for row in pending:
                observed["all_old_incidences"]+=1
                holder=row["holder"]
                ports=tuple(x for x in law if x!=holder)
                opportunity=partner_table(solver,ports,row)
                if len(opportunity[0])<4:
                    observed["incomplete_uses"]+=1
                    continue
                observed["first_eligible_uses"]+=1
                census,released,states,table=release_panel(base,births,age,row,ports)
                active[holder].remove(row)
                if released:
                    return age,row,ports,census,released,states,table,dict(observed),source_ages
    raise ValueError("No raw-positive fixed prefix before the supplied pause")


def verify_witnesses(record,base,births,holder,ports,row,released):
    pre=base+births[:row["source_birth"]]
    actual=base+births
    support=row["support"]
    by_bin=set()
    for sample in record["actual_witnesses"]:
        i,=sample["deleted_start_indices"]
        b=sample["bin_index"]
        a,t=row["anchors"][b]
        raw,ref=(int(sample[k],16) for k in ("actual_state_hex","reference_state_hex"))
        require(i in released and sample["deleted_knot"]==list(base[i]) and sample["reference_holder"]==t and sample["anchor"]==a
                and (ref>>holder)&1==t and exact.as_word(raw,(holder,*ports))==sample["actual_join_word"]==str(1-t)+str(t)*2
                and exact.as_word(raw,support)==exact.as_word(ref,support)==exact.as_word(a,support)==sample["support_word"]
                and raw.bit_length()<=max(names(actual))+1 and ref.bit_length()<=max(names(pre))+1
                and [j for j,k in enumerate(base) if not admitted(raw,k)]==sample["violated_start_indices"]==[i]
                and all(admitted(raw,k) for k in births) and all(admitted(ref,k) for k in pre)
                and raw&ORIGINAL_MASK==int(sample["actual_original_word_hex"],16) and ref&ORIGINAL_MASK==int(sample["reference_original_word_hex"],16)
                and sample["equal_word"]==str(t)*3 and not sample["actual_full_original_word_feasible_intact"],
                "A claimed literal release does not violate exactly the correct original knot or changes a shared pin")
        by_bin.add((i,b))
    require(by_bin=={(i,b) for i in released for b in range(2)} and len(record["actual_witnesses"])==len(by_bin),
            "The positive candidate skips a signed exact release or duplicates one")
    return sorted(by_bin)


def run(freeze,expected):
    git_bytes(HERE.parent/"preregistration.md",freeze)
    path=FAMILY/"readings/candidates"/f"{expected}.json"
    payload=path.read_bytes()
    require(sha256(payload).hexdigest()==expected,"The first paused candidate does not match its exact immutable bytes")
    record=json.loads(payload)
    donor=json.loads((HERE/"origin_replay.json").read_text())
    base,births=(exact.raw_knots(record[k]) for k in ("base","births"))
    require(donor["frozen_design"]==freeze and exact.stamp(base)==donor["selected_ordered_start_sha256"]
            and record["use"]==len(births) and record["pre_use"]==len(births)-1 and len(births)<=600,
            "The candidate opens more than its paused prefix or substitutes the selected original base")
    gates=all_accepted_gates(base,births)
    age,row,ports,cuts,released,states,table,counts,sources=first_positive(base,births)
    holder=row["holder"]
    source=record["source_reading"]
    require(age==record["use"]==len(births) and holder==record["holder"] and row["source_birth"]==record["source_birth"]
            and row["source_rank"]==record["rank"] and tuple(record["ports"])==ports and record["raw_positive_rank"]==1
            and derive_where(row)=={k:source[k] for k in derive_where(row)}
            and cuts==record["signed_equal_allowed_by_zero_based_start_index"] and released==record["qualifying_raw_cut_indices"],
            "Independent direct-prefix ranking found an earlier raw-positive or different signed cut")
    origin_states(source,base,births,row)
    offer=record["use_offer"]
    pair=tuple(offer["held_pair"])
    previous=base+births[:-1]
    supporters=[(i if i<len(base) else i-len(base)+1,k) for i,k in enumerate(previous) if set(pair)<=set(k)]
    require(offer["birth"]==age and supporters and tuple(sorted(pair+(offer["third"],)))==tuple(offer["knot"])==births[-1]
            and list(pair)==record["sponsor_pair"] and offer["verdict"]=="accepted",
            "The saved first use is not a legal actual offer on its exact previously held pair")
    proofs=verify_witnesses(record,base,births,holder,ports,row,released)
    receipt={"frozen_design":freeze,"first_positive_candidate_sha256":expected,"only_read_through_candidate_birth":age,
             "direct_prefix_replay_counts":counts,"determination_events_in_order":sources,"held_pair_in_actual_predecessor":supporters,
             "holder_introduced_at":next(i for i,k in enumerate(births,1) if holder in k),"source_licenses":derive_where(row),
             "all_source_single_omissions_releasing_wrong_sign":row["exact_source_opening_indices"],"all_accepted_prefixes":gates,
             "actual_literal_table":table,"literal_singleton_panel":cuts,"actual_releasing_start_indices":released,
             "both_signed_issued_full_release_states":proofs,"independent_full_release_states":states}
    (HERE/"first_candidate_replay.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps({"birth":age,"source":derive_where(row),"source_cuts":row["exact_source_opening_indices"],
                      "actual_cuts":released,"earlier_chronological_counts":counts,"source_events":sources},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze",required=True)
    parser.add_argument("--sha",required=True)
    args=parser.parse_args()
    run(args.freeze,args.sha)
