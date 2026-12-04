"""Replay the frozen counterfactual menu from the exact archived birth 875."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter
import sys

from pysat.solvers import Cadical195

from semantic_gate import OfferGate, admitted, clauses, model, pins
from stream import BASE_BIRTH, HOLDER, endpoint_menu


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = "FOLLOW-HOLDER-126-20261204-001"
OLD_DIR = ROOT / "artifacts" / OLD / (OLD + "-E001_next_reading")
OLD_HISTORY = OLD_DIR / "growth/history.json"
OLD_SHA = "ca9c0afe2b35a5863daa1f0e220ac8347dcfe18c4c1316b323d3573dcd4e49f5"
AUDITOR = ROOT / "research/PROSPECTIVE-HOLDER-20261204-001/independent"
sys.path.insert(0, str(AUDITOR))
from engine import INPUTS, atomic_record, compare_domains, exact, projected_holder, signed_twins
sys.path.pop(0)


SCOPE = HERE.parent.name
ARTIFACT = ROOT / "artifacts" / SCOPE / (SCOPE + "-E001_endpoint_and_continuation")
FROZEN = "7784623649d673764e9172c30d5775b99875117b"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_hashed(path, expected):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == expected, f"Source digest differs for {path}")
    return json.loads(raw)


def archive():
    source = read_hashed(OLD_HISTORY, OLD_SHA)
    base = exact.raw_knots(source["base"])
    births = exact.raw_knots(source["births"])
    stage = base + births
    require(len(base) == 32 and len(births) == BASE_BIRTH and len(exact.names(stage)) == 356
            and exact.stamp(stage) == source["stage_sha256"] and len(stage) == 907, "The archive does not identify the frozen endpoint")
    return source, base, births


def projected_port(laws, candidate):
    width = 1 + max(x for law in laws for x in law)
    cnf = list(clauses(laws)) + [(x + 1, -x - 1) for x in candidate if x >= width]
    allowed = {}
    with Cadical195(bootstrap_with=cnf) as solver:
        for word in exact.ALL3:
            if solver.solve(assumptions=pins(candidate, word)):
                state = model(solver)
                require(all(admitted(state, law) for law in laws) and exact.as_word(state, candidate) == word,
                        "A recovered model does not exhibit its claimed port projection")
                allowed[word] = hex(state)
    return allowed


def endpoint(pilot):
    source, base, births = archive()
    stage = base + births
    menu = endpoint_menu(stage)
    require(len(menu["fresh"]) == 2, "The endpoint does not have the frozen fresh-choice menu")
    gate = OfferGate(stage)
    before = projected_holder(stage, HOLDER)
    examined = {"fresh": [], "old": []}
    for kind in ("fresh", "old"):
        cap = 3 if pilot and kind == "old" else len(menu[kind])
        if kind == "old" and not pilot and any(x["gate"]["passes"] for x in examined["fresh"]):
            cap = 48
        for i, (candidate, support) in enumerate(menu[kind].items()):
            if i == cap:
                break
            start = perf_counter()
            verdict = gate.inspect(candidate)
            row = {"candidate": candidate, "held_pairs": support, "gate": verdict, "validation_wall_seconds": round(perf_counter() - start, 6)}
            if verdict["passes"]:
                after_stage = stage + (candidate,)
                witness = exact.reading_disagreement(after_stage, INPUTS, HOLDER)
                if witness is not None:
                    signed_twins(witness, after_stage, HOLDER)
                ports_before = projected_port(stage, candidate)
                ports_after = projected_port(after_stage, candidate)
                require(tuple(ports_before) == exact.ALL3 and tuple(ports_after) == exact.NAE3,
                        "The independently admitted candidate does not reproduce the raw eight-to-six relation")
                row.update(input_domains=compare_domains(before, projected_holder(after_stage, HOLDER)), post_opposed_states=witness,
                           port_witnesses_before=ports_before, port_witnesses_after=ports_after,
                           canonical=exact.canonical(candidate, exact.NAE3))
            examined[kind].append(row)
            if kind == "old" and verdict["passes"]:
                break
    return {"frozen_design_commit": FROZEN, "source_history_sha256": OLD_SHA, "source_stage_sha256": source["stage_sha256"],
            "status": "small timed pilot" if pilot else "registered endpoint comparison",
            "menu": {kind: {"triples": len(values), "types_with_support_pairs_sha256": exact.stamp(list(values.items()))}
                     for kind, values in menu.items()}, "examined": examined}


def compare_issued(result):
    issued = json.loads((ARTIFACT / "endpoint/summary.json").read_bytes())
    _, base, births = archive()
    laws = base + births
    menu = endpoint_menu(laws)
    published = {(tuple(k), kind == "fresh"): tuple(pairs) for kind, rows in menu.items() for k, pairs in rows.items()}
    blob = (ARTIFACT / "endpoint" / issued["roster"]["file"]).read_bytes()
    require(sha256(blob).hexdigest() == issued["roster"]["file_sha256"], "The issued endpoint menu has a different byte digest")
    found = json.loads(gzip.decompress(blob))
    recovered = {(tuple(row["knot"]), row["fresh"]): tuple(map(tuple, row["sponsoring_pairs"])) for row in found}
    require(len(found) == len(recovered) and recovered == published, "The complete issued menu omits, duplicates or changes a sponsored offer")
    require(issued["source_sha256"] == result["source_history_sha256"] == OLD_SHA, "The endpoint summary uses a different source")
    before = projected_holder(laws, HOLDER)
    certified = Counter()
    for label, checked in result["examined"].items():
        for row, verified in zip(issued[label], checked, strict=True):
            knot = tuple(row["knot"])
            require(knot == tuple(verified["candidate"]) and row["gate_pass"] == verified["gate"]["passes"],
                    "The reported ordered candidate or truth-table gate differs from the independently checked results")
            after = laws + (knot,)
            if not row["gate_pass"]:
                certificate = row["rejection"]
                triple = tuple(certificate["triple"])
                denied = certificate["required_missing_word"]
                state = int(certificate["before_state_hex"], 16)
                allowed_words = projected_port(after, triple)
                permitted = exact.NAE3 if triple in after else exact.ALL3
                require((triple in after) == certificate["written_after"] and denied in permitted and denied not in allowed_words
                        and tuple(allowed_words) == tuple(certificate["actual_after_words"])
                        and all(admitted(state, law) for law in laws) and exact.as_word(state, triple) == denied,
                        "A supplied rejection certificate does not satisfy the exact previous and next truth tables")
                certified["rejections"] += 1
                continue
            signed = row["opposite_126"]
            differ = signed_twins(signed["states_hex"], after, HOLDER)
            require((differ == 1 << HOLDER) == signed["differ_only_on_126"]
                    and (int(signed["states_hex"][0], 16) & ((1 << len(INPUTS)) - 1)) == int(signed["common_original_hex"], 16),
                    "The opposing pair does not satisfy the stated exact input")
            for phase, roster, words in (("before", laws, exact.ALL3), ("after", after, exact.NAE3)):
                states = row["port_states"][phase]
                require(tuple(sorted(states)) == words and all(all(admitted(int(state, 16), law) for law in roster)
                                                               and exact.as_word(int(state, 16), knot) == word for word, state in states.items()),
                        "A supplied exact port certificate is invalid")
            after_reading = projected_holder(after, HOLDER)
            transitions = []
            for original, old_mask in sorted(before.items()):
                current = after_reading.get(original, 0)
                if current != old_mask:
                    transitions.append({"original_hex": hex(original), "before": [b for b in (0, 1) if old_mask & (1 << b)],
                                        "after": [b for b in (0, 1) if current & (1 << b)]})
            require(row["input_changes"]["changed_originals"] == transitions and row["input_changes"]["after_inputs"] == len(after_reading),
                    "At least one original word identity or changed holder value differs")
            certified["accepted_with_words"] += 1
    chosen = next((r["candidate"] for r in result["examined"]["old"] if r["gate"]["passes"]), None)
    require(issued["first_legal_old"] == chosen and len(result["examined"]["old"]) == issued["old_actually_examined"],
            "The issued old-name comparison stops at the wrong lexicographic budget or result")
    return {"file_sha256": sha256((ARTIFACT / "endpoint/summary.json").read_bytes()).hexdigest(), "menu_rows_checked": len(found),
            "hold_sponsors_checked": sum(len(sponsors) for sponsors in recovered.values()), "candidate_certificates": dict(certified)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--compare-issued", action="store_true")
    args = parser.parse_args()
    target = HERE / ("endpoint_pilot.json" if args.pilot else "endpoint.json")
    result = json.loads(target.read_bytes()) if args.compare_issued else endpoint(args.pilot)
    if args.compare_issued:
        result["comparison_to_issued"] = compare_issued(result)
    atomic_record(target, result)
    for kind, rows in result["examined"].items():
        print(kind, len(rows), "accepted", [row["candidate"] for row in rows if row["gate"]["passes"]],
              "gate seconds", round(sum(row["validation_wall_seconds"] for row in rows), 3))
    print(target)


if __name__ == "__main__":
    main()
