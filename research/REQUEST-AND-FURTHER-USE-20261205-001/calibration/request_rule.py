"""Check request selection on published ledgers and small artificial ones."""

import argparse
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, islice, product
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
B371 = "PAID-AND-DEEP-REUSE-20261205-001"
B371_AUDIT = f"research/{B371}/independent_payments"
B371_REPLAY = "2486c76cd56ce7cf481c61092d4b61627b694ac2"
B374 = "PAIRED-SOURCE-GROWTH-20261205-001"
B374_FAMILY = f"artifacts/{B374}/{B374}-E001_free"
B374_PUBLISHED = "b0532cfeeceda5b346c14f76332eba23f3329cbe"
B374_DONORS = "89ea3155a063b30952846670e4765a7aa3dd2ad2"
B374_CONTINUATION = "55734fa180593362cf7ee8ef0c31ce4f3a72f5ad"


def require(condition, text):
    if not condition:
        raise ValueError(text)


def sealed(revision, path):
    return subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)


def read(revision, path, refs):
    raw = sealed(revision, path)
    refs[path] = {"revision": revision, "sha256": sha256(raw).hexdigest()}
    return json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw)


def donors(roster, pair):
    return [law for law in roster if pair[0] in law and pair[1] in law]


def payer_options(roster, law):
    return [pair for pair in combinations(law, 2) if donors(roster, pair)]


def request_clock(base, lower_index, m, raw, end):
    """Find the first accepted draw on an M-missing pair and record whether it is still absent."""
    real = list(map(tuple, base))
    d = real[lower_index]
    cut = real[:lower_index] + real[lower_index + 1 :]
    d_pairs = tuple(combinations(d, 2))
    require(0 < m < end and len(real) == len(set(real)), "Malformed benchmark or clock")
    age = 0
    draws, accepted, requests = [], [], []
    for ordinal, row in enumerate(raw, 1):
        draw, position, payer, third, knot, verdict, _ = row
        payer, knot = tuple(payer), tuple(knot)
        require(draw == ordinal and len(payer) == 2 and payer[0] < payer[1] and tuple(sorted((*payer, third))) == knot,
                "Disordered draw or different offered payer and knot")
        require(donors(real, payer), "The physical draw does not hold its nominated pair")
        require(verdict in ("accepted", "rejected", "repeat") and position == age + 1,
                "The proposed birth position is inconsistent")
        repeated = knot in real or len(set(knot)) < 3
        require(repeated == (verdict == "repeat"), "A repeated or degenerate knot was replayed as a new birth")
        if verdict != "accepted":
            if age >= m and payer in missing:
                draws.append({"raw_draw": draw, "offered_birth": position, "already_accepted": age, "pair": payer, "verdict": verdict})
            continue
        age += 1
        if age == m:
            before_m = {pair: donors(cut, pair) for pair in d_pairs}
        if age > m and payer in missing:
            actual = donors(cut, payer)
            alternatives = [p for p in payer_options(cut, knot) if p != payer]
            requests.append({"birth": age, "raw_draw": draw, "pair": payer, "knot": knot,
                             "literal_D_drawn_pair_donors_before": actual,
                             "literal_D_alternative_pairs_before": alternatives,
                             "drawn_pair_still_missing": not actual, "no_held_payer": not (actual or alternatives)})
        real.append(knot)
        cut.append(knot)
        accepted.append({"birth": age, "raw_draw": draw, "held_pair": payer, "knot": knot})
        if age == m:
            at_m = {pair: donors(cut, pair) for pair in d_pairs}
            missing = [pair for pair in d_pairs if not at_m[pair]]
        if age == end:
            break
    require(age == end, "The archive ends before the requested accepted prefix")
    return {"M": m, "end": end, "D": d, "before_M_pair_donors": list(before_m.items()),
            "through_M_pair_donors": list(at_m.items()), "missing_pairs_at_M": missing,
            "first_draw_on_M_missing_pair": requests[0] if requests else None,
            "first_draw_still_unheld": next((row for row in requests if row["drawn_pair_still_missing"]), None),
            "requests": requests, "ignored_raw_draws_on_M_missing_pairs": draws, "accepted": accepted}


def verify_aligned(result, events):
    projected = [{"birth": row["birth"], "raw_draw": row["raw_draw"], "held_pair": tuple(row["held_pair"]), "knot": tuple(row["knot"])}
                 for row in events[:result["end"]]]
    require(result["accepted"] == projected, "The raw draws reconstruct a different physical sequence")
    return {key: value for key, value in result.items() if key != "accepted"}


def orientations(pair, forbidden, width=27):
    for x, y in (pair, pair[::-1]):
        for c in range(width):
            if c not in forbidden and c not in pair:
                yield x, y, c


def b371_calibration(refs):
    sources = read(B371_REPLAY, f"{B371_AUDIT}/source_replay.json.gz", refs)
    later = read(B371_REPLAY, f"{B371_AUDIT}/paid_replay.json.gz", refs)
    group = next(g for g in sources["groups"] if g["arm"] == "paid" and g["group"] == 3)
    outcome = next(g for g in later["groups"] if g["group"] == 3)
    selected = group["selected"]
    source, old = selected["source"], selected["baseline"]
    donor = read(sources["donor_seal"], group["donor"]["path"], refs)
    enrollment = read(sources["enrollment_seal"], group["enrollment"]["path"], refs)
    history = read(later["outcome_seal"], outcome["later_history"]["path"], refs)
    for record in (group["donor"], group["enrollment"], outcome["later_history"]):
        require(refs[record["path"]]["sha256"] == record["sha256"], "A published B371 input differs")
    b, m, index = tuple(map(tuple, donor["base"])), source["source_birth"], source["starting_index"]
    births = tuple(map(tuple, enrollment["births"]))
    require(len(births) == m and history["births"][:m] == enrollment["births"], "The B371 formation does not bind the use")
    clock = verify_aligned(request_clock(b, index, m, history["raw"], 92), history["accepted_events"])
    pair, = clock["missing_pairs_at_M"]
    require(pair == (2, 21) and clock["first_draw_on_M_missing_pair"]["birth"] == 65
            and clock["first_draw_still_unheld"] is None, "The published B371 request boundary differs")

    d, m_law = b[index], births[-1]
    require(d == tuple(source["starting_knot"]) and m_law == tuple(source["source_knot"]), "Wrong B371 source laws")
    reduced = b[:index] + b[index + 1 :] + births[:-1]
    sponsors = tuple(map(tuple, old["sponsors"]))
    pre = {"actual": reduced + (d,) + sponsors + (m_law,),
           "omit_M": reduced + (d,) + sponsors + (tuple(old["substitute"]),),
           "omit_starting": reduced + sponsors + (m_law,)}
    forbidden = set(d) | set(m_law) | set(source["quartet"])
    recorded = group["private_attempts"][-1]["revised_trials"]
    source_choices = islice(orientations(pair, forbidden), len(recorded))
    for trial, cells in zip(recorded, source_choices, strict=True):
        x, y, c = cells
        require(cells == (trial["x"], trial["y"], trial["c"]), "The B371 ranking changes the orientation or companion")
        anchor = tuple(sorted((x, c)))
        unfunded = [arm for arm, stage in pre.items() if not donors(stage, anchor)]
        require(unfunded == trial.get("pair_unheld_in", []), "An earlier companion has different held-pair support")
        if unfunded:
            require(not trial["passes"], "An unfunded sponsor was selected")
            continue
        require(trial is recorded[-1] and trial["passes"], "Unexpected earlier gate trial in the archived fixture")

    win = selected["paid_choice"]
    x, y, c, z = (win[n] for n in ("x", "y", "c", "z"))
    one, two = map(tuple, win["laws"])
    one_pair, two_pair = map(tuple, win["required_pairs"])
    require((x, y, c, z) == (2, 21, 19, 31) and len(recorded) == 16 and recorded[-1]["passes"]
            and (one, two) == ((2, 19, 31), (2, 21, 31))
            and (one_pair, two_pair) == ((2, 19), (2, 31)), "Wrong B371 candidate or paid writes")
    checker_path = f"{B371_AUDIT}/payment_audit.py"
    source_code = sealed(B371_REPLAY, checker_path)
    require((ROOT / checker_path).read_bytes() == source_code, "The archived source gate checker changed")
    refs[checker_path] = {"revision": B371_REPLAY, "sha256": sha256(source_code).hexdigest()}
    spec = spec_from_file_location("_request_calibration_prior_gates", ROOT / checker_path)
    audit = module_from_spec(spec)
    spec.loader.exec_module(audit)
    for stage in pre.values():
        require(z == max(map(max, stage)) + 1 and audit.step(stage, one, z, one_pair)["passes"]
                and audit.step(stage + (one,), two, z + 1, two_pair)["passes"], "A saved source append fails its payer or whole gate")
    for u, v, w in product((0, 1), repeat=3):
        real = {x: u, y: v, c: w, z: 1 - u}
        require(all(len({real[name] for name in knot}) == 2 for knot in (one, two)), "The source sponsor cannot preserve a real assignment")
    require(all(not failure for failure in outcome["first_failures"].values()) and outcome["terminal_birth"] == 92,
            "An archived chronology changed its endpoint")
    first_age = clock["first_draw_on_M_missing_pair"]["birth"]
    request_steps = {arm: outcome["private_histories"][arm]["steps"][first_age - (m + 1)]["arms"]["omit_starting"]
                     for arm in ("baseline", "revised")}
    request_knot = clock["first_draw_on_M_missing_pair"]["knot"]
    border = old["private_names"][0]
    mapped = {arm: [name + offset if name >= border else name for name in request_knot]
              for arm, offset in (("baseline", 3), ("revised", 4))}
    require(all(row["passes"] and row["payer"] == list(pair) and row["offer"] == mapped[arm]
                for arm, row in request_steps.items()), "The old request changes its physical pair under renaming")
    redonation = history["accepted_events"][39]
    require(redonation["birth"] == 40 and redonation["knot"] == [2, 11, 21] and redonation["held_pair"] == [11, 21],
            "The old re-donation differs")
    return {"clock": clock, "source_choice": win, "earlier_unfunded_companions": len(recorded) - 1,
            "source_gate_passes": 6, "local_state_extensions": 8, "redonation": redonation,
            "mapped_request_knot_by_comparison": mapped, "both_paid_histories_reach": 92}


def b374_calibration(refs):
    ledger = read(B374_PUBLISHED, f"research/{B374}/birth51.json", refs)
    donor = read(B374_DONORS, f"{B374_FAMILY}/donors/group-1.json", refs)
    history = read(B374_CONTINUATION, f"{B374_FAMILY}/later/group-1.json", refs)
    b = donor["base"]
    index = b.index([2, 9, 22])
    result = verify_aligned(request_clock(b, index, 22, history["raw"], 51), history["accepted_events"])
    recorded = ledger["three_lower_pairs"]
    for pair, laws in result["before_M_pair_donors"]:
        row = recorded[",".join(map(str, pair))]
        require(laws == list(map(tuple, row["donors_with_lower_omitted_before_M"]))
                and row["physical_draws_through_N"] == [e["birth"] for e in history["accepted_events"][:51] if tuple(e["held_pair"]) == pair],
                "The published B374 payer table differs")
    found = result["first_draw_on_M_missing_pair"]
    require(result["missing_pairs_at_M"] == [(2, 22), (9, 22)] and result["first_draw_still_unheld"] == found
            and found["birth"] == 41 and found["raw_draw"] == 112 and found["no_held_payer"]
            and list(found["pair"]) == ledger["physical_payers"]["41"]["drawn_pair"], "The B374 first request or baseline payment differs")
    rejected = [r for r in history["raw"][:111] if r[2] == [9, 22]]
    require(len(rejected) == 1 and rejected[0][:2] == [33, 16] and rejected[0][5] == "rejected",
            "Incorrect earlier raw draw")
    scored = read(B374_PUBLISHED, f"research/{B374}/payment_audit/birth51_originals.json.gz", refs)
    endpoint = scored["endpoint"]
    restored = {word: row["original_inputs"] for word, row in scored["restored_original_inputs"]["omit_D"].items()}
    live = endpoint["actual_payers_at_N"]["omit_D"]["lawful"]
    require(scored["first_D_failure"]["birth"] == found["birth"] and scored["N"] == 51
            and "omit_D" in endpoint["strict_restorations"] and not live and restored == {"0010": 20, "1101": 20},
            "The published static D reading and paid prefix distinction differs")
    return {"clock": result, "earlier_rejected_raw_draw": rejected[0], "bare_D_restorations_at_51": restored,
            "baseline_D_lawful_at_51": live}


def toy_calibration():
    base = [(0, 1, 2), (0, 1, 3), (0, 3, 4), (1, 4, 5), (2, 4, 5)]
    raw = [
        (1, 1, (0, 1), 4, (0, 1, 4), "accepted", "toy"),
        (2, 2, (0, 4), 2, (0, 2, 4), "accepted", "toy"),
        (3, 3, (0, 2), 4, (0, 2, 4), "repeat", "toy"),
        (4, 3, (1, 2), 2, (1, 2, 2), "repeat", "toy"),
        (5, 3, (1, 2), 5, (1, 2, 5), "rejected", "toy"),
        (6, 3, (1, 2), 4, (1, 2, 4), "accepted", "toy"),
        (7, 4, (0, 2), 5, (0, 2, 5), "accepted", "toy"),
    ]
    result = request_clock(base, 0, 1, raw, 4)
    first, later = result["requests"]
    require(first["birth"] == 3 and first["raw_draw"] == 6 and first["pair"] == (1, 2)
            and first["drawn_pair_still_missing"] and not first["no_held_payer"]
            and first["literal_D_alternative_pairs_before"] == [(1, 4), (2, 4)], "Confused a requested payer with all funding")
    require(later["birth"] == 4 and later["pair"] == (0, 2) and not later["drawn_pair_still_missing"]
            and result["first_draw_on_M_missing_pair"] == first, "A re-donation or verdict changed the request order")
    require([r["verdict"] for r in result["ignored_raw_draws_on_M_missing_pairs"]] == ["repeat", "repeat", "rejected"],
            "Raw repeats consumed a birth")

    # Artificial comparison flags are deliberately independent of the physical draw ledger.
    funded = {(0, 2): True, (1, 2): False}
    conditional = {"bare_D_releases_both": True, "chosen_paid_prefix_live": funded[first["pair"]]}
    strict = all(conditional.values())
    require(not strict and funded[later["pair"]], "A static D switch accepted an unavailable chosen comparison")

    repeated_as_accepted = raw[:2] + [(3, 3, (0, 2), 4, (0, 2, 4), "accepted", "toy")]
    conflicting_age = raw[:2] + [(3, 4, (0, 2), 4, (0, 2, 4), "repeat", "toy")]
    refused = []
    for label, rows in (("duplicate_accepted_knot", repeated_as_accepted), ("repeat_changes_accepted_age", conflicting_age)):
        try:
            request_clock(base, 0, 1, rows, 3)
        except ValueError as exc:
            refused.append({"mutation": label, "reason": str(exc)})
    require(len(refused) == 2, "A malformed chronology passed")

    redonated_at_m = [(1, 1, (0, 4), 2, (0, 2, 4), "accepted", "toy"),
                      (2, 2, (1, 2), 4, (1, 2, 4), "accepted", "toy")]
    repaired = request_clock(base, 0, 1, redonated_at_m, 2)
    require(repaired["missing_pairs_at_M"] == [(1, 2)] and not dict(repaired["before_M_pair_donors"])[(0, 2)],
            "The M knot must be retained when computing missing pairs")
    return {"clock": result, "source_pair_redonated_at_M": (0, 2), "mutations_refused": refused,
            "bare_switch_vs_funded_prefix": {**conditional, "strict_case": strict, "later_pair_has_funded_template": True}}


def run():
    refs = {}
    return {"sources": refs, "B371_published": b371_calibration(refs), "B374_published": b374_calibration(refs),
            "synthetic_funding_ledger": toy_calibration()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Write or compare the deterministic calibration receipt")
    args = parser.parse_args()
    answer = run()
    encoded = (json.dumps(answer, sort_keys=True, indent=2) + "\n").encode("ascii")
    if args.write:
        path = Path(__file__).with_suffix(".json")
        if path.exists():
            require(path.read_bytes() == encoded, "The archived request calibration changed")
        else:
            with path.open("xb") as out:
                out.write(encoded)
    print(f"Request calibration replay SHA-256 {sha256(encoded).hexdigest()}")
