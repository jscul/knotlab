"""Independently enroll and score two chronological four-grown marks on actual tapes."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "research/GROWN-RECURSION-20261205-001R/independent"))
from grown_census import pins, scan
from grown_controls import (complete_siblings, continue_matched, introducing_match, literal, literal_payment,
                            local_match, orientations, originals, read_map, remove, same_original_mate, signed)
from grown_inputs import ARMS, S_DESIGN, ancestry, digest, n_tape, q_tape, remember, require


def each_sign(rows):
    return bool(rows) and all(v["exclusive"] for v in rows.values())


def at(stage, base_size, birth):
    return stage[:base_size + birth]


def early_mark(stage, base, row):
    now = at(stage, len(base), row["birth"])
    axes, lost = row["axes"], row["words"]
    supported = []
    for i, knot in enumerate(base):
        older_cut = remove(now, (i,))
        both_signs = literal(older_cut, axes, lost)
        if all(v is not None for v in both_signs.values()):
            supported.append({"index": i, "knot": knot, "models": both_signs})
    holders = row["available_earlier_holders_in_knot"]
    report = {"birth": row["birth"], "axes": axes, "words": lost, "actual": row["actual"],
              "available_earlier_holders": holders, "bases_tested": len(base), "literal_returning_lowers": supported}
    report["prefix_receipt_sha256"] = digest(report)
    return report


def strict_later(earlier, current):
    new = set(current["axes"]) - set(earlier["axes"])
    require(len(new) == 1 and len(set(current["axes"]) & set(earlier["axes"])) == 3,
            "The recorded source-use comparison replaces another number of distinctions")
    replacement, = new
    retired, = set(earlier["axes"]) - set(current["axes"])
    born = current["introductions"][replacement]
    if born <= earlier["birth"] or replacement not in current["actual"]["knot"]:
        return None
    return {"incoming": replacement, "incoming_birth": born, "retired": retired}


def retained_translations(fork, stage_by_role, rows, axes, additions, ancestor, mapping):
    p, _ = fork["private"]
    seen = {}
    for role, record in stage_by_role.items():
        if not record["passes"]:
            seen[role] = {"passes": False}
            continue
        stage = record["stage"]
        a = read_map(axes, p, 2)
        r = read_map(ancestor, p, 2)
        if role == "true":
            loss = literal(stage, a, rows)
            seen[role] = {"passes": all(x is None for x in loss.values()), "literal_return": loss}
        else:
            matched = signed(stage, a, rows, r, mapping)
            cohorts = {}
            for w in rows:
                neutral = originals(stage, pins(a, w))
                literal_originals = originals(additions, pins(axes, w))
                require(neutral.keys() == literal_originals.keys(), "The paid neutral changes the full original inputs of the literal first-mark cut")
                cohorts[w] = {"count": len(neutral), "all_complete_original_inputs": [hex(v) for v in sorted(neutral)]}
            seen[role] = {"passes": each_sign(matched), "signed": matched, "literal_original_comparison": cohorts}
    return seen


def signed_full(stage, base, events, first, later, lower, orientation, incoming):
    n = len(base)
    e, b = first["birth"], later["birth"]
    old, new = at(stage, n, e), at(stage, n, b)
    old_pre, new_pre = old[:-1], new[:-1]
    earlier_axes, earlier_lost = first["axes"], first["words"]
    axes, missing = later["axes"], later["words"]
    remove_lower = remove(new, (lower["index"],))
    earlier_index = n + e - 1
    remove_earlier = remove(new, (earlier_index,))
    literal_d = literal_payment(base, events[:b], lower_index=lower["index"], allow_alternates_before=e)
    literal_e = literal_payment(base, events[:b], birth_cut=e)
    later_siblings = complete_siblings(new_pre, new, axes, missing, incoming)
    role_results = []
    for holder, introduced in first["available_earlier_holders"]:
        introduct_index = n + introduced - 1
        bare_intro_old = remove(old, (introduct_index,))
        bare_intro_new = remove(new, (introduct_index,))
        early_when_omit_j = literal(bare_intro_old, earlier_axes, earlier_lost)
        later_when_omit_j = signed(bare_intro_new, axes, missing, earlier_axes, orientation)
        cohorts = {w: len(originals(bare_intro_old, pins(earlier_axes, w))) for w in earlier_lost}
        j_raw = literal_payment(base, events[:b], birth_cut=introduced)
        j_match = introducing_match(base, events[:b], introduced, holder)
        if j_match["passes"]:
            mapped_axes, mapped_early = (read_map(v, holder, 1) for v in (axes, earlier_axes))
            j_sign = signed(j_match["stage"], mapped_axes, missing, mapped_early, orientation)
            early_matched = j_match["stage"][:len(old) + 1]
            for w in earlier_lost:
                found = originals(early_matched, pins(mapped_early, w))
                raw = originals(bare_intro_old, pins(earlier_axes, w))
                require(found.keys() == raw.keys(), "The paid introducing source differs from its literal projection on complete originals")
            for w in missing:
                found = originals(j_match["stage"], pins(mapped_axes, w))
                raw = originals(bare_intro_new, pins(axes, w))
                require(found.keys() == raw.keys(), "The paid introducing and literal cuts differ on complete return inputs")
        else:
            j_sign = None
        source_siblings = complete_siblings(old_pre, old, earlier_axes, earlier_lost, holder)
        fixed = {label: same_original_mate(new_pre, new, cut, axes, missing, earlier_axes, orientation, holder, incoming)
                 for label, cut in (("omit_earlier", remove_earlier), ("omit_lower", remove_lower), ("omit_introducing", bare_intro_new))}
        disjoint = set(earlier_axes) | set(first["actual"]["knot"]) | set(lower["knot"]) | set(events[introduced - 1]["knot"])
        fork = local_match(old_pre, events[e - 1], disjoint)
        fresh = continue_matched(fork, events[e:b], literal_e) if fork["passes"] else None
        if fresh is not None:
            paired_sources = retained_translations(fork, fresh, missing, axes, remove_earlier, earlier_axes, orientation)
            p = fork["private"][0]
            source_true = literal(fork["true_stage"], read_map(earlier_axes, p, 2), earlier_lost)
            source_null = literal(fork["neutral_stage"], read_map(earlier_axes, p, 2), earlier_lost)
            require(all(x is None for x in source_true.values()) and all(x is not None for x in source_null.values()),
                    "The matched earlier source does not both retain and remove its registered two signatures")
        else:
            paired_sources, source_true, source_null = None, None, None
        tests = {"source_original_siblings": all(v["passes"] for v in source_siblings.values()),
                 "later_original_siblings": all(v["passes"] for v in later_siblings.values()),
                 "first_mark_same_original_mates": all(v["passes"] for v in fixed["omit_earlier"].values()),
                 "literal_introducing_return_at_both_marks": all(v is not None for v in early_when_omit_j.values()) and each_sign(later_when_omit_j),
                 "paid_introducing_and_signed_projection": bool(j_sign and each_sign(j_sign) and j_match["passes"]
                                                                and j_raw["first_whole_stage_failure"] is None),
                 "separately_paid_lower_and_earlier": literal_d["passes"] and literal_e["passes"],
                 "local_matched_true_neutral": paired_sources is not None and all(o["passes"] for o in paired_sources.values())}
        role_results.append({"holder": holder, "introduction": introduced, "earlier_exact_siblings": source_siblings,
                             "fixed_same_original_mates": fixed, "literal_J_source_return": early_when_omit_j,
                             "literal_J_later_return": later_when_omit_j, "literal_J_source_original_totals": cohorts,
                             "bare_J_payment_diagnostic": j_raw, "registered_J_two_write_payment": j_match,
                             "matched_local_earlier": fork, "continued_private_arms": fresh,
                             "local_true_signs_at_first": source_true, "local_neutral_signs_at_first": source_null,
                             "matched_signed_at_later": paired_sources,
                             "registered_J_signed_at_later": j_sign, "controls": tests, "passes": all(tests.values())})
    exact_cohorts = {}
    for w in missing:
        bare_first = originals(remove_earlier, pins(axes, w))
        bare_lower = originals(remove_lower, pins(axes, w))
        lower_first = originals(remove(old, (lower["index"],)), pins(earlier_axes, orientation[w]))
        exact_cohorts[w] = {"earlier_cut": [hex(v) for v in sorted(bare_first)], "lower_cut": [hex(v) for v in sorted(bare_lower)],
                            "lower_source_cut": [hex(v) for v in sorted(lower_first)],
                            "intersection": [hex(v) for v in sorted(bare_first.keys() & bare_lower.keys())]}
    return {"past_actual_lower_payments": literal_d, "past_actual_earlier_payments": literal_e,
            "later_exact_siblings": later_siblings,
            "same_original_cohorts": exact_cohorts, "roles": role_results, "passes": any(r["passes"] for r in role_results)}


def compare(stage, base, events, first, later, roles):
    n, b, e = len(base), later["birth"], first["birth"]
    now = at(stage, n, b)
    earlier_removed = remove(now, (n + e - 1,))
    axes, missing, prior_axes = later["axes"], later["words"], first["axes"]
    literal_previous = literal(earlier_removed, axes, missing)
    row = {"earlier_birth": e, "earlier_axes": prior_axes, "earlier_prefix_receipt_sha256": first["prefix_receipt_sha256"],
           "later_birth": b, "later_axes": axes, "later_words": missing, "later_actual": later["actual"],
           "transition": roles, "literal_previous": literal_previous, "shared_lower_tests": [], "complete": []}
    for lower in first["literal_returning_lowers"]:
        erased_lower = remove(now, (lower["index"],))
        literal_same_lower = literal(erased_lower, axes, missing)
        examined = {"lower": lower, "literal_same_lower_at_later": literal_same_lower, "oriented": []}
        row["shared_lower_tests"].append(examined)
        if None in literal_same_lower.values() or None in literal_previous.values():
            continue
        for orient in orientations(axes, missing, prior_axes, first["words"]):
            returns = {"omit_earlier": signed(earlier_removed, axes, missing, prior_axes, orient),
                       "omit_same_lower": signed(erased_lower, axes, missing, prior_axes, orient)}
            addressed = {"orientation": orient, "signed": returns, "signed_both": all(each_sign(side) for side in returns.values())}
            examined["oriented"].append(addressed)
            if addressed["signed_both"] and first["available_earlier_holders"]:
                paid = signed_full(stage, base, events, first, later, lower, orient, roles["incoming"])
                addressed["all_controls"] = paid
                for holder in paid["roles"]:
                    if holder["passes"]:
                        row["complete"].append({"holder": holder["holder"], "lower_index": lower["index"], "orientation": orient})
    return row


def one(base, events, refs, *, first_counted_birth=0, stop_on_first=True):
    table = scan(base, events, digest, start=first_counted_birth)
    real = tuple(map(tuple, base)) + tuple(tuple(e["knot"]) for e in events)
    held_marks = defaultdict(list)
    register, structure, found = [], [], None
    totals = Counter()
    losses = sorted(table["losses"]["older_16_to_14"], key=lambda r: (r["birth"], r["axes"]))
    for loss in losses:
        as_later = {}
        for survivors in combinations(loss["axes"], 3):
            for first in held_marks[survivors]:
                if first["birth"] < loss["birth"] and first["axes"] != loss["axes"]:
                    as_later[first["birth"], first["axes"]] = first
        ties = []
        for earlier in (as_later[k] for k in sorted(as_later)):
            transition = strict_later(earlier, loss)
            if not transition:
                continue
            looked = compare(real, base, events, earlier, loss, transition)
            structure.append(looked)
            totals.update(structural_pairs=1, earlier_mark_omission_literal=None not in looked["literal_previous"].values(),
                          shared_lower_options=len(looked["shared_lower_tests"]))
            for option in looked["shared_lower_tests"]:
                totals["literal_same_lower_at_both"] += None not in option["literal_same_lower_at_later"].values()
                both = None not in looked["literal_previous"].values() and None not in option["literal_same_lower_at_later"].values()
                totals["literal_earlier_and_same_lower"] += both
                totals["signed_earlier_and_same_lower"] += any(o["signed_both"] for o in option["oriented"])
            if looked["complete"]:
                totals["complete_roles"] += len(looked["complete"])
                ties.extend({"earlier_birth": earlier["birth"], "earlier_axes": earlier["axes"], "result": candidate}
                            for candidate in looked["complete"])
        if ties and found is None:
            tied = sorted(ties, key=lambda r: (r["result"]["holder"], r["earlier_birth"], r["earlier_axes"], r["result"]["lower_index"]))
            found = tied[0] | {"later_birth": loss["birth"], "later_axes": loss["axes"],
                               "all_tied_roles": [row["result"] for row in tied]}
        newly_observed = early_mark(real, base, loss)
        register.append(newly_observed)
        totals.update(older_losses_examined=1, earlier_role_count=len(newly_observed["available_earlier_holders"]),
                      lower_deletions_tested=len(base), literal_lower_options_at_first_mark=len(newly_observed["literal_returning_lowers"]),
                      earlier_readings_with_lower=bool(newly_observed["literal_returning_lowers"]))
        if newly_observed["available_earlier_holders"]:
            for sub in combinations(newly_observed["axes"], 3):
                held_marks[sub].append(newly_observed)
        if found and stop_on_first:
            break
    return {"prefix": table, "references": refs, "enrollment": register, "structural_pairs": structure, "totals": totals,
            "first_complete": found, "signed_examined_through_birth": found["later_birth"] if found and stop_on_first else len(events)}


def calibration():
    base, events, _, refs = n_tape(7)
    measured = one(base, events, refs, first_counted_birth=49, stop_on_first=False)
    target = next(row for row in measured["structural_pairs"] if row["earlier_birth"] == 54 and row["later_birth"] == 58
                  and row["earlier_axes"] == (28, 29, 32, 35) and row["later_axes"] == (28, 32, 35, 45))
    good = next(option for option in target["shared_lower_tests"] if tuple(option["lower"]["knot"]) == (4, 12, 23))
    filled = next(o["all_controls"] for o in good["oriented"] if o["signed_both"])
    roles = {r["holder"]: r for r in filled["roles"]}
    require(set(roles) == {28, 35} and roles[28]["introduction"] == 8 and roles[35]["introduction"] == 29
            and roles[28]["bare_J_payment_diagnostic"]["first_missing_actual_payer"]["birth"] == 48
            and roles[28]["registered_J_two_write_payment"]["passes"], "The historical control changes the known literal failure or paid introducing construction")
    require(all(r["before_count"] == r["after_count"] == 609 for r in filled["later_exact_siblings"].values()),
            "The historical later complete-original cohort has changed")
    return {"replicate": 7, "archived_only": True, "new_draws": 0, "all_roles": measured,
            "named_pair": {"lower": good["lower"], "earlier_birth": 54, "later_birth": 58,
                           "roles": {k: r["controls"] | {"passes": r["passes"]} for k, r in roles.items()}}}


def audit(q_seal, science):
    ancestry(S_DESIGN, q_seal, science)
    all_rows, totals = [], Counter()
    first = None
    ordered = [(group, arm) for group in range(2, 8) for arm in ARMS]
    for group, arm in ordered:
        base, events, _, _, refs = q_tape(q_seal, group, arm, need_receiving=False)
        measured = one(base, events, refs) if base else {"prefix": None, "first_complete": None, "totals": {}, "references": refs}
        all_rows.append({"group": group, "arm": arm} | measured)
        totals.update(measured["totals"])
        if measured["first_complete"]:
            first = {"group": group, "arm": arm} | measured["first_complete"]
            break
    return {"design": S_DESIGN, "Q_input": q_seal, "producer_science": science, "ordered_arms": ordered,
            "examined_arms": len(all_rows), "unexamined_after_stop": ordered[len(all_rows):], "results": all_rows,
            "first_complete": first, "totals": totals, "new_draws": 0}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--calibrate", action="store_true")
    mode.add_argument("--q-seal")
    parser.add_argument("--science-seal")
    opts = parser.parse_args()
    started = perf_counter()
    if opts.calibrate:
        findings = calibration()
        short = findings["named_pair"]
        name = "calibration_registered.json.gz"
    else:
        require(opts.science_seal, "The full Q cohort and S producer release are required")
        findings = audit(opts.q_seal, opts.science_seal)
        short = {k: findings[k] for k in ("examined_arms", "totals", "first_complete")}
        name = "result.json.gz"
    timing = {"elapsed_s": perf_counter() - started}
    print(json.dumps({"receipt": remember(HERE, name, findings, timing), "timing": timing, "summary": short}, separators=(",", ":")))
