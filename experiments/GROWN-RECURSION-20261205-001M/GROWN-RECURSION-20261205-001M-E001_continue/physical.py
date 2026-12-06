"""Continue only the L stream that actually reached birth 80."""

from argparse import ArgumentParser
from functools import cache
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
import random
import resource
from subprocess import check_output
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
L = "GROWN-RECURSION-20261205-001L"
L_DESIGN = "7621bf97500e2ad82c60dfb820e5e24ddde73dde"
L_CODE = "06fd44fcebddeb346b0b4dc2d0abc2a9745853f7"
L_SCIENCE = "be77c53e887ec501e3e1d933c138d3fc07120c51"
L_FAMILY = Path(L) / f"{L}-E001_free_marks"
L_OUTPUT = Path("artifacts") / L_FAMILY
L_WIN = L_OUTPUT / "suffixes/rep-1-group-4"
PREREG = Path("research") / TICKET / "preregistration.md"
CONTRACT = HERE.relative_to(ROOT) / "contract.json"
OUTPUT = ROOT / "artifacts" / TICKET / HERE.name
OFFSET = 68
START = 80
CAP = 47
RUNGS = (0, 1, 2)


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def sealed(revision, path):
    raw = check_output(["git", "show", f"{revision}:{path.as_posix()}"], cwd=ROOT)
    return raw, {"seal": revision, "path": path.as_posix(), "sha256": sha256(raw).hexdigest()}


def decoded(raw, path):
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def sealed_json(revision, path):
    raw, ref = sealed(revision, path)
    return decoded(raw, path), ref


def plain(value):
    return json.loads(json.dumps(value))


def write(path, value):
    return l_marks().j_job.write(path, value)


@cache
def l_marks():
    relative = Path("experiments") / L_FAMILY / "marks.py"
    path = ROOT / relative
    require(path.read_bytes() == sealed(L_CODE, relative)[0], "The inherited L source adapter differs from its freeze")
    spec = spec_from_file_location("m_l_mark_source", path)
    module = module_from_spec(spec)
    previous = sys.modules.get("physical")
    shadowed = getattr(previous, "__file__", None) == __file__
    if shadowed:
        del sys.modules["physical"]
    try:
        spec.loader.exec_module(module)
    finally:
        if shadowed:
            sys.modules["physical"] = previous
    return module


def engine():
    return l_marks().j_physical.registered()


def stamp(value):
    return engine().digest(value)


@cache
def starting_tape():
    """Authenticate precisely the archived winning L tape and its complete input."""
    path = L_WIN / "physical.json.gz"
    tape, tape_ref = sealed_json(L_SCIENCE, path)
    stop, stop_ref = sealed_json(L_SCIENCE, L_WIN / "stop.json")
    source, source_ref = sealed_json(L_SCIENCE, L_OUTPUT / "sources/group-4.json.gz")
    seeds, seed_ref = sealed_json(L_DESIGN, Path("research") / L / "seeds.json")
    row = seeds["streams"][2]
    base = tuple(map(tuple, source["origin"]["stage"]))
    births = tuple(map(tuple, tape["births"]))
    stage = base + births
    require(row == {"replicate": 1, "source_group": 4, "seed": tape["seed"]}
            and stop["rank"] == 2 and stop["seed"] == tape["seed"] and stop["status"] == "provisional_primary"
            and tape["starting_accepted_position"] == 0 and source["birth"] == OFFSET and tape["birth_offset"] == OFFSET
            and stop["end"] == tape["terminal_absolute_birth"] == START and len(tape["raw"]) == 49
            and len(births) == tape["terminal_birth"] == START-OFFSET and tape["stop"] == "observer"
            and tape["decision"] == stop["decision"] and tuple(stop["decision"]["knot"]) == (33, 40, 48)
            and tuple(stop["decision"]["payer"]) == (33, 48) and tape["raw"][-1] == [49, 12, [33, 48], 40, [33, 40, 48], "accepted", "word_scan"]
            and len(source["origin"]["events"]) == OFFSET and source["reference"]["stage_sha256"] == stamp(base) == tape["whole_source_stage"]
            and tape["stage_sha256"] == stamp(stage) and tape["raw_sha256"] == stamp(tape["raw"]),
            "The archived evidence is not the one completed winning L proposal stream")
    require(tape["absolute_accepted_events"] == [l_marks().event_at(e, OFFSET, i) for i, e in enumerate(tape["accepted_events"], 1)],
            "The archived accepted events have inconsistent seed-local and absolute clocks")
    checkpoint_eligible(tape)
    return {"base": base, "stage": stage, "tape": tape, "mark": stop["decision"], "source": source,
            "refs": {"physical": tape_ref, "stop": stop_ref, "source": source_ref, "seed_register": seed_ref}}


def checkpoint_eligible(tape):
    checkpoint = tape["checkpoint"]
    require(len(tape["births"]) == tape["terminal_birth"] == checkpoint["at_birth"]
            and len(tape["raw"]) == checkpoint["at_raw_draw"] and tape["raw_sha256"] == stamp(tape["raw"])
            and stamp(checkpoint["rng_state"]) == checkpoint["rng_state_sha256"]
            and stamp(checkpoint["gate_bank"]) == checkpoint["gate_bank_sha256"],
            "The proposal or gate-bank checkpoint differs from its sealed position")


def describe_bank(bank):
    return {"bit_generator": bank.rng.bit_generator.state, "last_repaired_stage_length": bank.prefix,
            "witness_array_shape": list(bank.states.shape), "witness_array_dtype": str(bank.states.dtype),
            "witness_array_sha256": sha256(bank.states.tobytes(order="C")).hexdigest()}


def replay_pairs(stage, checkpoint, rows, terminal):
    """Independently restore the exact proposal cursor and follow just this segment."""
    rng = random.Random(0)
    version, content, gauss = checkpoint["rng_state"]
    rng.setstate((version, tuple(content), gauss))
    held, accepted = set(stage), checkpoint["at_birth"]
    pool = sorted({pair for knot in stage for pair in combinations(knot, 2)})
    width = 1 + max(map(max, stage))
    for number, (raw, age, pair, third, knot, verdict, reason) in enumerate(rows, checkpoint["at_raw_draw"] + 1):
        drawn = rng.choice(pool)
        offered = rng.randrange(width) if rng.random() < 0.9 else width
        law = tuple(sorted((*drawn, offered)))
        require((raw, age, pair, third, knot) == (number, accepted + 1, list(drawn), offered, list(law)),
                "A continued physical raw offer differs after restoring the saved proposal RNG")
        repeated = offered in drawn or law in held
        require((verdict == "repeat") == repeated and (reason is None) == repeated and verdict in ("repeat", "accepted", "rejected"),
                "A physical repeat was misclassified")
        if verdict == "accepted":
            held.add(law)
            pool = sorted(set(pool) | set(combinations(law, 2)))
            width = max(width, law[-1] + 1)
            accepted += 1
    require(accepted == terminal["at_birth"] and checkpoint["at_raw_draw"] + len(rows) == terminal["at_raw_draw"]
            and stamp(rng.getstate()) == terminal["rng_state_sha256"],
            "The final continued payer cursor or elapsed raw clock differs")
    return {"raw_checked": len(rows), "first_raw_draw": checkpoint["at_raw_draw"] + 1,
            "end_raw_draw": terminal["at_raw_draw"], "end_local_birth": accepted, "end_rng_state_sha256": terminal["rng_state_sha256"]}


def checked_extension(base, previous, new_cap, observer):
    """Run the immutable native generator, checking its live cursor before draw N+1."""
    checkpoint_eligible(previous)
    upper = engine().upper_engine()
    start = previous["terminal_birth"]
    expected_stage = base + tuple(map(tuple, previous["births"]))
    require(previous["stage_sha256"] == stamp(expected_stage)
            and 0 < start < new_cap <= upper.CAP, "Continuation is missing its sealed stage or valid cap")
    old_walk, boundary = upper.walk, []

    def resume_walk(given, seed, cap, prefix, known, callback):
        require(given == base and seed == previous["seed"] and len(prefix) == start and known == previous["raw"],
                "The proposed continuation changes the sealed seed-local past")
        with upper.prior.inspect_bank() as banks:
            module = upper.registered.old.load_growth()
            held_type = module.Held

            class CheckedHeld(held_type):
                def draw(self, weighting, probability_existing, rng):
                    if not boundary and len(self.knots) >= len(expected_stage):
                        require(tuple(self.knots) == expected_stage and len(banks) == 1
                                and stamp(rng.getstate()) == previous["checkpoint"]["rng_state_sha256"]
                                and describe_bank(banks[0]) == previous["checkpoint"]["gate_bank"]
                                and weighting == "pair" and probability_existing == 0.9,
                                "The live generator or gate bank disagrees before any new raw offer")
                        boundary.append({"absolute_birth": OFFSET + start, "raw_already_closed": len(known),
                                         "next_raw_draw": len(known) + 1, "stage_sha256": stamp(expected_stage),
                                         "rng_state_sha256": stamp(rng.getstate()),
                                         "gate_bank_sha256": stamp(describe_bank(banks[0]))})
                    return super().draw(weighting, probability_existing, rng)

            module.Held = CheckedHeld
            try:
                return old_walk(given, seed, cap, prefix, known, callback)
            finally:
                module.Held = held_type

    upper.walk = resume_walk
    try:
        tape = engine()._stream(base, previous["seed"], new_cap, observer, previous=previous)
    finally:
        upper.walk = old_walk
    require(len(boundary) == 1 and tape["starting_accepted_position"] == start
            and tape["raw"][:len(previous["raw"])] == previous["raw"]
            and tape["accepted_events"][:len(previous["accepted_events"])] == previous["accepted_events"],
            "The native continuation changed the original tape or skipped live checkpoint validation")
    checkpoint_eligible(tape)
    tape["live_pre_draw_boundary"] = boundary[0]
    tape["restored_proposal_replay"] = replay_pairs(expected_stage, previous["checkpoint"],
                                                    tape["raw"][len(previous["raw"]):], tape["checkpoint"])
    return tape


def archived_calibration():
    """Verify both independent cursor computations without asking for raw draw 50."""
    started = perf_counter()
    case = starting_tape()
    sealed_tape, base = case["tape"], case["base"]
    upper = engine().upper_engine()
    births = tuple(map(tuple, sealed_tape["births"]))
    checkpoint = upper.checkpoint_state(base, sealed_tape["seed"], births, sealed_tape["raw"], sealed_tape["refusals"])
    require(plain(checkpoint) == sealed_tape["checkpoint"], "The RNG and gate samples at actual birth 80 cannot be reconstructed")
    closed = perf_counter()
    # Pause at a known accepted birth and exercise the very same live resume hook.
    archived_births = 10
    early = engine()._stream(base, sealed_tape["seed"], archived_births, lambda *args, **kwargs: None)
    require(early["raw"] == sealed_tape["raw"][:len(early["raw"])] and early["terminal_birth"] == archived_births,
            "The in-archive early tape differs")
    observed = []

    def observe(local, law, stage, *, offer):
        require(offer == sealed_tape["accepted_events"][local-1],
                "A calibration offer differs from its known original offer")
        observed.append(l_marks().event_at(offer, OFFSET, local))
        return {"phase": "archived_end", "birth": OFFSET+local} if local == len(births) else None

    continued = checked_extension(base, early, len(births), observe)
    require(continued["raw"] == sealed_tape["raw"] and plain(continued["checkpoint"]) == sealed_tape["checkpoint"]
            and observed == sealed_tape["absolute_accepted_events"][archived_births:] and continued["stage_sha256"] == sealed_tape["stage_sha256"],
            "The live boundary calibration changed the original proposal/accepted cursor")
    return {"origin_refs": case["refs"], "actual_absolute_boundary": START, "closed_raw_draws": 49, "closed_local_births": 12,
            "reserved_next_raw_draw_was_not_called": 50, "actual_80": {"stage_sha256": continued["stage_sha256"],
            "rng_state_sha256": checkpoint["rng_state_sha256"], "gate_bank_sha256": checkpoint["gate_bank_sha256"]},
            "tested_live_boundary": continued["live_pre_draw_boundary"], "restored_proposal_check": continued["restored_proposal_replay"],
            "cursor_reconstruction_seconds": closed-started, "total_seconds": perf_counter()-started, "new_draws": 0}


def authority(design, code):
    """Bind the complete cascade before exposing the next proposal."""
    require(design and code and design != code, "The design and complete readers require separate freezes")
    check_output(["git", "merge-base", "--is-ancestor", L_SCIENCE, design], cwd=ROOT)
    check_output(["git", "merge-base", "--is-ancestor", design, code], cwd=ROOT)
    refs = {}
    for label, file in (("design", PREREG), ("contract", CONTRACT)):
        raw, ref = sealed(design, file)
        require(raw == (ROOT / file).read_bytes() == sealed(code, file)[0], "The design differs from frozen execution bytes")
        refs[label] = ref
    files = []
    for name in ("physical.py", "reading.py"):
        path = HERE / name
        data, ref = sealed(code, path.relative_to(ROOT))
        require(data == path.read_bytes(), f"The executing {name} differs from its code seal")
        files.append(ref)
    return {**refs, "code": files, "original_L": starting_tape()["refs"]}


def reading_module():
    path = HERE / "reading.py"
    spec = spec_from_file_location("m_cascade_reading", path)
    module = module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def verify_handoff(path, seal, expected_tape, tape_ref, expected_mark):
    """Require the independently verified observed mark before any continuation."""
    require(seal, "An independent verification seal is required before the next draw")
    relative = path.resolve().relative_to(ROOT)
    review, ref = sealed_json(seal, relative)
    check_output(["git", "merge-base", "--is-ancestor", tape_ref["seal"], seal], cwd=ROOT)
    exact_physical, same_ref = sealed(seal, Path(tape_ref["path"]))
    require(same_ref["sha256"] == tape_ref["sha256"] and decoded(exact_physical, Path(tape_ref["path"])) == expected_tape
            and review["passes"] is True and review["terminal_stage_sha256"] == expected_tape["stage_sha256"]
            and review["mark"] == expected_mark and review["scientific_receipt_sha256"] == tape_ref["sha256"],
            "Independent verification does not identify this exact first mark, stage and physical tape")
    return {"marked_review": review, "reference": ref, "physical_reference": tape_ref}


def archive_owned(seal, path):
    relative = path.resolve().relative_to(ROOT)
    value, ref = sealed_json(seal, relative)
    require(path.read_bytes() == sealed(seal, relative)[0], f"The completed rung differs from its seal: {relative}")
    return value, ref


class Window:
    """Issue each exact menu before its raw draw, then stop before any subsequent offer."""

    def __init__(self, reader, start, cap):
        self.reader, self.start, self.cap = reader, start, start + cap
        self.logger = l_marks().j_job.Menus("use", engine(), reader, self.cap)
        self.closed_menu = None
        self.stop = self.find_closure()

    def find_closure(self):
        next_age = self.reader.age + 1
        entry = self.logger.entries.get(next_age)
        closed = None if entry is None else entry["menu"].get("permanent_zero")
        if not closed:
            return None
        require(not entry["menu"]["qualified"] and entry["menu"]["exact_raw_mass"] == [0, 1],
                "An irreversible closure has an eligible next offer")
        self.closed_menu = self.logger.entries.pop(next_age)
        del self.logger.choices[next_age]
        return {"phase": "permanent_loss", "birth": self.reader.age, "closure": closed}

    def observe(self, age, law, stage, *, offer):
        require(self.stop is None, "An accepted offer was delivered after the stop")
        decision = self.logger.observe(age, law, stage, offer=offer)
        self.stop = decision if decision is not None else self.find_closure()
        return self.stop

    def receipt(self, previous, tape):
        end = self.start if tape is None else OFFSET + tape["terminal_birth"]
        raw = [] if tape is None else tape["raw"]
        offset = len(previous["raw"])
        if tape is not None:
            require(raw[:offset] == previous["raw"] and stamp(raw) == tape["raw_sha256"],
                    "The cumulative ledger changed before the start of the rung")
        rows = [[draw, OFFSET + local, *rest] for draw, local, *rest in raw[offset:]]
        view = {"raw": rows, "raw_sha256": stamp([]) if tape is None else tape["raw_sha256"],
                "terminal_birth": end, "phase_start_birth": self.start}
        proof = self.logger.receipt(view)
        require(end == self.reader.age and ((self.stop is None and end == self.cap)
                or (self.stop is not None and self.stop["birth"] == end)), "The scientific and physical clocks stopped at different births")
        return {**proof, "absolute_start": self.start, "absolute_end": end, "seed_local_raw_previous": offset,
                "segment_raw_sha256": stamp([] if tape is None else raw[offset:]), "undrawn_permanent_zero": self.closed_menu}


def continue_window(case, previous, reader, cap):
    start = OFFSET + previous["terminal_birth"]
    require(reader.age == start and reader.stage == case["base"] + tuple(map(tuple, previous["births"])),
            "The enrolled scientific reader starts on a different physical tape")
    window = Window(reader, start, cap)
    new = []

    def observe(local, law, stage, *, offer):
        event = l_marks().event_at(offer, OFFSET, local)
        new.append(event)
        return window.observe(event["birth"], law, stage, offer=event)

    if window.stop:
        return None, window.receipt(previous, None), window.stop
    tape = checked_extension(case["base"], previous, previous["terminal_birth"] + cap, observe)
    require(plain(window.stop) == tape["decision"] and tape["terminal_birth"] == previous["terminal_birth"] + len(new),
            "The live receiver and physical checkpoint disagree on their termination")
    tape.update(birth_offset=OFFSET, terminal_absolute_birth=OFFSET+tape["terminal_birth"], absolute_accepted_events=
                previous["absolute_accepted_events"] + new, segment_absolute_accepted_events=new,
                resumed_from_sha256=stamp(previous), predecessor_rng_reused=True)
    return tape, window.receipt(previous, tape), window.stop


def recover_terminal_reader(reader_api, origin, tape, expected):
    """Reconstruct the preceding receiver from its accepted events, with no proposal generation."""
    reader = reader_api.enroll(origin)
    for event in tape["segment_absolute_accepted_events"]:
        law = tuple(event["knot"])
        decision = reader.observe(event["birth"], law, reader.stage + (law,), offer=event)
        require(plain(decision) == (expected if event["birth"] == expected["birth"] else None),
                "Replay from the frozen origin selects a different actual mark")
    require(reader.age == expected["birth"] and stamp(reader.stage) == tape["stage_sha256"],
            "Cannot reconstruct the complete preceding endpoint for the next private preparation")
    return reader


def open_rung(rung, design, code, review_path, review_seal, output):
    require(type(rung) is int and rung in RUNGS, "Only three registered continuation windows are available")
    binding = authority(design, code)
    case, reader_api = starting_tape(), reading_module()
    folder = output / f"rung-{rung}"
    require(not folder.exists(), "This rung already has a scientific disposition")
    stopwatch = perf_counter()
    if rung == 0:
        previous, mark = case["tape"], case["mark"]
        review = verify_handoff(review_path, review_seal, previous, case["refs"]["physical"], mark)
        origin = reader_api.fixed()
        private = {"passes": origin is not None, "status": "fixed_actual_b80" if origin is not None else "unpreparable_fixed_source"}
    else:
        old_folder = output / f"rung-{rung-1}"
        earlier, _ = archive_owned(review_seal, old_folder / "stop.json")
        require(earlier["status"] == "provisional_primary" and earlier["authority"] == binding,
                "A subsequent receiving window needs its immediate actual primary and unchanged authority")
        previous, tape_ref = archive_owned(review_seal, old_folder / "physical.json.gz")
        origin_old, _ = archive_owned(review_seal, old_folder / "receiving-source.json.gz")
        mark = earlier["decision"]
        review = verify_handoff(review_path, review_seal, previous, tape_ref, mark)
        reader = recover_terminal_reader(reader_api, origin_old, previous, mark)
        prepared = reader.prepare_next(mark)
        origin = prepared["origin"]
        private = {k: v for k, v in prepared.items() if k != "origin"}
        require(prepared["passes"] == (origin is not None), "An unfunded source cannot open the next draw")
    write(folder / "preparation.json.gz", {"authority": binding, "verified_parent": review, "source": private})
    if origin is None:
        disposition = {"rung": rung, "status": "unpreparable_verified_source", "authority": binding,
                       "starting_birth": previous["terminal_absolute_birth"], "terminal_birth": previous["terminal_absolute_birth"],
                       "terminal_stage_sha256": previous["stage_sha256"], "new_raw_draws": 0, "decision": None,
                       "seconds": perf_counter() - stopwatch}
        write(folder / "stop.json", disposition)
        return disposition
    write(folder / "receiving-source.json.gz", origin)
    reader = reader_api.enroll(origin, verified_parent=mark)
    started = perf_counter()
    tape, exposure, decision = continue_window(case, previous, reader, CAP)
    if tape is not None:
        write(folder / "physical.json.gz", tape)
    write(folder / "menus.json.gz", exposure)
    notes = reader.receipts()
    write(folder / "readings.json.gz", notes)
    phase = None if decision is None else decision["phase"]
    if exposure["disagreements"] or phase not in (None, "use", "permanent_loss"):
        status = "menu_audit_error"
    else:
        status = ("provisional_primary" if phase == "use" else "permanent_loss" if phase == "permanent_loss"
                  else "accepted_cap")
    disposition = {"rung": rung, "status": status, "authority": binding, "starting_birth": OFFSET+previous["terminal_birth"],
                   "terminal_birth": reader.age, "terminal_stage_sha256": stamp(reader.stage),
                   "new_raw_draws": 0 if tape is None else len(tape["raw"])-len(previous["raw"]),
                   "raw_predecessor_cursor": previous["checkpoint"]["at_raw_draw"], "decision": decision,
                   "opportunity": exposure["totals"], "growth_and_reading_seconds": perf_counter()-started,
                   "seconds": perf_counter()-stopwatch}
    write(folder / "stop.json", disposition)
    return disposition


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--calibrate", action="store_true")
    parser.add_argument("--rung", type=int)
    parser.add_argument("--design-seal")
    parser.add_argument("--code-seal")
    parser.add_argument("--verified-receipt", type=Path)
    parser.add_argument("--verified-seal")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_AS, (3 * 1024**3, 3 * 1024**3))
    if args.calibrate:
        require(args.output is not None and not args.output.exists()
                and all(v is None for v in (args.rung, args.design_seal, args.code_seal,
                                             args.verified_receipt, args.verified_seal)),
                "The calibration uses only the closed L boundary and a new receipt path")
        result = archived_calibration()
        write(args.output, result)
    else:
        require(args.verified_receipt is not None and args.verified_seal, "No proposal is authorized without independent verification")
        result = open_rung(args.rung, args.design_seal, args.code_seal, args.verified_receipt,
                           args.verified_seal, args.output or OUTPUT)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
