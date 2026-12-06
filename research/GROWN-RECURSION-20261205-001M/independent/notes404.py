"""Read the closest qualified and near-signed spellings on two sealed reached stages."""

import gzip
import json
from time import perf_counter

from root404 import HERE, L_DATA, L_SEAL, digest, equal, erase, gate, literal_state, require, save, sealed, word
from replay404 import FAMILY
from signed404 import score, slot_support


SCIENCE = "6e3b4a087a5bc476df8fe35cd252ba6a79194f78"


def on_stage(base, births, before_birth):
    return base + births[:before_birth - 69]


def inspect():
    started = perf_counter()
    precursor, old_ref = sealed(L_SEAL, f"{L_DATA}/sources/group-4.json.gz")
    source = precursor["origin"]
    path = f"artifacts/{FAMILY}/rung-0"
    tape, tape_ref = sealed(SCIENCE, f"{path}/physical.json.gz")
    issued, menus_ref = sealed(SCIENCE, f"{path}/menus.json.gz")
    base = tuple(map(tuple, source["stage"]))
    births = tuple(map(tuple, tape["births"]))
    own = json.loads(gzip.decompress((HERE / "rung-0.json.gz").read_bytes()))["evidence"]
    auth = json.loads(gzip.decompress((HERE / "root80.json.gz").read_bytes()))["evidence"]
    ancestry = tuple(r | {"axes": tuple(r["axes"]), "words": tuple(r["words"])} for r in auth["frozen_ancestry"])
    cuts = {k: tuple(v) for k, v in source["cuts"].items()}
    cuts |= {"omit_80": (len(base) + 11,), "fresh_null_80": (len(base) + 11,)}
    needed = (68, 80)
    require(own["references"]["physical.json.gz"]["sha256"] == tape_ref["sha256"]
            and own["references"]["menus.json.gz"]["sha256"] == menus_ref["sha256"], "The explanation cites a different finite history")

    before_first, first = next((int(b), row) for b, row in own["menus"].items() if row["qualified"])
    found, = first["qualified"]
    pane, = found["panels"]
    before = on_stage(base, births, before_first)
    law, payer = tuple(found["knot"]), tuple(found["payer"])
    equal(digest(before), first["pre_stage_sha256"], "the earliest exact paid availability before the actual birth")
    complete = score(before, law, tuple(pane["axes"]), pane["slot"], ancestry, cuts, needed, ())
    require(complete["literal_ok"] and gate(before + (law,))["passes"], "The earliest eligible hypothetical choice lacks its complete signed comparison")
    possible = [q for q in tape["raw"] if q[1] == before_first - 68]
    require(not any(tuple(q[2]) == payer and tuple(q[4]) == law for q in possible), "The earliest alternative was actually offered")
    exact_first = {"stage_before": before_first, "predicate": complete, "funded_spelling": found,
                   "raw_mass": first["exact_raw_mass"], "all_actual_raw_offers_at_stage": possible}

    best = min((row["menu"]["nearest_signed_miss"]["signed_failures"], row["next_birth"], row["menu"]["nearest_signed_miss"])
               for row in issued["menus"] if row["menu"].get("nearest_signed_miss"))
    _, before_miss, missed = best
    candidate = tuple(missed["knot"])
    prior = on_stage(base, births, before_miss)
    panel = missed["panel"]
    missed_exact = score(prior, candidate, tuple(panel["axes"]), panel["slot"], ancestry, cuts, needed, ())
    require(missed_exact and not missed_exact["literal_ok"], "The concrete signed near-miss is not an exact two-word loss")
    physical_miss = gate(prior + (candidate,))
    require(not physical_miss["passes"] and physical_miss["missing_triple"] == (0, 10, 60) and physical_miss["missing_word"] == "001",
            "The raw near-miss does not have its separate whole-stage obstruction")
    bare_r = erase(prior + (candidate,), cuts["bare_R"])
    for value, row in missed_exact["signs"].items():
        failures = sorted(k for k, check in row["cuts"].items() if not check["signed"])
        require(failures == ["bare_R", "fresh_null"] and row["cuts"]["bare_R"]["bypass"],
                "The named near-miss does not isolate the earlier reading and its corresponding neutral")
        b = row["cuts"]["bare_R"]["bypass"]
        wrong = int(b["state"], 16)
        older = row["cuts"]["bare_R"]
        require(word(wrong, tuple(panel["axes"])) == value and word(wrong, older["older_axes"]) != older["older_sign"],
                "The purported older signed bypass does not use the actual measured word")
        literal_state(wrong, bare_r, tuple(panel["axes"]), value)
        equal(panel["signed"][value]["restorations"]["bare_R"]["only_aligned"], older["signed"], "the issued earlier signed obstruction")
    exact_miss = {"before_birth": before_miss, "knot": candidate, "independent_signed": missed_exact,
                  "failed_role_and_its_neutral": ("bare_R", "fresh_null"), "whole_stage_refusal": physical_miss}

    terminal_birth = tape["terminal_absolute_birth"]
    prior = on_stage(base, births, terminal_birth)
    after = base + births
    last = tape["segment_absolute_accepted_events"][-1]
    p, knot = tuple(last["held_pair"]), tuple(last["knot"])
    donor = tuple((i, k) for i, k in enumerate(prior) if set(p) < set(k))
    require(terminal_birth == 110 and p == (1, 22) and knot == (1, 22, 66) and max(map(max, prior)) == 65
            and donor == ((9, (1, 9, 22)),) and cuts["omit_D"] == (9,),
            "The first unpaid comparison does not isolate the one omitted actual donor")
    possible_before = slot_support(prior, ancestry, cuts, (2, 3))
    possible_after = slot_support(after, ancestry, cuts, (2, 3))
    require(all(q["remains_possible"] for slots in (possible_before, possible_after) for q in slots.values()),
            "The terminal offer also closes a signed original route")
    interrupted = {"actual_offer": last, "sole_donor": donor, "eligible_signed_slots_before": possible_before,
                   "eligible_signed_slots_after": possible_after, "actual_cut_never_held_its_required_payer": True,
                   "fresh_third_retains_every_earlier_literal_projection": True}
    return save("mechanism.json.gz", {"references": (old_ref, tape_ref, menus_ref), "earliest_eligible": exact_first,
                                     "earlier_wrong_sign_bypass": exact_miss, "irreversible_stop": interrupted,
                                     "new_proposals": 0}, {"elapsed_s": perf_counter() - started})


if __name__ == "__main__":
    print(json.dumps(inspect()), flush=True)
