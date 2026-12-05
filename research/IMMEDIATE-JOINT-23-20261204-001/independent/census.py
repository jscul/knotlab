"""Verify the known prefix of immediate offers using literal models and RUP."""

import argparse
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys
from time import monotonic

from pysat.solvers import Glucose4


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
FAMILY=ROOT/"artifacts/IMMEDIATE-JOINT-23-20261204-001/IMMEDIATE-JOINT-23-20261204-001-E001_one_birth"
PREVIOUS=ROOT/"research/REUSE-JOINT-23-20261204-001/independent"
sys.path.insert(0,str(PREVIOUS))
from archived_source import (ANCHORS,LOWER_INDEX,ORIGINAL_PINS,PAIR,SOURCE_BIRTH,SOURCE_HOLDER,
                             admitted,clauses,exact,git_bytes,names,original_source,pins,require)
from screen import FLIP,classify_loss,pair_reachability
sys.path.pop(0)
sys.path.insert(0,str(ROOT/"research/THREE-AT-446-20261204-001/independent"))
from static_three import unit_conflict
sys.path.pop(0)


DESIGN="a6aa6e533b0baba344e7bd342a3601f6984b77c2"
WIN_RANK=1206
HOLDERS=(27,28,29)
WIDTH=31
ALL_TRIPLES=tuple(combinations(range(WIDTH),3))
WORDS={n:tuple("".join(w) for w in product("01",repeat=n)) for n in (1,2,3)}


def artifact(revision,manifest):
    def deliver(file,digest=None):
        content=git_bytes(file,revision,digest) if revision else file.read_bytes()
        observed=sha256(content).hexdigest()
        require(digest is None or digest==observed,"A issued file differs from its scientific digest")
        manifest[str(file.relative_to(ROOT))]=observed
        return json.loads(gzip.decompress(content) if file.suffix==".gz" else content)
    return deliver


def offer_menu(base,births):
    roster=base+births
    known=names(roster)
    require(known==tuple(range(WIDTH)) and len(roster)==55,"The baseline menu is drawn from a different old stage")
    funders=defaultdict(list)
    for i,k in enumerate(roster):
        owner={"origin":"start" if i<len(base) else "birth","index":i if i<len(base) else i-len(base)+1,"knot":list(k)}
        for pair in combinations(k,2):
            funders[pair].append(owner)
    written=set(roster)
    offered=defaultdict(list)
    for pair,donors in sorted(funders.items()):
        for third in known:
            if third in pair:
                continue
            k=tuple(sorted((*pair,third)))
            if k not in written:
                offered[k].append({"held_pair":list(pair),"third":third,"donors":donors})
    distinct=[{"rank":i,"knot":list(k),"aliases":offered[k]} for i,k in enumerate(sorted(offered),1)]
    fresh=[{"knot":[*pair,WIDTH],"aliases":[{"held_pair":list(pair),"third":WIDTH,"donors":funders[pair]}]} for pair in sorted(funders)]
    require(len(distinct)==2472 and len(fresh)==112 and sum(len(r["aliases"]) for r in distinct)==3083,"The full syntax count depends on duplicated or forbidden proposals")
    return distinct,fresh


def model_cover(stage,certificate):
    raw=certificate["models"]
    states=tuple(int(s,16) for s in raw)
    require(certificate["model_count"]==len(raw) and certificate["models_sha256"]==exact.stamp(raw)
            and tuple(sorted(set(states)))==states and states and min(states)>=0 and max(states)<(1<<(WIDTH-1))
            and certificate["names"]==list(range(WIDTH)) and certificate["passes"],"A positive gate lacks the exact complete model bank")
    masks=tuple(sum(1<<v for v in k) for k in stage)
    require(all(all(m&s not in (0,m) for m in masks) for s in states),"A positive whole-stage witness violates a laid knot")
    column=[0]*WIDTH
    for i,s in enumerate(states):
        for x in range(WIDTH):
            if s>>x&1:
                column[x]|=1<<i
    universe=(1<<len(states))-1
    written=set(stage)
    for a,b,c in ALL_TRIPLES:
        y,z=column[a]^column[b],column[a]^column[c]
        not_y,not_z=universe^y,universe^z
        require(y&z and y&not_z and not_y&z and ((a,b,c) in written or not_y&not_z),
                "The literal model bank omits a required unpinned ternary word")
    return len(states)


def check_gate(stage,k,gate):
    trial=stage+(k,)
    proof=gate["certificate"]
    require(gate["base_sha256"]==exact.stamp(stage) and tuple(gate["knot"])==k and proof["stage_sha256"]==exact.stamp(trial),
            "A gate certificate belongs to a different law or initial stage")
    if gate["passes"]:
        return "all_required_words_covered_by_concrete_states",model_cover(trial,proof)
    axis=tuple(gate["missing_triple"])
    word=gate["missing_word"]
    given=pins(axis,word)
    is_written=axis in trial
    require(set(axis)<=set(range(WIDTH)) and tuple(sorted(set(axis)))==axis and len(axis)==3
            and (not is_written or word not in ("000","111")) and proof["written"]==is_written and proof["required"]
            and proof["unit_literals"]==list(given) and proof["names"]==list(axis) and proof["word"]==word,
            "The excluded word is optional, outside the domain or already absent by a written constraint")
    prior=gate["preceding_sat"]
    state=int(prior["state"],16)
    require(prior["names"]==list(range(WIDTH)) and prior["free_names"]==[] and 0<=state<(1<<WIDTH)
            and all(admitted(state,t) for t in stage) and not admitted(state,k) and exact.as_word(state,axis)==word,
            "The gate refusal does not exhibit the same old word before the proposed knot")
    formula=list(clauses(trial))+[(p,) for p in given]
    saved=proof["proof"]
    units=saved["additions"]
    encoding=json.dumps(units,separators=(",",":")).encode()
    require(proof["formula_sha256"]==exact.stamp(formula) and proof["status"]=="proved" and proof["gate_failure"]
            and units[-1]==[] and all(units[:-1]) and len(units)==saved["additions_count"] and len(encoding)==saved["additions_bytes"]
            and exact.stamp(units)==saved["additions_sha256"],"The claimed UNSAT trace does not end in a proof of this gate query")
    for terms in units:
        require(all(type(x) is int and 1<=abs(x)<=WIDTH for x in terms) and unit_conflict(formula,(-x for x in terms)),
                "An addition in a saved gate proof fails independent reverse-unit propagation")
        formula.append(tuple(terms))
    return "negative_independently_checked_RUP",len(units)


def axes_menu():
    binary=[]
    for x,y in combinations(range(WIDTH),2):
        if x in HOLDERS:
            binary.append((x,y))
        elif y in HOLDERS:
            binary.append((y,x))
    axes=tuple((h,) for h in HOLDERS)+tuple(sorted(binary))
    require(len(axes)==90,"The complete all-binary scope is not precisely 87 plus three")
    return axes


def table(stage,axes):
    result=[]
    with Glucose4(bootstrap_with=list(clauses(stage))) as sat:
        for a,t in ANCHORS:
            held=pins(ORIGINAL_PINS,exact.as_word(a,ORIGINAL_PINS))
            require(sat.solve(assumptions=held),"A gate-legal stage loses the registered mixed input bin")
            result.append([tuple(w for w in WORDS[len(axis)] if sat.solve(assumptions=held+pins(axis,w))) for axis in axes])
    require(result[1]==[tuple(sorted(w.translate(FLIP) for w in tab)) for tab in result[0]],"The two signed projections do not complement")
    return result


def hex_masks(data):
    return ["".join(format(sum(1<<int(w,2) for w in tab),"x") for tab in phase) for phase in data]


def open_coordinates(words,arity):
    return all({w[i] for w in words}=={"0","1"} for i in range(arity))


def verify_loss(issued,base,births,rank,k,axis,prior,now,word):
    target=axis[0]
    by_bin=[word,word.translate(FLIP)]
    belongs=bool(set(axis)&set(k))
    arity=len(axis)
    name="unary" if arity==1 else "binary"
    require(issued["arm_rank"]==rank and issued["knot"]==list(k) and issued["lost_by_bin"]==by_bin
            and issued["before"]==[list(x) for x in prior] and issued["after"]==[list(x) for x in now]
            and issued["tier"]==name and issued["target"]==target and issued["partner"]==(axis[1] if arity==2 else None)
            and issued["incident_to_nominee"]==belongs and issued["in_b353_reading_scope"]==(arity==1 or belongs),
            "A sealed loss reads a different axis, signed table, or nominee than the independent projection")
    result=classify_loss(base,births+(k,),24,axis,word)
    for tag,independent in (("birth23","omit_23"),("lower13","omit_lower_13")):
        rest=base+births[:-1]+(k,) if tag=="birth23" else base[:LOWER_INDEX]+base[LOWER_INDEX+1:]+births+(k,)
        omitted=births[-1] if tag=="birth23" else base[LOWER_INDEX]
        for i,(side,raw,(a,t)) in enumerate(zip(result["bins"],issued["cuts"][tag],ANCHORS,strict=True)):
            case=side[independent]
            accepted=case["restored"]
            old_equal=case["equal_source_pair_restores"]
            bypass=accepted and not case["all_restorations_require_equal_source_pair"]
            require(raw["restores"]==accepted and raw["old_joint_restores"]==old_equal
                    and raw["still_possible_when_old_joint_reimposed"]==(bypass if accepted else None),"A reported raw cut or J-reimposition verdict differs")
            for key,exists,pair_test in (("restored_state_hex",accepted,None),("old_joint_state_hex",old_equal,True),("alternative_state_hex",bypass,False)):
                require(bool(raw[key])==exists,"An issued current-state certificate is missing or inapplicable")
                if not exists:
                    continue
                s=int(raw[key],16)
                require(s.bit_length()<=WIDTH and all(admitted(s,j) for j in rest) and not admitted(s,omitted)
                        and exact.as_word(s,axis)==by_bin[i] and exact.as_word(s,ORIGINAL_PINS)==exact.as_word(a,ORIGINAL_PINS)
                        and (pair_test is None or (exact.as_word(s,PAIR)==str(t)*2)==pair_test),"A saved restoration state does not satisfy its retained actual rules or signed sector")
            if accepted:
                s=int(raw["reference_state_hex"],16)
                require(all(admitted(s,j) for j in base+births[:21]) and (s>>SOURCE_HOLDER)&1==t
                        and exact.as_word(s,ORIGINAL_PINS)==exact.as_word(a,ORIGINAL_PINS),"A full source certificate changes its intact signed pins")
    bins=result["bins"][0]
    keys=("omit_23","omit_lower_13")
    restored=sum(bins[k]["restored"] for k in keys)
    through=sum(bins[k]["equal_source_pair_restores"] for k in keys)
    forced=sum(bins[k]["all_restorations_require_equal_source_pair"] for k in keys)
    verdict="strict_two_cut_release" if forced==2 else "two_cut_release_outside_old_joint" if restored==2 else "one_cut_release" if restored else "no_cut_release"
    require((issued["restoring_cuts"],issued["old_joint_restoring_cuts"],issued["old_joint_only_cuts"],issued["outcome"])==(restored,through,forced,verdict),
            "The registered both-cut/no-bypass classification changes")
    return verdict,result


def run(revision):
    start=monotonic()
    git_bytes(HERE.parent/"preregistration.md",DESIGN)
    base,births,_,_,held=original_source()
    stage=base+births
    manifest={}
    read=artifact(revision,manifest)
    saved=read(FAMILY/"result.json")
    book=read(FAMILY/"offers/roster.json.gz")
    old,fresh=offer_menu(base,births)
    issued(saved["receipts"]["physical_gate"]["syntax"],read)
    require(book["old_offers"]==old and book["fresh_offers"]==fresh and book["stage_sha256"]==exact.stamp(stage),"The exact lexicographic menu or a written donor alias differs")
    gate_rows=issued(saved["receipts"]["physical_gate"]["gates"],read)["rows"]
    signed=issued(saved["receipts"]["baseline_and_readings"],read)
    signed_arms={r["rank"]:r for r in signed["arms"]}
    scores=iter(issued(saved["receipts"]["signed_losses"],read))
    axes=axes_menu()
    reference_table=table(stage,axes)
    require(len(gate_rows)==WIN_RANK and saved["winner"]["rank"]==WIN_RANK and signed["common"]["axes"]==[list(a) for a in axes]
            and signed["common"]["pre_masks"]==hex_masks(reference_table),"The actual stop or common baseline invokes a different test")
    gates=Counter()
    tallies=Counter()
    loss_outcomes=Counter()
    positives=[]
    for expected,cert in zip(old[:WIN_RANK],gate_rows,strict=True):
        rank=expected["rank"]
        k=tuple(expected["knot"])
        require(cert["rank"]==rank and cert["knot"]==list(k),"A tested nominee was re-ranked, skipped, or duplicated")
        method,n=check_gate(stage,k,cert["gate"])
        gates[method]+=1
        gates[method+"_raw_certificates"]+=n
        tallies["tested_funded_triples"]+=1
        tallies["tested_funding_aliases"]+=len(expected["aliases"])
        if not cert["gate"]["passes"]:
            require(rank not in signed_arms,"An unfaithful nominee was scored as a loss")
            tallies["gate_refusals"]+=1
            continue
        tallies["gate_legal_triples"]+=1
        tallies["gate_legal_funding_aliases"]+=len(expected["aliases"])
        tallies["unary_readings"]+=3
        tallies["binary_readings"]+=87
        later=table(stage+(k,),axes)
        arm=signed_arms.pop(rank)
        cuts=pair_reachability(base,births+(k,),24)
        require(arm["knot"]==list(k) and arm["post_masks"]==hex_masks(later) and arm["intact_bins_live"]==[True,True]
                and arm["old_pair_reachable_by_cut"]=={key:cuts[key] for key in ("birth23","lower13")},"An issued legal arm changes a signed read or the old equal-pair reachability")
        tallies["legal_arms_with_empty_bin"]+=0
        rows=wins=0
        for j,axis in enumerate(axes):
            prior=[side[j] for side in reference_table]
            now=[side[j] for side in later]
            require(set(now[0])<=set(prior[0]),"Adding a held candidate creates an old reading")
            if not open_coordinates(prior[0],len(axis)) or (len(axis)==1 and len(now[0])!=1) or (len(axis)==2 and not open_coordinates(now[0],2)):
                continue
            for word in sorted(set(prior[0])-set(now[0])):
                report=next(scores,None)
                require(report is not None,"An independent chronological loss is absent from the issued ledger")
                verdict,witness=verify_loss(report,base,births,rank,k,axis,prior,now,word)
                loss_outcomes[verdict]+=1
                rows+=1
                tallies["signed_losses"]+=1
                tallies["losses_"+report["tier"]]+=1
                tallies["losses_in_previous_incidence_screen"]+=int(report["in_b353_reading_scope"])
                for key in ("birth23","lower13"):
                    tallies["losses_restored_on_both_signs_"+key]+=int(all(r["restores"] for r in report["cuts"][key]))
                if verdict=="strict_two_cut_release":
                    wins+=1
                    positives.append({"rank":rank,"offer":k,"reading":axis,"lost":[word,word.translate(FLIP)],"independent_raw_cut_words":witness})
        require(rows==arm["signed_losses"] and wins==arm["strict_nominations"],"A legal arm changes its loss or strict nomination count")
        tallies["legal_arms_with_signed_loss"]+=bool(rows)
        tallies["strict_losses_in_scored_arms"]+=wins
    require(not signed_arms and next(scores,None) is None and dict(tallies)==saved["counts"] and dict(loss_outcomes)==saved["loss_outcomes"]
            and saved["untested_triples"]==len(old)-WIN_RANK and len(positives)==1 and positives[0]["rank"]==WIN_RANK,
            "The exact stopping prefix, checked rows or earlier disqualifications differ")
    summary={"scientific_seal":revision,"design":DESIGN,"checked_input_sha256":manifest,"source":held,"tested_through_rank":WIN_RANK,
             "syntax_funded_triples":len(old),"syntax_funding_aliases":sum(len(r["aliases"]) for r in old),"syntax_fresh_offers":len(fresh),
             "higher_offer_gates_and_readings_unopened":len(old)-WIN_RANK,"exact_gate_verification":dict(gates),"aggregate":dict(tallies),
             "loss_outcomes":dict(loss_outcomes),"sole_raw_positive":positives[0],"seconds":monotonic()-start}
    (HERE/"census_replay.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps({k:summary[k] for k in ("tested_through_rank","exact_gate_verification","aggregate","loss_outcomes","seconds")},indent=2))


def issued(ref,reader):
    return reader(ROOT/ref["file"],ref["sha256"])


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--seal")
    run(cli.parse_args().seal)
