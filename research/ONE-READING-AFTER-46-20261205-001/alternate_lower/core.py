"""Post-stop three-knot explanation of the sixth actual continuation's birth 77."""

import argparse
from collections import Counter
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from pathlib import Path
import subprocess

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = "ONE-READING-AFTER-46-20261205-001"
PRIOR = "FREE-FROM-BIRTH-24-20261205-001"
OLDER = "FROM-UNSELECTED-LAYERS-20261205-001"
SEAL = "f65e70a10d694aef47c40fed98da8658ddb66b1d"
OLD_SEAL = "0408e5ca0902bee45e9ebd83af0bdee48f8135af"
FINAL_STAGE = "bae004b17eef47a742035e574d9e13dbe60018515ee33ac8c959ae1539ea0f6a"
T, R, Q = (3, 4, 29, 50), (3, 4, 29, 25), (3, 4, 18, 25)
LOST, PRIOR_LOST = ("0111", "1000"), ("0110", "1001")
G, H = 29, 50


def signed_helpers(refs):
    path = Path("research/FREE-TWO-GENERATION-20261205-001/calibration/source.py")
    raw = subprocess.check_output(["git", "show", f"{OLD_SEAL}:{path}"], cwd=ROOT)
    if raw != (ROOT / path).read_bytes():
        raise ValueError("The literal NAE solver helper differs from its immutable reference")
    refs[str(path)] = {"revision": OLD_SEAL, "sha256": sha256(raw).hexdigest()}
    spec = spec_from_file_location("validated_signed_stage", ROOT / path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def history(a, refs):
    donor = a.archived(OLDER, "-E001_free", "donors/group-2.json", OLD_SEAL, refs)
    formation = a.archived(OLDER, "-E001_free", "formation/group-2.json", OLD_SEAL, refs)
    repeat = a.archived(PRIOR, "-E001_free", "streams/stream-6/K.json", OLD_SEAL, refs)
    sixth = a.archived(TICKET, "-E001_free", "streams/stream-5/physical.json", SEAL, refs)
    base = tuple(map(tuple, donor["base"]))
    older = tuple(map(tuple, formation["births"] + repeat["births"]))
    births = older + tuple(map(tuple, sixth["births"][:31]))
    a.require(len(base) == 34 and len(older) == 46 and len(births) == 77 and sixth["group"] == 5
              and sixth["seed"] == 202612052385005 and a.digest(base + older) == repeat["stage_sha256"]
              == sixth["whole_source_stage"] and a.digest(base + births) == FINAL_STAGE,
              "Different physical history or stopping point")
    for age, event in enumerate(sixth["accepted_events"][:31], 47):
        a.require(age == event["birth"] and event["stage_sha256"] == a.digest(base + births[:age])
                  and tuple(event["knot"]) == births[age-1], "A retained physical prefix changed")
    a.require(base[21] == (3,13,25) and births[45] == (4,13,29) and births[76] == (25,29,50)
              and sixth["accepted_events"][30]["held_pair"] == [25,29]
              and [(i,k) for i,k in enumerate(births, 1) if H in k] == [(72,(1,48,50)), (77,(25,29,50))],
              "Wrong three-knot claim or holder chronology")
    return base, births


def local_truth(a, knots):
    """All 64 assignments to the target and its two forgotten names, for all 8 subsets."""
    names = tuple(sorted(set().union(*knots)))
    hidden = (13,25)
    out = []
    for length in range(len(knots)+1):
        for keep in combinations(range(len(knots)), length):
            legal = {w: [] for w in a.WORDS}
            for bits in product((0,1), repeat=len(names)):
                state = sum(v << n for n,v in zip(names,bits,strict=True))
                if a.valid(state, [knots[i] for i in keep]):
                    legal[a.word(state,T)].append(a.word(state,hidden))
            missing = [w for w, choices in legal.items() if not choices]
            a.require(missing == (list(LOST) if length == 3 else []), "Local sufficiency or essentiality failed")
            out.append({"kept_roles": [["lower","46","77"][i] for i in keep], "missing": missing,
                        "per_target_allowed_13_25": legal})
    return {"names_exhausted": names, "target_order": T, "hidden_order": hidden, "subsets": out}


def label(i, n):
    return {"starting_index": i} if i < n else {"upper_birth": i-n+1}


def one_omission(a, full, n, essential):
    intact = a.full_table(full,T)
    a.require(set(a.WORDS)-set(intact) == set(LOST), "The fixed intact projection differs")
    rows = []
    for i, law in enumerate(full):
        allowed = a.full_table(full[:i] + full[i+1:], T)
        new = sorted(set(allowed) - set(intact))
        a.require(set(intact) <= set(allowed) and new == (list(LOST) if i in essential else []),
                  f"Different indispensable role at roster index {i}")
        rows.append({**label(i,n), "knot": law, "new_after_omission": new})
    return {"intact": intact, "single_deletions": rows}


def restore(a, full, index, word, physical):
    remaining = full[:index] + full[index+1:]
    raw = a.projected(remaining, a.pins(T, word))
    signed = {}
    counts = Counter()
    for u, state in sorted(raw.items()):
        original = a.pins(a.O, a.word(u, a.O))
        options = {}
        for g,h in product("01",repeat=2):
            cell = g+h
            witness = a.state(physical, original + a.pins((G,H),cell), full)
            if witness is not None:
                options[cell] = hex(witness)
        earlier_q, earlier_r = a.word(state,Q), a.word(state,R)
        counts[earlier_q,earlier_r] += 1
        violated = a.word(state, full[index])
        a.require(violated in ("000","111"), "Signed restoring state did not violate the named omission")
        signed[hex(u)] = {"restored_state": hex(state), "omitted_knot_word": violated,
                          "Q": earlier_q, "R": earlier_r, "hidden_13_25": a.word(state,(13,25)),
                          "intact_states_by_29_50": options}
    restored_on = {}
    for name, axes in (("Q",Q), ("R",R)):
        after = a.projected(remaining, a.pins(T, word), a.forbid(axes, PRIOR_LOST))
        expected = {u for u,v in raw.items() if a.word(v,axes) not in PRIOR_LOST}
        # On any fixed original and target word, all the coordinates of both Q and R are pinned.
        a.require(set(after) == expected, "Recomputed reimposition differs from the original-input partition")
        restored_on[name] = [hex(u) for u in sorted(after)]
    g_sign, h_sign = word[2], word[3]
    witnesses_same_h = [u for u,c in signed.items() if a.complement(g_sign)+h_sign in c["intact_states_by_29_50"]]
    return {"returned_inputs": signed, "Q_R_counts": {" ".join(k):n for k,n in sorted(counts.items())},
            "after_reimposition": restored_on, "count": len(raw),
            "surviving_intact": sum(bool(c["intact_states_by_29_50"]) for c in signed.values()),
            "survive_same_50_opposite_29": witnesses_same_h}


def run():
    refs = {}
    a = signed_helpers(refs)
    base,births = history(a, refs)
    n = len(base)
    full = base+births
    chosen = {"lower_21":21, "birth_46":n+45, "birth_77":n+76}
    local = local_truth(a,[full[i] for i in chosen.values()])
    all_singles = one_omission(a, full, n, set(chosen.values()))
    with Minisat22(bootstrap_with=a.cnf(full)) as physical:
        roles = {role:{w:restore(a,full,i,w,physical) for w in LOST} for role,i in chosen.items()}
    expected = {"lower_21":(69,0,0,29,0), "birth_46":(12,9,9,12,0), "birth_77":(89,89,55,89,89)}
    for role, signed in roles.items():
        first,second = (signed[w] for w in LOST)
        a.require({int(u,16)^a.ORIGINAL_MASK for u in first["returned_inputs"]} ==
                  {int(u,16) for u in second["returned_inputs"]}, "Signed input sets are not complements")
        for w, s in signed.items():
            actual = (s["count"],s["surviving_intact"],len(s["survive_same_50_opposite_29"]),
                      len(s["after_reimposition"]["Q"]),len(s["after_reimposition"]["R"]))
            a.require(actual == expected[role], f"Signed census changed for {role} on {w}: {actual}")
            if role == "birth_77":
                sibling = w[2] + a.complement(w[3])
                a.require(all(sibling in c["intact_states_by_29_50"] for c in s["returned_inputs"].values()),
                          "An original lost the sibling that keeps 29 fixed and flips only 50 within the reading")
    return {"kind":"retrospective static deletion on the same sixth physical trajectory", "sealed_physical":SEAL,
            "source_digest":FINAL_STAGE, "stream":5, "seed":202612052385005, "through_birth":77, "new_draws":0,
            "target":T,"Q":Q,"R":R,"lost":LOST,"three_knots":[full[i] for i in chosen.values()],
            "all_proper_subsets_and_full":local, "full_roster_single_deletions":all_singles,
            "signed_cohorts":roles,"archived_inputs":refs}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true", help="Create or compare the exact stable receipt")
    args = p.parse_args()
    data = (json.dumps(run(), separators=(",", ":"),sort_keys=True)+"\n").encode()
    if args.write:
        dest = HERE / "core.json"
        if dest.exists():
            if dest.read_bytes() != data:
                raise ValueError("The saved core receipt differs")
        else:
            with dest.open("xb") as out:
                out.write(data)
    print(f"Three-knot and original-input receipt SHA-256 {sha256(data).hexdigest()}")
