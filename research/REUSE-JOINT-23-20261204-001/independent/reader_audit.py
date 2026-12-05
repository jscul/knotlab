"""Match the independent unary and incident-pair census to the sealed reader."""

import argparse
from collections import Counter
import json
from time import monotonic

from archived_source import (ANCHORS, HERE, LOWER_INDEX, ORIGINAL_PINS, ROOT, SOURCE_BIRTH, SOURCE_HOLDER,
                             admitted, exact, names, read, require)
from issued_growth import DESIGN, FAMILY, obtain
from screen import FLIP, classify_loss, losses, pair_reachability


def check_closest_loss(candidate,issued,base,births,age,offer,birth_of):
    axes=candidate["axes"]
    holder=axes[0]
    partner=axes[1] if len(axes)==2 else None
    knot=births[age-1]
    wanted=[candidate["lost"],candidate["lost"].translate(FLIP)]
    before,after=([list(table),sorted(w.translate(FLIP) for w in table)] for table in (candidate["old_words"],candidate["new_words"]))
    require(issued["use"]==age and issued["knot"]==list(knot) and issued["tier"]==candidate["kind"] and issued["target"]==holder
            and issued["target_birth"]==birth_of[holder] and issued["target_incident"]==(holder in knot) and issued["partner"]==partner
            and issued["partner_birth"]==(birth_of[partner] if partner is not None else None)
            and issued["partner_origin"]==(("original" if partner<27 else "grown") if partner is not None else None)
            and issued["partner_incident"]==((partner in knot) if partner is not None else None)
            and issued["lost_by_bin"]==wanted and issued["before"]==before and issued["after"]==after
            and issued["use_offer"]==offer,"The next sealed reader row changes its axis order, loss, old choices or actual sampled pair")
    independent=classify_loss(base,births,age,axes,candidate["lost"])
    results={}
    for old,current in (("birth23","omit_23"),("lower13","omit_lower_13")):
        values=[(r[current]["restored"],r[current]["all_restorations_require_equal_source_pair"]) for r in independent["bins"]]
        stage=(base+births[:SOURCE_BIRTH-1]+births[SOURCE_BIRTH:age] if old=="birth23" else base[:LOWER_INDEX]+base[LOWER_INDEX+1:]+births[:age])
        omitted=births[SOURCE_BIRTH-1] if old=="birth23" else base[LOWER_INDEX]
        for side,((allowed,through),claimed,(anchor,t),word) in enumerate(zip(values,issued["cuts"][old],ANCHORS,wanted,strict=True)):
            bypass=(allowed and not through)
            require(claimed["restores"]==allowed and claimed["still_possible_when_old_joint_reimposed"]==(bypass if allowed else None)
                    and bool(claimed["alternative_state_hex"])==bypass,"The sealed singleton or bypass certificate disagrees with independent exact SAT")
            if bypass:
                actual=int(claimed["alternative_state_hex"],16)
                require(all(admitted(actual,k) for k in stage) and not admitted(actual,omitted)
                        and exact.as_word(actual,axes)==word and exact.as_word(actual,ORIGINAL_PINS)==exact.as_word(anchor,ORIGINAL_PINS)
                        and exact.as_word(actual,(5,24))!=str(t)*2,"An issued bypass actually uses the forbidden old pair or violates a retained knot")
            via_pair=independent["bins"][side][current]["equal_source_pair_restores"]
            require(claimed["old_joint_restores"]==via_pair and bool(claimed["old_joint_state_hex"])==via_pair
                    and bool(claimed["restored_state_hex"])==allowed and bool(claimed["reference_state_hex"])==allowed,
                    "A sealed signed report hides or invents a concrete old-sector restoration")
            if allowed:
                source=base+births[:21]
                ref=int(claimed["reference_state_hex"],16)
                require(all(admitted(ref,k) for k in source) and exact.as_word(ref,ORIGINAL_PINS)==exact.as_word(anchor,ORIGINAL_PINS)
                        and (ref>>SOURCE_HOLDER)&1==t,"An issued restored choice shares more than its declared original pins with the reference or changes the licensed sign")
            for key in ("restored_state_hex","old_joint_state_hex"):
                if claimed[key] is None:
                    continue
                state=int(claimed[key],16)
                require(all(admitted(state,k) for k in stage) and not admitted(state,omitted) and exact.as_word(state,axes)==word
                        and exact.as_word(state,ORIGINAL_PINS)==exact.as_word(anchor,ORIGINAL_PINS)
                        and (key!="old_joint_state_hex" or exact.as_word(state,(5,24))==str(t)*2),"An issued old-sector or raw restoration is not a complete state of its exact cut")
        results[old]=values[0]
    restored=sum(v[0] for v in results.values())
    necessary=sum(v[1] for v in results.values())
    verdict="strict_two_cut_release" if necessary==2 else "two_cut_release_outside_old_joint" if restored==2 else "one_cut_release" if restored==1 else "no_cut_release"
    require(issued["outcome"]==verdict and issued["old_joint_only_cuts"]==necessary and issued["restoring_cuts"]==restored,
            "The exact two-intervention verdict is categorised incorrectly")
    return verdict,independent


def accepted_fields(row):
    return dict(zip(("raw_draw","birth","held_pair","third","knot","verdict","gate_reason"),row,strict=True))


def audit_reader(base,births,raw,summary,prefixes,rows,stop_entry):
    accepted=[accepted_fields(r) for r in raw if r[5]=="accepted"]
    require(len(accepted)==len(births) and len(prefixes)==len(births)-SOURCE_BIRTH,"Reader output does not start and end on the accepted clock")
    pos=None
    if stop_entry:
        pos=(stop_entry["use"],stop_entry["target"],stop_entry.get("partner"),stop_entry["lost_by_bin"][0])
    intro={a:0 for a in range(27)}
    for age,knot in enumerate(births[:SOURCE_BIRTH],1):
        for v in knot:
            intro.setdefault(v,age)
    checked=iter(rows)
    exact_outcome=Counter()
    phases=Counter()
    nearest={}
    diagnostics={}
    first_obstruction=None
    hits=[]
    by_restoring_cut=Counter()
    for age,report in enumerate(prefixes,SOURCE_BIRTH+1):
        knot=births[age-1]
        offer=accepted[age-1]
        old=base+births[:age-1]
        require(report["birth"]==age and report["knot"]==list(knot) and report["offer"]==offer and report["old_width"]==max(names(old))+1,
                "One accepted reader row is detached from its exact old names and raw proposal")
        reachable=pair_reachability(base,births,age)
        cuts={k:reachable[k] for k in ("birth23","lower13")}
        require(report["old_pair_reachable_by_cut"]==cuts and report["intact_bins_live"]==[True,True],"Old pair preservation or intact input feasibility differs")
        if first_obstruction is None and any(not x[0] for x in cuts.values()):
            first_obstruction={"birth":age,"intact_bins_live":[True,True],"old_pair_reachable":cuts}
        if pos and pos[0]==age:
            stop_axes=(pos[1],) if pos[2] is None else (pos[1],pos[2])
            stop_word=pos[3]
        else:
            stop_axes=stop_word=None
        observed=losses(old,knot,stop_axes,stop_word)
        mode="matched_stop" if stop_axes else "fresh_name_preserves_projections_on_old_names" if observed["fresh_skip"] else "all_old_read"
        require(mode==report["screen"],"The sealed stop or the fresh-to-old eligibility is inconsistent")
        phases[mode]+=1
        counts=Counter(observed["counts"])
        for candidate in observed["named_losses"]:
            issued=next(checked,None)
            require(issued is not None,"An independently found loss is absent from the signed ledger")
            result,proof=check_closest_loss(candidate,issued,base,births,age,offer,intro)
            counts[result]+=1
            exact_outcome[f"{candidate['kind']}_{result}"]+=1
            if result not in nearest or nearest[result]["old_joint_only_cuts"]<issued["old_joint_only_cuts"]:
                nearest[result]=issued
                diagnostics[result]=proof
            if result=="strict_two_cut_release":
                hits.append((age,issued["target"],issued["partner"],issued["lost_by_bin"][0]))
            for label in ("omit_23","omit_lower_13"):
                cut=proof["bins"][0][label]
                by_restoring_cut[(label,"restored")]+=int(cut["restored"])
                by_restoring_cut[(label,"old_equal_pair_can_supply_loss")]+=int(cut["equal_source_pair_restores"])
                by_restoring_cut[(label,"old_equal_pair_is_required")]+=int(cut["all_restorations_require_equal_source_pair"])
        require(dict(counts)==report["counts"],f"The precise old/incident/loss denominator differs at birth {age}")
        exact_outcome.update(counts)
        for v in knot:
            intro.setdefault(v,age)
    require(next(checked,None) is None and nearest==summary["nearest"] and dict(phases)==summary["prefix_screens"]
            and first_obstruction==summary["first_old_joint_obstruction"]
            and {k:exact_outcome.get(k,0) for k in summary["phase_counts"]}==summary["phase_counts"],
            "The summary skips an earlier signed loss, old pair obstruction, closest case or denominator")
    if first_obstruction is not None:
        pivot=first_obstruction["birth"]
        obstacle={"previous":pair_reachability(base,births,pivot-1),"first_obstruction":pair_reachability(base,births,pivot),
                  "terminal":pair_reachability(base,births,len(births)),"affected_actual_law":births[pivot-1]}
    else:
        obstacle=None
    return {"verified_phase_counts":dict(exact_outcome),"verified_prefix_screens":dict(phases),"all_strict_nominees_in_order":hits,
            "first_old_pair_obstruction":first_obstruction,"obstruction_neighbors":obstacle,"closest_signed_results":diagnostics,
            "per_cut_exact_restored_routes":{label:{measure:n for (arm,measure),n in by_restoring_cut.items() if arm==label}
                                               for label in ("omit_23","omit_lower_13")}}


def run(revision):
    start=monotonic()
    base,births,raw,growth,receipt=obtain(revision)
    (HERE/"issued_growth.json").write_text(json.dumps(receipt,indent=2)+"\n")
    result=read(FAMILY/"result.json",revision)
    before=result["reader"]
    require(result["frozen"]==DESIGN and result["terminal_birth"]==growth["terminal_birth"] and result["stop"]==growth["stop"]
            and result["decision"]==growth["decision"] and result["additional_accepted_births"]==len(births)-SOURCE_BIRTH
            and before["stage_sha256"]==exact.stamp(base+births),"The signed reader and raw continuation describe different histories or stops")
    opened={k:read(path,revision,result["sha256"][str(path.relative_to(ROOT))]) for k in ("prefixes","rows")
            for path in (FAMILY/"readings"/f"{k}.json.gz",)}
    last=None
    if result["decision"]:
        ref=result["decision"]
        last=read(ROOT/ref["candidate"],revision,ref["candidate_sha256"])
    verified=audit_reader(base,births,raw,before,opened["prefixes"],opened["rows"],last)
    expected=[]
    for attempt in result["paid_comparisons"]:
        item=read(ROOT/attempt["candidate"],revision,attempt["candidate_sha256"])
        expected.append([item["use"],item["target"],item.get("partner"),item["lost_by_bin"][0]])
    require([list(k) for k in verified["all_strict_nominees_in_order"]]==expected,"A positive signed nominee is skipped or reordered before control")
    final={"science_seal":revision,"frozen_design":DESIGN,"last_absolute_birth":len(births),
           "chronological_scientific_replay":verified,"candidate_paid_comparisons":len(expected),"verifier_seconds":monotonic()-start}
    (HERE/"issued_reader.json").write_text(json.dumps(final,indent=2)+"\n")
    print(json.dumps({k:verified[k] for k in ("verified_phase_counts","first_old_pair_obstruction","all_strict_nominees_in_order")},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal",required=True)
    run(parser.parse_args().seal)
