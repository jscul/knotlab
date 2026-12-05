"""Independent replay of one changed payer on the fixed group-2 history ending at 101."""
import argparse
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
import subprocess
from time import perf_counter

from source_reading import (ALL_WORDS, FULL, POSITIONS, Q, Q_EXCLUDED, R, R_EXCLUDED,
                            bits, check, checked_model, cnf, compact_hash, forbids,
                            mirror, originals, pins, table)
from pysat.solvers import Glucose4


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = "REQUEST-AND-FURTHER-USE-20261205-001"
FAMILY = Path("artifacts") / TICKET / (TICKET + "-E001_two_tests")
OLD = "PAIRED-SOURCE-GROWTH-20261205-001"
PARENT = Path("artifacts") / OLD / (OLD + "-E001_free")
PLAN = "3beabcf38bd9de531c3ace083cbf651c2e09d737"
ROWS = "1bf063ebf602413cba3251bb4f72175bc6d577b6"
PARENT_SEAL = "55734fa180593362cf7ee8ef0c31ce4f3a72f5ad"
COVER = Path("experiments/FRESH-SPONSOR-446-20261204-001/FRESH-SPONSOR-446-20261204-001-E001_fresh_sponsor/gate/coverage.py")
AXES = (0, 3, 32, 46)
SIGNS = ("0011", "1100")
TARGET = 101
REAL51 = (7, 19, 32)
SENTINEL = (6, 19, 32)
SPONSORS = ((4, 6, 40), (4, 40, 41))
ARMS = ("physical", "omit_51", "matched_true", "matched_null")
CUT = ("omit_51", "matched_null")
PRIVATE = ("matched_true", "matched_null")


def git_data(seal, path):
    return subprocess.check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)


def get(seal, path, refs):
    b = git_data(seal, path)
    refs[str(path)] = {"revision": seal, "sha256": sha256(b).hexdigest()}
    return json.loads(gzip.decompress(b) if str(path).endswith(".gz") else b)


def sealed():
    refs = {}
    plan = Path("research") / TICKET / "one_change/plan.md"
    paper = git_data(PLAN, plan)
    refs[str(plan)] = {"revision": PLAN, "sha256": sha256(paper).hexdigest()}
    check(b"(6,19)" in paper and b"75" in paper and b"101" in paper, "different sensitivity plan")
    donor = get(PARENT_SEAL, PARENT / "donors/group-1.json", refs)
    origin = get(PARENT_SEAL, PARENT / "later/group-1.json", refs)
    physical = get(ROWS, FAMILY / "physical/group-2.json", refs)
    issued = get(ROWS, FAMILY / "readings/group-2.json.gz", refs)
    base = tuple(map(tuple, donor["base"]))
    parent = tuple(map(tuple, origin["births"][:51]))
    events = physical["accepted_events"][:TARGET-51]
    laws = tuple(tuple(e["knot"]) for e in events)
    decision = issued["fresh_pair"]["selection"]
    case, = [v for v in issued["losses"] if v["birth"] == TARGET and tuple(v["axes"]) == AXES]
    check(physical["seed"] == issued["registered_seed"] == 202612052376002 and
          compact_hash(base+parent) == origin["accepted_events"][50]["stage_sha256"] == physical["whole_source_stage"],
          "different frozen branch")
    check(tuple(decision["pair"]) == (4,6) and tuple(map(tuple,decision["shared_laws"])) == SPONSORS and
          decision["final_writes"] == {"true":[list(REAL51),[7,19]],"null":[[32,40,41],[40,41]]}, "different paid fork")
    check(tuple(case["words"]) == SIGNS and case["slot"] == 3 and case["raw_local"] and not case["primary"], "different nominated endpoint")
    check(tuple(map(tuple, physical["births"][:50])) == laws and laws[-1] == (9,34,46) and
          tuple(events[-1]["held_pair"]) == (9,34) and len(laws) == 50, "different physical endpoint")
    for age, event in enumerate(events,52):
        before = base+parent+laws[:age-52]
        law = laws[age-52]
        drawn = tuple(event["held_pair"])
        check(event["absolute_birth"] == age and event["local_birth"] == age-51 and
              donors(before, drawn) == event["payer_roster_indices"] and
              tuple(sorted((*drawn, event["third"]))) == law and compact_hash(before+(law,)) == event["stage_sha256"],
              "physical event sequence or donor mismatch")
    e = events[75-52]
    check(base[23] == (6,17,19), "the named lower donor differs")
    check(parent[-1]==REAL51 and tuple(e["held_pair"])==(19,32) and e["third"]==6 and tuple(e["knot"])==SENTINEL,
          "wrong exception")
    return refs, base, parent, laws, events, case


def donors(stage, pair):
    return [i for i, k in enumerate(stage) if all(n in k for n in pair)]


def mapped(names, arm):
    return tuple(n + (2 if arm in PRIVATE and n >= 40 else 0) for n in names)


def lift(s):
    low = (1 << 40) - 1
    return (s & low) | ((s & ~low) << 2) | ((1 - (s >> 4 & 1)) << 40) | ((1 - (s >> 32 & 1)) << 41)


def obeys(s, stage):
    return all(0 < sum(s >> n & 1 for n in k) < 3 for k in stage)


class WholeGate:
    def __init__(self):
        path = ROOT / COVER
        check(path.read_bytes() == git_data(ROWS,COVER), "historical coverage verifier has changed")
        spec = spec_from_file_location("_single_paid_gate",path)
        self.module = module_from_spec(spec)
        spec.loader.exec_module(self.module)
        self.bank = {}

    def verify(self, stage):
        lawset = tuple(sorted(stage))
        key = compact_hash(lawset)
        if key not in self.bank:
            positive = self.module.positive(lawset)
            if positive["passes"]:
                verification = self.module.verify_positive(lawset, positive)
                self.bank[key] = {"passes": True, "cover": positive, "verification": verification}
            else:
                proof = self.module.negative(lawset,positive["missing_triple"],positive["missing_word"])
                verification = self.module.verify_negative(lawset,proof)
                check(proof["required"] and not table(lawset, positive["missing_triple"], (positive["missing_word"],)),
                      "unverified required missing word")
                self.bank[key] = {"passes":False,"missing_triple":positive["missing_triple"],"missing_word":positive["missing_word"],
                                  "negative":proof,"verification":verification}
        outcome = self.bank[key]
        return {"passes":outcome["passes"],"ordered_sha256":compact_hash(stage),"proof_key":key,
                **{k:outcome[k] for k in ("missing_triple","missing_word") if k in outcome}}


def append(stage, law, payer, gate):
    width = max(map(max,stage))+1
    check(law == tuple(sorted(law)) and len(set(law)) == 3 and law not in stage and max(law) <= width, "unwritable knot")
    check(payer == tuple(sorted(payer)) and set(payer) < set(law), "incorrect payer")
    aliases = {",".join(map(str,pair)): [(i,stage[i]) for i in donors(stage,pair)]
               for pair in combinations(law,2) if max(pair)<width and donors(stage,pair)}
    row={"law":law,"pair":payer,"before_sha256":compact_hash(stage),"donors":donors(stage,payer),"aliases":aliases}
    if not row["donors"]:
        return {**row, "passes":False,"reason":"payer_absent"}, None
    result = gate.verify(stage+(law,))
    return {**row,**result,"reason":"accepted" if result["passes"] else "whole_stage_failed"}, (
        stage+(law,) if result["passes"] else None)


def origin_stages(base, parent, book):
    source = base+parent[:-1]
    check(parent[-1] == REAL51 and max(map(max,source)) == 39, "wrong initial fresh labels")
    trace={"stage50":book.verify(source)}
    check(trace["stage50"]["passes"],"registered origin is not lawful")
    true, full = append(source,REAL51,(7,19),book)
    trace["physical51"] = true
    prefix = source
    trace["shared_sponsors"] = []
    for law,pair in zip(SPONSORS,((4,6),(4,40)),strict=True):
        row,prefix=append(prefix,law,pair,book)
        check(row["passes"],"frozen sponsors fail at origin")
        trace["shared_sponsors"].append(row)
    paid_true,t=append(prefix,REAL51,(7,19),book)
    paid_null,z=append(prefix,(32,40,41),(40,41),book)
    check(all(row["passes"] for row in (true,paid_true,paid_null)), "the already sealed actual or private fork failed")
    trace.update(matched_true=paid_true,matched_null=paid_null)
    return {"physical":full,"omit_51":source,"matched_true":t,"matched_null":z}, trace


def chronology(base,parent,laws,events,gate):
    stages,source=origin_stages(base,parent,gate)
    steps=[]
    first={}
    at100={}
    for i,(law,event) in enumerate(zip(laws,events,strict=True),52):
        drawn=tuple(event["held_pair"])
        payer=(6,19) if i==75 else drawn
        third,=set(law)-set(payer)
        per_arm={}
        for label in ARMS:
            stage=stages[label]
            if stage is None:
                per_arm[label]={"status":"previously_stopped","first_failure":first[label]["birth"]}
                continue
            if i==TARGET:
                at100[label]=stage
            if i==75:
                real_drawn=mapped(drawn,label)
                if label in CUT:
                    check(not donors(stage,real_drawn), "published formerly failed payer unexpectedly available")
                else:
                    check(donors(stage,real_drawn), "published actual payer unexpectedly missing")
            row,stages[label]=append(stage,mapped(law,label),mapped(payer,label),gate)
            if i==75:
                check(row["donors"] == [23], "alternate is not paid solely by starting knot 23")
                if label in CUT:
                    check(set(row["aliases"])=={"6,19"},"alternative was not unique in the no-51 roster")
            per_arm[label]=row
            if not row["passes"]:
                first[label]={"birth":i,"physical_law":law,"physical_payer":payer,**row}
        steps.append({"birth":i,"raw_draw":event["raw_draw"],"physical_law":law,"drawn_pair":drawn,
                      "drawn_third":event["third"],"compared_pair":payer,"compared_third":third,"arms":per_arm})
    check([r["birth"] for r in steps if r["drawn_pair"]!=r["compared_pair"]]==[75], "number of payment changes")
    return stages,source,steps,first,at100


def all_signed(stage,arms_axes,source_axes,source_words):
    rows={}
    both=forbids(source_axes,source_words)
    for w in SIGNS:
        models=table(stage,source_axes,ALL_WORDS,[tuple([n]) for n in pins(arms_axes,w)])
        restored=table(stage,arms_axes,(w,),both)
        check(bool(restored) == bool(set(models)-set(source_words)), "source-only reimposition disagreement")
        rows[w]={"raw_models_by_source_word":models,"survives_reimposition":restored.get(w)}
    return rows


def input_siblings(before,after,axes):
    result={}
    sets=[]
    for w in SIGNS:
        target_sibling=w[:3]+mirror(w[3])
        cohort=originals(before,axes,w)
        rows=[]
        with Glucose4(bootstrap_with=cnf(after)) as solver:
            for u,old in sorted(cohort.items()):
                fixed=pins(POSITIONS,bits(u,POSITIONS))
                s=checked_model(solver,fixed+pins(axes,target_sibling),after)
                same_original=s if s is not None else checked_model(solver,fixed,after)
                rows.append({"u":hex(u),"before":hex(old),"sibling":None if s is None else hex(s),
                             "survives_original":same_original is not None,"retained_32":(old>>32)&1})
                if s is not None:
                    check((s&FULL)==u and bits(s,axes[:3]) == bits(old,axes[:3]), "retained values changed")
        result[w]={"sibling":target_sibling,"count":len(rows),"survived_identical_original_and_retained_32":sum(r["sibling"] is not None for r in rows),
                   "rows":rows}
        sets.append(set(cohort))
    check({FULL^u for u in sets[0]}==sets[1],"original support complement failed")
    return result


def endpoint(base,parent,laws,stages,at100,issued):
    origin=base+parent+laws
    raw_51off=base+parent[:-1]+laws
    raw={"physical":origin,"omit_51":raw_51off}
    result={}
    for label,stage in stages.items():
        if stage is None:
            result[label]={"reached":False}
            continue
        axes=mapped(AXES,label)
        before,after=table(at100[label],axes,ALL_WORDS),table(stage,axes,ALL_WORDS)
        signed=all_signed(stage,axes,mapped(R,label),R_EXCLUDED)
        real=raw["omit_51"] if label in CUT else raw["physical"]
        restoring={}
        for w in SIGNS:
            inputs=originals(stage,axes,w)
            actual=originals(real,AXES,w)
            check(inputs.keys() == actual.keys(),"paid projection changed restored original identities")
            for u,s in actual.items():
                full=lift(s) if label in PRIVATE else s
                check(obeys(full,stage) and bits(full,axes)==w and (full&FULL)==u, "registered state lift failed")
            restoring[w]={"count":len(inputs),"rows":[{"original":hex(u),"raw":hex(s),
                           "canonical_compared_lift":hex(lift(s) if label in PRIVATE else s),"queried_compared":hex(inputs[u])}
                           for u,s in sorted(actual.items())]}
        row={"reached":True,"stage_sha256":compact_hash(stage),"target_before":sorted(before),"target_after":sorted(after),
             "signed_R_only":signed,"post_inputs_and_full_lifts":restoring}
        if label not in CUT:
            check(set(before)==set(ALL_WORDS) and set(ALL_WORDS)-set(after)==set(SIGNS),"distinct physical 16-to-14 shape")
            row["cohorts"]=input_siblings(at100[label],stage,axes)
        result[label]=row
    if all(stages.values()):
        for private,plain in (("matched_true","physical"),("matched_null","omit_51")):
            for key in ("target_before","target_after"):
                check(result[private][key] == result[plain][key],"full target tables differ")
            for w in SIGNS:
                a,b=result[private]["signed_R_only"][w],result[plain]["signed_R_only"][w]
                check(a["raw_models_by_source_word"].keys()==b["raw_models_by_source_word"].keys() and
                      bool(a["survives_reimposition"])==bool(b["survives_reimposition"]),"private fork changes mediation")
    raw_cuts={}
    for name,idx in (("M",{len(base)+21}),("K",{len(base)+29}),("MK",{len(base)+21,len(base)+29}),
                     ("D",{5}),("J",{len(base)+15})):
        retained=tuple(law for i,law in enumerate(origin) if i not in idx)
        raw_cuts[name]={"absolute_omitted_roster_indices":sorted(idx),"stage_sha256":compact_hash(retained),
                        "R_only":all_signed(retained,AXES,R,R_EXCLUDED),"Q_only":all_signed(retained,AXES,Q,Q_EXCLUDED)}
        old=issued["cuts"][name]
        for field,key in (("R_only","only_R"),("Q_only","only_Q")):
            for w,record in raw_cuts[name][field].items():
                check(bool(record["raw_models_by_source_word"])==old["restores"] and
                      bool(old[key]) == (bool(record["raw_models_by_source_word"]) and record["survives_reimposition"] is None),
                      "original ancestral test changed")
    paid_complete=all(stage is not None for stage in stages.values())
    success=paid_complete and all(all(result[x]["signed_R_only"][w]["raw_models_by_source_word"] and
                                     result[x]["signed_R_only"][w]["survives_reimposition"] is None for w in SIGNS) for x in CUT)
    if paid_complete:
        for lbl in ("physical","matched_true"):
            success=bool(success and all(t["count"]>0 and t["count"]==t["survived_identical_original_and_retained_32"]
                                         for t in result[lbl]["cohorts"].values()))
    singles_absent = all(not raw_cuts[cut]["R_only"][w]["raw_models_by_source_word"]
                         for cut in ("M", "K") for w in SIGNS)
    exclusive = all(raw_cuts[cut][source][w]["raw_models_by_source_word"]
                    and raw_cuts[cut][source][w]["survives_reimposition"] is None
                    for cut in ("MK", "D", "J") for source in ("R_only", "Q_only") for w in SIGNS)
    ancestry = singles_absent and exclusive
    check(ancestry == issued["ancestry_raw"], "frozen ancestry verdict differs")
    return {"axes":AXES,"signs":SIGNS,"source_R":R,"old_Q":Q,"birth":TARGET,"arms":result,
            "local_paid_under_one_changed_pair":bool(success),"unchanged_static_ancestral_cuts":raw_cuts,
            "ancestry_passes":ancestry}


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pilot",action="store_true",help="recheck only the known physical 50/51 and frozen private stage-51 forks")
    cli.add_argument("--write",action="store_true",help="write the one changed-payer receipt if absent, otherwise compare")
    args=cli.parse_args()
    refs,base,parent,laws,events,case=sealed()
    start=perf_counter()
    book=WholeGate()
    if args.pilot:
        origin_stages(base,parent,book)
        print(f"Previously sealed origin: {len(book.bank)} whole stages in {perf_counter()-start:.3f}s.")
        return
    stages,source,steps,failures,at100=chronology(base,parent,laws,events,book)
    print("First failures",json.dumps({x:y["birth"] for x,y in failures.items()}),"reached", [x for x in ARMS if stages[x]],flush=True)
    outcome=endpoint(base,parent,laws,stages,at100,case)
    report={"classification":"Retrospective fixed one-change comparison; the eight prospective group outcomes are fixed.",
            "dependencies":refs,"registered_group":2,"branch_seed":202612052376002,"tested_clock":[52,101],
            "age75":{"physical_knot":SENTINEL,"actual_pair":[19,32],"actual_third":6,"replay_pair":[6,19],"replay_third":32,
                     "base_index":23,"base_knot":base[23],"touched_clock":steps[75-52]},
            "frozen_source_51":source,"all_steps":steps,"first_failures":failures,"endpoint":outcome,
            "gate_proofs":book.bank,"all_distinct_whole_stage_tests":len(book.bank)}
    path=HERE/"one_change.json.gz"
    data=gzip.compress((json.dumps(report,separators=(",",":"))+"\n").encode(),mtime=0)
    if args.write:
        if path.exists():
            check(gzip.decompress(path.read_bytes())==gzip.decompress(data),"non-reproducible sensitivity receipt")
        else:
            path.write_bytes(data)
    print("Local paid",outcome["local_paid_under_one_changed_pair"],"ancestry",outcome["ancestry_passes"],
          "distinct stage proofs",len(book.bank),"receipt SHA",sha256(data).hexdigest(),
          f"elapsed {perf_counter()-start:.3f}s",flush=True)


if __name__=="__main__":
    main()
