"""Verify the separate, post-stop control requiring payment in all three histories."""

from collections import Counter
from hashlib import sha256
from itertools import product
import json
from subprocess import run

from fresh_control import Q, R, P, directions, funding, recipe, whole_stage
from gate_receipts import complete
from prefix_replay import RESULT, SCOPE
from reconcile import signed_private_tables, validate_paid_step
from visible_states import HERE, ROOT, git_bytes, mask, obeys, parent, read_at, require, table


RESULT_SEAL = "999c58d8497ff585a3e684cc6b5a6d3df476c244"
PLAN_SEAL = "4960259eb60f6d69e0ff42171a4d614c2e3e30d3"
SUPPLEMENT_SEAL = "93a122c2fbaa8d63f953d72d97df6e5c686fb7e0"
SUPPLEMENT_SHA = "9cc0cfd596a842a72de26144606b2815bd951f8d370c2fa44ffb8bc17f0d703f"
SUPPLEMENT_PATH = f"research/{SCOPE}/control_replay.json"


def first_payments(attempt, rosters, t, c):
    law, pair, fresh = recipe(t, c)[0]
    saved = attempt["first_payments"]
    votes = {}
    for label, roster in rosters.items():
        current = funding(roster, law, pair, fresh)
        votes[label] = current["passes"]
        external = saved[label]
        require(tuple(external["held_pair"]) == pair and external["fresh"] and external["third"] == R
                and external["passes"] == votes[label]
                and external["donors"] == [{"index": e["position"], "law": list(e["knot"])} for e in current["donors"]],
                "A saved first-source payment is drawn from a different retained history")
    return votes


def universal_projection(sponsors, private, t, c, rows):
    old_names, fresh_names = (t, c, 27), (R, P, Q)
    before_mask, after_mask = tuple(map(mask, sponsors)), tuple(map(mask, sponsors + (private,)))
    all_bits = tuple(product(range(2), repeat=3))
    for saved, values in zip(rows, all_bits, strict=True):
        state = sum(x << v for x, v in zip(values, old_names, strict=True))
        pre = [bits for bits in all_bits if obeys(state | sum(x << v for x, v in zip(bits, fresh_names, strict=True)), before_mask)]
        post = [bits for bits in all_bits if obeys(state | sum(x << v for x, v in zip(bits, fresh_names, strict=True)), after_mask)]
        prescribed = [(1 - values[1], 1 - q, q) for q in range(2)]
        require(saved["real_t_c_27"] == list(values) and saved["private_before"] == list(map(list, pre))
                and saved["private_after"] == list(map(list, post)) and saved["independent_q_lifts"] == list(map(list, prescribed))
                and all(s in pre for s in prescribed) and saved["one_extension"] == list(prescribed[1 - values[2]])
                and prescribed[1 - values[2]] in post, "Universal private projection table fails for a real three-value tuple")
    return len(all_bits)


def main():
    for old, new in ((RESULT_SEAL, PLAN_SEAL), (PLAN_SEAL, SUPPLEMENT_SEAL)):
        run(["git", "merge-base", "--is-ancestor", old, new], cwd=ROOT, check=True)
    issued = read_at(SUPPLEMENT_SEAL, SUPPLEMENT_PATH, SUPPLEMENT_SHA)
    primary = read_at(RESULT_SEAL, RESULT)["witness"]
    require(issued["source_revisions"] == {"stopped_case": RESULT_SEAL, "supplemental_plan": PLAN_SEAL},
            "The post-stop test changes its registered primary or plan")
    for path, expected in issued["source_sha256"].items():
        revision = PLAN_SEAL if path.endswith("control_replay_plan.md") else RESULT_SEAL
        require(sha256(git_bytes(revision, path)).hexdigest() == expected, "A bound input to the post-stop test differs")
    base, births, old = parent()
    offer, axes = tuple(primary["knot"]), tuple(primary["visible"])
    earlier, lower = primary["earlier_birth"], primary["starting_index"]
    rosters = {"intact": old, "omit_earlier": base + births[:earlier - 1] + births[earlier:],
               "omit_starting": base[:lower] + base[lower + 1:] + births}
    signs = [primary["word"], primary["complement"]]
    require(issued["rank"] == primary["rank"] == 148 and issued["physical_offer"] == list(offer)
            and issued["visible"] == list(axes) and issued["signed_words"] == signs
            and issued["physical_removals"] == {"omit_earlier": {"birth": earlier, "law": list(births[earlier - 1])},
                                                 "omit_starting": {"index_zero_based": lower, "law": list(base[lower])}},
            "Post-stop diagnostic uses another physical winner, signed reading, or omission")
    allowed_sources = list(directions(old, offer, axes))
    chosen = issued["selection"]
    require(issued["status"] == "first_replayable_source" and issued["sources_visited"] == len(issued["attempts"]) == 2
            and issued["eligible_source_count_before_cut_funding"] == len(allowed_sources), "Post-stop source search boundary differs")
    first_two = allowed_sources[:2]
    votes = []
    for (t, c), attempt in zip(first_two, issued["attempts"], strict=True):
        require((attempt["retained_partner"], attempt["companion"]) == (t, c), "The additional source order changed")
        votes.append(first_payments(attempt, rosters, t, c))
    require(votes[0] == {"intact": True, "omit_earlier": True, "omit_starting": False} and all(votes[1].values())
            and issued["attempts"][0]["status"] == "first_source_unfunded_in_a_cut" and issued["attempts"][1]["status"] == "passed",
            "The first source was skipped without its registered funding obstruction")

    t, c = first_two[-1]
    require((t, c) == (chosen["retained_partner"], chosen["companion"]) == (15, 7), "The selected replacement source differs")
    source = recipe(t, c)
    sponsors = tuple(law for law, _, _ in source)
    private = (t, 27, Q)
    require(chosen["sponsors_and_substitute"] == list(map(list, sponsors + (private,))) and chosen["actual_M"] == list(offer),
            "The diagnostic substitutes a different private fork or genuine M")
    bank = issued["gate_proofs"]
    used = set()
    counts = Counter()
    for label, roster in rosters.items():
        branch = issued["attempts"][1]["branches"][label]
        require(branch["passes"], "Reported post-stop arm was not paid")
        schedule = (*source, (offer, (15, 19), False), (private, (27, Q), False))
        for i, ((law, pair, fresh), event) in enumerate(zip(schedule, branch["events"], strict=True)):
            prefix = roster + sponsors[:min(i, 4)]
            observed = funding(prefix, law, pair, fresh)
            require(observed["passes"] and whole_stage(prefix + (law,))["passes"],
                    "Paid supplemental prefix fails the independent full gate")
            counts["whole_stage_model_witnesses"] += validate_paid_step(prefix, law, pair, fresh, observed, event, bank)
            counts["independent_gate_passes"] += 1
            used.add(event["gate_key"])
    require(used == set(bank) and len(used) == 18, "An issued gate is missing from the exact three-arm replay")
    controls = chosen["signed_controls"]
    require(controls["newly_restored_substitute_target_words"] == {"omit_earlier": [], "omit_starting": []},
            "New target words are incorrectly credited to the substitute")
    for label, branch in controls["contexts"].items():
        prefix = rosters[label] + sponsors
        for key, roster in (("before", prefix), ("actual_M", prefix + (offer,)), ("substitute", prefix + (private,))):
            words = table(roster, axes)
            for value, cell in branch["outer_words_and_complete_witnesses"][key].items():
                expected = key != "actual_M" or label != "intact"
                require(cell["possible"] == (value in words) == expected, "Supplemental signed result differs on the same full observed word")
                if cell["possible"]:
                    complete(cell["state_hex"], roster, axes, value)
                    counts["signed_target_complete_witnesses"] += 1
                counts["signed_target_cases"] += 1
    cuts = {k: roster for k, roster in rosters.items() if k != "intact"}
    fixed = {"signed_state_checks": {"omit_M" if k == "intact" else k: r["original_full_state_lifts"]
                                    for k, r in controls["contexts"].items()}}
    counts["private_extensions_on_fixed_old_states"] = signed_private_tables(fixed, old, sponsors, offer, private, cuts,
                                                                               primary["witnesses"], axes, t, c)
    counts["universal_local_table_rows"] = universal_projection(sponsors, private, t, c, controls["universal_local_extension"])
    return {"verdict": "same controlled physical result with a private schedule paid in both cuts", "scientific_seal": RESULT_SEAL,
            "additional_plan_seal": PLAN_SEAL, "supplement_seal": SUPPLEMENT_SEAL, "supplement_sha256": SUPPLEMENT_SHA,
            "attempted_sources": first_two, "source_funding_by_arm": votes, "selected_fresh_source": [t, c],
            "sponsors": sponsors, "substitute": private, "counts": dict(counts), "new_target_words_released_by_either_cut_with_substitute": 0}


if __name__ == "__main__":
    result = main()
    (HERE/"supplement_replay.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
