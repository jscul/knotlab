"""Compare literal full-state 28-only changes in the two fixed source omissions."""

import argparse
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import subprocess

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLDER = "FROM-UNSELECTED-LAYERS-20261205-001"
OLD_SEAL = "70351455420c28a06ea1e0289e7e5de5a7c7c54c"
COUNTERFACTUAL = "a4c8187fc29c4cd301a2f54cc30d7b493e9d36db"
METHOD_SEAL = "88163bc145aa49aa12335aebba10b022aa859aa3"
METHOD = "research/FREE-TWO-GENERATION-20261205-001/calibration/source.py"
WHOLE_ID = "2af4116ba2ec3620ecade5a51f5220cd6382bbf50639635b6bd273a99402cdf2"
Q = (3, 4, 18, 25)
Q_WORDS = ("0110", "1001")
J, M, HELD = 20, 24, 28
ROLE = ("omit_M", "omit_J")
OTHER = {"omit_M": "omit_J", "omit_J": "omit_M"}
MASK = 1 << HELD


def require(ok, message):
    if not ok:
        raise ValueError(message)


def payload(revision, path, refs):
    raw = subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)
    refs[str(path)] = {"revision": revision, "sha256": sha256(raw).hexdigest()}
    return raw


def record(revision, path, refs):
    raw = payload(revision, path, refs)
    return json.loads(gzip.decompress(raw) if str(path).endswith(".gz") else raw)


def helpers(refs):
    path = ROOT / METHOD
    require(payload(METHOD_SEAL, METHOD, refs) == path.read_bytes(), "signed witness helpers changed")
    spec = spec_from_file_location("frozen_signed_383", path)
    source = module_from_spec(spec)
    spec.loader.exec_module(source)
    return source


def origin(s, refs):
    prefix = Path("artifacts") / OLDER / (OLDER + "-E001_free")
    donor = record(OLD_SEAL, prefix / "donors/group-2.json", refs)
    formed = record(OLD_SEAL, prefix / "formation/group-2.json", refs)
    base = tuple(map(tuple, donor["base"]))
    births = tuple(map(tuple, formed["births"]))
    require(len(base) == 34 and donor["seed"] == 202612051381016 and len(births) == M
            and s.digest(base + births) == WHOLE_ID == formed["stage_sha256"], "changed physical stage 24")
    require(all(HELD not in law for law in base) and [(a, k) for a, k in enumerate(births, 1) if HELD in k]
            == [(20, (14, 23, 28)), (24, (8, 21, 28))], "unexpected incident laws")
    require(max(map(max, base + births)) == 29, "unexpected pre-growth width")
    return base, births


def branches(base, births):
    return {label: base + tuple(k for i, k in enumerate(births, 1) if i != missing)
            for label, missing in (("omit_M", M), ("omit_J", J))}


def sole_change_certificate(s, before, after, q, state, receiving_law, age):
    flipped = state ^ MASK
    require(s.valid(state, before) and s.word(state, Q) == q and s.word(flipped, Q) == q
            and (state ^ flipped) == MASK and not s.valid(flipped, after)
            and s.word(flipped, receiving_law) in ("000", "111"), "invalid full-state counterexample")
    return {"original_hex": hex(state & s.ORIGINAL_MASK), "state": hex(state), "flipped_state": hex(flipped),
            "first_or_named_failed_birth": age, "failed_knot": receiving_law,
            "state_on_knot": s.word(state, receiving_law), "flipped_word": s.word(flipped, receiving_law)}


def coflip_units(s, law, constant):
    """The three assumptions on x saying the knot is equal in flip28(x)."""
    bits = "".join(str(constant ^ (v == HELD)) for v in law)
    return s.pins(law, bits)


def sign_scan(s, base, births, q):
    laws = branches(base, births)
    label_by_knot = {k: i for i, k in enumerate(births, 1)}
    result = {}
    for arm in ROLE:
        current, peer = laws[arm], laws[OTHER[arm]]
        current_set = set(current)
        # Every other receiving knot is literally shared and omits 28.
        relevant = [law for law in peer if HELD in law or law not in current_set]
        require(all(k in label_by_knot for k in relevant), "unexpected lower-law exception")
        originals = s.projected(current, s.pins(Q, q))
        hvalues, counter = [], {}
        with Minisat22(bootstrap_with=s.cnf(current)) as solver:
            for h in "01":
                if s.state(solver, s.pins(Q, q) + s.pins((HELD,), h), current) is not None:
                    hvalues.append(h)
            for law in relevant:
                age = label_by_knot[law]
                for hit in (0, 1):
                    model = s.state(solver, s.pins(Q, q) + coflip_units(s, law, hit), current)
                    if model is not None:
                        counter[age] = sole_change_certificate(s, current, peer, q, model, law, age)
                        break
        # Conditional sign is already fixed at 24. Growth may empty its supporting set.
        expected = int(arm == "omit_J") ^ int(q == Q_WORDS[1])
        require(hvalues == ([str(expected)] if originals else []), "conditional 28 polarity changed")
        result[arm] = {"originals": [hex(u) for u in sorted(originals)], "28_values": hvalues,
                       "has_support": bool(originals), "full_assignment_maps_to_other_by_flipping_28": not counter,
                       "flip_failures_by_receiving_birth": counter}
    return result


def all_source_states(s, laws, q):
    width = max(map(max, laws)) + 1
    require(width <= 30, "complete state enumeration is restricted to archived small calibration cases")
    states = set()
    with Minisat22(bootstrap_with=s.cnf(laws)) as solver:
        while (v := s.state(solver, s.pins(Q, q), laws)) is not None:
            require(v not in states, "full state counted twice")
            states.add(v)
            solver.add_clause([-lit for lit in s.pins(range(width), s.word(v, range(width)))])
    return states


def first_failed_transport(s, base, births, q):
    """Partition final J-omission Q states by earliest failure on their M-side full flip."""
    f = branches(base, births)
    end = len(births)
    common = s.cnf(f["omit_J"])
    outcome = {}
    q_units = s.pins(Q, q)
    for age in range(M + 1, end + 1):
        law = births[age - 1]
        if HELD not in law:
            continue
        old_peer = branches(base, births[:age - 1])["omit_M"]
        flipped_before = s.flipped_cnf(s.cnf(old_peer), (HELD,))
        cells = {}
        originals = {}
        with Minisat22(bootstrap_with=common + flipped_before) as solver:
            for value in (0, 1):
                look = q_units + coflip_units(s, law, value)
                queried = s.state(solver, look, f["omit_J"], flipped_before)
                if queried is None:
                    continue
                verified = sole_change_certificate(s, f["omit_J"], f["omit_M"], q, queried, law, age)
                require(s.valid(queried ^ MASK, old_peer), "an earlier transformed row already failed")
                cells[str(value)] = verified
                for u in s.projected(f["omit_J"], look, flipped_before):
                    originals[u] = hex(u)
        if cells:
            outcome[age] = {"knot": law, "originals": [originals[u] for u in sorted(originals)],
                            "signed_mixed_source_states": cells}
    mapped = s.projected(f["omit_J"], q_units, s.flipped_cnf(s.cnf(f["omit_M"]), (HELD,)))
    live = s.projected(f["omit_J"], q_units)
    require(set(live) == set(mapped) | {int(u, 16) for row in outcome.values() for u in row["originals"]},
            "surviving originals not covered by the full assignment classification")
    return {"J_survivors_by_first_violated_law_on_their_flip": outcome,
            "originals_with_a_final_M_side_mate": [hex(u) for u in sorted(mapped)]}


def trajectory(s, base, origin_births, later):
    births = origin_births + tuple(map(tuple, later))
    stages = []
    initial, previous = {}, {}
    first = {}
    for age in range(M, len(births) + 1):
        signed = {q: sign_scan(s, base, births[:age], q) for q in Q_WORDS}
        for arm in ROLE:
            lo, hi = (signed[q][arm] for q in Q_WORDS)
            require({int(u, 16) ^ s.ORIGINAL_MASK for u in lo["originals"]} == {int(u, 16) for u in hi["originals"]}
                    and set(lo["flip_failures_by_receiving_birth"]) == set(hi["flip_failures_by_receiving_birth"]),
                    "complement transport profiles differ")
        low = signed[Q_WORDS[0]]
        if age == M:
            initial = {a: set(p["originals"]) for a, p in low.items()}
            require(initial["omit_M"] == initial["omit_J"] and len(initial["omit_M"]) == 2
                    and all(p["full_assignment_maps_to_other_by_flipping_28"] for p in low.values()),
                    "base equivalence failed")
        else:
            for arm in ROLE:
                old, cur = previous[arm], low[arm]
                require(set(cur["originals"]) <= set(old["originals"]), "originals returned to a fixed omission")
                if old["full_assignment_maps_to_other_by_flipping_28"] and not cur["full_assignment_maps_to_other_by_flipping_28"]:
                    require(set(cur["flip_failures_by_receiving_birth"]) == {age} and HELD in births[age - 1],
                            "first new flip defect is not the law that was just added")
                if cur["flip_failures_by_receiving_birth"]:
                    first.setdefault(arm + "_to_peer_full_flip_failure", age)
                if set(cur["originals"]) != initial[arm]:
                    first.setdefault(arm + "_lost_initial_original", age)
                if not cur["originals"]:
                    first.setdefault(arm + "_lost_Q", age)
            if HELD in births[age - 1]:
                first.setdefault("accepted_28_incidence", age)
            if set(low["omit_J"]["originals"]) != set(low["omit_M"]["originals"]):
                first.setdefault("different_original_domains", age)
        stages.append({"birth": age, "law": births[age - 1], "signed": signed})
        previous = low
    ends = {q: first_failed_transport(s, base, births, q) for q in Q_WORDS}
    return {"first": first, "stages": stages, "survivor_routes": ends}


def calibration(s, base, births, refs):
    cases = record(COUNTERFACTUAL, f"research/{OLDER}/same_pair/result.json", refs)
    require(cases["actual_prefix_sha256"] == WHOLE_ID and cases["largest_birth_examined"] == 25
            and not cases["physical_draws_made"], "wrong archived comparison")
    census = record(COUNTERFACTUAL, f"research/{OLDER}/repeat_offers/offers.json.gz", refs)
    archived, = (v for v in census["cases"] if v["case"] == "registered group 2")
    preserving = [r for r in archived["offers"] if r[2] == [True, True]]
    lawful = [r for r in preserving if r[3]["passes"]]
    require(len(preserving) == 36 and len(lawful) == 13 and all(HELD in r[0] for r in preserving),
            "closed immediate-repeat census disagrees with source transport")
    counts = {}
    for label in ("stage_24", "observed", "static"):
        added = [] if label == "stage_24" else [cases["tested_cases"][label]["knot"]]
        raw = branches(base, births + tuple(map(tuple, added)))
        finite = {}
        for q in Q_WORDS:
            arrays = {a: all_source_states(s, stage, q) for a, stage in raw.items()}
            oriented = {(v ^ MASK) for v in arrays["omit_M"]}
            finite[q] = {"M_states": [hex(v) for v in sorted(arrays["omit_M"])],
                         "J_states": [hex(v) for v in sorted(arrays["omit_J"])],
                         "matched_full_pairs": len(oriented & arrays["omit_J"]),
                         "flip_bijection": oriented == arrays["omit_J"]}
            if label == "stage_24":
                require(oriented and oriented == arrays["omit_J"], "exhaustive stage-24 equivalence failed")
        counts[label] = {"added": added, "all_signed_state_sets": finite,
                         "trajectory": trajectory(s, base, births, added)}
    return {"method": "two already sealed writes at 25 only", "full_stage24_names": 30,
            "published_semantic_immediate_repeats_preserving_D_J": len(preserving),
            "published_gate_legal_subset": len(lawful), "all_immediate_preservers_used_28": True,
            "cases": counts}


def write_receipt(name, result, check=False):
    encoded = json.dumps(result, separators=(",", ":"), sort_keys=True) + "\n"
    path = HERE / name
    if check:
        if path.exists():
            require(path.read_text() == encoded, f"stored {name} differs")
        else:
            path.write_text(encoded)
    print(name, sha256(encoded.encode()).hexdigest())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    refs = {}
    source = helpers(refs)
    lower, prefix = origin(source, refs)
    result = calibration(source, lower, prefix, refs)
    write_receipt("historical.json", {"references": refs, **result}, a.write)
