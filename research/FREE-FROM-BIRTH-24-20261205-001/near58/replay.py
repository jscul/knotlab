"""Read the sealed stream-6 candidate using signed CNF and distinct original inputs."""

import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from pysat.solvers import Minisat22


ROOT = Path(__file__).resolve().parents[3]
TICKET = Path(__file__).resolve().parents[1].name
SEAL = "c35ee4534c1badeaa9ecb8d5e8bd1fcae1f826d7"
HISTORY = f"artifacts/{TICKET}/{TICKET}-E001_free/streams/stream-6"
Q, R = (3, 4, 18, 25), (3, 4, 44, 25)
SIGNS = ("0110", "1001")
WORDS = tuple(f"{i:04b}" for i in range(16))
ORIGINALS = tuple(range(27))
ORIGINAL_MASK = (1 << len(ORIGINALS)) - 1
FULL_FLIP = str.maketrans("01", "10")


def canonical_hash(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def archive(path, rev=SEAL):
    raw = subprocess.check_output(["git", "show", f"{rev}:{path}"], cwd=ROOT)
    return json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw), {"revision": rev, "path": path, "sha256": sha256(raw).hexdigest()}


def read_inputs():
    tape, tape_ref = archive(f"{HISTORY}/N.json")
    source, source_ref = archive(f"{HISTORY}/source.json.gz")
    origin = tape["origin"]
    donor, donor_ref = archive(origin["donor"]["path"], origin["seal"])
    formation, formation_ref = archive(origin["formation"]["path"], origin["seal"])
    for key, ref in (("donor", donor_ref), ("formation", formation_ref)):
        assert ref["sha256"] == origin[key]["sha256"]
    base = tuple(map(tuple, donor["base"]))
    births = tuple(map(tuple, formation["births"] + tape["births"]))
    events = formation["accepted_events"] + tape["accepted_events"]
    chronology = [base]
    for age, (law, event) in enumerate(zip(births, events, strict=True), 1):
        prior = chronology[-1]
        held = set(event["held_pair"])
        assert event["birth"] == age and event["verdict"] == "accepted" and law == tuple(event["knot"])
        assert len(held) == 2 and set(law) == held | {event["third"]}
        assert event["payer_roster_indices"] == [i for i, existing in enumerate(prior) if held < set(existing)]
        chronology.append(prior + (law,))
        assert canonical_hash(chronology[-1]) == event["stage_sha256"]
    assert len(base) == 34 and len(births) == 142 and canonical_hash(chronology[24]) == tape["whole_source_stage"]
    assert canonical_hash(chronology[-1]) == tape["stage_sha256"] == source["stage_sha256"]
    assert births[19] == (14, 23, 28) and births[23] == (8, 21, 28) and births[45] == (4, 13, 29)
    assert base[13] == (4, 13, 21) and births[55] == (6, 20, 44) and births[57] == (6, 15, 44)
    j, m, k = (len(base) + age - 1 for age in (20, 24, 46))
    cut = {"intact": (), "M": (m,), "K": (k,), "MK": (m, k), "D": (13,), "J": (j,)}
    refs = {"donor": donor_ref, "formation": formation_ref, "continuation": tape_ref, "source_comparisons": source_ref}
    return chronology, births, events, cut, source, refs


def without(roster, omit):
    return tuple(law for i, law in enumerate(roster) if i not in omit)


def pins(coords, word):
    return [v + 1 if bit == "1" else -(v + 1) for v, bit in zip(coords, word, strict=True)]


def ban(coords, words):
    return [[-v for v in pins(coords, word)] for word in words]


def model(stage, clauses=()):
    base = [[sgn * (v + 1) for v in law] for law in stage for sgn in (1, -1)]
    return Minisat22(bootstrap_with=base + list(clauses))


def originals(stage, assumptions, clauses=()):
    """Block only the input assignment, allowing any grown completion."""
    fixed, example = set(), None
    with model(stage, clauses) as board:
        while board.solve(assumptions=assumptions):
            state = sum(1 << (lit - 1) for lit in board.get_model() if lit > 0)
            value = state & ORIGINAL_MASK
            assert value not in fixed
            fixed.add(value)
            example = state if example is None else example
            board.add_clause([-i - 1 if value >> i & 1 else i + 1 for i in ORIGINALS])
    return fixed, None if example is None else hex(example)


def sign_readout(roster, target=R, q=Q):
    result = {}
    for word in SIGNS:
        open_inputs, witness = originals(roster, pins(target, word))
        via_q, via_witness = originals(roster, pins(target, word) + pins(q, word))
        bypass, bypass_witness = originals(roster, pins(target, word), ban(q, SIGNS))
        assert open_inputs == via_q | bypass and via_q.isdisjoint(bypass)
        result[word] = {"open": sorted(open_inputs), "through_Q": sorted(via_q), "Q_reimposed": sorted(bypass),
                        "witnesses": {"open": witness, "through_Q": via_witness, "Q_reimposed": bypass_witness}}
    for key in ("open", "through_Q", "Q_reimposed"):
        assert {v ^ ORIGINAL_MASK for v in result[SIGNS[0]][key]} == set(result[SIGNS[1]][key])
    return result


def cohort(prior, after, coords, words, slot):
    result = {}
    for word in words:
        flipped = word[:slot] + word[slot].translate(FULL_FLIP) + word[slot + 1:]
        inputs, witness = originals(prior, pins(coords, word))
        siblings, _ = originals(after, pins(coords, flipped))
        result[word] = {"before": sorted(inputs), "survived": sorted(inputs & siblings), "lost": sorted(inputs - siblings),
                        "sibling_word": flipped, "witness": witness}
    return result


def whole_state_flip(prior, after):
    """Search for a pre-birth state that fails any law after flipping only 44."""
    result = {}
    for word in SIGNS:
        given = pins(R, word)
        with model(prior) as board:
            assert board.solve(assumptions=given)
            holder = int(word[2])
            expected = ((6, holder), (15, holder), (20, 1 - holder))
            assert all(not board.solve(assumptions=given + pins((name,), str(1 - bit))) for name, bit in expected)
            failed = []
            for law in after:
                for bit in (0, 1):
                    monochrome = "".join(str(bit ^ (name == 44)) for name in law)
                    if board.solve(assumptions=given + pins(law, monochrome)):
                        failed.append((law, bit))
        assert not failed
        result[word] = {"forced_before": dict(expected), "counterexample_after_flipping_only_44": failed,
                        "all_complete_states_extend_with_only_44_flipped": True}
    return result


def cross_inputs(roster):
    result = {}
    for word in SIGNS:
        result[word] = {str(bit): sorted(originals(roster, pins(Q, word) + [45 if bit else -45])[0]) for bit in (0, 1)}
    for bit in (0, 1):
        assert {v ^ ORIGINAL_MASK for v in result[SIGNS[0]][str(bit)]} == set(result[SIGNS[1]][str(1 - bit)])
    return result


def signed_status(roster):
    result = {}
    for word in SIGNS:
        with model(roster) as board, model(roster, ban(Q, SIGNS)) as restricted:
            result[word] = {"holder_values_at_Q": [b for b in (0, 1) if board.solve(assumptions=pins(Q, word) + [45 if b else -45])],
                            "R": board.solve(assumptions=pins(R, word)),
                            "R_with_Q_reimposed": restricted.solve(assumptions=pins(R, word))}
    return result


def live_boundaries(chronology, cuts):
    changes = {label: [] for label in cuts}
    for age in range(55, 95):
        for label, omitted in cuts.items():
            current = signed_status(without(chronology[age], omitted))
            previous = changes[label][-1] if changes[label] else None
            if previous and previous["status"] == current:
                continue
            if previous:
                for word in SIGNS:
                    old, new = previous["status"][word], current[word]
                    assert set(new["holder_values_at_Q"]) <= set(old["holder_values_at_Q"])
                    assert not new["R"] or old["R"]
                    assert not new["R_with_Q_reimposed"] or old["R_with_Q_reimposed"]
            changes[label].append({"birth": age, "status": current})
    return changes


def live_candidates(chronology, births, cut, source):
    """Independently find all exact losses in the 47-birth live window."""
    full, candidates, panels = set(WORDS), [], 0
    present = set().union(*chronology[46])
    for age in range(47, 94):
        law, prior, after = births[age - 1], chronology[age - 1], chronology[age]
        with model(prior) as before, model(after) as current:
            for holder in sorted(set(law) & present - set(ORIGINALS)):
                for slot in range(4):
                    panels += 1
                    coords = Q[:slot] + (holder,) + Q[slot + 1:]
                    first = {word for word in WORDS if before.solve(assumptions=pins(coords, word))}
                    if first != full:
                        continue
                    latter = {word for word in WORDS if current.solve(assumptions=pins(coords, word))}
                    if len(latter) != 14:
                        continue
                    words = sorted(first - latter)
                    assert words[0].translate(FULL_FLIP) == words[1]
                    assert all(len({text[:i] + text[i + 1:] for text in latter}) == 8 for i in range(4))
                    surviving = cohort(prior, after, coords, words, slot)
                    predicates = {}
                    for name, omit in cut.items():
                        roster = without(after, omit)
                        with model(roster) as open_board, model(roster, ban(Q, SIGNS)) as blocked:
                            predicates[name] = [[board.solve(assumptions=pins(coords, word)) for word in words]
                                                for board in (open_board, blocked)]
                    candidates.append({"birth": age, "holder": holder, "slot": slot, "axes": coords, "words": words,
                                       "signed_originals": {word: [len(row["before"]), len(row["survived"])]
                                                             for word, row in surviving.items()}, "signed_cuts": predicates})
        present.update(law)
    archive_keys = [(row["birth"], row["holder"], row["slot"], row["words"]) for row in source["N_attempts"] if row["birth"] < 94]
    assert [(row["birth"], row["holder"], row["slot"], row["words"]) for row in candidates] == archive_keys
    return {"panels": panels, "births": [47, 93], "cases": candidates}


def reconstruct_payment(chronology, source):
    """Reconstruct the paired and selected lower endpoint from the recorded paid writes."""
    paired = source["ancestral_chronology"]
    ctx = source["prepared_pairs"]["context"]
    chosen_pair = source["first_D_request"]["payer"]
    selected, = [row for row in source["prepared_pairs"]["dispositions"] if row["pair"] == chosen_pair]
    shadow, = [row["arms"] for row in source["shadow_chronologies"] if row["pair"] == chosen_pair]
    routed = {"requested_intact": "actual", "omit_D": "omit_starting"}
    layouts = {key: tuple(map(tuple, value)) for key, value in paired["initial_paid"].items() if key != "omit_D"}
    for name, key in routed.items():
        layouts[name] = tuple(map(tuple, selected["rosters"][key]))
    steps = {age: row["arms"] for age, row in enumerate(paired["steps"], 25)}
    shadows = {key: {row["birth"]: row for row in value["steps"]} for key, value in shadow.items()}
    roots = {"omit_K": "keep_M_K", "omit_M_K": "omit_M"}
    results = {}
    for age in range(25, 59):
        if age == 46:
            for label, root in roots.items():
                layouts[label] = layouts[root]
        for label, roster in layouts.items():
            step = shadows[label][age] if label in routed else steps[age][label]
            if age == 46 and label in roots:
                assert step["skips_K"] and step["before_sha256"] == canonical_hash(roster)
                continue
            proof = step.get("proof", step)
            assert proof["passes"] and proof["before_sha256"] == canonical_hash(roster)
            knot = tuple(step["mapped_knot"])
            gate = proof["gate"]
            layouts[label] = roster + (knot,)
            assert gate["passes"] and gate["ordered_stage_sha256"] == canonical_hash(layouts[label])
            if age == 58:
                payer = tuple(step.get("required_payer", step.get("mapped_drawn_payer", proof.get("intended_payer"))))
                assert payer == (6, 15) and step.get("drawn_used", step.get("actual_pair_used"))
                donors = [law for law in roster if set(payer) < set(law)]
                assert donors
                count = 1 if label == "omit_J" else len(ctx["private_bits"]) + int(label in routed)
                pivot = 28 if label == "omit_J" else ctx["width"]
                axes = tuple(v + count * (v >= pivot) for v in R)
                results[label] = {"mapped_knot": knot, "payer": payer, "donors": donors,
                                  "ordered_stage_sha256": gate["ordered_stage_sha256"],
                                  "signed": sign_readout(layouts[label], axes)}
    assert chronology[58][-1] == (6, 15, 44) and len(results) == 7
    return results


def main():
    chronology, births, events, cuts, source, references = read_inputs()
    baseline = cohort(chronology[57], chronology[58], R, SIGNS, 2)
    assert all(row["before"] and not row["lost"] for row in baseline.values())
    signed = {label: sign_readout(without(chronology[58], cut)) for label, cut in cuts.items()}
    paid = reconstruct_payment(chronology, source)
    paid_to_raw = {"keep_M_K": "intact", "requested_intact": "intact", "omit_M": "M", "omit_K": "K",
                   "omit_M_K": "MK", "omit_D": "D", "omit_J": "J"}
    for label, data in paid.items():
        for word, values in data["signed"].items():
            assert all(values[key] == signed[paid_to_raw[label]][word][key] for key in ("open", "through_Q", "Q_reimposed"))
    chronology_focus = {str(age): {label: cross_inputs(without(chronology[age], cuts[label])) for label in ("MK", "D", "J")}
                        for age in (56, 57, 58, 93, 94)}
    bypass_lifetime = {str(age): {label: sign_readout(without(chronology[age], cuts[label])) for label in ("K", "MK")}
                       for age in (56, 57, 67, 68, 77, 93, 94)}
    panels = live_candidates(chronology, births, cuts, source)
    witness_uses = [{"birth": age, "knot": law, "payer": events[age - 1]["held_pair"]}
                    for age, law in enumerate(births[:94], 1) if 44 in law]
    return {"references": references, "Q": Q, "R": R, "signs": SIGNS, "candidate": {"birth": 58, "held_pair": (6, 15)},
            "intact_siblings": baseline, "b58_signed_originals": signed, "b58_paid": paid,
            "intact_flip_only_44": whole_state_flip(chronology[57], chronology[58]), "bypass_lifetime": bypass_lifetime,
            "holder_44_uses": witness_uses, "holder_at_Q_focus_ages": chronology_focus,
            "live_status_changes": live_boundaries(chronology, cuts), "live_candidates": panels, "new_draws": 0}


if __name__ == "__main__":
    print(json.dumps(main(), sort_keys=True, separators=(",", ":")))
