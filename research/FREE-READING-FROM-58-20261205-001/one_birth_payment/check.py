"""Audit exact held payers and whole-stage gates on the saved one-birth options."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
FAMILY = Path(TICKET) / f"{TICKET}-E001_free"
RELEASE = "da45a66aab45f7ddc8043217a3207efe41bd1021"
CANDIDATES = HERE.parent / "one_birth/result.json"
FORK = HERE.parent / "reader/fork.json"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def archive(path):
    raw = check_output(["git", "show", f"{RELEASE}:{path.as_posix()}"], cwd=ROOT)
    return raw, {"revision": RELEASE, "path": path.as_posix(), "sha256": sha256(raw).hexdigest()}


def record(path):
    raw, reference = archive(path)
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw), reference


def module(name):
    path = Path("experiments") / FAMILY / f"{name}.py"
    raw, _ = archive(path)
    need((ROOT / path).read_bytes() == raw, f"Frozen implementation differs: {path}")
    spec = spec_from_file_location(f"_one_birth_payment_{name}", ROOT / path)
    result = module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def options():
    raw = CANDIDATES.read_bytes()
    census = json.loads(raw)
    found = defaultdict(lambda: defaultdict(set))
    sources = {}
    need(census["scientific_release"] == RELEASE and census["new_draws"] == 0, "The one-birth list has a different release")
    for row in census["streams"]:
        stream = row["stream"]
        sources[stream] = {name: row[name] for name in ("physical", "payments")}
        for orientation in row["prebirth_orientations"]:
            prefix = (stream, orientation["before_actual_birth"])
            for knot in orientation["funded_unwritten_triples"]:
                found[prefix][tuple(knot["knot"])].update(tuple(payer["held_pair"]) for payer in knot["payment_orientations"])
    need((len(found), sum(map(len, found.values())), sum(len(p) for knots in found.values() for p in knots.values())) == (32, 217, 234),
         "The exact saved prefix, knot or payer census has changed")
    return found, sources, {"path": CANDIDATES.relative_to(ROOT).as_posix(), "sha256": sha256(raw).hexdigest()}


def fork_layouts(reading, engine, fixed):
    fork, reference = record(FORK.relative_to(ROOT))
    order, seven = reading.ALL_ELEVEN, reading.GOVERNING_SEVEN
    need(tuple(fork["all_eleven"]) == order and tuple(fork["governing_seven"]) == seven and fork["birth"] == 58
         and fork["fork_stage_sha256"] == engine.digest(fixed["stage"]), "A fixed paid root differs from the sealed origin")
    maps = {name: reading.engine.Arm(name, layout["roster"], layout["shifts"], layout["private_bits"])
            for name, layout in fork["paid"].items()}
    for name, arm in maps.items():
        cut = set(fork["cuts"][name])
        literal = tuple(law for i, law in enumerate(fixed["stage"]) if i not in cut)
        proof = reading.transfer.layout_proof(arm, fixed["stage"], literal)
        saved = fork["paid"][name]
        need(engine.encode(proof) == engine.encode(saved["projection_at_fork"])
             and saved["gate_at_fork"]["passes"] and saved["gate_at_fork"]["ordered_stage_sha256"] == engine.digest(arm.stage),
             "A retained real identity or private lift changes at the fork")
    return order, seven, maps, reference


def history(index, refs, fixed, maps, engine):
    path = Path("artifacts") / FAMILY / "streams" / f"stream-{index}"
    physical, physical_ref = record(path / "physical.json")
    payments, payments_ref = record(path / "readings.json.gz")
    need(refs == {"physical": physical_ref, "payments": payments_ref}
         and physical["origin"] == fixed["reference"] and physical["group"] == index
         and physical["birth_offset"] == payments["start"] == 58 and physical["terminal_absolute_birth"] == payments["end"] == 105
         and physical["whole_source_stage"] == payments["fork_stage_sha256"] == engine.digest(fixed["stage"])
         and payments["initial_paid_stage_sha256"] == {name: engine.digest(arm.stage) for name, arm in maps.items()},
         "The saved inputs do not share the authenticated physical and paid roots")
    return physical, payments


def prebirths(reading, old, engine, fixed, maps, physical, payments, ages):
    """Index only the requested prebirth stages while authenticating stored legal writes."""
    source = reading.engine.source
    stage = fixed["stage"]
    rosters = {name: arm.stage for name, arm in maps.items()}
    stopped = {}
    index = {}
    actual_events = physical["accepted_events"]
    for law, event, paid in zip(physical["births"], actual_events, payments["retained_steps"], strict=True):
        age, law = event["birth"], tuple(law)
        width = source.width(stage)
        pair = tuple(event["held_pair"])
        if age in ages:
            index[age] = {"physical": stage, "rosters": dict(rosters), "prior_stops": dict(stopped), "width": width}
        source.validate_accepted(stage, law, stage + (law,), event, age)
        need(paid["birth"] == age and tuple(paid["knot"]) == law and tuple(paid["payer"]) == pair,
             "The chronological payment differs from its physical offer")
        for name, arm in maps.items():
            row = paid["arms"][name]
            if name in stopped:
                need(row["reason"] == "already_stopped" and row["first_failure"] == stopped[name], "A stopped arm restarted")
                continue
            roster = rosters[name]
            mapped_law, mapped_pair = arm.names(law), arm.names(pair)
            width_paid = width + len(arm.private_bits)
            funding = old.funding(roster, mapped_law, width_paid, mapped_pair)
            need(engine.encode(funding["aliases"]) == engine.encode(row["aliases"])
                 and row["before_sha256"] == engine.digest(roster) and row["mapped_knot"] == list(mapped_law)
                 and row["mapped_drawn"] == row["required_payer"] == list(mapped_pair)
                 and row["drawn_held"] == funding["original_pair_retained"] and row["passes"] == row["drawn_used"],
                 "A stored payer, private name map or before-stage hash disagrees")
            if row["drawn_held"]:
                gate = row["gate"]
                need(gate["ordered_stage_sha256"] == engine.digest(roster + (mapped_law,))
                     and payments["whole_stage_certificates"][gate["gate_key"]]["passes"] == gate["passes"] == row["passes"],
                     "A stored whole-stage result disagrees with the retained roster")
            if row["passes"]:
                rosters[name] = roster + (mapped_law,)
            else:
                need(row == payments["first_failures"][name], "The archived first refusal disagrees")
                stopped[name] = row
        stage += (law,)
        need(rosters["physical"] == stage, "An archived paid physical roster is not the actual stage")
        if age == max(ages):
            break
    need(index.keys() == ages, "Some requested prebirth stages are absent from the sealed history")
    return index


def test_payer(old, book, engine, maps, snapshot, knot, pair):
    """Test a single payer using exact clocked private identities and the registered gate."""
    width = snapshot["width"]
    rows = {}
    for name, arm in maps.items():
        roster = snapshot["rosters"][name]
        mapped, wanted = arm.names(knot), arm.names(pair)
        private = {v for v, *_ in arm.private_bits}
        need(private.isdisjoint(mapped) and all(v < width + len(private) for v in mapped),
             "A proposed real distinction aliases a private name")
        row = {"mapped_knot": mapped, "mapped_payer": wanted, "before_sha256": engine.digest(roster)}
        if name in snapshot["prior_stops"]:
            rows[name] = {**row, "passes": False, "reason": "already_stopped", "first_failure": snapshot["prior_stops"][name]}
            continue
        funding = old.funding(roster, mapped, width + len(private), wanted)
        row["payer_donor_indices"] = [donor["index"] for alias in funding["aliases"] if alias["held_pair"] == wanted
                                      for donor in alias["donors"]]
        if not row["payer_donor_indices"]:
            rows[name] = {**row, "passes": False, "reason": "exact_payer_unavailable", "alternative_payers": [a["held_pair"] for a in funding["aliases"]]}
            continue
        gate = book.check(roster + (mapped,))
        rows[name] = {**row, "passes": gate["passes"], "reason": None if gate["passes"] else "whole_stage_gate_failed", "gate": gate}
    return rows


def first_blocker(results, order):
    return next(({"arm": name, "reason": results[name]["reason"]} for name in order if not results[name]["passes"]), None)


def classify(stream, age, knot, pair, snapshot, contexts):
    old, book, engine, maps, seven, order = contexts
    detail = test_payer(old, book, engine, maps, snapshot, knot, pair)
    seven_failure, eleven_failure = first_blocker(detail, seven), first_blocker(detail, order)
    key = {"stream": stream, "before_actual_birth": age, "knot": knot, "payer": pair}
    summary = {**key, "physical": detail["physical"]["passes"], "governing_seven": seven_failure is None,
               "all_eleven": eleven_failure is None, "first_seven_blocker": seven_failure, "first_eleven_blocker": eleven_failure}
    return summary, {**key, "arms": detail}


def aggregate(rows):
    sets = {(r["stream"], r["before_actual_birth"], r["knot"]) for r in rows}
    return {"tested_prefix_knots": len(sets), "tested_payers": len(rows),
            **{label: {"prefix_knots": len({(r["stream"], r["before_actual_birth"], r["knot"]) for r in rows if r[label]}),
                       "payers": sum(r[label] for r in rows)} for label in ("physical", "governing_seven", "all_eleven")}}


def run(pilot):
    started = perf_counter()
    found, refs, options_ref = options()
    physical, reader = module("physical"), module("reading")
    fixed, engine = physical.fixed(), physical.registered()
    old = reader.engine.source.old_gates
    order, seven, maps, fork_ref = fork_layouts(reader, engine, fixed)
    snapshots = {}
    controls = []
    prefixes = sorted(found)
    if pilot:
        prefixes = prefixes[:1]
    for stream in sorted({s for s, _ in prefixes} | ({2, 3} if not pilot else set())):
        tape, paid = history(stream, refs[stream], fixed, maps, engine)
        if not pilot and stream in (2, 3):
            age = {2: 93, 3: 86}[stream]
            event = tape["accepted_events"][age - 59]
            controls.append(("actual_positive", stream, age, tuple(event["knot"]), tuple(event["held_pair"]), event["raw_draw"], event["gate_reason"]))
        if not pilot and stream == 2:
            for reason in ("word_scan", "three_held_laws"):
                draw, local, pair, _, knot, _, _ = next(row for row in tape["raw"] if row[5:] == ["rejected", reason])
                controls.append(("actual_refusal", stream, 58 + local, tuple(knot), tuple(pair), draw, reason))
        ages = {age for g, age in prefixes if g == stream} | {age for _, g, age, *_ in controls if g == stream}
        indexed = prebirths(reader, old, engine, fixed, maps, tape, paid, ages)
        snapshots.update({(stream, age): row for age, row in indexed.items()})
    pre_index_seconds = perf_counter() - started
    began = perf_counter()
    book = old.GateBook()
    contexts = (old, book, engine, maps, seven, order)
    summary, details = [], []
    for stream, age in prefixes:
        snapshot = snapshots[stream, age]
        for knot, payers in sorted(found[stream, age].items()):
            actual = old.funding(snapshot["physical"], knot, snapshot["width"])
            need(knot[-1] < snapshot["width"] and not snapshot["prior_stops"] and payers == {r["held_pair"] for r in actual["aliases"]},
                 "A candidate changed its exact paid prefix or existing-payer list")
            for pair in sorted(payers):
                verdict, receipt = classify(stream, age, knot, pair, snapshot, contexts)
                summary.append(verdict)
                details.append(receipt)
    benchmark = []
    for label, stream, age, knot, pair, draw, native_reason in controls:
        verdict, receipt = classify(stream, age, knot, pair, snapshots[stream, age], contexts)
        need((verdict["all_eleven"] if label == "actual_positive" else not verdict["physical"]), "An archived benchmark changes its registered verdict")
        benchmark.append({"control": label, "raw_draw": draw, "native_gate_reason": native_reason, **verdict})
        details.append({"control": label, **receipt})
    timing = {"prefix_index_seconds": pre_index_seconds, "gate_evaluation_seconds": perf_counter() - began,
              "unique_whole_stage_gate_calls": len(book.proofs), "elapsed_seconds": perf_counter() - started}
    counts = aggregate(summary)
    if pilot:
        return counts, benchmark, timing
    need(counts["tested_prefix_knots"] == 217 and counts["tested_payers"] == 234, "Some saved options escaped the gate audit")
    evidence = engine.encode(details) + b"\n"
    blockers = Counter((r["first_eleven_blocker"]["arm"], r["first_eleven_blocker"]["reason"])
                       for r in summary if r["first_eleven_blocker"])
    result = {"scope": "retrospective one-birth payment availability on an exact saved list", "release": RELEASE,
              "new_proposal_draws": 0, "new_histories": 0, "inputs": {"options": options_ref, "fork": fork_ref, "scored_archives": refs},
              "prefixes_tested": len(prefixes), "counts": counts, "by_stream": {i: aggregate([row for row in summary if row["stream"] == i]) for i in range(8)},
              "first_eleven_blockers": [{"arm": a, "reason": r, "payers": n} for (a, r), n in sorted(blockers.items())],
              "governing_seven_roles": seven, "all_eleven_roles": order, "benchmarks": benchmark,
              "details_gzip_payload_sha256": sha256(evidence).hexdigest(), "options": summary}
    detail_path, result_path = HERE / "receipts.json.gz", HERE / "result.json"
    if result_path.exists():
        need(engine.encode(engine.read(result_path)["evidence"]) == engine.encode(result)
             and gzip.decompress(detail_path.read_bytes()) == evidence, "The saved paid comparison changes on replay")
    else:
        detail_path.write_bytes(gzip.compress(evidence, mtime=0))
        engine.write_record(result_path, {"evidence": result, "timing": timing})
    return counts, benchmark, timing


if __name__ == "__main__":
    arguments = ArgumentParser()
    arguments.add_argument("--pilot", action="store_true", help="Audit only the first listed prefix, without writing a receipt")
    print(json.dumps(run(arguments.parse_args().pilot), separators=(",", ":")))
