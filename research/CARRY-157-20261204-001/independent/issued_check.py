"""Check all issued use, omission and raw-prefix certificates at the scientific seal."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
from itertools import product
import json

from carry_referee import (AFTER,COHORT_SHA,FULL_INPUT_MASK,HERE,HOLDER,INPUTS,OLDER_SOURCE_LAW,PRIOR,PRIOR_COHORT_SHA,ROOT,SOURCE_USE,
                           TERMINAL,TERMINAL_SEAL,TERMINAL_SHA,admitted,atomic_record,exact,git,git_bytes,names,project,require)


FAMILY=ROOT/"artifacts/CARRY-157-20261204-001/CARRY-157-20261204-001-E001_remaining_uses"
ALL=["".join(w) for w in product("01",repeat=3)]


def full_state(encoded,stage,raw,axes,word):
    state=int(encoded,16)
    require(0<=state<1<<(max(names(stage))+1) and (raw is None or state&FULL_INPUT_MASK==raw)
            and exact.as_word(state,axes)==word and all(admitted(state,k) for k in stage),"An issued literal state's claimed raw laws or signed values disagree")
    return state


def query_row(issued,expected,stage,raw,axes):
    require(list(issued["full_state_hex_by_word"])==list(expected) and issued["unsatisfiable_words"]==[word for word in ALL if word not in expected],
            "A reported feasible or excluded boundary word differs from the independently exhausted table")
    for w,v in issued["full_state_hex_by_word"].items():
        full_state(v,stage,raw,axes,w)
    return len(issued["full_state_hex_by_word"]),len(issued["unsatisfiable_words"])


def compare_actual(base,births,scan,issued,actual_receipt):
    require(len(scan["uses"])==len(issued["uses"])==len(actual_receipt["scored_uses"]) and issued["source_count"]==12,
            "The issued scan omits a recorded use or changes the cohort")
    checked=Counter()
    for producer,certificates,our,clock in zip(scan["uses"],issued["uses"],actual_receipt["scored_uses"],actual_receipt["clock"]["actual_accepted_use_clocks"],strict=True):
        age=our["birth"]
        axes=tuple(our["role_order"])
        require(age==producer["birth"]==certificates["birth"]==clock["birth"] and list(axes)==producer["triple_order"]==certificates["axes"]
                and producer["raw"]==clock["raw_row"] and [[k["birth"],k["knot"]] for k in producer["sponsors"]]==[clock["first_held_sponsor"]]
                and {int(x):row["first_birth"] for x,row in producer["origins"].items()}==dict(clock["name_origin_accepted_births"])
                and not our["fresh_names"],"An issued use changes the partner, sponsorship or original birth")
        pre,post=base+births[:age-1],base+births[:age]
        require(certificates["before_meta"]["ordered_stage_sha256"]==exact.stamp(pre) and
                certificates["after_meta"]["ordered_stage_sha256"]==exact.stamp(post),"An exact table uses a different roster")
        for key,t,allowed in (("before",pre,ALL),("after",post,ALL[1:-1])):
            valid,blocked=query_row(certificates[f"unconditioned_{key}"],allowed,t,None,axes)
            checked.update({"unrestricted_states":valid,"unrestricted_absences":blocked})
        by_input={row["original"]:row for row in our["signed_original_rows"]}
        for (raw,source_before,source_after),summary,row in zip(certificates["by_original"],producer["source_rows"],by_input.values(),strict=True):
            expected_before,expected_after=row["before"],row["after"]
            require(raw==summary["original"]==row["original"] and summary["t"]==row["inherited_157"]
                    and summary["before"]==list(expected_before) and summary["after"]==list(expected_after)
                    and summary["lost"]==sorted(set(expected_before)-set(expected_after))
                    and summary["existing_grown_newly_fixed"]==[p["name"] for p in row["partners"] if p["raw_retained_old_partner_eligible"]],
                    "The issued phase changes a complete-original loss or new old-partner determination")
            for key,t,table in ((source_before,pre,expected_before),(source_after,post,expected_after)):
                valid,blocked=query_row(key,table,t,raw,axes)
                checked.update({"conditioned_states":valid,"conditioned_absences":blocked})
        omitted=base+births[:SOURCE_USE-1]+births[SOURCE_USE:age]
        recorded=[]
        for r in producer["marginal_tests"]:
            raw,partner,t=r["original"],r["partner"],r["lost_value"]
            p=next(x for x in by_input[raw]["partners"] if x["name"]==partner)
            require(p["raw_retained_old_partner_eligible"] and p["lost_sign"]==t==r["sign_157"] and p["lost_sign_returns_omitting_397"] is r["returned"],
                    "An issued joint or marginal return is scheduled or scored differently")
            if r["returned"]:
                live=full_state(r["post_omitted_full_state"],omitted,raw,(partner,),str(t))
                require(exact.as_word(live,OLDER_SOURCE_LAW)==str(1-t)*3,"A sealed return fails the literal omitted-source pattern")
                checked["full_marginal_returns"]+=1
            recorded.append((raw,partner))
        require(recorded==[(raw,p["name"]) for raw,row in by_input.items() for p in row["partners"] if p["raw_retained_old_partner_eligible"]],
                "The issued omission panel omits or transposes an eligible partner")
    return dict(checked)


def verify_earlier_and_surviving(base,births,receipt,controls,pilot,survival):
    cohort={row["original"]:row["inherited_157"] for row in receipt["scored_uses"][-1]["signed_original_rows"]}
    require(controls["signed_originals_sha256"]==pilot["original_and_157_signs_sha256"]==COHORT_SHA and pilot["stage"]==AFTER
            and pilot["ordered_442_stage_sha256"]==exact.stamp(base+births[:AFTER])
            and pilot["raw_prefix_sha256"]==receipt["clock"]["raw_1_through_442_sha256"],"The earlier controls are tied to a different raw stage")
    positive=0
    for age,session in zip((SOURCE_USE-1,SOURCE_USE),controls["positive_source_control"],strict=True):
        bounds=tuple(session["axes"])
        stage=base+births[:age]
        actual=project(stage,cohort,bounds)
        require((session["birth"],bounds)==(age,(30,21,HOLDER)),"The earlier actual positive uses a different triple")
        for raw,words in session["states"]:
            require(list(words)==list(actual[raw]),"An issued source-control table differs from independently exhausted signs")
            for word,encoded in words.items():
                full_state(encoded,stage,raw,bounds,word)
                positive+=1
    require(survival["original_order"]==list(cohort) and survival["names"]==list(INPUTS)
            and [r["birth"] for r in survival["clock"]]==list(range(AFTER,len(births)+1)),"The exact input-survival trace skips an accepted age")
    retained=0
    for row in survival["clock"]:
        stage=base+births[:row["birth"]]
        require(row["stage_sha256"]==exact.stamp(stage) and row["surviving"]==len(cohort) and row["survival_mask"]==(1<<len(cohort))-1,
                "The full-input trace assigns a different stage or claims a missing original")
        for original,signs in row["source_signed_models"]:
            require([t for t,_ in signs]==[cohort[original]],"A saved inherited sign differs in the earlier trace")
            full_state(signs[0][1],stage,original,(HOLDER,),str(cohort[original]))
            retained+=1
    return {"earlier_positive_fully_signed_states":positive,"negative_442_matches_prior_exact_replay":True,
            "checked_full_original_survival_states_at_every_age":retained}


def compare_omission(base,births,original,issued):
    use=original["scored_uses"][-1]
    axes=tuple(use["role_order"])
    subject={r["original"]:r for r in use["signed_original_rows"] if "literal_post_without_397_projection" in r}
    entry,=issued["ordered_incidence_controls"]
    require(entry["birth"]==len(births) and entry["lost_input_count"]==len(subject)
            and entry["eligible_grown_readings"]==use["eligible_old_partner_tests"],"The static omission changes the target or scheduled inputs")
    stage={"before":base+births[:-1],"after":base+births,"omitted_after":base+births[:SOURCE_USE-1]+births[SOURCE_USE:]}
    reference=base+births[:SOURCE_USE]

    def raw_words(row,label):
        if label=="omitted_after":
            return {w[0]+w[2:] for w in row["literal_post_without_397_projection"]}
        return set(row[label])

    models,queries=0,0
    for raw,row in zip(subject,entry["joint_intervention"]["rows"],strict=True):
        ours=subject[raw]
        t=ours["inherited_157"]
        require((row["word"],row["licensed_sign"],row["released"])==(raw,t,ours["copied_equal_restores_no_marginal_required"]),"A sealed copied-equal return differs")
        signed=row["reference397"]
        require(signed[str(t)]["sat"] and not signed[str(1-t)]["sat"],"The intact reference fails its unique 157 value")
        full_state(signed[str(t)]["reference_hex"],reference,raw,(HOLDER,),str(t))
        models+=1
        queries+=2
        for label,arm in row["by_roster"].items():
            words=raw_words(ours,label)
            for kind in ("raw","equal"):
                for bit in (0,1):
                    allowed=any(w[0]==str(bit) and (kind=="raw" or w[1:]==str(t)*2) for w in words)
                    claim=arm[kind][str(bit)]
                    require(claim["sat"] is allowed,"A full exact projected joint query differs under the omitted law")
                    queries+=1
                    if not allowed:
                        continue
                    physical=full_state(claim["actual_hex"],stage[label],raw,(HOLDER,),str(bit))
                    models+=1
                    if kind=="equal":
                        require(exact.as_word(physical,axes[1:])==str(t)*2,"The sealed positive fixes the wrong actual partner values")
                        full_state(claim["reference_hex"],reference,raw,(HOLDER,),str(t))
                        models+=1
                        if label=="omitted_after":
                            require(exact.as_word(physical,OLDER_SOURCE_LAW)==str(1-t)*3,"A sealed joint return does not demonstrate the single source-law violation")
    for row in entry["marginal_intervention"]["rows"]:
        raw,t,partner=row["original"],row["sign_157"],row["partner"]
        ours=subject[raw]
        own=next(p for p in ours["partners"] if p["name"]==partner)
        require(row["lost_partner_value_returned"] is own["lost_sign_returns_omitting_397"] and
                row["full_equal_tuple_returned"] is own["same_copied_equal_triple_returns"],"The issued margin return differs from the literal copied solver")
        pos,other=axes.index(partner),axes.index(row["other_partner"])
        for q in row["queries"]:
            label=q["roster"]
            h=q["physical_holder_pin"]
            b=q["other_partner_pin"]
            allowed=[w for w in raw_words(ours,label) if w[pos]==str(q["partner_value"])
                     and (h is None or w[0]==str(h)) and (b is None or w[other]==str(b))]
            require(q["sat"]==bool(allowed),"A reported signed marginal query differs from exact projection")
            queries+=1
            if allowed:
                witness=int(q["actual_hex"],16)
                word=exact.as_word(witness,axes)
                require(word in allowed,"A supplied marginal witness fails its held roles")
                full_state(q["actual_hex"],stage[label],raw,axes,word)
                models+=1
    return {"issued_joint_and_marginal_cells":queries,"full_actual_and_reference_witnesses_verified":models}


def verify_flip_trials(base,births,report):
    require(report["stage"]==len(births) and report["joining"]==list(births[-1]) and report["history_sha256"]==TERMINAL_SHA,
            "The one-bit explanations address a different actual use")
    accepted=Counter()
    blocked=Counter()
    for row in report["rows"]:
        raw,t=int(row["original"],16),row["held_157"]
        group="new_156_marginal" if row["newly_fixed"] else "joint_only"
        for trial in row.get("one_bit_trials",()):
            old=full_state(trial["pre_real"],base+births[:-1],raw,(HOLDER,75,156),str(t)*3)
            changed=int(trial["after_flipping_157"],16)
            bad=[i for i,k in enumerate(births,1) if not admitted(changed,k)]
            require(old^changed==1<<HOLDER and (old>>172)&1==trial["pre_172"] and all(admitted(changed,k) for k in base)
                    and bad==trial["violated_births_in_intact_446"],"The issued single flip changes other values or misreports a violated actual law")
            if bad==[SOURCE_USE]:
                require(trial["pre_172"]==t,"The retained 442 should pass exactly at the licensed 172 value")
                accepted[group]+=1
            else:
                require(bad==[SOURCE_USE,AFTER] and trial["pre_172"]==1-t,"The purported failed solo flip violates a different retained knot")
                blocked[group]+=1
    require(accepted==blocked=={"new_156_marginal":2,"joint_only":2},"The issued one-bit evidence omits a successful or a diagnostic comparison")
    return {"pairs_changing_only_157_and_violating_only_397":dict(accepted),"comparison_flips_also_violating_the_retained_442":dict(blocked)}


def run(seal):
    original=json.loads((HERE/"carry_receipt.json").read_text())
    git("merge-base","--is-ancestor",original["design_seal"],seal)
    claimed={}

    def load(name,expected=None):
        path=FAMILY/name
        raw=git_bytes(path,seal,expected)
        claimed[name]=sha256(raw).hexdigest()
        return json.loads(gzip.decompress(raw) if path.suffix==".gz" else raw)

    scan=load("replay/scan.json")
    stage=original["accepted_cutoff"]
    require(scan["absolute_stop_birth"]==original["first_marginal_return_birth"]==stage and scan["stop_reason"]=="first_marginal_return"
            and scan["freeze"]["commit"]==original["design_seal"] and scan["source"]["sha256"]==PRIOR_COHORT_SHA,
            "The actually issued endpoint differs from the independently frozen stop and source")
    git_bytes(PRIOR.parent/"source.json",scan["source_seal"],PRIOR_COHORT_SHA)
    raw=original["clock"]
    saved_raw=load("replay/scanned_raw.json.gz",scan["suffix_raw"]["sha256"])
    require(saved_raw["after_birth"]==AFTER and saved_raw["through_birth"]==stage
            and list(raw["raw_range_in_registered_window"])==[saved_raw["rows"][0][0],saved_raw["rows"][-1][0]]
            and exact.stamp(saved_raw["rows"])==saved_raw["rows_sha256"]==raw["raw_registered_window_sha256"]
            and scan["source_raw_sha256"]==raw["raw_1_through_442_sha256"]
            and scan["stopped_at_raw"]==saved_raw["rows"][-1][0] and scan["raw_verdicts_after_442"]==raw["raw_window_dispositions"],
            "An archived raw offer was skipped, changed or analyzed beyond the independently stopped order")
    history=json.loads(git_bytes(TERMINAL,TERMINAL_SEAL,TERMINAL_SHA))
    base,births=exact.raw_knots(history["base"]),exact.raw_knots(history["births"][:stage])
    require(exact.stamp(base+births)==scan["ordered_stage_sha256"]==raw["complete_ordered_roster_sha256"]
            and exact.stamp(base+births[:AFTER])==scan["source_stage_sha256"],"Different accepted ordered epoch from the selected raw draws")
    states=load("replay/use_states.json.gz",scan["use_states"]["sha256"])
    counts=compare_actual(base,births,scan,states,original)
    primary=load("replay/primary.json")
    latest=original["scored_uses"][-1]
    require(primary["stop"]==stage and primary["last_raw_draw_read"]==scan["stopped_at_raw"] and primary["signed_originals_sha256"]==COHORT_SHA
            and primary["accepted_incidence_ages"]==[u["birth"] for u in original["scored_uses"]]
            and (primary["genuinely_returned_lost_marginals"],primary["returned_partner_marginals_with_equal_tuple_return"],primary["equal_tuple_returns_all_exposed_rows"])
                ==(latest["marginal_returns"],latest["also_exact_copied_equal_triple_returns"],latest["also_exact_copied_equal_triple_returns"]+
                   len(latest["diagnostic_only_joint_restorations_without_an_eligible_partner"])),"The primary result sums differ from the complete per-original replay")
    chronology=load("replay/validated_chronology.json",primary["exact_gate_and_refusal_replay"]["sha256"])
    total=raw["all_independent_restored_draws"]["draw_and_disposition_counts"]
    old=raw["archived_counts_through_198"]
    gate=chronology["exact_gates_and_prefix_checks"][str(stage)]
    expected_counts={name:total[key]+old[key] for name,key in (("accepted","accepted_births"),("repeat","repeat_offers"),("rejected","rejected_offers"))}
    require(chronology["accepted_through"]==stage and chronology["ordered_raw_through_endpoint_sha256"]==raw["raw_1_through_stop_sha256"]
            and chronology["last_raw_row"]==saved_raw["rows"][-1] and chronology["all_raw_verdicts"]==expected_counts
            and chronology["all_refusal_words_replayed"]["rejections_checked"]==expected_counts["rejected"]
            and gate["endpoint"]["passes"] and gate["individual_prefixes"]["prefixes_certified"]==original["independent_whole_prefix_gates"]["accepted_prefixes"],
            "The independent proposer or all-prefix verification differs from the issued gate replay")
    controls=verify_earlier_and_surviving(base,births,original,load("replay/source_controls.json.gz",primary["source_controls"]["sha256"]),
        load("replay/pilot.json",scan["negative_control_442"]["sha256"]),load("replay/source_survival.json.gz",primary["survival_all_accepted_ages"]["sha256"]))
    omissions=compare_omission(base,births,original,load("replay/interventions.json.gz",primary["source_omission_controls"]["sha256"]))
    mechanism=verify_flip_trials(base,births,load("mechanism/explanation.json"))
    report={"artifact_seal":seal,"accepted_stop":stage,"all_raw_scanned_rows_and_order_matched":len(saved_raw["rows"]),
            "scored_uses_checked":len(scan["uses"]),"complete_source_omission_minimum_and_main_tables":counts,
            "earlier_controls_and_survival":controls,"sealed_omission_queries":omissions,"same_use_one_bit_explanation":mechanism,
            "full_raw_prefix_counts":expected_counts,"producer_inputs_sha256":claimed}
    atomic_record(HERE/"issued_receipt.json",report)
    print(json.dumps(report,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal",required=True)
    run(parser.parse_args().seal)
