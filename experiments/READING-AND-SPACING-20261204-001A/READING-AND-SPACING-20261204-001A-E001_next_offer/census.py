"""Certify the complete next-offer question at one archived stage.

A pair of full states agrees on the pre-200 names and disagrees on 92.
For every offered knot that both satisfy, that same pair survives the offer.
Only offers not covered this way need a separate determination or gate check.
Fresh thirds can always be chosen opposite one member of the old pair.
"""

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random
import resource
import sys
from time import perf_counter

import numpy as np
from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name
OLD = "REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births"
PREVIOUS = "SECOND-BINDING-20261203-001/SECOND-BINDING-20261203-001-E001_free_continuations"
WITNESS = ROOT / "artifacts" / OLD / "witness_grown.json"
BRANCHES = ROOT / "artifacts" / PREVIOUS
OLDER = tuple(range(92))
TARGET = 92
WEIGHTINGS = (Fraction(3, 5), Fraction(9, 10))
EXPECTED_WITNESS = "21a8c7d8882aa33205f4cfe5c750def5518efbac52a4e6cc010717aef84e7751"
EXPECTED_CASE = "3de046edef0afee47b78dc738917b343e74fb6ffdc874e4fafc5e23681c95b29"
EXPECTED_PARENT = "5ae471a3fe5aeb397425fe3f88683382f2af18547e34df971678a550b1e915e7"
EXPECTED_SUFFIX = "cfa1dc1db600de972b3160a7443a2dea7d707e33b7c772586b3adf2e4d62e014"
PHASE_SEED = 202612040071


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def file_digest(path):
    return sha256(path.read_bytes()).hexdigest()


def stored_stage(case):
    case_path = BRANCHES / "continuations" / (case + ".json")
    receipt_path = BRANCHES / "independent" / (case + ".json")
    history = json.loads(WITNESS.read_bytes())
    continuation = json.loads(case_path.read_bytes())
    receipt = json.loads(receipt_path.read_bytes())
    parent = tuple(tuple(x) for x in (history["base"] + history["births"][:200]))
    suffix = tuple(tuple(x) for x in continuation["suffix"])
    laws = parent + suffix
    width = max(max(k) for k in laws) + 1
    if (file_digest(WITNESS) != EXPECTED_WITNESS or digest(parent) != EXPECTED_PARENT
            or continuation["parent_sha256"] != EXPECTED_PARENT or receipt["parent_sha256"] != EXPECTED_PARENT
            or continuation["suffix_sha256"] != digest(suffix) or receipt["suffix_sha256"] != digest(suffix)
            or receipt["source_sha256"] != file_digest(case_path) or continuation["case"] != case
            or not receipt["endpoint"]["passes"] or receipt["prefixes"]["failures"]
            or len(suffix) != 400 or len(laws) != len(set(laws)) or len(laws) != 633
            or parent[-1] != (37, 53, TARGET) or {v for k in parent[:-1] for v in k} != set(OLDER)
            or {v for k in laws for v in k} != set(range(width))
            or any(len(k) != 3 or not k[0] < k[1] < k[2] for k in laws)):
        raise ValueError("archive identity, numbering, or the inherited verification receipt differs")
    if case == "case-007" and (file_digest(case_path) != EXPECTED_CASE or digest(suffix) != EXPECTED_SUFFIX
                               or width != 251 or receipt["only_92_differs"]):
        raise ValueError("the scored terminal branch differs from the authorized case")
    pairs = [continuation["determination"]["certificate"]["states_hex"], receipt["independent_twin"]]
    paths = (WITNESS, case_path, receipt_path)
    return laws, width, [tuple(int(x, 16) for x in p) for p in pairs], paths


def catalogue(laws, width):
    held_pairs = sorted({p for k in laws for p in combinations(k, 2)})
    laid = set(laws)
    ways = Counter()
    for a, b in held_pairs:
        for c in range(width):
            if c != a and c != b:
                k = tuple(sorted((a, b, c)))
                if k not in laid:
                    ways[k] += 1
    old = sorted(ways)
    fresh = [(a, b, width) for a, b in held_pairs]
    invalid = 2 * len(held_pairs) + 3 * len(laid)
    if sum(ways.values()) + invalid != len(held_pairs) * width:
        raise AssertionError("old-third raw-draw incidences do not partition")
    return old, fresh, ways


def check_pair(states, laws, width):
    left, right = states
    if max(states).bit_length() > width or min(states) < 0:
        raise ValueError("state exceeds the declared names")
    changed = left ^ right
    if changed & ((1 << len(OLDER)) - 1) or not changed & (1 << TARGET):
        raise ValueError("the two states do not share the inputs or have opposite outputs")
    for state in states:
        if any((state >> a) & 1 == (state >> b) & 1 == (state >> c) & 1 for a, b, c in laws):
            raise ValueError("one raw state violates a held knot")
    return (right, left) if left & (1 << TARGET) else (left, right)


def survivor_mask(offers, states, width):
    """True when the offer can use these two concrete states unchanged."""
    a, b, c = offers.T
    survives = np.ones(len(offers), dtype=np.bool_)
    for state in states:
        bits = np.fromiter((bool(state & (1 << v)) for v in range(width)), dtype=np.bool_, count=width)
        survives &= (bits[a] != bits[b]) | (bits[a] != bits[c])
    return survives


def nae(literals):
    return (tuple(literals), tuple(-x for x in literals))


class Twins:
    """Two exact copies with earlier names identified and opposite output units."""

    def __init__(self, laws, width):
        self.width = width
        self.nvars = 2 * width - len(OLDER)
        self.next_selector = self.nvars + 1
        self.rng = random.Random(PHASE_SEED)
        clauses = [clause for second in (False, True) for k in laws
                   for clause in nae(self.variables(k, second))]
        clauses.extend(((-self.var(TARGET, False),), (self.var(TARGET, True),)))
        self.solver = Minisat22(bootstrap_with=clauses)

    def var(self, v, second):
        return v + 1 + (self.width - len(OLDER) if second and v >= len(OLDER) else 0)

    def variables(self, k, second):
        return tuple(self.var(v, second) for v in k)

    def try_offer(self, offer):
        selector = self.next_selector
        self.next_selector += 1
        for second in (False, True):
            for clause in nae(self.variables(offer, second)):
                self.solver.add_clause((-selector, *clause))
        # Preferences diversify certificates. Only an exact UNSAT excludes a pair.
        phases = self.rng.getrandbits(self.nvars)
        self.solver.set_phases([i + 1 if phases & (1 << i) else -i - 1 for i in range(self.nvars)])
        pair = None
        if self.solver.solve(assumptions=(selector,)):
            positive = {x for x in self.solver.get_model() if x > 0}
            pair = tuple(sum(1 << v for v in range(self.width) if self.var(v, second) in positive)
                         for second in (False, True))
        self.solver.add_clause((-selector,))
        return pair

    def close(self):
        self.solver.delete()


def gate(laws):
    sys.path.insert(0, str(ROOT / "experiments" / OLD))
    from growth import faithful

    if faithful(laws):
        return {"passes": True}
    # Obtain an exact refusal that can also be replayed in a single SAT copy.
    sys.path.insert(0, str(ROOT / "experiments" / PREVIOUS))
    from referee import endpoint_gate

    refusal = endpoint_gate(laws)
    if refusal["passes"]:
        raise AssertionError("two whole-stage gate readers disagreed")
    if "missing_word" in refusal:
        return {"passes": False, "missing_triple": refusal["triple"],
                "missing_word": "".join(map(str, refusal["missing_word"]))}
    return {"passes": False, "allowed": False}


def census():
    started = perf_counter()
    laws, width, initial, source_paths = stored_stage("case-007")
    old, fresh, ways = catalogue(laws, width)
    remaining = np.array(old, dtype=np.int32)
    catalogue_seconds = perf_counter() - started
    witnesses = []
    removed = []
    for pair in initial:
        pair = check_pair(pair, laws, width)
        if pair in witnesses:
            continue
        covered = survivor_mask(remaining, pair, width)
        witnesses.append(pair)
        removed.append(int(covered.sum()))
        remaining = remaining[~covered]

    determinations = []
    solver = Twins(laws, width)
    queries = 0
    screening_started = perf_counter()
    try:
        while len(remaining):
            offer = tuple(map(int, remaining[0]))
            queries += 1
            pair = solver.try_offer(offer)
            if pair is None:
                determinations.append({"offer": offer})
                remaining = remaining[1:]
            else:
                pair = check_pair(pair, (*laws, offer), width)
                covered = survivor_mask(remaining, pair, width)
                if not covered[0]:
                    raise AssertionError("SAT pair failed to cover its own offer")
                removed.append(int(covered.sum()))
                witnesses.append(pair)
                remaining = remaining[~covered]
    finally:
        solver.close()
    screening_seconds = perf_counter() - screening_started
    gates_started = perf_counter()
    for item in determinations:
        item["gate"] = gate((*laws, item["offer"]))
    gate_seconds = perf_counter() - gates_started
    if sum(removed) + len(determinations) != len(old):
        raise AssertionError("coverage does not partition the complete old menu")

    winners = [row["offer"] for row in determinations if row["gate"]["passes"]]
    winning_incidences = sum(ways[k] for k in winners)
    pair_count = len(fresh)
    # All fresh choices always have a compatible pair. No fresh raw mass can win.
    multiplicities = Counter(ways.values())
    primary_mass = {str(float(b)): str(b * winning_incidences / (pair_count * width)) for b in WEIGHTINGS}
    raw_nondraws = 2 * pair_count + 3 * len(laws)
    valid_mass = {str(float(b)): str(1 - b * raw_nondraws / (pair_count * width)) for b in WEIGHTINGS}
    paths = (*source_paths, ROOT / "experiments" / OLD / "growth.py", ROOT / "experiments" / OLD / "gate_words.cpp",
             ROOT / "experiments" / PREVIOUS / "referee.py", HERE / "census.py", HERE / "contract.json")
    return {
        "case": "case-007", "terminal_birth": 600, "target": TARGET, "older_names": OLDER, "stage": laws,
        "stage_sha256": digest(laws), "names": width, "next_fresh_name": width, "weightings": list(map(float, WEIGHTINGS)),
        "sources": {str(p.relative_to(ROOT)): file_digest(p) for p in paths},
        "catalogue": {"old": {"count": len(old), "sha256": digest(old)}, "fresh": {"count": len(fresh), "sha256": digest(fresh)},
                      "sort": "Lexicographic triples in ascending member order; digest is SHA256 of compact JSON.",
                      "held_pairs": pair_count, "old_offer_counts_by_number_of_held_pairs": dict(sorted(multiplicities.items())),
                      "nonrepeat_support_mass_per_raw_draw": valid_mass},
        "witness_pairs": [[hex(x), hex(y)] for x, y in witnesses], "newly_covered_old_offers_per_pair": removed,
        "fresh_extension": "Each copy assigns name 251 opposite the value of the lower-numbered name of the held pair.",
        "determinations": determinations, "joint_winners": winners,
        "joint_winner_probability_per_raw_draw": primary_mass,
        "certified_ambiguous_old_offers": sum(removed), "certified_ambiguous_fresh_offers": len(fresh),
        "phase_seed": PHASE_SEED, "two_copy_offer_queries": queries,
        "joint_test": "A surviving twin excludes joint success independently of gate status. The whole-stage gate is read for every determination.",
        "seconds": {"archive_and_catalogue": catalogue_seconds, "screen_uncovered": screening_seconds,
                    "determination_gates": gate_seconds, "total": perf_counter() - started},
        "peak_process_mib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024,
    }


def benchmark():
    """Unscored nearby archive. Never evaluate the full scientific question here."""
    laws, width, seeds, _ = stored_stage("case-009")
    started = perf_counter()
    catalogue_old, fresh, _ = catalogue(laws, width)
    elapsed = perf_counter() - started
    rng = random.Random(1776)
    sample = rng.sample(catalogue_old, 192)
    rates = {}
    for count in (16, 64, 192):
        started = perf_counter()
        solver = Twins(laws, width)
        try:
            for offer in sample[:count]:
                solver.try_offer(offer)
        finally:
            solver.close()
        rates[count] = perf_counter() - started
    array = np.array(catalogue_old, dtype=np.int32)
    started = perf_counter()
    for _ in range(8):
        survivor_mask(array, seeds[0], width)
    scans = perf_counter() - started
    started = perf_counter()
    if not gate(laws)["passes"]:
        raise AssertionError("unscored archived stage failed its existing gate")
    print(json.dumps({"unscored_stage": "case-009", "knots": len(laws), "names": width,
                      "held_pairs": len(fresh), "old_offers": len(catalogue_old), "catalogue_seconds": elapsed,
                      "direct_twin_query_seconds": rates, "eight_full_scans_seconds": scans,
                      "whole_stage_gate_seconds": perf_counter() - started,
                      "peak_process_mib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("benchmark", "run"))
    args = parser.parse_args()
    if args.mode == "benchmark":
        benchmark()
        return
    if not (HERE / "contract.json").is_file():
        raise SystemExit("the experiment contract is missing")
    result = census()
    OUT.mkdir(parents=True, exist_ok=True)
    temporary = OUT / "census.tmp"
    temporary.write_text(json.dumps(result, separators=(",", ":")) + "\n")
    temporary.replace(OUT / "census.json")
    print(json.dumps({k: result[k] for k in ("stage_sha256", "catalogue", "certified_ambiguous_old_offers",
                                             "certified_ambiguous_fresh_offers", "joint_winners",
                                             "two_copy_offer_queries", "seconds", "peak_process_mib")}, indent=2))


if __name__ == "__main__":
    main()
