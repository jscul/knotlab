"""Independent literal replay of the one fixed group-7 payment comparison."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
FAMILY = f"artifacts/{TICKET}/{TICKET}-E001_two_arms"
PLAN = "98b64742b660784ed13616b48f6e4d5eef20f885"
ENROLLMENT = "3ff6930aca9081dce3c02046c24b0a9a065f8067"
OUTCOME = "c2b08e02c07b3114dd287c3e85d60734d93c67c6"
INTRODUCTION, SOURCE, USE = 12, 26, 101
ORIGINALS = tuple(range(27))
ORIGINAL_MASK = (1 << len(ORIGINALS)) - 1
TARGET = (1, 8, 9, 35)
SIGNS = ("0101", "1010")
FLIP = str.maketrans("01", "10")

spec = spec_from_file_location("independent_payments", HERE.parent / "independent_payments/payment_audit.py")
audit = module_from_spec(spec)
spec.loader.exec_module(audit)
exact, need = audit.exact, audit.need
record, stamp = audit.previous.git_record, audit.previous.stamp


def archived():
    plan_path = HERE / "plan.md"
    need(plan_path.read_bytes() == audit.previous.git_bytes(PLAN, str(plan_path.relative_to(ROOT))),
         "The fixed one-comparison plan differs from its seal")
    growth, growth_ref = record(OUTCOME, f"{FAMILY}/later/deep-7.json")
    control, control_ref = record(ENROLLMENT, f"{FAMILY}/source-control/deep-7.json.gz")
    readings, readings_ref = record(OUTCOME, f"{FAMILY}/later-readings/deep-7.json.gz")
    source = control["source"]
    events = growth["accepted_events"][:USE]
    frozen = {
        "accepted_events": events, "births": growth["births"][:USE], "terminal_birth": USE,
        "raw": [row for row in growth["raw"] if row[0] <= events[-1]["raw_draw"]],
    }
    births, payers = audit.archived_payers(frozen)
    base = tuple(map(tuple, source["base"]))
    at_use = next(batch for batch in readings["readings"] if batch["birth"] == USE)
    loss, = [row for row in at_use["losses"] if tuple(row["axes"]) == TARGET and tuple(row["lost_by_bin"]) == SIGNS]
    j_loss, = [row for row in readings["J"]["uses"] if row["birth"] == USE and tuple(row["axes"]) == TARGET]
    old_payment, = [row for row in readings["paid"]["uses"] if row["birth"] == USE and tuple(row["axes"]) == TARGET]
    need(growth["group"] == 7 and growth["arm"] == "deep" and len(base) == 31
         and len(births) == USE and source["source_birth"] == SOURCE
         and tuple(map(tuple, source["births"])) == births[:SOURCE]
         and source["stage_sha256"] == stamp(base + births[:SOURCE])
         and tuple(map(tuple, loss["births"])) == births and loss["complete_stage_sha256"] == stamp(base + births)
         and births[INTRODUCTION - 1] == (10, 20, 28) and births[SOURCE - 1] == (9, 24, 28)
         and births[USE - 1] == (4, 33, 60) and payers[USE - 1] == (4, 33),
         "The sealed group does not match the fixed source, target, or age")
    return {
        "base": base, "births": births, "payers": payers, "events": events, "control": control,
        "loss": loss, "J_loss": j_loss, "old_payment": old_payment,
        "references": {"plan_seal": PLAN, "source_seal": ENROLLMENT, "outcome_seal": OUTCOME,
                       "growth": growth_ref, "control": control_ref, "readings": readings_ref},
    }


def remove_introduction(physical, base_count):
    at = base_count + INTRODUCTION - 1
    return physical[:at] + physical[at + 1:]


def follow(item):
    base = item["base"]
    actual = base
    width = len(exact.names(base))
    J = item["births"][INTRODUCTION - 1]
    a, b, g = J
    writes = ((J, (a, b)), ((a, g, g + 1), (a, g)))
    need(width == 27 and audit.gate(base)["passes"], "The supplied actual lower layer failed its whole-stage gate")
    steps, snapshots = [], {}
    private, failed = None, None
    for birth, (law, drawn, event) in enumerate(zip(item["births"], item["payers"], item["events"], strict=True), 1):
        real_step = audit.step(actual, law, width, drawn)
        donors = [i for i, paid_law in enumerate(actual) if set(drawn) <= set(paid_law)]
        need(real_step["passes"] and donors == event["payer_roster_indices"]
             and event["stage_sha256"] == stamp(actual + (law,)),
             "A saved physical payer, append order, or whole-stage verdict differs")
        row = {"birth": birth, "actual": real_step, "comparison": []}
        steps.append(row)
        if birth == INTRODUCTION:
            need(g == width and drawn == (a, b), "The checked introducing birth did not introduce g")
            private = actual
            for i, (offer, payer) in enumerate(writes):
                checked = audit.step(private, offer, g + i, payer)
                row["comparison"].append(checked)
                if not checked["passes"]:
                    failed = {"phase": "replacement", "birth": birth, "insert": i + 1, **checked}
                    break
                private += (offer,)
        elif birth > INTRODUCTION:
            mapped, preferred = audit.rename(law, g, 1), audit.rename(drawn, g, 1)
            checked = audit.step(private, mapped, width + 1, preferred)
            row["comparison"].append(checked)
            if not checked["passes"]:
                failed = {"phase": "retained", "birth": birth, **checked}
            else:
                private += (mapped,)
        if failed is not None:
            break
        actual += (law,)
        width += int(max(law) == width)
        if birth in (SOURCE, USE - 1, USE):
            snapshots[birth] = (actual, private)
    return {
        "passes": failed is None, "first_failure": failed, "steps": steps,
        "inserted_laws_and_payers": writes, "snapshots": snapshots, "mapped_g": g + 1,
    }


def check_lift(physical, private, item, axes):
    base_count = len(item["base"])
    J = item["births"][INTRODUCTION - 1]
    a, _, g = J
    raw = remove_introduction(physical, base_count)
    arm = audit.Arm(raw, private, g, 1, ((g, a, 1),))
    private_laws = tuple(law for law in private if g in law)
    need(private_laws == (J, (a, g, g + 1))
         and tuple(law for law in private if g not in law) == tuple(arm.names(law) for law in raw),
         "The private arm alters a law outside the single introducing cut")
    rows = []
    for bits in product("01", repeat=3):
        state = sum((bit == "1") << v for bit, v in zip(bits, J, strict=True))
        lifted = arm.lift(state)
        need(exact.read(lifted, arm.names(J)) == "".join(bits)
             and all(exact.mixed(lifted, law) for law in private_laws), "A local real state failed its expansion")
        rows.append({"real_on_J": "".join(bits), "private": (lifted >> g) & 1})
    q = tuple(item["control"]["source"]["quartet"])
    forbidden = tuple(item["control"]["source"]["old_excluded"])
    raw_filter = [[-li for li in exact.literals(q, word)] for word in forbidden]
    paid_filter = [[-li for li in exact.literals(arm.names(q), word)] for word in forbidden]
    readded = private + (arm.names(J),)
    visited = {}
    for label, measuring in axes.items():
        mapped = arm.names(measuring)
        ordinary = audit.word_table(physical, measuring)
        omitted = audit.word_table(raw, measuring)
        paid_omitted = audit.word_table(private, mapped)
        paid_readded = audit.word_table(readded, mapped)
        raw_filtered = audit.word_table(raw, measuring, raw_filter)
        paid_filtered = audit.word_table(private, mapped, paid_filter)
        restored_filtered = audit.word_table(readded, mapped, paid_filter)
        need(tuple(ordinary) == tuple(paid_readded) == tuple(restored_filtered)
             and tuple(omitted) == tuple(paid_omitted) and tuple(raw_filtered) == tuple(paid_filtered),
             "A full target or source table changes under expansion, J restoration, or Q reimposition")
        for word, state in omitted.items():
            lift = arm.lift(int(state, 16))
            need(exact.read(lift, mapped) == word and all(exact.mixed(lift, law) for law in private),
                 "A literal complete state fails the paid expansion")
        visited[label] = {
            "names": measuring, "paid_names": mapped,
            "intact": ordinary, "literal_J_omission": omitted, "paid_J_omission": paid_omitted,
            "paid_with_J_restored": paid_readded, "literal_with_Q_reimposed": raw_filtered,
            "paid_with_Q_reimposed": paid_filtered, "paid_with_J_and_Q": restored_filtered,
        }
    return arm, visited, rows


def signed_switches(arm, J, q, missing_q, measured, saved):
    mapped_J = arm.names(J)
    for value, literal in saved.items():
        real = int(literal, 16)
        need(exact.read(real, measured) == value and exact.read(real, q) in missing_q
             and not exact.mixed(real, J) and all(exact.mixed(real, law) for law in arm.bare),
             "The sealed signed state is not a literal J restoration")
    outcomes = {}
    for value, literal in saved.items():
        real = int(literal, 16)
        mapped = audit.rename_state(real, arm.pivot, arm.offset)
        candidates = [mapped | (private << arm.pivot) for private in (0, 1)]
        paid = [state for state in candidates if all(exact.mixed(state, law) for law in arm.paid)]
        with_J = [state for state in paid if exact.mixed(state, mapped_J)]
        with_Q = [state for state in paid if exact.read(state, arm.names(q)) not in missing_q]
        need(arm.lift(real) in paid and not with_J and not with_Q, "The complete signed comparison fails to switch")
        outcomes[value] = {"literal": literal, "Q_word": exact.read(real, q),
                           "paid_extensions": list(map(hex, paid)), "with_J_extensions": [],
                           "with_Q_extensions": []}
    return outcomes


def original_inputs(roster, axes, word):
    """Exhaust one original-value projection without counting multiple completions."""
    found = set()
    with Minisat22(bootstrap_with=exact.formula(roster)) as solver:
        target = exact.literals(axes, word)
        while solver.solve(assumptions=target):
            state = exact.state(solver)
            original = state & ORIGINAL_MASK
            need(original not in found and exact.read(state, axes) == word, "Repeated or wrong original input")
            found.add(original)
            literals = exact.literals(ORIGINALS, exact.read(original, ORIGINALS))
            solver.add_clause([-lit for lit in literals])
    return found


def input_cohorts(physical, before, after, slot, introducing_knot):
    cohorts = {}
    for word in SIGNS:
        sibling = word[:slot] + word[slot].translate(FLIP) + word[slot + 1:]
        variants = {
            "intact": (physical[:-1], physical, TARGET),
            "intact_paid_with_J_restored": (before.paid + (before.names(introducing_knot),),
                                            after.paid + (after.names(introducing_knot),), after.names(TARGET)),
            "literal_J_omission": (before.bare, after.bare, TARGET),
            "paid_J_omission": (before.paid, after.paid, after.names(TARGET)),
        }
        outcomes = {}
        for name, (prior, post, axes) in variants.items():
            old = original_inputs(prior, axes, word)
            with_sibling = old & original_inputs(post, axes, sibling)
            with_lost = original_inputs(post, axes, word)
            need(with_lost <= old, "A real append creates a previously absent supporting original")
            outcomes[name] = {"before": list(map(hex, sorted(old))),
                              "same_input_sibling_after": list(map(hex, sorted(with_sibling))),
                              "still_takes_lost_word_after": list(map(hex, sorted(with_lost)))}
        need(outcomes["intact"] == outcomes["intact_paid_with_J_restored"]
             and outcomes["literal_J_omission"] == outcomes["paid_J_omission"],
             "The private expansion changes a complete original-input cohort")
        intact = outcomes["intact"]
        need(len(intact["before"]) == 5 and intact["before"] == intact["same_input_sibling_after"]
             and not intact["still_takes_lost_word_after"], "The five exact intact inputs do not all survive")
        cohorts[word] = {"sibling": sibling, "physical": intact, "J_deleted": outcomes["literal_J_omission"]}
    for context in ("physical", "J_deleted"):
        first, second = (cohorts[word][context] for word in SIGNS)
        for key, inputs in first.items():
            need({int(value, 16) ^ ORIGINAL_MASK for value in inputs} == {int(value, 16) for value in second[key]},
                 "The two exact original-input cohorts do not complement")
    return cohorts


def replay_baseline(item, q, excluded, introducing_arm):
    source = item["control"]["source"]
    fixed = item["control"]["source_decision"]["baseline"]
    base, births, payers = item["base"], item["births"], item["payers"]
    original = audit.baseline_reader(base, births[:SOURCE], payers[:SOURCE])
    index = source["starting_index"]
    paid_rosters, receipt = original.form_template(index, fixed["h"], fixed["t"], fixed["c"])
    need(receipt["passes"] and all(receipt[k] == fixed[k] for k in ("h", "t", "c")),
         "The single selected M/D template fails independent reconstruction")
    pre, source_law = base + births[:SOURCE - 1], births[SOURCE - 1]
    selected = {
        "selected": receipt, "paid_rosters": paid_rosters,
        "bare_rosters": {"actual": pre + (source_law,), "omit_M": pre,
                         "omit_starting": pre[:index] + pre[index + 1:] + (source_law,)},
    }
    initial = audit.baseline_arms(selected)
    source_panels = audit.check_source_tables(initial, q, excluded)
    _, reached, trace = audit.replay_suffix(pre + (source_law,), initial, births[SOURCE:], payers[SOURCE:], SOURCE)
    need(trace["first_failure"] is None and payers[-1] in trace["steps"][-1]["common_real_payers"]
         and item["old_payment"]["passes"] and tuple(item["old_payment"]["common_payer"]) == payers[-1],
         "The actual final payer is absent from a fixed earlier comparison")
    old_m, old_d = births[SOURCE - 1], base[index]
    J = births[INTRODUCTION - 1]
    signed = {label: {} for label in ("omit_M", "omit_starting")}
    for row in item["loss"]["actual_witnesses"]:
        signed[row["cut"]][row["reading_word"]] = row["actual_state_hex"]
    signed["omit_J"] = {row["word"]: row["restored"]["actual_state_hex"] for row in item["J_loss"]["J_raw_signs"]}
    matched = audit.check_tables_at_use(
        {**reached, "omit_J": introducing_arm}, trace, TARGET, q, excluded, SIGNS, signed,
        {"omit_M": old_m, "omit_starting": old_d, "omit_J": J}, trace["world_width"],
        census=True, replaced=item["loss"]["replaced_slot"])
    return {"source_tables": source_panels, "retained_birth_count": len(trace["steps"]),
            "final_funding": trace["steps"][-1], "endpoint": matched}


def verify():
    item = archived()
    replay = follow(item)
    snapshots = replay.pop("snapshots")
    result = {**item["references"], "group": 7, "introducing_birth": INTRODUCTION,
              "source_birth": SOURCE, "target_birth": USE, **replay}
    if not replay["passes"]:
        return result
    old_source = item["control"]["source"]
    q, excluded = tuple(old_source["quartet"]), tuple(old_source["old_excluded"])
    at_source, source_tables, local = check_lift(*snapshots[SOURCE], item, {"source": q})
    before, before_tables, _ = check_lift(*snapshots[USE - 1], item, {"source": q, "target": TARGET})
    after, after_tables, _ = check_lift(*snapshots[USE], item, {"source": q, "target": TARGET})
    J = item["births"][INTRODUCTION - 1]
    source_signs = {row["word"]: row["witness"]["actual_state_hex"]
                    for row in item["control"]["J"]["source"]["founder"]["raw_source_signs"]}
    later_signs = {row["word"]: row["restored"]["actual_state_hex"] for row in item["J_loss"]["J_raw_signs"]}
    need(set(source_signs) == set(excluded) and set(later_signs) == set(SIGNS)
         and len(source_tables["source"]["intact"]) == 14
         and len(source_tables["source"]["literal_J_omission"]) == 16
         and set(source_tables["source"]["literal_J_omission"]) - set(source_tables["source"]["intact"]) == set(excluded)
         and all(w in before_tables["target"]["intact"] and w not in after_tables["target"]["intact"]
                 and w in after_tables["target"]["literal_J_omission"]
                 and w not in after_tables["target"]["literal_with_Q_reimposed"] for w in SIGNS),
         "The source and target signed cut-and-reinstatement verdicts differ")
    exact.canonical_cli(tuple(source_tables["source"]["intact"]))
    actual = snapshots[USE][0]
    slot = item["loss"]["replaced_slot"]
    result.update(
        source_axes=q, source_excluded=excluded, later_axes=TARGET, later_excluded=SIGNS,
        holder=TARGET[slot], later_birth_contains_holder=TARGET[slot] in item["births"][-1],
        source_intact_word_count=len(source_tables["source"]["intact"]),
        later_intact_word_counts=[len(before_tables["target"]["intact"]), len(after_tables["target"]["intact"])],
        local_real_state_expansion=local, source_tables=source_tables,
        before_tables=before_tables, after_tables=after_tables,
        source_signed_states=signed_switches(at_source, J, q, excluded, q, source_signs),
        later_signed_states=signed_switches(after, J, q, excluded, TARGET, later_signs),
        exact_original_cohorts=input_cohorts(actual, before, after, slot, J),
        earlier_paid_comparisons=replay_baseline(item, q, excluded, after),
        physical_payer=item["payers"][-1], mapped_payer=after.names(item["payers"][-1]),
    )
    return result


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
