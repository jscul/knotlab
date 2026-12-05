"""Freeze one B371 payment disposition per missing pair, then read its actual request."""

import argparse
from contextlib import ExitStack
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from pathlib import Path
import re
import subprocess
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
RECORD = ROOT / "research" / TICKET / "request"
PREVIOUS = "PAIRED-SOURCE-GROWTH-20261205-001"
PREVIOUS_FAMILY = f"{PREVIOUS}-E001_free"
ARCHIVE = f"artifacts/{PREVIOUS}/{PREVIOUS_FAMILY}"
SOURCE_SEAL = "beb10acf04e50b442364660be9ece2a5e0d7a828"
REPEAT_SEAL = "581a98ef4b4ea8eab826f8fdfe0fd73ef6487d7b"
OUTCOME_SEAL = "55734fa180593362cf7ee8ef0c31ce4f3a72f5ad"
CALIBRATION_SEAL = "205ebdbc6c475c4e595f9eeefed7f463042c886f"
SOURCE, REPEAT, END = 22, 30, 51
TARGET, SIGNS = (0, 3, 32, 15), ("0010", "1101")


def load(name, path):
    spec = spec_from_file_location(f"_request_{name}", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


paired = load("paired", ROOT / "experiments" / PREVIOUS / PREVIOUS_FAMILY / "paired.py")
actual, exact, require = paired.actual, paired.read, paired.require
paid = actual.parent_module("paid")


def git_bytes(seal, path):
    require(re.fullmatch(r"[0-9a-f]{40}", seal) is not None, "A full Git seal is required")
    return subprocess.check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)


def unpack(raw):
    return json.loads(gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw)


def recorded(seal, path):
    raw = git_bytes(seal, path)
    return unpack(raw), {"path": path, "seal": seal, "sha256": sha256(raw).hexdigest()}


def check_plan(seal):
    path = RECORD.parent / "preregistration.md"
    raw = git_bytes(seal, str(path.relative_to(ROOT)))
    require(path.read_bytes() == raw, "The supplied plan seal differs from the registered plan")
    return {"seal": seal, "sha256": sha256(raw).hexdigest()}


class Arm:
    """One paid chronology, with a fixed injection and constructive private lift."""

    def __init__(self, label, roster, shifts, private_bits):
        self.label = label
        self.stage = exact.laws_of(roster)
        self.shifts = tuple(map(tuple, shifts))
        self.private_bits = tuple(map(tuple, private_bits))
        self.first_failure = None
        self.steps = []
        self.before = self.stage
        self.state_at_M = self.stage

    def names(self, names):
        return tuple(name + sum(delta for pivot, delta in self.shifts if name >= pivot) for name in names)

    def lift(self, state):
        shifted, offset = state, 0
        for pivot, delta in self.shifts:
            shifted = paid.moved_state(shifted, pivot + offset, delta)
            offset += delta
        return shifted | sum((((state >> real) & 1) ^ flip) << private for private, real, flip in self.private_bits)

    def export(self):
        return {"roster": self.stage, "shifts": self.shifts, "private_bits": self.private_bits}

    def fork(self, label):
        twin = Arm(label, self.stage, self.shifts, self.private_bits)
        twin.first_failure = self.first_failure
        twin.state_at_M = self.state_at_M
        return twin

    def retain(self, book, age, law, drawn, width, *, fixed=None, use_reference=False, require_drawn=False):
        self.before = self.stage if self.first_failure is None else None
        if self.first_failure is not None:
            return None
        mapped = self.names(law)
        actual_pair = self.names(drawn)
        funding = paid.old.funding(self.stage, mapped, width + len(self.private_bits), actual_pair)
        aliases = paid.public_pairs(funding)
        required = actual_pair if require_drawn else fixed if use_reference else funding["chosen"]
        row = {"birth": age, "physical_knot": law, "mapped_knot": mapped, "drawn": drawn,
               "mapped_drawn": actual_pair, "required_payer": required, "aliases": funding["aliases"],
               "drawn_held": actual_pair in aliases, "drawn_used": False, "fresh": funding["fresh"],
               "before_sha256": exact.stamp(self.stage)}
        if required is None or required not in aliases:
            reason = ("reference_stopped" if use_reference and required is None else
                      "reference_payer_unavailable" if use_reference else "actual_payer_unavailable" if require_drawn
                      else "no_held_payer")
            row.update(passes=False, reason=reason)
        else:
            gate = book.check(self.stage + (mapped,))
            row.update(passes=gate["passes"], gate=gate,
                       reason=None if gate["passes"] else "whole_stage_gate_failed",
                       drawn_used=gate["passes"] and required == actual_pair)
        if row["passes"]:
            self.stage += (mapped,)
        else:
            self.first_failure = row
        self.steps.append(row)
        return row

    def skip(self, birth):
        self.before = self.stage if self.first_failure is None else None
        self.steps.append({"birth": birth, "skipped_K": True, "passes": self.first_failure is None,
                           "stage_sha256": exact.stamp(self.stage)})


def source_constants(base_control):
    ctx = base_control.ctx
    t, c, h = (base_control.template[name] for name in ("t", "c", "h"))
    return {"width": ctx.width, "m": ctx.M, "d": ctx.base[base_control.idx], "q": base_control.Q,
            "private_bits": ((ctx.width, c, 1), (ctx.width + 1, h, 0), (ctx.width + 2, h, 1)),
            "template_real_roles": (t, c, h)}


def prepare_pairs(control):
    """Apply the identical B371 source trial order independently to each missing pair."""
    base_control, book = control.base, control.book
    context = source_constants(base_control)
    ctx = base_control.ctx
    stages = base_control.initial_paid
    bare_D = base_control.raw["omit_starting"]
    donors = [{"pair": pair, "donors": [law for law in bare_D if set(pair) <= set(law)]}
              for pair in combinations(context["d"], 2)]
    missing = [row["pair"] for row in donors if not row["donors"]]
    held = {label: paid.supplement.paid_pairs(stage) for label, stage in stages.items()}
    excluded = set(context["q"] + context["m"] + context["d"])
    z = ctx.width + 3
    require(all(max(map(max, stage)) == z - 1 for stage in stages.values()), "The inherited private clock differs")
    dispositions = []
    for pair in missing:
        require(pair not in held["omit_starting"] and all(pair in held[arm] for arm in ("actual", "omit_M")),
                "The raw missing pair has inconsistent paid-source incidence")
        disposition = {"pair": pair, "attempts": [], "passes": False, "selection": None,
                       "status": "source_supplements_exhausted"}
        dispositions.append(disposition)
        for x in pair:
            y, = set(pair) - {x}
            for c in range(ctx.start_width):
                if c in excluded:
                    continue
                initial = tuple(sorted((x, c)))
                unavailable = [arm for arm in paid.ARMS if initial not in held[arm]]
                if unavailable:
                    disposition["attempts"].append({"x": x, "y": y, "c": c, "passes": False,
                                                    "pair_unheld_in": unavailable})
                    continue
                trial = paid.supplement.attempt(stages, x, y, c, z, book)
                disposition["attempts"].append(trial)
                if not trial["passes"]:
                    continue
                choice = {key: trial[key] for key in ("x", "y", "c", "z", "laws", "required_pairs")}
                reached = {arm: stage + trial["laws"] for arm, stage in stages.items()}
                require(all(pair in paid.supplement.paid_pairs(stage) for stage in reached.values()),
                        "The two source writes did not pay their own nominated pair")
                proof = paid.Comparison(base_control, reached, choice).source_proof
                disposition.update(passes=True, status="source_paid", selection=choice, source_proof=proof,
                                   rosters=reached, source_hashes={arm: exact.stamp(stage) for arm, stage in reached.items()})
                break
            if disposition["passes"]:
                break
    return {"context": context, "D_pair_donors": donors, "dispositions": dispositions}


def source_inputs():
    formation, form_ref = recorded(SOURCE_SEAL, f"{ARCHIVE}/enrollment/group-1.json")
    control, source_ref = recorded(SOURCE_SEAL, f"{ARCHIVE}/source-control/group-1.json.gz")
    source = control["source"]
    base, births = exact.laws_of(source["base"]), exact.laws_of(formation["births"])
    events = formation["accepted_events"]
    require(len(base) == 32 and len(events) == len(births) == SOURCE
            and source["source_birth"] == SOURCE and births[-1] == (13, 23, 30)
            and base[source["starting_index"]] == (2, 9, 22)
            and formation["stage_sha256"] == exact.stamp(base + births)
            and formation["decision"] == control["source_decision"], "The nominated M source differs")
    return base, births, events, source, control, [form_ref, source_ref]


def check_inherited_source(control, sealed):
    baseline = control.prepare(False)
    require(baseline["passes"] and exact.stamp(baseline["baseline"]["selection"])
            == exact.stamp(sealed["source_decision"]["baseline"]), "The unchanged baseline M/D source differs")
    return baseline


def prepare(plan_seal):
    plan = check_plan(plan_seal)
    base, births, events, source, control, refs = source_inputs()
    replay = paid.Paid(base, births, source, events)
    baseline = check_inherited_source(replay, control)
    frozen = prepare_pairs(replay)
    require([row["pair"] for row in frozen["dispositions"]] == [(2, 22), (9, 22)],
            "The source-only census differs from the two missing D pairs")
    return {"plan": plan, "source_inputs": refs, "M_age": SOURCE, "M_stage_sha256": exact.stamp(base + births),
            "baseline": baseline, "baseline_rosters": replay.base.initial_paid,
            **frozen, "source_gate_proofs": replay.book.proofs, "suffix_births_observed": 0}


def read_dispositions(plan_seal, source_seal):
    plan = check_plan(plan_seal)
    path = RECORD / "source.json.gz"
    record, ref = recorded(source_seal, str(path.relative_to(ROOT)))
    subprocess.run(["git", "merge-base", "--is-ancestor", plan_seal, source_seal], cwd=ROOT, check=True)
    require(record["plan"] == plan and record["suffix_births_observed"] == 0
            and [row["pair"] for row in record["dispositions"]] == [[2, 22], [9, 22]],
            "The frozen dispositions do not bind this source-only plan")
    for disposition in record["dispositions"]:
        if disposition["passes"]:
            additions = disposition["selection"]["laws"]
            require(all(stage == record["baseline_rosters"][label] + additions
                        and exact.stamp(stage) == disposition["source_hashes"][label]
                        for label, stage in disposition["rosters"].items()),
                    "A frozen paid source differs from its two specified writes")
    return record, ref


def suffix_inputs(births, offers):
    physical, raw_ref = recorded(OUTCOME_SEAL, f"{ARCHIVE}/later/group-1.json")
    repeat, repeat_ref = recorded(REPEAT_SEAL, f"{ARCHIVE}/repeat/group-1.json")
    readings, reading_ref = recorded(OUTCOME_SEAL, f"{ARCHIVE}/later-readings/group-1.json.gz")
    real = exact.laws_of(physical["births"][:END])
    events = physical["accepted_events"][:END]
    rows = [row for row in physical["raw"][:events[-1]["raw_draw"]] if row[5] == "accepted"]
    require(real[:SOURCE] == births and events[:SOURCE] == offers and len(real) == len(events) == len(rows) == END
            and all(ev["birth"] == row[1] and ev["raw_draw"] == row[0] and ev["held_pair"] == row[2]
                    and ev["knot"] == row[4] for ev, row in zip(events, rows, strict=True))
            and real[:REPEAT] == tuple(map(tuple, repeat["births"])) and events[:REPEAT] == repeat["accepted_events"]
            and repeat["decision"]["birth"] == REPEAT and tuple(repeat["decision"]["knot"]) == (12, 23, 30)
            and real[-1] == (7, 19, 32), "The selected repeat or physical receiving input differs")
    table = next(row for row in readings["readings"] if row["birth"] == END)
    loss, = [row for row in table["losses"] if tuple(row["axes"]) == TARGET and tuple(row["lost_by_bin"]) == SIGNS]
    old, = [case for case in readings["pair"]["uses"] if case["summary"]["birth"] == END
            and tuple(case["summary"]["axes"]) == TARGET and tuple(case["summary"]["signs"]) == SIGNS]
    failure = readings["pair"]["first_failure"]["omit_D"]
    require(old["summary"]["full_raw"] and not old["summary"]["primary"] and failure["birth"] == 41
            and failure["mapped_drawn_payer"] == [9, 22], "A different registered payment miss was supplied")
    return real, events, loss, old, failure, [raw_ref, repeat_ref, reading_ref]


def baseline_arm(label, roster, context, supplement=None):
    width = context["width"]
    private = tuple(map(tuple, context["private_bits"]))
    if supplement is not None:
        private += ((supplement["z"], supplement["x"], 1),)
    return Arm(label, roster, ((width, len(private)),), private)


def initial_J(base, births, offers, source, chosen):
    founder, = actual.formation(base, births, source, offers)
    arm = actual.Actual(base, births, source, offers, founder)
    locked = arm.lock()
    require(locked["passes"] and exact.stamp(locked["selection"]) == exact.stamp(chosen),
            "The previously registered J comparison fails its M-prefix replay")
    return Arm("omit_J", arm.paid_stage, ((arm.g, 1),), ((arm.g, founder["founder_payer"][0], 1),)), arm.receipts()


def frozen_actual_rows(base, real, events, width_at_M):
    """Follow only the existing draws and verify the complete actual payer and law sequence."""
    stage = base + real[:SOURCE]
    width = width_at_M
    for age in range(SOURCE + 1, END + 1):
        event = events[age - 1]
        law, drawn = real[age - 1], tuple(event["held_pair"])
        funding = paid.old.funding(stage, law, width, drawn)
        donors = [i for i, written in enumerate(stage) if set(drawn) <= set(written)]
        require(funding["chosen"] == drawn and donors == event["payer_roster_indices"]
                and event["stage_sha256"] == exact.stamp(stage + (law,)),
                "An actual payer or whole prefix differs from the archived accepted sequence")
        yield age, law, drawn, width, stage
        stage += (law,)
        width += int(funding["fresh"])


def shadow_requests(book, base, real, events, frozen, index):
    """Advance the sealed shadows, selecting only from the plain D deletion."""
    rows = []
    dispositions = {tuple(row["pair"]): row for row in frozen["dispositions"]}
    shadows = {}
    for pair, decision in dispositions.items():
        if not decision["passes"]:
            shadows[pair] = {}
            continue
        rosters, choice = decision["rosters"], decision["selection"]
        shadows[pair] = {"intact": baseline_arm("intact", rosters["actual"], frozen["context"], choice),
                         "omit_D": baseline_arm("omit_D", rosters["omit_starting"], frozen["context"], choice)}
    request, chosen = None, None
    for age, law, drawn, width, actual_before in frozen_actual_rows(base, real, events, frozen["context"]["width"]):
        if request is None:
            cut = actual_before[:index] + actual_before[index + 1:]
            funding = paid.old.funding(cut, law, width, drawn)
            available = paid.public_pairs(funding)
            checked = {"birth": age, "knot": law, "actual_drawn_pair": drawn, "drawn_held_in_plain_D": drawn in available,
                       "plain_D_aliases": funding["aliases"], "some_alias_available": bool(available),
                       "physical_stage_sha256": events[age - 1]["stage_sha256"]}
            rows.append(checked)
            if drawn not in available:
                require(drawn in dispositions, "A pair not missing at M cannot be lost by this unchanged single deletion")
                request, chosen = checked, drawn
        for pair, arms in shadows.items():
            if chosen is not None and pair != chosen:
                continue
            for arm in arms.values():
                exact_payer = age == END or (request is not None and age == request["birth"])
                arm.retain(book, age, law, drawn, width, require_drawn=exact_payer)
    return request, rows, shadows


def suffix(book, base, real, events, width_at_M, arms, *, trigger=None, reference_forks=False):
    """Stop each paid chronology at its first failure; raw real draws remain fixed."""
    for age, law, drawn, width, _ in frozen_actual_rows(base, real, events, width_at_M):
        if reference_forks and age == REPEAT:
            for parent, child in (("intact", "omit_K"), ("omit_M", "omit_M_K")):
                arms[child] = arms[parent].fork(child)
        current = {}
        for label in ("intact", "omit_M", "omit_D", "omit_J"):
            if label not in arms:
                continue
            # M/D retain their historical preference. J uses the actual payer throughout.
            must_use = label == "omit_J" or age == END or (
                age == trigger and label in ("intact", "omit_D"))
            current[label] = arms[label].retain(book, age, law, drawn, width, require_drawn=must_use)
        for child, parent in (("omit_K", "intact"), ("omit_M_K", "omit_M")):
            if child not in arms:
                continue
            if age == REPEAT:
                arms[child].skip(age)
            else:
                reference = current[parent]
                payer = reference["required_payer"] if reference and reference["passes"] else None
                arms[child].retain(book, age, law, drawn, width, fixed=payer, use_reference=True)
    return arms


def augment_J(book, already, choice, real_width):
    z = real_width + len(already.private_bits)
    x, y, c = (choice[k] for k in ("x", "y", "c"))
    a, b, d = already.names((x, y, c))
    laws, pairs = paid.supplement.additions(a, b, d, z)
    arms = Arm("omit_J", already.stage, already.shifts + ((real_width, 1),),
               already.private_bits + ((z, x, 1),))
    source_steps = []
    for i, (law, pair) in enumerate(zip(laws, pairs, strict=True)):
        step = book.step(arms.stage, law, z + i, pair, "supplement_J_at_M")
        source_steps.append(step)
        if not step["passes"]:
            arms.first_failure = {"birth": SOURCE, "phase": "J_supplement_at_M", **step}
            return arms, source_steps
        arms.stage += (law,)
    arms.state_at_M = arms.stage
    return arms, source_steps


def at(arm, age):
    row = next((entry for entry in arm.steps if entry["birth"] == age), None)
    return row if row is not None else {"birth": age, "reached": False, "first_failure": arm.first_failure}


def legal_end(arm):
    row = at(arm, END)
    return arm.first_failure is None and bool(row.get("passes")) and bool(row.get("drawn_used"))


class Readout(paired.Paired):
    """Use the exact paired reader with the individually fixed private maps."""

    def __init__(self, base, birth_roster, source, founder, arms):
        self.stage = base + birth_roster
        self.width = max(map(max, self.stage)) + 1
        self.Q, self.forbidden = tuple(source["quartet"]), tuple(source["old_excluded"])
        self.blockers = tuple([-lit for lit in exact.literals(self.Q, word)] for word in self.forbidden)
        self.arms = arms
        self.indices = {
            "intact": (), "requested_intact": (), "omit_M": (len(base) + SOURCE - 1,),
            "omit_K": (len(base) + REPEAT - 1,), "omit_M_K": (len(base) + SOURCE - 1, len(base) + REPEAT - 1),
            "omit_D": (source["starting_index"],), "omit_J": (len(base) + founder["founder_birth"] - 1,),
        }
        self.before = self.snapshot(self.stage[:-1], is_before=True)
        self.after = self.snapshot(self.stage, is_before=False)

    def _indices(self):
        return {label: self.indices[label] for label in self.arms}

    def _map(self, label, names):
        return self.arms[label].names(names)

    def _lift(self, label, state):
        return self.arms[label].lift(state)

    def _private_bits(self, label):
        return tuple(private for private, _, _ in self.arms[label].private_bits)

    def snapshot(self, stage, *, is_before):
        def reached(arm):
            end = at(arm, END)
            if is_before:
                return arm.before if end.get("before_sha256") else None
            return arm.stage if end.get("passes") else None
        return {"width": max(map(max, stage)) + 1,
                "raw": {label: paired.erased(stage, cuts) for label, cuts in self._indices().items()},
                "paid": {label: reached(arm) for label, arm in self.arms.items()}}


def target_report(base, real, source, founder, arms, archived_loss, old):
    readout = Readout(base, real, source, founder, arms)
    tables = {phase: {label: readout._panel(view, label, TARGET) for label in arms}
              for phase, view in (("before", readout.before), ("after", readout.after))}
    raw_before = tables["before"]["intact"]["target"]["raw"]
    raw_after = tables["after"]["intact"]["target"]["raw"]
    require(len(raw_before) == 16 and len(raw_after) == 14 and exact.quartet_shape(archived_loss["after_mask"])["is_knot"]
            and tuple(word for word in exact.WORDS if word not in raw_after) == SIGNS
            and TARGET[archived_loss["replaced_slot"]] in real[-1], "The archived direct 16-to-14 change differs")
    for arm in ("omit_M", "omit_K"):
        require(all(value not in tables["after"][arm]["target"]["raw"] for value in SIGNS),
                "A single source omission restores a target sign")
    restored, inputs = {}, {}
    for label in paired.STRICT_CUTS:
        if label not in arms:
            continue
        current = tables["after"][label]["target"]
        require(all(value in current["raw"] and value not in current["raw_Q_reimposed"] for value in SIGNS),
                "A strict archived cut fails to restore through the source words")
        saved = old["signed_restorations"][label]
        use_saved = {**current, "raw": {**current["raw"], **{row["word"]: row["real"] for row in saved}}}
        restored[label] = readout._signed_restorations(label, use_saved, TARGET, SIGNS, True)
        require([row["restored_original_count"] for row in restored[label]] == [20, 20],
                "Archived restored input counts differ")
    slot = archived_loss["replaced_slot"]
    for value in SIGNS:
        sibling = value[:slot] + value[slot].translate(exact.FLIP) + value[slot + 1:]
        support = actual.original_supports(readout.before["raw"]["intact"], TARGET, value)
        post = actual.original_supports(readout.after["raw"]["intact"], TARGET, sibling)
        require(len(support) == 14 and support <= post, "The intact original inputs differ")
        matching = []
        for label in arms:
            pre, after = (view["paid"][label] for view in (readout.before, readout.after))
            if pre is None or after is None:
                continue
            mapped = readout._map(label, TARGET)
            close = tuple(readout._map(label, readout.stage[i]) for i in readout.indices[label])
            require(actual.original_supports(pre + close, mapped, value) == support
                    and support <= actual.original_supports(after + close, mapped, sibling),
                    "A reached paid comparison changes the exact intact input set")
            matching.append(label)
        inputs[value] = {"sibling": sibling, "before": sorted(support), "survives": sorted(support & post),
                         "paid_reinstated_matches": matching}
    return {"tables": tables, "signed_complete_restorations": restored, "intact_original_inputs": inputs}


def chosen_context(receipt=None):
    """The only two matched contexts that can pass to the next chronological study."""
    if receipt is None or isinstance(receipt, (str, Path)):
        receipt = unpack(Path(receipt or RECORD / "receipt.json.gz").read_bytes())
    return receipt["chosen_context"]


chosen_controls = chosen_context


def chronological_summary(arms, request_age):
    return {name: {"first_failure": arm.first_failure, "at_request": at(arm, request_age),
                   "at_51": at(arm, END), "steps": arm.steps,
                   "stage_at_M": exact.stamp(arm.state_at_M),
                   "last_valid_stage_sha256": exact.stamp(arm.stage)}
            for name, arm in arms.items()}


def replay(plan_seal, source_seal):
    started = perf_counter()
    frozen, disposition_ref = read_dispositions(plan_seal, source_seal)
    base, births, offers, source, sealed, source_refs = source_inputs()
    require(frozen["source_inputs"] == source_refs and frozen["M_stage_sha256"] == exact.stamp(base + births),
            "The frozen dispositions have a different source")
    real, events, loss, old, prior_D_failure, raw_refs = suffix_inputs(births, offers)
    book = paid.old.GateBook()
    request, ledger, shadows = shadow_requests(book, base, real, events, frozen, source["starting_index"])
    width_at_M = frozen["context"]["width"]
    source_j, J_proof = initial_J(base, births, offers, source, sealed["source_decision"]["J_choice"])
    old_paid = frozen["baseline_rosters"]
    # Retain the original five histories with their fixed actual and M-neutral references.
    primary = {"intact": baseline_arm("intact", old_paid["actual"], frozen["context"]),
               "omit_M": baseline_arm("omit_M", old_paid["omit_M"], frozen["context"]), "omit_J": source_j}
    request_age = request["birth"] if request else None
    report = {"plan_seal": plan_seal, "dispositions": disposition_ref, "raw_inputs": raw_refs,
              "original_registered_matches": 0, "original_registered_D_failure": prior_D_failure,
              "source": SOURCE, "repeat": REPEAT, "target_birth": END, "request_search": ledger, "request": request,
              "registered_raw_result": old["summary"], "paid_passes": False, "J_source_proof": J_proof,
              "pair_shadows": [{"pair": pair, "chronology": chronological_summary(arms, request_age)}
                               for pair, arms in shadows.items()]}
    for age, law, _, _, before in frozen_actual_rows(base, real, events, width_at_M):
        checked = book.check(before + (law,))
        require(checked["passes"] and checked["ordered_stage_sha256"] == events[age - 1]["stage_sha256"],
                "A saved physical accepted birth fails its complete gate")
    J_at_M = Arm("omit_J", source_j.stage, source_j.shifts, source_j.private_bits)
    suffix(book, base, real, events, width_at_M, primary, reference_forks=True)
    if request is None:
        report.update(status="no_actual_payer_request", primary_chronology=chronological_summary(primary, None))
        report["chosen_context"] = {"passes": False, "first_failure": {"reason": "no_actual_payer_request"}}
        return report
    require(request_age == 41 and request["actual_drawn_pair"] == (9, 22) and not request["some_alias_available"],
            "The independently selected request differs from the registered chronology")
    decision, = [arm for arm in frozen["dispositions"] if tuple(arm["pair"]) == request["actual_drawn_pair"]]
    report["selected_disposition"] = decision
    if not decision["passes"]:
        report.update(status="chosen_source_refusal", primary_chronology=chronological_summary(primary, request_age))
        report["chosen_context"] = {"passes": False, "first_failure": {"birth": SOURCE, "reason": decision["status"]}}
        return report
    pair_source, choice = decision["rosters"], decision["selection"]
    selected = shadows[request["actual_drawn_pair"]]
    primary.update(requested_intact=selected["intact"], omit_D=selected["omit_D"])
    targets = target_report(base, real, source, sealed["source_decision"]["founder"], primary, loss, old)
    approved = all(legal_end(arm) for arm in primary.values())
    paid_failures = sorted((arm.first_failure for arm in primary.values() if arm.first_failure), key=lambda row: row["birth"])
    width_at_end = max(map(max, base + real)) + 1
    if approved:
        report["chosen_context"] = {
            "passes": True, "birth": END, "real_width": width_at_end, "real_stage": base + real,
            "chosen_pair": request["actual_drawn_pair"], "supplement": choice,
            "intact": selected["intact"].export(), "omit_D": selected["omit_D"].export(),
        }
    else:
        reason = paid_failures[0] if paid_failures else {"birth": END, "reason": "actual_final_payer_missing"}
        report["chosen_context"] = {"passes": False, "first_failure": reason}
    report.update(status="matched_paid_at_51" if approved else "chosen_or_control_failed", paid_passes=approved,
                  primary_chronology=chronological_summary(primary, request_age), primary_target=targets)

    # This separate sensitivity adds the very same supplement to the earlier J history
    # as well. Its status cannot alter the source disposition or the selected request.
    augmented_J, added_J_steps = augment_J(book, J_at_M, choice, width_at_M)
    stronger = {
        "intact": baseline_arm("intact", pair_source["actual"], frozen["context"], choice),
        "omit_M": baseline_arm("omit_M", pair_source["omit_M"], frozen["context"], choice),
        "omit_D": baseline_arm("omit_D", pair_source["omit_starting"], frozen["context"], choice),
        "omit_J": augmented_J,
    }
    suffix(book, base, real, events, width_at_M, stronger, trigger=request_age, reference_forks=True)
    report["all_controls_augmented"] = {
        "passes": all(legal_end(arm) for arm in stronger.values()), "J_supplement_writes_at_M": added_J_steps,
        "chronology": chronological_summary(stronger, request_age),
        "target": target_report(base, real, source, sealed["source_decision"]["founder"], stronger, loss, old),
    }
    report["gate_proofs"] = book.proofs
    report["seconds"] = perf_counter() - started
    return report


def calibrate():
    """Test the helper against the unrelated single-pair B371 calibration."""
    start = perf_counter()
    prior = paid.PREVIOUS
    family = f"artifacts/{prior}/{paid.FAMILY}"
    form, _ = recorded(CALIBRATION_SEAL, f"{family}/enrollment/group-6.json")
    chosen, _ = recorded(CALIBRATION_SEAL, f"{family}/source-control/group-6.json.gz")
    known, _ = recorded(CALIBRATION_SEAL, f"{family}/later/group-6.json")
    source = chosen["source"]
    inputs = (source["base"], form["births"], source, form["accepted_events"])
    old = paid.Paid(*inputs)
    require(old.prepare(False)["passes"], "The unrelated baseline no longer calibrates")
    pair_source = prepare_pairs(old)
    one, = pair_source["dispositions"]
    control = paid.Paid(*inputs)
    expected = control.prepare(True)
    require(one["passes"] and expected["passes"]
            and exact.stamp(one["selection"]) == exact.stamp(expected["selection"])
            and exact.stamp(one["rosters"]) == exact.stamp(control.setups["revised"].paid)
            and (one["selection"]["x"], one["selection"]["c"]) == (11, 1),
            "The per-pair extraction changed the inherited single-pair choice")
    label = "omit_D"
    arm = baseline_arm(label, one["rosters"]["omit_starting"], pair_source["context"], one["selection"])
    width = pair_source["context"]["width"]
    age = len(form["births"])
    for birth, offer in enumerate(known["accepted_events"][age:62], age + 1):
        law, drawn = tuple(offer["knot"]), tuple(offer["held_pair"])
        receipt = arm.retain(old.book, birth, law, drawn, width, require_drawn=birth in (24, 62))
        require(receipt["passes"], "The unrelated paid comparison no longer replays")
        width += int(max(law) == width)
    require(at(arm, 24)["drawn_used"] and at(arm, 62)["drawn_used"]
            and at(arm, 62)["drawn"] == (5, 35), "The unrelated held payer no longer calibrates")
    return {"unrelated_fixture": "published B371 rehearsal on its earlier group 6", "pair": one["pair"],
            "matching_choice": one["selection"], "replayed_steps": len(arm.steps),
            "actual_payer_used_at_24_and_62": True, "seconds": perf_counter() - start}


def emit(value, path):
    if path is None:
        print(json.dumps(value, indent=2))
        return
    raw = (json.dumps(value, indent=2) + "\n").encode()
    path.write_bytes(gzip.compress(raw, mtime=0) if path.suffix == ".gz" else raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="phase", required=True)
    sub.add_parser("calibrate", help="Recheck the unrelated archival B371 case only")
    for phase, name in (("prepare", "source.json.gz"), ("replay", "receipt.json.gz")):
        command = sub.add_parser(phase)
        command.add_argument("--plan-seal", required=True)
        command.add_argument("--out", type=Path, default=RECORD / name)
        if phase == "replay":
            command.add_argument("--source-seal", required=True)
    args = parser.parse_args()
    if args.phase == "calibrate":
        emit(calibrate(), None)
    elif args.phase == "prepare":
        result = prepare(args.plan_seal)
        emit(result, args.out)
        emit({"source_age": result["M_age"], "pair_dispositions": [
            {key: row[key] for key in ("pair", "status", "selection")} for row in result["dispositions"]]}, None)
    else:
        result = replay(args.plan_seal, args.source_seal)
        emit(result, args.out)
        emit({k: result[k] for k in ("status", "paid_passes", "request")}, None)


if __name__ == "__main__":
    main()
