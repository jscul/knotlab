"""Replay the sealed selection, every preceding terminal exclusion, and the fixed spacing."""

import argparse
from base64 import b64decode
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random
from time import perf_counter
from zlib import decompress

from pysat.solvers import Glucose3

from calibrate import BASE_SHA, EXPECTED, SOURCE
from core import (ALL3, NAE3, HERE, ROOT, Projection, as_word, canonical, compatible_reading,
                  gate_and_prefixes, names, nae, pins, raw_knots, reading_rows, reading_varies,
                  reference_panel, shortest, stamp, such_pairs, valid, private_panel)


GROWTH = (ROOT / "artifacts/FOUR-FROM-A-GROWN-LAYER-20261204-001"
          / "FOUR-FROM-A-GROWN-LAYER-20261204-001-E001_independent_start/growth")
SEALED_SHA = "fcefe92e597029de1f42e53bd889b72b1aeeb1e8b89f36cd59bde084cb1d35a9"
SEED = 202612040400000
HORIZON = 600
ORIGINAL_NAMES = tuple(range(27))


def sha_file(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def evidence(encoded, checksum):
    raw = decompress(b64decode(encoded, validate=True))
    if sha256(raw).hexdigest() != checksum:
        raise ValueError("Compressed history or counterexample bytes do not match the receipt")
    return json.loads(raw)


def load_selection(path):
    if sha_file(path) != SEALED_SHA:
        raise ValueError("The supplied selection is not the sealed choice")
    selected = read(path)
    if sha_file(SOURCE) != EXPECTED:
        raise ValueError("The archived start source changed")
    base = raw_knots(selected["base"])
    births = raw_knots(selected["births"])
    use = selected["use"]
    holder = selected["holder"]
    prefix = raw_knots(selected["pre_use_stage"])
    if (stamp(sorted(base)) != BASE_SHA or base != raw_knots(read(SOURCE)["rows"][0]["thinned list"])
            or stamp(base) != selected["base_sha256"] or stamp(births) != selected["births_sha256"]
            or prefix != base + births[:use - 1] or stamp(prefix) != selected["pre_use_stage_sha256"]
            or holder != selected["output"] or holder != selected["pre_use_real_holder"]
            or holder in ORIGINAL_NAMES or holder not in names(births[:use - 1]) or holder not in births[use - 1]
            or births[use - 1] != tuple(selected["joining"]) or selected["case"] != f"h{selected['history_index']:04d}"
            or selected["seed"] != SEED + selected["history_index"] or selected["weighting"] != "W_pair"
            or len(births) != selected["horizon"] or len(births) != HORIZON or selected["old_probability"] != 0.9
            or selected["cadence"] != 1):
        raise ValueError("The raw archive, chosen prefix, or frozen seed scope disagrees with the selection")
    if any(sha_file(ROOT / p) != fingerprint for p, fingerprint in selected["source_digests"].items()):
        raise ValueError("A source file changed after the selection was sealed")
    control_path = ROOT / selected["control_path"]
    if sha_file(control_path) != selected["control_sha256"]:
        raise ValueError("The control file is not the one selected before the spacing")
    control = read(control_path)
    identity = (selected["case"], selected["births_sha256"], use, holder, selected["order"])
    if identity != tuple(control[key] for key in ("case", "births_sha256", "use", "output", "order")):
        raise ValueError("The sealed control belongs to a different candidate")
    return selected, base, births, prefix, control["result"]


def evidence_for_history(index, base, record):
    births = raw_knots(evidence(record["births_zlib"], record["births_sha256"]))
    witnesses = evidence(record["twins_zlib"], record["twins_sha256"])
    if (record["case"] != f"h{index:04d}" or record["index"] != index or record["seed"] != SEED + index
            or record["base_sha256"] != stamp(base) or record["weighting"] != "pair" or record["old_probability"] != 0.9
            or record["cadence"] != 1 or record["accepted_births"] != HORIZON or len(births) != HORIZON):
        raise ValueError("A ranked history does not preserve the dispatch or raw source identities")
    gate = gate_and_prefixes(base, births)
    full = base + births
    width = max(names(full)) + 1
    ever_varies = 0
    for one, two in witnesses:
        a, b = int(one, 16), int(two, 16)
        if (min(a, b) < 0 or max(a, b).bit_length() > width or as_word(a, ORIGINAL_NAMES) != as_word(b, ORIGINAL_NAMES)
                or not valid(a, full) or not valid(b, full)):
            raise ValueError("A ranked terminal counterexample is invalid")
        ever_varies |= a ^ b
    counted = record["determination"]
    fixed = sorted(x for x in range(len(ORIGINAL_NAMES), width) if not ever_varies & (1 << x))
    if fixed != [r["output"] for r in counted["determined"]] or counted["examined"] != width - len(ORIGINAL_NAMES):
        raise ValueError("A fresh name is missing a counterexample or a determination record")
    uses = []
    for holder in counted["determined"]:
        x = holder["output"]
        incident = [i for i, k in enumerate(births, 1) if x in k]
        t = holder["determined_at"]
        if (not incident or incident[0] != holder["first_seen"] or not incident[0] <= t <= HORIZON
                or reading_varies(base + births[:t], ORIGINAL_NAMES, x)
                or (t > incident[0] and not reading_varies(base + births[:t - 1], ORIGINAL_NAMES, x))):
            raise ValueError("A recorded determination begins at a different birth")
        later = [j for j in incident if j > t]
        if later != holder["later_uses"]:
            raise ValueError("The history omitted or inserted a later use of its fresh holder")
        uses.extend([j, x] for j in later)
    if sorted(uses) != record["uses_to_test"]:
        raise ValueError("Registered later use order differs from the independent eligibility ledger")
    return births, {"case": record["case"], "raw_sha256": record["births_sha256"], "gate": gate,
                    "counterexample_pairs": len(witnesses), "terminal_undetermined": width - 27 - len(fixed),
                    "terminal_determined": fixed, "eligible_uses": sorted(uses)}


def draw_stream(seed, base, births, counted):
    """Match each archived accepted offer against its deterministic raw draw stream."""
    rng = Random(seed)
    held = such_pairs(base)
    width = max(names(base)) + 1
    seen = set(base)
    probes = {"raw_offers": 0, "repeat_offers": 0, "rejected_offers": 0}
    for desired in births:
        pool = sorted(held)
        while probes["raw_offers"] < counted["raw_offers"]:
            a, b = rng.choice(pool)
            c = rng.randrange(width) if rng.random() < 0.9 else width
            proposal = tuple(sorted((a, b, c)))
            probes["raw_offers"] += 1
            if c in (a, b) or proposal in seen:
                probes["repeat_offers"] += 1
                continue
            if proposal == desired:
                break
            probes["rejected_offers"] += 1
        else:
            raise ValueError("A recorded accepted offer cannot be found in the frozen seed stream")
        held.update(combinations(desired, 2))
        seen.add(desired)
        width = max(width, desired[-1] + 1)
    if any(probes[k] != counted[k] for k in probes):
        raise ValueError("Seeded draw counts differ from the history receipt")
    return probes


def verified_order(selected, base, selected_births, selected_control):
    history_dir = GROWTH / "histories"
    ledger = []
    for index in range(selected["history_index"] + 1):
        name = f"h{index:04d}"
        path = history_dir / f"{name}.json"
        raw = read(path)
        births, row = evidence_for_history(index, base, raw)
        row["file_sha256"] = sha_file(path)
        row["seeded_draw_stream"] = draw_stream(raw["seed"], base, births, raw["growth"])
        if index < selected["history_index"] and row["eligible_uses"]:
            raise ValueError("This sealed case has an earlier eligible history needing independent panels")
        if index == selected["history_index"]:
            if (births != selected_births or ROOT / selected["history_path"] != path or not row["eligible_uses"]
                    or row["eligible_uses"][0] != [selected["use"], selected["holder"]]
                    or selected["order"] != "ascending"):
                raise ValueError("An earlier eligible cell or comparator order precedes this selection")
        ledger.append(row)
    current_summary = read(GROWTH / "summary.json")
    if (current_summary["ranked_histories"] != len(ledger) or current_summary["status"] != "selected"
            or current_summary["stopping_record"]["sha256"] != SEALED_SHA or current_summary["readings"]["readings_examined"] != 1
            or not selected_control["verified"]):
        raise ValueError("The ranking summary or recorded accepted comparison differs")
    return {"ranked": ledger, "candidate_order": [selected["history_index"], selected["use"], selected["holder"], selected["order"]],
            "first_nine_have_no_eligible_uses": True}


def reading_choice(prefix, holder, order):
    support = ORIGINAL_NAMES
    if reading_varies(prefix, support, holder):
        raise ValueError("The selected holder is not determined before use")
    for name in sorted(support, reverse=order == "descending"):
        smaller = tuple(x for x in support if x != name)
        if not reading_varies(prefix, smaller, holder):
            support = smaller
    if any(not reading_varies(prefix, tuple(x for x in support if x != name), holder) for name in support):
        raise ValueError("The greedily derived support is not inclusion-minimal")
    return support


def verify_actual(selection, base, births, support, prefix, control):
    use, holder = selection["use"], selection["holder"]
    prev, join = births[:use - 1], births[use - 1]
    table = compatible_reading(reading_rows(prefix, support, holder))
    answer = reference_panel(base, prev, join, support, holder, table)
    if (not control["intact_function"]["exhaustive"] or table != control["intact_function"]["words"]
            or answer["before"] != ALL3 or answer["after"] != NAE3 or not answer["indispensable"]
            or list(answer["before"]) != control["panel"]["before"] or list(answer["after"]) != control["panel"]["after"]
            or answer["indispensable"] != selection["needed_start"] or answer["indispensable"] != control["panel"]["needed_start"]
            or selection["deletion_witnesses"] != control["panel"]["deletion_witnesses"]
            or [{'index': i, 'members': list(base[i])} for i in answer["indispensable"]] != selection["indispensable_starting_knots"]):
        raise ValueError("The sealed intact reading or independent real deletion panel disagrees")
    width = max(names(prefix + (join,))) + 1
    release = {"000": {}, "111": {}}
    rounds = selection["deletion_witnesses"]
    for key, words in rounds.items():
        index = int(key)
        if set(words) != {"000", "111"}:
            raise ValueError("Unbalanced stored equal-word witnesses")
        keep = base[:index] + base[index + 1:] + prev + (join,)
        states = {}
        for word, witness in words.items():
            current, intact = (int(witness[key], 16) for key in ("current_hex", "intact_hex"))
            stated_input = witness["support_word"]
            if (min(current, intact) < 0 or max(current, intact).bit_length() > width or tuple(witness["law"]) != base[index]
                    or not valid(current, keep) or valid(current, (base[index],)) or not valid(intact, prefix)
                    or as_word(intact, support) != stated_input or as_word(current, support) != stated_input
                    or as_word(intact, (holder,)) != word[0] or as_word(current, (holder,)) == word[0]
                    or as_word(current, (x for x in join if x != holder)) != word[:2] or table.get(stated_input) != int(word[0])):
                raise ValueError("One of the fixed two-state real releases does not fit the raw history")
            states[word] = (current, intact)
            release[word][index] = {"state_hex": hex(current), "support_word": stated_input}
        if any(a ^ b != (1 << width) - 1 for a, b in zip(states["000"], states["111"], strict=True)):
            raise ValueError("Stored real releases are not the declared exact complements")
    if sorted(release["000"]) != answer["indispensable"]:
        raise ValueError("The raw release witnesses do not cover the precise lower-law panel")
    answer["canonical"] = canonical(join, answer["after"])
    answer["realized_input_words"] = len(table)
    return answer, table, release


def unoffered_after_pair_closure(initial, additions):
    held = such_pairs(initial)
    pending = additions
    while True:
        later = []
        for knot in pending:
            pairs = such_pairs((knot,))
            if held & pairs:
                held.update(pairs)
            else:
                later.append(knot)
        if len(later) == len(pending):
            return tuple(later)
        pending = tuple(later)


def verify_private(selection, base, births, support, prefix, table, release, answer):
    holder, use = selection["holder"], selection["use"]
    join, previous = births[use - 1], births[:use - 1]
    prior = answer["private"]
    if not prior["matched"] or not prior["gates"]["before"] or not prior["gates"]["after"]:
        raise ValueError("The sealed private receipt did not pass its two endpoint gates")
    indices = prior["private_source_indices"]
    source = tuple(prefix[i] for i in indices)
    rename = {int(x): y for x, y in prior["private_name_map"].items()}
    original_names = set(names(prefix + (join,)))
    hidden = set(names(source)) - set(support) - {holder}
    private = raw_knots(prior["private_laws"])
    remapped = tuple(tuple(sorted(rename.get(x, x) for x in knot)) for knot in source)
    if (len(set(indices)) != len(indices) or sorted(indices) != indices or min(indices) < 0
            or set(rename) != hidden or len(set(rename.values())) != len(rename) or set(rename.values()) & original_names
            or private != remapped or set(private) & set(base)):
        raise ValueError("The private recipe overwrote an old name or silently restored one of the actual starting knots")
    fresh_pairs = Counter(pair for knot in private for pair in combinations(knot, 2) if set(pair) <= set(rename.values()))
    repeated = [[*pair, count] for pair, count in sorted(fresh_pairs.items()) if count >= 2]
    if not repeated or repeated != prior["privately_repeated_pairs"]:
        raise ValueError("No genuinely repeated private pair was established")
    alone = compatible_reading(reading_rows(private, support, holder))
    if prior["template"]["core"] != "exact_domain" or alone != table:
        raise ValueError("The selected private core in isolation does not reproduce the exact reading domain")
    sponsor = () if prior["retained_sponsor"] is None else raw_knots((prior["retained_sponsor"],))
    if sponsor and (sponsor[0] not in previous or holder not in sponsor[0] or len(set(sponsor[0]) & set(join)) != 2):
        raise ValueError("The documented retained sponsor was not an earlier incident knot supporting the real join")
    retained = tuple(k for k in previous if holder not in k) + sponsor
    private_new = tuple(k for k in private if k not in base + retained)
    anchors = raw_knots(prior["paid_or_fresh_anchors"])
    additions = raw_knots(prior["added_comparator_laws"])
    if len(retained) != prior["retained_previous_births"] or retained + private_new + anchors != additions:
        raise ValueError("The control does not preserve exactly its declared real nonincident laws and anchors")
    result = private_panel(base, previous, additions, join, support, holder, table, release["000"])
    other_polarity = private_panel(base, previous, additions, join, support, holder, table, release["111"], strict_prefix=False)
    if (result["other_words_realized"] or other_polarity["other_words_realized"]
            or list(map(list, result["held_pairs_at_join"])) != prior["previous_held_pairs_at_use"]
            or result["gate"]["prefixes_certified_including_start"] != len(additions) + 2
            or prior["written_prefixes"]["prefixes_certified"] != len(additions) + 1
            or prior["whole_releases_preserved"] != 2 * len(release["000"])):
        raise ValueError("The written private context, exact domain, or whole witness count differs")
    old_names = tuple(x for x in names(prefix + (join,)) if x != holder)
    for equal, cases in release.items():
        for k, witness in cases.items():
            known = prior["release_matches"][str(k)][equal]
            saved = int(witness["state_hex"], 16)
            extension = int(known["whole_extension_hex"], 16)
            kept = base[:k] + base[k + 1:] + additions
            if (not known["whole_before"] or known["whole_after"] or known["support_word"] != witness["support_word"]
                    or as_word(saved, old_names) != as_word(extension, old_names) or not valid(extension, kept)
                    or as_word(extension, (holder,)) != equal[0] or valid(extension, (join,))):
                raise ValueError("A stored private extension fails to preserve every other real name")
    result["other_polarity_extensions"] = other_polarity["all_real_deletions_retained_before_private_join"]
    result["privately_copied_lower_indices"] = [i for i in indices if i < len(base)]
    result["privately_repeated_pairs"] = repeated
    result["retained_real_births"] = len(retained)
    held_pair_exclusions = unoffered_after_pair_closure(base + retained, private_new + anchors + (join,))
    new_laws_only = tuple(k for k in private_new if k not in previous)
    reduced = unoffered_after_pair_closure(base + retained, new_laws_only + anchors + (join,))
    if list(map(list, reduced)) != prior["unreachable_listed_laws_after_retained_births"]:
        raise ValueError("The published reduced-roster reachability exclusions differ from independent pair closure")
    result["isolated_private_core_words"] = len(alone)
    result["diagnostic_pair_closure"] = {"unreachable_full_written_roster": len(held_pair_exclusions),
                                         "unreachable_producer_reduced_roster": len(reduced),
                                         "older_births_reintroduced_by_core": sorted(set(private_new) - set(new_laws_only)),
                                         "meaning": "Held-pair support closure without whole-stage gate or fresh-name order. The registered diagnostic needs support at its final join only."}
    failed = next(r for r in prior["attempts"] if r["core_order"] == "ascending" and r["funding"] == "first_original")
    initial_payer = next(k for k in previous if holder in k and len(set(k) & set(join)) == 2)
    earlier_real = tuple(k for k in previous if holder not in k) + (initial_payer,)
    variation = earlier_real + tuple(k for k in private if k not in base + earlier_real)
    counts = Counter()
    focus = tuple(sorted(set(support) | (set(join) - {holder})))
    for equal, cases in release.items():
        for k, witness in cases.items():
            raw_state = int(witness["state_hex"], 16)
            clauses = list(nae(base[:k] + base[k + 1:] + variation))
            with Glucose3(bootstrap_with=clauses) as solver:
                for label, trace_names in (("matched_support_ports", focus), ("matched_whole", old_names)):
                    arguments = pins(trace_names, as_word(raw_state, trace_names)) + pins((holder,), equal[0])
                    counts[label] += solver.solve(assumptions=arguments)
    if any(counts[k] != failed[k] for k in counts) or counts["matched_whole"] >= failed["required"]:
        raise ValueError("The rejected earlier control differs in fixed-release coverage")
    result["earlier_sponsor_counterexample"] = {"sponsor": initial_payer, **dict(counts), "required": failed["required"]}
    return result


def spacing(selection, prefix):
    lower = selection["indispensable_starting_knots"]
    members = sorted({x for knot in lower for x in knot["members"]})
    distances = {}
    with Projection(prefix) as reader:
        for x in members:
            distances[x] = shortest(reader, (selection["holder"], x))
        rate = {"raw_models": len(reader.states), "extra_exact_queries": reader.queries}
    whole = []
    for law in lower:
        ds = [distances[x].get("bond_distance") for x in law["members"]]
        whole.append({**law, "distance": ds, "qualifies": all(d == 4 for d in ds) if any(d is not None and d < 4 for d in ds) else None})
    return {"stage_sha256": stamp(prefix), "pair_count": len(distances), "lower_laws": whole,
            "member_distances": distances, "whole_at_four": sum(k["qualifies"] is True for k in whole), **rate}


def secondary_spacing(selection, base, prefix, path):
    report = read(path)
    holder = selection["holder"]
    if (report["selection_sha256"] != SEALED_SHA or report["case"] != selection["case"]
            or report["holder"] != holder or tuple(report["name_order"]) != names(prefix)):
        raise ValueError("The secondary distance table was read from a different selection")
    preserved = [int(raw, 16) for raw in report["full_state_hex"]]
    if any(state < 0 or state.bit_length() > len(report["name_order"]) or not valid(state, prefix) for state in preserved):
        raise ValueError("A secondary stored state violates the real pre-use stage")
    if [p["member"] for p in report["pairs"]] != list(ORIGINAL_NAMES):
        raise ValueError("The secondary diagnostic omitted or repeated a starting distinction")
    distances = {}
    with Projection(prefix) as reader:
        for claim in report["pairs"]:
            member = claim["member"]
            result = shortest(reader, (holder, member))
            distance = result.get("bond_distance")
            if distance != claim["lower_distance"] or distance != claim["upper_distance"] or distance is None:
                raise ValueError("An independently measured secondary minimum differs")
            support = tuple(claim["bond"]["support"])
            trial = reader.table(support)
            claimed_map = claim["bond"]["allowed_words_to_state_index"]
            if (not set((holder, member)) <= set(support) or len(support) != distance + 1 or trial["kind"] != "bond"
                    or set(trial["words"]) != set(claimed_map)
                    or sum(1 << int(word, 2) for word in trial["words"]) != int(claim["bond"]["allowed_mask"], 16)
                    or any(as_word(preserved[i], support) != word for word, i in claimed_map.items())):
                raise ValueError("A secondary claimed minimum witness differs from its exact raw table")
            distances[member] = distance
        for clue in report["constrained_subsets"]:
            if clue["missing_word"] in reader.words(tuple(clue["support"])):
                raise ValueError("A claimed constrained secondary support admits the declared missing word")
        used_sat = reader.queries
    whole = []
    for i, knot in enumerate(base):
        ds = tuple(distances[x] for x in knot)
        whole.append({"index": i, "members": knot, "distances": ds, "all_four": "yes" if set(ds) == {4} else "no"})
    classes = Counter(whole_row["all_four"] for whole_row in whole)
    counts = {str(k): v for k, v in sorted(Counter(distances.values()).items())}
    official = [(row["index"], tuple(row["members"]), row["all_four"]) for row in report["lower_knots"]]
    if (official != [(row["index"], row["members"], row["all_four"]) for row in whole]
            or classes != report["counts_by_whole_knot"] or counts != report["counts_by_exact_distance"]):
        raise ValueError("The secondary whole-knot counts or raw source rows disagree")
    return {"scope": "Postselection all-start diagnostic on the same sealed real prefix", "source_sha256": sha_file(path),
            "counts_by_distance": counts, "counts_by_whole_knot": dict(classes), "member_distances": distances,
            "all_lower_laws": whole, "states_checked": len(preserved), "supplemental_sat_queries": used_sat}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selection", type=Path, default=GROWTH / "selection.json")
    args = parser.parse_args()
    started = perf_counter()
    selected, base, births, prefix, control = load_selection(args.selection)
    support = reading_choice(prefix, selected["holder"], selected["order"])
    if list(support) != selected["support"] or list(support) != control["support"]:
        raise ValueError("The independently pruned reading does not match the frozen candidate")
    order = verified_order(selected, base, births, control)
    actual, table, release = verify_actual(selected, base, births, support, prefix, control)
    private = verify_private(selected, base, births, support, prefix, table, release, control)
    measured = spacing(selected, prefix)
    diagnostic = secondary_spacing(selected, base, prefix, HERE.parent / "whole_start.json")
    result = {"sealed_sha256": SEALED_SHA, "source_prefix_sha256": selected["pre_use_stage_sha256"], "reading": support,
              "selection_order": order, "actual": actual, "private": private, "spacing": measured, "secondary": diagnostic,
              "seconds": round(perf_counter() - started, 6)}
    temporary = HERE / "replay.tmp"
    temporary.write_text(json.dumps(result, indent=2) + "\n")
    temporary.replace(HERE / "replay.json")
    print(json.dumps({"case": selected["case"], "birth": selected["use"], "holder": selected["holder"],
                      "histories_replayed": len(order["ranked"]), "actual_releases": actual["indispensable"],
                      "private_releases": private["panel"]["indispensable"], "spacing": measured["lower_laws"],
                      "secondary_distances": diagnostic["counts_by_distance"], "secondary_knots": diagnostic["counts_by_whole_knot"],
                      "seconds": result["seconds"]}, indent=2))


if __name__ == "__main__":
    main()
