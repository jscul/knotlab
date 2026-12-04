"""Read every ordered second offer after the 124 frozen local repairs."""

import argparse
from dataclasses import dataclass
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
import random
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREDECESSOR = ROOT / "research/READING-AND-SPACING-20261204-001"
FROZEN_COMMIT = "db70393313b02b680f4e37466c8b369869a85865"
WORD_COUNT = 64
FIXED = tuple(range(92))
OUTPUT = 92


@cache
def previous():
    script = PREDECESSOR / "independent/check.py"
    spec = spec_from_file_location("independent_reading_spacing", script)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def digest(data):
    return sha256(json.dumps(data, separators=(",", ":")).encode("ascii")).hexdigest()


def read(path):
    return json.loads(path.read_text())


def occupied(stage):
    return tuple(sorted({x for knot in stage for x in knot}))


def held_pairs(stage):
    return {p for knot in stage for p in combinations(knot, 2)}


def legal_proposal(stage, knot):
    if knot in stage or not any(p in held_pairs(stage) for p in combinations(knot, 2)):
        return False
    names = set(occupied(stage))
    return set(knot) - names in (set(), {max(names) + 1})


def packed(knots):
    return np.array(knots, dtype="<u2").reshape(-1, 3)


@dataclass
class Menu:
    retained: np.ndarray
    newly_supported: np.ndarray
    fresh: tuple
    removed_root_index: int
    added_pairs: tuple


class Catalogue:
    """Retain the root catalogue once and generate a complete delta per repair."""

    def __init__(self, stage):
        self.names = occupied(stage)
        if self.names != tuple(range(len(self.names))):
            raise ValueError("The archived raw names must be consecutive")
        self.placed = set(stage)
        self.pairs = held_pairs(stage)
        self.old = sorted({tuple(sorted((a, b, c))) for a, b in self.pairs for c in self.names if c != a and c != b}
                          - self.placed)
        self.index = {t: i for i, t in enumerate(self.old)}
        self.matrix = packed(self.old)
        self.fresh_name = len(self.names)

    def after(self, first):
        removed = self.index[first]
        new_pairs = set(combinations(first, 2)) - self.pairs
        delta = {tuple(sorted((a, b, c))) for a, b in new_pairs for c in self.names if c != a and c != b}
        new_old = sorted(delta - self.placed - self.index.keys() - {first})
        all_fresh = tuple((*pair, self.fresh_name) for pair in sorted(self.pairs | new_pairs))
        return Menu(self.matrix, packed(new_old), all_fresh, removed, tuple(sorted(new_pairs)))


def covering_lanes(query, matrix):
    """Each bit is one explicitly checked counterexample pair."""
    if query.count > WORD_COUNT:
        raise ValueError("The packed seed bank exceeded one word")
    x, y, z = matrix.T
    left = np.array(query.first, dtype=np.uint64)
    right = np.array(query.second, dtype=np.uint64)
    return (((left[x] ^ left[y]) | (left[x] ^ left[z])) & ((right[x] ^ right[y]) | (right[x] ^ right[z]))) != 0


def seed(query, certificates, branch_index):
    ref = previous()
    seen = set()
    retained = []
    for cert in certificates:
        a, b = (int(s, 16) if isinstance(s, str) else s for s in cert)
        if (a, b) not in seen:
            query.remember((a, b))
            retained.append((hex(a), hex(b)))
            seen.add((a, b))
    known = len(retained)
    rng = random.Random(52018 + branch_index)
    for _ in range(WORD_COUNT - query.count):
        signs = [x if rng.getrandbits(1) else -x for x in range(1, 2 * query.width + 1)]
        query.solver.set_phases(signs)
        if not query.solver.solve():
            raise ValueError("A scheduled first offer already determined the holder")
        states = query.current_model()
        if states not in seen:
            a, b = query.remember(states)
            retained.append((hex(a), hex(b)))
            seen.add(states)
    if not retained:
        raise ValueError("No raw disagreement was found after a listed first offer")
    ref.verify_disagreement(query.stage, query.fixed, query.output, retained[0])
    return retained, known


def permanent_obstructions():
    source = read(PREDECESSOR / "independent/cross_checks.json")
    rows = source["predictions"]["stages"]["closest"]["raw_determining_checks"]
    rules = {}
    for row in rows:
        failure = row["mixed_word_obstruction"]
        if not failure["excluded_from_every_later_legal_continuation"]:
            raise ValueError("A permanent mixed-word certificate was never admitted")
        offer = tuple(failure["offer"])
        older = tuple(failure["earlier_ports"])
        mixed = tuple(failure["lost_mixed_words"])
        if not all(x in FIXED for x in older) or any(len(set(w)) != 2 for w in mixed):
            raise ValueError("The permanent certificate is not on a mixed word of older names")
        rules[offer] = (older, mixed)
    if len(rules) != 2:
        raise ValueError("The predecessor must identify exactly two permanent refusals")
    return rules


def gate_second(stage, second, permanent):
    ref = previous()
    extended = stage + (second,)
    if second in permanent:
        older, mixed = permanent[second]
        with ref.Projection(extended) as projection:
            kept = projection.words(older)
        if any(w in kept for w in mixed):
            raise ValueError("A permanent refusal recovered an absent mixed word")
        return {"passes": False, "basis": "a required older mixed word stays absent under additions",
                "support": older, "missing_mixed": mixed}
    return ref.previous_gate()(extended)


def verify_branch(first, catalogue, endpoint, prior_pairs, permanent, fixed_word, index):
    ref = previous()
    started = perf_counter()
    child = endpoint + (first,)
    menu = catalogue.after(first)
    first_gate = ref.previous_gate()(child)
    if not first_gate["passes"]:
        raise ValueError(f"The listed first offer fails the independent gate: {first}")
    local = ref.local_arms(endpoint, FIXED, fixed_word, OUTPUT, first)
    if not ref.verifies_candidate(local):
        raise ValueError(f"The listed first offer fails the frozen local criterion: {first}")
    inherited = [pair for pair in prior_pairs if all(ref.holds(int(s, 16), first) for s in pair)]
    raw = []
    fallback = 0
    with ref.Disagreements(child, FIXED, OUTPUT) as query:
        witnesses, inherited_count = seed(query, inherited, index)
        left_old = covering_lanes(query, menu.retained)
        left_old[menu.removed_root_index] = True  # already laid, so it is outside this menu
        left_new = covering_lanes(query, menu.newly_supported)
        untested = [tuple(map(int, k)) for k in menu.retained[~left_old]]
        untested.extend(tuple(map(int, k)) for k in menu.newly_supported[~left_new])
        for second in sorted(untested):
            survives, called_sat = query.try_offer(second)
            fallback += called_sat
            if survives:
                continue
            verdict = gate_second(child, second, permanent)
            if verdict["passes"]:
                with ref.Projection(child + (second,)) as projection:
                    if projection.words((OUTPUT,)) != ("0", "1"):
                        raise ValueError("The apparently legal determination is constant")
            raw.append({"second": second, "enabled_by_a_new_pair": second not in catalogue.index,
                        "determines_without_first": second in permanent, "gate": verdict})
    if set(permanent) - {row["second"] for row in raw}:
        raise ValueError("The child failed to contain both inherited permanent refusals in its exact raw list")
    for fresh in menu.fresh:
        counter = (int(s, 16) for s in witnesses[0])
        x, _, new = fresh
        extended = [s | ((1 - ref.bit(s, x)) << new) for s in counter]
        if not all(ref.holds(s, fresh) for s in extended):
            raise ValueError("Fresh-third extension failed")
    return {"first": first, "old": len(menu.retained) - 1 + len(menu.newly_supported),
            "fresh": len(menu.fresh), "newly_supported_old": len(menu.newly_supported), "new_pairs": menu.added_pairs,
            "newly_supported_old_sha256": sha256(menu.newly_supported.tobytes()).hexdigest(),
            "fresh_sha256": digest(menu.fresh), "first_gate_triples": first_gate["triple_projections"],
            "first_stage_counterexample": witnesses[0], "seed_witnesses": len(witnesses),
            "inherited_witnesses": inherited_count, "seed_covered_old": int(left_old.sum() + left_new.sum()) - 1,
            "further_exact_queries": fallback, "uncovered_after_seed": len(untested), "raw_determining": raw,
            "seconds": round(perf_counter() - started, 6)}


def archived_control():
    ref = previous()
    old = ref.load_witness("grown228")
    first, second = old["births"][191:193]
    before = old["lower"] + old["births"][:191]
    read_inputs = (4, 8, 13, 14, 16)
    child = before + (first,)
    after = child + (second,)
    if not legal_proposal(before, first) or not legal_proposal(child, second):
        raise ValueError("The dated positive control changes the offer law")
    with ref.Disagreements(child, read_inputs, 37) as still_open, ref.Disagreements(after, read_inputs, 37) as fixed:
        if not still_open.solver.solve() or fixed.solver.solve():
            raise ValueError("The archived positive-control transition differs")
        a, b = ref.verify_disagreement(child, read_inputs, 37, still_open.current_model())
    with ref.Projection(after) as projection:
        if projection.words((37,)) != ("0", "1"):
            raise ValueError("The control does not hold a nonconstant reading")
    gates = [ref.previous_gate()(p)["passes"] for p in (child, after)]
    if not all(gates):
        raise ValueError("The exact gate rejected the historical positive control")
    return {"first": first, "second": second, "read_inputs": read_inputs, "output": 37,
            "both_gates_pass": gates, "first_stage_counterexample": [hex(a), hex(b)], "second_stage_twin": "UNSAT"}


def replay(limit=None):
    started = perf_counter()
    ref = previous()
    endpoint, _, source_hash = ref.load_exceptional_stage()
    prediction_file = PREDECESSOR / "prediction.json"
    prediction = read(prediction_file)["closest"]
    firsts = ref.normalized(prediction["gate_comparison"]["legal_predicted_offers_in_checked"])
    if (len(firsts) != 124 or firsts != tuple(sorted(set(firsts)))
            or tuple(prediction["fixed"]) != FIXED or prediction["output"] != OUTPUT):
        raise ValueError("The archived 124-branch panel changed")
    source = read(ref.ARTIFACTS_A / "census.json")
    root = Catalogue(endpoint)
    if len(root.old) != source["catalogue"]["old"]["count"] or digest(root.old) != source["catalogue"]["old"]["sha256"]:
        raise ValueError("Independent root offer coverage differs before the first birth")
    prior = [tuple(pair) for pair in source["witness_pairs"]]
    for pair in prior:
        ref.verify_disagreement(endpoint, FIXED, OUTPUT, pair)
    permanent = permanent_obstructions()
    positive_control = archived_control()
    rows = []
    for index, first in enumerate(firsts[:limit]):
        result = verify_branch(first, root, endpoint, prior, permanent, prediction["input_word"], index)
        rows.append(result)
        if len(rows) <= 2 or len(rows) % 20 == 0:
            print(f"Checked {len(rows)} first stages in {perf_counter() - started:.2f}s", flush=True)
    old = sum(row["old"] for row in rows)
    fresh = sum(row["fresh"] for row in rows)
    inherited = sum(r["second"] in permanent for row in rows for r in row["raw_determining"])
    extra = [(row["first"], r["second"]) for row in rows for r in row["raw_determining"] if r["second"] not in permanent]
    legal = [(row["first"], r["second"]) for row in rows for r in row["raw_determining"] if r["gate"]["passes"]]
    return {"freeze": FROZEN_COMMIT, "source_sha256": source_hash, "stage_sha256": digest(endpoint),
            "prediction_sha256": sha256(prediction_file.read_bytes()).hexdigest(), "firsts_sha256": digest(firsts),
            "scope": "one updated second menu per scheduled first offer; the other first offers are outside this population",
            "firsts_due": len(firsts), "firsts_checked": len(rows), "ordered_old_seconds": old, "ordered_fresh_seconds": fresh,
            "ordered_pairs": old + fresh, "ordered_second_offers_newly_supported_by_first": sum(
                row["newly_supported_old"] + len(row["new_pairs"]) for row in rows),
            "ordered_raw_determining": inherited + len(extra), "inherited_permanent_refusals": inherited,
            "new_raw_determining": extra, "legal_determining": legal, "historical_positive_control": positive_control,
            "digest_encoding": "Updated fresh menu SHA256 is compact JSON; new old menu SHA256 is lexicographic triples of unsigned little-endian 16-bit values.",
            "rows": rows, "seconds": round(perf_counter() - started, 6),
            "peak_rss_mib": round(getrusage(RUSAGE_SELF).ru_maxrss / 1024, 3)}


def self_test():
    ref = previous()
    before = ((0, 1, 2), (2, 3, 4), (5, 6, 7))
    first = (0, 1, 3)
    root = Catalogue(before)
    child = root.after(first)
    exact_old, exact_fresh = ref.offers(before + (first,))
    proposed = (set(root.old) - {first}) | {tuple(map(int, row)) for row in child.newly_supported}
    assert proposed == set(exact_old) and list(child.fresh) == exact_fresh
    assert (0, 3, 5) in proposed and (0, 3, 5) not in root.index and (0, 3, 8) in child.fresh
    with ref.Disagreements(before + (first,), (0, 1, 2, 3, 4, 5, 6), 7) as miter:
        models, _ = seed(miter, (), 0)
        matrix = packed(exact_old)
        covered = covering_lanes(miter, matrix)
        for entry, found in zip(exact_old, covered, strict=True):
            directly = any(all(ref.holds(int(s, 16), entry) for s in m) for m in models)
            assert found == directly
    print("Exact proposal expansion and packed disagreement screening fixtures passed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    command = parser.add_mutually_exclusive_group(required=True)
    command.add_argument("--self-test", action="store_true")
    command.add_argument("--smoke", type=int, choices=(1, 2, 3))
    command.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    result = replay(args.smoke)
    if args.verify:
        temporary = HERE / "receipt.tmp"
        temporary.write_text(json.dumps(result, indent=2) + "\n")
        temporary.replace(HERE / "receipt.json")
    print(json.dumps({k: v for k, v in result.items() if k not in ("rows", "new_raw_determining", "legal_determining")}
                     | {"new_raw_determining": len(result["new_raw_determining"]),
                        "legal_determining": len(result["legal_determining"])}, indent=2))


if __name__ == "__main__":
    main()
