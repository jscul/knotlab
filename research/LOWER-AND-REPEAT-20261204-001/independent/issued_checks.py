"""Check all published lower rows and the separate history's terminal original-word census."""

from collections import Counter
from hashlib import sha256
import json

from lower import HERE, INPUTS, ORIGINALS, SEALED_SHA, admitted, archived_actual, atomic_record, exact, four_name_tables, require
from referee import projected_holder, signed_twins
from followup_audit import FOLLOWUP_SEAL, FOLLOWUP_SHA, MASK
from replication import ARTIFACT, git_bytes


def verify_lower_publication():
    expected = json.loads((HERE / "lower_actual.json").read_bytes())
    lower = ARTIFACT / "lower/actual"
    recorded = json.loads((lower / "paths.json").read_bytes())
    base, births = archived_actual()
    pre, post = base + births[:-1], base + births
    require(recorded["source_sha256"] == SEALED_SHA and recorded["stage_before_sha256"] == exact.stamp(pre)
            and recorded["stage_after_sha256"] == exact.stamp(post), "A published lower table changes the sealed roster")
    for order, row in expected["two_intact_paths"].items():
        original = recorded["orders"][order]
        require(original["support"] == row["choice"]["support"], "An emitted final support differs from the independent greedy outcome")
        for given, own in zip(original["attempts"], row["choice"]["steps"], strict=True):
            require((given["omitted"], given["accepted"], given["before"]["holder_masks"], given["after"]["holder_masks"])
                    == (own["attempted_drop"], own["dropped"], [3, 3], own["post_masks"]), "A stored attempted pin removal differs")
    checked = 0
    emitted = []
    for rank, (scored, source) in enumerate(zip(expected["scored_panels"], recorded["scoring_order"], strict=True), 1):
        support = tuple(scored["support"])
        relative = {"rank": rank, "drops": scored["successful_drops"], "order": scored["first_path"], "support": list(support)}
        require(source == relative, "The published schedule skips or reorders partial-input sets")
        path = lower / f"support-{rank:02d}.json"
        raw = path.read_bytes()
        filed = json.loads(raw)
        require(filed["scoring"] == relative and filed["source_sha256"] == SEALED_SHA and filed["support"] == list(support)
                and filed["released_start_by_bin"] == [scored["panel"]["released"], scored["panel"]["released"]],
                "A saved lower panel or its reported releases differs")
        for when, stage in (("before", pre), ("after", post)):
            answer = four_name_tables(stage, support, filed["holder"], births[-1])
            require([list(row) for row in answer] == filed["intact_four_place_words"][when], "An intact four-name projection disagrees")
        for official, literal in zip(filed["deletions"], scored["panel"]["cases"], strict=True):
            index = literal["index"]
            require((official["index"], official["knot"], official["holder_masks"]) == (index, literal["lower_knot"], literal["holder_masks"]),
                    "A published individual lower deletion's four signs differ")
            after = base[:index] + base[index+1:] + births
            for i, states in enumerate(official["states_by_bin_then_holder"]):
                require(sum(1 << bit for bit,value in enumerate(states) if value is not None) == literal["holder_masks"][i],
                        "A saved full deletion state names the wrong signed cell")
                for bit, value in enumerate(states):
                    if value is None:
                        continue
                    state = int(value, 16)
                    require((state >> filed["holder"]) & 1 == bit and exact.as_word(state, support) == exact.as_word(ORIGINALS[i], support)
                            and all(admitted(state, law) for law in after), "A published surviving lower-deletion model is invalid")
                    checked += 1
        emitted.append({"rank": rank, "source_sha256": sha256(raw).hexdigest()})
    return {"all_published_lower_panels": len(emitted), "native_signed_deletion_queries": expected["all_4_signed_lower_queries"],
            "saved_surviving_deletion_states_checked": checked, "paths_and_actual_projection_tables_verified": True, "source_files": emitted}


def verify_replication_endpoint():
    f = ARTIFACT / "replication/followup.json"
    follow = json.loads(git_bytes(f, FOLLOWUP_SEAL, FOLLOWUP_SHA))
    census = json.loads((ARTIFACT / "replication/endpoint_census.json").read_bytes())["observations"]
    require((census["source_sha256"], census["source_seal"], census["holder"], census["trigger"])
            == (FOLLOWUP_SHA, FOLLOWUP_SEAL, follow["holder"], follow["trigger_knot"]), "The issued endpoint census refers to a different source")
    base = exact.raw_knots(follow["base"])
    births = exact.raw_knots(follow["births"])
    holder = follow["holder"]
    entry = []
    mappings = {}
    for age in (len(births) - 1, len(births)):
        stage = base + births[:age]
        projection = projected_holder(stage, holder)
        counts = Counter(projection.values())
        require(census["by_birth"][str(age)] == {"feasible_full_originals": len(projection),
                "signed_original_outputs": counts[1] + counts[2] + 2 * counts[3], "fixed_0": counts[1], "fixed_1": counts[2],
                "fixed_total": counts[1] + counts[2], "open": counts[3]}, "An issued endpoint original-input count disagrees")
        counterpart = census["global_twin"][str(age)]
        a, b = counterpart["holder_zero_state"], counterpart["holder_one_state"]
        difference = signed_twins((a,b), stage, holder)
        require(not counterpart["globally_determined"] and int(a,16) & MASK == int(counterpart["common_original_input"],16)
                and projection[int(a,16) & MASK] == 3 and [x for x in exact.names(stage) if difference >> x & 1] == counterpart["differing_names"],
                "The published global paired state has the wrong original word or differing distinctions")
        mappings[age] = projection
        entry.append({"birth": age, "feasible_original_words": len(projection), "open_words": counts[3]})
    before, after = (mappings[age] for age in sorted(mappings))
    rows = [[word, prior, after.get(word, 0)] for word, prior in sorted(before.items())]
    require(after.keys() <= before.keys() and exact.stamp(rows) == census["ordered_projection_sha256"],
            "An individual original word or sign transition differs from the published endpoint")
    return {"endpoint_counts": entry, "recomputed_original_word_identities": len(rows), "exact_all_word_transition_sha256": exact.stamp(rows),
            "changed_original_words": [row for row in rows if row[1] != row[2]], "global_opposition_verified_at_both_stages": True}


if __name__ == "__main__":
    result = {"lower": verify_lower_publication(), "replication_endpoint": verify_replication_endpoint()}
    path = HERE / "issued_checks.json"
    atomic_record(path, result)
    print(path)
