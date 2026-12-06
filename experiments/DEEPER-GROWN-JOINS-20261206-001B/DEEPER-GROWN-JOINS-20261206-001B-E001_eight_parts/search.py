"""Run the frozen original-supply discriminator, then only its surviving top menu."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import asdict
from functools import lru_cache
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from subprocess import check_output
import sys
from time import perf_counter

from deep_checks import certify_parent, paid_replay, signed_controls, table_screen
from deep_menu import compatible_pairs, overlaps, require, top_menus
from deep_supply import a_parents, available_sources, c_parents, exact_eight_screen, transport_variants
from fixtures import A, C, historical_parents


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
TICKET = HERE.parent.name
DESIGN = "5d443e51f824b423dbbb6c67ad71e6e4827462a6"
RANK = ROOT / "research/DEEPER-GROWN-JOINS-20261206-001/supply/rank.json"
SECTORS = ROOT / "artifacts/COMPOSE-GROWN-JOINS-20261206-001A/COMPOSE-GROWN-JOINS-20261206-001A-E001_holdable_output/side_sectors.json.gz"
SECTOR_SHA = "239e2bb2ae417501c2bb603d58514d8a675c847c1c7eb370e584e2863e21161f"
ALT_SHA = "774c515816f5778d76bfe7285a67184b1e903e1bb2c6086cbc8a07b78ccc3770"
ARTIFACT_A = ROOT / "research/DEEPER-GROWN-JOINS-20261206-001A/preregistration.md"
ARTIFACT_C = ROOT / "research/DEEPER-GROWN-JOINS-20261206-001C/preregistration.md"
PREREG = ROOT / f"research/{TICKET}/preregistration.md"
INSTRUMENT = ROOT / "research/DEEPER-GROWN-JOINS-20261206-001/instrument.md"

sys.path.insert(0, str(ROOT / "research/DEEPER-GROWN-JOINS-20261206-001/supply"))
from supply import J_DONOR, J_REVISION, J_SHA256, load_j, lower_for, raw_supply

sys.path.insert(0, str(ROOT / "experiments/COMPOSE-GROWN-JOINS-20261206-001A/COMPOSE-GROWN-JOINS-20261206-001A-E001_holdable_output"))
from sectors import OriginalFrame, width_five


def digest(data):
    return sha256(data).hexdigest()


def sealed_inputs():
    references = []
    for p in (PREREG, INSTRUMENT, ARTIFACT_A, ARTIFACT_C, A, C):
        relative = str(p.relative_to(ROOT))
        original = check_output(["git", "show", f"{DESIGN}:{relative}"], cwd=ROOT)
        require(p.read_bytes() == original, f"Input differs from the released version: {relative}")
        references.append({"seal": DESIGN, "path": relative, "sha256": digest(original)})
    return references


def open_alternate():
    raw = RANK.read_bytes()
    rank = json.loads(raw)["first_eligible_by_published_order_on_H_ties"]
    require((rank["method"], rank["index"], rank["record_position"], rank["roster_sha256"]) == ("stratified", 11, 139, ALT_SHA),
            "This is not the one released alt lower")
    base = lower_for(rank)
    require(raw_supply(base)["distinct_held_original_pairs_H"] == 83 and len(base) == 35, "Fallback supply no longer matches the released roster")
    return base, rank | {"ranking_path": str(RANK.relative_to(ROOT)), "ranking_sha256": digest(raw)}


def input_frame(choice, j_receipt=None):
    if choice == "J":
        base, roster = load_j()
        receipt = {"path": str(J_DONOR), "seal": J_REVISION, "sha256": J_SHA256, "roster_sha256": roster}
        frame = OriginalFrame(base)
        raw = SECTORS.read_bytes()
        require(digest(raw) == SECTOR_SHA, "The signed older first-source index changed")
        older = json.loads(gzip.decompress(raw))["evidence"]
        require(base == tuple(map(tuple, older["base"])), "The signed older source index belongs to another lower")
        return frame, older["sectors"], receipt | {"first_sources_sha256": SECTOR_SHA}
    require(j_receipt is not None, "The fallback requires the completed J structural receipt")
    raw = j_receipt.read_bytes()
    j = json.loads(gzip.decompress(raw))
    require(j["lower_choice"] == "J" and not j["original_pairing"]["surviving_skeleton_pairs"] and j["phase"] == "exhausted_original_supply",
            "Only exhaustion of J's original supply licenses the fallback")
    base, receipt = open_alternate()
    frame = OriginalFrame(base)
    return frame, tuple(width_five(frame)), receipt | {"J_reference_sha256": digest(raw)}


def ranked_top_cases(pins, sharing, parents, base):
    seen = set()
    for mode in ("direct_old", "sponsored_old", "fresh_output"):
        for row in top_menus(base, parents, pins, sharing, modes=(mode,)):
            key = (tuple((e["held_pair"], e["third"]) for e in row["events"]), row["axes"], row["wanted"])
            if key not in seen:
                seen.add(key)
                yield row


def top_trial(frame, skeletons, variants, matches, *, top_budget=None, parent_budget=None):
    counters, representatives = Counter(), {}
    terminal = None
    issued = 0

    @lru_cache(maxsize=128)
    def admitted(variant_index):
        nonlocal terminal
        choice = variants[variant_index]
        source = skeletons[choice.skeleton]
        result = []
        candidates = c_parents(frame, source) if choice.type == "C" else a_parents(frame, source, choice.replaced)
        for parent in candidates:
            if parent_budget is not None and counters["checked_parent_spellings"] >= parent_budget:
                terminal = "parent_budget"
                break
            counters["checked_parent_spellings"] += 1
            proof = certify_parent(frame.base, parent)
            if proof["passes"]:
                counters[choice.type + "_certified_parent"] += 1
                result.append((parent, proof))
            else:
                counters[choice.type + "_" + proof["stage"]] += 1
                representatives.setdefault(choice.type + "_" + proof["stage"], {"parent": asdict(parent), "receipt": proof})
        return tuple(result)

    for structural in matches:
        i, j = structural["pair"]
        for (l, lc), (r, rc) in product(admitted(i), admitted(j)):
            for parents, pins, sharing in compatible_pairs((l, r)):
                for proposal in ranked_top_cases(pins, sharing, parents, frame.base):
                    if top_budget is not None and issued >= top_budget:
                        terminal = "top_budget"
                        break
                    issued += 1
                    kind = structural["parent_types"]
                    key = f"{kind}_{proposal['mode']}_{proposal['width']}"
                    counters[key + "_spelling"] += 1
                    table = table_screen(frame.base, proposal)
                    if not table["passes"]:
                        counters[key + "_" + table["stage"]] += 1
                        continue
                    signed = signed_controls(frame.base, parents, proposal)
                    if not signed["passes"]:
                        counters[key + "_flexible_third" if signed["flexible_third"] else key + "_signed_missing"] += 1
                        representatives.setdefault(key + "_signed", {"proposal": proposal, "signed": signed, "table": table})
                        continue
                    payments = paid_replay(frame.base, parents, proposal, signed)
                    if not payments["passes"]:
                        counters[key + "_" + payments["stage"]] += 1
                        representatives.setdefault(key + "_payments", {"proposal": proposal, "signed": signed, "paid": payments, "table": table})
                        continue
                    signed = signed_controls(frame.base, parents, proposal, count_siblings=True)
                    grows_width = proposal["width"] > max(len(l.axes), len(r.axes))
                    grown_measured = any(v >= 27 for v in proposal["axes"])
                    siblings = all(x["measured_same_original_sibling"]["sibling_original_count"] for x in signed["signs"])
                    result = {"proposal": proposal, "table": table, "signed": signed, "paid": payments,
                              "proper_width_growth": grows_width, "measured_same_original_siblings": siblings,
                              "earlier_parents": (asdict(l), asdict(r)), "parent_certificates": (lc, rc)}
                    if grows_width and 11 <= proposal["width"] <= 13 and (siblings or not grown_measured):
                        return {"stop": "first_fully_controlled_witness", "ranked_top_spellings_opened": issued, "counter": counters,
                                "winner": result, "diagnostics": representatives}
                    representatives.setdefault(key + "_controlled_diagnostic", result)
            if terminal is not None:
                break
        if terminal is not None:
            break
    return {"stop": terminal or "exhausted_released_physical_family", "ranked_top_spellings_opened": issued,
            "counter": counters, "winner": None, "diagnostics": representatives}


def produce(choice, j_receipt=None, *, structural_only=False, top_budget=None, parent_budget=None):
    started = perf_counter()
    bindings = sealed_inputs()
    frame, original_rows, lower = input_frame(choice, j_receipt)
    census = len(frame.book().states)
    skeletons, cohort = available_sources(frame, original_rows)
    variants = tuple(transport_variants(skeletons))
    pairing = exact_eight_screen(frame, skeletons, variants)
    ready = tuple(pairing["surviving_skeleton_pairs"])
    supply_seconds = perf_counter() - started
    archives = historical_parents(frame.base) if choice == "J" else ()
    archived_pairs = tuple(overlaps(l, r) for l, r in combinations(archives, 2))
    physical = None if structural_only or not ready else top_trial(frame, skeletons, variants, ready, top_budget=top_budget, parent_budget=parent_budget)
    phase = "exhausted_original_supply" if not ready else "awaiting_physical" if structural_only else physical["stop"]
    return {"phase": phase, "registered_input_seals": bindings, "lower_choice": choice, "lower": lower,
            "exact_original_input_count": census, "earlier_certified_sources": tuple(asdict(p) for p in archives),
            "archived_pair_roles": archived_pairs, "original_cohorts": cohort,
            "original_skeletons": tuple(s.definition() for s in skeletons), "transported_variants": tuple(asdict(v) for v in variants),
            "original_pairing": pairing, "physical": physical, "maximum_physical_parent_spellings": parent_budget,
            "maximum_physical_top_spellings": top_budget, "new_raw_draws": 0, "seconds_to_original_result": supply_seconds,
            "elapsed_seconds": perf_counter() - started, "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss}


def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("lower", choices=("J", "alternate"))
    ap.add_argument("--j-receipt", type=Path)
    ap.add_argument("--structural-only", action="store_true")
    ap.add_argument("--top-budget", type=int)
    ap.add_argument("--parent-budget", type=int)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    result = produce(args.lower, args.j_receipt, structural_only=args.structural_only, top_budget=args.top_budget, parent_budget=args.parent_budget)
    encoded = gzip.compress((json.dumps(result, separators=(",", ":"), allow_nan=False) + "\n").encode(), mtime=0)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as output:
        output.write(encoded)
    print(json.dumps({"receipt": str(args.output), "sha256": digest(encoded), "phase": result["phase"],
                      "original_counts": result["original_cohorts"], "pair_counts": result["original_pairing"]["counts"],
                      "physical": None if result["physical"] is None else result["physical"]["stop"], "seconds": result["elapsed_seconds"],
                      "peak_rss_kib": result["peak_rss_kib"]}, separators=(",", ":")))


if __name__ == "__main__":
    main()
