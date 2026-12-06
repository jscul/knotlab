"""Calibrate the handoff on recorded J/L/M outcomes and exact quartet fixtures."""

import argparse
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from subprocess import check_output
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from novelty import QUARTET, allowed_after, classify
from second import ROOT, native, prepare, require


PREFIX = "GROWN-RECURSION-20261205-001"
J = "75ad2235357e8b9abe8fe18001ce6758b01d8e4f"
L = "be77c53e887ec501e3e1d933c138d3fc07120c51"
M = "6e3b4a087a5bc476df8fe35cd252ba6a79194f78"


def read(seal, letter, family, name):
    ticket = PREFIX + letter
    path = f"artifacts/{ticket}/{ticket}-E001_{family}/{name}"
    blob = check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)
    return json.loads(gzip.decompress(blob) if path.endswith(".gz") else blob), {"seal": seal, "path": path, "sha256": sha256(blob).hexdigest()}


def load(path, spec_name):
    declared = check_output(["git", "show", f"{J}:{path.relative_to(ROOT)}"], cwd=ROOT)
    require(declared == path.read_bytes(), "A closed comparison module differs from its registered version")
    spec = spec_from_file_location(spec_name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def j_reader():
    ticket = PREFIX + "J"
    family = ROOT / "experiments" / ticket / f"{ticket}-E001_unselected"
    absent = object()
    older = sys.modules.get("physical", absent)
    sys.modules["physical"] = load(family / "physical.py", "weighted_second_j_archived_physical")
    try:
        return load(family / "receiving.py", "weighted_second_j_archived_receiving")
    finally:
        if older is absent:
            del sys.modules["physical"]
        else:
            sys.modules["physical"] = older


def role_proof(result):
    return {name: role for name, role in result["reader"]._reader.origin["layouts"].items()}


def first_enroll():
    source, a = read(L, "L", "free_marks", "sources/group-4.json.gz")
    ledger, b = read(L, "L", "free_marks", "suffixes/rep-1-group-4/physical.json.gz")
    origin = source["origin"]
    reader = j_reader().Receiver(origin)
    base, births, events = tuple(map(tuple, origin["base"])), list(map(tuple, origin["births"])), list(origin["events"])
    first = None
    for event in ledger["absolute_accepted_events"]:
        require(first is None, "The fixture continued after its first actual passing-up")
        knot = tuple(event["knot"])
        first = reader.observe(event["birth"], knot, reader.stage + (knot,), offer=event)
        births.append(knot)
        events.append(event)
    require(json.dumps(first) == json.dumps(ledger["decision"]) and first["birth"] == 80, "The actual archived J receiver first mark differs")
    enrolled = prepare(base, births, events, reader, first)
    require(enrolled["passes"], "The archived actual first mark failed its lawful matched enrollment")
    altered = events[:-1] + [events[-1] | {"origin": "licensed_alternate", "drawn": False, "raw_draw": None}]
    try:
        prepare(base, births, altered, reader, first)
    except ValueError:
        refused_unoffered = True
    else:
        raise ValueError("An unoffered comparison was enrolled as a real first mark")
    expected = native().fixed()
    remap = {"bare_first_use": "bare_80", "fresh_true_first_use": "fresh_true_80", "fresh_null_first_use": "fresh_null_80"}
    roster = role_proof(enrolled)
    for label, record in roster.items():
        counterpart = expected["layouts"][remap.get(label, label)]
        normalize = lambda x: json.dumps(x, sort_keys=True, separators=(",", ":"))
        require(normalize(record) == normalize(counterpart), f"The re-enrolled actual stage changes the archived paid {label} layout")
    return enrolled, {"prior_source": a, "actual_first_tape": b, "qualified_birth": 80, "mark": first,
                      "enrollment_roles": list(roster), "selected_anchor": enrolled["enrollment"]["first_local_payment"]["selection"],
                      "earlier_lower": enrolled["enrollment"]["original_lower_knot"], "unoffered_rejected": refused_unoffered}


def earlier_negative(enrolled, *, full=False):
    tape, ref = read(M, "M", "continue", "rung-0/physical.json.gz")
    readout, rec = read(M, "M", "continue", "rung-0/readings.json.gz")
    source = enrolled["reader"]
    test = source.clone()
    require(test.menu()["qualified_spellings"] == 0 and "permanent_zero" not in test.menu(), "The unintroduced holder makes an empty opening, not an immutable stop")
    required = "omit_D"
    for event, issued in zip(tape["segment_absolute_accepted_events"], readout["steps"], strict=True):
        if full:
            prospective = test.menu()
            require(not any(tuple(r["knot"]) == tuple(event["knot"]) and tuple(r["payer"]) == tuple(event["held_pair"]) for r in prospective["qualified"]),
                    "The closed negative unexpectedly selects a qualified menu entry")
        law = tuple(event["knot"])
        outcome = test.observe(event["birth"], law, test.stage + (law,), offer=event)
        require(outcome is None and source.age == 80, "The closed miss is counted as an actual later passing-up or mutates the parent particle")
        replayed = test._reader.steps[-1]
        require(replayed["birth"] == event["birth"] and issued["birth"] == event["birth"], "An archived accepted birth changes its chronology")
    ending = test.menu()["permanent_zero"]
    require(test.age == 110 and ending["already_unpaid"] == [required]
            and ending["first_paid_failure"]["payer"] == (1, 22) and not source._reader.first_paid_failure,
            "The independent payer failure or branch clone differs from the recorded negative")
    return {"actual_tape": ref, "issued_reader": rec, "new_accepted_archived": test.age - source.age,
            "end_birth": test.age, "first_unpaid": ending["first_paid_failure"], "continued_menu_replays": full,
            "all_clones_independent": source.age == 80 and source.stage != test.stage}


def novelty_cases():
    lost_a, lost_b = ("0000", "1111"), ("0101", "1010")
    keys = ({"reference": "archive_N_b58", "allowed_words": allowed_after(lost_a)},)
    one = classify((28, 29, 32, 45), allowed_after(lost_b), keys, complete_prior_comparison=True)
    other = classify((28, 29, 32, 45), allowed_after(("0000", "0001")), keys, complete_prior_comparison=True)
    require(one["relation_status"] == "equivalent_to_prior" and one["status"] == "unclassified" and other["status"] == "distinct_relation",
            "The novelty check conflates signed recoding, unresolved provenance and distinct relation type")
    proofs = {}
    for a, p in (("first", (0, 1)), ("second", (2, 3))):
        proofs[a] = {"reference": "synthetic_only", "origin_id": a, "birth": 1, "measured_axes": p,
                     "grown_axes": p, "causal_growth_ids": (a,), "independence_certificate": "synthetic test of verifier interface"}
    yes = classify((0, 1, 2, 3), allowed_after(lost_a), keys, birth=2, origin_claims=tuple(proofs), verify_origin=proofs.get)
    no = classify((0, 1, 2, 3), QUARTET, birth=2, origin_claims=tuple(proofs), verify_origin=proofs.get)
    overlapping = {k: proof | {"causal_growth_ids": ("same growth",)} for k, proof in proofs.items()}
    unresolved = classify((0, 1, 2, 3), allowed_after(lost_a), keys, birth=2, origin_claims=tuple(proofs), verify_origin=overlapping.get)
    require(yes["status"] == "binding_independently_grown_parts" and no["binding"] is None and unresolved["binding"] is None,
            "The composition check admits either a product or overlapping causal growth")
    return {"archived_complementary_loss_recoding": one, "different_two_word_shape": other,
            "synthetic_joint_and_product_controls": (yes, no, unresolved)}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--full-archived-menus", action="store_true")
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    start = perf_counter()
    seed, positive = first_enroll()
    result = {"actual_first_positive": positive, "actual_inherited_negative": earlier_negative(seed, full=args.full_archived_menus),
              "novelty": novelty_cases(), "unopened_physical_draws": 0, "seconds": perf_counter() - start}
    data = json.dumps(result, indent=2) + "\n"
    if args.output is None:
        print(data, end="")
    else:
        args.output.write_text(data, encoding="utf-8")
        print(json.dumps({"receipt": str(args.output), "sha256": sha256(data.encode()).hexdigest(), "wall_seconds": result["seconds"]}))
