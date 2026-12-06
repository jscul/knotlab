"""Prepare a matched birth-58 comparison and replay only the saved suffix."""

from collections import Counter
from contextlib import ExitStack
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = "FREE-FROM-BIRTH-24-20261205-001"
CLOSURE = "0408e5ca0902bee45e9ebd83af0bdee48f8135af"
OLD_FAMILY = Path(OLD) / f"{OLD}-E001_free"
CODE = Path("experiments") / OLD_FAMILY
TAPE = Path("artifacts") / OLD_FAMILY / "streams/stream-6/N.json"
AGE, END = 58, 93
R, Q = (3, 4, 44, 25), (3, 4, 18, 25)
SIGNS = ("0110", "1001")
LAW, PAYER = (6, 15, 44), (6, 15)
ORIGINALS = tuple(range(27))
ORIGINAL_MASK = (1 << len(ORIGINALS)) - 1
WORDS = tuple(f"{i:04b}" for i in range(16))


def need(result, message):
    if not result:
        raise ValueError(message)


def compact(value):
    return json.dumps(value, separators=(",", ":")).encode("ascii")


def digest(value):
    return sha256(compact(value)).hexdigest()


def sealed(path):
    raw = check_output(["git", "show", f"{CLOSURE}:{path.as_posix()}"], cwd=ROOT)
    return raw, {"path": path.as_posix(), "seal": CLOSURE, "sha256": sha256(raw).hexdigest()}


def module(name, path):
    raw, reference = sealed(path)
    working = ROOT / path
    need(working.read_bytes() == raw, f"The inherited reader differs from its seal: {path}")
    spec = spec_from_file_location(name, working)
    item = module_from_spec(spec)
    spec.loader.exec_module(item)
    return item, reference


def pins(axes, value):
    return [v + 1 if sign == "1" else -v - 1 for v, sign in zip(axes, value, strict=True)]


def clauses(stage):
    return [[sign * (x + 1) for x in law] for law in stage for sign in (-1, 1)]


def words_of(stage, axes):
    with Minisat22(bootstrap_with=clauses(stage)) as solver:
        return tuple(word for word in WORDS if solver.solve(assumptions=pins(axes, word)))


def model(sat):
    return sum(1 << (v - 1) for v in sat.get_model() if v > 0)


def word_of(state, axes):
    return "".join(str((state >> v) & 1) for v in axes)


def originals(stage, units, width, extra=()):
    """Project exact complete original assignments while leaving all unnamed values free."""
    found = {}
    with Minisat22(bootstrap_with=clauses(stage) + [[width, -width]] + list(extra)) as solver:
        while solver.solve(assumptions=units):
            state = model(solver)
            original = state & ORIGINAL_MASK
            need(original not in found, "A supporting input is counted twice")
            found[original] = hex(state)
            solver.add_clause([-lit for lit in pins(ORIGINALS, word_of(state, ORIGINALS))])
    return dict(sorted(found.items()))


def sibling(value):
    return value[:2] + str(1 - int(value[2])) + value[3:]


def token(states):
    return {"count": len(states), "originals": list(map(hex, states)), "witnesses": list(states.values())}


def complements(left, right):
    return {ORIGINAL_MASK ^ value for value in left} == set(right)


def source_through_58(physical, reader):
    fixed = physical.fixed()
    tape, reference = sealed(TAPE)
    offset = fixed["reference"]["birth"]
    count = END - offset
    text = tape.decode("ascii")
    array_prefix = reader.transfer.prior.array_prefix
    laws = tuple(map(tuple, array_prefix(text, "births", count)))
    events = array_prefix(text, "accepted_events", count)
    state = reader.start(fixed["base"], fixed["births"], fixed["events"])
    stage = fixed["stage"]
    for age, law, event in zip(range(offset + 1, AGE + 1), laws, events):
        stage += (law,)
        state.observe(age, law, stage, offer=event)
    at = AGE - offset - 1
    offer = events[at]
    need(state.stage == stage and len(state.births) == AGE and state.K["birth"] == 46 and state.N is None
         and laws[at] == LAW and tuple(offer["held_pair"]) == PAYER and offer["third"] == 44
         and state.request_seen["birth"] == 26 and tuple(state.request_seen["payer"]) == (13, 21),
         "The saved physical or paid prefix differs at the direct birth-58 preparation")
    return state, offer, list(zip(laws[at + 1:], events[at + 1:], strict=True)), {"fixed": fixed["reference"], "suffix": reference}


def enroll(reader, state, offer):
    source = state._new_source(AGE, LAW, PAYER, offer["third"], 44, 2, R, SIGNS)
    payments, shadows = state._at_N_payments(AGE)
    need(payments["passes"], "The actual source stage did not use its exact payer in every ancestral comparison")
    transfer = reader.transfer
    local = transfer.prepare_local(state.base, tuple(state.births), source, offer)
    need(local["passes"] and local["selection"]["drawn_third"] == 44, "The direct age-58 matched preparation is unavailable")
    layouts = {"physical": transfer.Arm("physical", state.stage, (), ()).export(),
               **{name: arm.export() for name, arm in state._paid_layouts(shadows).items()}, **local["layouts"]}
    origin = {"base": state.base, "births": tuple(state.births), "events": tuple(state.events),
              "stage": state.stage, "source": source, "paid_layouts": layouts}
    return source, payments, local, transfer.make_controls(origin)


def signed(stages, name, axes, sign, *, older_source=False):
    """Compare the exact real projection and the complete original sets while each arm is live."""
    roster = stages["raw"][name]
    width = stages["width"]
    units = pins(axes, sign)
    raw = originals(roster, units, width)
    paid_roster = stages["paid"][name]
    shifts = stages["maps"][name]["shifts"]
    private = stages["maps"][name]["private_bits"]

    def rename(names):
        return tuple(v + sum(delta for pivot, delta in shifts if v >= pivot) for v in names)

    def checked_paid(real, extra=(), require_q=False):
        if paid_roster is None:
            return None
        need(rename(ORIGINALS) == ORIGINALS, "A private comparison changes original identities")
        queries = pins(rename(axes), sign) + (pins(rename(Q), sign) if require_q else [])
        got = originals(paid_roster, queries, width + len(private), extra)
        need(got.keys() == real.keys(), "A paid source projection changes the complete original set")
        return token(got)

    result = {"open": token(raw), "paid_open": checked_paid(raw)}
    if older_source:
        reimpose = [[-literal for literal in pins(Q, word)] for word in SIGNS]
        paid_reimpose = [[-literal for literal in pins(rename(Q), word)] for word in SIGNS]
        through = originals(roster, units + pins(Q, sign), width)
        bypass = originals(roster, units, width, reimpose)
        need(raw.keys() == through.keys() | bypass.keys() and through.keys().isdisjoint(bypass),
             "Q and the bypass do not partition the signed original assignments")
        result.update(through_Q=token(through), Q_reimposed=token(bypass),
                      paid_through_Q=checked_paid(through, require_q=True), paid_Q_reimposed=checked_paid(bypass, paid_reimpose))
    return result


def opportunity_rows(controls):
    snapshot = controls.snapshot()
    names = {"immediate_58": "omit_51", "matched_true": "fresh_true", "matched_neutral": "fresh_null",
             "starting_D": "omit_D", "introducing_J": "omit_J"}
    result = {label: {sign: signed(snapshot, name, R, sign, older_source=label in ("starting_D", "introducing_J"))
                      for sign in SIGNS} for label, name in names.items()}
    actual, true = result["immediate_58"], result["matched_true"]
    neutral = result["matched_neutral"]
    for sign in SIGNS:
        need(not true[sign]["open"]["count"] and actual[sign]["open"]["originals"] == neutral[sign]["open"]["originals"],
             "The direct neutral projection differs from the immediate omission")
        original_inputs = actual[sign]["open"]["originals"]
        survivors = originals(controls.stage, pins(R, sibling(sign)), snapshot["width"])
        survived = [u for u in original_inputs if int(u, 16) in survivors]
        actual[sign]["same_intact_original_sibling"] = {"count": len(survived), "originals": survived}
    for label, sides in result.items():
        for mode in sides[SIGNS[0]]:
            lhs, rhs = (sides[sign][mode] for sign in SIGNS)
            if lhs is not None and rhs is not None:
                need(complements(map(lambda x: int(x, 16), lhs["originals"]), map(lambda x: int(x, 16), rhs["originals"])),
                     f"The signed complete-original sets are not complements in {label} {mode}")

    for label, name in (("starting_D", "omit_D"), ("introducing_J", "omit_J")):
        for sign in SIGNS:
            raw = snapshot["raw"][name]
            q_found = originals(raw, pins(Q, sign), snapshot["width"])
            result[label][sign]["older_Q_without_R58_pinned"] = token(q_found)
    return result


def next_panels(reader, before, after, age, fresh, born, paid):
    read = reader.transfer.exact
    law = after[-1]
    holders = [v for v in law if v not in fresh and AGE < born.get(v, 0) < age]
    counted = Counter()
    hits = []
    with ExitStack() as stack:
        there = read.Projection(stack, before, (1 << (1 + max(map(max, before)))) - 1)
        here = read.Projection(stack, after, (1 << (1 + max(map(max, after)))) - 1)
        for holder in sorted(holders):
            for slot in (0, 1, 3):
                axes = R[:slot] + (holder,) + R[slot + 1:]
                was = there.table(axes)
                now = here.table(axes, prior=was, new_mask=read.law_mask(law))
                prior, post = read.table_mask(was), read.table_mask(now)
                counted[prior.bit_count(), post.bit_count()] += 1
                if prior != read.FULL or post.bit_count() != 14:
                    continue
                shape = read.quartet_shape(post)
                signs = tuple(read.listed(prior ^ post))
                need(shape["is_knot"] and signs[1] == signs[0].translate(read.FLIP),
                     "A 16-to-14 opportunity failed the canonical relation check")
                cohorts = [reader.transfer.score.cohort(before, after, (1 << (1 + max(map(max, after)))) - 1,
                                                         axes, sign, slot, 44) for sign in signs]
                hits.append({"birth": age, "knot": law, "holder": holder, "holder_birth": born[holder], "slot": slot,
                             "axes": axes, "signs": signs, "canonical": shape, "cohorts": cohorts,
                             "all_original_siblings": all(row["all_survive"] for row in cohorts),
                             "paid_at_this_birth": {name: row["passes"] for name, row in paid["arms"].items()}})
    return counted, hits


def reductions(prefixes):
    """Separate lost original inputs and closed signs from a stopped paid history."""
    modes = {"immediate_58": ("open", "same_intact_original_sibling"),
             "starting_D": ("through_Q", "older_Q_without_R58_pinned"),
             "introducing_J": ("through_Q", "older_Q_without_R58_pinned")}
    answers = {}
    for name, keys in modes.items():
        answers[name] = {}
        for key in keys:
            answers[name][key] = {}
            for sign in SIGNS:
                previous = None
                first_loss = first_closed = None
                first_loss_count = None
                for row in prefixes:
                    got = set(row["signed"][name][sign][key]["originals"])
                    if previous is not None:
                        need(got <= previous, "A signed source cohort reopened after a retained write")
                        if got < previous and first_loss is None:
                            first_loss = row["birth"]
                            first_loss_count = len(got)
                    if not got and first_closed is None:
                        first_closed = row["birth"]
                    previous = got
                answers[name][key][sign] = {"count_at_58": prefixes[0]["signed"][name][sign][key]["count"],
                                             "count_at_93": len(previous), "first_original_loss": first_loss,
                                             "count_at_first_original_loss": first_loss_count,
                                             "first_closed_sign": first_closed}
    return answers


def measure():
    started = perf_counter()
    physical, physical_ref = module("_actual_58_frozen_physical", CODE / "physical.py")
    reader, reader_ref = module("_actual_58_frozen_reader", CODE / "reading.py")
    state, offer, suffix, source_ref = source_through_58(physical, reader)
    source, payments, local, controls = enroll(reader, state, offer)
    source_seconds = perf_counter() - started
    before_words, after_words = (words_of(roster, R) for roster in (controls.stage[:-1], controls.stage))
    need(before_words == WORDS and set(after_words) == set(WORDS) - set(SIGNS),
         "The actual receiving write does not make the 16-to-14 relation on the nominated distinctions")
    initial = opportunity_rows(controls)
    for i, sign in enumerate(SIGNS):
        immediate = initial["immediate_58"][sign]
        need(immediate["open"]["count"] == immediate["same_intact_original_sibling"]["count"] == 12
             and initial["starting_D"][sign]["through_Q"]["count"] == 1
             and initial["introducing_J"][sign]["through_Q"]["count"] == 2
             and all(not initial[label][sign]["Q_reimposed"]["count"] for label in ("starting_D", "introducing_J")),
             f"The direct birth-58 signed source groups differ for sign {i}")
    prefixes = [{"birth": AGE, "signed": initial}]
    paid_rows = []
    opportunities = []
    born = {}
    tested = Counter()
    scope_prefix = controls.stage
    for age, (law, event) in enumerate(suffix, AGE + 1):
        before = controls.stage
        fresh = set(law) - set().union(*before)
        paid = controls.advance(age, law, event)
        step = {"birth": age, "knot": law, "payer": event["held_pair"], "signed": opportunity_rows(controls)}
        prefixes.append(step)
        paid_rows.append(paid)
        panels, findings = next_panels(reader, before, controls.stage, age, fresh, born, paid)
        tested.update(panels)
        opportunities.extend(findings)
        born.update({v: age for v in fresh})
    need(prefixes[-1]["birth"] == END and len(suffix) == END - AGE, "The saved feasibility window did not stop at 93")
    failures = {label: arm.first_failure for label, arm in controls.arms.items()}
    first_refusals = {name: {k: row[k] for k in ("birth", "physical_knot", "drawn", "reason")}
                      for name, row in failures.items() if row is not None}
    summary = {"scope": "historical source-58 feasibility on one already recorded tape", "proposal_rng_draws": 0,
               "source": source, "physical_references": source_ref,
               "code": {"physical": physical_ref, "reader": reader_ref},
               "fixed_stage_sha256": digest(scope_prefix), "preparation": local["selection"], "anchor_trials": len(local["attempts"]),
               "real_R_words": {"before": before_words, "after": after_words},
               "eligible_anchors": local["eligible_count"], "first_paid_refusals": first_refusals,
               "signed_source_trajectory": reductions(prefixes), "archived_later_births": len(suffix),
               "all_paid_later_births": sum(all(row["passes"] for row in step["arms"].values()) for step in paid_rows),
               "retained_44_panels_tested": sum(tested.values()), "exact_retained_44_panels": len(opportunities),
               "retained_44_transitions": {f"{a}->{b}": n for (a, b), n in sorted(tested.items())},
               "retained_44_panels_preserving_all_originals": sum(row["all_original_siblings"] for row in opportunities),
               "exact_panel_summary": [{**{k: row[k] for k in ("birth", "holder", "holder_birth", "slot", "axes", "signs", "all_original_siblings")},
                                        "signed_counts": [(sign["cohort"], sign["signed_counts"]) for sign in row["cohorts"]]}
                                       for row in opportunities]}
    evidence = {"actual_b58_payments": payments, "local_preparation": local, "prefixes": prefixes,
                "post_58_payment_steps": paid_rows, "first_paid_refusals": failures, "opportunities": opportunities}
    return summary, evidence, {"prepare_source_s": source_seconds, "elapsed_s": perf_counter() - started}


def main():
    summary, evidence, timing = measure()
    payload = compact(evidence) + b"\n"
    summary["detailed_evidence_sha256"] = sha256(payload).hexdigest()
    result, detail = HERE / "result.json", HERE / "evidence.json.gz"
    if result.exists() or detail.exists():
        need(json.loads(result.read_bytes())["evidence"] == json.loads(compact(summary))
             and gzip.decompress(detail.read_bytes()) == payload, "The saved feasibility receipt changes on replay")
    else:
        detail.write_bytes(gzip.compress(payload, mtime=0))
        result.write_bytes(compact({"evidence": summary, "timing": timing}) + b"\n")
    print(json.dumps({**summary, "timing": timing}, indent=2))


if __name__ == "__main__":
    main()
