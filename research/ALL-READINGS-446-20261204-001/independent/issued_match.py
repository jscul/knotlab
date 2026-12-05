"""Check the sealed fresh-pair control and exact full-original releases at rank three."""

import argparse
from collections import defaultdict
from itertools import combinations
import json
import sys

from pysat.solvers import Cadical195, Glucose4

from issued_actual import ACTUAL, ACTUAL_SEAL, FAMILY, issued, verify_release, within
from literal_scan import (ALL, FULL_INPUT_MASK, HERE, HOLDER, MIXED, OLD_SIGNATURE, PORTS, PRIOR_REVIEW, ROOT,
                          SOURCE_USE, admitted, atomic_record, clauses, exact, frozen_prefix, git, git_bytes, names, pins, require)

sys.path.insert(0,str(PRIOR_REVIEW))
from private_446 import audit_compared_rosters
sys.path.pop(0)


MATCH=FAMILY/"control/rank-003"
MATCH_SEAL="78ea9560957efb4200425ba4196df68d52a47fa1"
MATCH_SHA="76a0856ccfea07427be3b8b63dea5f5769e30b271d066f2ce1fc588748261039"
DELETIONS_SHA="4fc733136c8375e3c6da0137e699e9486463876b50e06ecf452c581c8265dc8c"
ORIGINALS=tuple(range(27))
POSITIVE_CUTS=(1,4,7)


def query_signs(stage,held,holder):
    with Glucose4(bootstrap_with=list(clauses(stage))) as solver:
        return [t for t in (0,1) if solver.solve(assumptions=held+pins((holder,),str(t)))]


def replay_core(base,births,support,core):
    source=base+births[:SOURCE_USE]
    old=base+births[:-1]
    begin=max(names(old))+1
    require(core["source_age"]==SOURCE_USE and core["source_digest"]==exact.stamp(source)
            and core["raw_pre_use_digest"]==exact.stamp(old) and core["support"]==list(support)
            and core["first_fresh"]==begin and core["source_count"]==len(source) and core["source_origin"]["source_index"]==len(source)-1,
            "A private reading came from a later source or a different actual prefix")
    order=core["order"]
    keep=set(range(len(source)))
    if order!="full":
        require(order in ("ascending","descending"),"Unregistered choice of source law order")
        guards=tuple(range(max(names(source))+2,max(names(source))+2+len(source)))
        formula=[(-g,*c) for g,law in zip(guards,source,strict=True) for c in clauses((law,))]
        attempted=sorted(keep,reverse=order=="descending")
        require(attempted==core["attempted_source_indices"],"A private reading was built out of the frozen order")
        with Cadical195(bootstrap_with=formula) as solver:
            for i in attempted:
                remaining=keep-{i}
                switches=tuple(guards[j] for j in sorted(remaining))
                wrong=[]
                for bin_index,(anchor,t) in enumerate(OLD_SIGNATURE.items()):
                    held=pins(support,exact.as_word(anchor,support))+pins((HOLDER,),str(1-t))
                    if solver.solve(assumptions=switches+held):
                        wrong.append(bin_index)
                if wrong:
                    w=core["minimality_witnesses"][str(i)]
                    anchor,t=list(OLD_SIGNATURE.items())[w["bin_index"]]
                    state=int(w["source_state_hex"],16)
                    require(w["bin_index"] in wrong and w["wrong_sign"]==1-t and (state>>HOLDER)&1==1-t
                            and exact.as_word(state,support)==exact.as_word(anchor,support)
                            and within(state,names(source),tuple(source[j] for j in remaining)) and not admitted(state,source[i]),
                            "An issued private core thinning witness breaks another retained source law")
                else:
                    keep=remaining
        require(set(map(int,core["minimality_witnesses"]))==keep,"Missing private-source thinning witnesses")
    indices=sorted(keep)
    require(indices==core["source_indices"] and len(source)-1 in indices,"The reproduced source thinning changes the actual core")
    hidden=sorted(set(names(tuple(source[i] for i in indices)))-set(support))
    rename={x:begin+j for j,x in enumerate(hidden)}
    private=tuple(tuple(sorted(rename.get(x,x) for x in source[i])) for i in indices)
    q=rename[HOLDER]
    require(core["fresh_name_map"]=={str(x):v for x,v in rename.items()} and core["q"]==q and exact.raw_knots(core["private_laws"])==private
            and set(names(old)).intersection(names(private))==set(support)==set(core["shared_names"])
            and core["private_source_birth"]==list(private[-1]) and not set(private)&set(old),
            "A relabelled private law leaks an unheld original name, a grown name or a starting knot verbatim")
    pairs=defaultdict(list)
    for i,law in zip(indices,private,strict=True):
        for pair in combinations((x for x in law if x>=begin),2):
            pairs[pair].append(i)
    group={q}
    while True:
        add={x for pair in pairs if group.intersection(pair) for x in pair}-group
        if not add:
            break
        group.update(add)
    repeated=[{"fresh_pair":list(pair),"source_indices":ids} for pair,ids in sorted(pairs.items()) if len(ids)>1]
    connected=[row for row in repeated if set(row["fresh_pair"])<=group]
    require(repeated==core["repeated_fresh_pairs"] and connected==core["q_component_repeated_pairs"]
            and bool(connected)==core["structural_eligible"],"The source copy lacks its recorded repeated fresh pair component")
    for b,(anchor,t) in enumerate(OLD_SIGNATURE.items()):
        held=pins(support,exact.as_word(anchor,support))
        before_originals={rename.get(x,x):(anchor>>x)&1 for x in ORIGINALS if x in rename or x in support}
        pre_pins=pins(tuple(before_originals),"".join(str(v) for v in before_originals.values()))
        require(query_signs(private,held,q)==[t] and core["standalone_holder_masks"][b]==1<<t
                and query_signs(private[:-1],pre_pins,q)==[0,1],"The isolated relabelled source changed its licensed sign or lost its original before control")
    return indices,rename,private,connected


def held_pairs(stage):
    return {p for k in stage for p in combinations(k,2)}


def funding(base,births,private,indices,arm,sponsor,upper):
    old=base+births[:-1]
    seed=held_pairs(old)
    pairs=set(seed)
    known=set(names(old))
    rows=[]
    for i,law in zip(indices,private,strict=True):
        supported=pairs.intersection(combinations(law,2))
        fresh=sorted(set(law)-known)
        admissible=bool(supported) and (not fresh or fresh==[max(known)+1])
        rows.append({"source_index":i,"law":list(law),"held_pairs_before":[list(p) for p in sorted(supported)],
                     "fresh_names":fresh,"funded_with_next_fresh_rule":admissible})
        pairs.update(combinations(law,2))
        known.update(law)
    # Reachability for this fixed source roster, waiving next-fresh numbering.
    remaining=dict(zip(indices,private,strict=True))
    while True:
        reached=[i for i,k in remaining.items() if seed.intersection(combinations(k,2))]
        if not reached:
            break
        for i in reached:
            seed.update(combinations(remaining.pop(i),2))
    ledger=arm["constructed_source_funding"]
    summary={"written_core_laws":len(rows),"held_pair_in_written_order":sum(bool(r["held_pairs_before"]) for r in rows),
             "also_next_fresh_in_written_order":sum(r["funded_with_next_fresh_rule"] for r in rows),
             "unreachable_core_indices_even_waiving_fresh_numbering":list(remaining)}
    require(ledger["rows"]==rows and ledger["total"]==summary["written_core_laws"]
            and ledger["already_held_pair_in_recorded_order"]==summary["held_pair_in_written_order"]
            and ledger["funded_and_fresh_name_order_in_recorded_order"]==summary["also_next_fresh_in_written_order"]
            and ledger["cannot_be_paid_even_reordering_these_source_laws"]==list(remaining),"Private construction funding was misclassified")
    require(not pairs.intersection(combinations(upper,2)) and set(sponsor+upper)<=known,
            "The registered no-sponsor alternative or known-name native status differs")
    given=[]
    for law in (sponsor,upper):
        supported=pairs.intersection(combinations(law,2))
        require(bool(supported),"The diagnostic sponsor or final knot has no held pair")
        given.append({"law":list(law),"held_pairs_before":[list(p) for p in sorted(supported)]})
        pairs.update(combinations(law,2))
    raw_pair=(75,104)
    age=next(j for j,k in enumerate(births[:-1],1) if set(raw_pair)<=set(k))
    require(age==208 and arm["ledger"]==given and arm["all_sponsor_offers_funded"]
            and births[350]==(75,104,HOLDER) and tuple(given[0]["held_pairs_before"][0])==raw_pair,"The translated 351 sponsor is not paid by the recorded actual pair")
    return {**summary,"actual_sponsor_pair_first_birth":age,"translated_and_final_offers":given}


def returning_originals(report,base,births,support,full_releases):
    result=[]
    require(report["rank"]==3 and tuple(report["support"])==support and report["actual_seal"]==ACTUAL_SEAL and
            [row["start_index"] for row in report["distinct_releasing_originals_per_cut"]]==list(POSITIVE_CUTS),"The explanatory check changed the selected actual cuts")
    for row in report["distinct_releasing_originals_per_cut"]:
        i=row["start_index"]
        actual_base=base[:i]+base[i+1:]
        actual=actual_base+births
        require(row["omitted_starting_knot"]==list(base[i]),"Returning-original row omits a different actual knot")
        values=[]
        for report_bin,(anchor,t) in zip(row["bins"],OLD_SIGNATURE.items(),strict=True):
            entry,=report_bin["originals"]
            original=int(entry["original"],16)
            witnessed=int(entry["full_raw_state_at_446"],16)
            held=pins(support,exact.as_word(anchor,support))+pins(PORTS,str(1-t)+str(t)*2)
            original_pins=pins(ORIGINALS,exact.as_word(original,ORIGINALS))
            with Glucose4(bootstrap_with=list(clauses(actual))) as solver:
                require(solver.solve(assumptions=held+original_pins),"The issued exact full original has no released state")
                solver.add_clause(tuple(-lit for lit in original_pins))
                require(not solver.solve(assumptions=held),"A second complete original word can give this same registered release")
            changes=[x for x in ORIGINALS if (anchor^original)>>x&1]
            source_signs=query_signs(actual_base+births[:SOURCE_USE],original_pins,HOLDER)
            require(original==full_releases[(i,t)] and witnessed&FULL_INPUT_MASK==original and within(witnessed,names(actual),actual)
                    and exact.as_word(witnessed,PORTS)==str(1-t)+str(t)*2 and not admitted(witnessed,base[i])
                    and exact.as_word(original,support)==exact.as_word(anchor,support) and source_signs==entry["physical_157_at_397"]==[0,1]
                    and int(report_bin["anchor"],16)==anchor and report_bin["reference_157"]==t and report_bin["count"]==1
                    and report_bin["source_sign_counts"]=={"01":1} and list(map(lambda s:int(s,16),report_bin["all_nearest_originals"]))==[original]
                    and changes==entry["changed_from_anchor"] and len(changes)==report_bin["minimum_original_changes_from_anchor"]
                    and entry["omitted_knot_values"]==[int(c) for c in exact.as_word(original,base[i])],
                    "The unique releasing complete original changes an issued value, source sign or actual omitted knot")
            previous={k:[x for x in support if x in changes] for k,support in report["earlier_rank_pins"].items()}
            require(all(previous.values()),"The returning original would also occupy an earlier tested bin")
            values.append({"licensed_sign":t,"complete_original_hex":hex(original),"change_count_from_anchor":len(changes),
                           "both_physical_157_signs_at_397_same_cut":True,"different_earlier_pins":previous})
        require(int(values[0]["complete_original_hex"],16)^int(values[1]["complete_original_hex"],16)==FULL_INPUT_MASK,
                "The two singleton original returns are not exact complements")
        result.append({"starting_index":i,"omitted_knot":base[i],"bins":values})
    return result


def source_explanation(proof,base,births,support,cores):
    reference=base+births[:SOURCE_USE]
    require(proof["selection_seal"]==ACTUAL_SEAL and proof["core_seal"]==MATCH_SEAL and tuple(proof["support"])==support,
            "The shorter source proof changes the signed source definition")
    results=[]
    for entry,replay,order in zip(proof["sufficient_source_subsets"],cores,("descending","ascending"),strict=True):
        indices=replay[0]
        raw=tuple(reference[i] for i in indices)
        heads=[i for i in indices if i<len(base)]
        tail=[i-len(base)+1 for i in indices if i>=len(base)]
        signs=[query_signs(raw,pins(support,exact.as_word(anchor,support)),HOLDER) for anchor in OLD_SIGNATURE]
        require(entry=={"order":order,"law_count":len(raw),"starting_indices":heads,"grown_births":tail}
                and signs==[[t] for t in OLD_SIGNATURE.values()],"A claimed sufficient raw-name source subset cannot supply both licensed readings")
        results.append({**entry,"ordered_raw_source_subset_sha256":exact.stamp(raw),"physical_157_signs":signs})
    common=sorted(set(results[0]["starting_indices"])&set(results[1]["starting_indices"]))
    require(common==proof["common_starting_indices"]==proof["verified_positive_source_cuts"]==list(POSITIVE_CUTS)
            and len(base)-len(common)==proof["verified_other_source_cuts_from_sufficient_subsets"]==30,"The paired sufficient source subrosters cover a different set of starting omissions")
    used=set()
    declared={reference[i] for i in cores[0][0]}
    for row,(anchor,t) in zip(proof["explicit_14_law_explanation"],OLD_SIGNATURE.items(),strict=True):
        held={int(k):v for k,v in row["pins"].items()}
        require(held=={x:(anchor>>x)&1 for x in support} and int(row["original_anchor"],16)==anchor,"The 14-law deduction starts from the wrong pinned bits")

        def propagate(steps,values):
            for entry in steps:
                law=tuple(entry["law"])
                x,value=entry["forced_name"],entry["value"]
                require(law in declared and x in law and x not in values,"The deduction uses an absent law or overwrites a known sign")
                a,b=[v for v in law if v!=x]
                require(a in values and b in values and values[a]==values[b]==1-value,"A deduction lacks the two equal antecedents of a NAE law")
                values[x]=value
                used.add(law)

        propagate(row["deductions"],held)
        require(row["trial_30"]==t and 30 not in held,"The trial alternate signs a previously determined distinction")
        trial={**held,30:t}
        propagate(row["conditional_deductions"],trial)
        opposed=tuple(row["contradicted_birth_104"])
        require(opposed==births[103] and opposed in declared and [trial[x] for x in opposed]==row["forbidden_values"]==[t]*3
                and row["therefore_30"]==1-t,"The rejected trial sign does not contradict the actual earlier knot")
        used.add(opposed)
        held[30]=1-t
        propagate(row["birth_397"],held)
        require(held[HOLDER]==t and tuple(row["birth_397"][0]["law"])==births[SOURCE_USE-1],"The short proof ends at a different physical holder")
    require(used==declared,"The reported 14-law derivation does not cover its written sufficient roster")
    return {"raw_named_sufficient_sources":results,"common_starting_indices":common,"other_single_cuts_keeping_a_source_whole":30,
            "all_14_literal_nae_steps_verified_on_both_bins":True}


def run(revision):
    git("merge-base","--is-ancestor",ACTUAL_SEAL,MATCH_SEAL)
    git("merge-base","--is-ancestor",MATCH_SEAL,revision)
    _,base,births=frozen_prefix()
    matched_files={}
    sealed=issued(MATCH/"selection.json",MATCH_SEAL,matched_files,MATCH_SHA)
    chosen=sealed["selected"]
    panel=issued(ACTUAL/"rank-0003/deletions.json",ACTUAL_SEAL,matched_files,sealed["candidate_sha256"])
    primary=issued(ACTUAL/"rank-0003/selection.json",ACTUAL_SEAL,matched_files,sealed["actual_selection_sha256"])
    arm=issued(MATCH/chosen["arm_file"],MATCH_SEAL,matched_files,chosen["arm_sha256"])
    roster=issued(MATCH/"cores/roster-397.json",MATCH_SEAL,matched_files,sealed["source_cores_sha256"])
    support=tuple(sealed["support"])
    require(sealed["rank"]==primary["rank"]==3 and support==tuple(primary["support"])==tuple(roster["support"])==(0,9,10,11)
            and sealed["matched"] and arm["matched"] and sealed["actual_git_seal"]==ACTUAL_SEAL
            and sealed["actual_releasing_start_indices"]==list(POSITIVE_CUTS) and sealed["actual_release_states_to_match"]==6
            and len(sealed["candidate_order"])==2 and sealed["candidate_order"][1]==chosen
            and arm["context"]==chosen["context"]=="full raw 445" and arm["order"]==chosen["order"]=="ascending"
            and arm["sponsor_kind"]==chosen["sponsor_kind"]=="translated 351" and arm["actual_companion"]==chosen["companion"]==104,
            "The sealed private selection changes the actual stop, context or trial order")
    cores=[]
    require([d["order"] for d in roster["orders"]]==["descending","ascending","full"],"The registered private core order differs")
    for descriptor in roster["orders"]:
        core=issued(MATCH/"cores"/descriptor["file"],MATCH_SEAL,matched_files,descriptor["sha256"])
        cores.append(replay_core(base,births,support,core))
    rejected,selected,full=cores
    require(not rejected[3] and selected[3] and sealed["candidate_order"][0]["order"]=="descending"
            and sealed["candidate_order"][0]["core_sha256"]==roster["orders"][0]["sha256"] and chosen["core_sha256"]==roster["orders"][1]["sha256"]
            and sorted(set(rejected[0])&set(selected[0])&set(full[0])&set(range(33)))==sealed["lower_laws_common_to_registered_source_cores"]==list(POSITIVE_CUTS),
            "The earlier comparator was improperly skipped or the registered source copies differ")
    inds,rename,private,connected=selected
    q=rename[HOLDER]
    upper=tuple(arm["upper"])
    sponsor,=exact.raw_knots(arm["sponsor_laws"])
    pre=base+births[:-1]+private+(sponsor,)
    post=pre+(upper,)
    require(q==arm["q"]==227 and sponsor==(75,104,q) and upper==(75,156,q)
            and arm["pre_sha256"]==exact.stamp(pre) and arm["post_sha256"]==exact.stamp(post),"The match changes one of the actual operands or reported whole rosters")
    license=funding(base,births,private,inds,arm,sponsor,upper)
    with Glucose4(bootstrap_with=list(clauses(pre))) as before, Glucose4(bootstrap_with=list(clauses(post))) as after:
        unrestricted={key:[w for w in ALL if solver.solve(assumptions=pins((q,*PORTS[1:]),w))]
                      for key,solver in (("before",before),("after",after))}
    require(unrestricted==arm["unrestricted"]=={"before":list(ALL),"after":list(MIXED)},"Private unconditioned physical knot differs")
    lower=base+births[:SOURCE_USE]
    selected_actual={}
    for record in panel["release_witnesses"]:
        checked=verify_release(record,base,births,lower,support)
        selected_actual[(checked["starting_index"],checked["sign"])]=record
    by_cut=[{"zero_based_starting_law":i,"signed_checks":[{"released":True,"equal_copied_word":r["equal_word"],"actual_state_hex":r["actual_state_hex"]}
            for (j,_),r in selected_actual.items() if i==j]} for i in POSITIVE_CUTS]
    matched=audit_compared_rosters(base,births,support,births[:-1],SOURCE_USE,inds,rename,private,(sponsor,),upper,by_cut)
    require(matched["full_match"] and matched["full_actual_names_tested"]==201 and len(matched["full_releases_comparison"])==6
            and matched["written_prefix_gates"]["prefixes_certified_including_start"]-1==arm["all_written_prefixes"]["prefixes_certified"]==477
            and matched["private_repeated_pairs"]==[[r["fresh_pair"],len(r["source_indices"])] for r in connected],
            "An old state has no before extension, or a written private prefix or repeated fresh pair does not pass")
    expected={phase:[list(words) for words in bins] for phase,bins in zip(("before","after"),matched["same_joint_tables"],strict=True)}
    require(expected==arm["literal_signed"]==arm["substituted_signed"] and exact.canonical((q,*PORTS[1:]),MIXED)["is_knot"],
            "The raw or reference-substituted private signs fail the exact knot comparison")
    old_names=names(base+births)
    matched_keys=set()
    for controlled in arm["same_cut_complete_states"]:
        i,t=controlled["cut_index"],controlled["t"]
        actual=selected_actual[(i,t)]
        held_raw=int(controlled["raw_hex"],16)
        extension=int(controlled["extended_hex"],16)
        cut=base[:i]+base[i+1:]
        cut_pre=cut+births[:-1]+private+(sponsor,)
        require(controlled["bin_index"]==actual["bin_index"] and held_raw==int(actual["actual_state_hex"],16)
                and int(controlled["reference_hex"],16)==int(actual["reference_state_hex"],16)
                and controlled["pre_at_q_t"] and not controlled["post_with_q_free"]
                and within(extension,names(pre),cut_pre) and exact.as_word(extension,old_names)==exact.as_word(held_raw,old_names)
                and (extension>>q)&1==t and (extension>>104)&1==1-t,
                "The stored private extension changes an old bit or fails a translated sponsor law")
        matched_keys.add((i,t))
    require(matched_keys==set(selected_actual),"The qualified control skipped a recorded complete raw release state")
    counterchecks=0
    for i in range(len(base)):
        cut=base[:i]+base[i+1:]
        with Glucose4(bootstrap_with=list(clauses(cut+births))) as solver:
            for anchor,t in OLD_SIGNATURE.items():
                fixed=pins(support,exact.as_word(anchor,support))+pins((HOLDER,*PORTS[1:],104),str(1-t)+str(t)*3)
                require(not solver.solve(assumptions=fixed),"Some actual same-cut release would be suppressed by the translated sponsor itself")
                counterchecks+=1
    require(arm["all_actual_release_states"]["tested_bins"]==counterchecks==66 and arm["all_actual_release_states"]["passes"],
            "Missing a universal translated-sponsor signed check")
    scored=issued(MATCH/"deletions.json",revision,matched_files,DELETIONS_SHA)
    require(scored["rank"]==3 and tuple(scored["support"])==support and scored["selection_sha256"]==MATCH_SHA
            and scored["candidate_sha256"]==sealed["candidate_sha256"] and scored["arm_sha256"]==chosen["arm_sha256"]
            and not scored["q_and_physical_157_pinned"] and scored["omitted_only_actual_starting_knots"]==33
            and scored["number_of_releasing_knots"]==0,"Private scores use an altered differential arm")
    for i,(reviewed,given) in enumerate(zip(matched["all_33_private_single_deletions"],scored["rows"],strict=True)):
        require(reviewed["zero_based_starting_law"]==given["deleted_start_index"]==i
                and reviewed["starting_law"]==base[i] and given["knot"]==list(base[i]),"Maintenance changed the private cut index")
        for other,cell,t,words in zip(reviewed["signed_checks"],given["bins"],OLD_SIGNATURE.values(),expected["after"],strict=True):
            require(cell=={"t":t,"equal_returned":False,"substituted_triples":words,"returned_state":None}
                    and not other["released"],"An independently measured private signed cut restores one of the two equal words")
    originals=issued(FAMILY/"returning_originals.json",revision,matched_files)
    require(originals["selection_sha256"]==sealed["actual_selection_sha256"] and originals["panel_sha256"]==sealed["candidate_sha256"],
            "The issued full original explanation belongs to a different actual panel")
    raw={(i,t):int(r["actual_original_word_hex"],16) for (i,t),r in selected_actual.items()}
    returning=returning_originals(originals,base,births,support,raw)
    source_proof=source_explanation(issued(FAMILY/"source_and_use.json",revision,matched_files),base,births,support,cores[:2])
    receipt={"science_seal":revision,"actual_stop_seal":ACTUAL_SEAL,"blind_private_selection_seal":MATCH_SEAL,
             "scientific_file_hashes":matched_files,"remaining_ranks_visited":[2,3],"remaining_ranks_unread":298,
             "matched_rank":3,"retained_original_pins":support,"actual_releasing_indices":POSITIVE_CUTS,"private_releasing_indices":[],
             "both_signs_per_singleton":True,"private_singletons_checked":33,"universal_translated_sponsor_checks":counterchecks,
             "whole_prefix_and_original_state_match":matched,"structural_funding":license,
             "private_source_laws_by_fixed_order":[len(rows[0]) for rows in cores],"returning_complete_originals":returning,
             "source_and_use_explanation":source_proof}
    atomic_record(HERE/"issued_match_receipt.json",receipt)
    print(json.dumps({k:v for k,v in receipt.items() if k not in ("scientific_file_hashes","whole_prefix_and_original_state_match")},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal",required=True)
    run(parser.parse_args().seal)
