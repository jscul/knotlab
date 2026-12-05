"""Replay the one sealed source-payment sensitivity, without drawing growth."""

import argparse
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from pathlib import Path
import subprocess
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
FAMILY = f"{TICKET}-E001_free"
ARCHIVE = f"artifacts/{TICKET}/{FAMILY}"
PLAN_SEAL = "d49d1b40de5c57752e5c99976cf9e9418b9b874c"
SOURCE_SEAL = "beb10acf04e50b442364660be9ece2a5e0d7a828"
REPEAT_SEAL = "581a98ef4b4ea8eab826f8fdfe0fd73ef6487d7b"
OUTCOME_SEAL = "55734fa180593362cf7ee8ef0c31ce4f3a72f5ad"
M_AGE, K_AGE, PAY_AGE, USE = 22, 30, 41, 51
TARGET, SIGNS = (0, 3, 32, 15), ("0010", "1101")


def load_paired():
    spec = spec_from_file_location("fixed_paired_source", ROOT / "experiments" / TICKET / FAMILY / "paired.py")
    paired = module_from_spec(spec)
    spec.loader.exec_module(paired)
    return paired


paired = load_paired()
original, exact, require = paired.paid, paired.read, paired.require


def git_bytes(seal, path):
    return subprocess.check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)


def archived(seal, path):
    raw = git_bytes(seal, f"{ARCHIVE}/{path}")
    return json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw), {
        "file": path, "seal": seal, "sha256": sha256(raw).hexdigest(),
    }


def check_plan(seal):
    require(seal == PLAN_SEAL, "This replay requires the registered supplemental plan seal")
    name = HERE / "plan.md"
    frozen = git_bytes(seal, str(name.relative_to(ROOT)))
    require(name.read_bytes() == frozen, "The working plan differs from its Git seal")
    return sha256(frozen).hexdigest()


def source_only():
    """Return just the fixed enrollment through M to the earlier rule."""
    enrollment, enrolled_ref = archived(SOURCE_SEAL, "enrollment/group-1.json")
    receipt, source_ref = archived(SOURCE_SEAL, "source-control/group-1.json.gz")
    source = receipt["source"]
    base, births = exact.laws_of(source["base"]), exact.laws_of(enrollment["births"])
    events = enrollment["accepted_events"]
    require(len(base) == 32 and len(births) == len(events) == enrollment["terminal_birth"] == M_AGE
            and births[-1] == (13, 23, 30) and tuple(source["starting_knot"]) == (2, 9, 22)
            and tuple(source["quartet"]) == (0, 3, 8, 15) and tuple(source["old_excluded"]) == ("0000", "1111")
            and enrollment["decision"] == receipt["source_decision"]
            and enrollment["stage_sha256"] == exact.stamp(base + births),
            "The fixed source through M differs from the sealed enrollment")
    return base, births, events, source, receipt, [enrolled_ref, source_ref]


class RevisedReferenceView:
    """Expose only the already enrolled revised comparison to the paired reader.

    The paired reader calls the reference slot 'baseline'. This view publishes
    the fixed revised stages in that slot and stops each paid arm at its failure.
    """

    def __init__(self, control, preparation):
        self.preparation = preparation
        self.reference = control.setups["revised"]
        self.setups = {"baseline": self.reference}
        self.book = control.book
        self.raw = dict(control.raw)
        self.width, self.age = control.width, control.age
        self.first_failure = {}
        self.physical_steps = []

    def prepare(self, baseline_required):
        require(baseline_required is False and self.preparation["passes"],
                "The paired reader must see the one already fixed revised comparison")
        return self.preparation

    def advance(self, age, knot, event):
        law = original.knot(knot)
        drawn, = original.offer_pairs((law,), (event,))
        require(age == self.age + 1 == event["birth"], "The fixed replay skipped a physical birth")
        true_stage = self.raw["actual"]
        actual = original.funding(true_stage, law, self.width, drawn)
        actual_gate = self.book.check(true_stage + (law,))
        require(actual["chosen"] == drawn and actual_gate["passes"]
                and actual_gate["ordered_stage_sha256"] == event["stage_sha256"],
                "A saved actual payer or whole-stage gate differs")
        self.physical_steps.append({"birth": age, "knot": law, "payer": drawn, "funding": actual, "gate": actual_gate})
        mapped, preferred = self.reference.map(law), self.reference.map(drawn)
        rows = {}
        for name, stage in self.reference.paid.items():
            if name in self.first_failure:
                rows[name] = {"stopped_at": self.first_failure[name]["birth"], "funding": {"chosen": None}}
                continue
            funding = original.funding(stage, mapped, self.width + self.reference.extra, preferred)
            require(actual["fresh"] == funding["fresh"], "Private payment changed the real fresh-name clock")
            row = {"birth": age, "funding": funding, "before_sha256": exact.stamp(stage),
                   "mapped_knot": mapped, "mapped_drawn_payer": preferred}
            rows[name] = row
            if funding["chosen"] is None:
                self.first_failure[name] = {**row, "status": "payer_unavailable"}
                continue
            row["gate"] = self.book.check(stage + (mapped,))
            if row["gate"]["passes"]:
                self.reference.paid[name] = stage + (mapped,)
            else:
                self.first_failure[name] = {**row, "status": "whole_stage_gate_failed"}
        self.raw = {name: stage + (law,) for name, stage in self.raw.items()}
        self.width += int(actual["fresh"])
        self.age = age
        return {"mapped_knot": mapped, "mapped_drawn_payer": preferred, "arms": rows}


def bound_suffix(enrolled_births, enrolled_events):
    physical, physical_ref = archived(OUTCOME_SEAL, "later/group-1.json")
    repeat, repeat_ref = archived(REPEAT_SEAL, "repeat/group-1.json")
    readings, reading_ref = archived(OUTCOME_SEAL, "later-readings/group-1.json.gz")
    names = tuple(map(tuple, physical["births"][:USE]))
    events = physical["accepted_events"][:USE]
    need_raw = [row for row in physical["raw"] if row[5] == "accepted" and row[1] <= USE]
    chosen = repeat["decision"]
    require(names[:M_AGE] == enrolled_births and events[:M_AGE] == enrolled_events
            and tuple(map(tuple, repeat["births"])) == names[:K_AGE] and repeat["accepted_events"] == events[:K_AGE]
            and tuple(chosen["knot"]) == names[K_AGE - 1] == (12, 23, 30) and chosen["birth"] == K_AGE
            and len(need_raw) == len(events) == USE
            and all(ev["birth"] == raw[1] and ev["raw_draw"] == raw[0] and ev["held_pair"] == raw[2]
                    and ev["knot"] == raw[4] for ev, raw in zip(events, need_raw, strict=True))
            and names[PAY_AGE - 1] == (9, 22, 36) and events[PAY_AGE - 1]["held_pair"] == [9, 22]
            and names[-1] == (7, 19, 32) and events[-1]["held_pair"] == [7, 19],
            "The saved repeat, pay-sensitive step, or later endpoint differs")
    at_use = next(row for row in readings["readings"] if row["birth"] == USE)
    loss, = [row for row in at_use["losses"] if tuple(row["axes"]) == TARGET and tuple(row["lost_by_bin"]) == SIGNS]
    registered, = [case for case in readings["pair"]["uses"] if case["summary"]["birth"] == USE
                   and tuple(case["summary"]["axes"]) == TARGET and tuple(case["summary"]["signs"]) == SIGNS]
    D_failure = readings["pair"]["first_failure"]["omit_D"]
    require(registered["summary"]["full_raw"] and not registered["summary"]["primary"]
            and D_failure["birth"] == PAY_AGE and not D_failure["actual_pair_held"],
            "The registered result is not the specified full logical miss")
    return names, events, chosen, loss, registered, D_failure, [repeat_ref, physical_ref, reading_ref]


def pay_summary(step, failures):
    records = {}
    for name in ("keep_M_K", "omit_M", "omit_K", "omit_M_K", "omit_D", "omit_J"):
        row = step["arms"][name]
        checked = row.get("proof", row)
        records[name] = {
            "retained_write_passes": row["passes"], "actual_pair_held": row.get("actual_pair_held"),
            "actual_pair_used": row.get("actual_pair_used"), "mapped_knot": row.get("mapped_knot"),
            "mapped_payer": checked.get("funding", {}).get("chosen"), "available": checked.get("funding", {}).get("aliases"),
            "gate": checked.get("gate"), "first_failure": failures.get(name),
        }
    return records


def signed_archived_states(switches, old):
    """Try every private completion of the exact archived restoring real states."""
    results = {}
    for name in paired.STRICT_CUTS:
        raw, private = switches.after["raw"][name], switches.after["paid"][name]
        cuts = [switches.stage[i] for i in switches._indices()[name]]
        rows = {}
        for saved in old["signed_restorations"][name]:
            value, word = int(saved["real"], 16), saved["word"]
            require(word in SIGNS and paired.deep.law_holds(value, raw)
                    and all(not paired.deep.law_holds(value, (law,)) for law in cuts)
                    and exact.bits(value, TARGET) == word and exact.bits(value, switches.Q) in switches.forbidden,
                    "A saved signed state fails its literal restoring cut")
            entry = rows[word] = {"real": hex(value), "source_word": exact.bits(value, switches.Q),
                                  "omitted_laws": cuts, "paid_reached": private is not None}
            if private is None:
                continue
            lift = switches._lift(name, value)
            private_names = switches._private_bits(name)
            real_names = tuple(range(switches.width))
            mapped_real = switches._map(name, real_names)
            extensions = [lift ^ sum(bit << name for bit, name in zip(bits, private_names, strict=True))
                          for bits in product((0, 1), repeat=len(private_names))]
            allowed = [state for state in extensions if paired.deep.law_holds(state, private)]
            need_reinstatement = {
                str(law): [hex(state) for state in allowed
                           if paired.deep.law_holds(state, (switches._map(name, law),))]
                for law in cuts
            }
            bypass = [hex(state) for state in allowed
                      if exact.bits(state, switches._map(name, switches.Q)) not in switches.forbidden]
            require(lift in allowed and all(exact.bits(state, mapped_real) == exact.bits(value, real_names) for state in allowed)
                    and not any(need_reinstatement.values()) and not bypass, "The fixed complete private switch fails")
            entry.update(complete_paid_extensions=list(map(hex, allowed)), with_law_reinstated=need_reinstatement,
                         with_Q_reimposed=bypass)
        results[name] = rows
    return results


def cohorts(switches, slot):
    output = {}
    before, after = switches.before, switches.after
    for value in SIGNS:
        sibling = value[:slot] + value[slot].translate(exact.FLIP) + value[slot + 1:]
        support = paired.actual.original_supports(before["raw"]["keep_M_K"], TARGET, value)
        survives = paired.actual.original_supports(after["raw"]["keep_M_K"], TARGET, sibling)
        require(len(support) == 14 and support <= survives, "The registered original inputs differ")
        restored = {name: paired.actual.original_supports(after["raw"][name], TARGET, value)
                    for name in paired.STRICT_CUTS}
        require(all(len(states) == 20 for states in restored.values()), "The registered restored original sets differ")
        paid_intact = []
        for name, indices in switches._indices().items():
            pre, post = before["paid"][name], after["paid"][name]
            if pre is None or post is None:
                continue
            axis = switches._map(name, TARGET)
            restated = tuple(switches._map(name, switches.stage[index]) for index in indices)
            paid_before = paired.actual.original_supports(pre + restated, axis, value)
            paid_after = paired.actual.original_supports(post + restated, axis, sibling)
            require(paid_before == support and support <= paid_after, "A restored paid arm changes an exact intact input")
            if name in restored:
                paid_cut = paired.actual.original_supports(post, axis, value)
                require(paid_cut == restored[name], "A paid omission changes the exact restored original inputs")
            paid_intact.append(name)
        order = lambda collection: sorted(collection, key=lambda item: int(item, 16))
        output[value] = {"sibling": sibling, "before": order(support), "same_input_survives": order(support & survives),
                         "restored_in_cuts": {name: order(states) for name, states in restored.items()},
                         "same_intact_inputs_under_reinstatement": paid_intact}
    return output


def measure(seal):
    started = perf_counter()
    plan_sha = check_plan(seal)
    base, births, offers, source, control, references = source_only()
    inherited = paired.actual.parent_module("paid")
    original_source = inherited.Paid(base, births, source, offers)
    enrolled = original_source.prepare(True)
    require(exact.stamp(enrolled["baseline"]["selection"]) == exact.stamp(control["source_decision"]["baseline"]),
            "The earlier rule does not recover the originally selected M/D source")
    report = {"study": "fixed retrospective source-payment sensitivity", "plan_seal": seal, "plan_sha256": plan_sha,
              "original_sample_paid_matches": 0, "original_outcome_seal": OUTCOME_SEAL,
              "registered_logical_positive": {"group": 1, "birth": USE, "target": TARGET, "lost": SIGNS},
              "registered_payment_miss": {"birth": PAY_AGE, "knot": (9, 22, 36), "payer": (9, 22)},
              "source_references": references, "source_preparation": enrolled,
              "passes": False, "stop": "source_refusal", "source_birth": M_AGE, "revised_suffix_births": 0,
              "reached_41": False, "reached_51": False}
    if enrolled["revised"] is not None:
        D_index = source["starting_index"]
        lower_cut = base[:D_index] + base[D_index + 1:] + births
        pairs = tuple(combinations(base[D_index], 2))
        donors = [{"pair": pair, "donors": [law for law in lower_cut if set(pair) <= set(law)]} for pair in pairs]
        require(donors == enrolled["revised"]["D_pair_donors"], "The fixed source pair census differs")
        report["real_pairs_in_D_omission_at_M"] = donors
        report["supplement_attempt_count"] = len(enrolled["revised"]["attempts"])
    if not enrolled["passes"]:
        return {**report, "source_status": enrolled["status"], "seconds": perf_counter() - started}
    require(enrolled["revised"]["missing_original_pairs"] == [(9, 22)], "The earlier rule found a different missing pair")
    founder, = paired.actual.formation(base, births, source, offers)
    J = paired.actual.Actual(base, births, source, offers, founder)
    require(J.lock()["passes"] and exact.stamp(J.lock()["selection"]) == exact.stamp(control["source_decision"]["J_choice"]),
            "The originally fixed introducing comparison does not replay")
    reference = RevisedReferenceView(original_source, enrolled)
    switches = paired.Paired(base, births, source, reference, J)
    physical, events, fixed_K, target, registered, prior_failure, outcome_refs = bound_suffix(births, offers)
    report.update(outcome_references=outcome_refs, original_paid_failure=prior_failure)
    for i in range(M_AGE + 1, USE + 1):
        law, offer = physical[i - 1], events[i - 1]
        marker = switches.advance(i, law, offer, reference.advance(i, law, offer), J.advance(law, offer))
        if "first_repeat" in marker:
            require(i == K_AGE and exact.stamp(marker["first_repeat"]) == exact.stamp(fixed_K),
                    "The source-only repeat differs from its saved choice")
    require(switches.first_repeat is not None, "The saved source-only repeat did not occur")
    result = switches.test(target)
    require(result["full_raw"], "The saved full raw result differs")
    steps = {row["birth"]: row for row in switches.steps}
    payer_at_41 = pay_summary(steps[PAY_AGE], switches.first_failure)
    payer_at_51 = pay_summary(steps[USE], switches.first_failure)
    report.update(passes=result["primary"], stop="birth_51" if result["primary"] else "one_or_more_comparisons_failed",
                  M=M_AGE, K=K_AGE, N=USE, raw_and_paid_outcome=result,
                  revised_suffix_births=len(switches.steps),
                  reached_41=any(row["actual_pair_used"] for row in payer_at_41.values()),
                  reached_51=any(row["actual_pair_used"] for row in payer_at_51.values()),
                  payer_at_41=payer_at_41, payer_at_51=payer_at_51,
                  exact_original_inputs=cohorts(switches, target["replaced_slot"]),
                  archived_complete_signed_states=signed_archived_states(switches, registered),
                  physical_steps=reference.physical_steps, paired_receipt=switches.receipts(),
                  J_receipt=J.receipts(), seconds=perf_counter() - started)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan-seal", required=True)
    parser.add_argument("--out", type=Path, help="Optionally write the full receipt, gzip when the name ends in .gz")
    args = parser.parse_args()
    result = measure(args.plan_seal)
    if args.out is None:
        print(json.dumps(result, indent=2))
    else:
        data = (json.dumps(result, indent=2) + "\n").encode()
        if args.out.suffix == ".gz":
            data = gzip.compress(data, mtime=0)
        args.out.write_bytes(data)
        print(json.dumps({k: result[k] for k in ("passes", "stop", "seconds")}, indent=2))


if __name__ == "__main__":
    main()
