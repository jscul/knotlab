"""Replay only previously issued J/L/M offers through the weighted stage backend."""

from argparse import ArgumentParser
import gzip
import json
import os
from pathlib import Path
import resource
from subprocess import check_output
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0,str(HERE.parent))
from stages import Participant, require


KEY = "GROWN-RECURSION-20261205-001"
J_SEAL = "a60f12fef512fb645a2182d53ef657e3d030c4ff"
J_DONORS = "da460c2d9ee8286ef9a3f38826939674cb9eb4f8"
L_SEAL = "be77c53e887ec501e3e1d933c138d3fc07120c51"
M_SEAL = "9275c95c5332b90255f395e26fe80e6f66269961"


def read(seal,identifier,family,path):
    name = KEY+identifier
    relative = Path("artifacts",name,f"{name}-E001_{family}",path)
    raw = check_output(["git","show",f"{seal}:{relative.as_posix()}"],cwd=ROOT)
    return json.loads(gzip.decompress(raw) if relative.suffix==".gz" else raw)


def process(participant,rows,*,birth_offset=0,draw_offset=0,actual_only=False,probe=False):
    replicas = []
    short = None
    for row in rows:
        if participant.terminal_reason:
            break
        draw,age,payer,third,knot,verdict,reason = row
        if actual_only:
            participant.use_actual_only()
        old = participant.stage,participant.age,participant.raw_draws
        live_peer = None
        if probe and short is None and participant.phase=="initial" and participant.width>27:
            nominated = participant._initial_rows()[:12]
            tick = perf_counter()
            hits = participant.probe_initial(nominated)
            short = {"age":participant.age,"candidate_count":len(participant._initial_rows()),"nominated":nominated,
                     "positive":hits,"seconds":perf_counter()-tick}
            require(old==(participant.stage,participant.age,participant.raw_draws),"A nomination advanced the live particle")
            live_peer = participant.fork()
        result = participant.offer(payer,third)
        actual = [draw+draw_offset,age+birth_offset,payer,third,knot,verdict,reason]
        require(result["raw_offer"]==actual,"An original raw spelling or gate verdict changed")
        if live_peer is not None:
            require(live_peer.offer(payer,third)==result and live_peer.raw[-1]==actual,
                    "An independently owned fork disagrees on the resumed offer")
            live_peer.close()
        if result["mark"]:
            replicas.append((result["phase_before"],result["mark"]["birth"],result["phase_after"]))
    return replicas,short


def strict_source():
    donor = read(J_DONORS,"J","unselected","donors/group-5.json")
    original = read(J_SEAL,"J","unselected","streams/group-5/use.json")
    comparisons = []
    for actual_only in (False,True):
        participant = Participant(donor["base"],initial_menu="unmeasured")
        t = perf_counter()
        phases,small = process(participant,original["raw"],actual_only=actual_only,probe=actual_only)
        require(phases==[("initial",23,"higher"),("higher",49,"use")] and participant.age==56 and participant.raw_draws==183
                and participant.terminal_reason=="use_irreversible" and participant.terminal_details=={"already_unpaid":["bare_R","fresh_null"]},
                "The archived J group 5 control must lose those exact comparison payers at the same birth")
        comparisons.append({"use_actual_only":actual_only,"marks":phases,"terminal_age":participant.age,"raw_count":participant.raw_draws,
                            "matched_terminal":participant.terminal_details,"nomination_bench":small,"seconds":perf_counter()-t})
        participant.close()
    return comparisons


def actual_first_use():
    donor = read(J_DONORS,"J","unselected","donors/group-4.json")
    archived_R = read(J_SEAL,"J","unselected","streams/group-4/R.json")
    L = read(L_SEAL,"L","free_marks","suffixes/rep-1-group-4/physical.json.gz")
    M = read(M_SEAL,"M","continue","rung-0/physical.json.gz")
    t = perf_counter()
    participant = Participant(donor["base"],initial_menu="unmeasured")
    events,_ = process(participant,archived_R["raw"],actual_only=True)
    require(participant.phase=="use" and participant.age==68, "J did not enroll the same historical higher reading")
    old_raw = participant.raw_draws
    next_marks,_ = process(participant,L["raw"][:-1],birth_offset=68,draw_offset=old_raw,actual_only=True)
    require(not next_marks and participant.age==79,"The archived first-use prefix did not stop immediately before its hit")
    preparation_refusal = participant.fork()

    class RefusedSecond:
        @staticmethod
        def prepare(base,births,events,first_reader,decision):
            require(decision==first_reader.decision and events[-1]["birth"]==80,"Preparation received a different actual endpoint")
            return {"passes":False,"status":"synthetic_preparation_refusal","reader":None}

    preparation_refusal._pass_api = RefusedSecond
    refused_marks,_ = process(preparation_refusal,L["raw"][-1:],birth_offset=68,draw_offset=old_raw,actual_only=True)
    require(refused_marks==[("use",80,"passing")] and preparation_refusal.terminal_reason=="passing_source_preparation_failed",
            "A subsequent preparation refusal erased the actual U")
    preparation_refusal.close()
    next_marks,_ = process(participant,L["raw"][-1:],birth_offset=68,draw_offset=old_raw,actual_only=True)
    require(next_marks==[("use",80,"passing")] and participant.terminal_reason is None and participant._enrollment["passes"],
            "The actual first use cannot be rebound to the next matched controls")
    locked = participant.fork()
    local_match = participant._enrollment
    final,_ = process(participant,M["raw"][len(L["raw"]):],birth_offset=68,draw_offset=old_raw,actual_only=True)
    require(not final and participant.age==110 and participant.terminal_reason=="passing_irreversible"
            and locked.age==80 and locked.phase=="passing" and locked.terminal_reason is None,
            "The inherited continued controls or the independent U-stage fork drifted")
    report = {"initial_and_higher":events,"first_use":next_marks,"local_enrollment_status":local_match["status"],
              "second_terminal":participant.terminal_details,"end":participant.age,"seconds":perf_counter()-t,
              "synthetic_local_refusal_retains_first_use":refused_marks,
              "scope":"archived J prefix then the archived L seed-local suffix and its already recorded M continuation"}
    participant.close()
    locked.close()
    return report


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("case",choices=("strict","passing","both"),default="both",nargs="?")
    args=parser.parse_args()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
    result = {"new_draws":0}
    if args.case in ("strict","both"):
        result["native_m_r_u_negative"] = strict_source()
    if args.case in ("passing","both"):
        result["matched_passing"] = actual_first_use()
    result["peak_rss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(json.dumps(result,sort_keys=True),flush=True)


if __name__=="__main__":
    main()
