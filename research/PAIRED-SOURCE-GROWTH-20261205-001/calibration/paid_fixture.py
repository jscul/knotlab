"""Replay only the archived group 6 paid comparison at birth 99."""

import argparse
import gzip
import hashlib
import importlib
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
ARCHIVE = "research/DIRECT-DEEP-REUSE-20261205-001"
ARCHIVE_SEAL = "1892d54410f291b4dda81eb3b2bc5326ce3a0267"
REPLAY = "independent_payments/paired373.py"
SAVED_REPLAY = "independent_payments/paired_source_replay.json.gz"
PAIRED, LOWER, RAW = "paired_source/receipt.json.gz", "near_99_paid/receipt.json", "near_99/replay.json"
FOUR = {
    "keep_M_K": ("actual_with_22", "intact"),
    "omit_K": ("actual_without_22", "omit_repeat"),
    "omit_M": ("omit_M_with_22", "omit_M"),
    "omit_M_K": ("omit_M_without_22", "omit_both"),
}
ARMS = (*FOUR, "omit_D", "omit_J")
SIGNS = ("0111", "1000")
WORDS = tuple(f"{value:04b}" for value in range(16))


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def sealed(path, revision=ARCHIVE_SEAL):
    return subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)


def old_replay(source):
    path = ROOT / ARCHIVE / REPLAY
    require(path.read_bytes() == source, "The archived independent checker changed")
    previous_bytecode = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(path.parent))
    try:
        runner = importlib.import_module("paired373")
        require(Path(runner.__file__).resolve() == path, "Imported a different independent checker")
        return runner.previous.encode(runner.run())
    finally:
        sys.path.pop(0)
        sys.dont_write_bytecode = previous_bytecode


def payment_summary(arm, trace, introducing_name):
    require(trace["first_failure"] is None, f"{arm} stopped before birth 99")
    introduces = arm == "omit_J"
    rows = trace["steps"] if introduces else trace["reached"]
    require([row["birth"] for row in rows] == list(range(19, 100)), f"{arm} changed the suffix clock")
    counts = dict(retained=0, passed_gate=0, fixed_payer_used=0, drawn_pair_held=0, drawn_pair_used=0)
    skipped = []
    for row in rows:
        if row.get("skips_exact_K"):
            skipped.append(row["birth"])
            continue
        if introduces:
            drawn = row["physical"]["payer"]
            actual = [v + int(v >= introducing_name) for v in drawn]
            check = row["introducing_comparison"]
            fixed = actual
        else:
            drawn = row["actual_physical_pair"]
            actual = row["mapped_actual_pair"]
            check = row["check"]
            fixed = row["original_comparison_payer"]
        chosen = check["funding"]["chosen"]
        passed = check["passes"] and check["gate"]["passes"]
        counts["retained"] += 1
        counts["passed_gate"] += passed
        counts["fixed_payer_used"] += passed and chosen == fixed
        counts["drawn_pair_held"] += actual in check["funding"]["all"]
        counts["drawn_pair_used"] += passed and chosen == actual
    require(skipped == ([22] if arm in ("omit_K", "omit_M_K") else []), f"{arm} skipped the wrong birth")
    require(len(set(counts.values())) == 1, f"{arm} changed gate or payer coverage")
    return {**counts, "skipped_births": skipped, "final_drawn_pair": drawn, "final_mapped_pair": actual}


def tables(panel, prior):
    require(panel["lawful"], "Missing paid endpoint")
    result = {}
    for phase, age in (("before", 98), ("after", 99)):
        result[str(age)] = {}
        for kind in ("Q", "target"):
            row = panel[phase][kind]
            raw, filtered = list(row["raw"]), list(row["raw_Q_reimposed"])
            require(raw == list(row["paid"]) == list(row["canonical_lifts"])
                    and filtered == list(row["paid_Q_reimposed"]), "Raw and paid words or lifts differ")
            if prior is not None:
                archived_kind = "source" if kind == "Q" else kind
                for roster in ("raw", "paid"):
                    saved = prior["panels"][str(age)][roster]
                    require(set(raw) == set(saved["free"][archived_kind])
                            and set(filtered) == set(saved["reinstate_Q"][archived_kind]), "Old paired tables disagree")
            result[str(age)][kind] = {
                "missing": [word for word in WORDS if word not in raw],
                "missing_with_Q_reimposed": [word for word in WORDS if word not in filtered],
                "complete_state_lifts_checked": len(row["canonical_lifts"]),
            }
    return result


def summarize_inputs(paid, raw):
    result = {}
    for word in SIGNS:
        receipt, static = paid["endpoint_inputs"][word], raw[word]
        before = {int(w, 16) for w in receipt["before_originals"]}
        restored = {int(row["original_hex"], 16) for row in receipt["restored"]}
        require(restored <= before and len(restored) == len(receipt["restored"]), "Invalid distinct restored originals")
        for field, archived, computed in (
            ("before", "before_target", before), ("after_same", "after_target", restored),
            ("after_sibling_on_original", "before_supporting_sibling_after", before),
            ("after_same_with_Q", "after_target_with_reimposed_Q", set()),
        ):
            record = static[archived]
            digest = sha(json.dumps(sorted(computed), separators=(",", ":")).encode("ascii"))
            require(receipt[field] == record["count"] == len(computed) and digest == record["sha256"],
                    "Raw and paid original projections differ")
        result[word] = {k: receipt[k] for k in ("before", "after_same", "after_sibling_on_original", "after_same_with_Q")}
        result[word]["paid_extensions_for_restored_complete_states"] = sum(len(r["private_extensions"]) for r in receipt["restored"])
    return result


def available(roster, offer):
    return {p: [k for k in roster if set(p) <= set(k)] for p in combinations(offer, 2)
            if any(set(p) <= set(k) for k in roster)}


def chronology_contrasts(report, summary, raw, lower):
    refs = report["refs"]
    donor = sealed(refs["donor"]["path"], "e7901c38b6db53d7c8e4b4181c33341c5aa3dd1b")
    history = sealed(refs["outcome"]["path"], "fc18fbfec51c7dc89f395eb28b792bc6d3f6120f")
    require(sha(donor) == refs["donor"]["sha256"] and sha(history) == refs["outcome"]["sha256"], "Wrong donor or history")
    base = tuple(map(tuple, json.loads(donor)["base"]))
    births = tuple(map(tuple, json.loads(history)["births"][:99]))
    index, deleted = raw["retained_D"]
    d = tuple(deleted)
    lower_roster = base[:index] + base[index + 1 :]
    require(base[index] == d, "Wrong deleted starting knot")
    missing = []
    for age, knot in enumerate(births[:17], 1):
        row = lower["chronology"][age - 1]
        cut, actual = row["lower_prefix"], row["actual"]
        options = available(lower_roster + births[:age - 1], knot)
        require(set(options) == set(map(tuple, cut["funding"]["all"])) and cut["passes"], "Wrong historical paid prefix")
        draw = tuple(actual["payer"])
        if draw not in options:
            missing.append({"birth": age, "knot": knot, "drawn_pair": draw, "only_earlier_drawn_pair_donor": d,
                            "used_alternative": cut["payer"], "alternative_donors": options[tuple(cut["payer"])]})
            require(available(base + births[:age - 1], knot)[draw] == [d], "The missing physical pair had another donor")
    require([row["birth"] for row in missing] == [15], "Wrong pre-source physical payment failure")
    chronology = raw["real_chronology_after_double_omission"]
    unpaid, = chronology["unpaid_at"]
    before20 = base + births[:17] + births[18:19]
    require(unpaid["birth"] == 20 and tuple(unpaid["knot"]) == births[19]
            and available(before20, births[19]) == {}, "The literal double omission can already pay birth 20")
    repaired = next(row for row in report["chronologies"]["omit_M_K"]["reached"] if row["birth"] == 20)
    donor, = repaired["check"]["funding"]["donors"]
    require(donor["pair"] == unpaid["drawn"] == [3, 28] and donor["laws"] == [[3, 28, 32]], "Wrong paid repair donor")
    gates = chronology["native_static_gate_check"]["prefixes_certified"]
    require(gates == 98 and not chronology["chronologically_funded"] and summary["omit_M_K"]["payment"]["drawn_pair_used"] == 80,
            "The raw/paid contrast changes")
    return {
        "raw_double_omission": {"literal_prefixes_passing_gate": gates, "chronologically_funded": False,
                                "first_unpaid_birth": unpaid["birth"], "knot": unpaid["knot"], "drawn_pair": unpaid["drawn"],
                                "other_held_pairs": [], "paid_repair_donor": donor["laws"][0]},
        "pre_source_D_erasure": {"historical_drawn_pair_absences": missing, "strict_drawn_pair_stops_at": missing[0]["birth"]},
    }


def calibrate():
    prior = {name: sealed(f"{ARCHIVE}/{name}") for name in (REPLAY, SAVED_REPLAY, PAIRED, LOWER, RAW)}
    replayed = old_replay(prior[REPLAY])
    require(replayed == gzip.decompress(prior[SAVED_REPLAY]), "The independent replay differs from its saved receipt")
    report, paired, lower, raw = map(json.loads, (replayed, gzip.decompress(prior[PAIRED]), prior[LOWER], prior[RAW]))
    summary = {}
    for arm in ARMS:
        old_pair, old_raw = FOUR.get(arm, (None, None))
        panel = report["endpoint"][arm]
        old = paired["comparisons"][old_pair] if old_pair else None
        payment = payment_summary(arm, report["chronologies"][arm], raw["retained_J"][1][-1])
        require(payment["final_drawn_pair"] == report["actual_final_pair"] == [42, 45]
                and report["actual_pair_held_and_used"][arm], "The final payer is not shared")
        summary[arm] = {"payment": payment, "tables": tables(panel, old), "restorations": panel["signed_restorations"]}
        if old is not None:
            summary[arm]["same_input_by_lost_word"] = summarize_inputs(old, raw["signed_originals"][old_raw])
    require(all(not row["Q_bypass"] for arm in summary.values() for row in arm["restorations"].values()),
            "Reinstating the two Q exclusions leaves a returned sign")
    require({a for a in summary if summary[a]["restorations"]} == {"omit_M_K", "omit_D", "omit_J"}, "Wrong restoring arms")
    return {
        "archive_seal": ARCHIVE_SEAL,
        "source_archive_sha256": {f"{ARCHIVE}/{name}": sha(value) for name, value in prior.items()},
        "exact_replay_payload_sha256": sha(replayed),
        "case": {"group": 6, "M_birth": 18, "M": report["M"], "K_birth": 22, "K": report["K"],
                 "N_birth": 99, "N": report["N"], "Q": report["source"], "reimposed_exclusions": report["old_excluded"],
                 "target": report["target"], "lost_target_words": report["lost"]},
        "arms": summary,
        "constructive_extensions": {
            "local_rows_checked": {"M_D_template": paired["private_lift"]["rows_verified"],
                                   "J_template": lower["canonical_expansions"]["J"]["complete_real_cases_checked"]},
            "signed_restoration_check": "Each saved complete real state lifts at 98 and 99. Reinstating any of its omitted knots blocks that state with all private distinctions free.",
        },
        "intact_same_input_support": report["original_support"],
        "intact_cohort_match": ["physical", "paid keep_M_K", "paid omit_J with J reinstated"],
        "single_cut_restored_originals": {word: {"omit_D": len(row["post_cut_originals"]["D"]),
                                                "omit_J": len(row["post_cut_originals"]["J"])}
                                          for word, row in lower["intact_original_cohorts_and_mechanism"].items()},
        "chronology_contrasts": chronology_contrasts(report, summary, raw, lower),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Save the compact receipt beside this script")
    args = parser.parse_args()
    started = perf_counter()
    report = calibrate()
    encoded = (json.dumps(report, indent=2, sort_keys=True) + "\n").encode("ascii")
    path = Path(__file__).with_suffix(".json")
    if path.exists():
        require(path.read_bytes() == encoded, "The compact receipt differs from its replay")
    elif args.write:
        with path.open("xb") as out:
            out.write(encoded)
    print(f"Replayed six archived paid arms in {perf_counter() - started:.2f}s. Receipt SHA-256 {sha(encoded)}.")


if __name__ == "__main__":
    main()
