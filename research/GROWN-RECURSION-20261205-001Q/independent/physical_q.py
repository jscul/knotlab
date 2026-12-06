"""Independently reproduce the ordered proposal law and exact physical gates."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json
from random import Random
from time import perf_counter

from donors_q import CAPS, J_ARTIFACT, J_CODE, J_DONOR_SEAL, sealed, remember, digest, equal, require
from chronology370 import check_refusal, names, native_pairs, state_of, whole_gate
from pysat.solvers import Glucose4
from relations370 import clauses, held, mask, obeys, word


J_SCIENCE = "a60f12fef512fb645a2182d53ef657e3d030c4ff"
OLD_PROBABILITY = Fraction(9, 10)


def pick(rng, mode, all_pairs, latest, present):
    """Draw from the order fixed by the design, without a coin before the first upper name."""
    incident = [p for p in all_pairs if latest in p] if latest is not None else []
    require(latest is None or bool(incident), "An accepted upper introduction has no held pair")
    if mode == "uniform":
        component = "uniform"
    elif latest is None:
        component = "uniform_before_upper_name"
    else:
        component = "newest" if rng.random() < 0.5 else "uniform_component"
    pool = incident if component == "newest" else all_pairs
    pair = rng.choice(pool)
    third = rng.randrange(present) if rng.random() < 0.9 else present
    return pair, third, component, len(incident)


def raw_mass(mode, pair, third, width, total, incident, latest):
    weight = Fraction(1, total)
    if mode == "newest_pair" and latest is not None:
        weight = Fraction(1, 2 * total) + (Fraction(1, 2 * incident) if latest in pair else 0)
    return weight * (OLD_PROBABILITY / width if third < width else 1 - OLD_PROBABILITY)


def actual_mark(decision, phase):
    return (decision is not None and decision["phase"] == phase and decision.get("status") is None
            and "knot" in decision)


def announced_mass(raw, context):
    pair, third = tuple(raw[2]), raw[3]
    width = 27 if context["latest_upper"] is None else context["latest_upper"] + 1
    probabilities = {mode: raw_mass(mode, pair, third, width, context["held_pairs"], context["latest_pairs"], context["latest_upper"])
                     for mode in ("uniform", "newest_pair")}
    return {mode: (q.numerator, q.denominator) for mode, q in probabilities.items()}


def table(stage):
    sponsors = defaultdict(list)
    for i, knot in enumerate(stage):
        for pair in combinations(knot, 2):
            sponsors[pair].append(i)
    return dict(sponsors)


def tape_trace(base, tape, mode, previous_checkpoint=None):
    """Run no proposal beyond the sealed raw ledger."""
    require(mode in ("uniform", "newest_pair"), "The physical replay has an unregistered proposal arm")
    births = tuple(map(tuple, tape["births"]))
    raw, refusals, accepted = tape["raw"], tape["refusals"], tape["accepted_events"]
    checkpoint = tape["checkpoint"]
    require(len(accepted) == len(births) == tape["terminal_birth"] == checkpoint["at_birth"] and len(raw) == checkpoint["at_raw_draw"]
            and len(refusals) == len({r["raw_draw"] for r in refusals}),
            "A physical cursor disagrees with the closed offered or accepted counts")
    typed_names = names(base)
    require(typed_names == set(range(27)) and len(set(base)) == len(base), "The sampler starts without its contiguous registered lower names")
    history = tuple(base)
    current = 0
    newest, width = None, len(typed_names)
    sponsors = table(history)
    refused = {r["raw_draw"]: r for r in refusals}
    checked, latest_introductions, mixed, raw_details = set(), [], defaultdict(Counter), []
    exact_prefix_witnesses, disposition, boundary = [], Counter(), None
    guard_offset = max(names(base + births)) + 2
    generator = Random(tape["seed"])
    with Glucose4(bootstrap_with=clauses(history)) as solver:
        for index, row in enumerate(raw, 1):
            require(len(row) == 7 and current < len(births), "The consumed raw ledger goes past its terminal accepted birth")
            if previous_checkpoint is not None and index == previous_checkpoint["at_raw_draw"] + 1:
                cursor = digest(generator.getstate())
                require(cursor == previous_checkpoint["rng_state_sha256"] and current == previous_checkpoint["at_birth"],
                        "The continued phase reaches a different proposal RNG or accepted cursor at its earlier mark")
                boundary = {"next_raw_draw": index, "last_accepted_birth": current, "rng_state_sha256": cursor, "latest_upper": newest}
            pair, third, component, incident = pick(generator, mode, sorted(sponsors), newest, width)
            law = tuple(sorted((*pair, third)))
            repeated = third in pair or law in history
            verdict = "repeat" if repeated else "rejected" if index in refused else "accepted"
            equal(row[:6], (index, current + 1, pair, third, law, verdict), "the exact proposal RNG, old/new third or raw disposition")
            disposition[verdict] += 1
            mixed[component][verdict] += 1
            mass = raw_mass(mode, pair, third, width, len(sponsors), incident, newest)
            raw_details.append({"draw": index, "next_birth": current + 1, "latest_upper": newest, "held_pairs": len(sponsors),
                                "latest_pairs": incident, "component": component, "verdict": verdict,
                                "spelling_probability": (mass.numerator, mass.denominator)})
            if repeated:
                require(index not in refused and row[6] is None, "A purely syntactic repeat has been classified by the physical gate")
                continue
            if verdict == "rejected":
                refused_offer = refused[index]
                equal(refused_offer.get("offer", law), law, "the refusal's nominated physical knot")
                require(refused_offer.get("next_birth", current + 1) == current + 1 and row[6] is not None,
                        "A recorded refusal belongs to another stable accepted prefix")
                check_refusal(solver, history, law, guard_offset + index, refused_offer)
                checked.add(index)
                continue
            old_width = width
            if third < width:
                require(solver.solve(assumptions=held(law, "000")), "An accepted old-name knot already lacked an equal word")
                predecessor = state_of(solver) & ((1 << width) - 1)
                require(obeys(predecessor, tuple(map(mask, history))) and word(predecessor, law) == "000",
                        "A preceding equal-word witness fails the exact current roster")
                exact_prefix_witnesses.append({"birth": current + 1, "law": law, "equal_predecessor": hex(predecessor)})
            expect = accepted[current]
            require(law == births[current] and index == expect["raw_draw"] and row[6] == expect["gate_reason"]
                    and expect["birth"] == current + 1 and expect["verdict"] == "accepted"
                    and expect["stage_sha256"] == digest(history + (law,)), "The event and the independently drawn spelling do not denote the same next stage")
            equal((expect["knot"], expect["held_pair"], expect["payer_roster_indices"], expect["third"]),
                  (law, pair, sponsors[pair], third), "all donors, the actual required payer and third")
            for clause in clauses((law,)):
                solver.add_clause(clause)
            for p in combinations(law, 2):
                sponsors.setdefault(p, []).append(len(history))
            history += (law,)
            current += 1
            if third == old_width:
                latest_introductions.append({"birth": current, "holder": third, "raw_draw": index, "intro_payer": pair})
                newest = third
                width += 1
    require(checked == set(refused) and current == len(births), "The sealed ledger lost accepted births or refusal checks")
    require(digest(generator.getstate()) == digest(checkpoint["rng_state"]) == checkpoint["rng_state_sha256"]
            and digest(history) == tape["stage_sha256"] and digest(raw) == tape["raw_sha256"]
            and digest(checkpoint["gate_bank"]) == checkpoint["gate_bank_sha256"], "The terminal proposal, roster or gate checkpoint binding differs")
    terminal = whole_gate(history)
    require(terminal["passes"], "The terminal tape omits a required native ternary word")
    require(previous_checkpoint is None or boundary is not None, "The later issued phase has no proposal beyond its earlier cursor")
    evidence = {"mode": mode, "seed": tape["seed"], "raw_draws": len(raw), "accepted": current,
            "all_refusals_verified": len(checked), "dispositions": dict(disposition), "rng_components": dict(mixed),
            "latest_upper": newest, "upper_introductions": latest_introductions, "all_initial_and_accepted_gates_verified": True,
            "final_stage_sha256": digest(history), "whole_stage_terminal": terminal, "rng_state_sha256": digest(generator.getstate()),
            "preceding_equal_states": exact_prefix_witnesses, "before_draw_context": raw_details}
    return evidence if boundary is None else evidence | {"resume_boundary": boundary}


def check_phase(base, donor, tape, arm, phase, upper_code, parent=None):
    authority = donor["authority"] | {"arm": arm, "upper_code": upper_code, "upper_seed": donor["authority"]["seeds"]["upper_seeds"][arm]}
    ancestor = {"R": "M", "use": "R"}.get(phase)
    if parent is None:
        require(ancestor is None, "An upper continuation needs the exact earlier paid mark")
        start, raw_before = 0, 0
        require(tape["whole_source_stage"] == digest(base), "The initial physical stage uses a different lower roster")
    else:
        start, raw_before = parent["terminal_birth"], len(parent["raw"])
        require(parent["phase"] == ancestor and actual_mark(parent["decision"], ancestor)
                and parent["decision"]["birth"] == start and parent["stop"] == "observer"
                and parent["authority"] == authority and parent["seed"] == authority["upper_seed"],
                "The next phase changed its earlier actual mark, payer branch or seed")
        require(tape["raw"][:raw_before] == parent["raw"] and tape["births"][:start] == parent["births"]
                and tape["accepted_events"][:start] == parent["accepted_events"]
                and tape["refusals"][:len(parent["refusals"])] == parent["refusals"],
                "A later phase replaces part of its authenticated earlier physical tape")
    require(tape["arm"] == arm and tape["phase"] == phase and tape["authority"] == authority
            and tape["seed"] == authority["upper_seed"] and tape["parent_sha256"] == (digest(parent) if parent is not None else None)
            and tape["donor_sha256"] == digest(donor), "The paired physical phase opens on another arm, lower layer or predecessor")
    require(tape["phase_start_birth"] == tape["starting_accepted_position"] == start and tape["requested_absolute_cap"] == start + CAPS[phase]
            and tape["new_accepted_events"] == tape["accepted_events"][start:]
            and start < tape["terminal_birth"] <= start + CAPS[phase], "A physical phase changes its registered accepted clock")
    stop, decision = tape["stop"], tape["decision"]
    require(stop in ("cap", "observer")
            and (stop == "cap" and decision is None and tape["terminal_birth"] == start + CAPS[phase]
                 or stop == "observer" and decision["birth"] == tape["terminal_birth"]),
            "A phase ends before its accepted cap without a bound chronological terminal decision")
    if decision is not None:
        require(actual_mark(decision, phase) or decision.get("status") == "irreversible" and phase != "M"
                and decision["phase"] == phase and decision["stage_sha256"] == tape["stage_sha256"]
                and decision["next_birth"] == tape["terminal_birth"] + 1,
                "A tape stops on neither its own mark nor a bound irreversible stage")
    checked = tape_trace(base, tape, arm, parent["checkpoint"] if parent is not None else None)
    focus = checked["before_draw_context"][raw_before:]
    dispositions = Counter(x["verdict"] for x in focus)
    segment = defaultdict(Counter)
    for row in focus:
        segment[row["component"]][row["verdict"]] += 1
    marks = None
    if actual_mark(decision, phase):
        event = tape["accepted_events"][-1]
        require(tuple(decision["knot"]) == tuple(event["knot"])
                and ("payer" not in decision or tuple(decision["payer"]) == tuple(event["held_pair"])),
                "A counted mark does not identify its actually offered knot or payer")
        marks = announced_mass(tape["raw"][-1], checked["before_draw_context"][-1])
    return {"start": start, "end": tape["terminal_birth"], "raw_before": raw_before, "raw": len(focus),
            "accepted": tape["terminal_birth"] - start, "dispositions": dict(dispositions), "physical_stop": stop,
            "terminal_decision": decision, "rng_components": dict(segment), "actual_mark_spelling_masses": marks, "cumulative_trace": checked}


class Calls:
    """A fixed closed-fixture call ledger, independent of actual seed generation."""

    def __init__(self, commands):
        self.expected = iter(commands)
        self.calls = []

    def checked(self, name, arg):
        step, expected, result = next(self.expected)
        equal((name, arg), (step, expected), "the before/after-first-introduction deterministic RNG call order")
        self.calls.append({"operation": name, "pool_size": len(arg) if name == "choice" else None})
        return result

    def random(self):
        return self.checked("random", None)

    def choice(self, pool):
        return self.checked("choice", pool)

    def randrange(self, width):
        return self.checked("randrange", width)


def closed_weighting(base, tape):
    first = next(b for b, event in enumerate(tape["accepted_events"], 1) if event["third"] >= 27)
    stage = base + tuple(map(tuple, tape["births"][:first]))
    start = sorted(native_pairs(base))
    after = sorted(native_pairs(stage))
    latest = tape["accepted_events"][first - 1]["third"]
    incident = [p for p in after if latest in p]
    plain = [p for p in after if latest not in p]
    require(latest == 27 and len(incident) == 2 and plain, "The archived first upper-introduction fixture changed")
    trials = [
        (start, None, 27, (start[0], 0, "uniform_before_upper_name", 0),
         [("choice", start, start[0]), ("random", None, 0.1), ("randrange", 27, 0)]),
        (after, latest, 28, (incident[1], 28, "newest", len(incident)),
         [("random", None, 0.49), ("choice", incident, incident[1]), ("random", None, 0.99)]),
        (after, latest, 28, (plain[0], 0, "uniform_component", len(incident)),
         [("random", None, 0.5), ("choice", after, plain[0]), ("random", None, 0.1), ("randrange", 28, 0)]),
    ]
    result = []
    for pool, up, w, expect, calls in trials:
        rng = Calls(calls)
        equal(pick(rng, "newest_pair", pool, up, w), expect, "the closed mixture-component fixture")
        require(next(rng.expected, None) is None, "Calibration skipped a required RNG call")
        result.append({"latest": up, "triple_spelling": expect, "calls": rng.calls})
    total = sum(raw_mass("newest_pair", p, t, 28, len(after), len(incident), latest) for p in after for t in range(29))
    ordinary, enriched = (raw_mass("newest_pair", p, 0, 28, len(after), len(incident), latest) for p in (plain[0], incident[0]))
    require(total == 1 and 0 < ordinary < enriched, "The component law loses full support or has incorrect total probability")
    return {"archived_first_upper_age": first, "held_after_first_upper": len(after), "incident_at_first_upper": len(incident),
            "scripted_transitions": result, "raw_probability_total": 1,
            "old_third_mass_off_latest": (ordinary.numerator, ordinary.denominator),
            "old_third_mass_on_latest": (enriched.numerator, enriched.denominator)}


def calibration():
    before = perf_counter()
    donor, donor_ref = sealed(J_DONOR_SEAL, f"{J_ARTIFACT}/donors/group-4.json")
    tape, ref = sealed(J_SCIENCE, f"{J_ARTIFACT}/streams/group-4/R.json")
    base = tuple(map(tuple, donor["base"]))
    archive = tape_trace(base, tape, "uniform")
    require(archive["raw_draws"] == 160 and archive["accepted"] == 68, "The fixed J reference stage changed")
    weighted = closed_weighting(base, tape)
    return remember("physical_calibration.json.gz", {"archived_lower": donor_ref, "archived_upper": ref, "uniform_trace": archive,
                    "mixture_fixture": weighted, "new_Q_draws": 0}, {"elapsed_s": perf_counter() - before})


def phase_calibration():
    began = perf_counter()
    donor, ref = sealed(J_DONOR_SEAL, f"{J_ARTIFACT}/donors/group-4.json")
    base = tuple(map(tuple, donor["base"]))
    seed = donor["authority"]["seeds"]["upper_seed"]
    donor["authority"]["seeds"]["upper_seeds"] = {"uniform": seed}
    authority = donor["authority"] | {"arm": "uniform", "upper_code": J_CODE, "upper_seed": seed}
    previous, results = None, {}
    for phase in CAPS:
        tape, binding = sealed(J_SCIENCE, f"{J_ARTIFACT}/streams/group-4/{phase}.json")
        tape.update(arm="uniform", authority=authority, donor_sha256=digest(donor),
                    parent_sha256=None if previous is None else digest(previous))
        actual = check_phase(base, donor, tape, "uniform", phase, J_CODE, previous)
        results[phase] = {"archive": binding, **{k: v for k, v in actual.items() if k != "cumulative_trace"}}
        if previous is not None:
            broken = tape | {"parent_sha256": "0" * 64}
            try:
                check_phase(base, donor, broken, "uniform", phase, J_CODE, previous)
            except ValueError:
                results[phase]["invalid_parent_hash_rejected"] = True
            else:
                raise ValueError("The archived prior-phase mutation passed")
        previous = tape
    return remember("physical_phase_calibration.json.gz", {"donor": ref, "archive_J_group": 4, "new_Q_draws": 0,
                    "replicated_phases": results}, {"elapsed_s": perf_counter() - began})


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--archived", action="store_true")
    mode.add_argument("--archived-phases", action="store_true")
    args = p.parse_args()
    result = calibration() if args.archived else phase_calibration()
    print(json.dumps(result, separators=(",", ":")), flush=True)
