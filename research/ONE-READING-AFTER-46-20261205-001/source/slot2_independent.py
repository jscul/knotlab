"""Independent literal clauses and exact-payer checks for the registered slot-2 reading."""

import argparse
from collections import Counter
from contextlib import ExitStack
import gzip
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from subprocess import check_output

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
FAMILY = f"{TICKET}-E001_free"
CODE_SEAL = "d8ac5a57518ac2f3b20dcfe506f83d98b340fe6c"
MARK, G = 46, 29
ORIGINALS = tuple(range(27))
ORIGINAL_MASK = (1 << len(ORIGINALS)) - 1
R, Q = (3, 4, 29, 25), (3, 4, 18, 25)
SOURCE_SIGNS = ("0110", "1001")
WORDS = tuple(f"{i:04b}" for i in range(16))
PAIRS = ("00", "01", "10", "11")
FLIP = str.maketrans("01", "10")
TALLY = ("source_live_births", "paid_births", "paid_and_source_live_births", "panels", "changed", "exact", "all_siblings",
         "local_only_R", "D_only_Q", "J_only_Q", "older_only_Q", "both_mediation_families", "both_signed_shared_inputs",
         "both_signed_forced_two_flips", "both_signed_unconditioned_opposite_singletons", "paid", "full_secondary")


def load_primary():
    path = Path("experiments", TICKET, FAMILY, "reading.py")
    require((ROOT / path).read_bytes() == check_output(["git", "show", f"{CODE_SEAL}:{path.as_posix()}"], cwd=ROOT),
            "The source preparation differs from the primary code seal")
    spec = spec_from_file_location("slot2_sealed_payment_prefix", ROOT / path)
    item = module_from_spec(spec)
    spec.loader.exec_module(item)
    return item


def require(result, message):
    if not result:
        raise ValueError(message)


prior = load_primary()
read, source, transfer = prior.read, prior.source, prior.transfer


def units(axes, word):
    return [v + 1 if bit == "1" else -v - 1 for v, bit in zip(axes, word, strict=True)]


def word_of(state, axes):
    return "".join(str((state >> v) & 1) for v in axes)


def literal_solver(stack, stage, width, blocked=()):
    clauses = [[sign * (v + 1) for v in law] for law in stage for sign in (1, -1)]
    return stack.enter_context(Minisat22(bootstrap_with=[*clauses, [width, -width], *blocked]))


def witness(solver, pins):
    if not solver.solve(assumptions=pins):
        return None
    return sum(1 << (lit - 1) for lit in solver.get_model() if lit > 0)


def allowed_mask(solver, axes):
    return sum(1 << index for index, word in enumerate(WORDS) if solver.solve(assumptions=units(axes, word)))


def original_models(stage, width, axes, sign):
    output = {}
    with ExitStack() as stack:
        solver = literal_solver(stack, stage, width)
        selected = units(axes, sign)
        while (model := witness(solver, selected)) is not None:
            original = model & ORIGINAL_MASK
            require(original not in output, "An input already blocked appears again")
            output[original] = model
            solver.add_clause([-v for v in units(ORIGINALS, word_of(original, ORIGINALS))])
    return output


def mode_models(stack, stage, width):
    return {label: literal_solver(stack, stage, width, block) for label, block in (
        ("open", ()), ("R_only", [[-v for v in units(R, word)] for word in SOURCE_SIGNS]),
        ("Q_only", [[-v for v in units(Q, word)] for word in SOURCE_SIGNS]))}


def cohort_siblings(before, after_model, width, target, word):
    original = original_models(before, width, target, word)
    sibling = word[:2] + word[2].translate(FLIP) + word[3:]
    kept, gone = {}, []
    for given in sorted(original):
        fixed = units(ORIGINALS, word_of(given, ORIGINALS))
        seen = witness(after_model, fixed + units(target, sibling))
        if seen is None:
            require(witness(after_model, fixed) is None, "The target stays absent with both holder values on one fixed original")
            gone.append(hex(given))
        else:
            kept[hex(given)] = (hex(original[given]), hex(seen))
    return original, {"supports": len(original), "siblings": kept, "erased": gone, "all_survive": bool(original) and not gone}


def exact_pair_set(solver, given, h):
    fixed = units(ORIGINALS, word_of(given, ORIGINALS))
    output = {}
    for bits in PAIRS:
        state = witness(solver, fixed + units((G, h), bits))
        if state is not None:
            require(state & ORIGINAL_MASK == given, "The pair witness has a different complete original input")
            output[bits] = state
    return output


def original_pair_switches(originals, bare, intact, h, sign):
    converged, all_inputs = {}, []
    unconstrained_flips = 0
    for given, restored in sorted(originals.items()):
        cut_options, true_options = exact_pair_set(bare, given, h), exact_pair_set(intact, given, h)
        require(true_options.keys() <= cut_options.keys(), "Literal deletion loses an intact pair at a fixed input")
        on_restoration = {pair: state for pair, state in cut_options.items() if pair[1] == sign[2]}
        require(on_restoration, "The fixed original loses its signed target in the literal omission")
        row = {"original": hex(given), "restored": hex(restored), "omitted_K_on_restored_word_g_h": list(on_restoration),
               "omitted_K_on_original_alone_g_h": list(cut_options), "intact_g_h": list(true_options)}
        if len(on_restoration) == len(true_options) == 1:
            cut_word, true_word = next(iter(on_restoration)), next(iter(true_options))
            if cut_word.translate(FLIP) == true_word:
                row["forced_switch"] = [hex(on_restoration[cut_word]), hex(true_options[true_word])]
                converged[given] = (on_restoration[cut_word], true_options[true_word])
                unconstrained_flips += len(cut_options) == 1
        all_inputs.append(row)
    return converged, {"restoring_inputs": len(originals), "also_intact": sum(bool(row["intact_g_h"]) for row in all_inputs),
                       "both_bits_forced": len(converged), "both_bits_forced_without_target_pin_on_either_arm": unconstrained_flips,
                       "rows": all_inputs}


def replay_payments(arms, checked, age, law, pair, certificates):
    for name, arm in arms.items():
        row = checked[name]
        if arm.first_failure is not None:
            require(not row["passes"] and row["first_failure"]["birth"] == arm.first_failure["birth"],
                    "A frozen paid comparison restarted")
            continue
        mapped_pair = arm.names(pair)
        donors = [i for i, clause in enumerate(arm.stage) if set(mapped_pair) < set(clause)]
        require(row["birth"] == age and tuple(row["mapped_knot"]) == arm.names(law)
                and tuple(row["mapped_drawn"]) == tuple(row["required_payer"]) == mapped_pair
                and row["before_sha256"] == read.stamp(arm.stage) and row["drawn_held"] == bool(donors)
                and row["drawn_used"] == row["passes"], "A primary receipt uses a different exact-payer prefix")
        if donors:
            new = arm.stage + (arm.names(law),)
            gate = row["gate"]
            key = read.stamp(tuple(sorted(new)))
            require(gate["ordered_stage_sha256"] == read.stamp(new) and gate["gate_key"] == key
                    and gate["passes"] == certificates[key]["passes"] == row["passes"],
                    "A sealed gate certificate belongs to a different paid write")
        else:
            require(not row["passes"] and row["reason"] == "actual_payer_unavailable", "A paid write has no held actual payer")
        if row["passes"]:
            arm.stage += (arm.names(law),)
        else:
            arm.first_failure = row


def paid_exact(begin, after, arms, raw, target, words, raw_sets, signed, width):
    equal = {}
    for name, candidates in (("fresh_true", ("intact_before", "physical")), ("fresh_null", ("bare_K",)),
                             ("bare_K", ("bare_K",)), ("omit_D", ("omit_D",)), ("omit_J", ("omit_J",)),
                             ("requested_intact", ("physical",))):
        arm = arms[name]
        if arm.first_failure is not None:
            equal[name] = {"reached": False, "first_failure": arm.first_failure["birth"]}
            continue
        literal = "physical" if name in ("fresh_true", "requested_intact") else "bare_K" if name == "fresh_null" else name
        transfer.layout_proof(arm, after, raw[literal])
        width_paid = width + len(arm.private_bits)
        row = {"reached": True, "identical_input_sets": {}}
        for scope in candidates:
            paid_stage = begin[name] if scope == "intact_before" else arm.stage
            figures = {}
            for word in words:
                actual = original_models(paid_stage, width_paid, arm.names(target), word)
                require(actual.keys() == raw_sets[scope][word].keys(), "The paid comparator changes a complete original-input cohort")
                figures[word] = len(actual)
            row["identical_input_sets"][scope] = figures
        with ExitStack() as stack:
            for mode, source_axes in (("open", ()), ("R_only", R), ("Q_only", Q)):
                blocked = [[-v for v in units(arm.names(source_axes), sign)] for sign in SOURCE_SIGNS] if source_axes else []
                solver = literal_solver(stack, arm.stage, width_paid, blocked)
                require(all(solver.solve(assumptions=units(arm.names(target), word)) == signed[word]["literal_modes"][literal][mode]
                            for word in words), "A paid reimposition changes the literal signed verdict")
        row["matches_literal_reimpositions"] = True
        equal[name] = row
    book = source.old_gates.GateBook()
    for word in words:
        for item in signed[word]["switch"]["rows"]:
            if "forced_switch" not in item:
                continue
            for name, physical in zip(("fresh_null", "fresh_true"), item["forced_switch"], strict=True):
                arm = arms[name]
                if arm.first_failure is not None:
                    continue
                real = int(physical, 16)
                paid = arm.lift(real)
                require(word_of(real, range(width)) == word_of(paid, arm.names(range(width))) and transfer.deep.law_holds(paid, arm.stage),
                        "An exact two-bit switch lacks its fixed-real private lift")
                item[f"{name}_state"] = hex(paid)
    for name in ("fresh_true", "fresh_null"):
        arm = arms[name]
        if arm.first_failure is None:
            gate = book.check(arm.stage)
            require(gate["passes"], "A candidate's true or neutral whole-stage gate failed independent validation")
            equal[name]["checked_endpoint_gate"] = gate
    return equal


def case(origin, pre, post, paid_before, arms, axes, signs):
    n = source.width(post)
    slices = {name: source.paired.erased(post, origin["cuts"][name]) for name in ("physical", "bare_K", "omit_M", "omit_M_K", "omit_D", "omit_J")}
    raw_sets = {name: {} for name in ("physical", "intact_before", "bare_K", "omit_D", "omit_J")}
    signed = {}
    with ExitStack() as stack:
        modes = {name: mode_models(stack, stage, n) for name, stage in slices.items()}
        physical, bare_k = modes["physical"]["open"], modes["bare_K"]["open"]
        for word in signs:
            originals, siblings = cohort_siblings(pre, physical, n, axes, word)
            raw_sets["intact_before"][word] = originals
            for name in ("physical", "bare_K", "omit_D", "omit_J"):
                raw_sets[name][word] = original_models(slices[name], n, axes, word)
            by_cut = {name: {mode: solver.solve(assumptions=units(axes, word)) for mode, solver in row.items()}
                      for name, row in modes.items()}
            require(not by_cut["physical"]["open"], "The supposedly lost physical word still has a witness")
            strict_r = by_cut["bare_K"]["open"] and not by_cut["bare_K"]["R_only"]
            d_q = by_cut["omit_D"]["open"] and not by_cut["omit_D"]["Q_only"]
            j_q = by_cut["omit_J"]["open"] and not by_cut["omit_J"]["Q_only"]
            switched, series = original_pair_switches(raw_sets["bare_K"][word], bare_k, physical, axes[2], word)
            tests = {"all_siblings": siblings["all_survive"], "local_only_R": strict_r, "D_only_Q": d_q, "J_only_Q": j_q,
                     "older_only_Q": d_q and j_q, "both_mediation_families": strict_r and d_q and j_q,
                     "both_signed_shared_inputs": series["also_intact"] > 0, "both_signed_forced_two_flips": bool(switched),
                     "both_signed_unconditioned_opposite_singletons": series["both_bits_forced_without_target_pin_on_either_arm"] > 0}
            signed[word] = {"gates": tests, "intact_originals": siblings, "switch": series, "literal_modes": by_cut,
                            "restoring_originals": {name: list(map(hex, sorted(raw_sets[name][word]))) for name in ("bare_K", "omit_D", "omit_J")}}
    gates = {k: all(signed[word]["gates"][k] for word in signs) for k in signed[signs[0]]["gates"]}
    gates["paid"] = all(arms[name].first_failure is None for name in origin["primary_paid"])
    gates["full_secondary"] = all(gates[x] for x in ("paid", "all_siblings", "both_mediation_families", "both_signed_forced_two_flips"))
    return {"gates": gates, "signed": signed, "paid_projection": paid_exact(paid_before, post, arms, slices, axes, signs, raw_sets, signed, n)}


def returning_source_signs(stage, origin):
    output = {}
    n = source.width(stage)
    with ExitStack() as stack:
        for label, axes in (("bare_K", R), ("omit_D", Q), ("omit_J", Q)):
            solver = literal_solver(stack, source.paired.erased(stage, origin["cuts"][label]), n)
            output[label] = [word for word in SOURCE_SIGNS if solver.solve(assumptions=units(axes, word))]
    return output


def stream(index, seal, origin):
    path = f"artifacts/{TICKET}/{FAMILY}/streams/stream-{index}"
    physical, tape = source.request.recorded(seal, f"{path}/physical.json")
    receipt, paid_ref = source.request.recorded(seal, f"{path}/readings.json.gz")
    recorded_stop, stop_ref = source.request.recorded(seal, f"{path}/stop.json")
    actual, arms = origin["stage"], prior._arms(origin["paid"])
    require(physical["seed"] == recorded_stop["seed"] == 202612052385000 + index and physical["group"] == index
            and read.stamp(actual) == receipt["fork_stage_sha256"] == physical["whole_source_stage"]
            and recorded_stop["code_seal"] == CODE_SEAL
            and receipt["initial_paid_stage_sha256"] == {name: read.stamp(arm.stage) for name, arm in arms.items()},
            "The fresh tape or paid start differs from the registered sequence")
    births, rows = physical["accepted_events"], [r for r in physical["raw"] if r[5] == "accepted"]
    watched, closures, exact, totals = {}, {}, [], Counter(dict.fromkeys(TALLY, 0))
    all_rows = zip(births, rows, physical["births"], receipt["retained_steps"], receipt["prefixes"], strict=True)
    for age, (event, row, raw_law, step, prefix) in enumerate(all_rows, MARK + 1):
        law = tuple(raw_law)
        before, actual = actual, actual + (law,)
        payer = source.validate_accepted(before, law, actual, event, age)
        require(row == [event["raw_draw"], age - MARK, list(payer), event["third"], list(law), "accepted", event["gate_reason"]]
                and step["birth"] == age and tuple(step["payer"]) == payer, "An actual paying pair differs across the sealed receipts")
        paid_before = {name: arm.stage for name, arm in arms.items()}
        replay_payments(arms, step["arms"], age, law, payer, receipt["whole_stage_certificates"])
        available = returning_source_signs(actual, origin)
        paid = all(arms[name].first_failure is None for name in origin["primary_paid"])
        require(available == prefix["source_signs_open"] and paid == prefix["all_primary_paid"],
                "The necessary signed source or payment condition differs from the primary tape")
        for key, words in available.items():
            if not words:
                closures.setdefault(key, age)
        totals.update(source_live_births=all(available.values()), paid_births=paid,
                      paid_and_source_live_births=(paid and all(available.values())))
        candidates = sorted(h for h in law if h in watched)
        if source.width(actual) > source.width(before):
            watched[source.width(before)] = age
        if not candidates:
            continue
        with ExitStack() as stack:
            pre, post = (literal_solver(stack, state, source.width(actual)) for state in (before, actual))
            for h in candidates:
                axes = (R[0], R[1], h, R[3])
                left, right = allowed_mask(pre, axes), allowed_mask(post, axes)
                require(right & ~left == 0, "A retained birth creates an earlier word")
                totals.update(panels=1, changed=(left != right))
                if left != 65535 or right.bit_count() != 14:
                    continue
                signs = tuple(word for i, word in enumerate(WORDS) if (left ^ right) & (1 << i))
                retain = tuple(word for i, word in enumerate(WORDS) if right & (1 << i))
                require(signs[0].translate(FLIP) == signs[1] and all(
                    len({w[:i] + w[i + 1:] for w in retain}) == 8 for i in range(4)), "An exact word loss fails the finite condition")
                measured = case(origin, before, actual, paid_before, arms, axes, signs)
                totals["exact"] += 1
                totals.update(measured["gates"])
                exact.append({"birth": age, "holder": h, "holder_birth": watched[h], "axes": axes, "words": signs,
                              "knot": law, "payer": payer, "before_mask": left, "after_mask": right, **measured})
    refuted = {name: arm.first_failure for name, arm in arms.items()}
    require(read.stamp(actual) == physical["stage_sha256"] == recorded_stop["stage_sha256"]
            and closures == receipt["source_word_first_closed"]
            and receipt["first_failures"] == refuted and receipt["end"] == recorded_stop["end"] == 93,
            "The independent paid replay or physical endpoint disagrees with the sealed stop")
    return {"stream": index, "new_births": len(births), "raw_offers": len(physical["raw"]), "refs": (tape, paid_ref, stop_ref),
            "tally": dict(totals), "exact_losses": exact, "first_signed_source_closures": closures, "first_paid_failures": refuted}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal", required=True, help="Authorized closed outcome commit")
    args = parser.parse_args()
    origin = prior._archive_origin()
    histories = [stream(index, args.seal, origin) for index in range(8)]
    aggregate = Counter(dict.fromkeys(TALLY, 0))
    for history in histories:
        aggregate.update(history["tally"])
    result = {"seal": args.seal, "fresh_draws": 0, "streams": histories, "tally": dict(aggregate)}
    (HERE / "slot2_independent.json.gz").write_bytes(gzip.compress((json.dumps(result, indent=2) + "\n").encode(), mtime=0))
    print(json.dumps(result["tally"], indent=2))


if __name__ == "__main__":
    main()
