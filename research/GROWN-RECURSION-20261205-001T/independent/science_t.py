"""Independent signed and paid replay of the sealed continuation through birth 69."""

import gzip
from hashlib import sha256
from itertools import combinations, product
import json
import os
from pathlib import Path
import resource
from subprocess import check_output
import sys
from time import perf_counter

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = "GROWN-RECURSION-20261205-001"
TAPE = "2f408aaa45ff4d3339aab9d3ac81edd0c0194f96"
N_SEAL = "1b50a4bae295536cea01290699c7a4bde2aaefbd"
L_SEAL = "be77c53e887ec501e3e1d933c138d3fc07120c51"
LATER = (28, 32, 35, 45)
EARLIER = (28, 29, 32, 35)
LOST = ("0000", "1111")
ANCESTORS = ("0100", "1011")
M, MARK, KNOWN, STOP = 54, 58, 60, 69
ORIGINALS = tuple(range(27))
ORIGINAL_MASK = (1 << len(ORIGINALS)) - 1
WORDS = tuple(f"{i:04b}" for i in range(16))
sys.path.insert(0, str(ROOT / "research/PROSPECTIVE-LOWER-REUSE-20261205-001/independent"))

from paid370 import gate
from relations370 import clauses, digest, require, word


def equal(a, b, context):
    require(json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True), f"The independent check disagrees on {context}")


def artifact(letter, family, relative):
    identifier = PARENT + letter
    return f"artifacts/{identifier}/{identifier}-E001_{family}/{relative}"


def read(revision, path):
    blob = check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)
    return json.loads(gzip.decompress(blob) if path.endswith(".gz") else blob), {"commit": revision, "path": path, "sha256": sha256(blob).hexdigest()}


def knots(raw):
    return tuple(map(tuple, raw))


def width(stage):
    return 1 + max(map(max, stage))


def pairs_in(stage):
    result = {}
    for i, law in enumerate(stage):
        for pair in combinations(law, 2):
            result.setdefault(pair, []).append(i)
    return result


def pins(axes, signs):
    return [v + 1 if bit == "1" else -v - 1 for v, bit in zip(axes, signs, strict=True)]


def sat(stage):
    return Minisat22(bootstrap_with=clauses(stage))


def state_of(solver):
    return sum(1 << (v - 1) for v in solver.get_model() if v > 0)


def fits(state, stage):
    return all(len({state >> v & 1 for v in law}) == 2 for law in stage)


def table(stage, axes):
    with sat(stage) as board:
        return {v: state_of(board) for v in WORDS if board.solve(assumptions=pins(axes, v))}


def cohort(stage, units):
    with sat(stage) as board:
        found = {}
        while board.solve(assumptions=units):
            state = state_of(board)
            u = state & ORIGINAL_MASK
            require(u not in found and fits(state, stage), "Projected all-original blocking failed")
            found[u] = state
            board.add_clause([-b for b in pins(ORIGINALS, word(state, ORIGINALS))])
        return found


def reverse(sign, slot):
    return sign[:slot] + ("1" if sign[slot] == "0" else "0") + sign[slot + 1:]


def literal(stage, cuts):
    return tuple(law for i, law in enumerate(stage) if i not in cuts)


def layout_names(items, shifts):
    return tuple(v + sum(offset for threshold, offset in shifts if v >= threshold) for v in items)


def checked_append(stage, law, payer):
    require(tuple(sorted(set(law))) == law and len(law) == 3 and law not in stage and max(law) <= width(stage)
            and tuple(sorted(set(payer))) == payer and len(payer) == 2 and set(payer) < set(law), "A registered comparison spelling is malformed")
    inventory = pairs_in(stage)
    aliases = tuple(p for p in combinations(law, 2) if p in inventory)
    donors = [{"held_pair": p, "third": next(v for v in law if v not in p),
               "donors": [{"index": i, "knot": stage[i]} for i in inventory[p]]} for p in aliases]
    report = {"before_sha256": digest(stage), "law": law, "payer": payer, "aliases": aliases,
              "donors": inventory.get(payer, ()), "alias_provenance": donors}
    if payer not in inventory:
        return stage, report | {"passes": False, "reason": "actual_payer_unavailable"}
    after = stage + (law,)
    check = gate(after)
    return (after if check["passes"] else stage), report | {"passes": check["passes"], "reason": None if check["passes"] else "whole_gate",
                                                          "independent_gate_sha256": digest(check)}


def check_layout(stage, real, cuts, shifts, private):
    hidden = {v: (origin, change) for v, origin, change in private}
    names = tuple(range(width(real)))
    back = dict(zip(layout_names(names, shifts), names, strict=True))
    require(not back.keys() & hidden.keys() and set(back) | set(hidden) == {v for law in stage for v in law}, "A private name aliases a retained real distinction")
    recorded = tuple(law for law in stage if not any(v in hidden for v in law))
    equal(recorded, [layout_names(law, shifts) for law in literal(real, cuts)], "all retained real laws in their written chronology")
    count = 0
    for law in stage:
        if not any(v in hidden for v in law):
            continue
        formula = tuple(hidden[v] if v in hidden else (back[v], 0) for v in law)
        readout = sorted({v for v, _ in formula})
        for bits in product((0, 1), repeat=len(readout)):
            values = dict(zip(readout, bits, strict=True))
            require(len({values[v] ^ flip for v, flip in formula}) == 2, "The private construction cannot lift an arbitrary existing real state")
            count += 1
    return count


def marks_source(base, births, events):
    n = len(base)
    require(n == 32 and base[11] == (4, 12, 23) and births[7] == (12, 24, 28) and births[M - 1] == (23, 28, 35)
            and births[55] == (35, 36, 45) and births[MARK - 1] == (29, 35, 45), "The fixed lower, founder, or two earlier selected writes changed")
    cuts = {"physical": (), "omit_D": (11,), "omit_J": (n + 7,), "omit_54": (n + M - 1,), "fresh_true_54": (),
            "fresh_null_54": (n + M - 1,), "omit_58": (n + MARK - 1,), "fresh_true_58": (), "fresh_null_58": (n + MARK - 1,)}
    routes = {"omit_D": EARLIER, "omit_J": EARLIER, "omit_54": EARLIER, "omit_58": LATER}
    neutral = {"fresh_null_54": "omit_54", "fresh_null_58": "omit_58"}
    reference_rules = {"omit_J": (((28, 1),), ((28, 12, 1),), {8: (((12, 24, 28), (12, 24)), ((12, 28, 29), (12, 28)))})}
    blocked = set(EARLIER) | set(base[11]) | set(births[7]) | set(births[M - 1])
    comparisons = {}
    for age, protected in ((M, blocked), (MARK, blocked | set(LATER) | set(births[MARK - 1]))):
        at = base + births[:age - 1]
        options = tuple(p for p in sorted(pairs_in(at)) if max(p) < len(ORIGINALS) and protected.isdisjoint(p))
        a, b = options[0]
        require((a, b) == (0, 9), "The frozen fresh-pair arm does not use its first eligible anchor")
        p, q = width(at), width(at) + 1
        third = events[age - 1]["third"]
        inserts = (((a, b, p), (a, b)), ((a, p, q), (a, p)))
        imitate = ((third, p, q), (p, q))
        rules = ((p, 2),), ((p, a, 1), (q, third, 1))
        reference_rules[f"fresh_true_{age}"] = (*rules, {age: inserts})
        reference_rules[f"fresh_null_{age}"] = (*rules, {age: inserts + (imitate,)})
        comparisons[age] = {"anchor": (a, b), "prepared": inserts, "fresh_null_write": imitate, "eligible_anchors": len(options), "private_names": (p, q)}
    return cuts, routes, neutral, reference_rules, comparisons


def prepare(base, births, events, cuts, rules):
    layouts, checked = {}, {}
    for role, omitted in cuts.items():
        stage = literal(base, omitted)
        initial = gate(stage)
        require(initial["passes"], f"The earlier {role} starting layer fails its unconditioned gate")
        shifts, private, insert_at = rules.get(role, ((), (), {}))
        writes, checkpoints = [], {}
        for age, (law, event) in enumerate(zip(births[:MARK], events[:MARK], strict=True), 1):
            forms = tuple((inserted, payer, "private") for inserted, payer in insert_at.get(age, ()))
            if len(base) + age - 1 not in omitted:
                forms += ((layout_names(law, shifts), layout_names(event["held_pair"], shifts), "real"),)
            for name, paid, mode in forms:
                stage, checked_step = checked_append(stage, name, paid)
                require(checked_step["passes"], f"The historical paid {role} failed at {age}")
                writes.append((age, mode, name, paid, checked_step["donors"]))
            if age in (M, MARK):
                checkpoints[age] = stage
        lift_rows = check_layout(stage, base + births[:MARK], omitted, shifts, private)
        layouts[role] = {"stage": stage, "shifts": shifts, "private": private, "checkpoints": checkpoints, "failure": None}
        checked[role] = {"whole_gates": 1 + len(writes), "initial": digest(literal(base, omitted)), "terminal": digest(stage),
                         "written_payments": writes, "universal_private_truth_rows": lift_rows}
    return layouts, checked


def restore(stage, target, sign, ancestor=None, expected=None):
    target_pins = pins(target, sign)
    states = cohort(stage, target_pins)
    exact = bool(states)
    if ancestor is not None:
        with sat(stage) as board:
            exact = exact and expected is not None and all(not board.solve(assumptions=target_pins + [-v]) for v in pins(ancestor, expected))
    return states, exact


def signed_at_58(layouts, base, births, cuts, neutral):
    before54, after54 = base + births[:M - 1], base + births[:M]
    before58, after58 = base + births[:MARK - 1], base + births[:MARK]
    physical = {}
    for age, pre, post, axes, off in ((M, before54, after54, EARLIER, ANCESTORS), (MARK, before58, after58, LATER, LOST)):
        earlier, later = table(pre, axes), table(post, axes)
        require(len(earlier) == 16 and len(later) == 14 and set(earlier) - set(later) == set(off), "A prior freely drawn mark has a different truth table")
        require(all(len({s[:i] + s[i + 1:] for s in later}) == 8 for i in range(4)), "An earlier four-name mark fails canonical erasure")
        physical[age] = {"before": sorted(earlier), "after": sorted(later), "loss": off}
    for role in ("omit_D", "omit_J", "omit_54", "fresh_null_54"):
        arm = layouts[role]
        require(len(table(arm["checkpoints"][M], layout_names(EARLIER, arm["shifts"]))) == 16, "The corresponding comparison does not restore the earlier reading")
    sign_rows = {}
    for s, old in zip(LOST, ANCESTORS, strict=True):
        pre = cohort(before58, pins(LATER, s))
        opposite = cohort(after58, pins(LATER, reverse(s, 3)))
        mate_set = cohort(after58, pins(LATER, reverse(s, 0)))
        report = {"originals_before": sorted(pre), "same_original_reversed_45_siblings": sorted(pre.keys() & opposite.keys()), "roles": {}}
        for role, arm in layouts.items():
            bare = literal(after58, cuts[role])
            inherited = neutral.get(role, role)
            expected = s if inherited == "omit_58" else old
            axis = LATER if inherited == "omit_58" else EARLIER
            is_cut = inherited in {"omit_D", "omit_J", "omit_54", "omit_58"}
            raw, exact = restore(bare, LATER, s, axis, expected)
            paid, checked = restore(arm["stage"], layout_names(LATER, arm["shifts"]), s, layout_names(axis, arm["shifts"]), expected)
            require(bool(raw) == is_cut and raw.keys() == paid.keys() and exact == checked == is_cut,
                    "A planted or bare cut differs on exact old sign or complete original supports")
            record = {"expected_ancestor": expected if is_cut else None, "complete_originals": sorted(raw), "exclusive": exact}
            if inherited == "omit_54":
                mates = raw.keys() & mate_set.keys()
                record["fixed_45_same_original_reverses_28"] = sorted(mates)
                record["mate_examples"] = {hex(u): [hex(raw[u]), hex(mate_set[u])] for u in sorted(mates)[:1]}
            if raw:
                u = min(raw)
                record["signed_example"] = {"original": hex(u), "real": hex(raw[u]), "paid": hex(paid[u])}
            report["roles"][role] = record
        sign_rows[s] = report
    return physical, sign_rows


def reconstructed_inputs():
    end_l, old_l = read(L_SEAL, artifact("L", "free_marks", "sources/group-5.json.gz"))
    prior, old_n = read(N_SEAL, artifact("N", "strict", "suffixes/rep-7/physical.json.gz"))
    next_t, sealed_t = read(TAPE, artifact("T", "continue", "physical.json.gz"))
    signatures, sealed_signed = read(TAPE, artifact("T", "continue", "readings.json.gz"))
    aggregate, sealed_summary = read(TAPE, artifact("T", "continue", "summary.json"))
    earlier = end_l["origin"]
    require(earlier["birth"] == next_t["birth_offset"] == prior["birth_offset"] == 49
            and end_l["group"] == 5 and next_t["terminal_absolute_birth"] == STOP and prior["terminal_absolute_birth"] == KNOWN
            and next_t["predecessor_rng_reused"] and next_t["resumed_from_sha256"] == digest(prior)
            and prior["seed"] == next_t["seed"] and next_t["starting_accepted_position"] == KNOWN - 49,
            "The native continuation aliases a different N stream or pre-accepted cursor")
    base = knots(earlier["base"])
    history = knots(earlier["births"]) + knots(next_t["births"])
    events = tuple(earlier["events"] + next_t["absolute_accepted_events"])
    require(len(history) == len(events) == STOP and base + history[:49] == knots(earlier["stage"])
            and digest(base + history[:49]) == prior["whole_source_stage"] == next_t["whole_source_stage"],
            "The ordered reference before the original N seed differs")
    for key in ("raw", "accepted_events", "absolute_accepted_events", "births"):
        equal(next_t[key][:len(prior[key])], prior[key], f"exact immutable N prefix for {key}")
    require(next_t["first_new_raw_draw"] == len(prior["raw"]) + 1 and next_t["predecessor_raw_cursor"] == len(prior["raw"])
            and next_t["raw_sha256"] == digest(next_t["raw"]) and next_t["stage_sha256"] == digest(base + history), "An independent fixed source digest disagrees")
    current = base
    for age, (law, event) in enumerate(zip(history, events, strict=True), 1):
        raw = end_l["raw_through_R"] if age <= 49 else next_t["raw"]
        number = age if age <= 49 else age - 49
        signature = raw[event["raw_draw"] - 1]
        equal(signature[:6], (event["raw_draw"], number, event["held_pair"], event["third"], law, "accepted"), "absolute scientific age binds the original raw pair and third")
        require(tuple(event["held_pair"]) in pairs_in(current) and law not in current and event["birth"] == age, "A physical source payer is absent or belongs to another age")
        current += (law,)
        equal(event["stage_sha256"], digest(current), "each real accepted prefix checksum")
    return base, history, events, prior, next_t, signatures, aggregate, (old_l, old_n, sealed_t, sealed_signed, sealed_summary)


def open_partials(stage, cuts, routes, shown):
    report = {}
    for slot in range(4):
        comp = shown[str(slot)]
        retained = LATER[:slot] + LATER[slot + 1:]
        equal(retained, comp["names"], "only the retired slot is removed from the necessary source pins")
        failures, own = [], {}
        for s, ref in zip(LOST, ANCESTORS, strict=True):
            needed = s[:slot] + s[slot + 1:]
            checks = {}
            for role, ancestors in routes.items():
                older = s if role == "omit_58" else ref
                unit = pins(retained, needed) + pins(ancestors, older)
                roster = literal(stage, cuts[role])
                with sat(roster) as board:
                    witness = state_of(board) if board.solve(assumptions=unit) else None
                saved = comp["witnesses"][s][role]
                require((saved is None) == (witness is None), "A necessary signed path was certified unavailable while it admits a model")
                if saved is not None:
                    exact = int(saved, 16)
                    require(fits(exact, roster) and word(exact, retained) == needed and word(exact, ancestors) == older,
                            "A claimed source-path witness violates the raw cut or a kept value")
                    checks[role] = hex(witness)
                else:
                    failures.append({"role": role, "source_word": s, "ancestor_word": older})
                    checks[role] = None
            own[s] = checks
        equal(sorted(failures, key=lambda x: (x["role"], x["source_word"])),
              sorted(comp["blocked"], key=lambda x: (x["role"], x["source_word"])), "all extinct paths on this slot")
        report[slot] = {"retained_axes": retained, "blocked": failures, "witnesses": own}
    return report


def fixed_mates_at_use(after, cut, axes, lost, slot, moving, ancestor_axes, old):
    """For an erased older holder, reverse both it and the new holder on the same input."""
    if moving in axes:
        units = pins(axes, reverse(lost, axes.index(moving)))
        behavior = "incoming_holder_retained"
    else:
        old_slot = ancestor_axes.index(moving)
        reversed_old = "1" if old[old_slot] == "0" else "0"
        units = pins(axes, reverse(lost, slot)) + pins((moving,), reversed_old)
        behavior = "old_and_incoming_holders_both_reverse"
    opposite = cohort(after, units)
    return {"rule": behavior, "same_complete_original_mates": sorted(cut.keys() & opposite.keys())}


def candidate_controls(before, after, axes, new_losses, slot, cuts, routes):
    results = {}
    for lost in new_losses:
        aligned = next((s for s in LOST if all(s[i] == lost[i] for i in range(4) if i != slot)), None)
        pre = cohort(before, pins(axes, lost))
        siblings = cohort(after, pins(axes, reverse(lost, slot)))
        signed = {"aligned": aligned, "all_originals": sorted(pre), "same_original_siblings": sorted(pre.keys() & siblings.keys()), "restoration": {}}
        for role, ancestor in routes.items():
            expect = aligned if role == "omit_58" or aligned is None else ANCESTORS[LOST.index(aligned)]
            projected, exact = restore(literal(after, cuts[role]), axes, lost, ancestor, expect)
            signed["restoration"][role] = {"expected": expect, "exclusive": exact, "returned_originals": sorted(projected)}
            if role in ("omit_54", "omit_58") and expect is not None:
                moving = 28 if role == "omit_54" else 45
                aligned_returns = cohort(literal(after, cuts[role]), pins(axes, lost) + pins(ancestor, expect))
                signed["restoration"][role]["fixed_original_mates"] = fixed_mates_at_use(after, aligned_returns, axes, lost, slot, moving, ancestor, expect)
        results[lost] = signed
    return results


def reconstruct_panels(before, after, law, age, born, cuts, routes):
    direct = []
    for h in sorted(set(born) & set(law)):
        require(born[h] < age, "An incoming candidate is offered on its own fresh introduction")
        for slot in range(4):
            axes = LATER[:slot] + (h,) + LATER[slot + 1:]
            earlier, later = table(before, axes), table(after, axes)
            require(later.keys() <= earlier.keys(), "An old-name projection gains a word by appending")
            losses = sorted(earlier.keys() - later.keys())
            row = {"holder": h, "holder_birth": born[h], "slot": slot, "axes": axes, "words": losses, "withdrawn_name": LATER[slot],
                   "before_mask": sum(1 << int(s, 2) for s in earlier), "after_mask": sum(1 << int(s, 2) for s in later),
                   "retained_ancestral_holders": [v for v in (28, 45) if v in axes]}
            exact = len(earlier) == 16 and len(later) == 14 and losses[0].translate(str.maketrans("01", "10")) == losses[1]
            proof = candidate_controls(before, after, axes, losses, slot, cuts, routes) if exact else None
            direct.append((row, proof))
    return direct


def after_mark(base, births, events, cuts, routes, layouts, readings):
    stage = base + births[:MARK]
    first_stop, born, all_steps, first_blocked_slot = None, {}, [], {}
    start = open_partials(stage, cuts, routes, readings["source_status"])
    require(all(not result["blocked"] for result in start.values()), "The 58 source starts with an already closed attempted slot")
    for age, published in enumerate(readings["steps"], MARK + 1):
        law, event = births[age - 1], events[age - 1]
        after = stage + (law,)
        payer = tuple(event["held_pair"])
        equal((published["birth"], published["knot"], published["payer"], published["raw_draw"], published["third"]),
              (age, law, payer, event["raw_draw"], event["third"]), "each prospectively scored actual spelling")
        payments, failures = {}, {}
        for role, arm in layouts.items():
            after_paid, checked = checked_append(arm["stage"], layout_names(law, arm["shifts"]), layout_names(payer, arm["shifts"]))
            issued = published["arms"][role]
            equal((issued["passes"], issued["before_sha256"], issued["mapped_drawn"], issued["mapped_knot"], issued["aliases"]),
                  (checked["passes"], checked["before_sha256"], checked["payer"], checked["law"], checked["alias_provenance"]),
                  "all held-pair donors and whole-stage decisions on this paid comparison")
            payments[role] = checked
            if checked["passes"]:
                arm["stage"] = after_paid
                checked["universal_lift_truth_rows"] = check_layout(after_paid, after, cuts[role], arm["shifts"], arm["private"])
            else:
                arm["failure"] = age
                require(issued["reason"] == checked["reason"], "The scientific observer gives a different first causal obstruction")
                failures[role] = checked
        require(payments["physical"]["passes"] and layouts["physical"]["stage"] == after, "A recorded accepted knot fails the independent gate")
        openings = open_partials(after, cuts, routes, published["source_signs_by_slot"])
        for slot, conditions in openings.items():
            if conditions["blocked"]:
                first_blocked_slot.setdefault(slot, age)
        direct = reconstruct_panels(stage, after, law, age, born, cuts, routes)
        equal(published["panels"], [r for r, _ in direct], "all four ordered exact four-name projections of every previously born reused name")
        if max(law) == width(stage):
            born[max(law)] = age
        if failures or all(p["blocked"] for p in openings.values()):
            require(first_stop is None and age == STOP, "The bounded scientific trace continued past its first permanent signed/payment failure")
            first_stop = {"age": age, "physical_law": law, "actual_payer": payer, "failed_arms": failures,
                          "active_old_sign_slots": [s for s, p in openings.items() if not p["blocked"]]}
        all_steps.append({"birth": age, "knot": law, "actual_payer": payer, "raw_draw": event["raw_draw"],
                          "payments": payments, "open_partials": openings, "panels": direct})
        stage = after
    require(first_stop is not None and len(all_steps) == STOP - MARK and not readings["losses"]
            and not any(proof for step in all_steps for _, proof in step["panels"]), "An exact later loss exists or the recorded stop was not independently seen")
    require(not first_blocked_slot and not readings["first_lost_slot"], "A slot lost the required signed ancestry before chronological payment failed")
    return stage, all_steps, start, first_stop


def main():
    t0 = perf_counter()
    resource.setrlimit(resource.RLIMIT_AS, (3 * 1024**3, 3 * 1024**3))
    os.sched_setaffinity(0, {max(os.sched_getaffinity(0))})
    base, births, events, prior, tape, readings, summary, references = reconstructed_inputs()
    cuts, routes, neutral, inserts, forks = marks_source(base, births, events)
    equal(cuts, readings["cuts"], "the physical cut indices and all matched neutral roles")
    equal(sorted(cuts), sorted(readings["required_roles"]), "the nine required retained histories")
    equal(digest(base + births[:MARK]), readings["prior_origin_sha256"], "the exact prospective source state before replaying 59 and 60")
    layouts, source_payments = prepare(base, births, events, cuts, inserts)
    source_tables, signs = signed_at_58(layouts, base, births, cuts, neutral)
    for row in signs.values():
        equal({role: len(row["roles"][role]["complete_originals"]) for role in ("omit_54", "omit_D", "omit_J")},
              {"omit_54": 96, "omit_D": 25, "omit_J": 240}, "the exact historical source cohorts on the three earlier literal omissions")
    end, steps, source_live, stop = after_mark(base, births, events, cuts, routes, layouts, readings)
    require(digest(end) == tape["stage_sha256"] == readings["stage_sha256"] and summary["decision"]["birth"] == stop["age"] == STOP
            and summary["decision"]["status"] == "irreversible" and summary["new_raw_offers"] == len(tape["raw"]) - len(prior["raw"]) == 39
            and summary["additional_accepted_births"] == STOP - KNOWN == 9 and summary["actual_exact_losses"] == 0,
            "The acceptance and raw offer limits or terminal scientific verdict disagree")
    equal(sorted(stop["failed_arms"]), sorted(summary["decision"]["first_paid_failure"]["arms"]), "both unavailable 58 omission controls")
    require(stop["failed_arms"].keys() == {"omit_58", "fresh_null_58"} and stop["actual_payer"] == (29, 35)
            and all(not x["aliases"] for x in stop["failed_arms"].values()), "The failed payer has an alternate spelling in one omitted history")
    payer_origins = [i - len(base) + 1 for i in pairs_in(end[:-1])[stop["actual_payer"]]]
    equal(payer_origins, [58], "the first and only actual physical payer source")
    report = {"bound_science": TAPE, "references": references, "source": {"paid_chronologies": source_payments, "forks": forks,
                 "words": source_tables, "complete_original_cohorts": signs, "all_slots_live_at_58": source_live},
              "known_accepted_from_archived_N": [59, 60], "new_accepted_births": list(range(61, 70)), "new_raw_offers": 39, "exact_receiving_losses": 0,
              "accepted_paid_and_signed_steps": steps, "first_irreversible": stop | {"sole_physical_payer_birth": payer_origins[0]},
              "calculation": "MiniSat22 for independent pinned and projected tables; independent exact whole-gate library for native steps",
              "additional_draws_generated": 0}
    payload = gzip.compress((json.dumps(report, separators=(",", ":")) + "\n").encode(), mtime=0)
    dest = HERE / "science_referee_t.json.gz"
    dest.write_bytes(payload)
    print(json.dumps({"receipt": str(dest), "sha256": sha256(payload).hexdigest(), "whole_gates_through_58": sum(r["whole_gates"] for r in source_payments.values()),
                      "paid_accepts_after_58": sum(p["passes"] for row in steps for p in row["payments"].values()),
                      "direct_used_ages": [r["birth"] for r in steps if r["panels"]], "first_failed_age": STOP,
                      "seconds": round(perf_counter() - t0, 3)}, sort_keys=True))


if __name__ == "__main__":
    main()
