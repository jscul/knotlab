"""Score the declared twelve stopped Q tapes in chronological S order."""

from argparse import ArgumentParser
from collections import Counter
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import resource
from subprocess import check_output
from time import perf_counter

from controls import Comparisons
from scan import Chronological, require


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
FAMILY = Path("artifacts") / TICKET / HERE.name
DECLARATION = Path("research") / TICKET / "preregistration.md"
Q = "GROWN-RECURSION-20261205-001Q"
Q_FAMILY = Path("artifacts") / Q / f"{Q}-E001_weighting"
Q_PHASES = ("M","R","use")
ORDER = tuple((g,arm) for g in range(2,8) for arm in ("uniform","newest_pair"))
PLAN_SEAL = "65e15a6fdd4d65b056d4b7e3902b7539bd09fa24"
HISTORICAL_TOOLS = Path("research/GROWN-RECURSION-20261205-001/recognition_check")


def digest(value):
    return sha256(json.dumps(value,separators=(",", ":"),ensure_ascii=True).encode("ascii")).hexdigest()


def sealed(commit,path):
    require(re.fullmatch("[0-9a-f]{40}",commit or "") is not None, "Use an immutable full Git commit")
    return check_output(["git","show",f"{commit}:{path.as_posix()}"],cwd=ROOT)


def require_file(commit,path):
    require((ROOT/path).read_bytes()==sealed(commit,path),f"Sealed S scientific code differs for {path}")


def read(commit,path,provenance):
    blob = sealed(commit,path)
    provenance[path.as_posix()] = {"seal":commit,"sha256":sha256(blob).hexdigest()}
    return json.loads(gzip.decompress(blob) if path.suffix==".gz" else blob)


def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    blob = json.dumps(data,separators=(",", ":"),allow_nan=False).encode()
    with path.open("xb") as out:
        out.write(gzip.compress(blob,mtime=0) if path.suffix==".gz" else blob+b"\n")
    return {"path":path.relative_to(ROOT).as_posix(),"sha256":sha256(path.read_bytes()).hexdigest()}


def read_arm(group,arm,donor_seal,science,provenance):
    folder = Q_FAMILY / "streams" / f"group-{group}" / arm
    donor = read(donor_seal,Q_FAMILY / "donors" / f"group-{group}.json",provenance)
    stop = read(science,folder / "stop.json",provenance)
    require(stop["group"]==donor["group"]==group and stop["arm"]==arm
            and stop["donor_sha256"]==digest(donor) and stop["lower_donor_seal"]==donor_seal,
            "The Q arm is not the declared physical stream for this paired donor")
    if not stop["enrolled_lower"]:
        require(donor["outcome"]=="exhausted" and stop["accepted_births"]==0 and stop["raw_offers"]==0,
                "A spent Q lower must not open a physical tape")
        return None,(),stop
    require(stop["stop"]["status"]!="menu_audit_error", "The released Q arm has no complete terminal disposition")
    base = tuple(map(tuple,donor["base"]))
    require(digest(base)==donor["base_sha256"], "Q donor digest disagrees with written lower roster")
    files = set(check_output(["git","ls-tree","--name-only",science,f"{folder.as_posix()}/"],cwd=ROOT).decode().splitlines())
    phases = []
    for phase in Q_PHASES:
        path = folder / f"{phase}.json"
        if path.as_posix() in files:
            phases.append(read(science,path,provenance))
    require(bool(phases) and phases[0]["phase"]=="M", "A reached Q arm has no issued initial physical tape")
    for count,tape in enumerate(phases):
        require(tape["phase"]==Q_PHASES[count] and tape["arm"]==arm and tape["authority"]["group"]==group
                and tape["seed"]==stop["authority"]["upper_seed"] and tape["donor_sha256"]==stop["donor_sha256"]
                and tape["whole_source_stage"]==digest(base) and tape["stage_sha256"]==digest(base+tuple(map(tuple,tape["births"])))
                and tape["raw_sha256"]==digest(tape["raw"]), "An issued Q phase changed its physical lineage")
        if count:
            previous = phases[count-1]
            require(tape["parent_sha256"]==digest(previous) and tape["raw"][:len(previous["raw"])]==previous["raw"]
                    and tape["accepted_events"][:previous["terminal_birth"]]==previous["accepted_events"],
                    "An archived Q phase did not resume the issued physical history")
    terminal = phases[-1]
    require(terminal["terminal_birth"]==stop["accepted_births"]==len(terminal["accepted_events"])
            and len(terminal["raw"])==stop["raw_offers"] and stop["stage_sha256"]==terminal["stage_sha256"],
            "The Q stop does not match its final cumulative native tape")
    rows = terminal["accepted_events"]
    offered = [r for r in terminal["raw"] if r[5]=="accepted"]
    for age,(event,raw,knot) in enumerate(zip(rows,offered,terminal["births"],strict=True),1):
        fields = [event[key] for key in ("raw_draw","birth","held_pair","third","knot","verdict","gate_reason")]
        require(fields==raw and event["birth"]==age and event["knot"]==knot, "An accepted write changed its physical spelling")
    return base,rows,stop


def run_tape(base,events):
    start = perf_counter()
    scientific_events,pairs = [],[]
    marks = []
    comparer = Comparisons(base,scientific_events)
    winner = None
    with Chronological(base) as observer:
        for event in events:
            scientific_events.append(event)
            new,linked = observer.observe(event)
            marks.extend(new)
            order = sorted(linked,key=lambda x:(x["later"]["axes"],x["early"]["age"],x["early"]["axes"]))
            for item in order:
                proof = comparer.probe(item)
                pairs.append(proof)
                if proof["status"]=="provisional_complete":
                    winner = proof
                    break
            if winner is not None:
                break
        clock = observer.clock
    summary = {"end_scored_birth":len(scientific_events),"end_physical_birth":len(events),"readings":len(marks),
               "readings_with_lower_rows":sum(bool(r["lower_rows"]) for r in marks),
               "physical_births_with_readings":len({r["age"] for r in marks}),"paired_readings":len(pairs),
               "pair_dispositions":Counter(p["status"] for p in pairs),
               "role_dispositions":Counter(c["status"] for p in pairs for c in p["tested_choices"]),
               "provisional":winner is not None,"seconds":perf_counter()-start}
    return {"summary":summary,"physical_mark_readings":marks,"pair_work":pairs,"clock":clock,"winner":winner}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--design-seal",default=PLAN_SEAL)
    parser.add_argument("--code-seal",required=True)
    parser.add_argument("--q-donor-seal",required=True)
    parser.add_argument("--q-science-seal",required=True)
    parser.add_argument("--through-group",type=int,choices=range(2,8),default=7)
    args = parser.parse_args()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
    require_file(args.design_seal,DECLARATION)
    for file in ("job.py","scan.py","controls.py"):
        require_file(args.code_seal,(HERE/file).relative_to(ROOT))
    for path in (HISTORICAL_TOOLS/"rep7.py",HISTORICAL_TOOLS/"recognize.py"):
        require_file(args.code_seal,path)
    check_output(["git","merge-base","--is-ancestor",args.design_seal,args.code_seal],cwd=ROOT)
    last = []
    for group,arm in ORDER:
        if group>args.through_group:
            break
        refs = {}
        base,events,stop = read_arm(group,arm,args.q_donor_seal,args.q_science_seal,refs)
        assumptions = {"group":group,"arm":arm,"plan":args.design_seal,"code":args.code_seal,"physical_inputs":refs,
                       "q_terminal_disposition":stop["stop"],"new_draws":0}
        result = run_tape(base,events) if base else {"summary":{"end_scored_birth":0,"end_physical_birth":0,"provisional":False,"status":"spent_lower"}}
        receipt = write(ROOT / FAMILY / f"group-{group}" / f"{arm}.json.gz",{**assumptions,**result})
        schedule_row = {"group":group,"arm":arm,"record":receipt,**result["summary"]}
        last.append(schedule_row)
        print(json.dumps(schedule_row),flush=True)
        if result["summary"]["provisional"]:
            break
    summary = {"design":args.design_seal,"code":args.code_seal,"q_science_seal":args.q_science_seal,"results":last,
               "not_scored":[pair for pair in ORDER if pair not in {(x["group"],x["arm"]) for x in last}],
               "peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"new_draws":0}
    write(ROOT / FAMILY / "summary.json",summary)


if __name__=="__main__":
    main()
