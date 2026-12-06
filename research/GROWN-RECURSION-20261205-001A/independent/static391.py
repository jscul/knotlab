"""Independently verify the paid and signed counterfactual one-write census."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import gzip
from itertools import combinations
import json

from attest391 import attest_originals, role
from clock391 import origin_events, path
from chronology370 import names, native_pairs
from origin391 import CAP, GROUPS, GROWN, HERE, MARK, SLOT, TICKET, digest, git_bytes, origin, read_at, require, save
from options391 import LOCATOR
from read391 import THIRTEEN, exact_candidate, mask_of
from relations370 import Project
from replay385 import equal
from source391 import ROLE, omit


SOURCE = f"research/{TICKET}"
PAYMENT = f"{SOURCE}/one_birth_payment/result.json"
ARM_DETAILS = f"{SOURCE}/one_birth_payment/receipts.json.gz"
SIGNED = f"{SOURCE}/one_birth/result.json"
WITNESS = f"{SOURCE}/one_birth/witnesses.json.gz"


def key(row):
    return row["stream"], row["birth"], tuple(row["knot"]), tuple(row["payer"])


def verify_arm(prior, law, independent, filed):
    equal((independent["law"], independent["payer"], independent["before_sha256"], independent["donors"], independent["passes"]),
          (filed["mapped_knot"], filed["mapped_payer"], filed["before_sha256"], filed["payer_donor_indices"], filed["passes"]),
          "translated physical law, exact payer, ordered roster, donors and decision")
    if "gate" not in filed:
        require(not independent["passes"] and not independent["donors"], "A payable candidate skips its registered stage gate")
        return
    gate = filed["gate"]
    attempted = prior + (law,)
    equal((digest(attempted), independent["gate"]["passes"]), (gate["ordered_stage_sha256"], gate["passes"]),
          "sealed ordered stage and whole gate")
    if not gate["passes"]:
        axes, value = tuple(gate["missing_triple"]), gate["missing_word"]
        require(set(axes) <= names(attempted) and len(set(axes)) == 3 and (axes not in attempted or len(set(value)) == 2),
                "A static payment refusal cites an unrequired word")
        with Project(attempted) as solver:
            require(solver.obtain(axes, value) is None, "A rejected static offer actually permits its missing word")


def snapshots(case, group, science, tape, ages):
    ledger = json.loads(gzip.decompress((HERE / f"stream-{group}-referee.json.gz").read_bytes()))
    require(ledger["seal"] == science and ledger["stop"]["end"] == MARK + CAP and not ledger["stop"]["winner"],
            "The finite menu cannot reuse a different or incomplete actual replay")
    live = {k: v.clone() for k, v in case["roots"].items()}
    births = case["births"]
    steps = ledger["independent_readings"]["prefixes"]
    at = {}
    for row, law in zip(steps, tape["births"], strict=True):
        age = row["birth"]
        if age in ages:
            require(all(a.first_failure is None for a in live.values()), "An unoffered substitution begins in an already refused arm")
            at[age] = births, {k: a.clone() for k, a in live.items()}, row["panels"]
        k = tuple(law)
        require(tuple(row["knot"]) == k, "The alternate starts from a different retained actual prefix")
        for label, a in live.items():
            if a.first_failure is not None:
                continue
            step = row["paid_moves"][label]
            equal(step["before_sha256"], digest(a.arm.paid), "independent reconstructed paid roster")
            if step["passes"]:
                require(step["uses_recorded_payer"], "An earlier arm substitution invented a different payer")
                a.arm = a.arm.append(k)
            else:
                a.first_failure = step
        births += (k,)
    require(set(at) == ages, "An alternate prefix lies beyond the sealed actual chronology")
    equal(digest(case["base"] + births), tape["stage_sha256"], "actual terminal reconstruction")
    return at


def score(case, older, law, payer, reached, watch, source):
    roster = case["base"] + older
    out = []
    with Project(roster) as before, Project(roster + (law,)) as after:
        for reading in watch:
            h = reading["holder"]
            actual_panel = next(row for row in source if row["holder"] == h and row["slot"] == SLOT)
            require(h in law and reading["slot"] == SLOT, "The finite alternate changes the existing holder or chosen slot")
            axes = (GROWN[0], h, *GROWN[1:])
            prior, post = before.table(axes), after.table(axes)
            lost = tuple(sorted(prior.keys() - post.keys()))
            expected_lost = tuple(reading["words"])
            require(len(prior) == 16 and set(expected_lost) <= set(lost), "The exact SAT read contradicts a necessary candidate")
            if len(post) != 14:
                continue
            equal(lost, expected_lost, "the complementary pair in each canonically changed static reading")
            panel = {"holder": h, "holder_birth": actual_panel["holder_birth"], "slot": SLOT, "axes": axes,
                     "before_mask": mask_of(prior), "after_mask": mask_of(post), "words_lost": lost, "exact_16_to_14": True}
            found = exact_candidate(case, older + (law,), panel, reached, True)
            out.append(found)
    return out


def detail_witness(case, stored, full, issue, verified):
    group, age, law, payer = key(issue["case"])
    tape, prior, available, older = stored
    ordinal = age - MARK - 1
    raw_event = tape["accepted_events"][ordinal]
    physical = case["base"] + prior
    older_events, _, _, _ = origin_events()
    equal(issue["lower"], case["base"], "the fixed grown lower layer")
    equal(issue["inherited_source"], tape["origin"], "99-start sealed provenance")
    equal(issue["real_prefix_before_tip"], older_events + tape["accepted_events"][:ordinal], "every recorded and licensed birth before a conditional witness")
    equal(issue["raw_before_tip"], tape["raw"][:raw_event["raw_draw"] - 1], "no extra native draw before a conditional substituted write")
    require(not any(tuple(r[4]) == law and tuple(r[2]) == payer
                for r in tape["raw"] if MARK + r[1] == age), "A qualifying alternate was really drawn")
    event = issue["alternative"]
    equal((event["birth"], event["absolute_birth"], event["knot"], event["held_pair"], event["third"], event["stage_sha256"]),
          (age, age, law, payer, next(v for v in law if v not in payer), digest(physical + (law,))), "exact legal alternate receipt")
    equal(event["payer_roster_indices"], [i for i, k in enumerate(physical) if set(payer) < set(k)], "exact real payment sponsors")
    positive_steps = issue["all_comparisons_after_99"]
    equal(positive_steps[:-1], older["retained_steps"][:ordinal], "unchanged paid chronology through the counterfactual pre-state")
    for name, shown in positive_steps[-1]["arms"].items():
        candidate = full[role(name)]
        equal((shown["passes"], shown["before_sha256"], shown["required_payer"], shown["mapped_knot"]),
              (True, candidate["before_sha256"], candidate["payer"], candidate["law"]), "complete authorized payment at the static tip")
    stage, cuts = omit(case, prior + (law,))
    axes = verified["panel"]["axes"]
    count = Counter()
    require(issue["canonical"]["is_knot"] and verified["native"]["is_knot"], "The static target fails exact native knot validation")
    for value, own in verified["signed"].items():
        attest_originals(issue["signed"][value], own, axes, value, physical, stage, cuts, available, count)
    return count


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--seal", required=True)
    cli.add_argument("--options-seal", required=True)
    args = cli.parse_args()
    seal = args.seal
    option_evidence = json.loads(gzip.decompress((HERE / "options_referee.json.gz").read_bytes()))
    require(option_evidence["options_seal"] == args.options_seal, "The independent finite menu uses another frozen options file")
    require(git_bytes(seal, LOCATOR) == git_bytes(args.options_seal, LOCATOR), "The downstream seal changes the released menu bytes")
    issued, paid = read_at(seal, SIGNED), read_at(seal, PAYMENT)["evidence"]
    science = option_evidence["science_seal"]
    equal((issued["release"], paid["release"]), (science, science), "sealed actual input set")
    payload = gzip.decompress(git_bytes(seal, ARM_DETAILS))
    require(sha256(payload).hexdigest() == paid["per_arm_receipts_sha256"], "The signed receipt depends on a different arm ledger")
    arm_claims = {key(r): r for r in json.loads(payload)}
    payer_claims = {key(r): r for r in paid["options"]}
    read_claims = {key(r): r for r in issued["attempts"]}
    passed_claims = read_at(seal, WITNESS) if issued["passing"] else []
    witness_rows = {(key(r["case"]), r["case"]["holder"]): r for r in passed_claims}
    found, worked = [], []
    by_seed = defaultdict(list)
    for row in option_evidence["options"]:
        by_seed[row["stream"]].append(row)
    counts = Counter(dict.fromkeys(issued["counts"], 0))
    counts["structural_knots"] = len(option_evidence["options"])
    full_counts = Counter()
    checkpoints = Counter()
    total_born = origin()
    for group, rows in sorted(by_seed.items()):
        tape = read_at(science, path(group, "physical"))
        official = read_at(science, path(group, "readings"))
        at = snapshots(total_born, group, science, tape, {r["birth"] for r in rows})
        for row in rows:
            age, law = row["birth"], tuple(row["knot"])
            prior, live, real_panels = at[age]
            physical = total_born["base"] + prior
            event = tape["accepted_events"][age - MARK - 1]
            actual_pair = tuple(event["held_pair"])
            menus = sorted(set(combinations(law, 2)) & native_pairs(physical))
            require(menus and law not in physical, "An issued static law lacks an independent actual held pair")
            any_legal, any_paid = False, False
            for payer in menus:
                pos = group, age, law, payer
                shown, receipts = payer_claims.pop(pos), arm_claims.pop(pos)
                comparisons = {label: m.clone() for label, m in live.items()}
                moves = {label: a.write(age, law, payer, exact=True) for label, a in comparisons.items()}
                all_paid, governing = all(v["passes"] for v in moves.values()), all(moves[k]["passes"] for k in THIRTEEN)
                real = moves["physical"]["passes"]
                equal((shown["physical"], shown["all_seventeen"], shown["governing_thirteen"], shown["same_actual_pair"]),
                      (real, all_paid, governing, payer == actual_pair), "all statutory gate and payer decisions")
                raw_matches = [r[0] for r in tape["raw"] if MARK + r[1] == age and tuple(r[2]) == payer and tuple(r[4]) == law]
                equal(shown["recorded_matching_raw_draws"], raw_matches, "each alternate payer's actual-draw status")
                equal(sorted(map(role, receipts["arms"])), sorted(ROLE), "ordered use of all seventeen comparison controls")
                for name, details in receipts["arms"].items():
                    label = role(name)
                    verify_arm(live[label].arm.paid, moves[label]["law"], moves[label], details)
                    full_counts["static_paid_arm_checks"] += 1
                counts["possible_payers"] += 1
                any_legal, any_paid = any_legal or real, any_paid or all_paid
                summary = {"stream": group, "birth": age, "knot": law, "payer": payer, "physical": real,
                           "all_seventeen": all_paid, "governing_thirteen": governing, "raw_draws": raw_matches, "exact": []}
                if all_paid:
                    counts["all_seventeen_paid_payers"] += 1
                    reached = {k: a.arm for k, a in comparisons.items()}
                    displayed = read_claims.pop(pos)
                    equal(row["panels"], displayed["targets"], "all signed tests on the conditional written knot")
                    evaluated = score(total_born, prior, law, payer, reached, row["panels"], real_panels)
                    for found_reading, appearance in zip(evaluated, displayed["exact_cases"], strict=True):
                        candidate = found_reading["panel"]
                        record = {k: candidate[k] for k in ("axes", "holder", "holder_birth", "slot")}
                        exact = {**record, "stream": group, "birth": age, "knot": law, "payer": payer, "words": found_reading["words"],
                                 "gates": found_reading["gates"], "primary": found_reading["gates"]["primary"],
                                 "same_actual_pair": payer == actual_pair, "same_actual_knot": law == tuple(event["knot"]),
                                 "actual_payer": actual_pair, "actual_third": event["third"]}
                        equal(exact, appearance, "all signed, fixed-original and seventeen-paid conditions")
                        summary["exact"].append(found_reading)
                        if exact["primary"]:
                            sight = witness_rows.pop((pos, exact["holder"]))
                            equal(exact, sight["case"], "the complete emitted signed candidate")
                            checkpoints.update(detail_witness(total_born, (tape, prior, reached, official), moves, sight, found_reading))
                            found.append(exact)
                worked.append(summary)
            counts.update(physical_legal_knots=any_legal, all_seventeen_paid_knots=any_paid)
        print(group, dict(counts), flush=True)
    require(not arm_claims and not payer_claims and not read_claims and not witness_rows,
            "A funded spelling, payment or signed alternative did not receive an independent check")
    counts["fully_signed_and_paid_payers"] = len({key(x) for x in found})
    counts["fully_signed_and_paid_knots"] = len({key(x)[:3] for x in found})
    equal(counts, issued["counts"], "full finite conditional alternate counts")
    equal(sorted(found, key=key), sorted(issued["passing"], key=key), "the set of legal, signed, unoffered alternatives")
    saved = {"seal": seal, "science": science, "options": args.options_seal, "counts": counts, "arm_checks": full_counts,
             "validated_positive_receipts": checkpoints, "passing": found, "options_checked": worked, "new_random_draws": 0}
    print(save("static_referee.json.gz", saved, compressed=True))
    print(dict(counts), dict(checkpoints))


if __name__ == "__main__":
    main()
