"""Independent exact check of the two paid switches at the sealed near miss."""

from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
FAMILY = f"artifacts/{TICKET}/{TICKET}-E001_direct"
SEALED = "fc18fbfec51c7dc89f395eb28b792bc6d3f6120f"
INTRODUCING, SOURCE, USE = 13, 18, 99
J, M, D, N = (20, 27, 28), (3, 7, 28), (1, 11, 21), (11, 42, 45)
D_INDEX, H, COMPANION = 4, 45, 29
Q, TARGET = (0, 1, 6, 10), (0, 1, 45, 10)
Q_MISSING, LOST = ("0101", "1010"), ("0111", "1000")
ORIGINALS = tuple(range(27))
ORIGINAL_MASK = (1 << 27) - 1
FLIP = str.maketrans("01", "10")

spec = spec_from_file_location(
    "prior_independent_payments",
    ROOT / "research/PAID-AND-DEEP-REUSE-20261205-001/independent_payments/payment_audit.py",
)
audit = module_from_spec(spec)
spec.loader.exec_module(audit)
exact, need = audit.exact, audit.need
record, stamp = audit.previous.git_record, audit.previous.stamp


def load():
    growth, raw_ref = record(SEALED, f"{FAMILY}/later/group-6.json")
    control, source_ref = record(SEALED, f"{FAMILY}/source-control/group-6.json.gz")
    readings, reading_ref = record(SEALED, f"{FAMILY}/later-readings/group-6.json.gz")
    events = growth["accepted_events"][:USE]
    births, payers = audit.archived_payers({
        "births": growth["births"][:USE], "accepted_events": events, "terminal_birth": USE,
        "raw": [row for row in growth["raw"] if row[0] <= events[-1]["raw_draw"]],
    })
    source = control["source"]
    base = tuple(map(tuple, source["base"]))
    near = next(row for row in readings["readings"] if row["birth"] == USE)
    loss, = [row for row in near["losses"] if tuple(row["axes"]) == TARGET and tuple(row["lost_by_bin"]) == LOST]
    J_loss, = [row for row in readings["J"]["uses"] if row["birth"] == USE and tuple(row["axes"]) == TARGET
               and row["word"] == LOST[0]]
    need(growth["group"] == 6 and len(base) == 30 and len(births) == USE and base[D_INDEX] == D
         and births[INTRODUCING - 1] == J and births[SOURCE - 1] == M and births[-1] == N
         and tuple(source["quartet"]) == Q and tuple(source["old_excluded"]) == Q_MISSING
         and events[-1]["stage_sha256"] == stamp(base + births) and tuple(loss["restoring_cuts"]) == ("omit_lower",)
         and J_loss["J_Q_exclusive"] and payers[-1] == (42, 45),
         "The sealed histories differ from the one fixed scope")
    return {
        "references": [raw_ref, source_ref, reading_ref], "base": base, "births": births, "payers": payers,
        "events": events, "control": control, "readings": readings, "loss": loss, "J_loss": J_loss,
    }


def legal_step(stage, law, width, drawn, *, fallback=False):
    chosen = audit.payment(stage, law, width, drawn)["chosen"] if fallback else drawn
    need(chosen is not None, "A replayed law has no paying pair")
    checked = audit.step(stage, law, width, chosen)
    need(checked["passes"], f"A selected comparison write failed {law}, payer {chosen}: {checked}")
    return {**checked, "preferred": drawn, "stage_sha256": stamp(stage + (law,))}


def replay(item):
    base = item["base"]
    actual, lower = base, base[:D_INDEX] + base[D_INDEX + 1:]
    need(audit.gate(actual)["passes"] and audit.gate(lower)["passes"], "An initial roster fails the gate")
    choice = item["control"]["source_decision"]["baseline"]
    c, h, t = (choice[k] for k in ("c", "h", "t"))
    pivot, p, q = choice["private_names"]
    sponsor_laws = tuple(map(tuple, choice["sponsors"]))
    sponsor_pairs = (tuple(sorted((t, c))), (c, pivot), (pivot, p), (p, q))
    need((pivot, p, q) == (30, 31, 32) and sponsor_laws == (
        (2, 3, 30), (2, 30, 31), (30, 31, 32), (28, 31, 32)), "A fixed paid D template differs")
    private_bits = ((pivot, c, 1), (p, h, 0), (q, h, 1))
    founder = item["control"]["source_decision"]["J_choice"]
    g = J[-1]
    J_inserts = tuple(map(tuple, founder["template"]))
    J_payers = tuple(map(tuple, founder["payers"]))
    need((J_inserts, J_payers) == (((20, 27, 28), (20, 28, 29)), ((20, 27), (20, 28))),
         "A fixed paid J template differs")
    later_receipts = {row["birth"]: row for row in item["readings"]["paid"]["accepted_suffix"]}
    later_J = {row["birth"]: row for row in item["readings"]["J"]["accepted_suffix"]}
    chronology, snapshots = [], {}
    paid_d, reference, paid_j = None, None, None
    width = 27

    def snapshot(physical):
        idx = len(base) + INTRODUCING - 1
        return {
            "reference": audit.Arm(physical, reference, pivot, 3, private_bits),
            "D": audit.Arm(physical[:D_INDEX] + physical[D_INDEX + 1:], paid_d, pivot, 3, private_bits),
            "J": audit.Arm(physical[:idx] + physical[idx + 1:], paid_j, g, 1, ((g, J[0], 1),)),
        }

    for birth, (law, drawn, event) in enumerate(zip(item["births"], item["payers"], item["events"], strict=True), 1):
        row = {"birth": birth, "actual": legal_step(actual, law, width, drawn)}
        chronology.append(row)
        donors = [i for i, knot in enumerate(actual) if set(drawn) <= set(knot)]
        need(row["actual"]["stage_sha256"] == event["stage_sha256"] and donors == event["payer_roster_indices"],
             "The physical chronology differs from its recorded draw")
        if birth < SOURCE:
            row["lower_prefix"] = legal_step(lower, law, width, drawn, fallback=True)
            lower += (law,)
        if birth == SOURCE:
            need(width == pivot, "The paid D private names are outside their frozen clock")
            repay = legal_step(lower, D, width, (1, 11))
            reference, paid_d = lower + (D,), lower
            row["D_repayment"] = repay
            row["sponsors"] = {}
            for name, stage in (("reference", reference), ("D", paid_d)):
                entries = row["sponsors"][name] = []
                for i, (sponsor, payer) in enumerate(zip(sponsor_laws, sponsor_pairs, strict=True)):
                    entries.append(legal_step(stage, sponsor, width + min(i, 3), payer))
                    stage += (sponsor,)
                if name == "reference":
                    reference = stage
                else:
                    paid_d = stage
            snapshots["source_before"] = snapshot(actual)
        if birth == USE:
            snapshots["use_before"] = snapshot(actual)
        if birth >= SOURCE:
            mapped, payer = audit.rename(law, pivot, 3), audit.rename(drawn, pivot, 3)
            row["reference"] = legal_step(reference, mapped, width + 3, payer, fallback=True)
            row["D"] = legal_step(paid_d, mapped, width + 3, payer, fallback=True)
            reference += (mapped,)
            paid_d += (mapped,)
            if birth > SOURCE:
                archived = later_receipts[birth]["baseline"]["arms"]
                for name, key in (("reference", "actual"), ("D", "omit_starting")):
                    need(row[name]["payer"] == tuple(archived[key]["funding"]["chosen"])
                         and row[name]["stage_sha256"] == archived[key]["gate"]["ordered_stage_sha256"],
                         "An older paid arm no longer matches the archived selected chronology")
        if birth == INTRODUCING:
            paid_j = actual
            row["J_inserts"] = []
            for i, (offer, payer) in enumerate(zip(J_inserts, J_payers, strict=True)):
                row["J_inserts"].append(legal_step(paid_j, offer, g + i, payer))
                paid_j += (offer,)
        elif birth > INTRODUCING:
            mapped, payer = audit.rename(law, g, 1), audit.rename(drawn, g, 1)
            row["J"] = legal_step(paid_j, mapped, width + 1, payer)
            if birth > SOURCE:
                expected = later_J[birth]["paid"]
                need(row["J"]["payer"] == tuple(expected["funding"]["chosen"])
                     and row["J"]["stage_sha256"] == expected["gate"]["ordered_stage_sha256"],
                     "The paid J arm differs from the archived selected chronology")
            paid_j += (mapped,)
        actual += (law,)
        width += int(max(law) == width)
        if birth in (SOURCE, USE):
            snapshots["source_after" if birth == SOURCE else "use_after"] = snapshot(actual)
    last = chronology[-1]
    need(last["actual"]["payer"] == (42, 45) and last["reference"]["payer"] == last["D"]["payer"] == (45, 48)
         and last["J"]["payer"] == (43, 46), "The final payer is not the mapped actual payer in all checked histories")
    return chronology, snapshots, width


def q_filter(names):
    return [[-lit for lit in exact.literals(names, value)] for value in Q_MISSING]


def local_expansion(arm):
    private = {name for name, _, _ in arm.private_bits}
    added = [law for law in arm.paid if private.intersection(law)]
    real_names = {name if name < arm.pivot else name - arm.offset
                  for law in added for name in law if name not in private}
    real = sorted(real_names)
    for bits in product((0, 1), repeat=len(real)):
        state = sum(bit << name for bit, name in zip(bits, real, strict=True))
        mapped = arm.lift(state)
        need(exact.read(mapped, arm.names(real)) == exact.read(state, real)
             and all(exact.mixed(mapped, law) for law in added), "A local real assignment fails canonical expansion")
    return {"real_names": real, "private_names": sorted(private), "private_laws": added,
            "complete_real_cases_checked": 1 << len(real)}


def table_check(reference, arm, erased, axes):
    """Compare full sixteen-word tables and the complete real-state maps separately."""
    paid_axes = arm.names(axes)
    restored = arm.paid + (arm.names(erased),)
    clauses = q_filter(arm.names(Q))
    tables = {
        "actual": audit.word_table(reference.bare, axes),
        "paid_reference": audit.word_table(reference.paid, reference.names(axes)),
        "literal_cut": audit.word_table(arm.bare, axes),
        "paid_cut": audit.word_table(arm.paid, paid_axes),
        "erased_law_restored": audit.word_table(restored, paid_axes),
        "literal_cut_with_Q": audit.word_table(arm.bare, axes, q_filter(Q)),
        "paid_cut_with_Q": audit.word_table(arm.paid, paid_axes, clauses),
    }
    need(set(tables["actual"]) == set(tables["paid_reference"]) == set(tables["erased_law_restored"])
         and set(tables["literal_cut"]) == set(tables["paid_cut"])
         and set(tables["literal_cut_with_Q"]) == set(tables["paid_cut_with_Q"]),
         "A full comparison or reinstatement changed a measured relation")
    private = {private for private, _, _ in arm.private_bits}
    exterior = {law for law in arm.paid if not private.intersection(law)}
    need(exterior == {arm.names(law) for law in arm.bare}, "A paid expansion alters a retained real knot")
    for label in ("literal_cut", "literal_cut_with_Q"):
        for word, witness in tables[label].items():
            lifted = arm.lift(int(witness, 16))
            need(exact.read(lifted, paid_axes) == word and all(exact.mixed(lifted, knot) for knot in arm.paid),
                 "A cut reading fails its complete expansion")
            if label == "literal_cut_with_Q":
                need(exact.read(lifted, arm.names(Q)) not in Q_MISSING, "A lift escapes Q reimposition")
    return {"axes": axes, "mapped_axes": paid_axes, "tables": tables}


def switches(reference, arm, erased, axes, saved):
    answer = {}
    width = max(exact.names(reference.bare)) + 1
    real_names = tuple(range(width))
    with exact.Projection(reference.paid) as intact:
        for value, old in saved.items():
            real = int(old, 16)
            old_source = exact.read(real, Q)
            need(exact.read(real, axes) == value and old_source in Q_MISSING
                 and all(exact.mixed(real, law) for law in arm.bare)
                 and not exact.mixed(real, erased), "A recorded complete state fails its literal single cut")
            moved = audit.rename_state(real, arm.pivot, arm.offset)
            extensions = []
            for bits in product((0, 1), repeat=arm.offset):
                state = moved | sum(bit << name for bit, (name, _, _) in zip(bits, arm.private_bits, strict=True))
                if all(exact.mixed(state, law) for law in arm.paid):
                    extensions.append(state)
            need(arm.lift(real) in extensions and all(not exact.mixed(state, arm.names(erased))
                 and exact.read(state, arm.names(Q)) in Q_MISSING for state in extensions)
                 and intact.witness(reference.names(real_names), exact.read(real, real_names)) is None,
                 "A complete signed restoration does not switch against the fixed physical reference")
            answer[value] = {"whole_real_state": old, "source_word": old_source,
                             "paid_extensions": list(map(hex, extensions)), "with_erased_law": [], "with_Q": [],
                             "in_fixed_paid_reference": []}
    return answer


def originals(roster, axes, word):
    found = set()
    with Minisat22(bootstrap_with=exact.formula(roster)) as solver:
        target = exact.literals(axes, word)
        while solver.solve(assumptions=target):
            physical = exact.state(solver)
            original = physical & ORIGINAL_MASK
            need(original not in found, "The census repeated an original assignment")
            found.add(original)
            solver.add_clause([-lit for lit in exact.literals(ORIGINALS, exact.read(original, ORIGINALS))])
    return found


def flip_formula(before, after, names):
    return exact.formula(before) + [[-lit if abs(lit) - 1 in names else lit for lit in clause]
                                   for clause in exact.formula(after)]


def same_input_mechanism(before, after, archived):
    results = {}
    with exact.Projection(before) as prior, exact.Projection(after) as later:
        for sign in LOST:
            sibling = sign[:2] + sign[2].translate(FLIP) + sign[3:]
            target = exact.literals(TARGET, sign)
            old = originals(before, TARGET, sign)
            survivors = old & originals(after, TARGET, sibling)
            need(len(old) == 34 and old == survivors, "The intact original-input census differs")
            counterparts = (6, 11, 42, COMPANION, 38)
            before_options = list(prior.table(counterparts, other=target))
            possible_blockers = []
            for index, law in enumerate(before):
                if H in law and prior.witness(tuple(v for v in law if v != H), sign[2].translate(FLIP) * 2, target) is not None:
                    possible_blockers.append({"birth": index - len(archived["base"]) + 1, "knot": law})
            need(possible_blockers == [{"birth": 75, "knot": (29, 38, 45)}],
                 "The fixed reading has another older knot that can block a change of h alone")
            examples, pure, coupled = {}, set(), set()
            with (Minisat22(bootstrap_with=flip_formula(before, after, {H})) as solo,
                  Minisat22(bootstrap_with=flip_formula(before, after, {H, COMPANION})) as both):
                for original in sorted(old):
                    physical = exact.literals(ORIGINALS, exact.read(original, ORIGINALS))
                    pre_29 = list(prior.table((COMPANION,), other=physical + target))
                    post_29 = list(later.table((COMPANION,), other=physical + exact.literals(TARGET, sibling)))
                    need(post_29 == [sign[2]], "A surviving original differs in its post-birth 29 value")
                    applies = solo.solve(assumptions=physical + target)
                    jointly = both.solve(assumptions=physical + target)
                    need(applies != jointly and applies == (sign[2] in pre_29),
                         "Neither or both of the two exact change patterns applies")
                    names, solver, counts = ((H,), solo, pure) if applies else ((COMPANION, H), both, coupled)
                    counts.add(original)
                    if names not in examples:
                        old_state = exact.state(solver)
                        new_state = old_state ^ sum(1 << name for name in names)
                        need(exact.read(old_state, TARGET) == sign and exact.read(new_state, TARGET) == sibling
                             and all(exact.mixed(old_state, law) for law in before)
                             and all(exact.mixed(new_state, law) for law in after), "An exact change example fails")
                        examples[names] = {"original_hex": hex(original), "before": hex(old_state), "after": hex(new_state),
                                           "changed_names": names, "29_before": pre_29, "29_after": post_29}
            need(len(pure) == 26 and len(coupled) == 8, "The two exact change counts differ")
            results[sign] = {"sibling": sibling, "original_inputs": list(map(hex, sorted(old))),
                             "surviving_originals": list(map(hex, sorted(survivors))),
                             "counterpart_names": counterparts, "pre_counterpart_words": before_options,
                             "older_knots_blocking_h_alone": possible_blockers,
                             "flips_45_only": list(map(hex, sorted(pure))),
                             "flips_29_and_45_only": list(map(hex, sorted(coupled))),
                             "examples": list(examples.values())}
    return results


def verify():
    item = load()
    chronology, snapshots, width = replay(item)
    tables, witnessed = {}, {}
    for phase, arms in snapshots.items():
        tables[phase] = {
            label: {name: table_check(arms["reference"], arms[label], erased, axes)
                    for name, axes in (("source", Q), ("target", TARGET))
                    if name == "source" or phase.startswith("use")}
            for label, erased in (("D", D), ("J", J))
        }
    for label in ("D", "J"):
        source_before = tables["source_before"][label]["source"]["tables"]
        source_after = tables["source_after"][label]["source"]["tables"]
        target_before = tables["use_before"][label]["target"]["tables"]
        target_after = tables["use_after"][label]["target"]["tables"]
        for prior, actual, missing in ((source_before, source_after, Q_MISSING), (target_before, target_after, LOST)):
            need(len(prior["actual"]) == 16 and len(actual["actual"]) == 14
                 and all(w in prior["actual"] and w not in actual["actual"] and w in actual["paid_cut"]
                         and w not in actual["paid_cut_with_Q"] for w in missing), "The independent signed table fails")
    exact.canonical_cli(tuple(tables["source_after"]["D"]["source"]["tables"]["actual"]))
    exact.canonical_cli(tuple(tables["use_after"]["D"]["target"]["tables"]["actual"]), slot=2)
    source_d = item["control"]["source"]["omit_lower_witnesses"]
    source_j = item["control"]["J"]["source"]["founder"]["raw_source_signs"]
    target_d = item["loss"]["actual_witnesses"]
    target_j = item["J_loss"]["J_raw_signs"]
    chosen = {
        "source_after": ((Q, Q_MISSING), {row["reading_word"]: row["actual_state_hex"] for row in source_d},
                         {row["word"]: row["witness"]["actual_state_hex"] for row in source_j}),
        "use_after": ((TARGET, LOST), {row["reading_word"]: row["actual_state_hex"] for row in target_d},
                      {row["word"]: row["restored"]["actual_state_hex"] for row in target_j}),
    }
    for phase, ((axes, signs), lower, earlier) in chosen.items():
        arms = snapshots[phase]
        need(set(lower) == set(earlier) == set(signs), "A registered omission lost a signed witness")
        witnessed[phase] = {"D": switches(arms["reference"], arms["D"], D, axes, lower),
                            "J": switches(arms["reference"], arms["J"], J, axes, earlier)}
    before, after = snapshots["use_before"], snapshots["use_after"]
    mechanism = same_input_mechanism(before["reference"].bare, after["reference"].bare, item)
    for sign, row in mechanism.items():
        expected = set(row["original_inputs"])
        for label, omitted in (("reference", None), ("D", D), ("J", J)):
            p, n = before[label], after[label]
            prior = p.paid if omitted is None else p.paid + (p.names(omitted),)
            subsequent = n.paid if omitted is None else n.paid + (n.names(omitted),)
            pre_inputs = originals(prior, p.names(TARGET), sign)
            post_inputs = originals(subsequent, n.names(TARGET), row["sibling"])
            need({hex(v) for v in pre_inputs} == expected and pre_inputs <= post_inputs,
                 "A restored paid history changes the exact intact cohort")
        row["post_cut_originals"] = {label: list(map(hex, sorted(originals(after[label].bare, TARGET, sign))))
                                     for label in ("D", "J")}
        lower, earlier = (set(row["post_cut_originals"][label]) for label in ("D", "J"))
        row["shared_post_cut_originals"] = sorted(lower & earlier)
        need(len(lower) == 6 and len(earlier) == 2 and not row["shared_post_cut_originals"],
             "The independent restoring original cohorts have changed")
    return {"seal": SEALED, "group": 6, "references": item["references"], "passed_switches": ["D", "J"],
            "unscored_switch": "M", "physical_width": width, "source_birth": SOURCE, "target_birth": USE,
            "source_axes": Q, "source_excluded": Q_MISSING, "target_axes": TARGET, "target_excluded": LOST,
            "chronology": chronology, "full_tables": tables, "fixed_physical_switches": witnessed,
            "canonical_expansions": {label: local_expansion(arm) for label, arm in after.items()},
            "intact_original_cohorts_and_mechanism": mechanism}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
