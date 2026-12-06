"""Independently replay the one sealed H suffix through its first registered stop."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import combinations
import json
from math import isclose, log1p
from pathlib import Path
from random import Random
from subprocess import run
from time import perf_counter

from menu398 import ALPHABET, cut_rosters, name, payable, read_loss, read_menu, source_status, spelling, target
from source398 import CAP, D_SCIENCE, HERE, MARK, RETAINED, ROOT, TICKET, W_SLOT, W_WORDS, digest, file_ref, fixed, git_bytes, mapped, output, pair_occurrences, require
from chronology370 import replay
from relations370 import FLIP, Project, mask, obeys, word


DESIGN = "ae8e1a6845baaf8e05d141bac8a62919697c89fd"
AMENDMENT = "20b73c0f1624c027a5627e98c57f9a99a11dcde9"
PRODUCER = "ec3aea5c0ea58d8fd3afae83da7ff7229ae88aa0"
FAMILY = f"{TICKET}/{TICKET}-E001_free_after_all_grown"
HISTORY = f"artifacts/{FAMILY}/history.json.gz"
B_SEAL = "e0e9af3e20433c6290795083fc3a2ed225125fa2"
B_TICKET = "GROWN-RECURSION-20261205-001B"
B_TAPE = f"artifacts/{B_TICKET}/{B_TICKET}-E001_free/streams/stream-4/physical.json"


def equal(shown, expected, label):
    """Compare saved JSON with in-memory tuples and integer-keyed records."""
    require(json.dumps(shown, sort_keys=True) == json.dumps(expected, sort_keys=True), f"Mismatch in {label}")


def propose(stage, generator):
    """The proposal consumes only the roster and its raw RNG state."""
    width = 1 + max(map(max, stage))
    pair = generator.choice(sorted(pair_occurrences(stage)))
    third = generator.randrange(width) if generator.random() < 0.9 else width
    return pair, third, tuple(sorted((*pair, third)))


def archived_pilot():
    """Replay the closed B stream's same native proposer, never the H seed."""
    from origin387 import origin
    before = perf_counter()
    raw, reference = file_ref(B_SEAL, B_TAPE)
    tape = json.loads(raw)
    source = origin()["stage"]
    births = tuple(map(tuple, tape["births"]))
    opened = perf_counter()
    independent = replay(source, births, tape["raw"], tape["refusals"], tape["seed"], 0.9)
    replay_s = perf_counter() - opened
    proposal_started = perf_counter()
    rng = Random(tape["seed"])
    stage = source
    for draw, row in enumerate(tape["raw"], 1):
        equal((list(propose(stage, rng)), row[0]), ([row[2], row[3], row[4]], draw), "archived raw offers")
        if row[5] == "accepted":
            stage += (tuple(row[4]),)
    equal((digest(stage), digest(rng.getstate())), (independent["terminal_roster_sha256"], independent["rng_state_sha256"]), "archived RNG checkpoint")
    timing = {"archived_source_s": opened - before, "exact_gate_replay_s": replay_s, "proposal_s": perf_counter() - proposal_started}
    return output("archived_proposer.json.gz", {"archive": reference, "exact_replay": independent,
                                                "known_seed_source": "sealed B history", "new_h_draws": 0}, timing)


def same_status(stage, own, shown):
    rosters = {name(k): v for k, v in cut_rosters(stage).items()}
    equal(shown.keys() == own.keys(), True, "all six continuing ancestral routes")
    for role, signs in own.items():
        for sign, row in signs.items():
            reported = shown[role][sign]
            fields = ("source_axes", "expected_source_word", "live")
            equal(tuple(reported[k] for k in fields), tuple(row[k] for k in fields), f"{role} {sign} exact retained-sign status")
            if row["live"]:
                w = int(reported["witness"], 16)
                require(word(w, row["source_axes"]) == row["expected_source_word"] and word(w, RETAINED) == sign[0] * 3
                        and obeys(w, tuple(map(mask, rosters[role]))), "An issued continuing source model fails its literal cut")
            else:
                require(reported["witness"] is None, "An absent old sign cites a witness")


def same_loss(expected, actual, where):
    for k in ("axes", "words", "holder", "slot", "gates", "raw_primary", "raw_strongest"):
        equal(actual[k], expected[k], f"{where} {k}")
    for sign, row in expected["signed"].items():
        other = actual["signed"][sign]
        equal((other["source_sign"], other["gates"]), (row["source_sign"], row["gates"]), f"{where} {sign} exact inherited signs")
        a, b = other["intact_siblings"], row["intact_siblings"]
        equal((a["cohort"], a["all_survive"], sorted(x["original_input"] for x in a["rows"])),
              (b["cohort"], b["all_survive"], sorted(b["identities"])), f"{where} {sign} all sibling originals")
        for label, cohort in row["restorations"].items():
            seen = other["restorations"][label]
            equal((seen["expected_source_word"], seen["count"], seen["only_aligned"], sorted(seen["originals"])),
                  (cohort["expected_source_word"], cohort["count"], cohort["only_aligned"], sorted(cohort["originals"])), f"{where} {sign} {label} exact returned original set")
        for label, mates in row["fixed_mates"].items():
            seen = other["fixed_mates"][label]
            if label == "omit_64":
                keys = ("post_both_reversed", "pre_same_h_reversed_47")
                equal(tuple(seen[k] for k in ("post_dual_reversal_count", "pre_same_h_count")),
                      tuple(mates[k] for k in ("post_dual_reversal_count", "pre_same_h_count")), f"{where} {sign} newest two mate counts")
                equal({u: tuple(r[k] is not None for k in keys) for u, r in seen["rows"].items()},
                      {u: tuple(r[k] is not None for k in keys) for u, r in mates["rows"].items()}, f"{where} {sign} newest fixed-original identities")
            else:
                equal(seen["counts"].get("same_h_reversal", 0), mates["count"], f"{where} {sign} {label} exact fixed-original reversal")
                equal(sorted(u for u, item in seen["rows"].items() if item["same_h"] is not None), sorted(mates["rows"]),
                      f"{where} {sign} {label} exact fixed-original identities")


def reason(v):
    return {"drawn_pair_unavailable": "actual_payer_unavailable", "required_word_absent": "whole_stage_gate_failed"}.get(v, v)


def check_gate_loss(stage, law, gate):
    k, w = tuple(gate["missing_triple"]), gate["missing_word"]
    future = stage + (law,)
    require(tuple(sorted(set(k))) == k and set(k) <= set().union(*future) and (k not in future or len(set(w)) == 2),
            "A production gate cites an invalid or unrequired ternary cell")
    with Project(future) as p:
        require(p.obtain(k, w) is None, "The reported whole-stage missing word has a realization")


def same_payment(own, shown, arms, law, label, *, actual=False):
    given = {mapped(k): r for k, r in shown.items()}
    require(given.keys() == own.keys() == arms.keys(), "One of the 20 paid roles is missing")
    for k, expected in own.items():
        row = given[k]
        roster = arms[k].arm.paid
        mapped_law, pair = tuple(expected["law"]), tuple(expected["payer"])
        equal((row["mapped_knot"], row["passes"], row["reason"]), (mapped_law, expected["passes"], reason(expected["reason"])), f"{label} {k} full paid verdict")
        if actual:
            sponsors = pair_occurrences(roster)
            aliases = [{"held_pair": p, "third": next(v for v in mapped_law if v not in p),
                        "donors": [{"index": i, "knot": roster[i]} for i in sponsors[p]]}
                       for p in sorted(set(combinations(mapped_law, 2)) & sponsors.keys())]
            equal((row["required_payer"], row["mapped_drawn"], row["drawn_held"], row["drawn_used"], row["before_sha256"], row["aliases"]),
                  (pair, pair, bool(expected["donors"]), expected["uses_recorded_payer"], digest(roster), aliases), f"{label} {k} exact chronological payer and aliases")
        else:
            equal((row["mapped_pair"], row["donors"]), (pair, expected["donors"]), f"{label} {k} exact menu payer")
        if "gate" in row:
            equal((row["gate"]["passes"], row["gate"]["ordered_stage_sha256"]), (expected["passes"], digest(roster + (mapped_law,))), f"{label} {k} full gate attachment")
            if not expected["passes"]:
                check_gate_loss(roster, mapped_law, row["gate"])
        else:
            require(not expected["donors"] and not expected["passes"], "A held exact payer skipped the whole-stage gate")


def same_menu(own, shown, arms):
    age = own["before_birth"]
    for k in ("before_birth", "pre_stage_sha256", "width", "held_pairs", "eligible_holders", "structural_candidate_knots", "signed_counts", "rejections", "exact_raw_mass"):
        equal(shown[k], own[k], f"before {age} {k}")
    for disposition in ("qualified", "raw_signed_but_unpaid"):
        ordered = sorted(own[disposition], key=spelling)
        issued = sorted(shown[disposition], key=spelling)
        equal([spelling(a) for a in ordered], [spelling(a) for a in issued], f"before {age} all {disposition} payer spellings")
        for expected, actual in zip(ordered, issued, strict=True):
            keys = ("physical", "all_twenty")
            equal(tuple(actual[k] for k in keys), tuple(expected[k] for k in keys), f"before {age} full spelling outcomes")
            same_payment(expected["roles"], actual["arms"], arms, expected["knot"], f"pre-offer {age}")
            equal(len(expected["panels"]), len(actual["panels"]), f"before {age} all signed panels")
            for p, q in zip(expected["panels"], actual["panels"], strict=True):
                same_loss(p, q, f"pre-offer {age}")
    closest, given = own["nearest_signed_miss"], shown["nearest_signed_miss"]
    require(bool(closest) == bool(given), "The producer omitted its nearest funded structural miss")
    if closest:
        equal(given["knot"], closest["knot"], f"before {age} nearest miss knot")
        same_loss(closest, given, f"before {age} nearest miss")


def same_root(case, issued):
    equal((issued["stage"], issued["births"], issued["base"], issued["stage_sha256"]),
          (case["stage"], case["births"], case["base"], digest(case["stage"])), "actual 58 plus six licensed births at the departure")
    equal(issued["events"][58:], case["evidence"]["licensed_births"], "licensed payer records lacking a raw draw")
    require(all(e.get("drawn", True) and e["raw_draw"] is not None for e in issued["events"][:58]), "The actually recorded initial path was relabeled")
    role_layouts = {mapped(k): v for k, v in issued["layouts"].items()}
    require(role_layouts.keys() == case["arms"].keys(), "The 20 initial paid roles differ")
    for role, arm in case["arms"].items():
        seen = role_layouts[role]
        equal(seen["roster"], arm.arm.paid, f"all real and private starting knots in {role}")
        equal(seen["private_bits"], arm.arm.private_bits, f"constructive private lift in {role}")
        projected_map = tuple(v + sum(delta for pivot, delta in seen["shifts"] if v >= pivot) for v in range(48))
        equal(projected_map, arm.arm.names(range(48)), f"exact mapping in {role}")


def authorized(release):
    run(["git", "merge-base", "--is-ancestor", PRODUCER, release], cwd=ROOT, check=True)
    raw, reference = file_ref(release, HISTORY)
    stored = json.loads(gzip.decompress(raw))
    for kind, revision in (("contract", DESIGN), ("design", DESIGN), ("control_amendment", AMENDMENT)):
        receipt = stored["authority"][kind]
        legit = git_bytes(revision, receipt["path"])
        require(sha256(legit).hexdigest() == receipt["sha256"] and receipt["commit"] == revision, f"Unsealed H {kind}")
    for receipt in stored["authority"]["code"]:
        require(receipt["commit"] == PRODUCER and sha256(git_bytes(PRODUCER, receipt["path"])).hexdigest() == receipt["sha256"],
                "The producer's comparison source was replaced")
    contract = json.loads(git_bytes(DESIGN, f"experiments/{FAMILY}/contract.json"))
    require(contract["ticket"] == TICKET and contract["input_revision"] == D_SCIENCE and type(contract["seed"]) is int,
            "The authorized source or the singleton seed differs")
    return stored, contract["seed"], reference


def check_event(event, stage, draw, birth, law, payer, third, raw):
    args = (draw, birth, birth, birth - MARK, MARK, law, payer, third, pair_occurrences(stage)[payer], digest(stage + (law,)), raw[6])
    keys = ("raw_draw", "birth", "absolute_birth", "local_birth", "birth_offset", "knot", "held_pair", "third", "payer_roster_indices", "stage_sha256", "gate_reason")
    equal(tuple(event[k] for k in keys), args, "actual absolute birth and payer identity")
    require(event["verdict"] == "accepted" and event.get("drawn", True) is True, "An H acceptance was only supplied")


def actual_panels(before, after, introduced, law, birth, config, reported, losses):
    holders = sorted(h for h in law if h in introduced and introduced[h] < birth)
    equal(reported["eligible_holders"], holders, "exact actual reused holder set")
    actual = []
    for h in holders:
        axes = target(h)
        with Project(before) as earlier, Project(after) as current:
            pre, post = set(earlier.table(axes)), set(current.table(axes))
        gone = tuple(sorted(pre - post))
        exact = len(pre) == 16 and len(post) == 14
        actual.append({"holder": h, "holder_birth": introduced[h], "slot": W_SLOT, "axes": axes, "before_mask": sum(1 << int(w, 2) for w in pre),
                       "after_mask": sum(1 << int(w, 2) for w in post), "lost": gone, "exact_16_to_14": exact})
        for word in gone:
            flipped = word.translate(FLIP)
            if word >= flipped:
                continue
            require(flipped in gone, "The observed loss violates the paired complement")
            loss = read_loss(before, after, axes, (word, flipped), config)
            loss.update(exact_16_to_14=exact, holder_birth=introduced[h], birth=birth, knot=law)
            compared = [q for q in losses if q["holder"] == h and tuple(q["words"]) == (word, flipped)]
            require(len(compared) == 1, "The issued actual reading misses or duplicates a signed loss")
            same_loss(loss, compared[0], f"actual birth {birth}")
            yield loss
    equal(reported["panels"], actual, f"all actual before/after word masks at {birth}")


def sealed_run(release):
    start = perf_counter()
    issued, seed, reference = authorized(release)
    case = fixed()
    same_root(case, issued["origin"])
    stage, arms, config = case["stage"], case["arms"], case["configuration"]
    published = issued["readings"]
    tape = issued["physical"]
    exposure = issued["exposure"]
    equal(seed, tape["seed"], "H registered seed")
    equal({mapped(n): v for n, v in published["initial_paid_stage_sha256"].items()}, {n: digest(a.arm.paid) for n, a in arms.items()}, "all 20 initial paid stage fingerprints")
    require(published["start"] == MARK and published["fork_stage_sha256"] == digest(stage) and tape["birth_offset"] == MARK
            and tape["starting_accepted_position"] == 0 and tape["requested_local_cap"] == CAP and tape["requested_absolute_cap"] == MARK + CAP,
            "The only H window changes its start or accepted limit")
    raw = tape["raw"]
    stated_births = tuple(map(tuple, tape["births"]))
    raw_control = replay(stage, stated_births, raw, tape["refusals"], seed, 0.9)
    rng = Random(seed)
    accepted, born, links, menu, results = [], {}, [], None, []
    counts, physical = Counter(), Counter()
    summed, survival, hazard = Fraction(), Fraction(1), 0.0
    last_alive = source_status(stage, config)
    require(all(x["live"] for signs in last_alive.values() for x in signs.values()), "A necessary signed source is absent before opening the history")
    proof = {(r["birth"], r["holder"], tuple(r["words"])): r for r in published["losses"]}
    stop, nearest = None, None
    for draw, event in enumerate(raw, 1):
        birth = MARK + len(accepted) + 1
        require(stop is None and birth <= MARK + CAP, "Offers were issued after the first stop or cap")
        if menu is None:
            shown = exposure["menus"][birth - MARK - 1]
            menu = read_menu(stage, birth, born, arms, config)
            same_menu(menu, shown["menu"], arms)
            require(shown["serial"] == birth - MARK and shown["before_birth"] == birth and digest(shown["menu"]) == shown["menu_sha256"],
                    "The pre-offer menu was indexed or bound to a different stage")
            counts.update(prebirth_menus=1, nonempty_menus=bool(menu["qualified"]))
        payer, third, law = propose(stage, rng)
        key = (law, payer, third)
        eligible = {spelling(r) for r in menu["qualified"]}
        matched = key in eligible
        mass = Fraction(*menu["exact_raw_mass"])
        equal(event[:5], (draw, birth - MARK, payer, third, law), "independently regenerated raw proposal")
        verdict = event[5]
        require(not matched or verdict == "accepted", "A pre-certified exact spelling was refused")
        physical[verdict] += 1
        counts.update(raw_offers=1, raw_offers_with_nonempty_menu=bool(mass), qualified_offers=matched)
        summed += mass
        survival *= 1 - mass
        hazard -= log1p(-float(mass))
        raw_binding = {"raw_draw": draw, "menu_serial": birth - MARK, "before_birth": birth, "qualified": matched,
                       "verdict": verdict, "exact_raw_mass": (mass.numerator, mass.denominator)}
        equal(exposure["raw_to_menu"][draw - 1], raw_binding, "every raw offer attached to the same stable pre-offer menu")
        links.append(raw_binding)
        if verdict != "accepted":
            continue
        index = birth - MARK - 1
        quoted = tape["accepted_events"][index]
        check_event(quoted, stage, draw, birth, law, payer, third, event)
        equal(stated_births[index], law, "the independent accepted sequence")
        old, stage = stage, stage + (law,)
        if third not in set().union(*old):
            born[third] = birth
        accepted.append(law)
        pay, new_arms = payable(arms, birth, law, payer)
        step = published["retained_steps"][index]
        equal((step["birth"], step["knot"], step["payer"]), (birth, law, payer), "actual retained receipt clock")
        same_payment(pay["roles"], step["arms"], arms, law, f"actual {birth}", actual=True)
        arms = new_arms
        reported = published["prefixes"][index]
        equal((reported["birth"], reported["knot"], reported["payer"], reported["all_twenty"]), (birth, law, payer, pay["all_twenty"]), "all actual reading inputs")
        actual = tuple(actual_panels(old, stage, born, law, birth, config, reported, [v for k, v in proof.items() if k[0] == birth]))
        if actual and nearest is None:
            nearest = actual[0]
        current = source_status(stage, config)
        same_status(stage, current, reported["source_status"])
        lost_routes = {(k, w) for k, signs in current.items() for w, r in signs.items() if not r["live"]}
        paid_failures = {k: r for k, r in pay["roles"].items() if not r["passes"]}
        wins = [r for r in actual if r["exact_16_to_14"] and r["raw_primary"] and pay["all_twenty"]]
        require(bool(wins) == matched, "The actual exact read disagrees with the qualified pre-offer list")
        if wins:
            best = min(wins, key=lambda r: (r["holder"], r["slot"], r["axes"], r["words"]))
            stop = {"status": "primary", "birth": birth, "raw_draw": draw, "holder": best["holder"], "words": best["words"],
                    "strongest": best["raw_strongest"], "knot": law, "payer": payer}
        elif lost_routes or paid_failures:
            require(all(last_alive[k][w]["live"] for k, w in lost_routes), "A required causal route was lost before the alleged stop")
            stop = {"status": "irreversible", "birth": birth, "raw_draw": draw, "knot": law, "payer": payer, "stage_sha256": digest(stage),
                    "lost_routes": sorted(lost_routes), "paid_failures": paid_failures, "prior_source_status": last_alive, "after_source_status": current,
                    "nonrecovery": {"signed": "Any later state restricts to a state of the same literal omission on old names. Adding a knot cannot create a state on these fixed old pins.",
                                    "payment": "A missing payer or invalid whole-stage check is a failure on this exact accepted prefix. A later supporter in another chronology cannot legalize that past prescribed write."}}
        else:
            last_alive = current
        actual_acceptance = {"raw_draw": draw, "knot": law, "payer": payer, "third": third, "qualified": matched}
        entry = exposure["menus"][index]["accepted"]
        equal({k: entry[k] for k in actual_acceptance}, actual_acceptance, "official menu's actual accepting raw clock")
        require((entry["decision"] is not None) == (stop is not None), "The pre-offer journal stops on a different accepted event")
        results.append({"stage": digest(stage), "birth": birth, "pre_offer_menu": menu, "actual_readings": actual,
                        "payer_failures": paid_failures, "source_status": current})
        menu = None
    equal((tuple(accepted), digest(stage), digest(raw), digest(rng.getstate())), (stated_births, tape["stage_sha256"], tape["raw_sha256"], tape["checkpoint"]["rng_state_sha256"]),
          "final physical stage hash and unaltered RNG checkpoint")
    equal((len(raw), len(accepted), MARK + len(accepted)), (len(exposure["raw_to_menu"]), len(exposure["menus"]), published["end"]), "complete raw and accepted menu coverage")
    equal(dict(counts), exposure["counts"], "all reached exposure counters")
    equal(((summed.numerator, summed.denominator), (survival.numerator, survival.denominator)),
          (exposure["sum_conditional_raw_masses"], exposure["one_minus_mass_product"]), "exact reached-offer exposure and survival product")
    require(isclose(hazard, exposure["cumulative_hazard"], rel_tol=1e-12), "The cumulative reached hazard differs")
    decision = published["decision"]
    if stop is None:
        require(len(accepted) == CAP and decision is None and issued["status"] == tape["stop"] == "cap", "An unverified terminal prefix was labeled capped")
    else:
        equal((decision["status"], issued["status"], tape["stop"]), (stop["status"], stop["status"], "observer"), "terminal disposition")
        for k in ("birth", "raw_draw", "knot", "payer"):
            equal(decision[k], stop[k], f"first terminal {k}")
        if stop["status"] == "irreversible":
            equal(sorted((r["role"], r["sign"]) for r in decision["unavailable_source_signs"]), stop["lost_routes"], "each irreversible missing ancestral return")
            equal({mapped(k): r["reason"] for k, r in decision["paid_failures"].items()}, {k: reason(r["reason"]) for k, r in stop["paid_failures"].items()},
                  "each irreversible chronological failure")
            equal(decision["stage_sha256"], stop["stage_sha256"], "irreversible-stop stage")
        else:
            equal((decision["holder"], decision["words"], decision["strongest"], decision["observed_draw"]),
                  (stop["holder"], stop["words"], stop["strongest"], True), "the first actual paid signed reading")
    summary = {"release": reference, "source_stage_sha256": digest(case["stage"]), "physical": dict(physical), "raw_replay": raw_control,
               "accepted": len(accepted), "fresh_distinctions": born, "counts": dict(counts), "sum_conditional_raw_masses": (summed.numerator, summed.denominator),
               "cumulative_hazard": hazard, "first_original_diagnostic": nearest, "stop": stop}
    path = output("history_referee.json.gz", {**summary, "accepted_menus": results, "raw_links": links}, {"elapsed_s": perf_counter() - start})
    return {"receipt": path, **{k: v for k, v in summary.items() if k not in ("raw_replay", "first_original_diagnostic", "stop")},
            "stop": None if stop is None else {k: stop[k] for k in ("status", "birth", "raw_draw", "knot", "payer")}}


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--archived-proposer", action="store_true")
    mode.add_argument("--seal", help="Issued H scientific revision, after producer release")
    args = cli.parse_args()
    print(json.dumps(archived_pilot() if args.archived_proposer else sealed_run(args.seal), separators=(",", ":")))
