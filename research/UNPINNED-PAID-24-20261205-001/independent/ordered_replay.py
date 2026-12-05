"""Locate the first unpinned difference, then complete only by certified construction."""

import argparse
from contextlib import ExitStack
import json

from pysat.solvers import Glucose4

from read_unpinned import FLIP, WORDS, admitted, clauses, decisive_difference, pins, reference_is_observer, satisfying_state, solve
from rosters import AXES,H,HERE,OFFER,OFFER_PAIR,ORIGINAL_PINS,PAID,PREVIOUS,Q,ROOT,exact,names,reconstruction,require

from census import FAMILY as PREVIOUS_ARTIFACTS, artifact, git_bytes
from gate_replay import native_offer,whole_gate


FREEZE="cc0e3ef6fe676296495bc0a753728d7c9d82d81e"
PRIOR_TABLE_SEAL="959af5d5f8d76b2f0a94132475d853e7bbe2feec"
ISSUE_SEAL="a673f3f04e1bceb199caaf4ecce9fc4660860436"
FAMILY=ROOT/"artifacts/UNPINNED-PAID-24-20261205-001/UNPINNED-PAID-24-20261205-001-E001_quartet"
TYPES=("actual_intact","actual_omit_birth23","actual_omit_lower13","private_intact_off","private_intact_on","private_lower13_off","private_lower13_on")
ISSUED_TYPES=dict(zip(TYPES,("actual","omit_23","omit_lower","private_off","private_on","private_lower_off","private_lower_on"),strict=True))
COMPARISONS=(("private_intact_off","actual_omit_birth23"),("private_lower13_off","actual_omit_lower13"),
             ("private_intact_on","actual_intact"),("private_lower13_on","actual_intact"))
PHASES=("before_24","after_24")


def direct_order(stages):
    checked=[]
    stop=None
    with ExitStack() as stack:
        solvers={phase:{key:stack.enter_context(Glucose4(bootstrap_with=list(clauses(stage)))) for key,stage in stages[phase].items()} for phase in PHASES}
        for word in WORDS:
            row={"projected_word":word,"by_phase":{}}
            differing=[]
            for phase in PHASES:
                results={}
                for key in TYPES:
                    sat=solvers[phase][key]
                    opt=tuple(pins(AXES,word))
                    present=sat.solve(assumptions=opt)
                    state=None
                    if present:
                        model=satisfying_state(sat)
                        s=stages[phase][key]
                        require(0<=model<(1<<(max(names(s))+1)) and all(admitted(model,k) for k in s) and exact.as_word(model,AXES)==word,
                                "The independent direct reader misreports a full allowed state")
                        state=hex(model)
                    results[key]={"allowed":present,"direct_state_hex":state}
                checks=[]
                for private,actual in COMPARISONS:
                    same=results[private]["allowed"]==results[actual]["allowed"]
                    checks.append({"private":private,"actual":actual,"same":same})
                    if not same:
                        passing,missing=(private,actual) if results[private]["allowed"] else (actual,private)
                        table={k:{"full_model_hex_by_word":{word:r["direct_state_hex"]}} for k,r in results.items()}
                        differing.append({"phase":phase,**decisive_difference(stages[phase],(passing,missing),word,table)})
                row["by_phase"][phase]={"tables":results,"matching_comparisons":checks}
            checked.append(row)
            if differing:
                stop={"word":word,"decisive_differences":differing}
                break
    return checked,stop


def archived_models(stages,reference):
    old=artifact(PRIOR_TABLE_SEAL,{})(PREVIOUS.parent/"projected_reading/reading.json")
    named=tuple(old["five_name_order"])
    require(tuple(old["four_name_order"])==AXES and set(AXES)<set(named),"The existing witness archive uses a different four-name order")
    raw=old["all_four_stages_raw_fullstate_witnesses_by_projected_word"]
    observed={}
    for phase,old_key in zip(PHASES,("actual23","actual24"),strict=True):
        phase_result={}
        for w,encoded in raw[old_key].items():
            model=int(encoded,16)
            require(exact.as_word(model,named)==w and all(admitted(model,k) for k in stages[phase]["actual_intact"]+reference),
                    "An inherited actual model does not satisfy the exact saved stage and original source")
            phase_result.setdefault(exact.as_word(model,AXES),model)
        observed[phase]=phase_result
    require(len(observed["before_24"])==16 and len(observed["after_24"])==14,"The previously issued actual models no longer cover all recorded words")
    return observed


def lift(model,reference):
    renamed={v:31+j for j,v in enumerate(x for x in names(reference) if x not in ORIGINAL_PINS)}
    require(renamed[30]==Q and max(renamed.values())==H-1,"The simultaneous extension uses a different source-copy namespace")
    internal=sum(((model>>old)&1)<<new for old,new in renamed.items())
    return model|internal|((1-((model>>5)&1))<<H)


def complete(stages,reference,direct):
    inherited=archived_models(stages,reference)
    checked={x["projected_word"]:x["by_phase"] for x in direct}
    tables={}
    for phase in PHASES:
        answer={}
        for kind,stage in stages[phase].items():
            by_word={}
            for word in WORDS:
                opposite=word.translate(FLIP)
                if word in checked or opposite in checked:
                    source=word if word in checked else opposite
                    value=checked[source][phase]["tables"][kind]
                    available=value["allowed"]
                    model=int(value["direct_state_hex"],16) if available else None
                    if available and word!=source:
                        model^=(1<<(max(names(stage))+1))-1
                    reason="direct_query" if word==source else "complement_of_direct_query"
                elif word in inherited[phase]:
                    available=True
                    model=inherited[phase][word]
                    if kind.startswith("private_"):
                        model=lift(model,reference)
                        reason="literal_simultaneous_extension_of_archived_intact_state"
                    else:
                        reason="archived_intact_state_survives_subset"
                else:
                    raise ValueError("A remaining table cell lacks a proof allowed by the preregistration")
                if available:
                    require(all(admitted(model,k) for k in stage) and exact.as_word(model,AXES)==word,
                            "An inferred complete model does not realize its purported unpinned word")
                by_word[word]={"allowed":available,"basis":reason,"complete_state_hex":hex(model) if available else None}
            answer[kind]={"roster_sha256":exact.stamp(stage),"allowed":[w for w,e in by_word.items() if e["allowed"]],"word_cells":by_word}
        tables[phase]=answer
    return tables


def off_gates(stages):
    result={}
    for key in ("private_intact_off","private_lower13_off"):
        before=stages["before_24"][key]
        after=stages["after_24"][key]
        require(after==before+(OFFER,),"The off-path received a different actual offer")
        result[key]={"paying_pair":native_offer(before,OFFER,OFFER_PAIR,False),"before_24":whole_gate(before),"after_24":whole_gate(after)}
    return result


def issued_model(encoded,stage,axes,word):
    state=int(encoded,16)
    require(0<=state<(1<<(max(names(stage))+1)) and exact.as_word(state,axes)==word
            and all(admitted(state,k) for k in stage),"An issued complete assembly fails its exact projected laws")
    return state


def check_prior_exclusions(stage):
    data=artifact(PRIOR_TABLE_SEAL,{})(PREVIOUS_ARTIFACTS/"unpinned.json")
    verified={}
    for word,proof in data["forced_exclusions"].items():
        known=dict(zip(AXES,map(int,word),strict=True))
        for step in proof["steps"]:
            target,value=step["forced"]
            law=stage[step["index"]]
            require(tuple(step["knot"])==law and target in law and target not in known
                    and all(known.get(v)==1-value for v in law if v!=target),
                    "A predecessor exclusion proof uses an invalid forced bit")
            known[target]=value
        final_law=stage[proof["index"]]
        require(tuple(proof["conflict"])==final_law and all(v in known for v in final_law)
                and len({known[v] for v in final_law})==1,"A predecessor exclusion proof lacks a contradiction")
        verified[word]=len(proof["steps"])
    return verified


def reconcile(seal,packet,stages,reference):
    require(seal==ISSUE_SEAL,"Unexpected primary scientific revision")
    redacted={}
    result=artifact(seal,redacted)(FAMILY/"result.json")
    require(result["order"]==list(AXES) and result["shared"]==list(ORIGINAL_PINS)
            and result["paid"]==[list(k) for k in PAID] and result["full_table_settled_without_further_queries"],
            "The issued scope/order or paid roster differs from the reconstructed one")
    require(result["first_differing_word"]==packet["first_mismatch"]["word"]
            and result["ordered_words_queried"]==len(packet["direct_words"])
            and result["unqueried_directly"]==len(WORDS)-len(packet["direct_words"]),
            "The issued and independently reconstructed stop differs")
    direct_positives=0
    for given,saved in zip(result["queries_in_order"],packet["direct_read_by_word"],strict=True):
        word=given["word"]
        require(word==saved["projected_word"],"The issued direct rows do not follow the same word order")
        diff=[]
        for phase in PHASES:
            row=saved["by_phase"][phase]
            for label,outcome in row["tables"].items():
                state=given["models"][phase][ISSUED_TYPES[label]]
                require((state is not None)==outcome["allowed"],"An issued direct cell disagrees with the SAT replay")
                if state is not None:
                    issued_model(state,stages[phase][label],AXES,word)
                    direct_positives+=1
            diff.extend({"phase":phase,"actual":ISSUED_TYPES[r["actual"]],"private":ISSUED_TYPES[r["private"]]}
                        for r in row["matching_comparisons"] if not r["same"])
        require(given["differences"]==diff,"The issued direct row records different equivalences")

    complete_positives=0
    for phase in PHASES:
        for label,table in packet["whole_table_by_inheritance_extension_and_complement"][phase].items():
            name=ISSUED_TYPES[label]
            models=result["complete_state_certificates"][phase][name]
            require(sorted(models)==table["allowed"]==result["available_by_constructive_extension"][phase][name],
                    "The issued and independently inferred tables differ")
            for word,witness in models.items():
                issued_model(witness,stages[phase][label],AXES,word)
                complete_positives+=1
    for word,state in result["free_reference_shared_domain"].items():
        issued_model(state,reference,ORIGINAL_PINS,word)
    require(sorted(result["free_reference_shared_domain"])==packet["reference_adding_no_observation_constraint"]["exact_shared_input_words"],
            "The issued auxiliary reference leaves a different shared word domain")

    checked=packet["stage_provenance_and_inherited_gates"]["archived_private_both_contexts"]
    require(all(row["private_chronological_checks"]["all_written_prefixes"]["verified_written_additions"]
                ==result["gate_checks"]["inherited_on_prefixes_per_lower_context"] for row in checked.values()),
            "The certified private-on prefix counts disagree")
    for label,gate in packet["off_path_funding_and_gates"].items():
        record=result["gate_checks"]["off_path_winner"][ISSUED_TYPES[label]]
        require(json.loads(json.dumps(gate["paying_pair"]))==record["funding"] and gate["after_24"]==record["gate"],
                "The registered off-path sponsorship or whole-stage gate differs")
    prior_proof=check_prior_exclusions(stages["after_24"]["actual_intact"])
    require(prior_proof==result["actual_exclusion_forcing_lengths"]
            and set(prior_proof)==set(WORDS)-set(result["available_by_constructive_extension"]["after_24"]["actual"]),
            "The issued exclusion proofs cover a different absence")
    return {"science_seal":seal,"scientific_sha256":redacted,"direct_cells":len(packet["direct_words"])*len(PHASES)*len(TYPES),
            "issued_direct_positive_models_verified":direct_positives,"issued_complete_positive_models_verified":complete_positives,
            "issued_reference_models_verified":len(result["free_reference_shared_domain"]),
            "issued_exclusion_proof_lengths_verified":prior_proof,"same_order_stop_tables_and_gates":True}


def run(freeze,seal=None):
    require(freeze==FREEZE,"A different design cannot authorize the ordered probe")
    git_bytes(HERE.parent/"preregistration.md",freeze)
    raw,reference,reconstructed=reconstruction()
    stages={"before_24":raw,"after_24":{k:v+(OFFER,) for k,v in raw.items()}}
    observer=reference_is_observer(reference)
    require(observer["any_value_combination_extends_to_the_intact_reference"],"A separate reference supplies a restriction on a shared original word")
    directly,stop=direct_order(stages)
    inferred=complete(stages,reference,directly)
    gate=off_gates(stages)
    if stop:
        for certificate in stop["decisive_differences"]:
            state=int(certificate["full_satisfying_state_hex"],16)
            shared=exact.as_word(state,ORIGINAL_PINS)
            given=pins(ORIGINAL_PINS,shared)
            independent={str(sign):solve(tuple(clauses(reference)),given+pins((30,),str(sign)),prove=True) for sign in (0,1)}
            certificate.update(shared_pattern_in_counterexample=shared,possible_isolated_private_signs=[int(t) for t,v in independent.items() if "state_hex" in v],
                               isolated_source_state_or_exclusion=independent)
    packet={"frozen_design":freeze,"stage_provenance_and_inherited_gates":reconstructed,"axes":AXES,
            "reference_adding_no_observation_constraint":observer,"direct_words":[r["projected_word"] for r in directly],
            "direct_read_by_word":directly,"first_mismatch":stop,"whole_table_by_inheritance_extension_and_complement":inferred,"off_path_funding_and_gates":gate}
    if seal:
        packet["issued_reconciliation"]=reconcile(seal,packet,stages,reference)
    (HERE/"ordered_replay.json").write_text(json.dumps(packet,indent=2)+"\n")
    print(json.dumps({"direct":packet["direct_words"],"first_mismatch":stop,"phase_counts":{phase:{k:len(r["allowed"]) for k,r in rows.items()} for phase,rows in inferred.items()},
                      "off_path_gate":{k:[r["before_24"]["passes"],r["after_24"]["passes"]] for k,r in gate.items()}},indent=2))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze",required=True)
    cli.add_argument("--seal")
    options=cli.parse_args()
    run(options.freeze,options.seal)
