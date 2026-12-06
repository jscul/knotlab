"""Independently reproduce the conditional one-write census and all paid tips."""

import argparse
from collections import Counter
from contextlib import ExitStack
from hashlib import sha256
from itertools import combinations, product
import gzip
import json

from clock389 import path
from origin389 import GROUPS, HERE, MARK, S, SLOTS, S_WORDS, TICKET, digest, git_bytes, origin, read_at, require, save
from census387 import ExactGuards, donors_of, menu
from chronology370 import names
from read389 import TEN, candidate, old_source_sign
from relations370 import FLIP, Glucose4, Project, clauses, held
from replay385 import equal
from replay389 import gates_of
from source389 import ROUTES, omit


SCIENCE = "87dabfb2345147d5e59880035831f36cfa614038"
STRUCTURAL_PATH = f"research/{TICKET}/one_birth/options.json"
FOUR = tuple("".join(a) for a in product("01", repeat=4))


def opportunities(case, physical, validated):
    i = physical["group"]
    births = tuple(map(tuple, physical["births"]))
    before, raw = omit(case, case["births"])
    examined = validated["all_independent_readings"]["prefixes"]
    known = names(before)
    parents, born = donors_of(before), {}
    counts, sites, alternatives = Counter(), [], {}
    paid = True
    guards = ExactGuards(max(names(before + births)) + 2)
    with ExitStack() as stack:
        intact = stack.enter_context(Glucose4(bootstrap_with=clauses(before)))
        boards = {label: stack.enter_context(Glucose4(bootstrap_with=clauses(raw[label][0]))) for label in ROUTES}
        for age, (law, proof) in enumerate(zip(births, examined, strict=True), MARK + 1):
            eligible = sorted(set(law) & born.keys())
            equal((proof["birth"], proof["eligible"]), (age, eligible), "independent opportunity h clock")
            counts.update(prefixes=1, paid_before=paid, direct_panels=2 * len(eligible))
            if paid:
                for h in eligible:
                    for slot in SLOTS:
                        axes = S[:slot] + (h,) + S[slot + 1:]
                        if not all(intact.solve(assumptions=held(axes, s)) for s in FOUR):
                            continue
                        counts["paid_complete_panels"] += 1
                        targets = []
                        for b in "01":
                            r, c = S_WORDS[0], S_WORDS[1]
                            opposed = b.translate(FLIP)
                            wanted = (r[:slot] + b + r[slot + 1:], c[:slot] + opposed + c[slot + 1:])
                            passing = []
                            for sign in wanted:
                                live = all(board.solve(assumptions=held(axes, sign) + held(ROUTES[k][0], old_source_sign(axes, sign, k)))
                                           for k, board in boards.items())
                                passing.append(live)
                            require(passing[0] == passing[1], "The two registered signs yield different prebirth source support")
                            if not passing[0]:
                                continue
                            forced, _ = guards.forces_holder_value(intact, known, axes, wanted[0], slot)
                            twin, _ = guards.forces_holder_value(intact, known, axes, wanted[1], slot)
                            require(forced == twin, "Forced partners fail independent bit complementation")
                            funded, unsupported = menu(before, h, forced, parents)
                            counts.update(compatible_complementary_pairs=1, with_funded_closure=bool(funded))
                            targets.append({"word": wanted[0], "forced_partners": forced, "funded_choices": len(funded)})
                            for offer in funded:
                                k = tuple(offer["knot"])
                                choices = tuple(p["held_pair"] for p in offer["payment_orientations"])
                                options = alternatives.setdefault((age, k), {"payers": choices, "panels": []})
                                require(options["payers"] == choices, "A different sign changes physical held-pair funding")
                                options["panels"].append({"holder": h, "slot": slot, "words": sorted(wanted)})
                        if targets:
                            counts["compatible_panels"] += 1
                            sites.append({"birth": age, "holder": h, "slot": slot, "axes": axes, "targets": targets})
            novel = set(law) - known
            require(novel <= {len(known)}, "The released prefix changes fresh-name order")
            for v in novel:
                born[v] = age
            known.update(novel)
            for p in combinations(law, 2):
                parents.setdefault(p, {"index": len(before), "knot": law})
            for board in (intact, *boards.values()):
                for clause in clauses((law,)):
                    board.add_clause(clause)
            before += (law,)
            paid = proof["14"]
    require(digest(before) == physical["stage_sha256"], "The structural census does not end on the sealed physical tape")
    return ({"stream": i, "sites": sites}, counts, alternatives)


def snapshots(case, physical, validated, want):
    """Reuse the separately verified chronological histories through each nonperturbed prefix."""
    live = {k: v.clone() for k, v in case["roots"].items()}
    at, prefix = {}, case["births"]
    for proof, law in zip(validated["all_independent_readings"]["prefixes"], physical["births"], strict=True):
        age, k = proof["birth"], tuple(law)
        if age in want:
            require(all(v.first_failure is None for v in live.values()), "The structural menu uses a stopped paid prefix")
            at[age] = (prefix, {label: arm.clone() for label, arm in live.items()})
        for label, a in live.items():
            p = proof["paid_moves"][label]
            if a.first_failure is not None:
                continue
            require(digest(a.arm.paid) == p["before_sha256"], "Reconstructing a separate paid prefix changes its exact roster")
            if p["passes"]:
                require(p["uses_recorded_payer"], "A retained prefix used an alternate payer")
                a.arm = a.arm.append(k)
            else:
                a.first_failure = p
        prefix += (k,)
    require(at.keys() == want, "The counterfactual uses an unobserved time")
    return at


def evaluated_static(case, physical, peer, options):
    at = snapshots(case, physical, peer, {a for a, _ in options})
    actual_events = physical["accepted_events"]
    results = []
    for (age, law), choice in sorted(options.items()):
        before_births, live = at[age]
        prior = case["base"] + before_births
        wrong = [r for r in physical["raw"] if (MARK + r[1], tuple(r[4])) == (age, law)]
        event = actual_events[age - MARK - 1]
        counts = []
        for payer in choice["payers"]:
            reached = {name: v.clone() for name, v in live.items()}
            payment = {name: v.write(age, law, payer, exact=True) for name, v in reached.items()}
            physical_ok = payment["physical"]["uses_recorded_payer"]
            ten = all(payment[name]["passes"] for name in TEN)
            fourteen = all(v["passes"] for v in payment.values())
            known_counts = []
            if fourteen:
                stage = prior + (law,)
                for target in choice["panels"]:
                    h, slot = target["holder"], target["slot"]
                    axes = S[:slot] + (h,) + S[slot + 1:]
                    with Project(prior) as a, Project(stage) as b:
                        old, new = a.table(axes), b.table(axes)
                    missing = sorted(old.keys() - new.keys())
                    require(set(target["words"]) <= set(missing) and len(old) == 16, "A structural option fails the literal word-loss condition")
                    if len(new) != 14:
                        continue
                    require(missing == target["words"], "A canonical loss drops a different complementary pair")
                    marked = next(p for p in peer["all_independent_readings"]["prefixes"][age - MARK - 1]["panels"]
                                  if p["holder"] == h and p["slot"] == slot)
                    row = candidate(case, before_births + (law,), payer, h, slot, old, new, marked["holder_birth"], reached)
                    signed = {s: gates_of(row, s) for s in row["words"]}
                    both = {k: all(x[k] for x in signed.values()) for k in next(iter(signed.values()))}
                    require(both["primary"] == row["status"]["primary_14"], "The independent signed and aggregate winner flags differ")
                    known_counts.append({"gates": both, "by_sign": signed, "data": row})
            r = {"stream": physical["group"], "birth": age, "knot": law, "payer": payer,
                 "same_actual_pair": tuple(event["held_pair"]) == payer, "actual_offers_on_that_law": wrong,
                 "physical": physical_ok, "governing_ten": ten, "all_fourteen": fourteen,
                 "paid_stage_tip_checks": payment, "exact": known_counts}
            counts.append(r)
        results.extend(counts)
    return results


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--structure", required=True)
    p.add_argument("--structural-only", action="store_true")
    options = p.parse_args()
    structure = read_at(options.structure, STRUCTURAL_PATH)
    require(structure["release"] == SCIENCE and structure["new_random_draws"] == 0, "The counterfactual menu uses a foreign release")
    trusted = json.loads((HERE / "replay_referee.json").read_bytes())
    require(trusted["science_seal"] == SCIENCE and len(trusted["streams"]) == len(GROUPS) == 8,
            "An independent chronological receipt is missing")
    case = origin()
    counts, sites, laws, evaluated = Counter(), [], [], []
    for g in GROUPS:
        body = read_at(SCIENCE, path(g, "physical"))
        ref = trusted["streams"][g]["evidence"]
        a = (HERE / ref["file"]).read_bytes()
        require(sha256(a).hexdigest() == ref["sha256"], "A chronological receipt changed after verification")
        independent = json.loads(gzip.decompress(a))
        site, count, alternatives = opportunities(case, body, independent)
        sites.append(site)
        counts.update(count)
        laws.extend({"stream": g, "birth": age, "knot": law, "panels": peers["panels"]}
                    for (age, law), peers in sorted(alternatives.items()))
        if not options.structural_only:
            evaluated.extend(evaluated_static(case, body, independent, alternatives))
    counts["unique_funded_knots"] = len(laws)
    equal(counts, structure["counts"], "the entire paid and compatible one-write denominator")
    equal(laws, structure["options"], "every funded old-name alternative and generating signed reading")
    equal(sites, structure["eligible_sites"], "every exact signed forced-partner set")
    mode = "-structure" if options.structural_only else ""
    tally = Counter(physical_legal_payers=sum(r["physical"] for r in evaluated),
                    all_fourteen_legal_payers=sum(r["all_fourteen"] for r in evaluated),
                    all_fourteen_exact_readings=sum(len(r["exact"]) for r in evaluated),
                    all_fourteen_primary=sum(v["gates"]["primary"] for r in evaluated for v in r["exact"]))
    print(save(f"static{mode}_referee.json.gz", {"science_seal": SCIENCE, "structure_seal": options.structure, "structure_counts": counts,
                                           "candidate_knots": laws, "admissibility_counts": tally, "alternative_receipts": evaluated,
                                           "no_fresh_proposals": True}, compressed=True))
    print(dict(counts), dict(tally))


if __name__ == "__main__":
    main()
