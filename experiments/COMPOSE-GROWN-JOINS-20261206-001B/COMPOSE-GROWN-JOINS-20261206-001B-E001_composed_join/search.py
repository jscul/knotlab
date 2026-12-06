"""Search the frozen composition families on their one independently grown lower."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import asdict
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from subprocess import check_output
import sys
from time import perf_counter

from top_population import FLIP, exact_top_table, lower_cut_assignments, paired_sources, size_bound, sources
from top_physical import CANONICAL_ORDER, candidate_variants, chronology, gate, schedules, stage_of
from top_measurement import isolated_source, literal_semantics, native_replays, nested_top, paid_controls, traced_parts


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
SOURCE_TICKET = "COMPOSE-GROWN-JOINS-20261206-001A"
SOURCE_FAMILY = f"{SOURCE_TICKET}-E001_holdable_output"
sys.path.insert(0, str(ROOT / "experiments" / SOURCE_TICKET / SOURCE_FAMILY))
from sectors import OriginalFrame


DESIGN = "1933b6ab2938b15b547cef64aaa4a4528d3089a6"
SECTOR_SHA = "239e2bb2ae417501c2bb603d58514d8a675c847c1c7eb370e584e2863e21161f"
SECTOR = f"artifacts/{SOURCE_TICKET}/{SOURCE_FAMILY}/side_sectors.json.gz"
A_REPORT = "research/COMPOSE-GROWN-JOINS-20261206-001/first_join.md"
A_RECEIPT = f"artifacts/{SOURCE_TICKET}/{SOURCE_FAMILY}/reference_replay.json.gz"
DESIGN_PATHS = ("research/COMPOSE-GROWN-JOINS-20261206-001/instrument.md", f"research/{TICKET}/preregistration.md")
OUTPUT = ROOT / "artifacts" / TICKET / HERE.name / "composition.json.gz"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(blob):
    return sha256(blob).hexdigest()


def evidence_bytes(seal, path):
    historical = check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)
    require((ROOT / path).read_bytes() == historical, f"Cannot reproduce the sealed {path}")
    return historical


def frozen_inputs(a_seal):
    records = []
    for commit, name in ((DESIGN, DESIGN_PATHS[0]), (DESIGN, DESIGN_PATHS[1]),
                         (a_seal, A_REPORT), (a_seal, A_RECEIPT)):
        records.append({"path": name, "seal": commit, "sha256": digest(evidence_bytes(commit, name))})
    raw = (ROOT / SECTOR).read_bytes()
    require(digest(raw) == SECTOR_SHA, "The issued source-sector input changed")
    metadata = json.loads(gzip.decompress(raw))["evidence"]
    lower = metadata["lower"]
    lower_raw = evidence_bytes(lower["seal"], lower["path"])
    require(digest(lower_raw) == lower["sha256"] and json.loads(lower_raw)["base"] == metadata["base"],
            "The side index does not use the sealed independently grown lower")
    return OriginalFrame(metadata["base"]), metadata["sectors"], {"bindings": records, "lower": lower,
                                                                  "sectors": {"path": SECTOR, "sha256": digest(raw)}}


def simultaneous_cut_certificate(frame, pair, cuts):
    """Even without a fixed top third, one shared-word feed reversal can be impossible."""
    feeds = pair.left.feeds + pair.right.feeds
    originals = sorted(set(pair.left.operands + pair.right.operands))
    signed = []
    for sign in (1, 0):
        setting = tuple((n, b if sign else 1 - b) for n, b in pair.pins)
        arms = []
        for i, (cut, feed) in enumerate(zip(cuts, feeds, strict=True)):
            book = frame.book(cut)
            all_context = book.mask(setting)
            kept_forced = book.mask(tuple((n, sign) for n in originals))
            returned = all_context & (book.all ^ kept_forced)
            local_other = feeds[i ^ 1]
            crossed = book.mask(setting + ((feed.hidden, 1 - sign), (local_other.hidden, sign)))
            arms.append({"lower_index": cut, "knot": frame.base[cut], "requested_hidden_reversal": feed.hidden,
                         "context_originals": all_context.bit_count(), "at_least_one_output_can_reverse": book.describe(returned),
                         "own_and_crossed_originals": book.describe(crossed)})
        signed.append({"setting": setting, "sign": sign, "intact_context_originals": frame.book().mask(setting).bit_count(), "cuts": arms})
    return {"source_pair": asdict(pair), "cuts_in_source_order": cuts, "signed": signed,
            "some_raw_lower_word_never_returns": any(not arm["at_least_one_output_can_reverse"]["count"]
                                                     for row in signed for arm in row["cuts"]),
            "all_own_releases_can_coexist_with_their_common_setting": all(arm["own_and_crossed_originals"]["count"]
                                                                         for row in signed for arm in row["cuts"])}


def primary_certificate(frame, pairs):
    rows = []
    for pair in pairs:
        for left, right in product(pair.left.cuts, pair.right.cuts):
            cuts = left + right
            if len(set(cuts)) == 4:
                rows.append(simultaneous_cut_certificate(frame, pair, cuts))
    exhausted = all(r["some_raw_lower_word_never_returns"] or not r["all_own_releases_can_coexist_with_their_common_setting"] for r in rows)
    return {"compatible_source_pairs": len(pairs), "distinct_target_settings_with_four_cut_assignments":
            len({tuple(row["source_pair"]["pins"]) for row in rows}), "four_distinct_lower_configurations": len(rows),
            "rows": rows, "exhausted_by_lower_certificate": exhausted,
            "covered_upper_lengths": (9, 10) if exhausted else (),
            "prepared_third_can_add_a_return": False,
            "scope": "same original held pair and signs; two width-five sources with disjoint grown histories; exact crossed lower releases"}


def evaluate_spelling(frame, pair, table, third, cuts, variant, sponsor, paying, counts, nearest, *, order_lock=None):
    events, meta = chronology(pair, variant, third, sponsor, CANONICAL_ORDER, paying)
    if not len({e["knot"] for e in events}) == len(events):
        counts["repeated_roster"] += 1
        return None
    initial_roster = stage_of(frame.base, events)
    counts["physical_spellings_modulo_birth_order"] += 1
    native = gate(initial_roster)
    if not native["passes"]:
        counts["physical_whole_stage_refusal"] += 1
        nearest.setdefault("physical_whole_stage_refusal", {"events": events, "gate": native, "table": table})
        return None
    raw = literal_semantics(frame, pair, events, meta, table, cuts)
    if not raw["passes"] or not raw["source_only_both_signs"]:
        counts["signed_raw_or_reimposition_refusal"] += 1
        nearest.setdefault("signed_raw_or_reimposition_refusal", {"events": events, "signed": raw, "table": table})
        return None
    # These endpoint gates are equivalent across all chronological grown-name permutations.
    for label, lower, cut in [(f"lower_{d}", d, None) for d in cuts] + [(f"close_{a}", None, a) for a in meta["source_closes"]]:
        test = gate(stage_of(frame.base, events, lower=lower, omitted=cut))
        if not test["passes"]:
            counts["literal_omission_endpoint_refusal"] += 1
            nearest.setdefault("literal_omission_endpoint_refusal", {"events": events, "role": label, "gate": test, "table": table})
            return None
    orders = (order_lock,) if order_lock is not None else schedules()
    for order in orders:
        counts["chronologies_tested"] += 1
        if order != CANONICAL_ORDER:
            events, meta = chronology(pair, variant, third, sponsor, order, paying)
        literal = native_replays(frame.base, events, meta, cuts)
        if not literal["passes"]:
            counts["literal_chronology_refusal"] += 1
            nearest.setdefault("literal_chronology_refusal", {"events": events, "first_failure": literal, "table": table})
            continue
        separate = tuple(isolated_source(frame.base, part) for part in traced_parts(pair, events, meta))
        if not all(p["passes"] for p in separate):
            counts["isolated_source_refusal"] += 1
            nearest.setdefault("isolated_source_refusal", {"events": events, "isolated": separate, "table": table})
            continue
        paid = paid_controls(frame.base, pair, events, meta, table, cuts, literal)
        if not paid["passes"]:
            counts["matched_chronology_refusal"] += 1
            nearest.setdefault("matched_chronology_refusal", {"events": events, "first_failure": paid, "table": table})
            continue
        if order != CANONICAL_ORDER:
            raw = literal_semantics(frame, pair, events, meta, table, cuts)
        nested = nested_top(pair, events, meta, table, paid["earlier_matched"])
        return {"source_pair": asdict(pair), "length": len(events), "events": events, "metadata": meta,
                "lower_cuts": cuts, "table": table, "signed": raw, "literal_histories": literal, "isolated_sources": separate,
                "matched_histories": paid, "nested_top": nested, "nested_all_pass": all(r["real_tables_match"] for r in nested.values()),
                "proper_composition": True, "strongest_measured_grown_sibling": False, "conditional_chronology_only": True,
                "order": order}
    return None


def secondary(frame, pairs, width):
    counts, nearest = Counter(), {}
    for pair in pairs:
        if len(pair.pins) != width:
            continue
        counts["eligible_source_pairs_opened"] += 1
        possible_thirds = set(pair.left.measured + pair.right.measured)
        for third in sorted(possible_thirds):
            cuts = tuple(lower_cut_assignments(frame, pair, third))
            counts["literal_original_anchors_opened"] += 1
            if not cuts:
                continue
            counts["anchors_with_four_returns"] += 1
            table = exact_top_table(frame.book(), pair, third, False)
            if not table["is_loss"] or table["proper_gaps"]:
                counts["nonprime_or_unchanged_table"] += 1
                continue
            for choice in candidate_variants(pair, third, 9):
                for omitted, _ in cuts:
                    result = evaluate_spelling(frame, pair, table, third, omitted, *choice, counts, nearest)
                    if result:
                        return {"counts_to_first_witness": counts, "width": width, "witness": result, "nearest": nearest}, pair
    return {"counts_at_exhaustion": counts, "width": width, "witness": None, "nearest": nearest}, None


def next_size(frame, pair, precedent):
    counts, nearest = Counter(), {}
    if pair is None:
        return {"status": "no_six_name_secondary_base"}
    variant = precedent["metadata"]["physical_variants"]
    for third in range(27):
        if third in dict(pair.pins):
            continue
        counts["existing_original_thirds_opened"] += 1
        cuts = tuple(lower_cut_assignments(frame, pair, third))
        if not cuts:
            continue
        table = exact_top_table(frame.book(), pair, third, True)
        if not table["is_loss"] or table["proper_gaps"]:
            counts["nonprime_or_unchanged_table"] += 1
            continue
        for candidate in candidate_variants(pair, third, 10):
            if candidate[0] != variant:
                continue
            for omitted, _ in cuts:
                result = evaluate_spelling(frame, pair, table, third, omitted, *candidate, counts, nearest, order_lock=precedent["order"])
                if result:
                    return {"scope": "first six-name secondary source and its exact eight source writes", "counts": counts,
                            "witness": result, "nearest": nearest, "stop": "first_witness"}
    return {"scope": "first six-name secondary source and its exact eight source writes", "counts": counts,
            "witness": None, "nearest": nearest, "stop": "bounded_exhaustion"}


def produce(a_seal):
    started = perf_counter()
    frame, side_rows, dependencies = frozen_inputs(a_seal)
    broad, broad_counts = sources(frame, side_rows)
    primary = primary_certificate(frame, tuple(paired_sources(broad, strict=True)))
    require(primary["exhausted_by_lower_certificate"], "A same-pair row survives the lower certificate and requires the top enumerator")
    primary_elapsed = perf_counter() - started
    direct, direct_counts = sources(frame, side_rows, direct_only=True)
    overlap = tuple(paired_sources(direct, strict=False))
    six, first_pair = secondary(frame, overlap, 6)
    seven, _ = secondary(frame, overlap, 7)
    recheck = next_size(frame, first_pair, six["witness"])
    return {"bindings": dependencies, "primary": primary, "strict_width_five_sources": broad_counts,
            "direct_overlap_width_five_sources": direct_counts, "overlap_pair_counts": {w: sum(len(p.pins) == w for p in overlap) for w in (6, 7)},
            "all_role_structural_bound_before_semantic_screen": size_bound(frame.held()),
            "overlap_six": six, "overlap_seven": seven, "prepaid_next_size": recheck,
            "new_raw_draws": 0, "time_to_primary_seconds": primary_elapsed, "elapsed_seconds": perf_counter() - started,
            "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss}


def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--a-seal", required=True, help="Commit binding both independently verified A receipts")
    ap.add_argument("--output", type=Path, default=OUTPUT)
    args = ap.parse_args()
    result = produce(args.a_seal)
    contents = gzip.compress((json.dumps(result, separators=(",", ":"), allow_nan=False) + "\n").encode(), mtime=0)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as out:
        out.write(contents)
    print(json.dumps({"receipt": str(args.output), "sha256": digest(contents), "primary_configurations": result["primary"]["four_distinct_lower_configurations"],
                      "secondary_six": bool(result["overlap_six"]["witness"]), "secondary_seven": bool(result["overlap_seven"]["witness"]),
                      "prepaid": bool(result["prepaid_next_size"].get("witness")), "elapsed_seconds": result["elapsed_seconds"],
                      "peak_rss_kib": result["peak_rss_kib"]}, separators=(",", ":")))


if __name__ == "__main__":
    main()
