"""Independently audit the source repair and sealed old suffix without drawing growth."""

import argparse
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from pathlib import Path
import re
import subprocess
from time import perf_counter

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STUDY = HERE.parent.name
FAMILY = f"artifacts/{STUDY}/{STUDY}-E001_fresh_growth"
PLAN = f"research/{STUDY}/payment_sensitivity_plan.md"
PLAN_SEAL = "ad8c2cde48c90b507a523b94063f1ecbbe560887"
SOURCE_SEAL = "2bfb6fb1a614626637b3d75e3b395944482047d1"
RESULT_SEAL = "205ebdbc6c475c4e595f9eeefed7f463042c886f"
PRIOR_AUDIT = ROOT / "research/UNSELECTED-TWO-BIRTHS-20261205-001/independent/replay.py"
PRIOR_AUDIT_SEAL = "8bf8c0ff4057b446ad5202f7de34daa51df75770"
spec = spec_from_file_location("_prior_immaterial_exact_gate", PRIOR_AUDIT)
exact = module_from_spec(spec)
spec.loader.exec_module(exact)
ARMS = ("actual", "omit_M", "omit_starting")
FLIP = str.maketrans("01", "10")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def encode(data):
    return json.dumps(data, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def stamp(data):
    return sha256(encode(data)).hexdigest()


def git_bytes(revision, path):
    need(re.fullmatch(r"[0-9a-f]{40}", revision), "Use a full immutable revision")
    return subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)


def git_record(revision, path):
    data = git_bytes(revision, path)
    info = {"path": path, "sha256": sha256(data).hexdigest()}
    return json.loads(gzip.decompress(data) if path.endswith(".gz") else data), info


def knot(values):
    return tuple(sorted(values))


def laws(values):
    return tuple(map(tuple, values))


def held(roster):
    return {pair for rule in roster for pair in combinations(rule, 2)}


def payment(roster, law, width, preferred):
    funders = {}
    if law not in roster and max(law) <= width:
        for pair in combinations(law, 2):
            known_donors = [k for k in roster if set(pair) <= set(k)]
            if max(pair) < width and known_donors:
                funders[pair] = known_donors
    aliases = list(funders)
    chosen = preferred if preferred in funders else next(iter(aliases), None)
    return {"chosen": chosen, "all": aliases,
            "donors": [{"pair": pair, "laws": funders[pair]} for pair in funders]}


def gate_result(roster, law=None):
    check = exact.whole_gate(roster) if law is None else exact.new_gate(roster, law)
    return {**check, "passes": "missing_word" not in check}


def source_inputs():
    """Exclusively consult the enrolled source, prior to opening any suffix."""
    prior, saved_ref = git_record(SOURCE_SEAL, f"{FAMILY}/source-control/group-6.json.gz")
    accepted, accepted_ref = git_record(SOURCE_SEAL, f"{FAMILY}/enrollment/group-6.json")
    source = prior["source"]
    selection = prior["funded"]["selection"]
    base = laws(source["base"])
    form, = laws(source["births"])
    erased_index = source["starting_index"]
    removed = base[erased_index]
    lower_cut = base[:erased_index] + base[erased_index + 1 :]
    q = tuple(source["quartet"])
    missing = tuple(source["old_excluded"])
    physical = {"actual": base + (form,), "omit_M": base, "omit_starting": lower_cut + (form,)}
    width = max(max(law) for law in base) + 1
    original_private = tuple(selection["private_names"])
    sponsors = laws(selection["sponsors"])
    companion = selection["c"]
    hidden = selection["h"]
    shared = selection["t"]
    r, p, private_q = original_private
    substitute = tuple(selection["substitute"])
    need(len(base) == 32 and prior["funded"]["passes"] and accepted["terminal_birth"] == 1
         and accepted["births"] == source["births"] and accepted["stage_sha256"] == prior["stage_sha256"] == stamp(base + (form,))
         and prior["enrollment"] == accepted_ref and width == 27 and original_private == (width, width + 1, width + 2)
         and sponsors == (knot((shared, companion, r)), knot((companion, r, p)), knot((r, p, private_q)), knot((p, private_q, hidden)))
         and substitute == knot((shared, hidden, private_q)) and tuple(source["starting_knot"]) == removed,
         "The paid baseline changes the sealed source, template, or name clock")
    paid = {}
    parents = {"actual": lower_cut + (removed,), "omit_M": lower_cut + (removed,), "omit_starting": lower_cut}
    branches = {"actual": form, "omit_M": substitute, "omit_starting": form}
    drawn = tuple(accepted["accepted_events"][-1]["held_pair"])
    for name in ARMS:
        stage = parents[name]
        for i, (law, pair) in enumerate(zip(sponsors, (knot((shared, companion)), (companion, r), (r, p), (p, private_q)), strict=True)):
            need(payment(stage, law, width + min(i, 3), pair)["chosen"] == pair,
                 "The historical sponsor cannot be independently paid")
            stage += (law,)
        law = branches[name]
        pair = (hidden, private_q) if name == "omit_M" else drawn
        need(payment(stage, law, width + 3, pair)["chosen"] == pair, "The historical final source payer differs")
        paid[name] = stage + (law,)
    missing_pairs = sorted((held(physical["actual"]) - held(physical["omit_starting"])) & set(combinations(removed, 2)))
    need(len(missing_pairs) == 1 and all(v < width for v in missing_pairs[0]), "The enrolled source does not lose exactly one original pair")
    return {"source_reference": saved_ref, "enrollment_reference": accepted_ref, "base": base, "form": form,
            "removed": removed, "q": q, "missing": missing, "width": width, "private": original_private,
            "prior_companion": companion, "hidden": hidden, "physical": physical, "paid": paid, "lost": missing_pairs[0]}


def word_table(roster, axes, extra=()):
    with exact.Projection(roster, extra) as model:
        return {word: hex(state) for word, state in model.table(axes).items()}


def source_audit(item):
    z = item["private"][-1] + 1
    protected = set(item["q"]) | set(item["form"]) | set(item["removed"])
    trials = []
    choice = None
    baseline = {name: gate_result(item["paid"][name]) for name in ARMS}
    need(all(v["passes"] for v in baseline.values()), "The source baseline is already unlawful")
    for x in item["lost"]:
        y, = set(item["lost"]) - {x}
        for c in sorted(set(range(item["width"])) - protected):
            first_pair = knot((x, c))
            if any(first_pair not in held(item["paid"][arm]) for arm in ARMS):
                continue
            first = knot((x, c, z))
            second_pair = (x, z)
            second = knot((x, y, z))
            details = {}
            for name in ARMS:
                roster = item["paid"][name]
                a = payment(roster, first, z, first_pair)
                first_gate = gate_result(roster, first) if a["chosen"] == first_pair else None
                b = second_gate = None
                if first_gate and first_gate["passes"]:
                    b = payment(roster + (first,), second, z + 1, second_pair)
                    if b["chosen"] == second_pair:
                        second_gate = gate_result(roster + (first,), second)
                details[name] = {"first_payment": a, "first_gate": first_gate, "second_payment": b, "second_gate": second_gate,
                                 "passes": bool(second_gate and second_gate["passes"])}
            trial = {"x": x, "y": y, "c": c, "z": z, "offers": (first, second), "arms": details,
                     "passes": all(row["passes"] for row in details.values())}
            trials.append(trial)
            if trial["passes"]:
                choice = trial
                break
        if choice is not None:
            break
    out = {"source": item["source_reference"], "enrollment": item["enrollment_reference"], "lost_pair": item["lost"],
           "source_baseline_gates": baseline, "trials": trials, "selected": choice}
    if choice is None:
        return out
    first, second = choice["offers"]
    x, y, c = (choice[k] for k in ("x", "y", "c"))
    assignment_rows = []
    for u, v, w in product((0, 1), repeat=3):
        extended = (u << x) | (v << y) | (w << c) | ((1 - u) << z)
        need(all(exact.mixed(extended, k) for k in (first, second)), "Local extension fails for an old assignment")
        assignment_rows.append({"old_x_y_c": (u, v, w), "z": 1 - u})
    lifts = {}
    for label in ARMS:
        roster = item["paid"][label]
        source_table = word_table(roster, item["q"])
        measured = word_table(roster + (first, second), item["q"])
        expected = word_table(item["physical"][label], item["q"])
        need(tuple(source_table) == tuple(measured) == tuple(expected), "The padding changes the source's signed table")
        lifts[label] = {}
        for sign, model_hex in source_table.items():
            model = int(model_hex, 16)
            extension = model | ((1 - ((model >> x) & 1)) << z)
            need(extension & ((1 << z) - 1) == model and all(exact.mixed(extension, k) for k in roster + (first, second)),
                 "A complete earlier source state is lost by a new sponsor")
            lifts[label][sign] = {"previous": model_hex, "padded": hex(extension)}
    out.update(local_extension_rows=assignment_rows, complete_source_lifts=lifts)
    return out


def rename(variables, width):
    return tuple(v if v < width else v + 4 for v in variables)


def restored_model(model, width, item, choice):
    low = (1 << width) - 1
    preserved = (model & low) | (model >> width << (width + 4))
    c = (model >> item["prior_companion"]) & 1
    h = (model >> item["hidden"]) & 1
    x = (model >> choice["x"]) & 1
    return preserved | ((1 - c) << width) | (h << (width + 1)) | ((1 - h) << (width + 2)) | ((1 - x) << (width + 3))


def exact_input_counts(before, after, width, axes, missing, replaced):
    results = {}
    original_names = tuple(range(width))
    original_mask = (1 << width) - 1
    with exact.Projection(after) as next_stage:
        for word in missing:
            sibling = word[:replaced] + word[replaced].translate(FLIP) + word[replaced + 1 :]
            fixed_target = exact.literals(axes, word)
            old_input, survives = set(), set()
            with Minisat22(bootstrap_with=exact.formula(before)) as solver:
                while solver.solve(assumptions=fixed_target):
                    state = exact.state(solver)
                    original = state & original_mask
                    need(original not in old_input and exact.read(state, axes) == word
                         and all(exact.mixed(state, k) for k in before), "The projected input census repeats or misreads a state")
                    old_input.add(original)
                    literals = exact.literals(original_names, exact.read(original, original_names))
                    if next_stage.witness(axes, sibling, literals) is not None:
                        survives.add(original)
                    solver.add_clause([-lit for lit in literals])
            results[word] = {"sibling": sibling, "support": len(old_input), "survives": len(survives),
                             "input_sha256": stamp(sorted(old_input)), "survivor_sha256": stamp(sorted(survives))}
    return results


def endpoint(item, choice, physical, paid, primary, final_step, width):
    axes = tuple(primary["axes"])
    mapped = rename(axes, item["width"])
    q = item["q"]
    both = tuple(primary["lost_by_bin"])
    need(tuple(primary["knot"]) == final_step["knot"] and tuple(primary["old_quartet"]) == q
         and both == (primary["word"], primary["complement"]) and primary["birth"] == final_step["birth"],
         "The archived nominee differs")
    reimpose = [[-li for li in exact.literals(q, word)] for word in item["missing"]]
    panels = {}
    for phase in ("before", "after"):
        table_counts = {}
        for name in ARMS:
            raw = physical[name][:-1] if phase == "before" else physical[name]
            padded = paid[name][:-1] if phase == "before" else paid[name]
            states = word_table(raw, axes)
            private_states = word_table(padded, mapped)
            raw_reimposed = word_table(raw, axes, reimpose)
            paid_reimposed = word_table(padded, mapped, reimpose)
            need(tuple(states) == tuple(private_states) and tuple(raw_reimposed) == tuple(paid_reimposed),
                 "Full target or reimposition tables differ between real and padded histories")
            lifts = {}
            for word, example in states.items():
                state = int(example, 16)
                lift = restored_model(state, item["width"], item, choice)
                need(exact.read(lift, mapped) == word and all(exact.mixed(lift, k) for k in padded),
                     "A complete real target state does not lift to its paid roster")
                lifts[word] = hex(lift)
            table_counts[name] = {"raw": states, "paid": private_states, "with_Q": raw_reimposed,
                                  "paid_with_Q": paid_reimposed, "lifts": lifts}
        panels[phase] = table_counts
    need(tuple(panels["before"]["actual"]["raw"]) == exact.ALL4
         and tuple(word for word in exact.ALL4 if word not in panels["after"]["actual"]["raw"]) == both
         and exact.check_knot(panels["after"]["actual"]["raw"]), "The paid endpoint fails the signed 16-to-14 transition")
    exact.canonical_cli(tuple(panels["after"]["actual"]["raw"]), primary["replaced_slot"])
    restored = {}
    mapped_names = rename(range(width), item["width"])
    issued = {(row["cut"], row["reading_word"]): row for row in primary["actual_witnesses"]}
    need(set(issued) == set(product(ARMS[1:], both)), "The posted four restorations are missing or duplicate")
    with exact.Projection(paid["actual"]) as closed:
        for (arm, word), row in issued.items():
            real_state = int(row["actual_state_hex"], 16)
            omitted = item["form"] if arm == "omit_M" else item["removed"]
            need(0 <= real_state < (1 << width) and all(exact.mixed(real_state, k) for k in physical[arm])
                 and exact.read(real_state, axes) == word and not exact.mixed(real_state, omitted)
                 and exact.read(real_state, q) in item["missing"] and word not in panels["after"][arm]["with_Q"],
                 "A saved real state does not satisfy the same cut or bypasses the source relation")
            lift = restored_model(real_state, item["width"], item, choice)
            need(exact.read(lift, mapped_names) == exact.read(real_state, range(width))
                 and all(exact.mixed(lift, k) for k in paid[arm]), "A source lift changes some fixed physical value")
            with exact.Projection(paid[arm]) as open_cut:
                signed = exact.read(real_state, range(width))
                need(open_cut.witness(mapped_names, signed) is not None and closed.witness(mapped_names, signed) is None,
                     "The literal fixed real state does not switch off/on in the paid history")
            restored[f"{arm}:{word}"] = {"fixed_real": hex(real_state), "constructive_paid": hex(lift),
                                          "appears_in_paid_cut_only": True, "old_q_word": exact.read(real_state, q)}
    counts = exact_input_counts(physical["actual"][:-1], physical["actual"], item["width"], axes, both, primary["replaced_slot"])
    paid_counts = exact_input_counts(paid["actual"][:-1], paid["actual"], item["width"], mapped, both, primary["replaced_slot"])
    need(counts == paid_counts, "The padded intact history has different complete starting-input support sets")
    for row in primary["original_supports"]:
        observed = counts[row["word"]]
        need((observed["support"], observed["survives"], observed["sibling"])
             == (row["before_lost"], row["after_sibling_on_same_original"], row["sibling_word"]),
             "The paid replay changed the exact original-input counts")
    return {"passes": True, "panels": panels, "restored": restored, "signed_original_counts": counts,
            "signed_paid_counts": paid_counts, "target_axes": axes, "mapped_axes": mapped,
            "common_public_pairs": final_step["common_public_pairs"]}


def check_future(item, choice):
    actual_record, ref = git_record(RESULT_SEAL, f"{FAMILY}/later/group-6.json")
    later = laws(actual_record["births"])
    events = actual_record["accepted_events"]
    need(actual_record["starting_accepted_position"] == 1 and later[0] == item["form"] and len(later) >= 62
         and len(events) == len(later) and stamp(item["base"] + later) == actual_record["stage_sha256"],
         "The original saved suffix was changed or truncated")
    physical = dict(item["physical"])
    paid = {tag: roster + choice["offers"] for tag, roster in item["paid"].items()}
    previous_design = dict(item["paid"])
    first_original_unpaid = None
    width = item["width"]
    rows = []
    for age, (law, event) in enumerate(zip(later[1:62], events[1:62], strict=True), 2):
        payer = tuple(event["held_pair"])
        need(tuple(event["knot"]) == law and event["birth"] == age and law == knot((*payer, event["third"]))
             and event["stage_sha256"] == stamp(physical["actual"] + (law,)),
             "A stored accepted birth or payer does not match its original physical history")
        actual = payment(physical["actual"], law, width, payer)
        need(actual["chosen"] == payer, "The original draw has lost its recorded donor")
        shifted, shifted_payer = rename(law, item["width"]), rename(payer, item["width"])
        payments = {name: payment(paid[name], shifted, width + 4, shifted_payer) for name in ARMS}
        common = [pair for pair in actual["all"] if all(rename(pair, item["width"]) in v["all"] for v in payments.values())]
        real_gate = gate_result(physical["actual"], law)
        need(real_gate["passes"], "The archived physical birth fails the independent whole gate")
        gates = {name: gate_result(paid[name], shifted) if pay["chosen"] is not None else None for name, pay in payments.items()}
        rows.append({"birth": age, "knot": law, "drawn_pair": payer, "shifted_knot": shifted, "shifted_payer": shifted_payer,
                     "physical_funding": actual, "physical_gate": real_gate, "arms_funding": payments, "arms_gates": gates,
                     "common_public_pairs": common})
        if first_original_unpaid is None:
            old_shift = tuple(v if v < item["width"] else v + 3 for v in law)
            old_pair = tuple(v if v < item["width"] else v + 3 for v in payer)
            old_payments = {name: payment(roster, old_shift, width + 3, old_pair) for name, roster in previous_design.items()}
            if any(v["chosen"] is None for v in old_payments.values()):
                first_original_unpaid = {"birth": age, "knot": law, "old_funding": old_payments, "repaired_funding": payments}
            else:
                previous_design = {name: roster + (old_shift,) for name, roster in previous_design.items()}
        failed = [name for name in ARMS if not gates[name] or not gates[name]["passes"]]
        if failed or (age == 62 and not common):
            return {"source": ref, "chronology": rows, "stop_birth": age, "failed_arms": failed,
                    "first_original_unpaid": first_original_unpaid,
                    "status": "early_paid_failure" if failed else "no_common_endpoint_payer"}
        for name in ARMS:
            physical[name] += (law,)
            paid[name] += (shifted,)
        width += max(law) == width
    readings, read_ref = git_record(RESULT_SEAL, f"{FAMILY}/later-readings/group-6.json.gz")
    [row] = [p for p in readings["readings"] if p["birth"] == 62]
    [wanted] = [case for case in row["exact_matches"] if case["axes"] == [0, 8, 9, 35]]
    return {"source": ref, "readings": read_ref, "chronology": rows, "stop_birth": 62, "status": "matched_endpoint",
            "first_original_unpaid": first_original_unpaid,
            "endpoint": endpoint(item, choice, physical, paid, wanted, rows[-1], width)}


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--source-seal", required=True, help="Revision containing the selected repair receipt")
    args.add_argument("--source-receipt", required=True, help="Repository-relative sealed source receipt path")
    options = args.parse_args()
    started = perf_counter()
    need(git_bytes(PLAN_SEAL, PLAN) == git_bytes(options.source_seal, PLAN), "The source seal changes the sensitivity plan")
    need(PRIOR_AUDIT.read_bytes() == git_bytes(PRIOR_AUDIT_SEAL, str(PRIOR_AUDIT.relative_to(ROOT))),
         "The inherited independent gate changed")
    archived, authority = git_record(options.source_seal, options.source_receipt)
    item = source_inputs()
    measured = source_audit(item)
    selected = measured["selected"]
    actual = archived["selection"]
    if selected is not None:
        comparisons = [(row["x"], row["c"], row["passes"]) for row in measured["trials"]]
        archived_ranks = [(row["x"], row["c"], row["passes"]) for row in archived["attempts"]]
        need(actual is not None and all(selected[k] == actual[k] for k in ("x", "y", "c", "z"))
             and selected["offers"] == laws(actual["laws"]), "The chosen repair did not come first in source order")
        need(archived_ranks == comparisons and archived["missing_real_pairs"] == [list(item["lost"])]
             and archived["old_source_arm_sha256"] == {name: stamp(roster) for name, roster in item["paid"].items()}
             and archived["paid_source_sha256"] == {name: stamp(roster + selected["offers"]) for name, roster in item["paid"].items()}
             and {name: laws(archived["paid_source"][name]) for name in ARMS}
             == {name: roster + selected["offers"] for name, roster in item["paid"].items()},
             "The sealed repair receipt differs in source roster, chosen source additions or ranked coverage")
        measured["suffix"] = check_future(item, selected)
    else:
        need(actual is None, "The fixed source receipt claims a lawful repair where all were refused")
    measured.update(plan_seal=PLAN_SEAL, sensitivity_source_seal=options.source_seal, sensitivity_source_receipt=authority,
                    seconds=perf_counter() - started)
    with (HERE / "receipt.json.gz").open("xb") as stream:
        stream.write(gzip.compress(encode(measured) + b"\n", mtime=0))
    print(json.dumps({"selected": {k: selected[k] for k in ("x", "y", "c", "z")} if selected else None,
                      "source_trials": len(measured["trials"]), "suffix_status": measured.get("suffix", {}).get("status"),
                      "suffix_stop": measured.get("suffix", {}).get("stop_birth"), "seconds": measured["seconds"]}, indent=2))


if __name__ == "__main__":
    main()
