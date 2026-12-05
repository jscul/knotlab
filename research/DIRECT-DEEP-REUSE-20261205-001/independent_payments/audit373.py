"""Independent exact payment checks for the fixed two-write introducing comparison."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = ROOT / "research/PAID-AND-DEEP-REUSE-20261205-001"
INDEPENDENT = PRIOR / "independent_payments/payment_audit.py"
RETROSPECTIVE = PRIOR / "actual_payment/independent.py"
PRIOR_SEAL = "2486c76cd56ce7cf481c61092d4b61627b694ac2"
RETROSPECTIVE_SEAL = "7a4c11b3f2f80575170b2e7b15aa5f98d50d185e"


def from_seal(name, path, seal):
    committed = subprocess.check_output(["git", "show", f"{seal}:{path.relative_to(ROOT)}"], cwd=ROOT)
    if committed != path.read_bytes():
        raise ValueError(f"A prior independent checker differs from its seal: {path}")
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


audit = from_seal("_direct_independent_prior_payments", INDEPENDENT, PRIOR_SEAL)
exact = audit.exact
need = audit.need
previous = audit.previous


def introduce(pre_J, J, drawn):
    """Check the sole source-only template, with the smaller drawn endpoint."""
    a, b = drawn
    g = max(exact.names(pre_J)) + 1
    need(a < b < g and J == (a, b, g), "J does not introduce g on the actual drawn pair")
    need(audit.step(pre_J, J, g, drawn)["passes"], "The physical J fails its own payer or whole-stage gate")
    # With r at index g, the first write is the identical list of integers as J.
    writes = ((J, drawn), ((a, g, g + 1), (a, g)))
    private = pre_J
    rows = []
    for position, (law, pair) in enumerate(writes):
        checked = audit.step(private, law, g + position, pair)
        rows.append(checked)
        if not checked["passes"]:
            return None, {"J": J, "drawn_at_J": drawn, "source_stage_sha256": previous.stamp(pre_J + (J,)),
                          "writes": rows, "first_failed_write": position + 1}
        private += (law,)
    arm = audit.Arm(pre_J, private, g, 1, ((g, a, 1),))
    local = []
    for bits in product((0, 1), repeat=3):
        raw = sum(bit << v for v, bit in zip(J, bits, strict=True))
        lifted = arm.lift(raw)
        need(exact.read(lifted, arm.names(J)) == "".join(map(str, bits)) and all(exact.mixed(lifted, law) for law, _ in writes),
             "A real state does not extend through the two fixed writes")
        local.append({"real_values_on_J": bits, "value_on_r": (lifted >> g) & 1})
    inverse = dict(zip(arm.names(range(g + 1)), range(g + 1), strict=True))
    mapped_pairs = {tuple(inverse[v] for v in pair) for pair in audit.held(private) if set(pair) <= set(inverse)}
    lost_pairs = sorted(audit.held(pre_J + (J,)) - mapped_pairs)
    need(lost_pairs == [(b, g)] and mapped_pairs < audit.held(pre_J + (J,)),
         "The fixed replacement changes a real pair other than (b,g)")
    return arm, {"J": J, "drawn_at_J": drawn, "source_stage_sha256": previous.stamp(pre_J + (J,)),
                 "writes": rows, "first_failed_write": None, "reserved_name": g, "mapped_g": g + 1,
                 "local_lifts": local, "unavailable_real_pairs_at_J": lost_pairs}


def replay_actual_payers(physical, comparison, births, draws, after):
    """Check every retained birth on the same actual payer, keeping the first refusal."""
    width = max(exact.names(physical)) + 1
    rows = []
    for age, (law, actual) in enumerate(zip(births, draws, strict=True), after + 1):
        real = audit.step(physical, law, width, actual)
        need(real["passes"], "The sealed physical draw or gate disagrees")
        mapped_law, mapped_pair = comparison.names(law), comparison.names(actual)
        checked = audit.step(comparison.paid, mapped_law, width + 1, mapped_pair)
        rows.append({"birth": age, "physical": real, "introducing_comparison": checked,
                     "prefix_sha256": previous.stamp(comparison.paid)})
        if not checked["passes"]:
            failure = {"birth": age, "drawn_payer": actual, "mapped_payer": mapped_pair, **checked}
            if checked["reason"] == "gate":
                q, missing = (checked["gate"][name] for name in ("missing_triple", "missing_word"))
                with exact.Projection(comparison.paid) as before, exact.Projection(comparison.paid + (mapped_law,)) as after_law:
                    signed = {}
                    for word in (missing, missing.translate(previous.FLIP)):
                        model = before.witness(q, word)
                        need(model is not None and after_law.witness(q, word) is None,
                             "A required word was already missing or survives the emitted comparison offer")
                        signed[word] = hex(model)
                failure["complete_previous_signed_states"] = signed
            return physical, comparison, {"steps": rows, "first_failure": failure, "world_width": width}
        physical += (law,)
        comparison = comparison.append(law)
        width += int(max(law) == width)
    return physical, comparison, {"steps": rows, "first_failure": None, "world_width": width}


def check_introducing_source(base, births, draws, q, forbidden, introduction):
    """Check the source with J erased and the fixed alternative retained through M."""
    need(0 < introduction < len(births), "The proposed source has no earlier introducing birth")
    pre = base + births[:introduction - 1]
    J, payer = births[introduction - 1], draws[introduction - 1]
    g = J[-1]
    need(g >= 27 and g in births[-1], "The forming write does not contain the earlier grown distinction")
    arm, choice = introduce(pre, J, payer)
    out = {"introduction": introduction, "g": g, "J": J, "fixed_choice": choice, "retained_to_M": None}
    if arm is None:
        return None, out | {"status": "insertion_failed"}
    physical, arm, retained = replay_actual_payers(pre + (J,), arm, births[introduction:], draws[introduction:], introduction)
    out["retained_to_M"] = retained
    if retained["first_failure"] is not None:
        return None, out | {"status": "fixed_J_comparison_failed_through_M"}
    need(physical == base + births, "The introducing comparison omits a retained physical birth")
    with_j = audit.word_table(physical, q)
    no_j = audit.word_table(arm.bare, q)
    paid = audit.word_table(arm.paid, arm.names(q))
    need(tuple(with_j) == tuple(w for w in exact.ALL4 if w not in forbidden)
         and tuple(no_j) == tuple(paid) == exact.ALL4, "The introducing cut or paid source has a different relation")
    raw_switches = {}
    with exact.Projection(arm.paid) as free:
        for word in forbidden:
            value = int(no_j[word], 16)
            lifted = arm.lift(value)
            real_domain = tuple(range(retained["world_width"]))
            need(not exact.mixed(value, J) and all(exact.mixed(lifted, law) for law in arm.paid)
                 and free.witness(arm.names(real_domain), exact.read(value, real_domain)) is not None,
                 "A fixed source restoration cannot lift to the paid J omission")
            raw_switches[word] = {"real": hex(value), "paid": hex(lifted)}
    return arm, out | {"status": "funded_J_source", "signed_source_states": raw_switches,
                       "pre_source_relations": {"intact": with_j, "omit_J": no_j, "paid_omit_J": paid}}


def qualify(full, law, holder, slot, signs, drawn):
    """Apply the direct 16-to-14 and complete surviving-input rule to a checked use."""
    intact = full["tables"]["actual"]
    before, after = intact["before"]["raw"], intact["after"]["raw"]
    fresh = (tuple(before) == exact.ALL4 and tuple(word for word in exact.ALL4 if word not in after) == tuple(signs)
             and exact.check_knot(after))
    states = full["original_support"]
    same_input = all(row["survives"] > 0 for row in states.values())
    all_survive = all(row["survives"] == row["support"] > 0 for row in states.values())
    actual_payer = drawn in full["common_real_payers"]
    direct = holder in law
    passed = direct and fresh and all_survive and actual_payer
    if fresh:
        exact.canonical_cli(tuple(after), slot)
    return {"direct": direct, "full_16_to_14": fresh, "same_input_both_signs": same_input,
            "all_originals_survive": all_survive, "actual_final_payer_in_all": actual_payer,
            "full_match": passed}


def pilot():
    """Recheck the historical two-write comparison and enforce the new directness gate."""
    start = perf_counter()
    archive = from_seal("_direct_deep_archived_101", RETROSPECTIVE, RETROSPECTIVE_SEAL)
    item = archive.archived()
    base, births, payers = item["base"], item["births"], item["payers"]
    age, j_age = archive.SOURCE, archive.INTRODUCTION
    source = item["control"]["source"]
    q, old = tuple(source["quartet"]), tuple(source["old_excluded"])
    fixed, introduction = check_introducing_source(base, births[:age], payers[:age], q, old, j_age)
    need(fixed is not None and introduction["g"] == 28, "The archived b101 introducing source fails the fixed two-write plan")
    _, end, jtrace = replay_actual_payers(base + births[:age], fixed, births[age:], payers[age:], age)
    need(jtrace["first_failure"] is None and len(jtrace["steps"]) == 75, "The archived actual payments do not reach birth 101")
    old_comparison = archive.replay_baseline(item, q, old, end)
    measures = qualify(old_comparison["endpoint"], births[-1], archive.TARGET[-1], item["loss"]["replaced_slot"],
                       archive.SIGNS, payers[-1])
    need(measures == {"direct": False, "full_16_to_14": True, "same_input_both_signs": True,
                      "all_originals_survive": True, "actual_final_payer_in_all": True, "full_match": False},
         "The known indirect controlled use does not get rejected solely by the new directness condition")
    return {"first_introducing_birth": j_age, "enrolled_source": age, "known_use": archive.USE,
            "introducing_name": introduction["g"], "evaluated_later_actual_payers": len(jtrace["steps"]),
            "non_endorsed_archived_use": measures, "seconds": perf_counter() - start}


if __name__ == "__main__":
    if sys.argv[1:] != ["pilot"]:
        raise SystemExit("Use audit373.py pilot for the archived replay.")
    print(json.dumps(pilot(), indent=2))
