"""Independent Glucose replay of the fixed smaller-endpoint comparison."""

from itertools import product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
B371 = ROOT / "research/PAID-AND-DEEP-REUSE-20261205-001/independent"
sys.path.append(str(B371))

from audit_later import read_selected_source
from audit_readings import check_loss, later_readings
from chronology370 import names, native_pairs
from control_fixture import synthetic_gate
from paid370 import gate
from relations370 import Project, blocked, digest, mask, obeys, read_at, require, word


def rename(axis, founder):
    return tuple(v + (v >= founder) for v in axis)


def omit_intro(base, births, intro):
    return base + births[:intro - 1] + births[intro:]


def lift(physical, founder, smaller):
    below = (1 << founder) - 1
    return (physical & below) | ((physical & ~below) << 1) | (((physical >> smaller & 1) ^ 1) << founder)


def restrict(private, founder):
    below = (1 << founder) - 1
    return (private & below) | ((private >> (founder + 1)) << founder)


def taken_step(prior, law, chosen, *, gate_check=gate):
    found = names(prior)
    fresh = set(law) - found
    sound = len(found) == max(found) + 1 and fresh <= {len(found)} and law not in prior and set(chosen) < set(law)
    require(sound and tuple(sorted(set(law))) == law and len(law) == 3, "An attempted comparison write is not a native old or next-fresh offer")
    donors = [i for i, older in enumerate(prior) if set(chosen) < set(older)]
    before = digest(prior)
    event = {"law": law, "payer": chosen, "donors": donors, "before_sha256": before}
    if not donors:
        return event | {"passes": False, "reason": "drawn_pair_unavailable"}
    checked = gate_check(prior + (law,))
    return event | {"passes": checked["passes"], "gate": checked,
                    "reason": None if checked["passes"] else "required_word_absent"}


def project_roster(physical_cut, paid, founder, a, sponsors):
    r = founder
    require(tuple(k for k in paid if r in k) == sponsors
            and tuple(k for k in paid if r not in k) == tuple(rename(k, founder) for k in physical_cut),
            "The two-write comparison alters a physical knot beyond the single literal J omission")
    b, = set(sponsors[0]) - {a, r}
    signatures = []
    for signs in product((0, 1), repeat=3):
        raw = sum(t << v for t, v in zip(signs, (a, b, founder), strict=True))
        extension = lift(raw, founder, a)
        require(restrict(extension, founder) == raw and obeys(extension, tuple(map(mask, sponsors))),
                "The constructive one-name lift changes a real bit or violates an inserted knot")
        signatures.append({"real_a_b_g": "".join(map(str, signs)), "private_r": extension >> r & 1})
    return signatures


def paid_introduction(base, births, payers, intro, *, record_steps=True):
    """Use the smaller drawn endpoint and require the exact drawn pair at each retained write."""
    require(len(births) == len(payers) and 1 <= intro <= len(births), "Introduction falls outside the independently released history")
    a, b = payers[intro - 1]
    j = births[intro - 1]
    founder, = set(j) - {a, b}
    pre = base + births[:intro - 1]
    require(a < b and founder == len(names(pre)) and founder not in names(pre) and (a, b) in native_pairs(pre),
            "Registered J is not the physical introduction of the next fresh distinction on its drawn pair")
    mapped = founder + 1
    sponsors = (j, (a, founder, mapped))
    current = pre
    steps = []
    program = [(intro, "private", sponsors[0], (a, b)), (intro, "real_J_neutral", sponsors[1], (a, founder))]
    program.extend((age, "retained", rename(physical, founder), rename(drawn, founder))
                   for age, (physical, drawn) in enumerate(zip(births[intro:], payers[intro:], strict=True), intro + 1))
    for age, role, law, pair in program:
        row = taken_step(current, law, pair) | {"birth": age, "role": role}
        if record_steps:
            steps.append(row)
        if not row["passes"]:
            return {"passes": False, "first_failure": row, "steps": steps, "founder": founder, "smaller": a,
                    "sponsor_laws": sponsors, "physical_births_supplied": len(births)}
        current += (law,)
    raw = omit_intro(base, births, intro)
    exact = project_roster(raw, current, founder, a, sponsors)
    return {"passes": True, "first_failure": None, "steps": steps, "founder": founder, "smaller": a, "sponsor_laws": sponsors,
            "physical_births_supplied": len(births), "paid_roster": current, "bare_J_omission_roster": raw, "universal_lift": exact}


def matched_stage(real, raw_cut, paid, J, g, a, q, forbidden, measured):
    """Check full physical/paid tables and reinstatements on one stage with the same real identities."""
    restored = paid + (rename(J, g),)
    rosters = {"intact": (real, (), measured), "cut": (raw_cut, (), measured),
               "paid_omit_J": (paid, (), rename(measured, g)), "paid_with_J": (restored, (), rename(measured, g)),
               "cut_and_Q": (raw_cut, blocked(q, forbidden), measured),
               "paid_with_Q": (paid, blocked(rename(q, g), forbidden), rename(measured, g))}
    tables = {}
    for key, (stage, extra, axes) in rosters.items():
        with Project(stage, extra) as solver:
            tables[key] = solver.table(axes)
    for left, right in (("intact", "paid_with_J"), ("cut", "paid_omit_J"), ("cut_and_Q", "paid_with_Q")):
        require(list(tables[left]) == list(tables[right]), "The paid J projection differs from its exact corresponding signed truth table")
    for value, raw in tables["cut"].items():
        moved = lift(raw, g, a)
        require(restrict(moved, g) == raw and obeys(moved, tuple(map(mask, paid))) and word(moved, rename(measured, g)) == value,
                "The complete physical cut state changes under the fixed universal lift")
    return {name: list(table) for name, table in tables.items()}


def strict_J_case(base, births, payers, source, loss, compared):
    age, axes = loss["birth"], loss["axes"]
    require(compared["passes"] and compared["physical_births_supplied"] == age == len(births),
            "The matched J control must pass at every retained prefix through the target")
    intro = source["prior_introduction"]["birth"]
    J = births[intro - 1]
    mapped, a = compared["founder"], compared["smaller"]
    physical = base + births
    cut = compared["bare_J_omission_roster"]
    paid = compared["paid_roster"]
    pay = payers[-1]
    require(pay in native_pairs(physical[:-1]) and rename(pay, mapped) in native_pairs(paid[:-1]),
            "Actual N does not retain its exact drawn payer in the fixed neutral comparison")
    q, missing = source["axes"], source["forbidden"]
    panels = {}
    for label, observed in (("target", axes), ("source", q)):
        panels[label] = {"before": matched_stage(physical[:-1], cut[:-1], paid[:-1], J, mapped, a, q, missing, observed),
                         "after": matched_stage(physical, cut, paid, J, mapped, a, q, missing, observed)}
    signed = {}
    for value, raw in loss["signed_cuts"]["omit_J"]["signed"].items():
        real = int(raw["any_witness"], 16)
        private = lift(real, mapped, a)
        allowed = [hex(p) for p in (private, private ^ (1 << mapped)) if obeys(p, tuple(map(mask, paid)))]
        require(hex(private) in allowed and all(obeys(int(p, 16), tuple(map(mask, paid))) for p in allowed)
                and all(restrict(int(p, 16), mapped) == real and not obeys(int(p, 16), (mask(rename(J, mapped)),)) for p in allowed)
                and word(real, q) in missing and word(real, axes) == value,
                "A signed complete-state extension does not switch when the literal introducing knot is restored")
        signed[value] = {"complete_real": hex(real), "all_exact_paid_extensions": allowed, "extensions_with_J_reinstated": []}
    return {"actual_common_pair_in_J_comparison": pay, "complete_matched_tables": panels, "both_signed_J_switches": signed}


def calibrate():
    """Use the published retrospective case and a separate small gate counterexample."""
    planted_base = ((0, 1, 2),)
    planted_births = ((0, 1, 3), (1, 2, 3))
    legal = all(not synthetic_gate(planted_base + planted_births[:i]) for i in range(3))
    require(legal, "The synthetic actual sequence fails its unconditioned gate")
    gate_failure = paid_introduction(planted_base, planted_births, ((0, 1), (1, 2)), 1)
    payer_failure = paid_introduction(planted_base, planted_births, ((0, 1), (1, 3)), 1)
    missed = synthetic_gate(planted_base + ((0, 1, 3), (0, 3, 4), (1, 2, 4)))
    require(gate_failure["first_failure"]["reason"] == "required_word_absent" and gate_failure["first_failure"]["payer"] == (1, 2)
            and payer_failure["first_failure"]["reason"] == "drawn_pair_unavailable"
            and {r["word"] for r in missed if r["names"] == (0, 2, 3)} == {"010", "101"},
            "The synthetic counterexamples conflate actual payer availability with the whole-stage gate")
    family = "artifacts/PAID-AND-DEEP-REUSE-20261205-001/PAID-AND-DEEP-REUSE-20261205-001-E001_two_arms"
    enrollment_seal = "3ff6930aca9081dce3c02046c24b0a9a065f8067"
    terminal_seal = "c2b08e02c07b3114dd287c3e85d60734d93c67c6"
    enrolled = read_at(enrollment_seal, f"{family}/enrollment/deep-7.json")
    growth = read_at(terminal_seal, f"{family}/later/deep-7.json")
    source = read_selected_source(enrolled)
    age, axes, sign = 101, (1, 8, 9, 35), "0101"
    slot = 3
    selected = read_at(enrollment_seal, f"{family}/source-control/deep-7.json.gz")
    base = tuple(map(tuple, selected["source"]["base"]))
    b = tuple(map(tuple, growth["births"][:age]))
    pairs = tuple(tuple(row["held_pair"]) for row in growth["accepted_events"][:age])
    require(b[11] == (10, 20, 28) and b[25] == (9, 24, 28) and b[-1] == (4, 33, 60),
            "The known historical calibration changes its underlying birth tape")
    with Project(base + b[:-1]) as before, Project(base + b) as after:
        panel = {"axes": axes, "slot": slot, "holder": axes[slot], "before": list(before.table(axes)), "after": list(after.table(axes))}
    measured = check_loss(base, b, age, source, panel, sign)
    require(measured["raw_strict_and_same_input"] and measured["new_canonical_16_to_14"] and measured["all_survive_on_both_signs"]
            and not measured["holder_in_actual_offer"], "The earlier paid result no longer discriminates direct from indirect reuse")
    replay = paid_introduction(base, b, pairs, 12)
    exact = strict_J_case(base, b, pairs, source, measured, replay)
    require(exact["actual_common_pair_in_J_comparison"] == (4, 33)
            and all(row["inputs_before"] == row["surviving_inputs"] == 5 for row in measured["exact_input_cohorts"].values()),
            "The new checker fails the sealed historical actual-payer result")
    nearby = later_readings(base, b[:29], source)
    miss, = (w for w in nearby["all_losses"] if w["birth"] == 29 and w["axes"] == (1, 30, 9, 22))
    require(miss["holder_in_actual_offer"] and all(c["both_restore"] and not c["only_via_old_relation"] for c in miss["signed_cuts"].values()),
            "The archival direct negative bypass must survive reinstatement of the source exclusions")
    return {"synthetic_payer_fails_before_gate": payer_failure["first_failure"], "synthetic_gate_fails_with_exact_drawn_pair_held": gate_failure["first_failure"],
            "all_synthetic_missing_words": missed, "archived_seals": [enrollment_seal, terminal_seal],
            "archived_birth": age, "archived_introducing_birth": 12, "archived_legal_private_and_retained_steps": len(replay["steps"]),
            "archived_raw": measured, "archived_paid": exact, "archived_direct_bypass_result": miss}


if __name__ == "__main__":
    receipt = calibrate()
    (HERE / "calibration.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"Both synthetic failure modes checked. {receipt['archived_legal_private_and_retained_steps']} legal comparison steps on the archived replay.")
