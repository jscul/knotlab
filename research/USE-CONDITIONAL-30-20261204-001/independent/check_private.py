"""Replay both issued comparator arms and the saved single-grown-knot interventions."""

import argparse
from hashlib import sha256
from itertools import product
import json

from pysat.solvers import Glucose4

from conditional import (ANCHOR,FOLLOWUP_SHA,HERE,HOLDER,INPUTS,JOIN,ROOT,TARGETS,TERMINAL_SHA,USE,admitted,atomic_record,
                         clauses,exact,git_bytes,model,names,pins,require,source)
from private import audit_private
from replay_core import projected_holder


ARTIFACT = ROOT/"artifacts/USE-CONDITIONAL-30-20261204-001/USE-CONDITIONAL-30-20261204-001-E001_birth_348"
INTERVENTION = ARTIFACT/"intervention"


def loaded(path,seal,expected=None):
    raw = git_bytes(path,seal,expected) if seal else path.read_bytes()
    digest = sha256(raw).hexdigest()
    require(expected is None or digest==expected,"A control record differs from its issued digest")
    return json.loads(raw),digest


def core_replay(source_laws,support,core):
    require(core["source_digest"]==exact.stamp(source_laws) and core["source_count"]==len(source_laws) and core["support"]==list(support)
            and core["order"]=="descending" and core["source_age"]==ANCHOR,"The issued control skipped or changed the first 198 source core")
    width = max(names(source_laws))+1
    cnf = [(-(width+1+i),*clause) for i,law in enumerate(source_laws) for clause in clauses((law,))]
    kept = set(range(len(source_laws)))
    with Glucose4(bootstrap_with=cnf) as solver:
        for i in reversed(range(len(source_laws))):
            trial = kept-{i}
            enabled = tuple(width+1+j for j in sorted(trial))
            if not any(solver.solve(assumptions=enabled+pins(support,exact.as_word(raw,support))+pins((HOLDER,),str(1-b)))
                       for b,raw in enumerate(TARGETS)):
                kept = trial
    require(sorted(kept)==core["source_indices"], "Independent descending removal gives a different ordered source core")
    renaming = {int(k):v for k,v in core["fresh_name_map"].items()}
    rebuilt = [tuple(sorted(renaming.get(x,x) for x in source_laws[i])) for i in sorted(kept)]
    require(tuple(rebuilt)==exact.raw_knots(core["private_laws"]) and renaming[HOLDER]==core["q"],
            "The specific copied laws differ from the issued fresh map")
    for i in sorted(kept):
        witness = core["minimality_witnesses"][str(i)]
        raw = int(witness["source_state_hex"],16)
        sign = witness["bin"]
        require((raw>>HOLDER)&1 == witness["wrong_sign"] == 1-sign and
                exact.as_word(raw,support)==exact.as_word(TARGETS[sign],support) and not admitted(raw,source_laws[i])
                and all(admitted(raw,source_laws[j]) for j in kept if j != i),"A reported core-knot withdrawal witness fails")
    return renaming,tuple(rebuilt)


def actual_witnesses(base,births,support,record,own):
    src = base+births[:ANCHOR]
    require(record["source"]["sha256"]==TERMINAL_SHA and record["reference"]["sha256"]==FOLLOWUP_SHA
            and record["reference_stage_sha256"]==exact.stamp(src) and record["support"]==list(support)
            and record["actual_before_sha256"]==exact.stamp(base+births[:USE-1])
            and record["actual_after_sha256"]==exact.stamp(base+births[:USE]), "The issued release sheet uses another source or use")
    expected = {tuple(row["deleted_original_indices"]):[r["copied_equal_word"] for r in row["released"]] for row in own["positive_sets"]}
    group = {}
    for row in record["release_witnesses"]:
        cut, b = tuple(row["deleted_start_indices"]),row["bin_index"]
        raw,old = (int(row[key],16) for key in ("actual_state_hex","reference_state_hex"))
        fixed = exact.as_word(TARGETS[b],support)
        failed = [i for i,law in enumerate(base) if not admitted(raw,law)]
        require(failed and failed==row["violated_start_indices"] and set(failed)<=set(cut)
                and all(admitted(raw,law) for law in births[:USE]) and all(admitted(old,law) for law in src)
                and exact.as_word(raw,support)==fixed==exact.as_word(old,support) and exact.as_word(old,(HOLDER,))==str(b)
                and exact.as_word(raw,JOIN)==str(1-b)+str(b)*2 and row["equal_word"]==str(b)*3,
                "A supplied raw release or intact 198 reference does not match its exact signed assignment and laws")
        group.setdefault(cut,[]).append({"copied_equal_word":row["equal_word"],"actual_state_hex":hex(raw)})
    require({k:[w["copied_equal_word"] for w in v] for k,v in group.items()}==expected
            and len(record["release_witnesses"])==sum(map(len,expected.values()))==68,
            "The separately produced release labels do not match the independently tested 561 cuts")
    for r in record["cut_rows"]:
        cut=tuple(r["deleted_start_indices"])
        require(r["equal_word_allowed"]==[str(v)*3 in expected.get(cut,()) for v in (0,1)],"An issued actual scoring row differs")
    return [{"deleted_original_indices":cut,"released":rows} for cut,rows in group.items()]


def details_check(base,births,core,renaming,support,releases,arm,rank):
    q = core["q"]
    retained = births[:USE-1]
    copied = exact.raw_knots(core["private_laws"])
    sponsor = exact.raw_knots(arm["funding_laws"])
    final = tuple(arm["private_upper_knot"])
    pre = base+retained+copied+sponsor
    require(arm["pre_use_sha256"]==exact.stamp(pre) and arm["post_use_sha256"]==exact.stamp(pre+(final,))
            and arm["active_old_names"]==list(names(base+retained)) and not arm["inactive_old_names"],"The private comparator failed to keep the complete actual identity")
    raw_sponsor = next((i,k) for i,k in enumerate(retained,1) if {HOLDER,44}<=set(k))
    require(raw_sponsor==(83,(30,33,44)) and final==(44,74,q),"The raw in-use pair or old partner was replaced")
    if rank==1:
        require(sponsor==((33,44,q),) and arm["funding_source"]=={"birth":83,"law":[30,33,44]},"The first sponsor is not the earliest relabelled real one")
    else:
        fresh=sponsor[0][-1]
        require(sponsor==((44,q,fresh),) and fresh==max(names(base+retained+copied))+1
                and arm["funding_source"]=={"sponsoring_pair":[44,q]},"The second sponsor is not the registered next fresh third")
    findings = audit_private(base,births,support,retained,copied,sponsor,renaming,final,ANCHOR,releases,score=(rank==2))
    require(findings["qualifying_prior_pairs_at_join"]==[tuple(p) for p in arm["held_upper_pairs"]]
            and findings["repeated_private_pairs_connected_to_q"]==core["q_component_repeated_pairs"]
            and findings["is_matched_on_all_tested_raw_witnesses"] is arm["matched"]
            and findings["prefixes"]["prefixes_certified_including_start"]-1==arm["written_prefixes"]["prefixes_certified"],
            "An issued private gate, pair or match differs from the independent replay")
    matches = findings["full_raw_release_extension_checks"]
    for code,claimed in zip(matches,arm["whole_and_reduced_release_witnesses"],strict=True):
        raw = int(claimed["actual_state_hex"],16)
        require(code["actual_state_hex"]==hex(raw) and code["original_indices"]==tuple(claimed["deleted_start_indices"])
                and code["reference_sign"]==claimed["bin_index"],"The comparison substituted another actual release assignment")
        for label,prefix in [("whole","private"),("support_and_other_ports","reduced")]:
            copy = claimed[label]
            allow = code[f"{prefix}_extension_before"]
            require(allow is copy["before_extends"] and code[f"{prefix}_extension_after"] is not copy["after_excludes"],"The matched extension checks disagree")
            if allow:
                mapped = int(copy["extension_hex"],16)
                kept = tuple(k for i,k in enumerate(base) if i not in code["original_indices"])+retained+copied+sponsor
                sign = str(code["reference_sign"])
                raw_cols = names(base+retained) if label=="whole" else support+JOIN[1:]
                require(all(admitted(mapped,k) for k in kept) and exact.as_word(mapped,raw_cols)==exact.as_word(raw,raw_cols)
                        and exact.as_word(mapped,(q,*JOIN[1:]))==sign*3,"An issued extension model fails a fixed raw value or retained law")
    failure = [v for v in matches if not v["private_extension_before"] or v["private_extension_after"] or
               not v["reduced_extension_before"] or v["reduced_extension_after"]]
    return findings,{"rank":rank,"join":final,"sponsor":sponsor,"old_partner_identity":JOIN[1:],"older_real_sponsor":raw_sponsor,
                     "q":q,"whole_addresses_checked":len(names(base+retained)),"failing_real_release_matches":failure,
                     "prefixes_checked_including_original_start":findings["prefixes"]["prefixes_certified_including_start"]}


def read_counterfactual(stage, source_stage, support, raw):
    width = max(names(stage))+1
    mapping = {x:x if x in support else width+x for x in names(source_stage)}
    mirror = tuple(tuple(mapping[x] for x in law) for law in source_stage)
    ports=(HOLDER,mapping[HOLDER],*JOIN[1:])
    fixed = pins(INPUTS,exact.as_word(raw,INPUTS))
    current, substituted = set(),set()
    models = {}
    with Glucose4(bootstrap_with=list(clauses(stage+mirror))) as solver:
        for bits in product("01",repeat=4):
            group = "".join(bits)
            if not solver.solve(assumptions=fixed+pins(ports,group)):
                continue
            state = model(solver)
            require(all(admitted(state,k) for k in stage+mirror) and exact.as_word(state,ports)==group,
                    "A frozen withdrawal yields an invalid state on the current or copied system")
            current.add(group[0]+group[2:])
            substituted.add(group[1]+group[2:])
            models[group]=hex(state)
    return {"physical":sorted(current),"intact_reading":sorted(substituted),"four_port_models_hex":models}


def origin_overlap(base,births,support,report):
    require(report["upper_record_sha256"]==TERMINAL_SHA and report["source_valid_retained_names"]==list(support), "Wrong recorded leave-one-law counterfactual")
    stage = base+births[:ANCHOR]
    readings = []
    for line in report["signed_originals"]:
        raw = line["original_word"]
        cases=[]
        for observed in line["uses"]:
            removed=observed["omitted_single_grown_birth"]
            before, after = [read_counterfactual(base+tuple(law for i,law in enumerate(births[:age],1) if i!=removed),stage,support,raw)
                             for age in (USE-1,USE)]
            for kind,found in [("before_348",before),("after_348",after)]:
                for original_key,check_key in [("intact_reading_triples","intact_reading"),("physical_triples","physical")]:
                    require(observed[kind][original_key]==[int(w,2) for w in found[check_key]],"The protected signed removal table differs on the saved original word")
            cases.append({"removed_birth":removed,"before_347":before,"after_348":after})
        readings.append({"original_word_hex":hex(raw),"cases":cases})
    prior, at198, at347 = (projected_holder(base+births[:age],HOLDER) for age in (ANCHOR-1,ANCHOR,USE-1))
    known = json.loads((HERE/"all_eligibility_receipt.json").read_text())
    losses = known["original_words_losing_an_actual_join_word_in_selected_bins"]
    bins = []
    overlap = set()
    for b, target in enumerate(TARGETS):
        in_bin = lambda word: exact.as_word(word,support)==exact.as_word(target,support)
        became_fixed = sorted(w for w,m in at198.items() if in_bin(w) and m==1<<b and prior.get(w)==3)
        persisted = [w for w in became_fixed if w in at347]
        later_losses = sorted(r["original_word"] for r in losses if r["bin"]==b)
        overlap.update(set(later_losses).intersection(became_fixed))
        bins.append({"sign":b,"originals_in_bin_198":sum(in_bin(w) for w in at198),"originals_in_bin_347":sum(in_bin(w) for w in at347),
                     "newly_fixed_at_198":became_fixed,"of_these_still_feasible_at_347":persisted,"lost_a_triple_at_348":later_losses})
    count_all = sum(prior.get(w)==3 and m in (1,2) for w,m in at198.items())
    require(bins==report["bin_census"] and count_all==report["fixed_at_198_on_all_original_inputs"]
            and sorted(overlap)==report["fixed_at_198_and_lost_triple_at_348_in_selected_bins"], "A fixed-cohort identity or intersection differs")
    return readings,{"bins":bins,"newly_fixed_global":count_all,"newly_fixed_and_lost_tuple":sorted(overlap)}


def run(seal):
    paths = {}
    def get(path, expected=None):
        report, digest = loaded(path,seal,expected)
        paths[str(path.relative_to(ROOT))]=digest
        return report

    selected = get(INTERVENTION/"selected_private.json")
    actual = get(INTERVENTION/"actual.json")
    private = get(INTERVENTION/"private.json")
    scored = get(INTERVENTION/"private_deletions.json")
    first = get(INTERVENTION/"arms/198-001.json")
    arm = get(INTERVENTION/selected["arm_file"],selected["arm_sha256"])
    core = get(INTERVENTION/selected["core_file"],arm["core_sha256"])
    require(selected["ordinal"]==2 and selected["source_age"]==ANCHOR and selected["context"]=="full raw pre-use"
            and private["history_sha256"]==TERMINAL_SHA and private["matched"] and private["last_source_age_scored"]==ANCHOR
            and [trial["matched"] for trial in private["source_phases"][0]["trials"]]==[False,True],"The issued comparison did not stop at its first matched arm")
    base,births,_=source()
    own = json.loads((HERE/"conditional_receipt.json").read_text())
    support=tuple(own["all_frozen_minimum_support_rows"]["first_eligible"]["support"])
    rename,_=core_replay(base+births[:ANCHOR],support,core)
    released=actual_witnesses(base,births,support,actual,own["actual_lower_tests"])
    rejected, rejected_label = details_check(base,births,core,rename,support,released,first,1)
    accepted, accepted_label = details_check(base,births,core,rename,support,released,arm,2)
    require(not rejected["is_matched_on_all_tested_raw_witnesses"] and accepted["is_matched_on_all_tested_raw_witnesses"], "The two private sponsor arms were scored in the wrong order")
    panel = accepted["all_private_deletions"]
    require((panel["singles_tested"],panel["pairs_tested"])==(scored["single_law_count"],scored["pair_count"]),"Wrong private dropout denominator")
    for (cut, words), row in zip(panel["decisions"],scored["rows"],strict=True):
        require(tuple(row["deleted_start_indices"])==cut and words==[s["equal_word"] for s in row["signed_checks"] if s["released"]],"A private deletion cell differs from the independent scorer")
    overlap,cohorts=origin_overlap(base,births,support,get(ARTIFACT/"origin_overlap.json"))
    receipt={"artifact_seal":seal,"artifact_sha256":paths,"copied_core_laws":len(core["private_laws"]),"first_arm":rejected_label,
             "accepted_arm":accepted_label,"accepted_control":accepted,"origin_overlap_tables":overlap,"origin_overlap_cohorts":cohorts}
    atomic_record(HERE/"private_and_origin_receipt.json",receipt)
    print(json.dumps({"first_arm":rejected_label,"accepted_arm":accepted_label,"private_cut_positive_count":len(panel["positive_cases"]),
                      "accepted_real_release_extension_pairs":len(accepted["full_raw_release_extension_checks"]),
                      "leave73_after348":[(r["original_word_hex"],c["after_348"]["intact_reading"]) for r in overlap for c in r["cases"] if c["removed_birth"]==73]},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal")
    run(parser.parse_args().seal)
