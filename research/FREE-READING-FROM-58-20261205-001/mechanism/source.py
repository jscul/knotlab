"""Check the 44-only state changes and the two reinstatements at the sealed 58 source."""

import argparse
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import subprocess

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SEAL = "cbc4bea80e9ab4d0e4f4deaca4ac8e6234efa93d"
PRIOR = "ONE-READING-AFTER-46-20261205-001"
OLD = "FREE-FROM-BIRTH-24-20261205-001"
LOWER = "FROM-UNSELECTED-LAYERS-20261205-001"
Q, R = (3,4,18,25), (3,4,44,25)
SIGNS = ("0110","1001")
G = 44
STAGE = "712d99bc2925968fca1e04cba39224b4024c3158a4975f31645f1df57c70f00f"


def fetch(path, refs):
    raw = subprocess.check_output(["git","show",f"{SEAL}:{path}"],cwd=ROOT)
    refs[str(path)] = {"revision":SEAL, "sha256":sha256(raw).hexdigest()}
    return raw


def helpers(refs):
    path = Path("research/FREE-TWO-GENERATION-20261205-001/calibration/source.py")
    if fetch(path, refs) != (ROOT/path).read_bytes():
        raise ValueError("The validated signed-state helper differs from its seal")
    spec = spec_from_file_location("signed_states",ROOT/path)
    a = module_from_spec(spec)
    spec.loader.exec_module(a)
    return a


def history(a, refs):
    def artifact(study, path):
        return json.loads(fetch(f"artifacts/{study}/{study}-E001_free/{path}",refs))
    status = json.loads(fetch(f"research/{PRIOR}/source58/result.json",refs))["evidence"]
    base = tuple(map(tuple,artifact(LOWER,"donors/group-2.json")["base"]))
    older = artifact(LOWER,"formation/group-2.json")["births"]
    tape = artifact(OLD,"streams/stream-6/N.json")
    births = tuple(map(tuple,older+tape["births"][:93-len(older)]))
    a.require(status["source"]["stage_sha256"] == STAGE == a.digest(base+births[:58])
              and status["archived_later_births"] == status["all_paid_later_births"] == 35
              and len(base) == 34 and len(older)==24 and len(births)==93 and tape["group"]==6,
              "Saved source or historical legal continuation changed")
    a.require(all(event["stage_sha256"] == a.digest(base+births[:event["birth"]])
                  for event in tape["accepted_events"][:93-len(older)])
              and [(i,k) for i,k in enumerate(births[:58],1) if G in k] == [(56,(6,20,G)),(58,(6,15,G))],
              "The physical prefix or introducing and source laws differ")
    return base,births


def cut_stages(base,births):
    full = base+births
    def omit(i):
        return full[:i]+full[i+1:]
    return {"intact":full,"immediate":omit(len(base)+57),"D":omit(13),"J":omit(len(base)+19)}


def flip_check(a,stage,receiving,axis,sign):
    """Every shared receiving knot away from 44 is already satisfied by the source state."""
    units = a.pins(axis,sign)
    members = set(stage)
    relevant = [k for k in receiving if G in k or k not in members]
    flip_clauses = a.flipped_cnf(a.cnf(relevant),(G,))
    cohort = a.projected(stage,units)
    paired = a.projected(stage,units,flip_clauses)
    defects = {}
    with Minisat22(bootstrap_with=a.cnf(stage)) as solver:
        for law in relevant:
            for bad in (0,1):
                bits = "".join(str(bad ^ (name==G)) for name in law)
                state = a.state(solver,units+a.pins(law,bits),stage)
                if state is not None:
                    mate = state ^ (1<<G)
                    a.require(not a.valid(mate,receiving) and a.word(mate,law)==str(bad)*3,
                              "Claimed failed state flip is admissible")
                    defects[" ".join(map(str,law))] = {"source_state":hex(state),"flipped":hex(mate),
                                                        "original":hex(state&a.ORIGINAL_MASK)}
                    break
    sample = None
    for u, state in sorted(paired.items()):
        mate = state^(1<<G)
        a.require(a.valid(mate,receiving) and (mate&a.ORIGINAL_MASK)==u and a.word(state,axis)==sign,
                  "The two real states fail a literal requirement")
        if sample is None:
            sample={"original":hex(u),"source_state":hex(state),"flipped_state":hex(mate),
                    "source_6_15_20_44":a.word(state,(6,15,20,G)),"flipped_6_15_20_44":a.word(mate,(6,15,20,G))}
    return {"originals":list(map(hex,sorted(cohort))),"originals_with_a_full_44_only_mate":list(map(hex,sorted(paired))),
            "every_full_state_has_a_mate":bool(cohort) and not defects,"defect_by_receiving_law":defects,"example":sample}


def source_opportunities(a,stages):
    out = {}
    for name in ("immediate","D","J"):
        own = stages[name]
        with Minisat22(bootstrap_with=a.cnf(own)) as solver:
            cell = {}
            for w in SIGNS:
                reads = {}
                users = a.projected(own,a.pins(R,w))
                for q in a.WORDS:
                    u = a.projected(own,a.pins(R,w)+a.pins(Q,q))
                    if u:
                        reads[q] = {hex(v):hex(s) for v,s in sorted(u.items())}
                expected = w if name!="immediate" else a.sibling(w,2)
                a.require(set(reads)=={expected} and set(map(hex,users))==set(reads[expected]),"Unexpected R/Q sign")
                # These three are original distinctions. Membership therefore fixes them on every completion.
                cc = sorted({a.word(v,(6,15,20)) for v in users})
                required = "110" if name=="immediate" else "011"
                a.require(cc == [required if w==SIGNS[0] else a.complement(required)],"Old ports differ")
                tests = []
                for slot in (0,1,3):
                    axes = tuple(n for j,n in enumerate(R) if j!=slot)
                    bits = "".join(b for j,b in enumerate(w) if j!=slot)
                    retained = a.pins(axes,bits)
                    by_value = {}
                    for qbad in (False,True):
                        for rbad in (False,True):
                            # The retained original names and 44 select just one of the complementary source signs.
                            tests_q = [q for q in a.WORDS if (q in SIGNS)==qbad]
                            tests_r = [r for r in a.WORDS if (r in SIGNS)==rbad]
                            found = None
                            for q in tests_q:
                                for r in tests_r:
                                    found = a.state(solver,retained+a.pins(Q,q)+a.pins(R,r),own)
                                    if found is not None:
                                        break
                                if found is not None:
                                    break
                            by_value[f"{int(qbad)}{int(rbad)}"] = None if found is None else hex(found)
                    if name in ("D","J"):
                        a.require(by_value["01"] is None and by_value["10"] is None and by_value["11"] is not None,
                                  "A source-compatible old sector distinguishes the two interventions")
                    else:
                        a.require(by_value["10"] is None and by_value["11"] is None and by_value["01"] is not None,
                                  "The omission of 58 admitted a forbidden original Q")
                    tests.append({"slot":slot,"visible_old_names":axes,"visible_bits":bits,
                                  "exists_by_Q_forbidden_R_forbidden":by_value})
                cell[w] = {"complete_originals_on_missing_R":list(map(hex,sorted(users))),
                           "feasible_Q_on_missing_R":reads,"forced_6_15_20":cc[0],"slot_checks":tests}
            out[name]=cell
    for w in SIGNS:
        cohorts = [set(out[n][w]["complete_originals_on_missing_R"]) for n in ("immediate","D","J")]
        a.require([len(c) for c in cohorts]==[12,1,2] and all(not (cohorts[i]&cohorts[j])
                  for i,j in ((0,1),(0,2),(1,2))),"Mixed up distinct sets of original inputs")
    return out


def run():
    refs = {}
    a = helpers(refs)
    base,births = history(a, refs)
    source = source_opportunities(a,cut_stages(base,births[:58]))
    timeline = []
    first = {}
    for b in range(58,94):
        stages = cut_stages(base,births[:b])
        sides = {}
        for arm in ("immediate","D","J"):
            rows = stages[arm]
            dest = stages["intact"] if arm=="immediate" else rows
            axes = R if arm=="immediate" else Q
            sides[arm]={w:flip_check(a,rows,dest,axes,w) for w in SIGNS}
            lo,hi = [sides[arm][w] for w in SIGNS]
            for key in ("originals","originals_with_a_full_44_only_mate"):
                a.require({int(u,16)^a.ORIGINAL_MASK for u in lo[key]} == {int(u,16) for u in hi[key]},
                          "Full-state transport cohorts disagree across signs")
            a.require(set(lo["defect_by_receiving_law"])==set(hi["defect_by_receiving_law"]),
                      "Complemented 44 defects disagree")
            if lo["defect_by_receiving_law"]:
                first.setdefault(arm,b)
        timeline.append({"birth":b,"knot":births[b-1],"arms":sides})
    a.require(all(cell["every_full_state_has_a_mate"] for side in timeline[0]["arms"].values()
                  for cell in side.values()),"A full-state flip already fails at the source")
    return {"source_birth":58,"source_digest":STAGE,"historical_paid_interval":[59,93],"R":R,"Q":Q,
            "signed_source":source,"full_state_flip_by_historical_prefix":timeline,"first_historical_flip_defect":first,
            "historical_44_incidences":[(i,k) for i,k in enumerate(births,1) if G in k],
            "refs":refs,"new_proposals":0}


if __name__=="__main__":
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument("--write",action="store_true",help="Create or verify the exact deterministic receipt")
    options=args.parse_args()
    raw=(json.dumps(run(),separators=(",",":"),sort_keys=True)+"\n").encode()
    if options.write:
        p=HERE/"source.json"
        if p.exists():
            if p.read_bytes()!=raw:
                raise ValueError("The saved signed receipt differs")
        else:
            with p.open("xb") as f:
                f.write(raw)
    print(f"Source and historical 44-flip SHA-256 {sha256(raw).hexdigest()}")
