"""Reconcile the bounded B381 history, intermediate marks and later outcomes."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json

from donors381 import ARTIFACT, CODE, DESIGN, DONORS, FAMILY, path, scheduled
from records381 import GROUPS, ROOT, ancestry, check_tape, checked_inputs, digest, read_at, require, save
from source381 import first_K, first_M
from intermediate381 import Ancestry, RESTORES, ancestry_before_K, first_N
from paired_reader import cut_rosters
from relations370 import Project, blocked, literal_state, mask, obeys, word
from replay379 import native
from transfer381 import ORIGINAL_MASK, thereafter


UPPER = "dda5f50199546d17d4033184005ef63fa7b97da6"
UPPER_JOB = "e95cdac6318b7b972609596e7b79f51044a93ff6"
PHASES = {"formation": ("enrollment", 64), "repeat": ("repeat", 64),
          "intermediate": ("intermediate", 96), "transfer": ("continuation", 96)}


def plain(row):
    return json.loads(json.dumps(row))


def match_fields(issued, checked, fields, error):
    require(all(issued[k] == plain(checked[k]) for k in fields), error)


def released_groups(seal):
    from subprocess import check_output

    files = check_output(["git", "ls-tree", "-r", "--name-only", seal, "--", f"{ARTIFACT}/stops"], cwd=ROOT, text=True)
    ids = sorted(int(x.rsplit("-", 1)[-1].split(".")[0]) for x in files.splitlines())
    require(ids == list(range(len(ids))) and 0 < len(ids) <= len(GROUPS), "Released files omit an earlier group or exceed the cohort")
    return ids


def by_artifact(seal, locator):
    if seal:
        return read_at(seal, locator)
    p = ROOT / locator
    b = p.read_bytes()
    return json.loads(gzip.decompress(b) if p.suffix == ".gz" else b)


def ledger(seal, group, kind, donor, base, prior=None):
    phase, cap = PHASES[kind]
    data = by_artifact(seal, path(kind, group))
    require(data["phase"] == phase and data["authority"] == donor["authority"] and data["donor_sha256"] == digest(donor)
            and data["phase_parent_sha256"] == (digest(prior) if prior else None)
            and data["phase_start_birth"] == (prior["terminal_birth"] if prior else 0)
            and data["resumed_from_sha256"] is None, "A physical phase links to a different donor, marker or RNG state")
    births, payers, checks = check_tape(base, data, group, scheduled(group)[1], cap, prior)
    return data, births, payers, checks


def origin_M(saved, found, receipt):
    require((saved["M"] is None) == (found is None), "First-M disposition disagrees with original and paid source replay")
    require(saved["counts"].get("M_candidates", 0) == receipt["counts"]["candidates"],
            "First-M lowered-contact candidate denominator differs")
    trials = receipt["tried_in_order"]
    for issued, exactly in zip(saved["M_attempts"], trials, strict=True):
        match_fields(issued, exactly, ("birth", "Q", "Q_words", "D_index"), "An earlier source rank is skipped or changed")
        require((issued["status"] == "enrolled_M") == (exactly["status"] == "enrolled_M"),
                "An earlier M rank has a different fully funded disposition")
    if found is None:
        return
    marker = saved["M"]
    identity = {"birth": found["birth"], "knot": found["law"], "Q": found["axes"], "Q_words": found["forbidden"],
                "D_index": found["lower_index"], "J": found["prior_introduction"]["birth"], "g": found["prior_introduction"]["holder"]}
    match_fields(marker, identity, identity.keys(), "The first qualifying M, D, or J differs")
    native(found["axes"], [f"{x:04b}" for x in range(16) if f"{x:04b}" not in found["forbidden"]], 3)


def verify_request(claim, got, saved_shadows, prepared):
    require((claim is None) == (got is None), "D's first selected request differs")
    if got:
        require(claim["birth"] == got["birth"] and tuple(claim["payer"]) == got["pair"]
                and tuple(claim["knot"]) == got["law"], "The selected D shadow uses a later, repeated or rejected request")
        require(claim["both_shadows_paid_actual"] == (got["shadow_reached"] and all(
                    x.get("drew_actual", False) for x in got["selected_first_write"].values())), "The issued D trigger payment differs")
    for trial, options in zip(saved_shadows, prepared, strict=True):
        require(tuple(trial["pair"]) == options["pair"] and (trial["selection"] is None) == (options["choice"] is None),
                "The issued source-only D template availability differs")
        if options["choice"]:
            choice = options["choice"]
            require(all(trial["selection"][k] == choice[k] for k in ("x", "y", "c", "z")),
                    "The D sponsor chooses a different earlier endpoint, companion or private distinction")


def partial_K(base, births, payers, source, rooting):
    initial = source["birth"]
    paid = Ancestry(base, births[:initial], source, rooting)
    closes = {}
    for age, (law, pair) in enumerate(zip(births[initial:], payers[initial:], strict=True), initial + 1):
        paid.retain(age, law, pair)
        for cut, signs in ancestry_before_K(base, births[:age], source).items():
            if not any(signs.values()):
                closes.setdefault(cut, age)
    return {"first_requested_D_pair": paid.request, "source_D_templates": list(paid.prepared.values()), "first_Q_closures": closes,
            "registered_search_exhausted": True}


def check_model(state, roster, axes, sign):
    x = int(state, 16)
    return int(literal_state(x, roster, axes, sign), 16)


def compare_N_panel(issued, computed, base, births, source, repeated):
    p, row = computed["panel"], computed["raw"]
    ident = {"birth": computed["birth"], "knot": computed["knot"], "payer": computed["payer"], "holder": p["holder"],
             "slot": p["slot"], "axes": p["axes"], "words": p["losses"], "before_mask": 65535,
             "after_mask": sum(1 << int(w, 2) for w in p["after"]), "raw_full": row["raw_full_direct"]}
    match_fields(issued, ident, ident.keys(), "An intermediate exact reading or signed shape differs")
    before, after, axes = base + births[:-1], base + births, p["axes"]
    for signed in issued["original_supports"]:
        w = signed["word"]
        local = row["cohorts"][w]
        require(signed["before_lost"] == local["inputs_before"] and signed["after_sibling_on_same_original"] == local["surviving_inputs"]
                and signed["sibling_word"] == local["sibling"], "An exact intermediate cohort differs")
        witness = signed["example_surviving_original"]
        if witness is not None:
            a = check_model(witness["before_lost"]["actual_state_hex"], before, axes, w)
            b = check_model(witness["after_sibling"]["actual_state_hex"], after, axes, local["sibling"])
            require(not ((a ^ b) & ORIGINAL_MASK), "The issued intermediate sibling changes an original value")
    cuts = cut_rosters(base, births, len(births), source, repeated)
    for label, (raw, removed) in cuts.items():
        provided = issued["cuts"][label]
        answer = row["cuts"][label]
        require(provided["restores"] == answer["both_restore"] and provided["only_Q"] == answer["exclusive_via_Q"],
                "The signed N omissions or exclusive reimposition differ")
        for mode, extra in (("open", ()), ("Q_only", blocked(source["axes"], source["forbidden"]))):
            cells = provided["modes"][mode]
            with Project(raw, extra) as s:
                expected = s.table(axes)
            require(cells["mask"] == sum(1 << int(w, 2) for w in expected), "An issued N cut's complete allowed word set differs")
            for w, v in cells["signed"].items():
                x = check_model(v["state"], raw, axes, w)
                require(v["Q_word"] == word(x, source["axes"]) and int(v["input"], 16) == (x & ORIGINAL_MASK)
                        and {tuple(y) for y in v["violates"]} == {k for k in removed if not obeys(x, (mask(k),))}
                        and (mode != "Q_only" or v["Q_word"] not in source["forbidden"]),
                        "A claimed N cut witness fails its literal roster, full input, or reimposition")
    local_status = computed.get("status")
    require(issued["passes"] == (local_status == "enrolled_N"), "The fully qualified N stop differs")
    if local_status == "enrolled_N":
        require(issued["matched_local"]["passes"] and computed["local_fresh_pair"]["first_success"],
                "The issued N fresh pair is not lawful")


def same_exposure(issued, observed):
    pairs = {"N_births": "accepted_after_K", "N_direct_panels": "direct_panels", "N_exact": "canonical_panels",
             "N_raw_full": "raw_complete", "N_fully_paid": "paid_complete", "N_actual_payment_prefixes": "actual_payment_prefixes",
             "N_Q_live_prefixes": "Q_live_prefixes", "N_actual_payment_and_Q_live_prefixes": "actual_payment_and_Q_live_prefixes"}
    for label, key in pairs.items():
        require(issued.get(label, 0) == observed.get(key, 0), f"A reached intermediate denominator differs for {label}")


def compare_intermediate(saved, checked, born, base, births, source, repeated):
    same_exposure(saved["counts"], checked["totals"])
    require((saved["N"] is None) == (born is None), "The derived N disposition disagrees with the sealed record")
    verify_request(saved["first_D_request"], checked["first_requested_D_pair"],
                   saved["prepared_pairs"]["dispositions"], checked["prepared_at_M"])
    for issued, local in zip(saved["prefixes"], checked["prefixes"], strict=True):
        require(issued["birth"] == local["birth"], "The N source lifetime shifts a physical birth")
        if local["birth"] <= repeated["birth"]:
            continue
        require(issued["all_restoring_Q_cuts_live"] == local["all_restoring_Q_cuts_live"]
                and issued["common_actual_payment"] == local["common_actual_payment"],
                "A reported post-K permission or source closure differs on the exact accepted clock")
    require({label: row["birth"] for label, row in saved["first_Q_closures"].items()}
            == {label: row["birth"] for label, row in checked["first_Q_closure_on_literal_cuts"].items()},
            "A source-Q closure occurs at a different actual birth")
    for issued, exact in zip(saved["N_attempts"], checked["trials"], strict=True):
        compare_N_panel(issued, exact, base, births[:exact["birth"]], source, repeated)
    if born:
        p = born["panel"]
        identity = {"birth": born["birth"], "knot": born["knot"], "payer": born["payer"], "holder": p["holder"], "slot": p["slot"],
                    "axes": p["axes"], "words": p["losses"]}
        match_fields(saved["N"], identity, identity.keys(), "The sealed N marks a different ordered reading")
        return native(p["axes"], p["after"], p["slot"])
    return None


def compare_targets(issued, exact, chosen):
    require((issued["decision"] is None) == (exact["first_qualifying_transfer"] is None), "The registered transfer stop differs")
    aliases = {"post_N": "post_mark", "held_at_N": "preexisting"}
    for local, published in aliases.items():
        require(Counter(issued["by_holder_birth"][published]) == Counter(exact["counts_by_holder"][local]),
                "A reported later direct read or exact-loss denominator differs")
    for received, measured in zip(issued["losses"], exact["losses"], strict=True):
        panel = measured["panel"]
        identity = {"birth": measured["physical_birth"], "knot": measured["knot"], "payer": measured["payer"], "holder": panel["holder"],
                    "axes": panel["axes"], "slot": panel["slot"], "words": panel["losses"]}
        match_fields(received, identity, identity.keys(), "A late exact claim has a different physical birth, holder or word")
        require(received["raw_both"] == measured["all_raw"] and received["both_paid"] == measured["all_paid"],
                "An exact late claim has a different local plus older restoration status")
        for sign, row in zip(panel["losses"], received["intact_originals"], strict=True):
            computed = measured["intact"][sign]
            require(row["word"] == sign and row["cohort"] == len(computed["original_classes"]) and row["all_survive"] == computed["same_fixed_sibling_for_all"],
                    "A signed late full-original survival cohort differs")
            require(set(computed["original_classes"]) == {w["original_input"] for w in row["rows"]},
                    "Recorded late intact originals differ in identity")
    for supplied, assessed in zip(issued["source_word_return"]["prefixes"], exact["literal_source_prefixes"], strict=True):
        aliases = {("omit_51" if k == "omit_N" else k): v for k, v in assessed["available"].items()}
        match_fields(supplied, {"birth": assessed["birth"], "available": aliases}, ("birth", "available"),
                     "A literal R or Q trajectory disagrees on a signed source projection")
    if chosen:
        final = exact["first_qualifying_transfer"]
        panel = final["panel"]
        identity = {"birth": final["physical_birth"], "knot": final["knot"], "payer": final["payer"], "holder": panel["holder"],
                    "axes": panel["axes"], "slot": panel["slot"], "words": panel["losses"]}
        match_fields(chosen, identity, identity.keys(), "The issued winning transfer is not the first independent qualifying outcome")
        return native(panel["axes"], panel["after"], panel["slot"])
    return None


def audit_group(group, seal=None):
    stop_path = path("stops", group)
    stop = by_artifact(seal, stop_path)
    donor = read_at(DONORS, path("donors", group))
    require(stop["group"] == group and stop["lower_seed"] == donor["seed"] and stop["stream_seed"] == scheduled(group)[1]
            and stop["donor_seal"] == DONORS and stop["code_seal"] == UPPER_JOB,
            "The complete stop references a different frozen donor, code or physical seed")
    if donor["base"] is None:
        require(stop["stop"] == "lower_exhausted" and stop["end"] == stop["draws"] == 0 and not stop["marks"],
                "An exhausted seed has a physical future")
        return {"group": group, "stop": stop}
    base = tuple(map(tuple, donor["base"]))
    issued = by_artifact(seal, path("sources", group, compressed=True))
    result = {"group": group, "stop": stop, "clocks": {}, "recorded_source_counts": issued["counts"]}
    m, grown, payers, checks = ledger(seal, group, "formation", donor, base)
    result["clocks"]["M"] = checks
    formed, rooted, chart = first_M(base, grown, payers)
    origin_M(issued, formed, chart)
    require(m["decision"] == stop["marks"].get("M") == issued["M"], "The M phase links a different decided source")
    result["M"] = chart
    last = m
    if formed:
        k, grown, payers, checks = ledger(seal, group, "repeat", donor, base, m)
        result["clocks"]["K"] = checks
        repeated, chart = first_K(base, grown, formed)
        result["K"] = chart
        last = k
        require(k["decision"] == stop["marks"].get("K") == issued["K"] and
                (k["decision"] is None or k["decision"]["birth"] == repeated["birth"]),
                "The first repetition is not the one found by the independent exact source reads")
        if repeated:
            n, grown, payers, checks = ledger(seal, group, "intermediate", donor, base, k)
            result["clocks"]["N"] = checks
            born, comparators, checked = first_N(base, grown, payers, formed, repeated, rooted)
            result["N_K1_K3"] = compare_intermediate(issued, checked, born, base, grown, formed, repeated)
            result["N"] = checked
            last = n
            require(n["decision"] == stop["marks"].get("N") == issued["N"], "The sealed N stop links another reading")
            if born:
                terminal, grown, payers, checks = ledger(seal, group, "transfer", donor, base, n)
                last = terminal
                result["clocks"]["transfer"] = checks
                exact = thereafter(base, grown, payers, formed, repeated, born, comparators)
                later = by_artifact(seal, path("targets", group, compressed=True))
                result["transfer_K1_K3"] = compare_targets(later, exact, terminal["decision"])
                result["transfer"] = exact
        else:
            paid = partial_K(base, grown, payers, formed, rooted)
            verify_request(issued["first_D_request"], paid["first_requested_D_pair"],
                           issued["prepared_pairs"]["dispositions"], paid["source_D_templates"])
            result["no_K_source_payment"] = paid
    source_end = next(result["clocks"][tag]["absolute_births"] for tag in ("N", "K", "M") if tag in result["clocks"])
    require(issued["birth"] == source_end and stop["end"] == last["terminal_birth"] and stop["draws"] == len(last["raw"])
            and stop["stage_sha256"] == last["stage_sha256"], "A complete group stop points to a different terminal prefix")
    decision = "no_M" if "K" not in result["clocks"] else "no_K" if "N" not in result["clocks"] else (
        "no_N" if "transfer" not in result else "provisional_transfer" if result["transfer"]["first_qualifying_transfer"] else "no_transfer")
    require(decision == stop["stop"] and (stop["winner"] is not None) == (decision == "provisional_transfer"),
            "The bounded physical endpoint disagrees with the independent decision")
    result["decision"] = decision
    if seal is None:
        result["early_completed_stop_file_sha256"] = sha256((ROOT / stop_path).read_bytes()).hexdigest()
    return result


def compare_rollup(index, seal):
    from subprocess import check_output

    claimed = read_at(seal, f"{ARTIFACT}/summary.json")
    tallies, counts, detailed = Counter(), Counter(), []
    for local, given in zip(index, claimed["groups"], strict=True):
        i = local["group"]
        marks = {k: v["birth"] for k, v in local["marks"].items()}
        require((given["group"], given["marks"], given["stop"]) == (i, marks, local["result"]),
                "One group changed its prospective stop in the rollup")
        tallies.update(marks.keys())
        phase_stops = Counter({"formation_births_reached": marks.get("M", local["end"])})
        if "M" in marks:
            phase_stops["repeat_births_reached"] = marks.get("K", local["end"]) - marks["M"]
        if "K" in marks:
            phase_stops["intermediate_births_reached"] = marks.get("N", local["end"]) - marks["K"]
        dispositions = local.get("draw_dispositions", {})
        phase_stops.update(accepted=local["accepted"], offers=local["raw_draws"], refused_offers=dispositions.get("rejected", 0),
                           repeated_offers=dispositions.get("repeat", 0),
                           all_old_words_still_return=local.get("independent_N_counts", {}).get("Q_live_prefixes", 0))
        for k, n in phase_stops.items():
            require(given["conditional_coverage"].get(k, 0) == n, "The terminal rollup changes a phase or raw-draw denominator")
        counts.update(phase_stops)
        counts.update(local["upstream_counts"])
        receipt = local["receipt"]
        blob = (ROOT / f"research/{FAMILY.split('/')[0]}/independent/{receipt['file']}").read_bytes()
        require(sha256(blob).hexdigest() == receipt["sha256"], "An independent group evidence digest differs")
        evidence = json.loads(gzip.decompress(blob))
        for row in evidence.get("N", {}).get("trials", ()):
            p, r = row["panel"], row["raw"]
            z = {"group": i, "birth": row["birth"], "knot": list(row["knot"]), "payer": list(row["payer"]), "holder": p["holder"],
                 "slot": p["slot"], "axes": list(p["axes"]), "words": list(p["losses"]), "raw_full": r["raw_full_direct"],
                 "signed_originals": [[r["cohorts"][w]["inputs_before"], r["cohorts"][w]["surviving_inputs"]] for w in p["losses"]]}
            detailed.append(z)
    require(claimed["formed"] == dict.fromkeys(("M", "K", "N"), 0) | dict(tallies) and claimed["groups_reached"] == len(index)
            and Counter(claimed["counts"]) == counts, "The sealed aggregate differs from the independently replayed denominator")
    for x, y in zip(claimed["N_exact_attempts"], detailed, strict=True):
        match_fields(x, y, y.keys(), "The terminal rollup changes an independently checked exact N candidate")
    if not tallies["N"]:
        later = check_output(["git", "ls-tree", "-r", "--name-only", seal, "--", f"{ARTIFACT}/transfer", f"{ARTIFACT}/targets"],
                             cwd=ROOT, text=True)
        require(not later and claimed["winner"] is None and not claimed["final_exact_attempts"],
                "This completed no-N cohort contains a later transfer ledger")
    return {"verified": True, "marks": {k: tallies[k] for k in ("M", "K", "N")},
            "aggregate_counts": counts, "N_exact_attempts_independently_reconciled": len(detailed),
            "no_final_window_when_there_is_no_N": not tallies["N"]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seal")
    p.add_argument("--group", type=int)
    p.add_argument("--verify-receipts", action="store_true", help="reconcile the rollup using existing digest-checked independent group receipts")
    args = p.parse_args()
    checked_inputs(DESIGN, f"experiments/{FAMILY}/contract.json")
    require(args.seal is not None or args.group is not None, "Open a sealed terminal batch or an explicitly released group only")
    ancestry(DESIGN, CODE, DONORS, UPPER, UPPER_JOB, *([args.seal] if args.seal else []))
    if args.verify_receipts:
        require(args.seal is not None and args.group is None, "Select one complete seal for receipt reconciliation")
        checkpoint = json.loads((ROOT / f"research/{FAMILY.split('/')[0]}/independent/referee.json").read_text())
        require(checkpoint["science_seal"] == args.seal, "Previously written independent evidence has a different terminal seal")
        checkpoint["rollup"] = compare_rollup(checkpoint["completed_groups"], args.seal)
        print(save("referee.json", checkpoint))
        return
    groups = [args.group] if args.group is not None else released_groups(args.seal)
    totals = Counter()
    index = []
    for i in groups:
        require(i in GROUPS, "The explicit group is outside the registration")
        g = audit_group(i, args.seal)
        receipt = save(f"group-{i}-refereed.json.gz", g, compressed=True)
        row = {"group": i, "result": g.get("decision", "lower_exhausted"), "marks": g["stop"]["marks"], "end": g["stop"]["end"],
               "accepted": g["stop"]["end"], "raw_draws": g["stop"]["draws"], "upstream_counts": g.get("recorded_source_counts", {}),
               "receipt": receipt}
        if "N" in g:
            row["independent_N_counts"] = g["N"]["totals"]
            totals.update(g["N"]["totals"])
        if g.get("clocks"):
            clock = list(g["clocks"].values())[-1]
            row["draw_dispositions"] = clock["dispositions"]
        index.append(row)
        print(json.dumps(row), flush=True)
    if args.seal and args.group is None:
        require(len(index) == len(GROUPS) or index[-1]["result"] == "provisional_transfer",
                "The released cohort lacks cap exhaustion or a qualifying transfer")
        require(all(r["result"] != "provisional_transfer" for r in index[:-1]), "A later group opened after a verified earlier stop")
        print(save("referee.json", {"design": DESIGN, "donors": DONORS, "upper_code": UPPER, "runner_reseal": UPPER_JOB,
                                    "science_seal": args.seal, "completed_groups": index, "independent_N_totals": totals,
                                    "rollup": compare_rollup(index, args.seal)}))


if __name__ == "__main__":
    main()
