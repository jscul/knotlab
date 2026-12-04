"""Resume the Git-sealed branch and track holder 126 to its first eligible later use or cap."""
import argparse
import json
from pathlib import Path
import subprocess
from time import perf_counter

from pysat.solvers import Cadical195, Minisat22

import free_stream as stream

old, twins = stream.old, stream.twins
OUT = stream.OUT
FOLLOW = OUT / "followup.json"
OFFERS = OUT / "followup_offers.json.gz"
STATES = OUT / "followup_states.json.gz"
HOLDER = 126
WINDOW = 600


def signed_pair(solver, width):
    positives = set(solver.get_model())
    return [hex(sum(1<<v for v in range(width) if side(v) in positives)) for side in (twins.left,twins.right)]


def pre_break_solo(stage):
    # With 126=27 every third in an incident law must be the opposite sign.
    # Changing 126 alone preserves every one of these laws.
    incident=[t for t in stage if HOLDER in t]
    if not incident or any(27 not in t for t in incident):
        raise ValueError("An earlier qualifying incidence precedes the marked birth")
    clauses=[]
    for t in stage:
        c=[v+1 for v in t]
        clauses.extend((c,[-v for v in c]))
    with Minisat22(bootstrap_with=clauses) as sat:
        assert sat.solve(assumptions=[-HOLDER-1,-27-1])
        zero=sum(1<<(v-1) for v in sat.get_model() if v>0)
    other=zero^(1<<HOLDER)
    pair=[hex(zero),hex(other)]
    return {"signed_witness":old.checked_states(stage,pair),"all_prior_incident_knots_share_27":incident,
            "changed_names":[HOLDER]}


class Read:
    def __init__(self, base, prefix):
        self.mark=len(prefix)
        self.knot=prefix[-1]
        before=base+prefix[:-1]
        self.sat=Cadical195(bootstrap_with=[c for t in before for c in twins.knot_clauses(t)])
        self.sat.add_clause([-twins.left(HOLDER)])
        self.sat.add_clause([twins.right(HOLDER)])
        self.n=max(map(max,before))+1
        self.det=self.use=None
        self.stages=[]
        self.incidences=[]

    def accepted(self, birth, knot):
        if birth<self.mark:
            return False
        if birth==self.mark:
            assert knot==self.knot and stream.germane(knot) and not self.stages
        earlier=self.det
        self.n=max(self.n,knot[-1]+1)
        for c in twins.knot_clauses(knot):
            self.sat.add_clause(c)
        pair=None
        if earlier is None:
            if self.sat.solve():
                pair=signed_pair(self.sat,self.n)
            else:
                self.det=birth
        self.stages.append([birth,self.n,pair])
        if HOLDER in knot:
            if birth==self.mark:
                role="marked birth"
            elif earlier is not None:
                role="first actual use strictly after determination"
                self.use=birth
            elif self.det==birth:
                role="raw occurrence at determination"
            else:
                role="raw occurrence while open"
            self.incidences.append({"birth":birth,"knot":list(knot),"role":role,
                                    "determined_before":earlier is not None,"determined_after":self.det is not None})
        return self.use is not None


def branch_state(milestone):
    base,prior,known=stream.source()
    if milestone["branch"]=="natural":
        initial=prior[:stream.ORIGIN]
        rows=known+stream.check_log(milestone["natural_search"])["rows"]
    else:
        assert milestone["branch"]=="conditioned_first_draw"
        initial=prior
        rows=stream.check_log(milestone["fallback_winning_draw"])["rows"]
    return base,initial,rows


def get_seal(revision):
    saved=subprocess.check_output(["git","show",f"{revision}:{stream.MILESTONE.relative_to(stream.ROOT)}"],cwd=stream.ROOT)
    if saved!=stream.MILESTONE.read_bytes():
        raise ValueError("The working milestone differs from its committed seal")
    full=subprocess.check_output(["git","rev-parse","--verify",f"{revision}^{{commit}}"],cwd=stream.ROOT,text=True).strip()
    return full


def stage_snapshots(base,births,mark,det,use,rows):
    lookup={b:p for b,n,p in rows}
    endpoints={mark,len(births)}
    if det is not None:
        endpoints.add(det)
        if det>mark:
            endpoints.add(det-1)
    if use is not None:
        endpoints.update((use-1,use))
    result={}
    for b in sorted(endpoints):
        stage=base+births[:b]
        if lookup[b] is not None:
            result[str(b)]={"opposition":True,**old.checked_states(stage,lookup[b])}
        else:
            signs=twins.nonempty(stage)
            result[str(b)]={"opposition":False,"stage_sha256":twins.digest(stage),"knots":len(stage),
                            "names":max(map(max,stage))+1,"complementary_states_hex":signs,
                            "holder_values":[(int(x,16)>>HOLDER)&1 for x in signs]}
    return result


def verify_states(base,births,mark,det,rows):
    assert [r[0] for r in rows]==list(range(mark,len(births)+1))
    prefix=list(base)+list(births[:mark-1])
    n=max(map(max,prefix))+1
    for b,width,pair in rows:
        knot=births[b-1]
        prefix.append(knot)
        n=max(n,knot[-1]+1)
        assert width==n and (pair is None)==(det is not None and b>=det)
        if pair is None:
            continue
        first,second=map(lambda x:int(x,16),pair)
        assert not (first^second)&old.LOW and not (first>>HOLDER)&1 and (second>>HOLDER)&1
        assert max(first.bit_length(),second.bit_length())<=n
        assert all(twins.obeys(s,t) for s in (first,second) for t in prefix)


def resume(revision):
    seal=get_seal(revision)
    m=stream.verify_selection()
    if not m["branch"]:
        raise ValueError("No selected branch to continue")
    if FOLLOW.exists():
        return verify()
    base,initial,prior_raw=branch_state(m)
    selected=tuple(map(tuple,m["births"]))
    mark=len(selected)
    actual_seed=m["branch_seed"]
    before=pre_break_solo(base+selected[:-1])
    read=Read(base,selected)
    try:
        births,rows=stream.play(base,initial,actual_seed,mark+WINDOW,prior_raw,read.accepted)
    finally:
        read.sat.delete()
    assert births[:mark]==selected and rows[:len(prior_raw)]==prior_raw
    det,use=read.det,read.use
    assert len(births)==(mark+WINDOW if use is None else use)
    if use is not None:
        assert det is not None and use>det
    assert [r["birth"] for r in read.incidences]==[i for i,k in enumerate(births,1) if i>=mark and HOLDER in k]
    verify_states(base,births,mark,det,read.stages)
    trace=stream.compact_log(actual_seed,len(initial),prior_raw,mark,rows)
    stream.dump(OFFERS,trace)
    stream.dump(STATES,{"schema":["absolute_birth","number_names","common_original_opposing_holder_states_hex_or_null"],
                        "rows":read.stages})
    proof=twins.rerun_unsat(base+births[:det],HOLDER) if det is not None else None
    record={"branch":m["branch"],"seed":actual_seed,"branch_seed":actual_seed,"natural_seed":m["natural_seed"],
            "branch_rng_started_after":len(initial),"holder":HOLDER,"base":base,"births":births,
            "base_sha256":twins.digest(base),"births_sha256":twins.digest(births),"stage_sha256":twins.digest(base+births),
            "milestone_birth":mark,"milestone_knot":selected[-1],"milestone_stage_sha256":m["prefix_stage_sha256"],
            "determined_at":det,"determining_knot":None if det is None else births[det-1],
            "use":use,"using_knot":None if use is None else births[use-1],"terminal_birth":len(births),
            "max_additional_accepted_births":WINDOW,"additional_accepted_births":len(births)-mark,
            "incidences_from_milestone":read.incidences,"determination_proof":proof,
            "pre_milestone_solo_flip":before,"milestone_and_endpoint":stage_snapshots(base,births,mark,det,use,read.stages),
            "after_milestone_counts":trace["counts"],"complete_branch_counts":stream.counts(rows),
            "ordered_post_milestone_offers":stream.path_ref(OFFERS),"stage_evidence":stream.path_ref(STATES),
            "milestone_seal_commit":seal,"committed_selected_record":stream.path_ref(stream.MILESTONE),
            "complete_gate_and_offers":old.gate_receipt(base,births),
            "producer_sha256":twins.file_hash(Path(__file__).resolve()),
            "method":"The actual selected offer stream was replayed to its Git-sealed milestone and then continued without resetting it. A common-original opposing pair directly excludes determination; after the first UNSAT prefix, every further prefix inherits the exclusion."}
    stream.dump(FOLLOW,record)
    return verify()


def verify():
    result=stream.get(FOLLOW)
    m=stream.verify_selection()
    assert stream.twins.file_hash(Path(__file__).resolve())==result["producer_sha256"]
    assert get_seal(result["milestone_seal_commit"])==result["milestone_seal_commit"]
    assert stream.check_ref(result["committed_selected_record"])==m
    base,initial,prior_raw=branch_state(m)
    births=tuple(map(tuple,result["births"]))
    mark,det,use=result["milestone_birth"],result["determined_at"],result["use"]
    assert mark==m["milestone_birth"] and result["seed"]==result["branch_seed"]==m["branch_seed"]
    assert births[:mark]==tuple(map(tuple,m["births"])) and tuple(map(tuple,result["base"]))==base
    assert result["births_sha256"]==twins.digest(births) and result["stage_sha256"]==twins.digest(base+births)
    log=stream.check_log(result["ordered_post_milestone_offers"])
    suffix=tuple(tuple(r[4]) for r in log["rows"] if r[5]=="accepted")
    assert len(births)==result["terminal_birth"]==(mark+WINDOW if use is None else use) and births[mark:]==suffix
    assert log["counts"]==result["after_milestone_counts"] and result["complete_branch_counts"]==stream.counts(prior_raw+log["rows"])
    occurrences=[i for i,t in enumerate(births,1) if i>=mark and HOLDER in t]
    assert [r["birth"] for r in result["incidences_from_milestone"]]==occurrences
    assert use==next((b for b in occurrences if det is not None and b>det),None)
    rows=stream.check_ref(result["stage_evidence"])["rows"]
    verify_states(base,births,mark,det,rows)
    assert result["milestone_and_endpoint"]==stage_snapshots(base,births,mark,det,use,rows)
    before=result["pre_milestone_solo_flip"]["signed_witness"]
    assert before==old.checked_states(base+births[:mark-1],before["states_hex"])
    a,b=map(lambda x:int(x,16),before["states_hex"])
    assert a^b==1<<HOLDER
    if det is not None:
        assert det>=mark and result["determination_proof"]==twins.rerun_unsat(base+births[:det],HOLDER)
    assert result["complete_gate_and_offers"]["prefixes"]["prefixes_certified"]==len(births)
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("resume","verify"))
    parser.add_argument("--seal")
    args=parser.parse_args()
    start=perf_counter()
    if args.mode=="resume":
        if not args.seal:parser.error("resume requires the committed milestone revision")
        data=resume(args.seal)
    else:
        data=verify()
    print(json.dumps({k:data[k] for k in ("branch","seed","milestone_birth","determined_at","use","terminal_birth")}),flush=True)
    print(json.dumps({"sha256":twins.file_hash(FOLLOW),"seconds":round(perf_counter()-start,3)}),flush=True)
