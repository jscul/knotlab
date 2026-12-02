"""Recount the first two heights from the saved orders and three-block reading."""

import argparse
from collections import Counter, defaultdict, deque
import hashlib
import importlib.util
from itertools import chain, combinations, product
import json
from pathlib import Path
import resource
from time import perf_counter

from pysat.solvers import Solver
import z3


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE.parent / "out"
EARLIER = ROOT / "research/TWO-STACK-20261130-001/referee-R1"
GATE_FILE = ROOT / (
    "experiments/KNOTS-ALONE-20261111-001A/"
    "KNOTS-ALONE-20261111-001A-E001_knots_alone_census/knots_alone.py"
)
GATE_SHA = "aee9a2eda0907064b89eae4fe4badddb22b80fecb62bd91d5a5fa448397010de"
FOUNDER_RENAMING = (2, 8, 4, 7, 0, 3, 6, 5, 1)
UNEQUAL = {"001", "010", "011", "100", "101", "110"}
WORDS3 = {"000", "111"} | UNEQUAL


def load(path):
    return json.loads(path.read_text())


def tuples(rows):
    return [tuple(row) for row in rows]


def registered_reader():
    digest = hashlib.sha256(GATE_FILE.read_bytes()).hexdigest()
    if digest != GATE_SHA:
        raise ValueError(f"Registered gate digest changed: {digest}")
    spec = importlib.util.spec_from_file_location("registered_reader", GATE_FILE)
    gate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gate)
    return gate


def substitute(stage, first_layer):
    return [
        tuple(3 * outer + inner % 3 for outer, inner in zip(a, b, strict=True))
        for a, b in product(stage, first_layer)
    ]


def pair_components(knots):
    holders = defaultdict(set)
    for i, knot in enumerate(knots):
        for pair in combinations(knot, 2):
            holders[pair].add(i)
    remaining = set(range(len(knots)))
    components = []
    while remaining:
        first = min(remaining)
        remaining.remove(first)
        component = [first]
        queue = deque([first])
        while queue:
            i = queue.popleft()
            matches = set().union(*(holders[p] for p in combinations(knots[i], 2)))
            children = sorted(matches & remaining)
            remaining.difference_update(children)
            component.extend(children)
            queue.extend(children)
        components.append(component)
    return components, Counter(len(ids) for ids in holders.values())


def first_appearance(order):
    names = {old: new for new, old in enumerate(dict.fromkeys(chain.from_iterable(order)))}
    return [tuple(sorted(names[x] for x in knot)) for knot in order], names


def legality(order):
    occupied, pairs, knots = set(), set(), set()
    rows = []
    for i, knot in enumerate(order):
        fresh = sorted(set(knot) - occupied)
        knot_pairs = set(combinations(knot, 2))
        supports = sorted(knot_pairs & pairs)
        well_formed = tuple(sorted(set(knot))) == knot and len(knot) == 3 and knot not in knots
        legal = well_formed and knot == (0, 1, 2)
        if i:
            legal = well_formed and bool(supports) and fresh in ([], [len(occupied)])
        occupied.update(knot)
        pairs.update(knot_pairs)
        knots.add(knot)
        rows.append({
            "prefix_size": i + 1,
            "law": knot,
            "existing_pairs_available_for_birth": supports,
            "fresh_distinctions": fresh,
            "held_distinctions": len(occupied),
            "legal": legal,
        })
    return rows


def direct_raw_gate(knots):
    """Check each raw triple exactly. Global complement supplies the other four words."""
    clauses = [[sign * (v + 1) for v in knot] for knot in knots for sign in (-1, 1)]
    held = sorted(set(chain.from_iterable(knots)))
    named = set(knots)
    mismatches = []
    with Solver(name="maplechrono", bootstrap_with=clauses) as solver:
        if not solver.solve():
            return {"faithful": False, "raw_triples_checked": 0, "allowed": False}
        n_triples = 0
        for triple in combinations(held, 3):
            n_triples += 1
            for tail in product((-1, 1), repeat=2):
                signs = (-1, *tail)
                assumptions = [sign * (v + 1) for sign, v in zip(signs, triple, strict=True)]
                allowed = solver.solve(assumptions=assumptions)
                expected = triple not in named or tail != (-1, -1)
                if allowed != expected:
                    mismatches.append((triple, signs, allowed))
    return {"faithful": not mismatches, "raw_triples_checked": n_triples, "mismatches": mismatches}


def replay(order, gate, selected):
    rows = legality(order)
    for size in selected:
        prefix = sorted(order[:size])
        n = 1 + max(chain.from_iterable(prefix))
        rows[size - 1]["registered_gate"] = gate.read_law_sat(n, prefix, gate.LAWS["NAE"])
        rows[size - 1]["direct_raw_gate"] = direct_raw_gate(prefix)
    tested = [rows[size - 1] for size in selected]
    return {
        "laws": len(order),
        "births_after_founder": len(order) - 1,
        "legal_births_after_founder": sum(row["legal"] for row in rows[1:]),
        "illegal_laws_including_founder": [row["prefix_size"] for row in rows if not row["legal"]],
        "prefixes_tested": len(tested),
        "prefixes_faithful_registered": sum(row["registered_gate"].get("faithful", False) for row in tested),
        "prefixes_faithful_direct": sum(row["direct_raw_gate"]["faithful"] for row in tested),
        "raw_triples_checked_direct": sum(row["direct_raw_gate"]["raw_triples_checked"] for row in tested),
        "prefix_details": tested,
    }


def make_reading(knots, height, drop=None):
    solver = z3.Solver()
    solver.set(threads=1)
    raw = [z3.Bool(f"raw_{i}") for i in range(3 ** (height + 1))]
    for i, knot in enumerate(knots):
        if i != drop:
            group = [raw[v] for v in knot]
            solver.add(z3.Or(*group), z3.Not(z3.And(*group)))
    levels = [raw]
    for depth in range(1, height + 1):
        below = levels[-1]
        above = [z3.Bool(f"read_{depth}_{i}") for i in range(len(below) // 3)]
        for i, value in enumerate(above):
            votes = [(b, 1) for b in below[3 * i:3 * i + 3]]
            solver.add(value == z3.PbGe(votes, 2))
        levels.append(above)
    return solver, levels


def permits(solver, variables, word):
    literals = [v if bit == "1" else z3.Not(v) for v, bit in zip(variables, word, strict=True)]
    verdict = solver.check(*literals)
    if verdict == z3.unknown:
        raise RuntimeError(solver.reason_unknown())
    return verdict == z3.sat


def projected_words(solver, variables):
    return {"".join(word) for word in product("01", repeat=len(variables)) if permits(solver, variables, word)}


def read_stage(knots, height, first_layer):
    solver, levels = make_reading(knots, height)
    words = projected_words(solver, levels[-1])
    report = {"top_words": sorted(words), "top_is_exactly_not_all_equal": words == UNEQUAL}
    if height == 2:
        middle_words = projected_words(solver, levels[1])
        expected = {
            "".join(word) for word in product("01", repeat=9)
            if all(len({word[v] for v in knot}) > 1 for knot in first_layer)
        }
        middle_triples = {
            triple: {"".join(word[v] for v in triple) for word in middle_words}
            for triple in combinations(range(9), 3)
        }
        within = [(i, i + 1, i + 2) for i in range(0, 9, 3)]
        report.update({
            "middle_words": sorted(middle_words),
            "middle_word_count": len(middle_words),
            "middle_relation_equals_first_layer": middle_words == expected,
            "all_middle_triples_examined": len(middle_triples),
            "crossing_triples_exactly_not_all_equal": [t for t in first_layer if middle_triples[t] == UNEQUAL],
            "within_block_triples_free": [t for t in within if middle_triples[t] == WORDS3],
            "other_middle_triples_free": sum(words == WORDS3 for t, words in middle_triples.items() if t not in first_layer),
        })
    return report


def deletion_checks(knots, height, first_layer, gate, selected):
    rows = []
    for i in selected:
        solver, levels = make_reading(knots, height, drop=i)
        top = projected_words(solver, levels[-1])
        retains = knots[:i] + knots[i + 1:]
        violated = permits(solver, [levels[0][v] for v in knots[i]], "000")
        raw_witness = None
        if violated:
            model = solver.model()
            raw_witness = "".join(str(int(z3.is_true(model.eval(v, model_completion=True)))) for v in levels[0])
            assert all(len({raw_witness[v] for v in knot}) > 1 for knot in retains)
            assert all(raw_witness[v] == "0" for v in knots[i])
        row = {
            "law_index": i,
            "law": knots[i],
            "top_words_without_law": sorted(top),
            "top_expanded": top != UNEQUAL,
            "distinctions_no_longer_held": sorted(set(knots[i]) - set(chain.from_iterable(retains))),
            "witness_violating_only_deleted_law": raw_witness,
        }
        if height == 2:
            crossing_expanded = [
                j for j, triple in enumerate(first_layer)
                if projected_words(solver, [levels[1][v] for v in triple]) != UNEQUAL
            ]
            n = 1 + max(chain.from_iterable(retains))
            row.update({
                "own_crossing_triple_index": i // len(first_layer),
                "crossing_triples_expanded": crossing_expanded,
                "registered_gate_without_law": gate.read_law_sat(n, sorted(retains), gate.LAWS["NAE"]),
            })
        rows.append(row)
    return rows


def summarize_deletions(rows, study):
    top = [row["law_index"] for row in rows if row["top_expanded"]]
    crossing = [
        row["law_index"] for row in rows
        if row["own_crossing_triple_index"] in row["crossing_triples_expanded"]
    ]
    neither = [
        row["law_index"] for row in rows
        if not row["top_expanded"] and not row["crossing_triples_expanded"]
    ]
    changed_other_crossing = [
        row["law_index"] for row in rows
        if set(row["crossing_triples_expanded"]) - {row["own_crossing_triple_index"]}
    ]
    faithful = [row["law_index"] for row in rows if row["registered_gate_without_law"].get("faithful", False)]
    mismatches = []
    for row in rows:
        i = row["law_index"]
        expected = study[i]
        comparisons = {
            "law": i,
            "upper law": row["own_crossing_triple_index"],
            "needed at the top": i in top,
            "needed for its own crossing triple": i in crossing,
            "stage faithful without it": i in faithful,
        }
        for key, value in comparisons.items():
            if expected[key] != value:
                mismatches.append((i, key, expected[key], value))
    return {
        "deletions_tested": len(rows),
        "counts": {
            "needed_at_top": len(top),
            "needed_for_own_crossing_triple": len(crossing),
            "needed_for_neither_declared_reading": len(neither),
            "stage_faithful_after_deletion": len(faithful),
        },
        "needed_at_top": top,
        "needed_by_cover": dict(Counter(row["own_crossing_triple_index"] for row in rows if row["top_expanded"])),
        "needed_for_own_crossing_triple": crossing,
        "deletions_expanding_another_crossing_triple": changed_other_crossing,
        "needed_for_neither_declared_reading": neither,
        "stage_faithful_after_deletion": faithful,
        "all_deleted_raw_laws_individually_violable": all(row["witness_violating_only_deleted_law"] for row in rows),
        "deletions_leaving_unheld_distinctions": [row["law_index"] for row in rows if row["distinctions_no_longer_held"]],
        "study_part_a_mismatches": mismatches,
        "deletion_details": rows,
    }


def keep_set_checks(knots, first_layer, study):
    top = [row["law"] for row in study if row["needed at the top"]]
    keep = [row["law"] for row in study if row["needed at the top"] or row["needed for its own crossing triple"]]
    reports = {}
    for name, indices in (("keep_only_top_necessary_laws", top), ("drop_all_individually_spare_laws", keep)):
        retained = [knots[i] for i in indices]
        reports[name] = {
            "retained_law_indices": indices,
            "held_distinctions": len(set(chain.from_iterable(retained))),
            "declared_readings": read_stage(retained, 2, first_layer),
        }
    return reports


def main(pilot):
    start = perf_counter()
    gate = registered_reader()
    earlier_founder = load(EARLIER / "growth_founder.json")["first_seed_in_prefix"]
    earlier_two = load(EARLIER / "growth_other.json")["7"]["candidate_checks"][0]
    first_layer = tuples(earlier_two["template"])
    layers = {1: first_layer}
    for height in (2, 3):
        layers[height] = substitute(layers[height - 1], first_layer)
    first_founder_order = tuples(earlier_founder["knots"])
    first_founder_blocks = tuples(earlier_founder["blocks"])

    def rename(items):
        return sorted(tuple(sorted(FOUNDER_RENAMING[v] for v in triple)) for triple in items)

    result = {
        "registered_gate_digest": GATE_SHA,
        "earlier_founder_renaming": FOUNDER_RENAMING,
        "earlier_founder_laws_map_to_first_layer": rename(first_founder_order) == sorted(first_layer),
        "earlier_founder_blocks_map_to_groups": rename(first_founder_blocks) == [(0, 1, 2), (3, 4, 5), (6, 7, 8)],
        "earlier_founder_order": replay(first_founder_order, gate, range(1, 8)),
        "height": {},
    }
    earlier_order = tuples(earlier_two["birth_order"])
    renamed_earlier_order, _ = first_appearance(earlier_order)
    for height, stage in layers.items():
        saved = load(OUT / f"tower_h{height}.json")
        saved_order = tuples(saved["birth order (relabelled)"])
        components, pair_counts = pair_components(stage)
        canonical_order = [stage[i] for component in components for i in component]
        renamed_order, names = first_appearance(canonical_order)
        stage_result = {
            "laws": len(stage),
            "held_distinctions": len(names),
            "pair_component_sizes": [len(component) for component in components],
            "co_knotted_pairs_by_holder_count": dict(pair_counts),
            "distinction_holdings_beyond_second": sum(max(0, count - 2) for count in Counter(chain.from_iterable(stage)).values()),
            "canonical_to_recorded_distinction_names": names,
            "relabelled_canonical_order_matches_record": renamed_order == saved_order,
        }
        if height == 2:
            stage_result["earlier_two_layer_order_matches_record_after_renaming"] = renamed_earlier_order == saved_order
            stage_result["earlier_two_layer_law_set_matches_substitution"] = set(earlier_order) == set(stage)
            stage_result["all_subcollections_faithful_if_all_raw_witnesses_hold"] = (
                "Each deleted raw law is falsifiable with all other laws and remains so with fewer laws. "
                "Every other projection retains the words witnessed by the full stage."
            )
            first = stage[0]
            disjoint = next(k for k in stage if set(k).isdisjoint(first))
            stage_result["example_pair_illegal_first_two_laws"] = first_appearance([first, disjoint])[0]
        if height <= 2:
            start_stage = perf_counter()
            prefix_sizes = (7, 25, 49) if pilot and height == 2 else range(1, len(stage) + 1)
            stage_result["recorded_order_replay"] = replay(saved_order, gate, prefix_sizes)
            stage_result["prefix_elapsed_seconds"] = round(perf_counter() - start_stage, 4)
            start_stage = perf_counter()
            stage_result["readings"] = read_stage(stage, height, first_layer)
            stage_result["readings_elapsed_seconds"] = round(perf_counter() - start_stage, 4)
            start_stage = perf_counter()
            deletion_indices = (0, 24, 48) if pilot and height == 2 else range(len(stage))
            rows = deletion_checks(stage, height, first_layer, gate, deletion_indices)
            if height == 2:
                study_deletions = load(OUT / "spare.json")["part A"]
                stage_result["deletions"] = summarize_deletions(rows, study_deletions)
                stage_result["combined_deletions"] = keep_set_checks(stage, first_layer, study_deletions)
            else:
                stage_result["deletions"] = rows
            stage_result["deletions_elapsed_seconds"] = round(perf_counter() - start_stage, 4)
        result["height"][height] = stage_result
    result["wall_seconds"] = round(perf_counter() - start, 4)
    result["peak_rss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    evidence = main(args.pilot)
    if args.pilot:
        heights = evidence["height"][2]
        print(json.dumps({
            "prefixes": heights["recorded_order_replay"]["prefixes_tested"],
            "prefix_seconds": heights["prefix_elapsed_seconds"],
            "deletions": heights["deletions"]["deletions_tested"],
            "deletion_seconds": heights["deletions_elapsed_seconds"],
            "readings_seconds": heights["readings_elapsed_seconds"],
            "middle_word_count": heights["readings"]["middle_word_count"],
            "words_with_only_top_necessary_laws": heights["combined_deletions"]["keep_only_top_necessary_laws"]["declared_readings"]["top_words"],
            "words_after_dropping_all_spare_laws": heights["combined_deletions"]["drop_all_individually_spare_laws"]["declared_readings"]["top_words"],
            "earlier_order_matches": heights["earlier_two_layer_order_matches_record_after_renaming"],
            "total_wall_seconds": evidence["wall_seconds"],
            "peak_rss_kib": evidence["peak_rss_kib"],
        }, indent=2))
    else:
        (HERE / "height2_counts.json").write_text(json.dumps(evidence, indent=2) + "\n")
