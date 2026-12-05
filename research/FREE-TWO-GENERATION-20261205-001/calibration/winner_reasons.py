"""Replay the local forcing deductions at the sealed group-1 birth 114."""

import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path

from pysat.solvers import Minisat22


ROOT = Path(__file__).resolve().parents[3]
SCOPE = "FREE-TWO-GENERATION-20261205-001"
OLDER = "DIRECT-DEEP-REUSE-20261205-001"
SEAL = "893320812319eeeca43a27f781730c11c1330d80"
ARCHIVES = {
    "donor": (f"artifacts/{OLDER}/{OLDER}-E001_direct/donors/group-6.json",
              "f488b876c23becceb52207185a81ca7a434cd327904b896227c4aff574e4b243"),
    "history": (f"artifacts/{OLDER}/{OLDER}-E001_direct/later/group-6.json",
                "90f277d172dc3993284f0ce2247369e84f25e35b7bc67e66451d17d630938ef1"),
    "upper": (f"artifacts/{SCOPE}/{SCOPE}-E001_free/physical/group-1.json",
              "749bbe77a68a6a33fdaa9b0ba4efa276b5766787b5af63c0aa418f24052d50ad"),
    "reading": (f"artifacts/{SCOPE}/{SCOPE}-E001_free/readings/group-1.json.gz",
                "11dc5fdf7adfcae5a309e8e1fac5f2411daac175ed56f56cffee4d429ac2cd26"),
}
W, R, Q = (60, 1, 45, 10), (0, 1, 45, 10), (0, 1, 6, 10)
TARGET_PINS = dict.fromkeys(W, 0)
R_PINS = dict.fromkeys(R, 0)
CUTS = {"omit_99": ("b99",), "omit_M_K": ("b18", "b22"), "omit_D": ("l4",), "omit_J": ("b13",)}
COMMON_17 = (
    "l1", "l3", "l6", "l7", "l8", "l11", "l12", "l13", "l14", "l16", "l19", "l21", "l24", "l29",
    "b7", "b9", "b12", "b16", "b23", "b25", "b29", "b31", "b32", "b34", "b44", "b52", "b53", "b74", "b88", "b99", "b102",
)


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def stamp(laws):
    return sha256(json.dumps(laws, separators=(",", ":")).encode("ascii")).hexdigest()


def archived(name):
    path, expected = ARCHIVES[name]
    data = (ROOT / path).read_bytes()
    need(sha256(data).hexdigest() == expected, f"The immutable {name} file changed")
    return json.loads(gzip.decompress(data) if path.endswith(".gz") else data)


def load_stage():
    base = tuple(map(tuple, archived("donor")["base"]))
    parent = tuple(map(tuple, archived("history")["births"][:99]))
    upper = archived("upper")
    suffix = tuple(map(tuple, upper["births"][:15]))
    full = base + parent + suffix
    need(len(base) == 30 and len(parent) == 99 and len(suffix) == 15 and upper["group"] == 1
         and upper["birth_offset"] == 99 and upper["terminal_absolute_birth"] == 114
         and stamp(base + parent) == upper["origin"]["stage_sha256"] == upper["whole_source_stage"]
         and stamp(full) == upper["stage_sha256"] and stamp(full[:-1]) == upper["accepted_events"][13]["stage_sha256"]
         and full[-1] == (17, 58, 60) and tuple(upper["accepted_events"][14]["held_pair"]) == (17, 60),
         "The laws differ from the sealed physical prefix")
    result, = [row for row in archived("reading")["losses"] if row["birth"] == 114 and tuple(row["axes"]) == W]
    need(result["words"] == ["0000", "1111"], "The signed reading at 114 differs")
    rows = {f"l{i}": k for i,k in enumerate(base)} | {f"b{i}": k for i,k in enumerate(parent + suffix, 1)}
    need(rows["b99"] == (11, 42, 45) and rows["l4"] == (1, 11, 21)
         and rows["b104"] == (17, 19, 60) and rows["b107"] == (7, 21, 58), "Wrong causal law label")
    return rows, stamp(full[:-1]), stamp(full)


def prefix(rows, age):
    return {label: law for label, law in rows.items() if label[0] == "l" or int(label[1:]) <= age}


def word(state, axes):
    return "".join(str((state >> name) & 1) for name in axes)


def mixed(state, law):
    return word(state, law) not in ("000", "111")


def solve(roster, pins):
    clauses = [clause for law in roster.values() for clause in (tuple(n+1 for n in law), tuple(-n-1 for n in law))]
    signed = [n+1 if v else -n-1 for n,v in sorted(pins.items())]
    with Minisat22(bootstrap_with=clauses) as sat:
        if not sat.solve(assumptions=signed):
            return None
        value = sum(1 << (literal-1) for literal in sat.get_model() if literal > 0)
    need(all(mixed(value, law) for law in roster.values()) and word(value, pins) == "".join(map(str, pins.values())),
         "A solver completion does not satisfy its recorded assumptions")
    return value


def implications(rows, pins, hops):
    state = dict(pins)
    receipt = []
    for label, name, value in hops:
        law = rows[label]
        need(name in law and name not in state, "A proposed unit step does not introduce its claimed value")
        pair = [n for n in law if n != name]
        need(all(state[n] == 1 - value for n in pair), "A claimed unit consequence lacks its two premises")
        state[name] = value
        receipt.append({"law": label, "knot": law, "premises": {n: state[n] for n in pair}, "forces": [name, value]})
    return state, receipt


def contradiction(rows, state, label):
    law = rows[label]
    values = [state[n] for n in law]
    need(len(set(values)) == 1, "The proposed contradiction is mixed")
    return {"law": label, "knot": law, "forbidden_word": str(values[0]) * 3}


def verify_irredundant(core, pins):
    need(solve(core, pins) is None and all(solve({key: val for key,val in core.items() if key != label}, pins) is not None
                                          for label in core), "A sufficient core fails its one-law erasure checks")


def reasons(rows):
    early = prefix(rows, 101)
    old_pins = R_PINS | {7: 0}
    shared, initial = implications(early, old_pins, (
        ("l7",19,1),("b16",21,1),("b25",30,1),("b31",29,0),
        ("b88",13,1),("l13",5,0),("b41",28,0),("b18",3,1),
    ))
    left, left_steps = implications(early, shared | {4: 1}, (("l19",26,0),("l11",14,1)))
    left_end = contradiction(early, left, "b19")
    right, right_steps = implications(early, shared | {4: 0,47: 0},
                                      (("b69",25,1),("b74",2,1),("l0",9,0),("b62",12,1)))
    right_end = contradiction(early, right, "b24")
    labels = {row["law"] for row in (*initial,*left_steps,*right_steps,left_end,right_end)}
    core = {label: law for label,law in early.items() if label in labels}
    pins = old_pins | {47: 0}
    need(len(core) == 16, "Unexpected size of the 47 deduction")
    verify_irredundant(core, pins)

    late = prefix(rows, 102)
    proof7, trail7 = implications(late, old_pins | {47: 1}, (("b7",15,1),("l1",20,1)))
    impossible7 = contradiction(late, proof7, "b102")
    value17, trail17 = implications(late, R_PINS | {7:1}, (("l7",19,1),("l24",17,0)))
    prove21, trail21 = implications(late, R_PINS | {7:1,21:0}, (
        ("l7",19,1),("b1",5,1),("b2",9,0),("l2",22,1),("l12",12,0),
    ))
    impossible21 = contradiction(late, prove21, "b62")
    value58, trail58 = implications(prefix(rows,107), R_PINS | {7:1,21:1}, (("b107",58,0),))
    need(value17[17] == value58[58] == 0, "The two terminal forcing rules disagree")

    predecessor17 = solve(early, R_PINS | {17:1})
    predecessor58 = solve(prefix(rows,106), R_PINS | {58:1})
    need(predecessor17 is not None and predecessor58 is not None
         and solve(late, R_PINS | {17:1}) is None and solve(prefix(rows,107), R_PINS | {58:1}) is None,
         "A first forcing stage moved or its predecessor was already closed")
    return {"common_R_pins": R_PINS, "7_zero_forces_47_one": {
                "pins": old_pins, "shared_unit_steps": initial, "assume_4_one": {"units": left_steps, "conflict": left_end},
                "with_4_zero_assume_47_zero": {"units": right_steps, "conflict": right_end},
                "irredundant_sufficient_core_under_R_7zero_47zero": core},
            "7_one": {"if_7_zero_then_47_one": True, "units": trail7, "conflict": impossible7},
            "17_zero": {"units": trail17, "first_forced_at": 102, "opposite_model_at_101": hex(predecessor17)},
            "21_one": {"assumed_21_zero_units": trail21, "conflict": impossible21},
            "58_zero": {"units": trail58, "first_forced_at": 107, "opposite_model_at_106": hex(predecessor58)}}


def releases(rows):
    prior, source = prefix(rows,113), prefix(rows,99)
    upper_width = 1 + max(map(max,rows.values()))
    full_mask = (1 << upper_width) - 1
    need(upper_width == 63 and solve(source,{0:1,1:0,45:0,10:0}) is None
         and solve(prior,TARGET_PINS) is not None, "The retained coordinates do not fix R to 0000")
    result = {}
    for arm, erased in CUTS.items():
        cut = {name:law for name,law in rows.items() if name not in erased}
        immediate = arm == "omit_99"
        k1 = 1 if immediate else 0
        pins = TARGET_PINS | {0:1,6:0 if immediate else 1,17:k1,58:1}
        model = solve(cut,pins)
        need(model is not None and all(not mixed(model, rows[name]) for name in erased), "The released model does not need its cut")
        opposite = full_mask ^ model
        need(all(mixed(opposite,k) for k in cut.values()) and word(opposite,W) == "1111", "A signed release fails complement")
        result[arm] = {"states_0000_1111": [hex(model),hex(opposite)], "R_word_for_0000": word(model,R),
                       "Q_word_for_0000": word(model,Q), "released_after_114_word_on_17_58_60": word(model,(17,58,60)),
                       "b100_word": word(model,rows["b100"]), "b107_word": word(model,rows["b107"])}
        if not immediate:
            old_cut = {name:law for name,law in source.items() if name not in erased}
            need(solve(old_cut,{0:1,1:0,45:0,10:0,6:0}) is None, "An ancestral cut allows R1000 through Q1000")
    ancestry_state, ancestry_trace = implications(source,TARGET_PINS | {0:1,6:1},(("l1",20,1),("l29",17,0)))
    need(ancestry_state[17] == 0,"The lower-only ancestral deduction failed")
    shared_17 = {label: prefix(rows,102)[label] for label in COMMON_17}
    need(set(shared_17).isdisjoint({label for name, cut in CUTS.items() if name != "omit_99" for label in cut}),
         "The common 17 certificate uses a removed ancestor")
    verify_irredundant(shared_17, TARGET_PINS | {17:1})
    return {"one_joint_state_per_cut_and_sign":result,"R1000_requires_Q1010_with_N_retained_in_ancestral_cuts":True,
            "why_17_stays_zero_on_that_ancestral_release":ancestry_trace,
            "common_irredundant_17_core_under_target_only":shared_17}


def run():
    rows, pre, post = load_stage()
    need([name for name,k in prefix(rows,113).items() if {17,60} <= set(k)] == ["b104"], "Wrong historical donor at 114")
    return {"seal": SEAL, "archives": ARCHIVES, "pre_stage_sha256": pre, "post_stage_sha256": post,
            "reading": W, "N114": (17,58,60), "actual_payer": (17,60), "payer_birth": 104,
            "proofs_under_R0000": reasons(rows), "releases": releases(rows)}


if __name__ == "__main__":
    opt = argparse.ArgumentParser(description=__doc__)
    opt.add_argument("--write", action="store_true")
    answer = run()
    raw = (json.dumps(answer, indent=2, sort_keys=True) + "\n").encode("ascii")
    if opt.parse_args().write:
        path = Path(__file__).with_suffix(".json")
        if path.exists():
            need(path.read_bytes() == raw, "The saved local deduction differs")
        else:
            with path.open("xb") as f:
                f.write(raw)
    print(f"Birth-114 local deductions replayed as {sha256(raw).hexdigest()}")
