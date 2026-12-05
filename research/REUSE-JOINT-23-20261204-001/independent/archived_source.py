"""Open only the immutable paired-choice source at birth 23."""

from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

from pysat.solvers import Glucose4


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ISSUED="REPEAT-FREE-USE-20261204-001"
REVIEW=ROOT/"research"/ISSUED/"independent"
sys.path.insert(0,str(REVIEW))
from chronology import check_raw_trace
from starting_layer import ORIGINALS, ORIGINAL_MASK, admitted, clauses, exact, git_bytes, names, pins, require, satisfying_state
sys.path.pop(0)


SOURCE_SEAL="8e7b0dc56a014e5ccb82543681983cabec91cb13"
OLD_FAMILY=ROOT/"artifacts"/ISSUED/(ISSUED+"-E001_independent_history")
OLD_CANDIDATE="f64ce5cf9f797b5dd715574153d6311f015de08d00aa58a26061879f948b42f6"
ORIGINAL_PINS=(3,6,22)
SOURCE_HOLDER=30
PAIR=(5,24)
SOURCE_BIRTH=23
LOWER_INDEX=13
START_SEED=202612041100000
ANCHORS=((0x000d1f7,1),(0x7ff2e08,0))
TWO=tuple("".join(w) for w in product("01",repeat=2))


def read(path,revision,digest=None):
    import gzip
    payload=git_bytes(path,revision,digest)
    return json.loads(gzip.decompress(payload) if path.suffix==".gz" else payload)


def linked(ref,revision):
    return read(ROOT/(ref.get("path") or ref["file"]),revision,ref["sha256"])


def original_source():
    selected=read(OLD_FAMILY/"readings/candidates"/f"{OLD_CANDIDATE}.json",SOURCE_SEAL,OLD_CANDIDATE)
    summary=read(OLD_FAMILY/"result.json",SOURCE_SEAL)
    path=OLD_FAMILY/"growth/history.json"
    history=read(path,SOURCE_SEAL,summary["sha256"][str(path.relative_to(ROOT))])
    base,births=(exact.raw_knots(history[k]) for k in ("base","births"))
    require(selected["use"]==history["terminal_birth"]==len(births)==SOURCE_BIRTH and len(base)==32
            and history["seed"]==START_SEED and exact.raw_knots(selected["base"])==base and exact.raw_knots(selected["births"])==births
            and tuple(zip(selected["anchors"],selected["licensed_signs"]))==ANCHORS and tuple(selected["support"])==ORIGINAL_PINS
            and base[LOWER_INDEX]==(3,14,22) and births[1]==(6,14,25) and births[20]==(3,25,30)
            and births[22]==(5,24,30) and selected["qualifying_raw_cut_indices"]==[LOWER_INDEX]
            and selected["use_offer"]["raw_draw"]==52,"The source fixes a different accepted history, pair, pin bin or lower knot")
    offers=linked(history["raw_trace"],SOURCE_SEAL)
    refusals=linked(history["refusals"],SOURCE_SEAL)["records"]
    trace=offers["rows"]
    replay=check_raw_trace(base,births,START_SEED,trace,refusals)
    require(replay["raw_clock"]==len(trace)==52 and replay["rng_state_sha256"]==history["checkpoint_state"]["rng_state_sha256"]
            and replay["raw_trace_digest"]==history["raw_sha256"],"The actual upper RNG is not at the frozen birth-23 stop")
    return base,births,trace,refusals,{"source_seal":SOURCE_SEAL,"candidate_sha256":OLD_CANDIDATE,"birth_23_stage_sha256":exact.stamp(base+births),
                                           "source_accepted_clock":SOURCE_BIRTH,"source_raw_clock":len(trace),"rng_restore":replay}


def stable_bin(stage,axes,detailed=False):
    """Read without pinning any holder or either value of the old pair."""
    scope=set(names(stage))
    require(set(axes)<=scope and set(axes).isdisjoint(ORIGINAL_PINS),"A measured choice is missing or already supplied by the original pins")
    roster=tuple(clauses(stage))
    out=[]
    with Glucose4(bootstrap_with=roster) as sat:
        for a,t in ANCHORS:
            word=exact.as_word(a,ORIGINAL_PINS)
            fixed=pins(ORIGINAL_PINS,word)
            present={}
            for row in product("01",repeat=len(axes)):
                reading="".join(row)
                if not sat.solve(assumptions=fixed+pins(axes,reading)):
                    continue
                state=satisfying_state(sat)
                require(all(admitted(state,k) for k in stage) and exact.as_word(state,axes)==reading
                        and exact.as_word(state,ORIGINAL_PINS)==word,"A finite table witness changes a lower law, output or fixed pin")
                present[reading]=hex(state) if detailed else None
            out.append({"anchor":hex(a),"pins":word,"source_sign":t,"words":list(present),"states":present if detailed else None})
    require(out[0]["words"]==sorted(w.translate(str.maketrans("01","10")) for w in out[1]["words"]),"The two fixed source bins do not complement")
    return out


def known_joint_choice(base,births):
    before=stable_bin(base+births[:-1],PAIR+(SOURCE_HOLDER,),detailed=True)
    after=stable_bin(base+births,PAIR+(SOURCE_HOLDER,),detailed=True)
    for left,right,(_,t) in zip(before,after,ANCHORS,strict=True):
        require(left["words"]==[w+str(t) for w in TWO] and right["words"]==[w+str(t) for w in TWO if w!=str(t)*2]
                and all({w[i] for w in right["words"]}=={"0","1"} for i in (0,1)),"Recovered archived source has a different pair gap or an already fixed partner")
    return {"axes":PAIR+(SOURCE_HOLDER,),"birth_22":before,"birth_23":after}
