"""Join only the independently verified sealed J histories and their opportunity totals."""

from collections import Counter
from fractions import Fraction
import gzip
from hashlib import sha256
import json

from inputs400 import ARTIFACT, GROUPS, HERE, equal, require, save, sealed


LOWER = "da460c2d9ee8286ef9a3f38826939674cb9eb4f8"
UPPER = "a60f12fef512fb645a2182d53ef657e3d030c4ff"


def own(name):
    data = (HERE / name).read_bytes()
    receipt = json.loads(gzip.decompress(data))
    return receipt["evidence"], {"path": name, "sha256": sha256(data).hexdigest(), "timing": receipt["timing"]}


def rates(rows):
    totals, counts = Counter(), Counter()
    first_opportunity, first_absorbing = None, None
    for b, row in rows.items():
        age = int(b)
        item = row["certificate"]
        if item["qualified"]:
            status = "qualified_spellings_available"
            if first_opportunity is None:
                first_opportunity = {"before_birth": age, "exact_raw_mass": item["raw_mass"], "actual_accepted": row["actual"],
                                     "raw_draw": row["raw_draw"], "qualified_spellings": item["qualified"]}
        elif item["certified_empty"]:
            causes = item["certified_empty"]
            status = "irreparable_past_payment" if causes.get("past_unpayable_roles") else "literal_ancestral_sign_closed"
            if first_absorbing is None:
                first_absorbing = {"before_birth": age, **causes}
        elif not item["born"]:
            status = "no_eligible_holder_yet"
        elif item["raw"]:
            status = "pure_signed_but_all_spellings_refused"
        else:
            status = "no_exact_signed_spelling_on_this_stage"
        if closure := item["certified_empty"]:
            counts["irreparable_past_payment"] += bool(closure.get("past_unpayable_roles"))
            counts["literal_sign_closed"] += bool(closure.get("closed_literal_signs"))
        totals[status] += 1
    return {"reached_stage_classes": dict(totals), "overlapping_irreversible_obstructions": dict(counts),
            "first_opportunity": first_opportunity, "first_absorbing_obstruction": first_absorbing}


def source_controls(received):
    if received is None:
        return None
    return {"mark": received["mark"], "Q": received["Q"], "Q_words": received["Q_words"],
            "D_route": received["D_route"], "earlier_aliases": received["pre_R_aliases"], "anchors": received["preparation"]["anchors"],
            "paid_layouts": len(received["layouts"]), "signs": {
                sign: {k: row[k] for k in ("before_originals", "complete_original_siblings", "restored_originals")}
                for sign, row in received["complete_original_paid_controls"].items()}}


def collect():
    lower, enroll_ref = own("lower_replay.json.gz")
    require(lower["selected"] == 8 and lower["historical_lower_rosters"] == 219, "Lower enrollment adjudication is incomplete")
    calibration, cal_ref = own("menu_calibration.json.gz")
    require(calibration["new_draws"] == 0, "A calibration opened a study seed")
    classified, total = [], {"R": Counter(), "use": Counter()}
    exposure = {phase: {k: Fraction() for k in ("stages", "draws")} for phase in total}
    accepted, raw, formed = 0, 0, 0
    for group in GROUPS:
        audited, audit_ref = own(f"group-{group}.json.gz")
        for f, ref in audited["upper"].items():
            _, final_ref = sealed(UPPER, ref["path"])
            require(ref["sha256"] == final_ref["sha256"] and f == ref["path"].rsplit("/", 1)[-1],
                    "An earlier independently verified phase changed in the full upper seal")
        _, lower_ref = sealed(LOWER, f"{ARTIFACT}/donors/group-{group}.json")
        equal(audited["lower"], lower_ref, "the independently checked enrolled lower roster")
        formation = audited["marks"].get("M")
        received = audited["received"]
        supplemental = None
        if received is not None and "complete_original_paid_controls" not in received:
            source, supplemental = own(f"group-{group}-source.json.gz")
            equal(audited["upper"]["receiving-source.json.gz"], source["upper"]["receiving-source.json.gz"], "source original paid-control input")
            equal(received["mark"], source["received"]["mark"], "supplemental proof for the same actually selected source")
            received = source["received"]
        accepted += audited["terminal_birth"]
        raw += audited["raw"]
        formed += formation is not None
        for phase, result in audited["menu_totals"].items():
            total[phase].update({k: v for k, v in result.items() if isinstance(v, int)})
            for clock in exposure[phase]:
                exposure[phase][clock] += Fraction(*result[f"sum_exact_raw_mass_across_{clock}"])
        classified.append({"group": group, "full_audit": audit_ref, "source_controls_ref": supplemental,
                           "M": formation, "R": source_controls(received), "end": audited["terminal_birth"],
                           "stop": audited["stop"], "menus": {ph: rates(rows) for ph, rows in audited["menus"].items()},
                           "raw": audited["raw"], "accepted": audited["terminal_birth"],
                           "realized_16_to_14_receiving_panels": None if not audited["use"] else [
                               {"birth": step["birth"], "knot": step["knot"], "payer": step["payer"],
                                "panels": step["independent_complete_signed_panels"], "prior_payment_failures": step["first_failures"]}
                               for step in audited["use"]["steps"] if step["independent_complete_signed_panels"]]})
    for phase in total:
        for clock, amount in exposure[phase].items():
            total[phase][f"sum_exact_raw_mass_across_{clock}"] = (amount.numerator, amount.denominator)
    return {"authorities": {"lower": LOWER, "upper": UPPER}, "calibration": cal_ref, "lower": enroll_ref,
            "lower_attempts": lower["lower_attempts"], "single_lower_deletions": sum(g["knots"] for g in lower["groups"]),
            "groups_audited": len(classified), "M": formed, "first_R": sum(g["R"] is not None for g in classified),
            "drawn_complete_uses": total["use"]["qualified_accepts"], "total_accepted": accepted, "total_raw": raw,
            "total_caps": dict(Counter(g["stop"] for g in classified)), "phase_totals": total, "groups": classified}


if __name__ == "__main__":
    result = collect()
    report = save("adjudication.json.gz", result)
    print(json.dumps({"adjudication": report, "counts": {k: result[k] for k in ("groups_audited", "M", "first_R", "drawn_complete_uses",
                      "total_accepted", "total_raw", "phase_totals", "total_caps")}}, separators=(",", ":")), flush=True)
