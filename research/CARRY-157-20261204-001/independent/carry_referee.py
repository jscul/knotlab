"""Independently audit the first restored old partner of 157 on the exact twelve originals."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import takewhile
import json
from pathlib import Path
import sys

from pysat.solvers import Glucose4


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PREDECESSOR=ROOT/"research/FIRST-USE-157-20261204-001/independent"
sys.path.insert(0,str(PREDECESSOR))
from audit import (ANCHORS,ANCHOR,COHORT_SHA,FLIP,FULL_INPUT_MASK,HOLDER,INPUTS,LIMIT,OLDER_SOURCE_LAW,SOURCE_USE,TERMINAL,
                   TERMINAL_SEAL,TERMINAL_SHA,admitted,atomic_record,clauses,exact,git,git_bytes,model,names,pinned_cohort,pins,prefix_gates,ref,require)
from replay_core import RAW_OFFSET,independent_raw,restore_archived
from same_input_audit import FOLLOWUP_SEAL,FOLLOWUP_SHA,OLD_ARTIFACT
sys.path.pop(0)


AFTER=442
PRIOR_EVIDENCE="db6164f3598f2d89abeead3111025f7160fb94ef"
PRIOR=ROOT/"artifacts/FIRST-USE-157-20261204-001/FIRST-USE-157-20261204-001-E001_first_later_use/replay/primary.json"
PRIOR_COHORT_SHA="ab624929ae9cb4f222bebb31f2bc41a17d6c109a56e0670302fccffb00763b7d"


def registered_source():
    old=git_bytes(PRIOR,PRIOR_EVIDENCE)
    decision=json.loads(old)
    cohort,source=pinned_cohort()
    source_record=json.loads(git_bytes(PRIOR.parent/"source.json",PRIOR_EVIDENCE,PRIOR_COHORT_SHA))
    require(decision["selected_birth"]==AFTER and decision["omission_397"]["status"]=="inapplicable" and
            all((raw>>21)&1==1-t for raw,t in cohort.items()) and source["signed_cohort_sha256"]==COHORT_SHA
            and source_record["original_and_sign_157_sha256"]==COHORT_SHA
            and [[r["original"],r["sign_157"]] for r in source_record["selected"]]==[list(x) for x in cohort.items()],
            "The fixed twelve source inputs do not match the original 442 cutoff and complement relation")
    return cohort,{"prior_first_use_sha256":sha256(old).hexdigest(),"prior_first_use_seal":PRIOR_EVIDENCE,"source_selection":source}


def project(stage,cohort,boundary,reference=None):
    """Block raw or literal copied-holder words for each complete original input."""
    width=max(max(names(stage)),max(boundary))+1
    ports=boundary
    mirror={}
    if reference is None:
        formula=stage
    else:
        mirror={x:x if x in INPUTS else x+width for x in names(reference)}
        require(set(mirror.values()).intersection(names(stage))==set(INPUTS),"The intact reference is linked through a grown member")
        formula=stage+tuple(tuple(mirror[x] for x in law) for law in reference)
        ports=(HOLDER,mirror[HOLDER],*boundary[1:])
    guard_start=max(max(names(formula)),max(ports))+2
    by_raw={}
    with Glucose4(bootstrap_with=list(clauses(formula))) as solver:
        for index,(raw,sign) in enumerate(cohort.items()):
            active=guard_start+index
            fixed=pins(INPUTS,exact.as_word(raw,INPUTS))
            table={}
            while solver.solve(assumptions=fixed+(active,)):
                large=model(solver)
                actual=large&((1<<width)-1)
                joint=exact.as_word(large,ports)
                require(actual&FULL_INPUT_MASK==raw and joint not in table and all(admitted(actual,k) for k in stage),
                        "An exact boundary witness repeats or violates a retained law")
                witness={"actual_state_hex":hex(actual)}
                if mirror:
                    copied=sum(1<<x for x,y in mirror.items() if large>>y&1)
                    require(copied&FULL_INPUT_MASK==raw and (copied>>HOLDER)&1==sign and all(admitted(copied,k) for k in reference),
                            "The intact copied state changes the original identity or inherited sign")
                    witness["intact_397_state_hex"]=hex(copied)
                table[joint]=witness
                solver.add_clause((-active,*(-s for s in pins(ports,joint))))
            solver.add_clause((-active,))
            by_raw[raw]=dict(sorted(table.items()))
    require(all({w.translate(FLIP) for w in first}==set(by_raw[raw^FULL_INPUT_MASK]) for raw,first in by_raw.items()),
            "The exact projected complementary inputs disagree")
    return by_raw


def score_use(base,births,cohort):
    age=len(births)
    law=births[-1]
    require(HOLDER in law and age>AFTER,"A scoring stage is outside the registered scan")
    boundary=(HOLDER,*[v for v in law if v!=HOLDER])
    pre,post=base+tuple(births[:-1]),base+tuple(births)
    held=set(names(pre))
    introduced=set(law)-held
    prior,after=(project(stage,cohort,boundary) for stage in (pre,post))
    records={}
    classified=Counter()
    challengers={}
    joint_exposed={}
    for raw,t in cohort.items():
        old,new=prior[raw],after[raw]
        require(all(int(w[0])==t for w in old) and set(new)==set(old)-{"000","111"},"The target use removes a mixed word or changes an inherited sign")
        if not old:
            status="already_absent"
        elif not new:
            status="entire_original_erased"
        elif old.keys()==new.keys():
            status="survives_unchanged"
        else:
            status="survives_joint_loss"
            joint_exposed[raw]=t
        classified[status]+=1
        row={"original":raw,"original_hex":hex(raw),"inherited_157":t,"before":old,"after":new,"input_status":status,"partners":[]}
        for pos,name in enumerate(boundary[1:],1):
            a={w[pos] for w in old}
            b={w[pos] for w in new}
            newly_fixed=bool(new) and len(a)==2 and len(b)==1
            previously_grown=name in held and name not in INPUTS
            eligible=newly_fixed and previously_grown
            details={"name":name,"before":sorted(a),"after":sorted(b),"previously_grown":previously_grown,
                     "raw_retained_old_partner_eligible":eligible,"fresh_born_fixed":newly_fixed and name in introduced}
            if name in introduced and old:
                require(a=={"0","1"},"The virtual before-use coordinate is not unrestricted")
            if eligible:
                require(b=={str(1-t)} and str(t)*3 in old,"An actual old-partner sign disappears without its exact pre-use equal word")
                challengers[raw]=t
            row["partners"].append(details)
        if introduced:
            old_columns=tuple(i for i,x in enumerate(boundary) if x not in introduced)
            kept=lambda rows:{tuple(w[i] for i in old_columns) for w in rows}
            require(kept(old)==kept(new),"A fresh-third substitution removes a genuinely older assignment")
        records[raw]=row
    direct=0
    marginal=0
    diagnostic_joint=[]
    if joint_exposed:
        kept=base+tuple(k for j,k in enumerate(births,1) if j!=SOURCE_USE)
        copied=base+tuple(births[:SOURCE_USE])
        retest=project(kept,joint_exposed,boundary,reference=copied)
        for raw,t in joint_exposed.items():
            row=records[raw]
            table=retest[raw]
            row["literal_post_without_397_projection"]=table
            equal_key=str(1-t)+str(t)*3
            row["copied_equal_restores_no_marginal_required"]=equal_key in table
            if equal_key in table and raw not in challengers:
                proof=int(table[equal_key]["actual_state_hex"],16)
                require(exact.as_word(proof,OLDER_SOURCE_LAW)==str(1-t)*3 and admitted(proof,law),"A diagnostic joint restoration does not literally violate the omitted law")
                diagnostic_joint.append(raw)
            for pos,partner in enumerate(row["partners"],2):
                if not partner["raw_retained_old_partner_eligible"]:
                    continue
                recovered=[word for word in table if word[pos]==str(t)]
                partner["lost_sign"]=t
                partner["lost_sign_returns_omitting_397"]=bool(recovered)
                partner["same_copied_equal_triple_returns"]=equal_key in recovered
                partner["all_recovered_literal_boundary_words"]=recovered
                partner["full_return_witnesses"]={w:table[w] for w in recovered}
                if recovered:
                    marginal+=1
                    direct+=int(equal_key in recovered)
                    for word in recovered:
                        proof=int(table[word]["actual_state_hex"],16)
                        require(word[:2]==str(1-t)+str(t) and exact.as_word(proof,OLDER_SOURCE_LAW)==str(1-t)*3
                                and admitted(proof,law) and not admitted(proof,OLDER_SOURCE_LAW),
                                "A restored sign does not violate only the omitted source law with 21=30=157=1−t")
                        if word==equal_key:
                            antecedent=proof^(1<<HOLDER)
                            if all(admitted(antecedent,k) for k in pre) and exact.as_word(antecedent,boundary)==str(t)*3:
                                partner["equal_word_before_actual_use_and_one_bit_return_pair_hex"]= [hex(antecedent),hex(proof)]
    return {"birth":age,"knot":law,"role_order":boundary,"fresh_names":sorted(introduced),"input_class_counts":dict(classified),
            "eligible_old_partner_tests":sum(s["raw_retained_old_partner_eligible"] for r in records.values() for s in r["partners"]),
            "marginal_returns":marginal,"also_exact_copied_equal_triple_returns":direct,"marginal_only_returns":marginal-direct,
            "diagnostic_only_joint_restorations_without_an_eligible_partner":diagnostic_joint,
            "scored_before_roster_sha256":exact.stamp(pre),"scored_after_roster_sha256":exact.stamp(post),"signed_original_rows":list(records.values())}


def check_earlier_controls(base,births,cohort):
    require(len(births)==AFTER and births[SOURCE_USE-1]==OLDER_SOURCE_LAW and births[-1]==(21,HOLDER,172),
            "The source-only controls use a differing earlier sequence")
    earlier,source=(project(base+tuple(births[:n]),cohort,(HOLDER,)) for n in (SOURCE_USE-1,SOURCE_USE))
    pre,post=(project(base+tuple(births[:n]),cohort,(HOLDER,21,172)) for n in (AFTER-1,AFTER))
    require(all(set(earlier[raw])=={"0","1"} and set(source[raw])=={str(t)} and pre[raw] and pre[raw].keys()==post[raw].keys()
                and all(w[:2]==str(t)+str(1-t) for w in pre[raw]) for raw,t in cohort.items()),
            "The independently replayed earlier positive or inactive same-pair control failed")
    return {"fixed_at_397":len(cohort),"source_442_originals_with_no_change":len(cohort),
            "source_and_negative_case_sha256":exact.stamp([earlier,source,pre,post])}


def audit_raw_to_stop(archive,base,births):
    age=len(births)
    original=ref(archive["phase_trace"],TERMINAL_SEAL)
    collected=[]
    for row in original["rows"]:
        collected.append(row)
        if row[1]==age and row[5]=="accepted":
            break
    last=collected[-1]
    require((last[1],tuple(last[4]),last[5])==(age,births[-1],"accepted"),"The raw clock does not stop at the compared accepted birth")
    after=[row for row in collected if row[1]>AFTER]
    reasons=Counter(row[5]+"_"+row[6] for row in collected if row[6] is not None)
    counts=Counter(row[5] for row in collected)
    raw_counts={"raw_offers":len(collected),"accepted_births":counts["accepted"],"rejected_offers":counts["rejected"],"repeat_offers":counts["repeat"]}
    raw_counts.update({label:reasons[label] for label in ("accepted_fresh","accepted_word_scan","rejected_three_held_laws","rejected_word_scan")})
    refused=list(takewhile(lambda r:r["raw_draw"]<=last[0],ref(archive["phase_refusals"],TERMINAL_SEAL)["records"]))
    stream,archived_base,archived_initial,inherited=restore_archived()
    require((archived_base,archived_initial)==(base,births[:ANCHOR]),"The independent proposer was restored from a different old history")
    trimmed={**original,"rows":collected,"raw_sha256_compact_json":exact.stamp(collected),"counts":raw_counts,"refusals":refused}
    raw_check=independent_raw(stream,births[ANCHOR:],trimmed,ANCHOR,RAW_OFFSET)
    old_source=json.loads(git_bytes(OLD_ARTIFACT/"replication/followup.json",FOLLOWUP_SEAL,FOLLOWUP_SHA))
    setup=ref(old_source["registered_prefix"],FOLLOWUP_SEAL)
    early=ref(setup["raw_traces"],FOLLOWUP_SEAL)["histories"][0]["rows"]+ref(old_source["new_offers"],FOLLOWUP_SEAL)["rows"]
    require([r[0] for r in early]==list(range(1,RAW_OFFSET+1)),"The inherited proposal digest omits a pre-198 raw draw")
    candidate_rows=[row for row in after if HOLDER in row[4]]
    matches=[row for row in candidate_rows if row[5]=="accepted"]
    known={v:0 for v in INPUTS}
    for j,law in enumerate(births,1):
        for v in law:
            known.setdefault(v,j)
    use_clocks=[]
    for row in matches:
        j,pair,third,law=row[1:5]
        roster=base+births[:j-1]
        donors=[(0 if i<len(base) else i-len(base)+1,k) for i,k in enumerate(roster) if set(pair)<=set(k)]
        require(tuple(law)==births[j-1] and donors and (known[third]<j or third==max(names(roster))+1),
                "An accepted target lacks its actually sampled earlier pair or eligible third")
        use_clocks.append({"birth":j,"raw_row":row,"first_held_sponsor":donors[0],"name_origin_accepted_births":[[v,known[v]] for v in law],
                           "introduced":sorted(v for v in law if known[v]==j)})
    return {"restored_raw_draws_through_198":RAW_OFFSET,"last_raw_draw_at_442":after[0][0]-1,
            "all_independent_restored_draws":raw_check,"raw_range_in_registered_window":[after[0][0],last[0]],
            "raw_registered_window_sha256":exact.stamp(after),"raw_1_through_442_sha256":exact.stamp(early+[r for r in collected if r[1]<=AFTER]),
            "raw_1_through_stop_sha256":exact.stamp(early+collected),"archived_counts_through_198":inherited["archived_raw_counts"],
            "raw_window_dispositions":dict(Counter(row[5] for row in after)),"all_relevant_raw_rows_through_stop":candidate_rows,
            "all_relevant_rejections_through_stop":[v for v in refused if v["raw_draw"] in {r[0] for r in candidate_rows if r[5]=="rejected"}],
            "actual_accepted_use_clocks":use_clocks,"complete_ordered_roster_sha256":exact.stamp(base+births)}


def run(seal):
    git_bytes(HERE.parent/"preregistration.md",seal,check_worktree=False)
    git("merge-base","--is-ancestor",PRIOR_EVIDENCE,seal)
    cohort,registered=registered_source()
    saved=json.loads(git_bytes(TERMINAL,TERMINAL_SEAL,TERMINAL_SHA))
    require(saved["terminal_birth"]==len(saved["births"])==LIMIT,"Saved accepted history does not reach the promised bound")
    base=exact.raw_knots(saved["base"])
    kept=list(exact.raw_knots(saved["births"][:AFTER]))
    registered["frozen_controls"]=check_earlier_controls(base,kept,cohort)
    results=[]
    stopped=None
    for j in range(AFTER+1,LIMIT+1):
        law=tuple(saved["births"][j-1])
        kept.append(law)
        if HOLDER not in law:
            continue
        audited=score_use(base,kept,cohort)
        require(audited["birth"]==j,"The order of actual scored events differs from the accepted clock")
        results.append(audited)
        if audited["marginal_returns"]:
            stopped=j
            break
    prior=exact.raw_knots(kept)
    raw=audit_raw_to_stop(saved,base,prior)
    require([r["birth"] for r in results]==[r["birth"] for r in raw["actual_accepted_use_clocks"]] and len(prior)==(stopped or LIMIT),
            "The registered accepted incidences or endpoint are incomplete")
    survivors=project(base+prior,cohort,(HOLDER,))
    recap={"design_seal":seal,"archived_history_sha256":TERMINAL_SHA,"source":registered,"accepted_cutoff":len(prior),"first_marginal_return_birth":stopped,
           "clock":raw,"independent_whole_prefix_gates":prefix_gates(base,prior,0),
           "exact_originals_surviving_at_end":sum(bool(v) for v in survivors.values()),"source_anchor_end_status":[[hex(raw),list(survivors[raw])] for raw in ANCHORS],
           "source_originals_at_end":survivors,"scored_uses":results}
    atomic_record(HERE/"carry_receipt.json",recap)
    print(json.dumps({"cutoff":len(prior),"stopping_birth":stopped,"exact_originals_surviving_at_end":recap["exact_originals_surviving_at_end"],
                      "uses":[{k:v for k,v in r.items() if k!="signed_original_rows"} for r in results]},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--design",required=True)
    run(parser.parse_args().design)
