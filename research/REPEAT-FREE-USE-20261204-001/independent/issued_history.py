"""Chronological replay of the sealed single free-growth history and its reader."""

import argparse
from collections import Counter, defaultdict
from itertools import product
import json
from time import monotonic

from pysat.solvers import Glucose4

from chronology import all_accepted_gates, check_raw_trace
from issued_origin import FAMILY
from literal import ALL3, MIXED, check_source_transition, literal_projection
from prefix_reader import OriginalWindow, determining_pairs, register_candidates, whole_suffix
from starting_layer import HERE, ORIGINAL_MASK, ROOT, admitted, clauses, exact, git_bytes, names, pins, require, satisfying_state


CAP=600
SEED=202612041100000
TWO=tuple("".join(pair) for pair in product("01",repeat=2))


def json_link(read,entry):
    return read(ROOT/(entry.get("path") or entry["file"]),entry["sha256"])


def origin_states(row,base,births,own):
    born=row["source_birth"]
    holder=row["holder"]
    support=tuple(row["support"])
    anchors=tuple(zip(row["anchors"],row["licensed_signs"],strict=True))
    check_source_transition(base,births,born,holder,anchors)
    for phase,age in (("before",born-1),("after",born)):
        stage=base+births[:age]
        for data,(anchor,t) in zip(row["source_states"][phase],anchors,strict=True):
            for label in ("complete","pinned"):
                expected=[0,1] if phase=="before" else [t]
                require([v for v,s in enumerate(data[label]) if s is not None]==expected,"A source state record loses a before sign or parent input after its source")
                for v in expected:
                    model=int(data[label][v],16)
                    fixed=tuple(range(27)) if label=="complete" else support
                    require(exact.as_word(model,fixed)==exact.as_word(anchor,fixed) and (model>>holder)&1==v
                            and model.bit_length()<=max(names(stage))+1 and all(admitted(model,k) for k in stage),
                            "An issued signed source model fails its chronological roster, exact pins or holder sign")
    source_cut=row["source_singleton_witness"]
    cuts=own["exact_source_opening_indices"]
    require(bool(source_cut)==bool(cuts),"The producer's preference omits a source-cut opening or invents one")
    if source_cut:
        i=source_cut["deleted_start_index"]
        model=int(source_cut["state_hex"],16)
        anchor,t=anchors[0]
        require(i in cuts and [j for j,k in enumerate(base) if not admitted(model,k)]==[i]
                and all(admitted(model,k) for k in births[:born]) and exact.as_word(model,support)==exact.as_word(anchor,support)
                and (model>>holder)&1==1-t,"The recorded preference witness violates another original law or changes the selected signed input")


def partner_table(solver,ports,row):
    output=[]
    for anchor,t in row["anchors"]:
        fixed=pins(row["support"],exact.as_word(anchor,row["support"]))+pins((row["holder"],),str(t))
        output.append([pair for pair in TWO if solver.solve(assumptions=fixed+pins(ports,pair))])
    require(output[0]==sorted(w.translate(str.maketrans("01","10")) for w in output[1]),"The two chronological partner opportunity tables do not complement")
    return output


def release_panel(base,births,age,row,ports):
    present=base+births[:age]
    earlier=base+births[:age-1]
    ref=base+births[:row["source_birth"]]
    holder=row["holder"]
    support=row["support"]
    anchors=row["anchors"]
    baseline=literal_projection(earlier,present,ref,holder,ports,support,anchors)
    require(baseline["genuine_eight_to_six"],"The first reserved all-old opportunity is not a literal bound 8-to-6 use")
    width=max(names(present))+1
    fresh={x:x if x in support else x+width for x in names(ref)}
    mirror=tuple(tuple(fresh[x] for x in law) for law in ref)
    require(set(fresh.values())&set(names(present))==set(support),"The intervention covertly identifies a grown source name")
    first_guard=max(fresh.values())+2
    guards=tuple(first_guard+i for i in range(len(base)))
    lower=[(-g,*c) for g,k in zip(guards,base,strict=True) for c in clauses((k,))]
    census=[]
    witnesses=[]
    with Glucose4(bootstrap_with=list(clauses(births[:age]+mirror))+lower) as solver:
        for i,law in enumerate(base):
            found=[]
            active=guards[:i]+(-guards[i],)+guards[i+1:]
            for anchor,t in anchors:
                equal=pins((fresh[holder],*ports),str(t)*3)
                seen=solver.solve(assumptions=active+equal+pins(support,exact.as_word(anchor,support)))
                found.append(seen)
                if not seen:
                    continue
                model=satisfying_state(solver)
                actual=model&((1<<width)-1)
                copied=sum(1<<x for x,value in fresh.items() if model>>value&1)
                require([j for j,k in enumerate(base) if not admitted(actual,k)]==[i] and all(admitted(actual,k) for k in births[:age])
                        and all(admitted(copied,k) for k in ref) and exact.as_word(actual,support)==exact.as_word(copied,support)==exact.as_word(anchor,support)
                        and exact.as_word(actual,(holder,*ports))==str(1-t)+str(t)*2 and (copied>>holder)&1==t,
                        "A restored actual equal word changes the wrong starting law, full roster or intact reference holder")
                witnesses.append({"deleted_index":i,"actual_hex":hex(actual),"reference_hex":hex(copied),"licensed_sign":t})
            require(found[0]==found[1],"One signed lower cut lacks its complementary witness")
            census.append(found)
    released=[i for i,row in enumerate(census) if row[0]]
    require(set(released)<=set(row["exact_source_opening_indices"]),"A later release contradicts the exact source monotonicity check")
    return census,released,witnesses,baseline


def derive_where(r):
    return {"source_birth":r["source_birth"],"source_rank":r["source_rank"],"holder":r["holder"],"support":list(r["support"]),
            "anchors":[a for a,_ in r["anchors"]],"licensed_signs":[t for _,t in r["anchors"]]}


def audit_reader(base,births,raw,issued,stopped):
    all_prefix=issued["prefixes"]
    source_records={(r["source_birth"],r["holder"]):r for r in issued["sources"]}
    require(len(source_records)==len(issued["sources"]) and len(all_prefix)==len(births),"A sealed prefix or source event is duplicated or missing")
    use_iter=iter(issued["uses"])
    source_seen=[]
    source_domain=OriginalWindow()
    stats=Counter()
    census_counts=Counter()
    active=defaultdict(list)
    registers=[]
    positives=[]
    nearest_closed=None
    nearest_eligible=None
    sequence=[row for row in raw if row[5]=="accepted"]
    require(len(sequence)==len(births),"Scientific use chronology has a mismatched raw accepted row")
    for age,(knot,prefix_record,offer) in enumerate(zip(births,all_prefix,sequence,strict=True),1):
        before=base+births[:age-1]
        current=before+(knot,)
        allowed_old=set(knot)<=set(names(before))
        pending=sorted((r for x in knot for r in active[x]),key=lambda v:(v["source_birth"],v["holder"],v["source_rank"]))
        stats["births_read"]+=1
        stats["all_old_births"]+=int(allowed_old)
        local=determining_pairs(base,births,age,maximum=None,cache=source_domain)
        had_old=bool(local["screened"])
        report_mode=prefix_record["census"]
        require(prefix_record["birth"]==age and tuple(prefix_record["knot"])==knot,"The live reader uses a different accepted birth")
        if had_old:
            more=False
            if local["screened"]==1024:
                last=local["last_screened_word"]
                complement_suffix=tuple(x for x in range(25,-1,-1) if not last>>x&1)
                with Glucose4(bootstrap_with=list(clauses(current))) as for_end:
                    more=bool(whole_suffix(for_end,current,last,complement_suffix,1))
            require(report_mode==("capped" if more else "exhaustive") and prefix_record["feasible_representatives_examined"]==local["screened"]
                    and prefix_record["source_eligible_holders"]==list(local["eligible_holders"])
                    and prefix_record["new_pairs_by_holder"]=={str(x):n for x,n in local["total_new_pairs_by_holder"].items()},
                    f"The independent original-domain cap or determination census differs at accepted birth {age}")
        else:
            expected="no_grown_incident_holder" if allowed_old else "fresh_name_preserves_existing_signed_inputs"
            require(report_mode==expected and prefix_record["source_eligible_holders"]==[],"A fresh or original-only knot was silently ranked as a source")
        census_counts[report_mode]+=1
        for holder,event in local["first_pairs"].items():
            if not event:
                require((age,holder) not in source_records,"A signed source is recorded without a surviving conditioned transition")
                continue
            claimed=source_records[(age,holder)]
            require(tuple(claimed["source_knot"])==knot and claimed["determined_representatives_and_signs"]==[list(r["anchors"][0]) for r in event],
                    "The chosen anchors omit an earlier newly fixed complementary pair")
            reconstructed=register_candidates(current,base,holder,event)
            source_seen.append((age,holder))
            total=reconstructed["source_pin_candidate_count"]
            require(claimed["support_candidate_count"]==total,"The source candidate deduplication count differs")
            stats["source_events"]+=1
            stats["determined_complementary_pairs"]+=len(event)
            stats["source_pin_candidates"]+=total
            stats["source_pin_candidates_truncated"]+=total-len(reconstructed["retained"])
            for rank,(own,given) in enumerate(zip(reconstructed["retained"],claimed["registered"],strict=True),1):
                book={"source_birth":age,"source_rank":rank,"holder":holder,**own}
                require(derive_where(book)=={k:given[k] for k in derive_where(book)} and given["source_anchor_order"]==own["anchor_order"]
                        and given["support_mask"]==own["support_mask"],"A live support was re-ranked or exposed a future outcome")
                origin_states(given,base,births,own)
                book["issued"]=given
                stats["registered_supports"]+=1
                stats["registered_supports_with_source_singletons"]+=bool(own["exact_source_opening_indices"])
                active[holder].append(book)
                registers.append(book)
        stop_now=False
        with Glucose4(bootstrap_with=list(clauses(before))) as prior:
            for i,r in enumerate(pending):
                require(r["source_birth"]<age and r["holder"] in knot,"The supposed use obtains the source holder at this same birth")
                r.setdefault("own_first_later_incidence",{"birth":age,"knot":list(knot),"all_old":allowed_old})
                if not allowed_old:
                    stats["fresh_partner_incidence_checks"]+=1
                    r["own_fresh_partner_incidences"]=r.get("own_fresh_partner_incidences",0)+1
                    continue
                stats["all_old_incidence_checks"]+=1
                r.setdefault("own_first_all_old_incidence",{"birth":age,"knot":list(knot)})
                ports=tuple(x for x in knot if x!=r["holder"])
                observed=partner_table(prior,ports,r)
                where=derive_where(r)
                if len(observed[0])<4:
                    r["own_incomplete_all_old_incidences"]=r.get("own_incomplete_all_old_incidences",0)+1
                    middle={**where,"use":age,"actual_knot":list(knot),"before_partner_pairs":observed,"present_pairs_per_bin":len(observed[0])}
                    closest=r.get("own_closest_incomplete")
                    if closest is None or len(observed[0])>closest["present_pairs_per_bin"]:
                        r["own_closest_incomplete"]=middle
                    if nearest_closed is None or len(observed[0])>nearest_closed["present_pairs_per_bin"]:
                        nearest_closed=middle
                    continue
                stats["eligible_uses"]+=1
                own_cut,release,witnesses,table=release_panel(base,births,age,r,ports)
                phase_before=table["before"]["rows"]
                phase_after=table["after"]["rows"]
                panel={"use":age,"join":list(knot),"ports":list(ports),"sponsor_pair":offer[2],"before_partner_pairs":observed,
                       "after_partner_pairs":[[w[1:] for w in b["substituted"]] for b in phase_after],
                       "before_signed_words":[p["substituted"] for p in phase_before],"after_signed_words":[p["substituted"] for p in phase_after],
                       "signed_equal_allowed_by_zero_based_start_index":own_cut,"qualifying_raw_cut_indices":release}
                require(next(use_iter,None)=={**where,**panel},"An earlier legal 8-to-6 use is omitted, or the actual single-omission table differs")
                r["own_first_eligible_use"]=panel
                active[r["holder"]].remove(r)
                if nearest_eligible is None or len(release)>len(nearest_eligible["qualifying_raw_cut_indices"]):
                    nearest_eligible={**where,**panel}
                if not release:
                    stats["intact_use_no_actual_release"]+=1
                    continue
                stats["raw_positive_uses"]+=1
                stats["released_singletons"]+=len(release)
                positives.append({**where,**panel,"all_source_cut_indices":r["exact_source_opening_indices"],"independent_full_release_witnesses":witnesses})
                if stopped and (age,r["holder"],r["source_birth"],r["source_rank"])==stopped:
                    require(age==len(births),"A continued run opened later offers after the chosen stop")
                    stats["remaining_prior_sources_at_stop_birth"]=len(pending)-i-1
                    stop_now=True
                    break
        if stop_now:
            break
    require(next(use_iter,None) is None and source_seen==[(r["source_birth"],r["holder"]) for r in issued["sources"]],
            "The archived reader contains an unprocessed use or source after its registered stopping boundary")
    partition=Counter()
    memo={"registered_readings_with_impossible_later_singleton_release":0,"measured_use_panels_with_monotone_no_cut_source":0}
    for r in registers:
        for key in ("first_later_incidence","fresh_partner_incidences","first_all_old_incidence","incomplete_all_old_incidences","closest_incomplete","first_eligible_use"):
            require(r.get("own_"+key)==r["issued"].get(key),"The final source row summarizes a different sequence of use opportunities")
        if not r["exact_source_opening_indices"]:
            memo["registered_readings_with_impossible_later_singleton_release"]+=1
            memo["measured_use_panels_with_monotone_no_cut_source"]+=int("own_first_eligible_use" in r)
        if "own_first_eligible_use" in r:
            status="raw_positive" if r["own_first_eligible_use"]["qualifying_raw_cut_indices"] else "no_cut_release"
        elif "own_first_all_old_incidence" in r:
            status="all_old_incidence_missing_partner_pairs"
        elif "own_first_later_incidence" in r:
            status="only_fresh_partner_incidences"
        else:
            status="no_later_incidence"
        partition[status]+=1
    return {"counts":dict(stats),"censuses":dict(census_counts),"partition":dict(partition),"positive_raw_uses":positives,
            "nearest_all_old_incomplete":nearest_closed,"nearest_intact_qualified":nearest_eligible,
            "exact_pruning_implications":memo,
            "reason_source_zero_is_persistent":"A later equal-word release requires opposite physical holder t at the same pins. Its full state restricts to a state of that exact source single cut. An impossible source opposite sign therefore cannot be newly admitted by later growth."}


def run(freeze,origin_revision,revision):
    started=monotonic()
    manifest={}
    from starting_layer import git_bytes
    import gzip
    from hashlib import sha256

    def read(p,digest=None):
        blob=git_bytes(p,revision,digest)
        manifest[str(p.relative_to(ROOT))]=sha256(blob).hexdigest()
        return json.loads(gzip.decompress(blob) if p.suffix==".gz" else blob)

    r=read(FAMILY/"result.json")
    old=json.loads((HERE/"origin_replay.json").read_text())
    require(r["frozen"]==freeze==old["frozen_design"] and r["donor"]==origin_revision==old["origin_science_seal"],"The live run was started before its donor or design was frozen")
    history_path=FAMILY/"growth/history.json"
    history=read(history_path,r["sha256"][str(history_path.relative_to(ROOT))])
    base,births=(exact.raw_knots(history[k]) for k in ("base","births"))
    require(exact.stamp(base)==history["base_sha256"]==old["selected_ordered_start_sha256"]
            and history["seed"]==SEED and history["weighting"]=="W_pair" and history["old_probability"]==0.9 and history["cadence"]==1
            and history["terminal_birth"]==r["accepted_births"]==len(births)<=CAP and history["hard_cap"]==CAP
            and history["stop"]==r["history_stop"] and (history["stop"]!="cap" or len(births)==CAP)
            and history["stage_sha256"]==exact.stamp(base+births) and history["births_sha256"]==exact.stamp(births),
            "The free run changes the prescribed initial roster, seed, projection cadence or stopping clock")
    require(history["parent"] is None and history["starting_accepted_position"]==0,"This audit expects the one sealed whole raw replay segment")
    offers=json_link(read,history["raw_trace"])
    rejects=json_link(read,history["refusals"])
    raw=offers["rows"]
    clock=check_raw_trace(base,births,SEED,raw,rejects["records"])
    require(clock["rng_state_sha256"]==history["checkpoint_state"]["rng_state_sha256"]
            and clock["raw_trace_digest"]==history["raw_sha256"] and clock["raw_clock"]==history["upper_raw_counts"]["raw_offers"]
            and clock["refusal_certificates_checked"]==history["upper_raw_counts"]["rejected_offers"],"The raw trace does not restore its full frozen clock")
    gates=all_accepted_gates(base,births)
    digest=lambda filename:r["sha256"][str(filename.relative_to(ROOT))]
    summaries={k:read(p,digest(p)) for k in ("prefixes","sources","uses") for p in (FAMILY/"readings"/f"{k}.json.gz",)}
    stop=None
    if r["decision"] is not None:
        candidate=r["decision"]["witness"]
        chosen=read(ROOT/candidate["candidate"],candidate["sha256"])
        stop=chosen["use"],chosen["holder"],chosen["source_birth"],chosen["rank"]
    verified=audit_reader(base,births,raw,summaries,stop)
    report=r["reader"]
    require({k:verified["counts"].get(k,0) for k in report["counts"]}==report["counts"]
            and verified["censuses"]==report["source_censuses"] and verified["partition"]==report["registered_support_outcomes"]
            and verified["nearest_all_old_incomplete"]==report["nearest_all_old_incomplete"]
            and verified["nearest_intact_qualified"]==report["nearest_intact_qualified"],"The sealed aggregate or its tie-broken closest cases disagree with the chronological independent replay")
    receipt={"science_seal":revision,"donor_seal":origin_revision,"frozen_design":freeze,"scientific_hashes":manifest,"raw_replay":clock,
             "whole_stage_prefix_replay":gates,"reader":verified,"private_comparators_unchecked_in_this_file":len(r["controls"]),"seconds":monotonic()-started}
    (HERE/"issued_history.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps({"raw":clock["dispositions"],"reading":verified["counts"],"pruning":verified["exact_pruning_implications"],"seconds":receipt["seconds"]},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze",required=True)
    parser.add_argument("--donor",required=True)
    parser.add_argument("--seal",required=True)
    args=parser.parse_args()
    run(args.freeze,args.donor,args.seal)
