"""Replay the registered lower-payer preparation on the saved sixth stream."""

from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter

from pysat.solvers import Glucose3


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
PRIOR = "FREE-FROM-BIRTH-24-20261205-001"
FAMILY = Path(TICKET) / f"{TICKET}-E001_free"
CODE_SEAL = "d8ac5a57518ac2f3b20dcfe506f83d98b340fe6c"
TAPE_SEAL = "f65e70a10d694aef47c40fed98da8658ddb66b1d"
PRIOR_SEAL = "0408e5ca0902bee45e9ebd83af0bdee48f8135af"
TAPE = Path("artifacts") / FAMILY / "streams/stream-5/physical.json"
START, OFFSET, END = 24, 46, 77
D, L = (4, 13, 21), (3, 13, 25)
Q, TARGET = (3, 4, 18, 25), (3, 4, 29, 50)
Q_WORDS, LOST = ("0110", "1001"), ("0111", "1000")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sealed(seal, path):
    raw = check_output(["git", "show", f"{seal}:{path.as_posix()}"], cwd=ROOT)
    return raw, {"seal": seal, "path": path.as_posix(), "sha256": sha256(raw).hexdigest()}


def checked_reference(seal, path):
    raw, ref = sealed(seal, path)
    need((ROOT / path).read_bytes() == raw, f"Registered code differs from its seal: {path}")
    return ref


def module(label, seal, path):
    reference = checked_reference(seal, path)
    spec = spec_from_file_location(label, ROOT / path)
    item = module_from_spec(spec)
    spec.loader.exec_module(item)
    return item, reference


def width(stage):
    return 1 + max(map(max, stage))


def omit(stage, index):
    return stage[:index] + stage[index + 1:]


def table(stage, axes):
    """Find every four-bit word with an independent clause solver."""
    clauses = [[sign * (name + 1) for name in knot] for knot in stage for sign in (-1, 1)]
    found = {}
    with Glucose3(bootstrap_with=clauses) as solver:
        for i in range(16):
            word = f"{i:04b}"
            pins = [(1 if bit == "1" else -1) * (name + 1) for name, bit in zip(axes, word, strict=True)]
            if solver.solve(assumptions=pins):
                found[word] = sum(1 << (var - 1) for var in solver.get_model() if var > 0)
    return found


def raw_change(before, after, axes, lost, lower_index):
    earlier, intact, cut = table(before, axes), table(after, axes), table(omit(after, lower_index), axes)
    need(len(earlier) == 16 and earlier.keys() - intact.keys() == set(lost) and set(lost) <= cut.keys(),
         "The selected literal deletion and its exact signed change differ")
    erased = after[lower_index]
    states = {word: cut[word] for word in lost}
    need(all(len({(state >> v) & 1 for v in erased}) == 1 for state in states.values()),
         "A restored sign has a witness that satisfies the deleted knot")
    return {"axes": axes, "word_counts": [len(earlier), len(intact), len(cut)], "lost": lost,
            "starting_omission_witnesses": {word: hex(state) for word, state in states.items()}}


def at_source(fixed, d, request):
    """Give the existing baseline and supplement exactly the actual b24 prefix."""
    base = fixed["base"]
    births, events = fixed["births"][:START], fixed["events"][:START]
    context = {"quartet": Q, "old_excluded": Q_WORDS, "source_birth": START, "source_knot": births[-1],
               "starting_index": base.index(d), "starting_knot": d}
    comparison = request.paid.Paid(base, births, context, events)
    baseline = comparison.prepare(False)
    if not baseline["passes"]:
        return baseline, None, comparison
    return baseline, request.prepare_pairs(comparison), comparison


def positive_control(fixed, request):
    baseline, prepared, comparison = at_source(fixed, D, request)
    need(baseline["passes"] and prepared is not None, "The actual registered D positive source does not prepare")
    index, book = fixed["base"].index(D), comparison.book
    arms = {}
    for option in prepared["dispositions"]:
        pair = option["pair"]
        need(option["passes"], "A registered D supplement no longer prepares")
        arms[pair] = {name: request.baseline_arm(name, option["rosters"][source], prepared["context"], option["selection"])
                      for name, source in (("intact", "actual"), ("omit_D", "omit_starting"))}
    stage = comparison.base.ctx.all
    trigger = None
    for age in (25, 26):
        knot, event = fixed["births"][age - 1], fixed["events"][age - 1]
        payer = tuple(event["held_pair"])
        actual = request.paid.old.funding(omit(stage, index), knot, width(stage), payer)
        if not actual["original_pair_retained"]:
            trigger = {"birth": age, "payer": payer, "knot": knot,
                       "paid": {name: arm.retain(book, age, knot, payer, width(stage), require_drawn=True)
                                for name, arm in arms[payer].items()}}
            break
        for group in arms.values():
            for arm in group.values():
                arm.retain(book, age, knot, payer, width(stage))
        stage += (knot,)
    need(trigger is not None and trigger["birth"] == 26 and trigger["payer"] == (13, 21)
         and all(row["drawn_used"] for row in trigger["paid"].values()), "The positive control misses its actual request")
    return {"status": baseline["status"], "selected_lower": D,
            "source_supplements": [{k: row[k] for k in ("pair", "status", "selection")} for row in prepared["dispositions"]],
            "first_request": trigger}


def physical_prefix(fixed, reader):
    raw, reference = sealed(TAPE_SEAL, TAPE)
    tape = raw.decode("ascii")
    take = reader.transfer.prior.array_prefix
    k = END - OFFSET
    later = tuple(map(tuple, take(tape, "births", k)))
    offers = tuple(take(tape, "accepted_events", k))
    raw_prefix = take(tape, "raw", offers[-1]["raw_draw"])
    accepted = [row for row in raw_prefix if row[5] == "accepted"]
    need(len(accepted) == len(later) == len(offers) == k, "The sixth history's accepted clock changed")
    for local, (event, row) in enumerate(zip(offers, accepted, strict=True), 1):
        need(event["birth_offset"] == OFFSET and event["local_birth"] == local
             and row == [event["raw_draw"], local, event["held_pair"], event["third"], event["knot"], "accepted", event["gate_reason"]],
             "The archived funding differs from its original raw offer")
    births, events = fixed["births"] + later, fixed["events"] + offers
    stage = fixed["base"]
    for age, (knot, event) in enumerate(zip(births, events, strict=True), 1):
        reader.source.validate_accepted(stage, knot, stage + (knot,), event, age)
        stage += (knot,)
    need(births[END - 1] == (25, 29, 50) and tuple(events[END - 1]["held_pair"]) == (25, 29),
         "The paid check targeted a different actual birth")
    return births, events, stage, {**reference, "accepted_through": END, "raw_draws_through_77": len(raw_prefix),
                                   "raw_prefix_sha256": reader.read.stamp(raw_prefix)}


def literal_payment(base, births, events, request, index):
    """Check the literal deletion at every retained stage up to the first failed write."""
    old = request.paid.old
    book = old.GateBook()
    stage = base
    initial = book.check(omit(base, index))
    need(initial["passes"], "The literal starting roster itself failed the physical gate")
    rows = []
    for age, (knot, event) in enumerate(zip(births, events, strict=True), 1):
        payer = tuple(event["held_pair"])
        reduced = omit(stage, index)
        funding = old.funding(reduced, knot, width(stage), payer)
        row = {"birth": age, "actual_offer": event, "literal_funding": funding}
        rows.append(row)
        if not funding["original_pair_retained"]:
            row["pair_donors"] = [{"pair": pair, "donors": [law for law in reduced if set(pair) <= set(law)]}
                                  for pair in combinations(knot, 2)]
            return initial, rows
        stage += (knot,)
        row["literal_whole_stage_gate"] = book.check(omit(stage, index))
        if not row["literal_whole_stage_gate"]["passes"]:
            return initial, rows
    return initial, rows


def measure():
    started = perf_counter()
    physical, physical_ref = module("lower_payment_physical", CODE_SEAL, Path("experiments") / FAMILY / "physical.py")
    reader, reader_ref = module("lower_payment_reading", PRIOR_SEAL,
                                Path("experiments") / PRIOR / f"{PRIOR}-E001_free" / "reading.py")
    fixed = physical.fixed()
    request = reader.source.request
    code = [physical_ref, reader_ref]
    for imported in (request, request.paid, request.paid.old, request.paid.supplement):
        code.append(checked_reference(CODE_SEAL, Path(imported.__file__).relative_to(ROOT)))
    base = fixed["base"]
    index = base.index(L)
    need(index == 21 and base.index(D) == fixed["markers"]["M"]["D_index"] == 13,
         "The post-outcome substitution changed which starting knot was selected")
    before_source = base + fixed["births"][:START - 1]
    source_stage = before_source + (fixed["births"][START - 1],)
    at_24 = raw_change(before_source, source_stage, Q, Q_WORDS, index)
    baseline, supplements, _ = at_source(fixed, L, request)
    reason = baseline["status"]
    need(not baseline["passes"] and reason == "D_has_no_paying_pair_before_M" and supplements is None,
         "The existing L source preparation changed its disposition")
    cut = baseline["baseline"]["chronology"]
    need(not cut["changed_prior_payers"] and not cut["first_unpaid"] and cut["cut_M_funding"]["original_pair_retained"]
         and not cut["D_repayment"]["aliases"] and not cut["would_D_have_a_payer_after_literal_M"],
         "The baseline fails for a different chronology or repayment condition")
    donors = {label: [{"pair": pair, "other_donors": [law for law in omit(stage, index) if set(pair) <= set(law)]}
                      for pair in combinations(L, 2)] for label, stage in (("before_24", before_source), ("after_24", source_stage))}
    need(not any(row["other_donors"] for rows in donors.values() for row in rows), "L has an alternative sponsor")

    control = positive_control(fixed, request)
    births, events, stage, tape = physical_prefix(fixed, reader)
    at_77 = raw_change(stage[:-1], stage, TARGET, LOST, index)
    initial, rows = literal_payment(base, births, events, request, index)
    stop = rows[-1]
    need(len(rows) == stop["birth"] == 32 and tuple(stop["actual_offer"]["knot"]) == (13, 25, 29)
         and tuple(stop["actual_offer"]["held_pair"]) == (13, 25) and not stop["literal_funding"]["aliases"]
         and all(not row["donors"] for row in stop["pair_donors"]), "The first literal payment refusal differs")
    result = {"scope": "post-outcome substitution of L on a single saved physical prefix", "proposal_rng_draws": 0,
              "original_selected_lower": {"index": 13, "knot": D}, "substituted_lower": {"index": index, "knot": L},
              "fixed": fixed["reference"], "sixth_tape": tape, "code": code,
              "preparation_at_birth": START, "preparation_status": reason, "starting_pair_donors": donors,
              "supplement_status": "registered_precondition_failed", "matched_projection_status": "no_matched_pair_prepared",
              "paid_through_77": False, "literal_kept_through": len(rows) - 1, "literal_first_failed_offer": stop,
              "literal_initial_gate": initial, "literal_last_gate": rows[-2]["literal_whole_stage_gate"],
              "literal_Q_at_24": at_24, "literal_T_at_77": at_77,
              "physical_target_gate": request.paid.old.GateBook().check(stage), "positive_D_control": control}
    need(result["physical_target_gate"]["passes"], "The actual terminal prefix failed the physical gate")
    return result, perf_counter() - started


def main():
    result, elapsed = measure()
    path = HERE / "result.json"
    if path.exists():
        need(json.loads(path.read_bytes())["evidence"] == json.loads(json.dumps(result)), "The receipt changes on replay")
    else:
        path.write_text(json.dumps({"evidence": result, "elapsed_s": elapsed}, separators=(",", ":")) + "\n")
    print(f"{result['preparation_status']}; literal first refusal at {result['literal_first_failed_offer']['birth']}; {elapsed:.2f}s")


if __name__ == "__main__":
    main()
