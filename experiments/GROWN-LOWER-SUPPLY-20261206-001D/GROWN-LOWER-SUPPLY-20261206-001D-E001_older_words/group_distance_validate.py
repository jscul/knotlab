"""Recount the stored strengths and check the paid two-copy positive."""

from argparse import ArgumentParser
from collections import Counter
import gzip
from itertools import product
import json
from pathlib import Path
from time import perf_counter
from types import SimpleNamespace

from pysat.solvers import Glucose4

from group_distance import (ACTIVATION, B_ARTIFACTS, BIN_NAMES, DISCONNECTED, FirstJoin, HiddenRoles, KINDS,
                            NAME, ParentFeasibility, ROOT, SPELLING, Section, by_distance, clauses, content,
                            distances_in_raw_blocks, first_source_rows, holds_pair, indices, joined_masks,
                            lower_roster, pair_donors, parents_digest, parents_on, public_window, raw_blocks,
                            read_input, require, source_snapshot, step_reference, variants_on, word_bin)


CONTROL = "screen-seek-paired-positive-fixture-first-signed-CC.json.gz"
CONTROL_SHA256 = "c30ede520671de61f43bdbdfbbdfa1e49ed231e2c22ce088dbd438f9da959567"
RAW_CONTROL = "grouped_stream2_30.json.gz"
RAW_CONTROL_SHA256 = "43ee089d164099c12421ddbd3c530de31df514cedcd7a51ebae83f590c4b96b4"


def calibrate():
    fixture = B_ARTIFACTS / CONTROL
    data, checksum = read_input(fixture)
    require(checksum == CONTROL_SHA256, "The paid two-copy original input changed")
    case, = data["passing_candidates"]
    base, width = data["base"], data["n"]
    shared, sign = case["shared_public"]
    a, b = [tuple(feed["hidden"] for source in p["first_joins"] for feed in source["feeds"]) for p in case["parents"]]
    intact, avoiding = step_reference(base, width), step_reference(base, width, shared)
    distances = [intact[u][v] for u in a for v in b]
    require(all(avoiding[u][v] == DISCONNECTED for u in a for v in b), "The control histories keep a second route")
    require(distances == [intact[u][shared] + intact[shared][v] for u in a for v in b],
            "The intact control steps do not all factor through the one common distinction")
    measured = [name for name, _ in case["signed_original_pins"]]
    with Glucose4(bootstrap_with=clauses(base)) as board:
        words = sum(board.solve(assumptions=[u+1 if bit else -(u+1) for u, bit in zip(measured, word, strict=True)])
                    for word in product((0, 1), repeat=len(measured)))
    require(words == 1 << len(measured), "The paid control has a missing original-only word")
    check_recorded_originals(case, base, width)
    return {"input": content(fixture), "case_id": case["case_id"], "shared_original": [shared, sign], "hidden_roles": [a, b],
            "exact_hidden_steps": distances, "minimum": min(distances), "minimum_avoiding_shared": "unreachable",
            "words_possible": words, "words_checked": 1 << len(measured), "older_word_blocked": False,
            "signed_intact_originals_checked": 2, "signed_lower_returns_checked": 16}


def raw_calibration():
    start = perf_counter()
    chain = (*((i, i+1, i+2) for i in range(0, 10, 2)), (11, 12, 13))
    labels = (0, 0, 2, 4, 6, 10, 11)
    roles = SimpleNamespace(intact=step_reference(chain, 14), variant_parents=range(len(labels)),
                            sets=tuple(1 << u for u in labels))
    synthetic, _ = distances_in_raw_blocks(roles, labels, (((0, 0), 0, (1 << len(labels))-2),))
    require(synthetic == dict.fromkeys(BIN_NAMES, 1), "Raw cumulative thresholds lose an exact or unreachable bin")
    sealed, checksum = read_input(B_ARTIFACTS / RAW_CONTROL)
    require(checksum == RAW_CONTROL_SHA256, "The earlier stream-2/30 control changed")
    base, width, _, _ = source_snapshot(B_ARTIFACTS / "growth-2.json", ACTIVATION, "30")
    base = lower_roster(base)
    with Section(base) as board:
        donors = pair_donors(base)
        window = public_window(tuple(donors), width)
        sources, _ = first_source_rows(board, donors, window["pairs"], FirstJoin, holds_pair)
        parents, _ = parents_on(ParentFeasibility(board), sources)
        variants = variants_on(parents)
    hidden = HiddenRoles(base, width, parents, variants)
    labels = joined_masks(parents, variants)
    result, n = distances_in_raw_blocks(hidden, variants, raw_blocks(parents, variants, labels))
    direct = step_reference(base, width)
    passed = {name: 0 for name in BIN_NAMES}
    for _, i, options in raw_blocks(parents, variants, labels):
        a = hidden.roles[variants[i].parent]
        for j in indices(options):
            b = hidden.roles[variants[j].parent]
            passed[BIN_NAMES[word_bin(min(direct[u][v] for u in a for v in b))]] += 1
    require(result == passed and sum(result.values()) == sealed["counts"]["raw_eight_distinct"], "The raw bitmap thresholds disagree with direct enumeration")
    return {"source": content(B_ARTIFACTS / RAW_CONTROL), "thresholds_equal_direct_counts": passed, "blocks": n,
            "six_bin_synthetic_fixture": synthetic,
            "raw_spellings_recounted": sum(passed.values()), "elapsed_seconds": perf_counter()-start}


def check_recorded_originals(case, base, width):
    pins = case["signed_original_pins"]
    states = case.get("complete_originals_hex")
    if states is None:
        states = [case["original_state_hex"], None]
    cuts = case.get("cut_originals_hex")
    if cuts is None:
        cuts = [{"lower_index": c, "states_hex": [state, None]} for c, state in case["lower_index_and_released_original_hex"]]
    roles = [(p["family"], leaf["feeds"][i], leaf["feeds"][1-i]) for p in case["parents"] for leaf in p["first_joins"] for i in (0, 1)]
    require(len(roles) == len(cuts) == len({c["lower_index"] for c in cuts}) == 8, "Signed example has wrong cut multiplicity")
    checks = [(pins, states, None)]
    for (family, own, cross), cut in zip(roles, cuts, strict=True):
        index = cut["lower_index"]
        require(index == own["lower_index"], "The archived lower row diverges from its exact parent role")
        need = pins if family == "A" else [*pins, (own["hidden"], 0), (cross["hidden"], 1)]
        checks.append((need, cut["states_hex"], index))
    for assigned, (first, complement), cut in checks:
        word = int(first, 16)
        inverse = word ^ ((1 << width)-1)
        require(complement is None or int(complement, 16) == inverse, "Signed example is not conjugate at all originals")
        for flip, state in enumerate((word, inverse)):
            require(all(((state >> v) & 1) == bit ^ flip for v, bit in assigned), "Complete originals disagree with their pins")
            for i, row in enumerate(base):
                holds = len({(state >> v) & 1 for v in row}) == 2
                require(holds == (i != cut), "An original state fails a kept row or already meets the removed row")


def read_aligned_spool(path):
    with gzip.open(path, "rb") as stream:
        for data in iter(lambda: stream.read(SPELLING.size * 65536), b""):
            require(len(data) % SPELLING.size == 0, "Incomplete physical record")
            yield from SPELLING.iter_unpack(data)


def stratum_id(E, hidden, shared, sign, family, width):
    h1, h2 = sorted(hidden)
    names = ((E << width) | h1) << width | h2
    token = (names << width.bit_length()) | shared
    return (token << 3) | (sign << 2) | family


def counts_from_spool(report, path, parents, variants):
    base, width = report["base"], len(report["full_step_table"])
    distances = step_reference(base, width)
    avoiding = tuple(step_reference(base, width, skip) for skip in range(width))
    original_words = report["original_word_obstructions"]
    with Glucose4(bootstrap_with=clauses(base)) as solver:
        for word in original_words[1:]:
            pins = word["pins"]
            require(not solver.solve(assumptions=[(u+1) * (1 if bit else -1) for u, bit in pins]),
                    "An older word in the report is possible")
    variants_compact = []
    for v in variants:
        parent = parents[v.parent]
        hidden = tuple(h for s in parent.leaves for _, h in s.feeds)
        measured = sum(1 << u for u in v.names)
        hidden_set = sum(1 << u for u in set(hidden))
        variants_compact.append((v.family, measured, tuple(v.pins), parent.public, hidden, sum(1 << c for c in parent.cuts), hidden_set))
    cut_masks = [sum(1 << u for u, _ in word.get("pins", ())) for word in original_words]
    enough_bits = len(variants).bit_length()
    seen_pairs = set()
    seen_axes = {}
    matched = Counter()
    measured_hidden_multiplicity = Counter()
    exact_pair_count = Counter()
    exact_role_count = Counter()
    example_set = {tuple(x["variant_ids"]) for x in report["examples"]}
    for i, j, obstruction, shared, sign, step, avoid_step, observed in read_aligned_spool(path):
        case_key = (i << enough_bits) | j
        require(0 <= i < j < len(variants) and case_key not in seen_pairs, "Physical pair occurs more than once")
        seen_pairs.add(case_key)
        a, b = variants_compact[i], variants_compact[j]
        require(a[1] & b[1] == 1 << shared and shared in a[3] and shared in b[3] and (shared, sign) in a[2] and (shared, sign) in b[2]
                and a[5] & b[5] == 0, "Physical pair lacks aligned shared ownership or eight separate cuts")
        E = a[1] | b[1]
        require(0 < obstruction < len(cut_masks) and cut_masks[obstruction] & E == cut_masks[obstruction]
                and seen_axes.setdefault(E, obstruction) == obstruction, "This measured set has no proved older forbidden original word")
        ah, bh = a[4], b[4]
        actual = bytes(distances[u][v] for u in ah for v in bh)
        alternate = min(avoiding[shared][u][v] for u in ah for v in bh)
        require(actual == observed and step == min(actual) and avoid_step == alternate, "A stored 4x4 word or shortest route disagrees")
        family = KINDS.index("".join(sorted((a[0], b[0]))))
        matched[family, word_bin(step), word_bin(avoid_step), True] += 1
        measured_hidden_multiplicity[stratum_id(E, (a[6], b[6]), shared, sign, family, width)] += 1
        for u in ah:
            for v in bh:
                exact_role_count[min(u, v), max(u, v), distances[u][v], True] += 1
        for u, v in {tuple(sorted((u, v))) for u in ah for v in bh}:
            exact_pair_count[u, v, distances[u][v], True] += 1
        example_set.discard((i, j))
    require(len(seen_pairs) == report["counts"]["signed_spellings"] and not example_set, "Reported mass or examples are missing")
    require(by_distance(matched, 1) == report["by_minimum"] and by_distance(matched, 2) == report["by_minimum_avoiding_shared"],
            "The exact minima roll-up disagrees with the spellings")
    for recorded, computed in (("hidden_name_pair_steps_banned_and_candidate_count", exact_pair_count),
                               ("hidden_name_pair_steps_banned_and_role_multiplicity", exact_role_count)):
        require(report[recorded] == [[*k, n] for k, n in sorted(computed.items())], "Hidden-name multiplicities disagree")
    require(len(seen_axes) == report["counts"]["distinct_E"], "Measured sets are missing")
    return seen_pairs, seen_axes, matched, measured_hidden_multiplicity


def read_catalogue(report, path, pairs, seen_axes, variants, parents, measured_hidden_multiplicity):
    mass = rows = strata = 0
    bins = Counter()
    prior = None
    parent_hiddens = tuple(sum(1 << h for h in {h for low in p.leaves for _, h in low.feeds}) for p in parents)
    enough_bits = len(variants).bit_length()
    width = len(report["full_step_table"])
    with gzip.open(path, "rt") as stream:
        for line in stream:
            row = json.loads(line)
            E = sum(1 << v for v in row["E"])
            hidden_sets = tuple(sum(1 << v for v in values) for values in row["hidden_sets"])
            key = (E, *hidden_sets)
            require((prior is None or prior < key) and key[1] <= key[2], "Noncanonical or duplicated measured/hidden-set signature")
            require(row["all_banned"] and row["original_word_obstruction"] == seen_axes[E], "A merged alias misses its original-word proof")
            prior = key
            total = 0
            for shared, sign, kind, n, minimum, avoided, (i, j) in row["strata"]:
                require(((i << enough_bits) | j) in pairs and kind == "".join(sorted((variants[i].family, variants[j].family)))
                        and set(hidden_sets) == {parent_hiddens[variants[k].parent] for k in (i, j)}
                        and set(row["E"]) == variants[i].names | variants[j].names
                        and (shared, sign) in variants[i].pins and (shared, sign) in variants[j].pins,
                        "A measured/hidden alias has no actual representative")
                family = KINDS.index(kind)
                which = stratum_id(E, hidden_sets, shared, sign, family, width)
                require(measured_hidden_multiplicity.pop(which, 0) == n, "Wrong multiplicity of a measured/hidden-set stratum")
                bins[family, BIN_NAMES.index(minimum), BIN_NAMES.index(avoided), True] += n
                total += n
                strata += 1
            require(total == row["signed_spellings"] > 0, "Catalogue stratum breadth is inconsistent")
            mass += total
            rows += 1
    require(rows == report["counts"]["distinct_E_hidden_set_pairs"] and strata == report["counts"]["distinct_rows_in_strata"]
            and mass == report["counts"]["signed_spellings"] and not measured_hidden_multiplicity,
            "The distinct catalogue or strata fail the roll-up")
    return bins


def verify(report_path):
    report, _ = read_input(report_path)
    for candidate in report["examples"]:
        check_recorded_originals(candidate, report["base"], len(report["full_step_table"]))
    for receipt in report["payloads"]:
        require(content(ROOT / receipt["path"]) == receipt, "A catalogue payload changed")
    base = lower_roster(report["base"])
    with Section(base) as board:
        donors = pair_donors(base)
        window = public_window(tuple(donors), len(report["full_step_table"]))
        sources, _ = first_source_rows(board, donors, window["pairs"], FirstJoin, holds_pair)
        parents, _ = parents_on(ParentFeasibility(board), sources)
        variants = variants_on(parents)
    require(parents_digest(parents) == report["parents_sha256"], "The original parent registry changed")
    pairs, seen_axes, matched, stratum_counts = counts_from_spool(report, report_path.parent / (NAME + "_spellings.bin.gz"), parents, variants)
    counts = read_catalogue(report, report_path.parent / (NAME + "_catalogue.jsonl.gz"), pairs, seen_axes, variants, parents, stratum_counts)
    require(counts == matched, "The grouped catalogue has different step/family counts from its physical spellings")
    return {"producer_report": content(report_path), "physical_spellings_recounted": len(pairs), "distinct_E": len(seen_axes),
            "different_named_E_and_hidden_sets": report["counts"]["distinct_E_hidden_set_pairs"],
            "measured_signed_examples_checked": len(report["examples"])}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--closed-raw", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    start = perf_counter()
    checked = {"closed_paid_positive": calibrate()}
    if args.report:
        checked["exact_catalogue"] = verify(args.report)
    if args.closed_raw:
        checked["closed_raw_control"] = raw_calibration()
    checked["elapsed_seconds"] = perf_counter()-start
    checked["verifier"] = content(Path(__file__))
    result = json.dumps(checked, sort_keys=True) + "\n"
    if args.output:
        require(args.output.name.startswith("group_distance"), "Use an owned verification receipt name")
        with args.output.open("x") as stream:
            stream.write(result)
    print(result, end="", flush=True)


if __name__ == "__main__":
    main()
