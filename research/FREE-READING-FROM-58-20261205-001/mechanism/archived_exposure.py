"""Read coexistence and a full-state 44 flip on the closed birth-58 continuation."""

import argparse
from collections import Counter
from contextlib import ExitStack
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from pysat.solvers import Glucose4


ROOT = Path(__file__).resolve().parents[3]
CALIBRATION = "research/ONE-READING-AFTER-46-20261205-001/source58"
CALIBRATION_SEAL = "7ce685742e6a3521aa512fc156dca6f5d3f2cdfe"
SOURCE, LAST, HELD = 58, 93, 44
R, Q, SIGNS = (3,4,44,25), (3,4,18,25), ("0110","1001")
FLIP = str.maketrans("01","10")
LABELS = ("immediate_44_flip","D_through_Q","J_through_Q")


def need(condition, issue):
    if not condition:
        raise ValueError(issue)


def digest(value):
    return sha256(json.dumps(value,separators=(",", ":")).encode("ascii")).hexdigest()


def sealed(path, seal, refs, expected=None):
    data = subprocess.check_output(["git","show",f"{seal}:{path}"],cwd=ROOT)
    hashed = sha256(data).hexdigest()
    need(expected is None or expected == hashed, f"Sealed input differs for {path}")
    refs[path] = {"revision":seal,"sha256":hashed}
    return data


def load(refs):
    summary = json.loads(sealed(f"{CALIBRATION}/result.json",CALIBRATION_SEAL,refs))["evidence"]
    blob = gzip.decompress(sealed(f"{CALIBRATION}/evidence.json.gz",CALIBRATION_SEAL,refs))
    need(sha256(blob).hexdigest() == summary["detailed_evidence_sha256"],"The detailed paid receipt changed")
    paid = json.loads(blob)
    fixed, tape = (summary["physical_references"][name] for name in ("fixed","suffix"))
    donor, formed = (json.loads(sealed(fixed[name]["path"],fixed["seal"],refs,fixed[name]["sha256"]))
                     for name in ("donor","formation"))
    selected = json.loads(sealed(tape["path"],tape["seal"],refs,tape["sha256"]))
    base = tuple(map(tuple,donor["base"]))
    births = tuple(map(tuple,formed["births"][:24]+selected["births"][:LAST-24]))
    observed = selected["accepted_events"][:LAST-24]
    source = summary["source"]
    need(len(base) == 34 and selected["group"] == 6 and len(births) == LAST
         and source["birth"] == SOURCE and source["source_holder"] == HELD
         and tuple(source["R"]) == R and tuple(source["Q"]) == Q
         and tuple(source["R_words"]) == tuple(source["Q_words"]) == SIGNS
         and base[source["D_index"]] == tuple(source["D"]) == (4,13,21) and births[source["J"]-1] == (14,23,28)
         and births[SOURCE-1] == tuple(source["N"]) == (6,15,44)
         and digest(base+births[:24]) == fixed["stage_sha256"] == selected["whole_source_stage"]
         and digest(base+births[:SOURCE]) == summary["fixed_stage_sha256"] == source["stage_sha256"],
         "The assembled state differs from the sealed birth-58 source")
    need(summary["archived_later_births"] == summary["all_paid_later_births"] == 35
         and summary["retained_44_panels_tested"] == 39 and summary["retained_44_transitions"] == {"16->16":39}
         and paid["actual_b58_payments"]["passes"] and paid["local_preparation"]["passes"],
         "The fixed paid source and its 39 archived panels differ")
    return base,births,observed,paid["post_58_payment_steps"],source


def clauses(laws, flip=None):
    result = []
    for law in laws:
        signed = tuple(-v-1 if v == flip else v+1 for v in law)
        result.extend((signed,tuple(-lit for lit in signed)))
    return result


def pins(axes, value):
    return [n+1 if bit == "1" else -n-1 for n,bit in zip(axes,value,strict=True)]


def bits(state, axes):
    return "".join(str((state >> n) & 1) for n in axes)


def satisfies(roster, state):
    return all(bits(state,knot) not in ("000","111") for knot in roster)


def completion(solver, assumptions):
    if not solver.solve(assumptions=assumptions):
        return None
    return sum(1 << (v-1) for v in solver.get_model() if v > 0)


def check_witnesses(live, cuts, negated, axes, target, sign, models):
    off,d,j = models
    intact = off ^ (1 << HELD)
    need(satisfies(cuts[0],off) and satisfies(live,intact)
         and satisfies(cuts[1],d) and satisfies(cuts[2],j)
         and all(bits(state,axes) == target for state in models)
         and bits(off,R) == bits(d,Q) == bits(j,Q) == sign
         and all(not satisfies((erased,),state) for erased,state in zip(negated,models,strict=True)),
         "A complete state fails its literal cut, sign, or exact 44-only flip")
    return {"omit_58":hex(off),"intact_after_flipping_only_44":hex(intact),"omit_D":hex(d),"omit_J":hex(j)}


def oriented(solvers, live, cuts, negated, axes, slot, bit):
    low = SIGNS[0][:slot]+str(bit)+SIGNS[0][slot+1:]
    high = low.translate(FLIP)
    both = []
    for q_word,target in zip(SIGNS,(low,high),strict=True):
        q = pins(Q,q_word)
        t = pins(axes,target)
        both.append(tuple(completion(solver,t+fixed) for solver,fixed in zip(solvers,(pins(R,q_word),q,q),strict=True)))
    yes = tuple(v is not None for v in both[0])
    need(yes == tuple(v is not None for v in both[1]),"Complementary signs have different feasibility")
    row = {"value_on_0110":bit,"target_words_in_R_and_Q_sign_order":[low,high],"compatibility":dict(zip(LABELS,yes,strict=True))}
    if not all(yes):
        return row,None
    first = check_witnesses(live,cuts,negated,axes,low,SIGNS[0],both[0])
    mask = (1 << (1+max(map(max,live))))-1
    second = check_witnesses(live,cuts,negated,axes,high,SIGNS[1],tuple(mask^v for v in both[0]))
    # The complementary SAT queries above are independent of this literal replay.
    check_witnesses(live,cuts,negated,axes,high,SIGNS[1],both[1])
    return row,{low:first,high:second}


def measure(base,births,observed,paid,source):
    drops = (len(base)+SOURCE-1,source["D_index"],len(base)+source["J"]-1)
    original_source = base+births[:SOURCE]
    negated = tuple(original_source[i] for i in drops)
    born = {}
    counts = Counter()
    panels = []
    first = None
    for age,payment in enumerate(paid,SOURCE+1):
        live = base+births[:age]
        knot = live[-1]
        actual = observed[age-25]
        need(actual["absolute_birth"] == payment["birth"] == age and tuple(actual["knot"]) == tuple(payment["knot"]) == knot
             and actual["held_pair"] == payment["payer"] and payment["stage_sha256"] == actual["stage_sha256"] == digest(live)
             and payment["paid_coverage"] and len(payment["arms"]) == 11
             and all(arm["passes"] and arm["drawn_used"] for arm in payment["arms"].values()),
             "A later roster or actual payer differs from the sealed payment replay")
        holders = [h for h in knot if SOURCE < born.get(h,0) < age]
        fresh = set(knot) - {v for law in live[:-1] for v in law}
        born.update({h:age for h in fresh})
        if not holders:
            continue
        cuts = tuple(tuple(law for i,law in enumerate(live) if i != drop) for drop in drops)
        with ExitStack() as stack:
            configs = (clauses(cuts[0])+clauses(live,flip=HELD),clauses(cuts[1]),clauses(cuts[2]))
            solvers = tuple(stack.enter_context(Glucose4(bootstrap_with=cnf)) for cnf in configs)
            for h in holders:
                for slot in (0,1,3):
                    axes = R[:slot]+(h,)+R[slot+1:]
                    panel = {"birth":age,"holder":h,"holder_birth":born[h],"R_slot":slot,"target_axes":axes,"orientations":[]}
                    for bit in (0,1):
                        row,witnesses = oriented(solvers,live,cuts,negated,axes,slot,bit)
                        panel["orientations"].append(row)
                        counts[tuple(row["compatibility"].values())] += 1
                        if witnesses and first is None:
                            first = {"birth":age,"knot":knot,"payer":actual["held_pair"],"holder":h,"holder_birth":born[h],
                                     "R_slot":slot,"target_axes":axes,"paid_arms":list(payment["arms"]),"four_states_by_sign":witnesses}
                    panels.append(panel)
    return panels,counts,first


def run():
    refs = {}
    base,births,observed,paid,source = load(refs)
    panels,counts,example = measure(base,births,observed,paid,source)
    count = sum(any(all(r["compatibility"].values()) for r in p["orientations"]) for p in panels)
    need(len(paid) == LAST-SOURCE and len(panels) == 39 and sum(counts.values()) == 78
         and count == 33 and counts[True,True,True] == 45 and example["birth"] == 76,
         "The archived necessary-exposure census changed")
    return {"archive_references":refs,"archived_births":[SOURCE+1,LAST],"R":R,"Q":Q,"source_signs":SIGNS,
            "archived_physical_transition":{"16->16":len(panels)},"archived_paid_actual_births":len(paid),
            "direct_panels":len(panels),"orientations":sum(counts.values()),"compatible_panels":count,
            "compatible_orientations":counts[True,True,True],
            "combination_counts":[{"conditions":dict(zip(LABELS,row,strict=True)),"orientations":total}
                                  for row,total in sorted(counts.items())],
            "first_four_state_example":example,"panels":panels}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    opts = parser.parse_args()
    data = (json.dumps(run(),sort_keys=True,separators=(",", ":"))+"\n").encode("ascii")
    if opts.write:
        path = Path(__file__).with_suffix(".json")
        if path.exists():
            need(path.read_bytes() == data,"The archival exposure receipt differs")
        else:
            with path.open("xb") as f:
                f.write(data)
    print(f"Archived four-state exposure receipt SHA-256 {sha256(data).hexdigest()}")
