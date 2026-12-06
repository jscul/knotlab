"""Audit held-pair spellings of listed one-birth alternatives on sealed negative tapes."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import re
from subprocess import check_output
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
FAMILY = Path(TICKET) / f"{TICKET}-E001_free"
PARENT = "FREE-READING-FROM-58-20261205-001"
PARENT_SEAL = "311ac657c4a46d35f66fc054f17dffd50480d119"
MARK, END, GROUPS = 65, 112, tuple(range(8))
OPTIONS = HERE.parent / "one_birth/options.json"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def archive(revision, path):
    need(re.fullmatch(r"[0-9a-f]{40}", revision) is not None, "Use the full Git seal for the saved tapes")
    raw = check_output(["git", "show", f"{revision}:{path.as_posix()}"], cwd=ROOT)
    return raw, {"revision": revision, "path": path.as_posix(), "sha256": sha256(raw).hexdigest()}


def record(revision, path):
    raw, reference = archive(revision, path)
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw), reference


def module(name, revision, path):
    raw, _ = archive(revision, path)
    source = ROOT / path
    need(source.read_bytes() == raw, f"The frozen module differs: {path}")
    spec = spec_from_file_location(f"_after_65_payment_{name}", source)
    item = module_from_spec(spec)
    spec.loader.exec_module(item)
    return item


def stream_path(index):
    return Path("artifacts") / FAMILY / "streams" / f"stream-{index}"


def negative_stops(release):
    """Establish that the registered trigger for the diagnostic is met."""
    rows = []
    references = []
    for i in GROUPS:
        row, reference = record(release, stream_path(i) / "stop.json")
        need(row["stream"] == i and row["seed"] == 202612052389000 + i and row["winner"] is None
             and row["start"] == MARK and row["end"] == END and row["new_births"] == END - MARK
             and row["stop"] == "47_birth_cap", "Static payment requires all eight sealed negative terminations")
        rows.append(row)
        references.append(reference)
    need(len({row["code_seal"] for row in rows}) == len({row["design_seal"] for row in rows}) == 1,
         "The saved histories have different registrations or executable seals")
    return rows, references


def options(path, release, revision=None):
    if revision is None:
        raw = path.read_bytes()
        reference = {"path": path.relative_to(ROOT).as_posix(), "sha256": sha256(raw).hexdigest()}
    else:
        raw, reference = archive(revision, path.relative_to(ROOT))
    groups = defaultdict(list)
    seen = set()
    data = json.loads(raw)
    need(data.get("release", release) == release and data.get("new_random_draws", 0) == 0,
         "The option list belongs to a different set of proposal tapes")
    for row in data["options"]:
        stream, birth, knot = row["stream"], row["birth"], tuple(row["knot"])
        need(type(stream) is int and stream in GROUPS and type(birth) is int and MARK < birth <= END
             and len(knot) == 3 and all(type(v) is int and v >= 0 for v in knot)
             and knot == tuple(sorted(set(knot))), "A listed closing option is outside the registered stage domain")
        key = (stream, birth, knot)
        need(key not in seen, "The listed options are not deduplicated by stream, birth and knot")
        groups[stream, birth].append((knot, row.get("panels", [])))
        seen.add(key)
    return groups, reference


def role_roots(reader, fixed, engine):
    source = reader.start(fixed["base"], fixed["births"], fixed["events"])
    receipt = source.receipts()
    order = tuple(receipt["primary_paid_roles"])
    ten = tuple(receipt["governing_ten_roles"])
    maps = {name: source.arms[name] for name in order}
    need(len(order) == len(maps) == 14 and set(order) == set(source.arms) and order[0] == "physical"
         and len(ten) == len(set(ten)) == 10 and set(ten) <= set(order) and ten[0] == "physical"
         and receipt["fork_stage_sha256"] == engine.digest(fixed["stage"]), "The enrolled paid roots differ from the registered fork")
    need(receipt["initial_paid_stage_sha256"] == {name: engine.digest(arm.stage) for name, arm in maps.items()}
         and all(arm.first_failure is None for arm in maps.values()), "A paid fork root differs from its receipt or never started")
    return order, ten, maps, receipt["initial_paid_stage_sha256"]


def saved_history(release, index, stop, fixed, order, ten, initial, engine):
    directory = stream_path(index)
    tape, physical_ref = record(release, directory / "physical.json")
    paid, paid_ref = record(release, directory / "readings.json.gz")
    need(tape["group"] == index and tape["seed"] == stop["seed"] and tape["origin"] == fixed["reference"]
         and tape["birth_offset"] == paid["start"] == MARK and tape["terminal_absolute_birth"] == paid["end"] == END
         and tape["whole_source_stage"] == paid["fork_stage_sha256"] == engine.digest(fixed["stage"])
         and len(tape["raw"]) == stop["new_offers"] and tape["raw_sha256"] == engine.digest(tape["raw"])
         and tape["stage_sha256"] == stop["stage_sha256"] and tape["stop"] == "cap" and tape["decision"] is None
         and paid["decision"] is None and tuple(paid["primary_paid_roles"]) == order and tuple(paid["governing_ten_roles"]) == ten
         and paid["initial_paid_stage_sha256"] == initial, "The physical and paid tapes do not share the authenticated negative run")
    accepted_raw = [row for row in tape["raw"] if row[5] == "accepted"]
    need(len(accepted_raw) == len(paid["retained_steps"]) == stop["new_births"], "The saved accepted clock has a different length")
    for local, (raw, event) in enumerate(zip(accepted_raw, tape["accepted_events"], strict=True), 1):
        need(event["absolute_birth"] == event["birth"] == MARK + local and event["local_birth"] == local
             and raw == [event["raw_draw"], local, event["held_pair"], event["third"], event["knot"], "accepted", event["gate_reason"]],
             "The original paid draw disagrees with the actual proposal tape")
    return tape, paid, {"physical": physical_ref, "payments": paid_ref}


def eligible_reuses(fixed, tape):
    names = set().union(*fixed["stage"])
    born = {}
    for event in tape["accepted_events"]:
        law, age = set(event["knot"]), event["birth"]
        yield age, {h: born[h] for h in sorted(law) if h in born}
        born.update((h, age) for h in law - names)
        names |= law


def reached_reuses(reader, fixed, tape, paid):
    """Independently match the actually reused holders and their two saved readings."""
    for (age, holders), receipt in zip(eligible_reuses(fixed, tape), paid["prefixes"], strict=True):
        expected = [(h, slot, born, reader.S[:slot] + (h,) + reader.S[slot + 1:])
                    for h, born in holders.items() for slot in reader.SLOTS]
        recorded = [(row["holder"], row["slot"], row["holder_birth"], tuple(row["axes"])) for row in receipt["panels"]]
        need(receipt["birth"] == age and tuple(receipt["eligible_holders"]) == tuple(holders) and expected == recorded,
             "The saved direct-use readings differ from the two registered slots on actual reused holders")
        yield age, holders


def evaluate_prefix_knot(stream, age, knot, snapshot, event, actual_holders, tried, old, book, engine, maps, order, ten, previous):
    width = snapshot["width"]
    holders = {h: born for h, born in actual_holders.items() if h in knot}
    need(knot not in snapshot["physical"] and knot[-1] < width and holders,
         "A listed knot is written, contains a fresh distinction, or misses the actually reused holder")
    found = old.funding(snapshot["physical"], knot, width)
    options = []
    evidence = []
    actual_pair = tuple(event["held_pair"])
    key = {"stream": stream, "birth": age, "knot": knot}
    for option in found["aliases"]:
        pair = option["held_pair"]
        detail = previous.test_payer(old, book, engine, maps, snapshot, knot, pair)
        block_ten = previous.first_blocker(detail, ten)
        block_fourteen = previous.first_blocker(detail, order)
        drawn = [raw for raw in tried if tuple(raw[2]) == pair and tuple(raw[4]) == knot]
        physical = detail["physical"]["passes"]
        need(all(raw[3] == option["third"] and raw[5] == ("accepted" if physical else "rejected") for raw in drawn),
             "The exact registered gate disagrees with a real raw offer at this prefix")
        same_pair = pair == actual_pair
        row = {**key, "payer": pair, "third": option["third"], "same_actual_pair": same_pair,
               "different_third_on_actual_pair": same_pair and option["third"] != event["third"],
               "same_actual_write": same_pair and option["third"] == event["third"],
               "physical": physical, "all_fourteen": block_fourteen is None, "governing_ten": block_ten is None,
               "first_fourteen_blocker": block_fourteen, "first_ten_blocker": block_ten,
               "recorded_matching_raw_draws": [raw[0] for raw in drawn]}
        options.append(row)
        evidence.append({**row, "before_stage_sha256": engine.digest(snapshot["physical"]),
                         "actual_raw_matches": drawn, "arms": detail})
    primary = {**key, "before_stage_sha256": engine.digest(snapshot["physical"]), "observed_write": event,
               "actual_holders_in_candidate": holders, "held_payers": [row["payer"] for row in options],
               "arms_already_stopped": list(snapshot["prior_stops"]),
               "same_actual_pair_available": any(row["same_actual_pair"] for row in options)}
    return primary, options, evidence


def counts(knots, options):
    outcomes = {label: {"prefix_knots": len({(r["stream"], r["birth"], r["knot"]) for r in options if r[label]}),
                        "payers": sum(r[label] for r in options),
                        "same_actual_pair": sum(r[label] and r["same_actual_pair"] for r in options),
                        "different_third_on_actual_pair": sum(r[label] and r["different_third_on_actual_pair"] for r in options)}
                for label in ("physical", "governing_ten", "all_fourteen")}
    return {"listed_prefix_knots": len(knots), "payers": len(options), "without_held_pair": sum(not r["held_payers"] for r in knots),
            "same_actual_pair": sum(r["same_actual_pair"] for r in options),
            "different_third_on_actual_pair": sum(r["different_third_on_actual_pair"] for r in options), **outcomes}


def run(release, candidate_path, candidate_release=None, *, pilot=False):
    began = perf_counter()
    stops, stop_refs = negative_stops(release)
    groups, option_ref = options(candidate_path, release, candidate_release)
    code = stops[0]["code_seal"]
    physical = module("physical", code, Path("experiments") / FAMILY / "physical.py")
    reader = module("reading", code, Path("experiments") / FAMILY / "reading.py")
    previous = module("parent_payment", PARENT_SEAL, Path("research") / PARENT / "one_birth_payment/check.py")
    older_reader = module("parent_reading", PARENT_SEAL, Path("experiments") / PARENT / f"{PARENT}-E001_free/reading.py")
    fixed, engine = physical.fixed(), physical.registered()
    order, ten, maps, initial = role_roots(reader, fixed, engine)
    old = older_reader.engine.source.old_gates
    snapshots, actual, holders, tape_refs, raw_before = {}, {}, {}, {}, defaultdict(list)
    wanted = sorted(groups)
    if pilot:
        wanted = wanted[:1]
    for stream in sorted({stream for stream, _ in wanted}):
        tape, paid, tape_refs[stream] = saved_history(release, stream, stops[stream], fixed, order, ten, initial, engine)
        ages = {age for g, age in wanted if g == stream}
        indexes = previous.prebirths(older_reader, old, engine, fixed, maps, tape, paid, ages)
        snapshots.update({(stream, age): taken for age, taken in indexes.items()})
        holders.update({(stream, age): reused for age, reused in reached_reuses(reader, fixed, tape, paid) if age in ages})
        actual.update({(stream, event["birth"]): event for event in tape["accepted_events"] if event["birth"] in ages})
        for raw in tape["raw"]:
            age = MARK + raw[1]
            if age in ages:
                raw_before[stream, age].append(raw)
    prefix_index_seconds = perf_counter() - began
    evaluated = perf_counter()
    book = old.GateBook()
    prefix_knots, rows, details = [], [], []
    for stream, age in wanted:
        for knot, panels in sorted(groups[stream, age]):
            summary, payers, evidence = evaluate_prefix_knot(stream, age, knot, snapshots[stream, age], actual[stream, age],
                                                             holders[stream, age], raw_before[stream, age], old, book,
                                                             engine, maps, order, ten, previous)
            need(all(panel["holder"] in summary["actual_holders_in_candidate"] and panel["slot"] in reader.SLOTS for panel in panels),
                 "A listed closing panel was not read at the corresponding actual birth")
            summary["listed_panels"] = panels
            prefix_knots.append(summary)
            rows.extend(payers)
            details.extend(evidence)
    totals = counts(prefix_knots, rows)
    timing = {"prefix_index_s": prefix_index_seconds, "gate_evaluation_s": perf_counter() - evaluated,
              "distinct_whole_stage_checks": len(book.proofs), "elapsed_s": perf_counter() - began}
    if pilot:
        return totals, timing
    need(len(prefix_knots) == sum(map(len, groups.values())), "A listed option escaped evaluation")
    evidence = engine.encode(details) + b"\n"
    blockers = Counter((row["first_fourteen_blocker"]["arm"], row["first_fourteen_blocker"]["reason"])
                       for row in rows if row["first_fourteen_blocker"])
    outcome = {"scope": "retrospective single-offer payment at reached direct-reuse prefixes", "release": release,
               "new_proposal_draws": 0, "new_growth_histories": 0, "full_negative_stops": stop_refs,
               "inputs": {"options": option_ref, "paid_and_physical": tape_refs, "initial_paid_stage_sha256": initial},
               "all_fourteen_roles": order, "governing_ten_roles": ten, "prefixes_tested": len(wanted),
               "counts": totals, "by_stream": {i: counts([r for r in prefix_knots if r["stream"] == i],
                                                           [r for r in rows if r["stream"] == i]) for i in GROUPS},
               "first_fourteen_blockers": [{"arm": a, "reason": r, "payers": n} for (a, r), n in sorted(blockers.items())],
               "knots": prefix_knots, "options": rows, "per_arm_receipts_sha256": sha256(evidence).hexdigest()}
    detail, summary = HERE / "receipts.json.gz", HERE / "result.json"
    if summary.exists():
        need(engine.encode(engine.read(summary)["evidence"]) == engine.encode(outcome)
             and gzip.decompress(detail.read_bytes()) == evidence, "The static payment receipt changes on replay")
    else:
        detail.write_bytes(gzip.compress(evidence, mtime=0))
        engine.write_record(summary, {"evidence": outcome, "timing": timing})
    return totals, timing


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--release", required=True, help="Git revision sealing all eight negative physical and paid tapes")
    parser.add_argument("--options", type=Path, default=OPTIONS)
    parser.add_argument("--options-release", help="Optional separate revision fixing the generated options list")
    parser.add_argument("--pilot", action="store_true", help="Time the first listed prebirth without writing any receipt")
    args = parser.parse_args()
    print(json.dumps(run(args.release, args.options.resolve(), args.options_release, pilot=args.pilot), separators=(",", ":")))
