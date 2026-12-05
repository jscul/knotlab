"""Continue the original free branch and stop at the first target resolution or erasure."""
import argparse
from collections import Counter
from hashlib import sha256
import importlib.util
import json
from math import comb
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Cadical195, Glucose4, Minisat22
import stream_refusals

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "stream"
PREVIOUS = "RELEASE-SHARED-27-20261204-001"
FAMILY = Path(PREVIOUS)/(PREVIOUS+"-E001_endpoint_and_continuation")
PREV_SOURCE = ROOT / "experiments" / FAMILY
sys.path.insert(0,str(PREV_SOURCE))
import free_stream_follow as prior

registered = prior.stream
twins = prior.twins
SOURCE = ROOT / "artifacts" / FAMILY / "stream/followup.json"
SOURCE_HASH = "c3974655971c44566ab55394618161085b3f9a139b54730f3783c621421ec2e8"
STAGE_HASH = "d4356e9409e88c12bb70ce94c61e456b7ea6304a77e21f2b237be1a845200b95"
OLD_LOG_HASH = "e8548de3eb3cff6a9225bdf60f4b37d0d2825508d8d16fd80afb556ede7acc43"
FIRST_DRAW_HASH = "a56fa9cd1fdd3cf70c13905854cd5661fd2e90dc878346e2c835b38ea2168503"
SEED = 202612040800920
ORIGIN, START, CAP = 875, 1476, 2076
HOLDER = 126
LOW = (1<<27)-1
WORDS = (0x000affd,0x7ff5002)
HISTORY = OUT/"history.json"
RAW = OUT/"offers.json.gz"
STATES = OUT/"target_states.json.gz"
REFUSALS = OUT/"refusals.json.gz"


def load_history():
    assert twins.file_hash(SOURCE) == SOURCE_HASH
    h = registered.get(SOURCE)
    m = registered.check_ref(h["committed_selected_record"])
    assert m["fallback_winning_draw"]["sha256"] == FIRST_DRAW_HASH
    assert h["ordered_post_milestone_offers"]["sha256"] == OLD_LOG_HASH
    base,initial,first = prior.branch_state(m)
    raw = first + registered.check_log(h["ordered_post_milestone_offers"])["rows"]
    born = tuple(map(tuple,h["births"]))
    assert len(initial)==ORIGIN and born[:ORIGIN]==initial and len(born)==START
    assert h["seed"]==m["branch_seed"]==SEED and h["terminal_birth"]==START
    assert twins.digest(base+born)==h["stage_sha256"]==STAGE_HASH
    assert len(raw)==2321 and registered.counts(raw)==h["complete_branch_counts"]
    assert initial + tuple(tuple(r[4]) for r in raw if r[5]=="accepted")==born
    assert len(base)==32 and len(base+born)==1508 and WORDS[0]^WORDS[1]==LOW
    return base,initial,born,raw


def clauses(laws):
    out=[]
    for law in laws:
        p=[v+1 for v in law]
        out.extend((p,[-lit for lit in p]))
    return out


def pins(word,bit):
    return [v+1 if (word>>v)&1 else -v-1 for v in range(27)] + [HOLDER+1 if bit else -HOLDER-1]


def masks(row):
    return [sum(1<<i for i,x in enumerate(states) if x is not None) for states in row[2]]


def event(ms):
    if ms==[3,3]:
        return None
    if ms in ([1,2],[2,1]):
        return "resolved"
    if ms==[0,0]:
        return "erased"
    raise ValueError(f"Unexpected complementary target masks {ms}")


class Read:
    def __init__(self, stage_at_start):
        self.sat=Cadical195(bootstrap_with=clauses(stage_at_start))
        self.width=1+max(map(max,stage_at_start))
        self.rows=[]
        self.status=None
        self.mark(START)
        assert masks(self.rows[-1])==[3,3]

    def mark(self,birth):
        sides=[]
        for w in WORDS:
            states=[]
            for bit in (0,1):
                if self.sat.solve(assumptions=pins(w,bit)):
                    state=sum(1<<(v-1) for v in self.sat.get_model() if 0<v<=self.width)
                    assert state&LOW==w and (state>>HOLDER)&1==bit
                    states.append(hex(state))
                else:
                    states.append(None)
            sides.append(states)
        row=[birth,self.width,sides]
        previous=masks(self.rows[-1]) if self.rows else [3,3]
        now=masks(row)
        assert all(new & ~old == 0 for old,new in zip(previous,now))
        self.status=event(now)
        self.rows.append(row)

    def accepted(self,birth,knot):
        if birth<=START:
            return False
        assert self.status is None and birth==self.rows[-1][0]+1
        for clause in clauses((knot,)):
            self.sat.add_clause(clause)
        self.width=max(self.width,knot[-1]+1)
        self.mark(birth)
        return self.status is not None


def prove_missing(stage,w,bit):
    cnf=clauses(stage)+[[v] for v in pins(w,bit)]
    with Glucose4(bootstrap_with=cnf,with_proof=True) as sat:
        assert not sat.solve()
        proof=sat.get_proof()
    if "0" not in proof:
        proof.append("0")
    with Minisat22(bootstrap_with=cnf) as replay:
        for line in proof:
            if line.startswith("d "):
                continue
            row=list(map(int,line.split()))
            assert row.pop()==0 and not replay.propagate(assumptions=[-lit for lit in row])[0]
            replay.add_clause(row)
    return {"original_input":w,"holder_value":bit,"cnf_sha256_compact_json":twins.digest(cnf),"checked_drup":proof}


def lawful(base,births):
    stage=base+births
    width=1+max(map(max,stage))
    engine=prior.old.load_growth()
    count=Counter()
    passed,models=engine.ModelBank(304).check(stage,width,count)
    assert passed
    endpoint={"passes":True,"unconditional_triples":comb(width,3),"packed_witnesses":len(models),
              "sat_calls":count["sat_calls"]}
    spec=importlib.util.spec_from_file_location("_freefix_prefix_gate",prior.old.REFEREE)
    ref=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    prefix=ref.certified_prefixes(base,births,endpoint)
    sponsor=ref.offer_replay(base,births)
    assert prefix["prefixes_certified"]==len(births) and not prefix["failures"] and not sponsor["failures"]
    return {"endpoint":endpoint,"individual_prefixes":prefix,"held_pair_support":sponsor}


def source_hashes():
    files=[HERE/"stream.py",HERE/"stream_refusals.py",HERE/"contract.json",ROOT/"research"/HERE.parent.name/"preregistration.md",
           PREV_SOURCE/"free_stream.py",PREV_SOURCE/"free_stream_follow.py",SOURCE,
           prior.old.twins.origin.PREVIOUS/"growth.py",prior.old.twins.origin.PREVIOUS/"gate_words.cpp"]
    return {str(p.relative_to(ROOT)):twins.file_hash(p) for p in files}


def verify_ledger(base,births,rows):
    assert [r[0] for r in rows]==list(range(START,len(births)+1))
    prefix=list(base)+list(births[:START])
    width=max(map(max,prefix))+1
    with Minisat22(bootstrap_with=clauses(prefix)) as independent:
        for absolute,n,panels in rows:
            if absolute>START:
                knot=births[absolute-1]
                prefix.append(knot)
                width=max(width,knot[-1]+1)
                for clause in clauses((knot,)):
                    independent.add_clause(clause)
            assert n==width and len(panels)==len(WORDS)
            for target,signs in zip(WORDS,panels,strict=True):
                assert len(signs)==2
                for bit,word in enumerate(signs):
                    feasible=independent.solve(assumptions=pins(target,bit))
                    assert feasible==(word is not None)
                    if word is None:
                        continue
                    state=int(word,16)
                    assert state.bit_length()<=width and state&LOW==target and (state>>HOLDER)&1==bit
                    assert all(twins.obeys(state,t) for t in prefix)
            if absolute<len(births):
                assert masks([absolute,n,panels])==[3,3]
    assert event(masks(rows[-1])) is not None or len(births)==CAP


def snapshot(row):
    return {"birth": row[0],"names":row[1],"masks":masks(row),"states_by_target_then_holder_0_1":row[2]}


def run():
    assert registered.get(HERE/"contract.json")["status"]=="Frozen"
    base,initial,old,known_raw=load_history()
    if HISTORY.exists():
        return verify()
    reader=Read(base+old)
    try:
        with stream_refusals.instrument(registered.old,ORIGIN,START+1) as observer:
            births,raw=registered.play(base,initial,SEED,CAP,known_raw,reader.accepted)
    finally:
        reader.sat.delete()
    assert births[:START]==old and raw[:len(known_raw)]==known_raw
    terminal=len(births)
    assert 1<=terminal-START<=CAP-START
    outcome=reader.status if reader.status else "cap_open"
    assert outcome!="cap_open" or terminal==CAP
    verify_ledger(base,births,reader.rows)
    trace=registered.compact_log(SEED,ORIGIN,known_raw,START,raw)
    registered.dump(RAW,trace)
    certificates=observer.attach_positions(trace["rows"])
    refusal_replay=stream_refusals.verify_words(base+old,trace["rows"],certificates)
    registered.dump(REFUSALS,{"source_raw_trace":registered.path_ref(RAW),"refusals":certificates,"independent_word_replay":refusal_replay})
    registered.dump(STATES,{"targets":WORDS,"holder":HOLDER,"schema":["absolute_birth","number_names","raw_complete_states_by_target_then_holder_0_1"],
                            "null":"No completion at this original input and holder value.","rows":reader.rows})
    stage=base+births
    missing=[prove_missing(stage,w,bit) for w,signs in zip(WORDS,reader.rows[-1][2],strict=True)
             for bit,s in enumerate(signs) if s is None]
    incidences=[{"birth":i,"knot":k} for i,k in enumerate(births,1) if i>START and HOLDER in k]
    h={
        "case":"Unchanged free stream after sealed branch birth 1476","seed":SEED,"holder":HOLDER,"targets":WORDS,
        "originals":list(range(27)),"base":base,"births":births,"base_sha256":twins.digest(base),"births_sha256":twins.digest(births),
        "stage_sha256":twins.digest(stage),"starting_stage_sha256":STAGE_HASH,
        "start_birth":START,"registered_cap":CAP,"terminal_birth":terminal,"additional_accepted_births":terminal-START,
        "outcome":outcome,"first_resolution":terminal if outcome=="resolved" else None,
        "first_erasure":terminal if outcome=="erased" else None,"stopping_knot":births[-1],
        "event_knot":births[-1] if outcome!="cap_open" else None,"mask_before_event_or_last_birth":masks(reader.rows[-2]),
        "target_masks_at_start":masks(reader.rows[0]),"target_masks_before":masks(reader.rows[-2]),"target_masks_after":masks(reader.rows[-1]),
        "mask_definition":"0 absent, 1 only holder 0, 2 only holder 1, 3 both. Target order is 0x000affd followed by 0x7ff5002.",
        "target_stage_before_last_birth":snapshot(reader.rows[-2]),"target_stage_at_stop":snapshot(reader.rows[-1]),
        "terminal_knots":len(stage),"terminal_names":max(map(max,stage))+1,
        "new_holder_incidences":incidences,"terminal_exclusions":missing,"target_evidence":registered.path_ref(STATES),
        "raw_offers":registered.path_ref(RAW),"refusal_witnesses":registered.path_ref(REFUSALS),
        "new_counts":trace["counts"],"complete_branch_counts":registered.counts(raw),
        "replayed_before_new_offers":{"rng_origin_after_birth":ORIGIN,"raw_draws":len(known_raw),"accepted_births":START-ORIGIN,
                                      "sealed_history":registered.path_ref(SOURCE),"first_draw_sha256":FIRST_DRAW_HASH,
                                      "following_raw_log_sha256":OLD_LOG_HASH},
        "lawful_prefixes":lawful(base,births),"source_hashes":source_hashes(),
        "reader":"Four exact SAT queries after every accepted birth, with the full original input and signed 126 pinned. Stop inside the successful gate callback before the next raw draw."
    }
    registered.dump(HISTORY,h)
    return verify()


def verify():
    h=registered.get(HISTORY)
    base,initial,old,known=load_history()
    assert h["source_hashes"]==source_hashes() and h["seed"]==SEED and h["holder"]==HOLDER and tuple(h["targets"])==WORDS
    births=tuple(map(tuple,h["births"]))
    assert tuple(map(tuple,h["base"]))==base and births[:START]==old and len(births)==h["terminal_birth"]
    assert h["births_sha256"]==twins.digest(births) and h["stage_sha256"]==twins.digest(base+births)
    log=registered.check_log(h["raw_offers"]); observed=log["rows"]
    assert log["rng_started_after_birth"]==ORIGIN and log["seed"]==SEED and log["raw_offset"]==len(known)
    assert tuple(tuple(r[4]) for r in observed if r[5]=="accepted")==births[START:] and observed[-1][5]=="accepted"
    # Reconstruct each sampled pair, third and repeat through exactly the saved ending draw.
    shadow=registered.Draws(base+initial,SEED)
    all_rows=known+observed
    for r in all_rows:
        if r[5]!="repeat":
            shadow.add(r[1],tuple(r[4]),r[5]=="accepted",r[6])
    assert shadow.raw==all_rows and h["complete_branch_counts"]==registered.counts(all_rows)
    refusals=registered.check_ref(h["refusal_witnesses"])
    assert refusals["source_raw_trace"]==h["raw_offers"]
    assert refusals["independent_word_replay"]==stream_refusals.verify_words(base+old,observed,refusals["refusals"])
    rows=registered.check_ref(h["target_evidence"])["rows"]
    verify_ledger(base,births,rows)
    outcome=event(masks(rows[-1])) or "cap_open"
    assert h["outcome"]==outcome and h["target_masks_before"]==masks(rows[-2]) and h["target_masks_after"]==masks(rows[-1])
    assert h["first_resolution"]==(len(births) if outcome=="resolved" else None)
    assert h["first_erasure"]==(len(births) if outcome=="erased" else None)
    assert h["new_holder_incidences"]==[{"birth":i,"knot":list(k)} for i,k in enumerate(births,1) if i>START and HOLDER in k]
    proof=[prove_missing(base+births,w,bit) for w,ss in zip(WORDS,rows[-1][2],strict=True) for bit,x in enumerate(ss) if x is None]
    assert h["terminal_exclusions"]==proof and h["lawful_prefixes"]["individual_prefixes"]["prefixes_certified"]==len(births)
    return h


def pilot():
    base,initial,born,raw=load_history()
    reader=Read(base+born)
    reader.sat.delete()
    births,log=registered.play(base,initial,SEED,START,raw,lambda i,k:False)
    assert births==born and log==raw
    return {"replayed_accepted":len(born)-ORIGIN,"replayed_raw":len(raw),"stop":START,"masks":masks(reader.rows[0])}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("pilot","run","verify"))
    args=parser.parse_args()
    start=perf_counter()
    if args.mode=="pilot":
        result=pilot()
    else:
        data=run() if args.mode=="run" else verify()
        result={k:data[k] for k in ("outcome","terminal_birth","first_resolution","first_erasure","stopping_knot","target_masks_after")}
        result["history_sha256"]=sha256(HISTORY.read_bytes()).hexdigest()
    print(json.dumps({**result,"elapsed_s":round(perf_counter()-start,3)}),flush=True)
