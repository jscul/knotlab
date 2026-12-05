"""Exact replay of the sealed control at the first actual release."""

import argparse
from hashlib import sha256
from itertools import combinations
import json
import sys

from pysat.solvers import Glucose4

from first_candidate import verify_witnesses
from issued_origin import FAMILY
from literal import ALL3, MIXED, literal_projection
from starting_layer import HERE, ORIGINALS, PREVIOUS, ROOT, admitted, clauses, exact, git_bytes, names, pins, require, satisfying_state, whole_gate

sys.path.insert(0,str(PREVIOUS))
from gate_replay import native_offer,solve
sys.path.pop(0)


def core_check(doc,source,actual,holder,support,anchors):
    order=doc["order"]
    require(doc["source_digest"]==exact.stamp(source) and doc["raw_pre_use_digest"]==exact.stamp(actual)
            and doc["holder"]==holder and doc["support"]==list(support) and doc["holder_present_before_source"],
            "The private source changes the frozen source, context, or reading")
    remaining=set(range(len(source)))
    if order!="full":
        tried=sorted(remaining,reverse=order=="descending")
        guards=tuple(max(names(source))+2+i for i in range(len(source)))
        formula=[(-g,*c) for g,k in zip(guards,source,strict=True) for c in clauses((k,))]
        require(tried==doc["attempted_source_indices"],"Source thinning changes its frozen order")
        with Glucose4(bootstrap_with=formula) as sat:
            for i in tried:
                trial=remaining-{i}
                active=tuple(guards[k] for k in sorted(trial))
                wrong=[j for j,(a,t) in enumerate(anchors) if sat.solve(assumptions=active+pins(support,exact.as_word(a,support))+pins((holder,),str(1-t)))]
                if not wrong:
                    remaining=trial
                    continue
                evidence=doc["minimality_witnesses"][str(i)]
                a,t=anchors[evidence["bin_index"]]
                state=int(evidence["source_state_hex"],16)
                require(evidence["bin_index"] in wrong and (state>>holder)&1==evidence["wrong_sign"]==1-t
                        and exact.as_word(state,support)==exact.as_word(a,support) and not admitted(state,source[i])
                        and all(admitted(state,source[j]) for j in trial),"A source thinning witness fails its retained roster or signed pins")
    indices=sorted(remaining)
    require(indices==doc["source_indices"] and len(source)-1 in remaining,"An independently rebuilt core has different source laws")
    start=max(names(actual))+1
    copied_names=sorted(set(names(tuple(source[i] for i in indices)))-set(support))
    rename={x:v for v,x in enumerate(copied_names,start)}
    copy=tuple(tuple(sorted(rename.get(x,x) for x in source[i])) for i in indices)
    q=rename[holder]
    require(doc["first_fresh"]==start and doc["q"]==q and doc["fresh_name_map"]=={str(x):v for x,v in rename.items()}
            and exact.raw_knots(doc["private_laws"])==copy and set(names(copy))&set(names(actual))==set(doc["shared_names"])<=set(support),
            "The constructed copy shares hidden old names or renames its holder inconsistently")
    pair_index={}
    for i,k in zip(indices,copy,strict=True):
        for p in combinations([x for x in k if x>=start],2):
            pair_index.setdefault(p,[]).append(i)
    connected={q}
    while added:={x for p in pair_index if connected&set(p) for x in p}-connected:
        connected.update(added)
    repeated=[{"fresh_pair":list(p),"source_indices":ids} for p,ids in sorted(pair_index.items()) if len(ids)>1]
    ours=[row for row in repeated if set(row["fresh_pair"])<=connected]
    original_count=len(source)-doc["source_age"]
    original_hits=[i for i,k in enumerate(actual[:original_count]) if k in copy]
    eligible=bool(ours) and not original_hits and len(copy)==len(set(copy))
    require(ours==doc["q_component_repeated_pairs"] and repeated==doc["repeated_fresh_pairs"] and original_hits==doc["literal_lower_hits"]
            and eligible==doc["structural_eligible"],
            "The selected control's repeated-pair requirement or earlier exclusions are wrong")
    feasible={}
    for a,t in anchors:
        held=pins(support,exact.as_word(a,support))
        yes,no=(solve(tuple(clauses(copy)),held+pins((q,),str(v)),prove=(v!=t)) for v in (t,1-t))
        require("state_hex" in yes and "state_hex" not in no,"The isolated copy no longer licenses its original single value")
        renamed_raw={rename.get(x,x):(a>>x)&1 for x in ORIGINALS if x in rename or x in support}
        full=pins(tuple(renamed_raw),"".join(map(str,renamed_raw.values())))
        earlier=tuple(clauses(copy[:-1]))
        require(all("state_hex" in solve(earlier,full+pins((q,),str(v))) for v in (0,1)),
                "A copied anchor is already fixed before its copied source knot")
        feasible[t]=int(yes["state_hex"],16)
    return copy,q,eligible,feasible,indices


def mirror_reference(stage,source,support):
    width=max(names(stage))+1
    lookup={x:x if x in support else width+x for x in names(source)}
    require(set(lookup.values())&set(names(stage))==set(support),"The independent reference shares more than the frozen original pins")
    return tuple(tuple(lookup[x] for x in k) for k in source),lookup


def tables(stage,source,original_h,q,ports,support,anchors):
    mirror,lookup=mirror_reference(stage,source,support)
    out={"physical":[],"reference":[]}
    with Glucose4(bootstrap_with=list(clauses(stage+mirror))) as sat:
        for a,t in anchors:
            held=pins(support,exact.as_word(a,support))
            for key,first in (("physical",q),("reference",lookup[original_h])):
                out[key].append([w for w in ALL3 if sat.solve(assumptions=held+pins((first,*ports),w))])
    with Glucose4(bootstrap_with=list(clauses(stage))) as sat:
        out["unrestricted_physical"]=[w for w in ALL3 if sat.solve(assumptions=pins((q,*ports),w))]
    return out


def private_prefixes(raw,copy,offers):
    stage=raw+copy+offers
    terminal=whole_gate(stage)
    require(terminal["passes"],"An intact or credited private endpoint fails the registered whole stage")
    current=list(raw)
    held=set(names(raw))
    old=0
    with Glucose4(bootstrap_with=list(clauses(raw))) as sat:
        for k in copy+offers:
            require(k not in current,"A private written prefix repeats an earlier law")
            if set(k)<=held:
                require(sat.solve(assumptions=pins(k,"000")),"The supplied prefix writes an already implied knot")
                witness=satisfying_state(sat)
                require(all(admitted(witness,j) for j in current) and exact.as_word(witness,k)=="000","A private precursor model does not cover its unwritten equal word")
                old+=1
            for c in clauses((k,)):
                sat.add_clause(c)
            held.update(k)
            current.append(k)
    return {"verified_written_additions":len(copy+offers),"all_held_predecessors":old,"endpoint_gate":terminal}


def same_states(arm,witnesses,base,births,source,copy,offers,q,h,support,anchors,standalone):
    examples={(r["deleted_start_indices"][0],r["bin_index"]):r for r in witnesses}
    old=names(base+births)
    ref_vars=names(source)
    mask=sum(1<<x for x in names(copy) if x not in support)
    results=[]
    for r in arm["same_cut_full_states"]:
        i,j,t=r["cut"],r["bin"],r["t"]
        raw,ref=(int(r[k],16) for k in ("raw_hex","reference_hex"))
        expected=examples[i,j]
        require(t==anchors[j][1] and raw==int(expected["actual_state_hex"],16) and ref==int(expected["reference_state_hex"],16),
                "A comparator avoids one distinct actual or reference assignment")
        pre=base[:i]+base[i+1:]+births[:-1]+copy+offers[:-1]
        supplied=int(r["private_extension_hex"],16)
        own=raw|(standalone[t]&mask)|((1-t)<<h)
        for state in (supplied,own):
            require(exact.as_word(state,old)==exact.as_word(raw,old) and exact.as_word(state,(q,h))==str(t)+str(1-t)
                    and all(admitted(state,k) for k in pre) and not admitted(state,offers[-1]),"A supplied extension changes old values or fails one accepted sponsor")
        profiles={}
        for key,stage in (("before",pre),("after",pre+offers[-1:])):
            mirror,alias=mirror_reference(stage,source,support)
            held=pins(old,exact.as_word(raw,old))+pins(tuple(alias[x] for x in ref_vars),exact.as_word(ref,ref_vars))
            query=solve(tuple(clauses(stage+mirror)),held,prove=True)
            require(("state_hex" in query)==(key=="before"),"With raw and separate reference fixed, an archived release does not match before and exclude after")
            profiles[key]=query
        require(r["matches"] and r["pre_with_q_t_h_opposite_a"] and not r["post_with_q_h_free"],"Published exact complete-state status differs")
        results.append({"cut":i,"bin":j,"licensed_sign":t,"old_labels_fixed":len(old),"separate_reference_labels_fixed":len(ref_vars),
                        "issued_pre_extension_hex":hex(supplied),"fixed_old_and_reference_clocks":profiles})
    require({(r["cut"],r["bin"]) for r in results}==set(examples) and len(results)==len(examples),"An issued complete signed release is missed")
    return results


def explain_single_knot(base,births,source,holder,ports,support,anchors,cut):
    direct=base[cut],births[1],births[20]
    require(direct==((3,14,22),(6,14,25),(3,25,30)) and support==(3,6,22),"The issued three-law deduction adds a different source law")
    explanations=[]
    for anchor,t in anchors:
        fixed={v:(anchor>>v)&1 for v in support}
        x=fixed[3]
        require((fixed[3],fixed[6],fixed[22])==(x,1-x,x),"The selected signed input is not the claimed complementary word")
        for k,out in zip(direct,(14,25,30),strict=True):
            a,b=[v for v in k if v!=out]
            require(a in fixed and b in fixed and fixed[a]==fixed[b],"A three-law implication lacks two equal antecedents")
            fixed[out]=1-fixed[a]
        require(fixed[30]==t,"The short chain does not preserve the actual source sign")
        explanations.append({"pinned_original":hex(anchor),"forced_14_25_30":[fixed[v] for v in (14,25,30)]})
    only=(base[cut],)
    all_except=base[:cut]+base[cut+1:]
    tested={}
    for label,lower in (("retained_only_13",only),("retained_all_except_13",all_except)):
        at=literal_projection(lower+births[:-1],lower+births,source,holder,ports,support,anchors,declared_originals=ORIGINALS)
        tested[label]=[at[when]["pooled"] for when in ("before","after")]
    require(tested=={"retained_only_13":[list(ALL3),list(MIXED)],"retained_all_except_13":[list(ALL3),list(ALL3)]},
            "The one starting knot alone does not distinguish the exact source or later binding")
    unpaid=sorted(set(ports)-set(names(only+births[:-1])))
    require(unpaid==list(ports),"The held pre-use identities in the one-start static roster differ")
    return {"laws":direct,"signed_propagation":explanations,"two_static_counterfactuals":tested,
            "sole_start_counterfactual": "Static allowed-state comparison on declared original values. Neither partner 5 nor 24 is held before birth 23 with only start 13 retained.",
            "not_held_before_23_on_sole_start":unpaid}


def run(revision):
    manifest={}

    def read(path,digest=None):
        payload=git_bytes(path,revision,digest)
        manifest[str(path.relative_to(ROOT))]=sha256(payload).hexdigest()
        return json.loads(payload)

    record=read(FAMILY/"result.json")
    independently=json.loads((HERE/"issued_history.json").read_text())
    require(independently["science_seal"]==revision and len(record["controls"])==1,"The control is not the first actual eligible positive on the verified prefix")
    control,=record["controls"]
    candidate=read(ROOT/control["candidate"],control["sha256"])
    folder=ROOT/control["directory"]
    selection=read(folder/"selection.json",control["selected_sha256"])
    arm=selection["selected"]
    registry=read(folder/"cores"/control["source_registry_file"],control["source_registry_sha256"])
    base,births=(exact.raw_knots(candidate[k]) for k in ("base","births"))
    source_age,holder=(candidate[k] for k in ("source_birth","holder"))
    support=tuple(candidate["support"])
    ports=tuple(candidate["ports"])
    anchors=tuple(zip(candidate["anchors"],candidate["licensed_signs"],strict=True))
    reference=base+births[:source_age]
    actual=base+births[:-1]
    credits=arm["registered_credited_cuts"]
    require(source_age==registry["source_age"]==21 and holder==30 and len(births)==candidate["use"]==record["accepted_births"]==23
            and arm["matched"] and credits==candidate["qualifying_raw_cut_indices"]==record["decision"]["lower_knots"]==[13],
            "The selected private arm changes the prospective actual outcome or credited starting knot")
    verify_witnesses(candidate,base,births,holder,ports,{"source_birth":source_age,"support":support,"anchors":anchors},credits)
    require([r["order"] for r in registry["orders"]]==["descending","ascending","full"],"The control skips an earlier fixed source copy")
    alternatives=[core_check(read(folder/"cores"/r["file"],r["sha256"]),reference,actual,holder,support,anchors) for r in registry["orders"]]
    require([row[2] for row in alternatives]==[False,False,True] and arm["order"]=="full"
            and [r["order"] for r in selection["earlier_trials"]]==["descending","ascending"],"The selected full source skips a structurally eligible earlier attempt")
    copy,q,_,standalone,indices=alternatives[-1]
    a,b=ports
    h=max(names(actual+copy))+1
    require(tuple(candidate["sponsor_pair"])==ports==(5,24) and arm["companion"]==b and q==arm["q"]==58 and h==arm["h"]==59
            and not set(base)&set(copy),"The funded comparator does not use the exact next fresh name and old paying pair")
    requested=(((a,b,h),(a,b)),((a,q,h),(a,h)),((a,b,q),(a,q)))
    offers=tuple(k for k,_ in requested)
    require(arm["paid_chain"]==[{"law":list(k),"paid_pair":list(p),"third":next(v for v in k if v not in p),"fresh":[h] if j==0 else []}
                                for j,(k,p) in enumerate(requested)],"A sponsor is out of the registered order")
    checked_gates=[]
    for cut,reported in zip((None,*credits),arm["intact_and_credited_contexts"],strict=True):
        raw=tuple(k for i,k in enumerate(base) if i!=cut)+births[:-1]
        supplied=raw+copy
        predecessor=whole_gate(supplied)
        require(predecessor["passes"] and reported["supplied_gate"]["passes"] and reported["cut"]==cut,"An intact or credited cut has an invalid supplied stage")
        paying=[]
        for j,(law,pair) in enumerate(requested):
            prefix=supplied+offers[:j]
            receipt=native_offer(prefix,law,pair,j==0)
            whole=whole_gate(prefix+(law,))
            require(whole["passes"] and reported["offer_gates"][j]["passes"],"An actual paying move in the control fails the unpinned gate")
            paying.append({**receipt,"whole_gate":whole})
        full=private_prefixes(raw,copy,offers)
        require(full["verified_written_additions"]==reported["independent_gates"]["all_prefixes"]["prefixes_certified"]
                and full["all_held_predecessors"]==reported["independent_gates"]["all_prefixes"]["future_laws_tested"]
                and reported["private_pre_sha256"]==exact.stamp(supplied+offers[:-1]) and reported["private_post_sha256"]==exact.stamp(supplied+offers),
                "The written private copy/sponsor chronology changes a staged roster")
        checked_gates.append({"starting_cut":cut,"supplied_gate":predecessor,"offers":paying,"certified_prefixes":full})
    complete=same_states(arm,candidate["actual_witnesses"],base,births,reference,copy,offers,q,h,support,anchors,standalone)
    before=actual+copy+offers[:-1]
    standalone_before=tables(before,reference,holder,q,ports,support,anchors)
    standalone_after=tables(before+offers[-1:],reference,holder,q,ports,support,anchors)
    require(arm["tables"]=={"before":standalone_before,"after":standalone_after}
            and standalone_before["unrestricted_physical"]==list(ALL3) and standalone_after["unrestricted_physical"]==list(MIXED),
            "The sealed signed or unconditional private reading differs from the exact table")
    panel=read(ROOT/control["cut_measurement"])
    require(panel["number_of_singletons"]==len(base)==32 and panel["private_positive_singletons"]==0 and panel["real_positive_singletons"]==credits
            and panel["unmeasured_free_names"]==[holder,q,h],"The final private panel changes its cut universe or fixes one observed hidden holder")
    for i,old in enumerate(panel["rows"]):
        require(old["starting_index"]==i and old["law"]==list(base[i]) and old["actual_equal_released"]==(i in credits),"An actual/private row omits the wrong lower law")
        cut=before[:i]+before[i+1:]
        one=tables(cut,reference,holder,q,ports,support,anchors)
        two=tables(cut+offers[-1:],reference,holder,q,ports,support,anchors)
        for j,(r,(_,t)) in enumerate(zip(old["private"],anchors,strict=True)):
            expected={"before":[w for w in ALL3 if int(w[0])==t],"after":[w for w in MIXED if int(w[0])==t]}
            require(r["t"]==t and r["reference_and_actual_other_ports"]==expected=={"before":one["reference"][j],"after":two["reference"][j]}
                    and not r["equal_released"] and r["released_state"] is None,"A private cut changes the signed zero-release table")
    explanation=explain_single_knot(base,births,reference,holder,ports,support,anchors,13)
    outcome={"science_seal":revision,"checked_science_files":manifest,"matched_first_actual_use":23,"source_age":source_age,"holder":holder,
             "actual_cut_indices":credits,"private_cut_indices":[],"private_singleton_tables_verified":len(panel["rows"]),
             "private_name_order":[q,h],"frozen_source_law_counts":[len(row[0]) for row in alternatives],
             "received_supplied_core":len(copy),"registered_whole_stage_and_paid_gates":checked_gates,
             "matched_complete_actual_and_reference_states":complete,"signed_tables":{"before":standalone_before,"after":standalone_after},
             "postselection_short_source_explanation":explanation,"canonical_mixed_table":exact.canonical((q,*ports),MIXED)}
    (HERE/"sealed_control_replay.json").write_text(json.dumps(outcome,indent=2)+"\n")
    print(json.dumps({"use":23,"actual":credits,"private":[],"copied_core_sizes":outcome["frozen_source_law_counts"],
                      "written_prefixes":[x["certified_prefixes"]["verified_written_additions"] for x in checked_gates],
                      "matched_complete_states":len(complete),"only_13_suffices":True},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal",required=True)
    run(parser.parse_args().seal)
