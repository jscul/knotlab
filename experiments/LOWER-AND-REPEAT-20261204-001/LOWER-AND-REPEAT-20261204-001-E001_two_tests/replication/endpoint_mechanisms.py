"""Retrospective four-withdrawal tests on all original words fixed by the actual birth 198."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

import causal


HERE = Path(__file__).resolve().parent
FAMILY = HERE.parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name / "replication"
DEST = OUT / "endpoint_mechanisms.json"
SOURCES = {
    "followup.json":"ab256c6415f8364be2fba11608ec1a1f4cc4f60756ac1da01f58c4f901c61511",
    "endpoint_census.json":"7e04fce2f1ee68ac1591c676cf26c29b181b779557dcaacef67cd920db00e596",
    "causal.json":"b25173ad03b7f9182447baa94338881c6e07997ad4c149fe55877f07c5192d13",
}
SETTINGS = ("neither","older_only","newer_only","both")


def get(name):
    data = (OUT/name).read_bytes()
    assert sha256(data).hexdigest() == SOURCES[name]
    return json.loads(data)


def masks(signed):
    shared = signed["shared_values_by_roster"]
    return tuple(shared[key]["mask"] for key in SETTINGS) + (
        signed["older_partners_without_either"]["mask"], signed["newer_partners_without_either"]["mask"])


def opposed(values):
    neither, older, newer, both, first_pair, second_pair = values
    if (neither,both) != (3,0):
        return False
    return (first_pair,second_pair,older,newer) in ((1,8,2,1),(8,1,1,2))


def short_rows(result):
    return {row["earlier_birth"]:[masks(x) for x in row["by_excluded_sign"].values()] for row in result["candidates"]}


def score_all():
    history, census, prospective = get("followup.json"), get("endpoint_census.json")["observations"], get("causal.json")
    assert census["source_sha256"] == SOURCES["followup.json"] and census["disappeared_original_inputs"] == 0
    assert history["terminal_birth"] == prospective["trigger_birth"] == 198 and history["holder"] == 30
    base, births = (tuple(map(tuple,history[k])) for k in ("base","births"))
    holder = history["holder"]
    changed = {int(w,16):int(post[-1]) for w,pre,post in census["changed_words"][1:]
               if pre == "open" and post in ("fixed_0","fixed_1")}
    assert len(changed) == census["formerly_open_newly_fixed"] == 54
    lower = sorted(w for w in changed if w < (causal.ORIGINAL_MASK ^ w))
    assert len(lower)*2 == len(changed) and all(changed[causal.ORIGINAL_MASK^w]==1-changed[w] for w in lower)
    trigger = set(births[-1])
    candidates = []
    for step, knot in enumerate(births[:-1],1):
        intersection = trigger.intersection(knot)
        if len(intersection) != 1:
            continue
        shared, = intersection
        candidates.append({"earlier_birth":step, "earlier_knot":knot, "shared_name":shared,
                           "earlier_partners":[i for i in knot if i != shared],
                           "new_partners":[i for i in births[-1] if i != shared],
                           "both_omit_holder":holder not in knot and holder not in trigger})
    assert len(candidates) == 15
    candidate_ids = [row["earlier_birth"] for row in candidates]
    patterns, per_pair, witnesses, matches, first_by_pattern, classification = {}, [], {}, Counter(), {}, Counter()
    strict_ids, restored = {r["earlier_birth"] for r in candidates if r["both_omit_holder"]}, Counter()
    clocks, raw_keys, query_count = [], [], 0
    for w in lower:
        start = perf_counter()
        complement = causal.ORIGINAL_MASK^w
        words = (w,complement)
        full = causal.analyze(base,births,holder,words)
        clocks.append(perf_counter()-start)
        assert full["stage_sha256"] == history["stage_sha256"] and full["outcome"] == "resolved"
        assert [r["earlier_birth"] for r in full["candidates"]] == candidate_ids
        assert [t["after"]["mask"] for t in full["target_inputs"]] == [1 << changed[q] for q in words]
        if tuple(history["targets"]) == words:
            assert short_rows(full) == short_rows(prospective)
        query_count += full["counts"]["sat_queries"]
        selected_ids, single_ids, refs = [], [], []
        for descriptor,analysis in zip(candidates,full["candidates"],strict=True):
            earlier = analysis["earlier_birth"]
            signs = [causal.signed_key(q,1-changed[q]) for q in words]
            left,right = (masks(analysis["by_excluded_sign"][key]) for key in signs)
            assert all(causal.complement_mask(x,n) == y for x,y,n in zip(left,right,(1,1,1,1,2,2),strict=True))
            assert opposed(left) == opposed(right) == analysis["opposes_on_every_lost_sign"]
            complete = left+right
            refs.append(patterns.setdefault(complete,len(patterns)))
            if left[2]:
                assert right[2] and analysis["restores_every_lost_sign_by_earlier_deletion"]
                single_ids.append(earlier)
                restored[earlier] += 1
            if not opposed(left):
                continue
            selected_ids.append(earlier)
            matches[earlier] += 1
            # Keep full signed terminal witnesses for each cognate candidate, in
            # both orientations when the smaller original can have either demand.
            key = (earlier,1-changed[w],left[4],left[5])
            if key not in witnesses:
                witnesses[key] = {"targets_hex":[causal.input_hex(q) for q in words],
                                  "lost_signs":[1-changed[q] for q in words],
                                  "terminal_target_states":full["target_inputs"], "candidate":descriptor,
                                  "four_withdrawals_and_partners":analysis["by_excluded_sign"]}
        strict = sorted(strict_ids.intersection(selected_ids))
        additionally = [step for step in selected_ids if step != 104]
        classification["match_104"] += 104 in selected_ids
        classification["match_any_other_candidate"] += bool(additionally)
        classification["match_any_with_both_knots_omitting_holder"] += bool(strict)
        classification["unexplained"] += not selected_ids
        classification["only_104"] += selected_ids == [104]
        classification["104_and_another"] += 104 in selected_ids and bool(additionally)
        classification["other_only"] += bool(selected_ids) and 104 not in selected_ids
        classification["no_match_but_single_deletion_restored"] += not selected_ids and bool(single_ids)
        first_by_pattern.setdefault(tuple(selected_ids), causal.input_hex(w))
        raw_keys.append([w,selected_ids,single_ids])
        per_pair.append({"originals":[causal.input_hex(q) for q in words],"surviving_holder":[changed[q] for q in words],
                         "candidate_mask_indices":refs,"matches":selected_ids,"single_earlier_deletions_restoring":single_ids})
    assert classification["only_104"]+classification["104_and_another"]+classification["other_only"]+classification["unexplained"] == len(lower)
    assert all(len(row["candidate_mask_indices"]) == len(candidates) for row in per_pair)
    return {
        "evidence_role":"Retrospective endpoint explanation of every newly fixed complete original input. One input pair had been selected before the continuation.",
        "source_sha256":SOURCES,"trigger_birth":len(births),"trigger_knot":births[-1],"holder":holder,
        "preselected_originals":[causal.input_hex(w) for w in history["targets"]],
        "input_pairs":len(lower), "input_words":len(changed),"earlier_candidates":len(candidates),
        "candidate_pair_tests":len(lower)*len(candidates),"signed_candidate_tests":len(changed)*len(candidates),
        "literal_sat_queries":query_count,"complement_check":"All six masks were literally computed on both losing signs and compared bit for bit after complementation.",
        "pair_counts":dict(classification),
        "per_candidate_counts":[{"earlier_birth":e,"matched_pairs":matches[e],"single_deletion_restored_pairs":restored[e]} for e in candidate_ids],
        "candidate_descriptors_in_receipt_order":candidates,
        "mask_order_per_input":[*SETTINGS,"older_pair_neither","newer_pair_neither"],
        "mask_encoding":"Each pattern contains the six masks on the numerically smaller input, then six on its complement. For the shared name, bits 0 and 1 denote values 0 and 1. For two partners, bits 0 through 3 denote 00, 01, 10 and 11 in the candidate descriptor's order.",
        "mask_patterns_in_index_order":list(patterns),"per_pair":per_pair,
        "candidate_pattern_representatives":[{"matches":k,"first_smaller_original":w} for k,w in first_by_pattern.items()],
        "complete_witness_examples":list(witnesses.values()),
        "ordered_matches_and_single_deletions_sha256":causal.digest(raw_keys),
        "causal_checker_sha256":sha256(Path(causal.__file__).read_bytes()).hexdigest(),
        "producer_sha256":sha256(Path(__file__).read_bytes()).hexdigest()
    }, {"first_pair_pilot_seconds":round(clocks[0],6),"all_pairs_seconds":round(sum(clocks),6)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("run","verify"))
    mode = parser.parse_args().mode
    scored,timing = score_all()
    scored = json.loads(json.dumps(scored))
    if mode == "run" and not DEST.exists():
        with DEST.open("x") as out:
            json.dump({"observations":scored,"resource":timing},out,separators=(",",":"))
            out.write("\n")
    assert json.loads(DEST.read_bytes())["observations"] == scored
    print(json.dumps({"pair_counts":scored["pair_counts"],"per_candidate":scored["per_candidate_counts"],
                      "patterns":len(scored["mask_patterns_in_index_order"]),"witness_examples":len(scored["complete_witness_examples"]),
                      "pairs_sha256":scored["ordered_matches_and_single_deletions_sha256"],"timing":timing}),flush=True)
