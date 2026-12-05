"""Continue only the sealed stream for holder 30. A determining birth closes phase one."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

from pysat.solvers import Minisat22

HERE = Path(__file__).resolve().parent
FAMILY = HERE.parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name / "stream"
OLD = "LOWER-AND-REPEAT-20261204-001"
PRIOR_FAMILY = Path(OLD) / (OLD+"-E001_two_tests")
PRIOR = ROOT / "experiments" / PRIOR_FAMILY / "replication"
ARCHIVE = ROOT / "artifacts" / PRIOR_FAMILY / "replication"
sys.path.insert(0,str(PRIOR))
import run as prior
import prospective

registered = prior.registered
files = prior.files
SOURCE_SEAL = "0880501f5ab72b1f157b62edba58d87a89214f80"
SOURCE = ARCHIVE / "followup.json"
SOURCE_SHA = "ab256c6415f8364be2fba11608ec1a1f4cc4f60756ac1da01f58c4f901c61511"
RNG_AT_198 = "09e26f54d13dc8ee3938caa3b5eb39556b17056b71b379ca2d67b22d911867fe"
GATE_AT_198 = "3f958368d6f46c3a5faffb15d353951c4b3f8b7fd8ef62e8cabaa84f55560a07"
ORIGIN, CAP, HOLDER, SEED = 198, 798, 30, 202612040900000
INITIAL = OUT / "pilot.json"
MILESTONE = OUT / "determination.json"
TERMINAL = OUT / "terminal.json"


def seal_paths(commit, paths):
    for p in paths:
        r = str(p.relative_to(ROOT))
        archived = subprocess.check_output(["git","show",f"{commit}:{r}"],cwd=ROOT)
        assert archived == p.read_bytes(), f"Source differs from seal: {r}"


def design(commit):
    declaration = ROOT / "research" / FAMILY.parent.name / "preregistration.md"
    contract = FAMILY / "contract.json"
    seal_paths(commit, (declaration,contract))
    assert registered.get(contract)["status"] == "Frozen"
    return {"commit":commit, "preregistration":registered.path_ref(declaration),"contract":registered.path_ref(contract)}


def inherited():
    assert files.file_hash(SOURCE) == SOURCE_SHA
    h = registered.get(SOURCE)
    base,births = (tuple(map(tuple,h[k])) for k in ("base","births"))
    assert len(base)==33 and len(births)==ORIGIN and h["seed"]==SEED and h["holder"]==HOLDER
    assert files.digest(base+births)==h["stage_sha256"] and h["terminal_birth"]==ORIGIN
    selection=registered.check_ref(h["registered_prefix"])
    trace = registered.check_ref(selection["raw_traces"])["histories"]
    assert len(trace)==1 and trace[0]["seed"]==SEED
    recent=registered.check_log(h["new_offers"])
    raw=trace[0]["rows"]+recent["rows"]
    refs = [SOURCE,*[ROOT/x["file"] for x in (h["registered_prefix"],h["new_offers"],h["refusals"],selection["raw_traces"])]]
    source_readers = (PRIOR/"run.py", Path(registered.__file__), Path(prior.stream_refusals.__file__),
                      prior.previous.prior.old.twins.origin.PREVIOUS/"growth.py",
                      prior.previous.prior.old.twins.origin.PREVIOUS/"gate_words.cpp")
    seal_paths(SOURCE_SEAL, [*refs,*source_readers])
    assert births==tuple(tuple(r[4]) for r in raw if r[5]=="accepted") and len(raw)==753
    refusals=trace[0]["refusals"]+registered.check_ref(h["refusals"])["records"]
    assert len(refusals)==500
    return base,births,raw,refusals,selection


def finished_state(base,births,known_raw,*,compare_refusals=None):
    after=len(births)
    capture_at = 1 if compare_refusals is not None else after+1
    got,raw,refusals,bank=prior.trajectory(base,SEED,after,known_raw,lambda *_:False,capture_at,True)
    assert got==births and raw==known_raw
    if compare_refusals is not None:
        assert refusals==compare_refusals
    state=prior.reconstruct(base,SEED,raw)
    return {"accepted_through":after,"last_raw_draw":len(raw),"seed":SEED,
            "raw_sha256":files.digest(raw),"stage_sha256":files.digest(base+births),"rng_state":state,
            "rng_state_sha256":files.digest(state),"gate_state":bank,"gate_state_sha256":files.digest(bank)}


def restore_198():
    base,births,raw,refusals,selection=inherited()
    first=registered.check_ref(selection["raw_traces"])["histories"][0]["rows"]
    first150=finished_state(base,births[:150],first)
    assert first150["gate_state_sha256"] == selection["selected"]["gate_state_sha256"]
    assert first150["rng_state_sha256"] == selection["selected"]["rng_state_sha256"]
    at_198=finished_state(base,births,raw,compare_refusals=refusals)
    assert at_198["rng_state_sha256"]==RNG_AT_198 and at_198["gate_state_sha256"]==GATE_AT_198
    return base,births,raw,at_198


def pilot():
    import opposition
    started=perf_counter()
    base,prefix,raw,recovered=restore_198()
    elapsed=perf_counter()-started
    mark=perf_counter()
    reader=opposition.Reader(base+prefix, ORIGIN, holder=HOLDER)
    try:
        row=reader.rows[-1]
        assert row["birth"]==198 and not row["determined"]
    finally:
        reader.close()
    read_time=perf_counter()-mark
    result={"source":registered.path_ref(SOURCE),"source_seal":SOURCE_SEAL,"accepted":len(prefix),"raw":len(raw),
            "refusals":registered.counts(raw)["rejected_offers"],"replayed_150_gate_checkpoint":True,
            "recovered_198_rng_and_gate":recovered,"literal_global_read_at_198":row}
    # Save timing only once. Subsequent pilots compare every deterministic observation.
    if not INITIAL.exists():
        registered.dump(INITIAL,{"observations":result,"replay_seconds":round(elapsed,6),"reader_seconds":round(read_time,6)})
    assert registered.get(INITIAL)["observations"]==json.loads(files.encode(result))
    return {"restored":ORIGIN,"raw":len(raw),"replay_seconds":round(elapsed,4),"global_reader_seconds":round(read_time,5)}


def state_satisfies(state,stage,width):
    return state>=0 and state.bit_length()<=width and all(prospective.allows(state,k) for k in stage)


def verify_stages(base,births,start,rows):
    """A second SAT engine and distinct two-copy name allocation check every observed prefix."""
    import opposition
    terminal_width=max(map(max,base+births))+1
    def right(v):
        return v if v<27 else v+terminal_width-27

    stage=list(base+births[:start])
    def copy_laws(law):
        return prospective.clauses((law,tuple(right(v) for v in law)))

    formula=[c for k in stage for c in copy_laws(k)]
    assert [row["birth"] for row in rows]==list(range(start,len(births)+1))
    witnessed=0
    proofs=0
    previous_determined=False
    with Minisat22(bootstrap_with=formula) as twin, Minisat22(bootstrap_with=prospective.clauses(stage)) as single:
        for pos,row in enumerate(rows):
            if pos:
                k=births[row["birth"]-1]
                stage.append(k)
                for c in copy_laws(k):
                    twin.add_clause(c)
                for c in prospective.clauses((k,)):
                    single.add_clause(c)
            width=max(map(max,stage))+1
            assert row["width"]==width and row["stage_sha256"]==files.digest(stage)
            opposing=bool(twin.solve(assumptions=[-HOLDER-1,right(HOLDER)+1]))
            assert opposing != row["determined"] and not (previous_determined and opposing)
            first_unsat=row["determined"] and not previous_determined
            previous_determined=row["determined"]
            if opposing:
                left,right_state=(int(s,16) for s in row["twin_states_hex"])
                assert (left^right_state) & prospective.ORIGINAL_MASK == 0
                assert (left>>HOLDER)&1==0 and (right_state>>HOLDER)&1==1
                assert state_satisfies(left,stage,width) and state_satisfies(right_state,stage,width)
                witnessed+=1
            else:
                assert row["twin_states_hex"] is None
            if first_unsat:
                assert opposition.replay_proof(stage,row["unsat_proof"],holder=HOLDER)
                proofs+=1
            else:
                assert row["unsat_proof"] is None
            assert len(row["single_states_hex"])==2
            for sign,encoded in enumerate(row["single_states_hex"]):
                assert single.solve(assumptions=[prospective.literal(HOLDER,sign)])
                state=int(encoded,16)
                assert (state>>HOLDER)&1==sign and state_satisfies(state,stage,width)
    return {"stages":len(rows),"opposing_pairs_checked":witnessed,"separate_signed_queries":2*len(rows),"verified_twin_unsat_proofs":proofs,
            "twin_rechecks":len(rows),"separate_full_models_checked":2*len(rows)}


def incidence_rows(raw,determined):
    return [{"birth":r[1],"raw_draw":r[0],"held_pair":r[2],"third":r[3],"knot":r[4],"gate_reason":r[6],
             "strictly_after_determination":determined is not None and r[1]>determined}
            for r in raw if r[5]=="accepted" and r[1]>ORIGIN and HOLDER in r[4]]


def record_phase(name,base,births,known_prefix,known_raw,raw,refused,rows,design_ref,determined,use,
                 prior_record,reason):
    start,end=len(known_prefix),len(births)
    assert births[:start]==known_prefix and raw[:len(known_raw)]==known_raw
    assert ORIGIN<=start<end<=CAP
    new=registered.compact_log(SEED,0,known_raw,start,raw)
    trace_path=OUT/(name+"_offers.json.gz")
    rejected_path=OUT/(name+"_refusals.json.gz")
    readings_path=OUT/(name+"_readings.json.gz")
    registered.dump(trace_path,new)
    checked=prior.stream_refusals.verify_words(base+known_prefix,new["rows"],refused)
    registered.dump(rejected_path,{"raw_source":registered.path_ref(trace_path),"records":refused,"independent_word_checks":checked})
    independent=verify_stages(base,births,start,rows)
    registered.dump(readings_path,{"holder":HOLDER,"originals":list(range(27)),
                                  "checks":independent,"rows":rows})
    state=finished_state(base,births,raw)
    incidences=incidence_rows(raw,determined)
    uses=[row for row in incidences if row["strictly_after_determination"]]
    assert use==(uses[0]["birth"] if uses else None) and len(uses)<=1
    return {"phase":name,"reason":reason,"seed":SEED,"holder":HOLDER,"originals":list(range(27)),
            "base":base,"births":births,"stage_sha256":files.digest(base+births),
            "starting_accepted_birth":ORIGIN,"phase_start":start,"current_accepted_birth":end,"terminal_birth":end,
            "cap":CAP,"additional_accepted_births":end-ORIGIN,"determined_at":determined,"use":use,
            "determining_knot":births[determined-1] if determined is not None else None,
            "use_knot":births[use-1] if use is not None else None,"holder_incidences":incidences,
            "phase_counts":new["counts"],"complete_seed_counts":registered.counts(raw),
            "rng_and_gate":state,"pilot":registered.path_ref(INITIAL),"design":design_ref,
            "prior_record":prior_record,"inherited_history":registered.path_ref(SOURCE),"inherited_history_seal":SOURCE_SEAL,
            "phase_trace":registered.path_ref(trace_path),"phase_refusals":registered.path_ref(rejected_path),
            "phase_readings":registered.path_ref(readings_path),
            "all_accepted_prefix_gates_and_sponsors":prior.previous.lawful(base,births),
            "new_source_sha256":{str(p.relative_to(ROOT)):files.file_hash(p) for p in (HERE/"chronology.py",HERE/"opposition.py")}}


def phase_one(frozen):
    import opposition
    frozen_ref=design(frozen)
    base,prefix,known,recovered=restore_198()
    assert files.digest(registered.get(INITIAL)["observations"]["recovered_198_rng_and_gate"])==files.digest(recovered)
    reader=opposition.Reader(base+prefix,ORIGIN,holder=HOLDER)
    try:
        def check(birth,knot):
            if birth<=ORIGIN:
                assert knot==prefix[birth-1]
                return False
            reader.append(birth,knot)
            return reader.rows[-1]["determined"]
        births,raw,refused,_=prior.trajectory(base,SEED,CAP,known,check,ORIGIN+1)
    finally:
        reader.close()
    found=reader.rows[-1]["determined"]
    assert not any(row["determined"] for row in reader.rows[:-1])
    end=len(births)
    assert found or end==CAP
    detected=end if found else None
    record=record_phase("phase1",base,births,prefix,known,raw,refused,reader.rows,frozen_ref,detected,None,
                        registered.path_ref(SOURCE),"first_global_determination" if found else "cap_open")
    if not found:
        remaining=opposition.residual(base+births,holder=HOLDER)
        residual_path=OUT/"cap_residual.json.gz"
        registered.dump(residual_path,remaining)
        record["residual"]=registered.path_ref(residual_path)
    out=MILESTONE if found else TERMINAL
    registered.dump(out,record)
    return record,out


def phase_two(frozen,seal):
    import opposition
    assert seal
    frozen_ref=design(frozen)
    seal_paths(seal,(MILESTONE,))
    first=registered.get(MILESTONE)
    assert first["reason"]=="first_global_determination" and first["design"]==frozen_ref
    base,prior_born,prior_raw,_=restore_198()
    phase1=registered.check_log(first["phase_trace"])
    known=prior_raw+phase1["rows"]
    prefix=tuple(map(tuple,first["births"]))
    determined=first["determined_at"]
    assert prefix[:ORIGIN]==prior_born and len(prefix)==determined<=CAP
    assert files.digest(finished_state(base,prefix,known))==files.digest(first["rng_and_gate"])
    if determined==CAP:
        terminal=dict(first,reason="cap_at_determination",determination_seal=seal)
        registered.dump(TERMINAL,terminal)
        return terminal,TERMINAL
    reader=opposition.Reader(base+prefix,determined,holder=HOLDER)
    assert reader.rows[0]["determined"]
    try:
        def check(birth,knot):
            if birth<=determined:
                assert knot==prefix[birth-1]
                return False
            reader.append(birth,knot)
            assert reader.rows[-1]["determined"]
            return HOLDER in knot
        births,raw,refused,_=prior.trajectory(base,SEED,CAP,known,check,determined+1)
    finally:
        reader.close()
    use=len(births) if HOLDER in births[-1] else None
    assert use is not None or len(births)==CAP
    rec=record_phase("phase2",base,births,prefix,known,raw,refused,reader.rows,frozen_ref,determined,use,
                     registered.path_ref(MILESTONE),"first_strictly_later_use" if use else "cap_no_later_use")
    rec["determination_seal"]=seal
    registered.dump(TERMINAL,rec)
    return rec,TERMINAL


def verify_record(path):
    rec=registered.get(path)
    base,prior_born,prior_raw,_=restore_198()
    births=tuple(map(tuple,rec["births"]))
    assert tuple(map(tuple,rec["base"]))==base and births[:ORIGIN]==prior_born
    known=prior_raw
    if rec["phase"]=="phase2":
        mark=registered.check_ref(rec["prior_record"])
        known=known+registered.check_log(mark["phase_trace"])["rows"]
    trace=registered.check_log(rec["phase_trace"])
    raw=known+trace["rows"]
    assert tuple(tuple(row[4]) for row in raw if row[5]=="accepted")==births
    assert files.digest(finished_state(base,births,raw))==files.digest(rec["rng_and_gate"])
    assert incidence_rows(raw,rec["determined_at"])==rec["holder_incidences"]
    start=rec["phase_start"]
    saved=registered.check_ref(rec["phase_readings"])
    assert verify_stages(base,births,start,saved["rows"])==saved["checks"]
    refuse=registered.check_ref(rec["phase_refusals"])
    assert prior.stream_refusals.verify_words(base+births[:start],trace["rows"],refuse["records"])==refuse["independent_word_checks"]
    assert rec["complete_seed_counts"]==registered.counts(raw) and rec["phase_counts"]==trace["counts"]
    assert files.digest(base+births)==rec["stage_sha256"] and rec["terminal_birth"]==len(births)
    return rec,path


def brief(rec,path):
    return {"reason":rec["reason"],"birth":rec["terminal_birth"],"determined_at":rec["determined_at"],
            "use":rec["use"],"phase_counts":rec["phase_counts"],"record_sha256":files.file_hash(path),
            "held_incidences":len(rec["holder_incidences"]),"record":str(path.relative_to(ROOT))}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("pilot","phase1","phase2","verify"))
    parser.add_argument("--frozen")
    parser.add_argument("--determination-seal")
    args=parser.parse_args()
    ts=perf_counter()
    if args.mode=="pilot":
        output=pilot()
    else:
        if args.mode=="verify":
            item=verify_record(TERMINAL if TERMINAL.exists() else MILESTONE)
        elif args.mode=="phase1":
            item=phase_one(args.frozen)
        else:
            item=phase_two(args.frozen,args.determination_seal)
        output=brief(*item)
    print(json.dumps({**output,"seconds":round(perf_counter()-ts,5)}),flush=True)
