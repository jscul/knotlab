"""Adjudicate the fixed, already enumerated fresh-use menu, then stop."""

import gzip
from hashlib import sha256
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter

from pysat.solvers import Cadical195

from paid import ROOT, Q, OLD_LOSS, Write, final_controls, inherited, replay_pair
from physical import clauses, pins, relation, require, word
from sectors import Inputs, summary


HERE = Path(__file__).resolve().parent
EPIC = "CHANGING-READINGS-20261206-001"
MENU_PATH = f"research/{EPIC}/fresh_use.json"
MENU_SHA = "e2f765d45757d73347a2558852223edd0959d663b7b3c3ab7704d2bee869fc21"
MENU_DESIGN = "81f6c656507ba5af1ac43a104759ab4bb3d6c959"
K_PATH = f"artifacts/{EPIC}K/{EPIC}K-E001_private_readings/reading.json.gz"
K_SHA = "c5596d1985d6e852e9b7bbc535035064047e1f250b0b36b4e9e3ca0c4a8b7e74"
J_PATH = "artifacts/GROWN-RECURSION-20261205-001J/GROWN-RECURSION-20261205-001J-E001_unselected/donors/group-0.json"
J_SEAL = "da460c2d9ee8286ef9a3f38826939674cb9eb4f8"
J_SHA = "95fa2e4840e10afc76158d7cd9f88467a3fe30242bfdb20663b45adb3fa0193b"


def dig(data):
    return sha256(data).hexdigest()


def inputs():
    fixed_design = f"research/{EPIC}/fresh_use.md"
    raw_design = check_output(["git", "show", f"{MENU_DESIGN}:{fixed_design}"], cwd=ROOT)
    require(raw_design == (ROOT / fixed_design).read_bytes(), "The registered fixed-menu scope changed")
    old_j = check_output(["git", "show", f"{J_SEAL}:{J_PATH}"], cwd=ROOT)
    old_k, menu = ((ROOT / p).read_bytes() for p in (K_PATH, MENU_PATH))
    require((dig(old_j), dig(old_k), dig(menu)) == (J_SHA, K_SHA, MENU_SHA), "One of the named inputs changed bytes")
    known = json.loads(gzip.decompress(old_k))["first"]
    original, recorded = tuple(map(tuple, json.loads(old_j)["base"])), tuple(map(tuple, known["base"]))
    candidates = json.loads(menu)
    require(original == recorded and tuple(candidates["source"]) == Q and tuple(candidates["original_missing"]) == OLD_LOSS
            and len(candidates["potential"]) == 25 and known["read"]["passes"] and known["rank"] == 7,
            "The K witness or nominative menu is different from its source")
    raw_events = known["events"]
    require(all(not e["drawn"] and e["raw_draw"] is None for e in raw_events), "An enumerated K event is labelled as a draw")
    steps = tuple(Write(tuple(e["held_pair"]), e["third"], i < 5, f"birth_{i}") for i, e in enumerate(raw_events, 1))
    require(all(step.knot == tuple(e["knot"]) for step, e in zip(steps, raw_events, strict=True)) and len(steps) == 5,
            "The native upper spelling attached to this source changes")
    cuts = tuple(known["read"]["selected_lower_indices"])
    require(tuple(original[i] for i in cuts) == ((0, 11, 21), (1, 11, 21)), "The designated lower cause changed")
    return original, steps, cuts, candidates, {"design": {"seal": MENU_DESIGN, "path": fixed_design, "sha256": dig(raw_design)},
                                                "reference_lower": {"seal": J_SEAL, "path": J_PATH, "sha256": J_SHA},
                                                "five_birth_source": {"path": K_PATH, "sha256": K_SHA},
                                                "fixed_menu": {"path": MENU_PATH, "sha256": MENU_SHA}}


def exact_reimposition(payments, signed):
    result = {}
    for paid in payments:
        role = paid["arm"]
        if role not in ("source", "lower_5", "lower_1"):
            continue
        result[role] = {}
        stage = paid["real_end"]
        blocked = [[-literal for literal in pins(Q, v)] for v in OLD_LOSS]
        for lost, record in signed["signs"].items():
            units = pins(signed["axes"], lost)
            with Cadical195(bootstrap_with=clauses(stage)) as solver:
                require(solver.solve(assumptions=units), "A named signed return has no real completion")
                for law in blocked:
                    solver.add_clause(law)
                require(not solver.solve(assumptions=units), "The older reading has been bypassed with the actual new close kept")
            result[role][lost] = {"old_sign": record["aligned_Q_word"], "return_exists": True, "return_with_Q_reimposed": False}
    return result


def lift(bits, mapping, rules):
    result = sum(1 << mapped for real, mapped in enumerate(mapping) if bits >> real & 1)
    for private, source, how in rules:
        require(how == "opposite", "Unknown private projection lift")
        result |= (1 - ((result >> source) & 1)) << private
    return result


def satisfying(bits, stage):
    return all(0 < sum((bits >> name) & 1 for name in knot) < 3 for knot in stage)


def exact_paid_examples(payments, final, report, cut_indices):
    roles = {c["arm"]: c for c in final["roles"]}
    examples = {}
    for payment in payments:
        label = payment["arm"]
        control = roles[label]
        if label == "source" or label.startswith("source_fresh_on_"):
            response = "source"
        else:
            response = next((f"lower_{i}" for i in cut_indices if label in (f"lower_{i}", f"lower_{i}_fresh", f"source_true_on_lower_{i}")), None)
        mapping = payment["public_to_physical"]
        combined = payment["earlier_controls_lift"] + control["all_public_projection_lift"]
        details = {}
        for missing, entry in report["signs"].items():
            if response:
                real = entry["cut_roles"][response]["example_states"]["returned_word"]
                before, expect_before = real, missing
                after, expect_after = real, missing
            else:
                before = entry["example_states"]["intact_preclose"]
                after = entry["example_states"]["intact_sibling_flip_31"]
                expect_before = missing
                expect_after = word(int(after["full_real_assignment_hex"], 16), report["axes"])
            results = {}
            for name, example, expected, physical in (("fresh", before, expect_before, control["neutral_stage"]),
                                                       ("true", after, expect_after, control["true_stage"])):
                real = int(example["full_real_assignment_hex"], 16)
                carried = lift(real, mapping, combined)
                require(satisfying(carried, physical) and word(carried, control["public_axes"]) == expected,
                        "An exact signed real input has no supplied lift into a required paid comparison")
                results[name] = example | {"paid_state_hex": hex(carried), "word": expected}
            details[missing] = results
        examples[label] = details
    return examples


def run():
    base, earlier, cut_indices, menu, binding = inputs()
    older_arms = inherited(base, earlier, cut_indices)
    literal = next(a for a in older_arms if a.role == "intact")
    require(tuple(w for w in tuple(relation(literal.stage[:-1], Q)) if w not in relation(literal.stage, Q)) == OLD_LOSS,
            "The independently checked old source loss changed")
    original_inputs = Inputs(base, cut_indices)
    saved = menu["potential"]
    counts = {"panels_in_registered_screen": len(saved),
              "panels_with_a_literal_paid_spelling": sum(any(all(s["actual_cuts"].values()) for s in c["spelling_tests"]) for c in saved),
              "examined_panels": 0, "examined_pay_spelling_trials": 0, "all_inherited_roles_pay": 0, "full_hits": 0}
    rows, first = [], None
    for rank, panel in enumerate(saved, 1):
        row = {"rank": rank, "registered_panel": panel, "spellings": []}
        rows.append(row)
        counts["examined_panels"] += 1
        intro = Write(tuple(panel["pair"]), 31, True, "birth_6_actual_introduction")
        require(intro.knot == tuple(panel["preparation"]), "The candidate changes its supplied first spelling")
        for trial in panel["spelling_tests"]:
            pair = tuple(trial["paying"])
            third, = set(panel["closing"]) - set(pair)
            close = Write(pair, third, False, "birth_7_actual_close")
            counts["examined_pay_spelling_trials"] += 1
            payments = replay_pair(older_arms, intro, close)
            require(trial["actual_cuts"] == {p["arm"]: p["passes"] for p in payments if p["arm"] in trial["actual_cuts"]},
                    "Independent ordinary cut payments disagree with the nominated fixed menu")
            provenance = {"enumerated_offer": True, "drawn": False, "raw_clock": None,
                          "introduction": {"knot": intro.knot, "pair": intro.pair, "third": intro.third},
                          "close": {"knot": close.knot, "pair": close.pair, "third": close.third}}
            attempt = {"provenance": provenance, "paid_history_continuations": payments}
            row["spellings"].append(attempt)
            if any(not p["passes"] for p in payments):
                attempt.update(status="earlier_control_cannot_pay", required_arms_refused=[p["arm"] for p in payments if not p["passes"]])
                continue
            counts["all_inherited_roles_pay"] += 1
            signed = summary(original_inputs, earlier, cut_indices, intro, close, panel["axes"], panel["lost"])
            require(signed["before"] == tuple(panel["pre"]) and signed["after"] == tuple(panel["post"]), "The independently read actual tables differ")
            attempt.update(signed_originals=signed, reimposing_only_Q=exact_reimposition(payments, signed))
            if not signed["all_originals_have_intact_incoming_sibling"] or not signed["every_sign_has_same_U_source_cut_mate_on_a_retained_grown"]:
                attempt["status"] = "missing_fixed_original_sibling"
                continue
            forbidden = set(Q) | set(panel["axes"]) | set(earlier[-1].knot) | set(close.knot)
            for index in cut_indices:
                forbidden.update(base[index])
            new_controls = final_controls(payments, close, panel["axes"], forbidden)
            attempt["matched_final_closing"] = new_controls
            if not new_controls["passes"]:
                attempt["status"] = "no_common_final_fresh_control"
                continue
            attempt["explicit_signed_paid_lifts"] = exact_paid_examples(payments, new_controls, signed, cut_indices)
            attempt.update(status="verified", reading_class="signed_copy", changed_reading_type=False)
            first = {"rank": rank, "attempt_index": len(row["spellings"])-1}
            counts["full_hits"] += 1
            break
        if first:
            break
    counts["unopened_after_first_pass"] = len(saved)-len(rows)
    proofs = {"Q_names": Q, "Q_missing": OLD_LOSS, "lower_indices_and_knots": [(i, base[i]) for i in cut_indices],
              "registered_menu_counts": menu["counts"], "verification_counts": counts, "first_full_use": first,
              "panels": rows, "new_physical_draws": 0,
              "checker_hashes": {p.name: dig(p.read_bytes()) for p in sorted(HERE.glob("*.py"))}}
    return {"inputs": binding, **proofs}


if __name__ == "__main__":
    started = perf_counter()
    evidence = run()
    elapsed = perf_counter()-started
    text = json.dumps({"evidence": evidence, "elapsed_seconds": elapsed}, separators=(",", ":"), allow_nan=False).encode()+b"\n"
    path = HERE / "result.json.gz"
    if path.exists():
        require(json.loads(gzip.decompress(path.read_bytes()))["evidence"] == json.loads(text)["evidence"], "The fixed-menu audit no longer reproduces")
    else:
        partial = path.with_suffix(".tmp")
        partial.write_bytes(gzip.compress(text, mtime=0))
        partial.replace(path)
    print(path, dig(path.read_bytes()), f"{elapsed:.3f}s")
    print(evidence["verification_counts"], evidence["first_full_use"])
