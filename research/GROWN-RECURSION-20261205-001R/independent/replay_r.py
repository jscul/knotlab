"""Independently enumerate all four-grown losses after Q's actual higher marks."""

from argparse import ArgumentParser
from collections import Counter
import json
from time import perf_counter

from grown_census import scan
from grown_controls import (complete_siblings, literal, native_gate, orientations, originals, payment_row,
                            remove, same_original_mate, signed)
from grown_inputs import ARMS, HERE, R_DESIGN, ancestry, digest, n_tape, q_tape, remember, require
from grown_census import pins


def cuts(source, stage):
    return {k: remove(stage, source["cuts"][k]) for k in ("omit_D", "bare_R", "omit_J", "fresh_null")}


def mere_return(values):
    return all(model is not None for model in values.values())


def exclusive(values):
    return all(row["exclusive"] for row in values.values())


def assess_loss(source, stage, row):
    cfg = source["configuration"]
    real, axes, lost = cuts(source, stage), row["axes"], row["words"]
    r, q = tuple(cfg["R"]), tuple(cfg["Q"])
    assert real["bare_R"] == real["fresh_null"]
    unordered_returns = {role: literal(real[role], axes, lost) for role in ("omit_D", "bare_R")}
    options = []
    r_choices = orientations(axes, lost, r, cfg["R_words"])
    for earlier in r_choices:
        aligned_q = {w: cfg["alignment"][older]["Q"] for w, older in earlier.items()}
        returned = {"bare_R": signed(real["bare_R"], axes, lost, r, earlier),
                    "omit_D": signed(real["omit_D"], axes, lost, q, aligned_q)}
        options.append({"R": earlier, "Q": aligned_q, "returns": returned,
                        "exclusive_R": exclusive(returned["bare_R"]), "exclusive_D": exclusive(returned["omit_D"])})
    r_literal, d_literal = (mere_return(unordered_returns[role]) for role in ("bare_R", "omit_D"))
    r_signed = any(opt["exclusive_R"] for opt in options)
    eligible_holders = [holder for holder, age in row["available_earlier_holders_in_knot"] if age > source["birth"]]
    return {"both_return_D": d_literal, "both_return_R": r_literal, "exclusive_R": r_signed,
            "literal_D_and_exclusive_R": d_literal and r_signed,
            "literal_D_and_R": d_literal and r_literal,
            "one_alignment_exclusive_in_both": any(opt["exclusive_R"] and opt["exclusive_D"] for opt in options),
            "literal_models": unordered_returns, "sign_orientations": options,
            "direct_post_R_holders": eligible_holders, "earlier_R_holder_retained": cfg["source_holder"] in axes}


def advance_paid(origin, events):
    reached = {}
    for label, layout in origin["paid"].items():
        roster = tuple(map(tuple, layout["roster"]))
        initial = native_gate(roster)
        def shift(values):
            return tuple(v + sum(d for pivot, d in layout["shifts"] if v >= pivot) for v in values)

        first = None if initial["passes"] else {"birth": origin["birth"], "whole_gate": initial}
        steps = []
        for event in events:
            if first:
                break
            law, pair = (shift(event[key]) for key in ("knot", "held_pair"))
            move = payment_row(roster, law, pair, event["birth"])
            steps.append(move)
            if move["passes"]:
                roster += (law,)
            else:
                first = move
        reached[label] = {"passes": first is None, "first_failure": first, "retained_actual_writes": steps,
                          "whole_roster_sha256": digest(roster), "stage": roster, "shifts": layout["shifts"],
                          "initial_gate": initial}
    return reached


def mapped(values, layout):
    return tuple(v + sum(d for pivot, d in layout["shifts"] if v >= pivot) for v in values)


def full_candidate(base, events, origin, loss, checked, stop):
    birth = loss["birth"]
    before = tuple(map(tuple, base)) + tuple(tuple(e["knot"]) for e in events[:birth - 1])
    after = before + (tuple(events[birth - 1]["knot"]),)
    raw = cuts(origin, after)
    cfg = origin["configuration"]
    r, q = tuple(cfg["R"]), tuple(cfg["Q"])
    axes, lost = loss["axes"], loss["words"]
    comparison = advance_paid(origin, events[origin["birth"]:birth])
    records = []
    for alignment in checked["sign_orientations"]:
        if not (alignment["exclusive_R"] and alignment["exclusive_D"]):
            continue
        cut_j = signed(raw["omit_J"], axes, lost, q, alignment["Q"])
        for h in checked["direct_post_R_holders"]:
            siblings = complete_siblings(before, after, axes, lost, h)
            older_mate = same_original_mate(before, after, raw["bare_R"], axes, lost, r, alignment["R"], cfg["source_holder"], h)
            matched = {}
            for label in ("fresh_true", "fresh_null", "bare_R", "omit_D", "omit_J"):
                arm = comparison[label]
                if not arm["passes"]:
                    matched[label] = {"passed_paid_chronology": False, "exact": False}
                    continue
                is_q_route = label in ("omit_D", "omit_J")
                earlier, path = (q, alignment["Q"]) if is_q_route else (r, alignment["R"])
                if label == "fresh_true":
                    kept = literal(arm["stage"], mapped(axes, arm), lost)
                    matched[label] = {"lost_words": kept, "exact": not any(x is not None for x in kept.values())}
                else:
                    observations = signed(arm["stage"], mapped(axes, arm), lost, mapped(earlier, arm), path)
                    matched[label] = {"returns": observations, "exact": exclusive(observations)}
            if comparison["fresh_null"]["passes"]:
                private = comparison["fresh_null"]
                for w in lost:
                    literal_orig = originals(raw["bare_R"], pins(axes, w))
                    framed_orig = originals(private["stage"], pins(mapped(axes, private), w))
                    require(literal_orig.keys() == framed_orig.keys(), "The paid neutral changes originals in the literal higher omission")
            tests = {"introducing_cut_signed": exclusive(cut_j), "complete_siblings": all(v["passes"] for v in siblings.values()),
                     "source_mate_on_fixed_originals": all(v["passes"] for v in older_mate.values()),
                     "paid_chronology_and_signed_controls": all(v["passes"] for v in comparison.values())
                     and all(v["exact"] for v in matched.values())}
            records.append({"holder": h, "alignment": alignment, "signed_introducing_cut": cut_j, "siblings": siblings,
                            "fixed_originals": older_mate, "paid_matched_controls": matched, "tests": tests,
                            "passes": all(tests.values())})
    return {"roles": records, "past_Q_payment_audit": stop.get("historical_payers") if stop else None,
            "prefix_paid_comparisons": comparison, "passes": any(r["passes"] for r in records)}


def score(base, events, origin, refs, *, stop=None, direct=False):
    result = scan(base, events, digest, start=origin["birth"], exact_direct=direct)
    if direct:
        return result
    all_births = tuple(map(tuple, base)) + tuple(tuple(e["knot"]) for e in events)
    totals, findings = {}, []
    for kind, rows in result["losses"].items():
        tally = Counter()
        for row in rows:
            checked = assess_loss(origin, all_births[:len(base) + row["birth"]], row)
            row["necessary_returns"] = checked
            tally.update({k: checked[k] for k in ("both_return_D", "both_return_R", "exclusive_R", "literal_D_and_exclusive_R",
                                                "literal_D_and_R", "one_alignment_exclusive_in_both")})
            if kind == "older_16_to_14" and checked["direct_post_R_holders"] and checked["one_alignment_exclusive_in_both"]:
                strength = full_candidate(base, events, origin, row, checked, stop)
                row["direct_parent_role_checks"] = strength
                if strength["passes"]:
                    findings.append({"birth": row["birth"], "axes": row["axes"], "knot": row["actual"]["knot"]})
        totals[kind] = dict(tally)
    return result | {"references": refs, "designated_lower": origin["configuration"]["D"], "higher_mark": origin["marker"],
                     "return_counts": totals, "full_direct_findings": findings,
                     **({"Q_historical_payments": stop["historical_payers"]} if stop is not None else {})}


def calibration():
    before = perf_counter()
    rows = []
    for replicate in range(1, 8):
        base, events, origin, refs = n_tape(replicate)
        measured = score(base, events, origin, refs)
        if replicate == 7:
            direct = score(base, events, origin, refs, direct=True)
            require(direct["scanning"]["stage_digests"] == measured["scanning"]["stage_digests"],
                    "The model-cover and every-word exact chronological read disagree in N")
            measured["every_word_comparison"] = direct["scanning"]
        rows.append(measured | {"replicate": replicate})
    assess = summarize(rows)
    require(assess["accepted_after_mark"] == 110 and assess["losses"]["older_16_to_14"]["all"] == 45
            and assess["losses"]["same_birth_14"]["all"] == 9 and assess["losses"]["older_16_to_14"]["all_grown_knot"] == 7
            and assess["cuts"]["older_16_to_14"]["both_return_D"] == 0,
            "The independent forward census does not reproduce N's registered archived comparison")
    return {"archived_N": rows, "totals": assess, "new_draws": 0}, {"elapsed_s": perf_counter() - before}


def summarize(rows):
    losses, cuts_total = {}, {}
    for result in rows:
        for dest, key in ((losses, "counts"), (cuts_total, "return_counts")):
            for kind, tally in result.get(key, {}).items():
                dest.setdefault(kind, Counter()).update(tally)
    return {"arms": len(rows), "arms_with_R": sum("higher_mark" in r for r in rows),
            "accepted_after_mark": sum(r.get("accepted_observed", 0) for r in rows),
            "losses": losses, "cuts": cuts_total, "complete_direct_rows": sum(len(r.get("full_direct_findings", ())) for r in rows)}


def audit(q_seal, science):
    ancestry(R_DESIGN, q_seal, science)
    # Both sealed producer and independent checkpoints are inputs to the comparison;
    # the physical reading itself uses only Q's terminal real tapes.
    rows = []
    for group in range(8):
        for arm in ARMS:
            base, events, origin, stop, refs = q_tape(q_seal, group, arm)
            result = score(base, events, origin, refs, stop=stop) if origin else {"references": refs, "post_R_stages": 0}
            rows.append({"group": group, "arm": arm} | result)
    ordered = sorted((loss["birth"], row["group"], ARMS.index(row["arm"]), loss["axes"])
                     for row in rows for loss in row.get("losses", {}).get("older_16_to_14", ()))
    return {"R_design": R_DESIGN, "producer_science": science, "Q_input": q_seal, "ledger": rows,
            "ordered_older_losses": [{"birth": b, "group": i, "arm": ARMS[a], "axes": axes} for b, i, a, axes in ordered],
            "totals": summarize(rows), "new_draws": 0}


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--calibrate", action="store_true")
    mode.add_argument("--q-seal")
    p.add_argument("--science-seal")
    args = p.parse_args()
    if args.calibrate:
        data, timing = calibration()
        name = "calibration.json.gz"
    else:
        require(args.science_seal, "The full Q cohort and R producer release are required")
        started = perf_counter()
        data = audit(args.q_seal, args.science_seal)
        timing = {"elapsed_s": perf_counter() - started}
        name = "result.json.gz"
    print(json.dumps({"receipt": remember(HERE, name, data, timing), "timing": timing, "totals": data["totals"]}, separators=(",", ":")))
