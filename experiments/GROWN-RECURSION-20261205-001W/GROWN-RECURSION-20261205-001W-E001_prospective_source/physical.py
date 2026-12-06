"""Bind one continuation to the native newest-pair cursor already closed at 51."""

from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import gzip
import json
import os
from pathlib import Path
import random
import re
import resource
from subprocess import check_output
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
Q = "GROWN-RECURSION-20261205-001Q"
S = "GROWN-RECURSION-20261205-001S"
Q_PATH = Path(Q, f"{Q}-E001_weighting")
Q_DONOR = "6b95f14a5cb0f56db8aac657922b59f1aa87fc54"
Q_SCIENCE = "2d11030c737fedd7bcc529e6d5dadfc38cc32cd3"
Q_NATIVE = "2e89e9e18e8031ff2afbcb87a1e458f036534823"
S_SCIENCE = "ffdae486c04f5b8b6cdf3e39601a42519321ee1e"
Q_SOURCE = Path("artifacts") / Q_PATH / "streams/group-3/newest_pair"
Q_BASE = Path("artifacts") / Q_PATH / "donors/group-3.json"
S_SOURCE = Path("research") / S / "independent/source_only_result.json.gz"
MARK, START, RAW, CAP = 41, 51, 108, 88
AXES, WORDS, HOLDER, INTRO, LOWER = (27,29,31,32), ("0001","1110"), 32, 38, (2,11,22)


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def budget():
    soft,hard = resource.getrlimit(resource.RLIMIT_AS)
    resource.setrlimit(resource.RLIMIT_AS,(min(v for v in (soft,hard,3*1024**3) if v>=0),hard))
    allowed = os.sched_getaffinity(0)
    os.sched_setaffinity(0,{min(allowed)})


def sealed(seal,path):
    require(re.fullmatch("[0-9a-f]{40}",seal or "") is not None, "A full Git seal is required")
    raw = check_output(["git","show",f"{seal}:{path.as_posix()}"],cwd=ROOT)
    return raw,{"seal":seal,"path":path.as_posix(),"sha256":sha256(raw).hexdigest()}


def read(seal,path):
    raw,ref = sealed(seal,path)
    return json.loads(gzip.decompress(raw) if path.suffix==".gz" else raw),ref


def load(seal,path,label):
    raw,_ = sealed(seal,path)
    absolute = ROOT/path
    require(absolute.read_bytes()==raw,f"Inherited code differs from its seal at {path}")
    spec = spec_from_file_location(label,absolute)
    result = module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


@cache
def native():
    return load(Q_NATIVE,Path("experiments")/Q_PATH/"physical.py","w_q_native")


def engine():
    return native().registered()


def digest(value):
    return engine().digest(value)


def roster(value):
    return tuple(map(tuple,value))


def plain(value):
    return json.loads(json.dumps(value))


@cache
def fixed():
    donor,donor_ref = read(Q_DONOR,Q_BASE)
    tape,tape_ref = read(Q_SCIENCE,Q_SOURCE/"use.json")
    stop,stop_ref = read(Q_SCIENCE,Q_SOURCE/"stop.json")
    science,science_ref = read(S_SCIENCE,S_SOURCE)
    evidence = science["evidence"]
    sole, = evidence["payable_first_role_choices"]
    require((sole["group"],sole["arm"],sole["birth"],tuple(sole["axes"]),tuple(sole["words"]),sole["holder"],sole["holder_birth"],tuple(sole["lower"]))
            == (3,"newest_pair",MARK,AXES,WORDS,HOLDER,INTRO,LOWER) and sole["prior_alternates"]==[],
            "The independently certified S source or its ancestry changed")
    issued, = [row for row in evidence["sources"] if row["group"]==3 and row["arm"]=="newest_pair"
                and row["mark"]["birth"]==MARK and tuple(row["mark"]["axes"])==AXES]
    role, = [row for row in issued["comparison"] if row["holder"]==HOLDER and row["birth"]==INTRO]
    lower, = [row for row in role["lower_options"] if tuple(row["lower"])==LOWER and row["status"]=="paid_first_mark_no_later_claim"]
    base,births = roster(donor["base"]),roster(tape["births"])
    stage = base+births
    events = tape["accepted_events"]
    checkpoint = tape["checkpoint"]
    require(native().checked_donor(donor,tape["authority"])==base and stop["authority"]==tape["authority"]
            and stop["lower_donor_seal"]==Q_DONOR and tape["donor_sha256"]==stop["donor_sha256"]==digest(donor)
            and tape["seed"]==stop["authority"]["upper_seed"] and digest(base)==donor["base_sha256"]==tape["whole_source_stage"]
            and tape["arm"]==stop["arm"]=="newest_pair" and tape["authority"]["group"]==stop["group"]==3
            and len(events)==len(births)==checkpoint["at_birth"]==tape["terminal_birth"]==stop["accepted_births"]==START
            and len(tape["raw"])==checkpoint["at_raw_draw"]==stop["raw_offers"]==RAW
            and tape["raw_sha256"]==digest(tape["raw"]) and tape["stage_sha256"]==stop["stage_sha256"]==digest(stage)
            and stop["stop"]["status"]=="irreversible" and stop["stop"]["birth"]==START,
            "The saved lower, native seed, physical trace or stopping clock differs from sealed Q")
    require(issued["mark"]["actual"]["stage_sha256"]==events[MARK-1]["stage_sha256"]==digest(base+births[:MARK])
            and events[INTRO-1]==role["actual_J"] and base[lower["lower_index"]]==LOWER,
            "The S source certificate names a different physically written knot")
    require(digest(checkpoint["rng_state"])==checkpoint["rng_state_sha256"]
            and digest(checkpoint["gate_bank"])==checkpoint["gate_bank_sha256"],"Saved native proposal or gate cursor changed")
    return {"base":base,"births":births,"stage":stage,"events":events,"tape":tape,"stop":stop,
            "source":issued["mark"],"role":role,"lower":lower,
            "references":{"Q_donor":donor_ref,"Q_physical":tape_ref,"Q_stop":stop_ref,"S_source_independent":science_ref}}


def bank_state(bank):
    return {"bit_generator":bank.rng.bit_generator.state,"last_repaired_stage_length":bank.prefix,
            "witness_array_shape":list(bank.states.shape),"witness_array_dtype":str(bank.states.dtype),
            "witness_array_sha256":sha256(bank.states.tobytes(order="C")).hexdigest()}


def independent_raw(stage,checkpoint,rows,final):
    """Reconstruct the same raw mixture choices with an ordinary Python RNG."""
    native_rng = random.Random(0)
    version, content, gauss = checkpoint["rng_state"]
    native_rng.setstate((version,tuple(content),gauss))
    laws = set(stage)
    pairs = sorted({pair for law in laws for pair in combinations(law,2)})
    width,age = 1+max(map(max,laws)),checkpoint["at_birth"]
    incident_draws = 0
    for no,row in enumerate(rows,checkpoint["at_raw_draw"]+1):
        index,birth,pair,third,knot,verdict,reason = row
        pool = pairs
        if width>27 and native_rng.random()<0.5:
            incident_draws += 1
            pool = [p for p in pairs if width-1 in p]
        offered = pool[native_rng.randrange(len(pool))]
        x = native_rng.randrange(width) if native_rng.random()<0.9 else width
        t = tuple(sorted((*offered,x)))
        require((index,birth,pair,third,knot)==(no,age+1,list(offered),x,list(t)),"A raw proposal differs on independent restoration")
        repeat = x in offered or t in laws
        require((verdict=="repeat")==repeat and (reason is None)==repeat, "A repeat was not recorded on the actual unchanged roster")
        if verdict=="accepted":
            laws.add(t)
            pairs = sorted(set(pairs)|set(combinations(t,2)))
            width = max(width,t[-1]+1)
            age += 1
    require(age==final["at_birth"] and checkpoint["at_raw_draw"]+len(rows)==final["at_raw_draw"]
            and digest(native_rng.getstate())==final["rng_state_sha256"], "Independent weighted proposal cursor differs")
    return {"raw_offers":len(rows),"checked_births":age-checkpoint["at_birth"],"newest_component_offers":incident_draws,
            "terminal_rng_sha256":final["rng_state_sha256"]}


def checked_extension(base,previous,cap,observer):
    """Verify both native cursors before the first raw proposal in this segment."""
    upper = engine().upper_engine()
    seed,start = previous["seed"],previous["terminal_birth"]
    checkpoint = previous["checkpoint"]
    prior_stage = base+roster(previous["births"])
    require(MARK<=start<cap<=CAP and digest(prior_stage)==previous["stage_sha256"],"Continuation changes the fixed stage or cap")
    boundary = []
    walk = upper.walk

    def checked_walk(given,original_seed,ceiling,births,raw,callback):
        require(given==base and original_seed==seed and ceiling==cap and len(births)==start and raw==previous["raw"],
                "The weighted generator changed the seed-local origin")
        # Q has already selected its newest-pair RNG constructor. This hook
        # only checks its cursor and checker bank, then delegates the draw.
        with upper.prior.inspect_bank() as banks:
            module = upper.registered.old.load_growth()
            held = module.Held

            class CheckedHeld(held):
                def draw(self,weighting,old_third,rng):
                    if not boundary and len(self.knots)>=len(prior_stage):
                        require(tuple(self.knots)==prior_stage and len(banks)==1 and weighting=="pair" and old_third==0.9
                                and isinstance(rng,native().NewestPairRandom) and digest(rng.getstate())==checkpoint["rng_state_sha256"]
                                and bank_state(banks[0])==checkpoint["gate_bank"],
                                "The live newest-pair proposal or gate cursor differs before the next raw draw")
                        boundary.append({"birth":start,"closed_raw":len(raw),"next_raw":len(raw)+1,
                                         "stage_sha256":digest(prior_stage),"rng_sha256":checkpoint["rng_state_sha256"],
                                         "gate_sha256":checkpoint["gate_bank_sha256"]})
                    return super().draw(weighting,old_third,rng)

            module.Held = CheckedHeld
            try:
                return walk(given,original_seed,ceiling,births,raw,callback)
            finally:
                module.Held = held

    upper.walk = checked_walk
    try:
        result = native().stream("newest_pair",base,seed,cap,observer,previous=previous)
    finally:
        upper.walk = walk
    require(len(boundary)==1 and result["raw"][:len(previous["raw"])]==previous["raw"]
            and result["accepted_events"][:start]==previous["accepted_events"], "Original raw prefix changed on continuation")
    new = result["raw"][len(previous["raw"]):]
    proof = independent_raw(prior_stage,checkpoint,new,result["checkpoint"])
    return {**result,"native_boundary":boundary[0],"independent_raw_replay":proof,"resumed_from_sha256":digest(previous)}


def calibrate():
    """Reconstruct and resume only the closed b41-to-51 part of the original stream."""
    budget()
    t = perf_counter()
    case = fixed()
    old = case["tape"]
    early = native().stream("newest_pair",case["base"],old["seed"],MARK,lambda *_,**__:None)
    require(early["accepted_events"]==old["accepted_events"][:MARK] and early["raw"]==old["raw"][:87],
            "Bounded regeneration differs before the marked birth")

    def accepted(age,law,stage,*,offer):
        require(offer==old["accepted_events"][age-1], "An archived accepted event differs after the b41 checkpoint")
        return old["decision"] if age==START else None

    later = checked_extension(case["base"],early,START,accepted)
    keys = ("seed","stage_sha256","raw_sha256","raw","refusals","accepted_events","checkpoint","decision")
    require(all(plain(later[k])==old[k] for k in keys), "The bounded native replay does not give the actual b51 cursors")
    return {"references":case["references"],"mark":early["stage_sha256"],"cursor_at_51":old["checkpoint"],
            "verified_inside_archive":later["native_boundary"],"replayed_segment":later["independent_raw_replay"],
            "next_native_raw":RAW+1,"original_terminal_stage_sha256":old["stage_sha256"],
            "new_draws":0,"seconds":perf_counter()-t}
