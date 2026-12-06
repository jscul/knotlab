"""Read exact payer choices at listed direct-use stages after eight sealed misses."""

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
PARENT = "FREE-READING-AFTER-65-20261205-001"
PARENT_SEAL = "3a2e1cbab25a078bbb4dba20ecf5b9d5881c5b4e"
OLDER = "FREE-READING-FROM-58-20261205-001"
OLDER_SEAL = "311ac657c4a46d35f66fc054f17dffd50480d119"
MARK, END, GROUPS = 99, 146, tuple(range(8))
SEED_START = 202612053391000
OPTIONS = HERE.parent / "one_birth/options.json"
ROLE_KEYS = {"all_fourteen": "all_seventeen", "governing_ten": "governing_thirteen",
             "first_fourteen_blocker": "first_seventeen_blocker", "first_ten_blocker": "first_thirteen_blocker"}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def archive(revision, path):
    need(re.fullmatch(r"[0-9a-f]{40}", revision) is not None, "Use a full Git revision for archived inputs")
    raw = check_output(["git", "show", f"{revision}:{path.as_posix()}"], cwd=ROOT)
    return raw, {"revision": revision, "path": path.as_posix(), "sha256": sha256(raw).hexdigest()}


def record(revision, path):
    raw, reference = archive(revision, path)
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw), reference


def module(label, revision, path):
    raw, _ = archive(revision, path)
    source = ROOT / path
    need(source.read_bytes() == raw, f"The frozen module differs: {path}")
    spec = spec_from_file_location(f"_391_static_{label}", source)
    item = module_from_spec(spec)
    spec.loader.exec_module(item)
    return item


def prior_checks():
    return (module(label, revision, Path("research") / ticket / "one_birth_payment/check.py")
            for label, ticket, revision in (("parent_payment", PARENT, PARENT_SEAL), ("older_payment", OLDER, OLDER_SEAL)))


def stream_path(index):
    return Path("artifacts") / FAMILY / "streams" / f"stream-{index}"


def negative_stops(release):
    rows, references = [], []
    for stream in GROUPS:
        row, reference = record(release, stream_path(stream) / "stop.json")
        need(row["stream"] == stream and row["seed"] == SEED_START + stream and row["winner"] is None
             and row["start"] == MARK and row["end"] == END and row["new_births"] == END - MARK
             and row["stop"] == "47_birth_cap", "Static payment requires eight sealed negative cap stops")
        rows.append(row)
        references.append(reference)
    need(len({row["code_seal"] for row in rows}) == len({row["design_seal"] for row in rows}) == 1,
         "The saved histories belong to different executable or registration seals")
    return rows, references


def options(path, release, revision):
    if revision is None:
        raw = path.read_bytes()
        reference = {"path": path.relative_to(ROOT).as_posix(), "sha256": sha256(raw).hexdigest()}
    else:
        raw, reference = archive(revision, path.relative_to(ROOT))
    data = json.loads(raw)
    need(data.get("release", release) == release and data.get("new_random_draws", 0) == 0,
         "The option list belongs to a different sealed run")
    by_prefix, seen = defaultdict(list), set()
    for row in data["options"]:
        stream, birth, knot = row["stream"], row["birth"], tuple(row["knot"])
        key = (stream, birth, knot)
        need(type(stream) is int and stream in GROUPS and type(birth) is int and MARK < birth <= END
             and len(knot) == 3 and all(type(v) is int and v >= 0 for v in knot)
             and knot == tuple(sorted(set(knot))) and key not in seen, "An option is duplicated or outside the registered stage domain")
        by_prefix[stream, birth].append((knot, row.get("panels", [])))
        seen.add(key)
    return by_prefix, reference


def source_roles(reader, fixed, engine):
    cursor = reader.start(fixed["base"], fixed["births"], fixed["events"])
    receipt = cursor.receipts()
    order, thirteen = (tuple(receipt[key]) for key in ("primary_paid_roles", "governing_thirteen_roles"))
    maps = {name: cursor.arms[name] for name in order}
    initial = {name: engine.digest(arm.stage) for name, arm in maps.items()}
    need(order == reader.ALL_SEVENTEEN and set(order) == set(maps) == set(cursor.arms) and len(order) == 17
         and len(thirteen) == len(set(thirteen)) == 13 and set(thirteen) <= maps.keys() and order[0] == thirteen[0] == "physical"
         and receipt["fork_stage_sha256"] == engine.digest(fixed["stage"]) and receipt["initial_paid_stage_sha256"] == initial
         and all(arm.first_failure is None for arm in maps.values()), "The seventeen paid roots disagree with the fixed source")
    return order, thirteen, maps, initial


def saved_history(release, index, stop, fixed, order, thirteen, initial, engine):
    path = stream_path(index)
    tape, tape_ref = record(release, path / "physical.json")
    paid, paid_ref = record(release, path / "readings.json.gz")
    need(tape["group"] == index and tape["seed"] == stop["seed"] and tape["origin"] == fixed["reference"]
         and tape["birth_offset"] == paid["start"] == MARK and tape["terminal_absolute_birth"] == paid["end"] == END
         and tape["whole_source_stage"] == paid["fork_stage_sha256"] == engine.digest(fixed["stage"])
         and len(tape["raw"]) == stop["new_offers"] and tape["raw_sha256"] == engine.digest(tape["raw"])
         and tape["stage_sha256"] == stop["stage_sha256"] and tape["stop"] == "cap" and tape["decision"] is None
         and paid["decision"] is None and tuple(paid["primary_paid_roles"]) == order
         and tuple(paid["governing_thirteen_roles"]) == thirteen and paid["initial_paid_stage_sha256"] == initial,
         "The archived physical and paid histories have different origins, roles or terminal stops")
    accepted = [row for row in tape["raw"] if row[5] == "accepted"]
    need(len(accepted) == len(paid["retained_steps"]) == stop["new_births"], "The accepted and paid clocks have different lengths")
    for local, (raw, event) in enumerate(zip(accepted, tape["accepted_events"], strict=True), 1):
        need(event["absolute_birth"] == event["birth"] == MARK + local and event["local_birth"] == local
             and raw == [event["raw_draw"], local, event["held_pair"], event["third"], event["knot"], "accepted", event["gate_reason"]],
             "An archived accepted payer or stage clock differs from its raw row")
    return tape, paid, {"physical": tape_ref, "payments": paid_ref}


def reached_holders(reader, parent, fixed, tape, paid):
    slot = reader.SLOT
    need(slot == 1 and reader.T == (46, 4, 44, 58), "The negative diagnostic must retain all three grown distinctions")
    for (age, holders), demo in zip(parent.eligible_reuses(fixed, tape), paid["prefixes"], strict=True):
        wanted = [(h, born, slot, reader.T[:slot] + (h,) + reader.T[slot + 1:]) for h, born in holders.items()]
        observed = [(row["holder"], row["holder_birth"], row["slot"], tuple(row["axes"])) for row in demo["panels"]]
        need(demo["birth"] == age and tuple(demo["eligible_holders"]) == tuple(holders) and observed == wanted,
             "The archived reader differs from the actually reused holders and their registered slot")
        yield age, holders


def new_role_names(row):
    return {ROLE_KEYS.get(key, key): value for key, value in row.items()}


def evaluate(release, stops, wanted, groups, fixed, reader, parent, older, engine, roles):
    started = perf_counter()
    order, thirteen, maps, initial = roles
    old = reader.engine.source.old_gates
    snapshots, events, holders, refs, raw_prefixes = {}, {}, {}, {}, defaultdict(list)
    for stream in sorted({stream for stream, _ in wanted}):
        tape, paid, refs[stream] = saved_history(release, stream, stops[stream], fixed, order, thirteen, initial, engine)
        ages = {age for group, age in wanted if group == stream}
        taken = older.prebirths(reader, old, engine, fixed, maps, tape, paid, ages)
        snapshots.update({(stream, age): row for age, row in taken.items()})
        holders.update({(stream, age): reused for age, reused in reached_holders(reader, parent, fixed, tape, paid) if age in ages})
        events.update({(stream, event["birth"]): event for event in tape["accepted_events"] if event["birth"] in ages})
        for raw in tape["raw"]:
            if MARK + raw[1] in ages:
                raw_prefixes[stream, MARK + raw[1]].append(raw)
    index_seconds = perf_counter() - started
    began = perf_counter()
    book = old.GateBook()
    knots, spellings, details = [], [], []
    for key in wanted:
        stream, age = key
        for knot, panels in sorted(groups[key]):
            entry, pairs, evidence = parent.evaluate_prefix_knot(stream, age, knot, snapshots[key], events[key], holders[key],
                                                               raw_prefixes[key], old, book, engine, maps, order, thirteen, older)
            need(all(panel["holder"] in entry["actual_holders_in_candidate"] and panel["slot"] == reader.SLOT for panel in panels),
                 "A listed panel does not use a holder actually read at the saved stage")
            knots.append({**entry, "listed_panels": panels})
            spellings.extend(pairs)
            details.extend(evidence)
    timing = {"index_saved_prefixes_s": index_seconds, "gate_evaluation_s": perf_counter() - began,
              "distinct_whole_stage_checks": len(book.proofs)}
    return knots, spellings, details, refs, timing


def run(release, option_path, option_release, *, pilot=False):
    started = perf_counter()
    stops, stop_refs = negative_stops(release)
    groups, option_ref = options(option_path, release, option_release)
    code = stops[0]["code_seal"]
    physical = module("physical", code, Path("experiments") / FAMILY / "physical.py")
    reader = module("reading", code, Path("experiments") / FAMILY / "reading.py")
    parent, older = prior_checks()
    fixed, engine = physical.fixed(), physical.registered()
    roles = source_roles(reader, fixed, engine)
    wanted = sorted(groups)[:1] if pilot else sorted(groups)
    knots, spellings, details, refs, timing = evaluate(release, stops, wanted, groups, fixed, reader, parent, older, engine, roles)
    counts = new_role_names(parent.counts(knots, spellings))
    timing.update(elapsed_s=perf_counter() - started)
    if pilot:
        return counts, timing
    need(len(knots) == sum(map(len, groups.values())), "A listed candidate escaped the funding check")
    order, thirteen, _, initial = roles
    payload = engine.encode([new_role_names(row) for row in details]) + b"\n"
    rows = [new_role_names(row) for row in spellings]
    blockers = Counter((row["first_seventeen_blocker"]["arm"], row["first_seventeen_blocker"]["reason"])
                       for row in rows if row["first_seventeen_blocker"])
    result = {"scope": "retrospective one-birth payment on listed actual-holder prefixes", "release": release,
              "new_proposal_draws": 0, "new_growth_histories": 0, "full_negative_stops": stop_refs,
              "inputs": {"options": option_ref, "physical_and_paid": refs, "initial_paid_stage_sha256": initial},
              "all_seventeen_roles": order, "governing_thirteen_roles": thirteen, "prefixes_tested": len(wanted), "counts": counts,
              "by_stream": {i: new_role_names(parent.counts([r for r in knots if r["stream"] == i],
                                                            [r for r in spellings if r["stream"] == i])) for i in GROUPS},
              "first_seventeen_blockers": [{"arm": a, "reason": r, "payers": n} for (a, r), n in sorted(blockers.items())],
              "knots": knots, "options": rows, "per_arm_receipts_sha256": sha256(payload).hexdigest()}
    details_path, summary = HERE / "receipts.json.gz", HERE / "result.json"
    if summary.exists():
        need(engine.encode(engine.read(summary)["evidence"]) == engine.encode(result)
             and gzip.decompress(details_path.read_bytes()) == payload, "The static payment audit changes on replay")
    else:
        details_path.write_bytes(gzip.compress(payload, mtime=0))
        engine.write_record(summary, {"evidence": result, "timing": timing})
    return counts, timing


def calibrate():
    """Independently reproduce one qualified B389 tip and both refusal modes."""
    start = perf_counter()
    parent, older = prior_checks()
    family = Path(PARENT) / f"{PARENT}-E001_free"
    physical = module("calibration_physical", PARENT_SEAL, Path("experiments") / family / "physical.py")
    reader = module("calibration_reader", PARENT_SEAL, Path("experiments") / family / "reading.py")
    prior_result, prior_reference = record(PARENT_SEAL, Path("research") / PARENT / "one_birth_payment/result.json")
    saved = prior_result["evidence"]
    release = saved["release"]
    stops, _ = parent.negative_stops(release)
    fixed, engine = physical.fixed(), physical.registered()
    order, ten, maps, initial = parent.role_roots(reader, fixed, engine)
    old = reader.engine.source.old_gates
    book = old.GateBook()
    checks = ((7, 99, (25, 46, 58), (25, 58), True, True),
              (7, 99, (4, 25, 58), (25, 58), False, False),
              (1, 71, (44, 46, 48), (44, 46), True, False))
    controls = []
    for stream in sorted({row[0] for row in checks}):
        tape, paid, refs = parent.saved_history(release, stream, stops[stream], fixed, order, ten, initial, engine)
        ages = {row[1] for row in checks if row[0] == stream}
        snapshots = older.prebirths(reader, old, engine, fixed, maps, tape, paid, ages)
        holders = dict(parent.reached_reuses(reader, fixed, tape, paid))
        for _, birth, knot, payer, physical_pass, full_pass in (row for row in checks if row[0] == stream):
            event = tape["accepted_events"][birth - 66]
            tried = [row for row in tape["raw"] if 65 + row[1] == birth]
            _, options, details = parent.evaluate_prefix_knot(stream, birth, knot, snapshots[birth], event, holders[birth],
                                                               tried, old, book, engine, maps, order, ten, older)
            result, = (row for row in options if row["payer"] == payer)
            expected, = (row for row in saved["options"] if (row["stream"], row["birth"], tuple(row["knot"]), tuple(row["payer"]))
                         == (stream, birth, knot, payer))
            proof, = (row for row in details if row["payer"] == payer)
            need(engine.encode(result) == engine.encode(expected) and (result["physical"], result["all_fourteen"]) == (physical_pass, full_pass),
                 "The payment adapter changes a sealed old benchmark")
            controls.append({**result, "references": refs, "arms": proof["arms"]})
    result = {"scope": "closed B389 comparison controls", "prior_audit": prior_reference, "controls": controls,
              "gate_checks": len(book.proofs), "new_proposal_draws": 0}
    elapsed = perf_counter() - start
    path = HERE / "calibration.json"
    if path.exists():
        need(engine.encode(engine.read(path)["evidence"]) == engine.encode(result), "Archived calibration changes on replay")
    else:
        engine.write_record(path, {"evidence": result, "elapsed_s": elapsed})
    return [{"stream": r["stream"], "birth": r["birth"], "knot": r["knot"], "payer": r["payer"], "physical": r["physical"],
             "all_fourteen": r["all_fourteen"], "first_blocker": r["first_fourteen_blocker"]} for r in controls], elapsed


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--release", help="Git revision sealing all eight negative physical and paid tapes")
    action.add_argument("--calibrate", action="store_true", help="Replay only the three known older payment controls")
    parser.add_argument("--options", type=Path, default=OPTIONS)
    parser.add_argument("--options-release", help="Optional separate revision sealing the structural list")
    parser.add_argument("--pilot", action="store_true", help="Time the first listed stage without writing receipts")
    args = parser.parse_args()
    print(json.dumps(calibrate() if args.calibrate else run(args.release, args.options.resolve(), args.options_release, pilot=args.pilot),
                     separators=(",", ":")))
