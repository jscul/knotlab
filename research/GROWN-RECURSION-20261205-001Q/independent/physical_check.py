"""Authenticate and summarize the two released physical tapes on each Q donor."""

from argparse import ArgumentParser
from collections import Counter
import gzip
from hashlib import sha256
import json
from subprocess import check_output
from time import perf_counter

from donors_q import (ARMS, CAPS, GROUPS, HERE, ROOT, SCOPE, audit_donors, digest, donor_paths, equal,
                      git_bytes, records381, remember, require, sealed, seed_schedule)
from physical_q import actual_mark, announced_mass, check_phase


RECOVERED_PREFIX = "02d216afda8e7b67bb3f2b8e4ddafbb5573c6d53"
RECOVERY_FILES = ("M.json", "M-prices.json.gz", "M-payment.json.gz", "R.json", "R-menus.json.gz")


def all_paths(release, folder):
    return check_output(["git", "ls-tree", "-r", "--name-only", release, "--", folder], cwd=ROOT).decode().splitlines()


def archived_lowers(lower_seal, paths):
    path = HERE / "donors_result.json.gz"
    checked = json.loads(gzip.decompress(path.read_bytes()))["evidence"] if path.exists() else audit_donors(lower_seal)
    require(checked["lower_seal"] == lower_seal and len(checked["groups"]) == len(paths),
            "The verified lower receipt belongs to a different released paired cohort")
    for i, (group, source) in enumerate(zip(checked["groups"], paths, strict=True)):
        require(group["group"] == i and group["reference"]["path"] == source and group["reference"]["commit"] == lower_seal
                and group["reference"]["sha256"] == sha256(git_bytes(lower_seal, source)).hexdigest(),
                "A physical stream refers to a different independently verified lower roster")
    return checked


def source_contract(lower, code, released, folder):
    design, physical = lower["design"], lower["code"]
    records381.ancestry(physical, code, released)
    records381.ancestry(design, physical, lower["lower_seal"], released)
    experiment = folder.replace("artifacts/", "experiments/", 1)
    for key, reference in ((f"{experiment}/physical.py", physical),
                           (f"{experiment}/contract.json", design), (f"research/{SCOPE}/seeds.json", design),
                           (f"research/{SCOPE}/preregistration.md", design)):
        require(git_bytes(reference, key) == git_bytes(code, key), "The sealed upper code changes the already sealed physical or design inputs")
    policy, reference = sealed(design, f"{experiment}/contract.json")
    require(policy["status"] == "Frozen" and policy["ticket"] == SCOPE, "The paired design or experiment identity differs")
    for path, wanted in policy["input_sha256"].items():
        version = design if path.startswith(f"research/{SCOPE}/") else policy["input_revision"]
        require(sha256(git_bytes(version, path)).hexdigest() == wanted, "A declared paired experiment input changed")
    return reference


def visible_stops(release, paths, expected_groups):
    found = {}
    for path in paths:
        if not any(path.endswith(f"/streams/group-{group}/{arm}/stop.json") for group in expected_groups for arm in ARMS):
            continue
        stop, ref = sealed(release, path)
        group, arm = stop["group"], stop["arm"]
        require(type(group) is int and group in GROUPS and arm in ARMS, "The terminal archive contains an undeclared lower group or arm")
        if group not in expected_groups:
            continue
        require((group, arm) not in found, "An upper validation opens the same registered arm twice")
        found[group, arm] = stop, ref
    require(set(found) == {(g, a) for g in expected_groups for a in ARMS}, "Both physically stopped arms must appear on each released Q group")
    return found


def phase_file(folder, phase, paths):
    candidates = [f"{folder}/{phase}.json", f"{folder}/{phase}.json.gz"]
    selected = [p for p in candidates if p in paths]
    require(len(selected) <= 1, "One arm has two spellings for the same sealed physical phase")
    return next(iter(selected), None)


def pricing_trace(release, phase, tape, proof, info):
    field = "price_receipt" if phase == "M" else "menu_receipt"
    ref = info[field]
    report, binding = sealed(release, ref["path"])
    require(ref["file_sha256"] == binding["sha256"] and report["phase"] == phase
            and report["raw_sha256"] == (tape["raw_sha256"] if tape is not None else None),
            "The attached prices refer to a different physical phase or digest")
    printed, first = report["offers" if phase == "M" else "raw_to_menu"], proof["raw_before"]
    if tape is None:
        require(not printed and not report["menus"] and includes(info["disposition"], report["irreversible"]["decision"]),
                "The unopened irreversible phase has a priced raw proposal")
    else:
        for row, data, physical in zip(printed, tape["raw"][first:], proof["cumulative_trace"]["before_draw_context"][first:], strict=True):
            require(row["raw_draw"] == physical["draw"] and row["next_birth"] == physical["next_birth"],
                    "A physical spelling is priced on another pre-offer stage")
            equal(row["prices"], announced_mass(data, physical), "both conditional prices of the actual raw spelling")
    return binding


def includes(full, original):
    return all(k in full and full[k] == v for k, v in original.items())


def recovery_trace(release, stop, result, integrated):
    """Authenticate the immutable issued M and R and the exact cursor of their continuation."""
    ref = stop["checkpoint_recovery"]
    receipt, binding = sealed(release, ref["path"])
    prefix = stop["recovered_prefix_seal"]
    require(integrated == stop["integrated_upper_code"] and prefix == receipt["prefix_seal"] == RECOVERED_PREFIX
            and ref["file_sha256"] == binding["sha256"] and receipt["new_raw_draws_to_recover"] == 0
            and set(receipt["files"]) == set(RECOVERY_FILES), "Recovery fails its immutable prefix, observer authority or zero redraw binding")
    records381.ancestry(stop["authority"]["upper_code"], prefix, integrated, release)
    folder = result["stop_reference"]["path"].rsplit("/", 1)[0]
    for basename in RECOVERY_FILES:
        name = f"{folder}/{basename}"
        body = git_bytes(prefix, name)
        entry = receipt["files"][basename]
        require(entry["path"] == name and entry["file_sha256"] == sha256(body).hexdigest()
                and body == git_bytes(release, name), "Recovery changed an already-issued physical, price or payment receipt")
    initial, source, use = (result["phases"][phase] for phase in ("M", "R", "use"))
    last_m, last_r = receipt["last_raw_draw"], receipt["last_issued_R_raw_draw"]
    boundary = use["verified_prior_cursor"]
    receiving, receiving_ref = sealed(release, stop["phases"]["R"]["receiving_source"]["path"])
    require(last_m == initial["raw"] == source["raw_before"] and last_r == use["raw_before"]
            and last_r == source["raw_before"] + source["raw"]
            and boundary["next_raw_draw"] == last_r + 1 and boundary["last_accepted_birth"] == source["end"]
            and receiving_ref["sha256"] == stop["phases"]["R"]["receiving_source"]["file_sha256"]
            and digest(receiving) == receipt["pending_receiving_origin_sha256"],
            "The recovery did not continue at the sealed R mark and matched receiving origin")
    return {"record": binding, "issued_prefix": prefix, "integrated_upper_code": integrated,
            "new_draws_to_recover": 0, "M_final_raw": last_m, "R_final_raw": last_r, "use_cursor": boundary,
            "receiving_origin": receiving_ref}


def check_mark(stop, phase, tape, proof, base):
    name = "U" if phase == "use" else phase
    provided = stop["marks"][name]
    mark = tape["decision"]
    accepted = tape["accepted_events"][-1]
    require((provided is not None) == actual_mark(mark, phase), "One terminal summary misclassifies an actual physical mark")
    if provided is not None:
        equal({k: provided[k] for k in mark}, mark, "the actual native mark as reflected in the upper disposition")
        equal((provided["payer"], provided["third"], provided["raw_draw"]),
              (accepted["held_pair"], accepted["third"], accepted["raw_draw"]), "the marked actual raw spelling")
        prefix = base + tuple(map(tuple, tape["births"][:-1]))
        equal(provided["real_payer_donors"], [{"roster_index": i, "knot": prefix[i]} for i in accepted["payer_roster_indices"]],
              "the marked exact paid donors")
        equal(provided["actual_spelling_prices_both_kernels"], proof["actual_mark_spelling_masses"],
              "the independent paired-kernel prices of the actual mark")
        context = proof["cumulative_trace"]["before_draw_context"][-1]
        latest = context["latest_upper"]
        equal(provided["raw_roster"], {"held_pairs": context["held_pairs"], "present_real_names": 27 if latest is None else latest + 1,
                                     "most_recent_real_upper_name": latest, "held_pairs_on_newest": context["latest_pairs"],
                                     "uniform_fallback": latest is None}, "the actual held support when the mark was drawn")
        reading = mark["Q"] if phase == "M" else mark["axes"]
        equal(provided["grown_in_reading"], [v for v in reading if v >= 27], "the actual grown distinctions read at the mark")
        equal(provided["grown_in_knot"], [v for v in accepted["knot"] if v >= 27], "the actual grown participants of the marking knot")


def audit_arm(release, published, stop, donor, arm, group, code, paths):
    base = tuple(map(tuple, donor["base"])) if donor["base"] is not None else None
    directory = published["path"].rsplit("/", 1)[0]
    summary = {"group": group, "arm": arm, "stop_reference": published, "phases": {}, "phase_tapes": {}, "price_receipts": {},
               "marks": {v: stop["marks"][v]["birth"] if stop["marks"][v] is not None else None for v in ("M", "R", "U")}}
    observed = {phase: phase_file(directory, phase, paths) for phase in CAPS}
    previous = None
    entered = base is not None
    if base is None:
        require(not any(observed.values()), "An exhausted lower group has raw upper samples")
    else:
        for phase, loc in observed.items():
            reported = stop["phases"][phase]
            require(reported["entered"] == entered and bool(loc) == bool(reported["raw_offers"]),
                    "The physical archive skips an actual marked phase or grows after an earlier stop")
            if not entered:
                require(loc is None and reported["accepted_births"] == 0 and stop["marks"]["U" if phase == "use" else phase] is None,
                        "An unopened scientific phase issued accepted births")
                continue
            if loc is None:
                boundary = previous["terminal_birth"]
                require(phase != "M" and reported["disposition"]["status"] == "irreversible"
                        and reported["disposition"]["birth"] == reported["starting_birth"] == reported["ending_birth"] == boundary
                        and not reported["accepted_births"], "A phase with no raw draw lacks a same-stage irreversible disposition")
                empty = {"start": boundary, "end": boundary, "raw_before": len(previous["raw"]), "raw": 0, "accepted": 0,
                         "dispositions": {}, "rng_components": {}, "physical_stop": "unissued_after_signed_closure",
                         "terminal_decision": reported["disposition"], "actual_mark_spelling_masses": None}
                summary["phases"][phase] = empty
                summary["price_receipts"][phase] = pricing_trace(release, phase, None, empty, reported)
                entered = False
                continue
            tape, ref = sealed(release, loc)
            proof = check_phase(base, donor, tape, arm, phase, code, parent=previous)
            equal((reported["starting_birth"], reported["ending_birth"], reported["raw_offers"], reported["accepted_births"],
                   reported["refused_or_repeated_offers"]),
                  (proof["start"], proof["end"], proof["raw"], proof["accepted"], proof["raw"] - proof["accepted"]),
                  "physical denominators attached to the realized phase")
            check_mark(stop, phase, tape, proof, base)
            summary["phase_tapes"][phase] = ref
            summary["phases"][phase] = {k: v for k, v in proof.items() if k != "cumulative_trace"} | {
                "verified_prior_cursor": proof["cumulative_trace"].get("resume_boundary")}
            summary["price_receipts"][phase] = pricing_trace(release, phase, tape, proof, reported)
            previous = tape
            summary["trace"] = proof["cumulative_trace"]
            entered = actual_mark(tape["decision"], phase)
    counts, components = Counter(), {}
    for phase in summary["phases"].values():
        counts.update(phase["dispositions"])
        for branch, stats in phase["rng_components"].items():
            components.setdefault(branch, Counter()).update(stats)
    check = {"raw": sum(counts.values()), "accepted": counts["accepted"], "refused": counts["rejected"], "repeat": counts["repeat"],
             "new_real_names": len(summary.get("trace", {}).get("upper_introductions", ())),
             "component_draws": {k: sum(v.values()) for k, v in components.items()},
             "last_stage_sha256": previous["stage_sha256"] if previous is not None else None,
             "last_decision": previous["decision"] if previous is not None else None}
    if previous is not None:
        require(check["raw"] == len(previous["raw"]) and check["accepted"] == previous["terminal_birth"],
                "The per-phase increments do not sum to the realized complete arm")
    summary.update(check)
    validate_terminal(stop, summary, donor, previous)
    return summary


def validate_terminal(stop, result, donor, previous):
    require(stop["group"] == donor["group"] == result["group"] and stop["arm"] == result["arm"],
            "The terminal arm is attached to a different paired lower group")
    require(stop["raw_offers"] == result["raw"] and stop["accepted_births"] == result["accepted"]
            and stop["stop"]["birth"] == result["accepted"] and stop["enrolled_lower"] == bool(donor["base"])
            and stop["donor_sha256"] == digest(donor) and stop["stop"]["status"] != "menu_audit_error",
            "The terminal raw/accepted denominator, chronology or selected lower differs")
    if previous is not None:
        require(stop["stage_sha256"] == result["last_stage_sha256"], "The terminal accepted roster differs")
        equal(stop["authority"], previous["authority"], "the terminal and physical arm's frozen execution bindings")
        last_seen = next(reversed(result["phases"]))
        require(stop["stop"]["phase"] == last_seen, "The scientific stop occurs in a different phase")
        last = result["phases"][last_seen]
        status = stop["stop"]["status"]
        if last["physical_stop"] == "cap":
            require(status == "cap", "A capped physical clock is reported as another end disposition")
        elif last["terminal_decision"].get("status") == "irreversible":
            require(includes(stop["stop"], last["terminal_decision"]),
                    "The unopened continuation differs after the exact irreversible accepted stage")
        else:
            require(actual_mark(last["terminal_decision"], "use") and status == "provisional_complete_U_pending_independent_replay",
                    "A terminal actual mark skipped an authorized upper phase")
    else:
        require(stop["stop"]["status"] == "spent_lower_group", "An unentered upper arm has another disposition")


def paired_audit(lower_seal, upper_seal, upper_codes, group=None):
    donors = donor_paths(lower_seal)
    folder = donors[0].split("/donors/", 1)[0]
    lows = archived_lowers(lower_seal, donors)
    bound_codes = {code: source_contract(lows, code, upper_seal, folder) for code in upper_codes}
    declared = next(iter(bound_codes.values()))
    plan, _ = seed_schedule(lows["design"])
    paths = all_paths(upper_seal, folder)
    requested = tuple(GROUPS) if group is None else (group,)
    stops = visible_stops(upper_seal, paths, requested)
    checks = []
    for group_index in requested:
        path = donors[group_index]
        donor, ref = sealed(upper_seal, path)
        known = lows["groups"][group_index]
        require(ref["sha256"] == known["reference"]["sha256"]
                and known["roster_sha256"] == donor["base_sha256"]
                and plan[group_index] == donor["authority"]["seeds"], "One paired physical branch changes its independently enrolled donor")
        for arm in ARMS:
            stop, current = stops[group_index, arm]
            code = stop["authority"]["upper_code"]
            require(stop["lower_donor_seal"] == lower_seal and code in bound_codes,
                    "A terminal branch cites an unissued donor or code seal")
            result = audit_arm(upper_seal, current, stop, donor, arm, group_index, code, paths)
            if "checkpoint_recovery" in stop:
                integrated = stop["integrated_upper_code"]
                require((group_index, arm) == (0, "uniform") and integrated in bound_codes and integrated != code,
                        "An unauthorized arm claims an observer repair")
                result["checkpoint_recovery"] = recovery_trace(upper_seal, stop, result, integrated)
            checks.append(result)
    sums = {arm: {field: sum(r[field] for r in checks if r["arm"] == arm) for field in ("raw", "accepted", "refused", "repeat", "new_real_names")} for arm in ARMS}
    return {"lower_seal": lower_seal, "upper_seal": upper_seal, "upper_codes": list(bound_codes), "contract": declared,
            "all_lower_dispositions": len(lows["groups"]), "groups": requested, "arm_count": len(checks), "arms": checks, "totals": sums}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--lower-seal", required=True)
    parser.add_argument("--upper-seal", required=True)
    parser.add_argument("--upper-code", action="append", required=True)
    parser.add_argument("--group", type=int, choices=GROUPS)
    args = parser.parse_args()
    started = perf_counter()
    receipt = paired_audit(args.lower_seal, args.upper_seal, args.upper_code, args.group)
    name = "physical_result.json.gz" if args.group is None else f"physical_group_{args.group}.json.gz"
    note = remember(name, receipt, timing={"elapsed_s": perf_counter() - started})
    totals = {r["group"]: {arm: next({k: item[k] for k in ("raw", "accepted", "refused", "repeat")}
                                    for item in receipt["arms"] if item["group"] == r["group"] and item["arm"] == arm) for arm in ARMS}
              for r in receipt["arms"]}
    print(json.dumps({"receipt": note, "totals": receipt["totals"], "paired": totals}, separators=(",", ":")), flush=True)
