"""Test the seven previously unopened R49 suffixes with exact historical funding."""

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
L = "GROWN-RECURSION-20261205-001L"
FAMILY_L = Path(L) / (L + "-E001_free_marks")
L_CODE = "06fd44fcebddeb346b0b4dc2d0abc2a9745853f7"
L_DESIGN = "7621bf97500e2ad82c60dfb820e5e24ddde73dde"
L_STOP = "be77c53e887ec501e3e1d933c138d3fc07120c51"
RESEARCH = Path("research") / TICKET
OUTPUT = ROOT / "artifacts" / TICKET / HERE.name
ROLES = ("physical","intact","omit_M","omit_D","omit_J","bare_R","fresh_true","fresh_null")
GROUP = 5
REPLICATES = tuple(range(1,8))


def require(condition, explanation):
    if not condition:
        raise ValueError(explanation)


def git_file(seal, path):
    return subprocess.check_output(["git","show",f"{seal}:{path.as_posix()}"],cwd=ROOT)


def bound_file(seal, path):
    raw = git_file(seal,path)
    require((ROOT/path).read_bytes() == raw,f"A sealed input changed: {path}")
    return {"seal":seal,"path":str(path),"sha256":sha256(raw).hexdigest()}


def ancestor(older, later):
    subprocess.run(["git","merge-base","--is-ancestor",older,later],cwd=ROOT,check=True)


for name in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[name] = "1"
L_FILES = [bound_file(L_CODE,Path("experiments")/FAMILY_L/name) for name in ("runner.py","marks.py")]
sys.path.insert(0,str(ROOT / "experiments" / FAMILY_L))
import runner as old
from runner import marks


def source_evidence():
    """Rebuild the original and private rosters, then prove exact funding on each retained write."""
    current = marks.archived(GROUP)
    frozen, ref = marks.sealed_json(L_STOP,Path("artifacts")/FAMILY_L/"sources/group-5.json.gz")
    origin = current["origin"]
    proof = marks.strict_through_mark(origin)
    require(marks.normalized(origin) == frozen["origin"] and marks.normalized(proof) == frozen["strict_history_at_R"]
            and set(origin["paid"]) == set(ROLES) == set(origin["cuts"])
            and current["birth"] == 49 and origin["configuration"]["M"] == 23
            and proof["all_exact"] and not current["historical_reference_alternates"],
            "R49 or its fixed eight exact-payer comparison histories differ from their terminal source")
    return current, {"sealed_L_source":ref,"real_and_paid_rosters_sha256":marks.digest(origin),
                     "source_stage_sha256":current["reference"]["stage_sha256"],
                     "birth":current["birth"],"R":origin["configuration"]["R"],"R_words":origin["configuration"]["R_words"],
                     "historical_alternates":current["historical_reference_alternates"],
                     "strict_through_R":proof,"source_references":current["reference"]}


def original_sample():
    seed_file = Path("research")/L/"seeds.json"
    plan, seed_ref = marks.sealed_json(L_DESIGN,seed_file)
    old_progress, stop_ref = marks.sealed_json(L_STOP,Path("artifacts")/FAMILY_L/"progress.json")
    registered = [row for row in plan["streams"] if row["source_group"] == GROUP and row["replicate"] in REPLICATES]
    unused = {(row["source_group"],row["replicate"]) for row in old_progress["unopened"]}
    used = [(row["source_group"],row["replicate"]) for row in old_progress["reached"]]
    require(used == [(4,0),(5,0),(4,1)] and old_progress["count_opened"] == 3
            and [row["replicate"] for row in registered] == list(REPLICATES)
            and len({row["seed"] for row in registered}) == len(REPLICATES)
            and all((GROUP,rep) in unused for rep in REPLICATES),
            "The ordered N cohort contains a spent, duplicate, or out-of-frame L suffix")
    return registered, {"original_seed_register":seed_ref,"original_stop":stop_ref,"opened_in_L":used}


def authority(design, code):
    require(design and code and design != code,"N needs its design and separate executable freeze")
    ancestor(L_STOP,design)
    ancestor(design,code)
    files = {}
    for key,path in (("design",RESEARCH/"preregistration.md"),("contract",HERE.relative_to(ROOT)/"contract.json")):
        files[key] = bound_file(design,path)
        require(git_file(design,path) == git_file(code,path),"The frozen scientific registration changed")
    files["source"] = bound_file(code,HERE.relative_to(ROOT)/"run.py")
    files["old_sampler_and_reader_adapter"] = L_FILES
    return files


def tail_check(origin, source, reader, tape, exposure):
    """Classify the exact real payer and accepted whole-stage gate at each required chronological role."""
    require(source["strict_through_R"]["all_exact"] and tape is not None
            and tape["whole_source_stage"] == source["source_stage_sha256"] and reader.start == 49
            and set(reader.arms) == set(ROLES) and not exposure["disagreements"],
            "The strict receiving comparison has an invalid starting state or a menu mismatch")
    events = tape["absolute_accepted_events"]
    require(len(events) == len(reader.steps) == reader.age-49
            and reader.age <= 96 and len(tape["raw"]) == len(exposure["raw_to_menu"]),
            "Strict receiving accounting lost an actual raw offer or birth")
    exact_counts = Counter()
    failures = {}
    for event, step in zip(events,reader.steps,strict=True):
        require(step["birth"] == event["birth"] and tuple(step["knot"]) == tuple(event["knot"])
                and tuple(step["payer"]) == tuple(event["held_pair"]) and set(step["arms"]) == set(ROLES),
                "A charged comparison reads a different physical event")
        for role,charge in step["arms"].items():
            if charge.get("passes"):
                require(charge["drawn_held"] and charge["drawn_used"]
                        and tuple(charge["drawn"]) == tuple(event["held_pair"])
                        and tuple(charge["mapped_drawn"]) == tuple(charge["required_payer"])
                        and charge["gate"]["passes"],"A successful arm charged an alternate payer or failed its gate")
                exact_counts[role] += 1
            elif role not in failures:
                failures[role] = {"birth":step["birth"],"reason":charge.get("reason"),
                                  "real_knot":step["knot"],"real_pair":step["payer"],"paid_step":charge}
    particular = None
    if reader.decision:
        particular = old.winner_sensitivity(origin,reader)
        require(not failures and particular["strict_full_history_on_same_frozen_comparisons"]
                and particular["retained_post_R_exact"]
                and all(exact_counts[role] == len(events) for role in ROLES)
                and exposure["totals"]["qualified_accepts"] == 1,
                "A proposed strict hit fails its pre-mark or post-mark funding history")
    return {"historical_strict_on_all_eight":True,"through_R_counts":{k:v["retained_actual_writes"]
             for k,v in source["strict_through_R"]["selected_roles"].items()},
            "signed_readings_and_complete_states":"readings.json.gz","exact_payer_writes_after_R":dict(exact_counts),
            "terminal_first_funding_failures":failures,"all_checked_receiving_writes_exact_and_paid":not failures,
            "accepted_registered_use":reader.decision,"winning_all_history_check":particular}


def run_trial(row, origin, source, directory):
    """Publish one case atomically. Nothing after the physical or mathematical stop is drawn."""
    start = perf_counter()
    rep = row["replicate"]
    target = directory/"suffixes"/f"rep-{rep}"
    require(not target.exists(),"A completed N case cannot be overwritten")
    reader = marks.enroll(GROUP)
    control = old.Suffix(reader)
    tape = old.draw(GROUP,row["seed"],reader,control)
    exposure = control.exposure(tape)
    audit = tail_check(origin,source,reader,tape,exposure)
    decision = control.stop_reason
    phase = decision["phase"] if decision else "cap"
    require(phase in ("cap","permanent_loss","use"),"Unreconciled receiving menu or unexpected physical stop")
    require(phase != "use" or audit["winning_all_history_check"],"A reported positive lacks its all-payer certificate")
    status = {"cap":"accepted_cap","permanent_loss":"permanent_loss","use":"strict_primary"}[phase]
    stop = {"replicate":rep,"source_group":GROUP,"original_L_schedule_rank":2*rep+1,"seed":row["seed"],
            "source_stage_sha256":source["source_stage_sha256"],"start":49,"end":reader.age,
            "accepted_births":reader.age-49,"raw_offers":len(tape["raw"]),"physical_raw_sha256":tape["raw_sha256"],
            "end_stage_sha256":tape["stage_sha256"],"status":status,"decision":decision,
            "exposure":exposure["totals"],"seconds":round(perf_counter()-start,6)}
    target.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=target.parent,prefix=".N-case-") as scratch:
        work = Path(scratch)/"case"
        old.write(work/"physical.json.gz",tape)
        old.write(work/"menus.json.gz",exposure)
        old.write(work/"readings.json.gz",reader.receipts())
        old.write(work/"strict.json",audit)
        stop["evidence_sha256"] = {path.name:sha256(path.read_bytes()).hexdigest() for path in sorted(work.iterdir())}
        old.write(work/"stop.json",stop)
        work.rename(target)
    return stop


def summarize(rows, completed, binding):
    exposures = [d["exposure"] for d in completed]
    stages = sum(int(e["stages"]) for e in exposures)
    open_stages = sum(int(e["stages_with_opportunity"]) for e in exposures)
    mass = sum((Fraction(*e["sum_exact_raw_mass_across_draws"]) for e in exposures),Fraction())
    positive = completed and completed[-1]["status"]=="strict_primary"
    status = "awaiting_independent_strict_verification" if positive else (
        "seven_registered_suffixes_spent" if len(completed)==len(rows) else "ordered_prefix")
    return {"status":status,"role_count":len(ROLES),"condition":"all eight historical and subsequent real payers exact",
            "authority_sha256":marks.digest(binding),"trials_registered":len(rows),"opened":len(completed),
            "unopened_replicates":[r["replicate"] for r in rows[len(completed):]],"reached":completed,
            "observed":{"accepted_births":sum(s["accepted_births"] for s in completed),
                        "raw_offers":sum(s["raw_offers"] for s in completed),"stages":stages,"available_stages":open_stages,
                        "raw_attempts_with_eligible_choice":sum(e["offers_at_opportunity"] for e in exposures),
                        "signed_eligible_draws":sum(e["qualified_offers"] for e in exposures),
                        "sum_predictable_raw_mass":[mass.numerator,mass.denominator],
                        "strict_hits":sum(s["status"]=="strict_primary" for s in completed)}}


def atomic_json(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=path.parent,prefix=".N-receipt-") as tmp:
        prepared=Path(tmp)/"receipt.json"
        old.write(prepared,data)
        prepared.replace(path)


def run(design, code, through):
    require(through in REPLICATES,"Invalid last strict suffix replicate")
    authority_files = authority(design,code)
    rows, reference = original_sample()
    origin, source = source_evidence()
    binding = {"registration":authority_files,"inherited_frame":reference,"source":source,"schedule":rows}
    binding_file = OUTPUT/"binding.json"
    if binding_file.exists():
        require(old.read(binding_file)==marks.normalized(binding),"A resumed strict study changed its registrations")
    else:
        old.write(binding_file,binding)
    completed_paths = {p.parent.name for p in (OUTPUT/"suffixes").glob("rep-*/stop.json")}
    require(completed_paths == {f"rep-{i}" for i in range(1,len(completed_paths)+1)}
            and len(completed_paths) <= through,
            "The saved cases do not form a resumable prefix of the requested ordered frame")
    completed = []
    for row in rows:
        if row["replicate"]>through:
            break
        path = OUTPUT/"suffixes"/f"rep-{row['replicate']}"/"stop.json"
        if path.exists():
            item = old.read(path)
            require(all(item[k]==row[k] for k in ("replicate","source_group","seed"))
                    and item["source_stage_sha256"]==source["source_stage_sha256"]
                    and set(item["evidence_sha256"])=={"physical.json.gz","menus.json.gz","readings.json.gz","strict.json"}
                    and all(sha256((path.parent/name).read_bytes()).hexdigest()==digest
                            for name,digest in item["evidence_sha256"].items()),
                    "A saved ordered case lost its authenticated scientific evidence")
        else:
            item = run_trial(row,origin,source,OUTPUT)
        completed.append(item)
        summary = summarize(rows,completed,binding)
        atomic_json(OUTPUT/"summary.json",summary)
        print(json.dumps({k:item[k] for k in ("replicate","end","raw_offers","status","decision","seconds")}),flush=True)
        if item["status"] == "strict_primary":
            require(len(completed_paths)<=row["replicate"],"The saved run continued past a strict positive")
            break
    return summary


def pilot():
    """Replay the published first L suffix at R49 from its immutable raw events and stop."""
    start = perf_counter()
    origin, source = source_evidence()
    rows, reference = original_sample()
    prefix = Path("artifacts")/FAMILY_L/"suffixes/rep-0-group-5"
    tape,tape_ref = marks.sealed_json(L_STOP,prefix/"physical.json.gz")
    earlier,earlier_ref = marks.sealed_json(L_STOP,prefix/"menus.json.gz")
    readings,readings_ref = marks.sealed_json(L_STOP,prefix/"readings.json.gz")
    require(tape["seed"] not in {r["seed"] for r in rows},"Calibration would expose a scored N stream")
    reader = marks.enroll(GROUP)
    controls = old.Suffix(reader)
    for event in tape["absolute_accepted_events"]:
        knot = tuple(event["knot"])
        controls.accept(event["birth"],knot,reader.stage+(knot,),offer=event)
    exposure = controls.exposure(tape)
    require(marks.normalized(exposure)==earlier and marks.normalized(reader.receipts())==readings
            and controls.stop_reason=={"phase":"permanent_loss","birth":75,"closure":{"already_unpaid":["omit_M"]}},
            "The canonical L raw offers, paid states, menus, or absorbing stop changed in strict replay")
    audit = tail_check(origin,source,reader,tape,exposure)
    require(set(audit["terminal_first_funding_failures"])=={"omit_M"} and len(tape["raw"])==117
            and exposure["totals"]["offers_at_opportunity"]==84 and exposure["totals"]["stages_with_opportunity"]==18,
            "The sole historical failure or its exposure changed")
    return {"closed_group":GROUP,"already_spent_replicate":0,"scored_N_streams_opened":0,"new_draws":0,
            "past_source":source,"inherited_sample":reference,"inputs":[tape_ref,earlier_ref,readings_ref],
            "decision":controls.stop_reason,"exposure":exposure["totals"],"pre_and_post_payers":audit,
            "recorded_and_computed_data_agree":["all complete signed readings","every pre-offer spelling and raw link",
                                                 "each paid and literal roster","earliest irreversible loss"],
            "seconds":round(perf_counter()-start,6)}


if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pilot",action="store_true")
    cli.add_argument("--pilot-output",type=Path)
    cli.add_argument("--design-seal")
    cli.add_argument("--code-seal")
    cli.add_argument("--through-rep",type=int,default=7)
    args=cli.parse_args()
    resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
    if args.pilot:
        result=pilot()
        if args.pilot_output:
            old.write(args.pilot_output,result)
        print(json.dumps({"new_draws":0,"stage_count":result["exposure"]["stages"],"seconds":result["seconds"]}))
    else:
        require(args.pilot_output is None,"A pilot output is only valid in historical replay mode")
        run(args.design_seal,args.code_seal,args.through_rep)
