"""Audit random-rank custody, original literal certificates, and every written-step profile."""

from argparse import ArgumentParser
from collections import Counter
from gzip import decompress
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random
from struct import Struct

import numpy as np
from pysat.solvers import Cadical153
from scipy.stats import binom


def read(path):
    blob = path.read_bytes()
    return json.loads(decompress(blob)), sha256(blob).hexdigest()


def audit_ranks(record):
    size = record["old_structural_count"]["nominal"]
    count = record["raw_nominal_draws"]
    state = Random(int(record["seed_sha256_hex"], 16))
    bits = size.bit_length()
    random_bits = state.getrandbits
    expected = {r["draw"]: r["nominal_rank"] for r in record["signed_draws"]}
    require(len(expected) == len(record["signed_draws"]), "Duplicate nominal draw number")
    sequence = sha256()
    pack = Struct("<Q").pack
    batch = bytearray()
    for draw in range(1, count+1):
        rank = random_bits(bits)
        while rank >= size:
            rank = random_bits(bits)
        batch.extend(pack(rank))
        if draw in expected:
            require(rank == expected.pop(draw), "The signed draw is not the frozen nominal rank")
        if draw % 8192 == 0:
            sequence.update(batch)
            batch.clear()
    sequence.update(batch)
    require(not expected and sequence.hexdigest() == record["nominal_rank_sha256_le_u64"], "The complete random-rank stream changed")


def require(condition, message):
    if not condition:
        raise ValueError(message)


class SeparateSteps:
    def __init__(self, base, n):
        self.board = np.full((n, n), 999, dtype=np.int32)
        np.fill_diagonal(self.board, 0)
        for row in base:
            for u, v in combinations(row, 2):
                self.board[u, v] = self.board[v, u] = 1
        self.cache = {}

    def matrix(self, omit):
        if omit not in self.cache:
            table = self.board.copy()
            if omit is not None:
                table[omit, :] = table[:, omit] = 999
            for k in range(table.shape[0]):
                np.minimum(table, table[:, k, None] + table[k, None, :], out=table)
            self.cache[omit] = table
        return self.cache[omit]

    def profile(self, left, right, omit):
        table = self.matrix(omit)
        return [[None if t == 999 else int(t) for t in row] for row in table[np.ix_(left, right)]]


def min_steps(profile):
    finite = [x for row in profile for x in row if x is not None]
    return min(finite) if finite else None


def bin_name(value):
    if value is None:
        return "unreachable"
    return "4+" if value >= 4 else str(value)


def signed(pins):
    return [v+1 if b else -(v+1) for v, b in pins]


def flip(pins):
    return tuple((v, 1-b) for v, b in pins)


def audit_projections(base, panels):
    with Cadical153(bootstrap_with=[signed((v, b) for v in row) for row in base for b in (0, 1)]) as board:
        for panel in panels:
            axes = panel["axes"]
            require(axes == sorted(set(axes)), "Original projection axes changed identities")
            if panel["status"] == "full":
                require(all(board.solve(assumptions=signed((v, code >> i & 1) for i, v in enumerate(axes))) for code in range(1 << len(axes))),
                        "An original panel called full has a forbidden word")
                continue
            pins = panel["forbidden_pins"]
            values = tuple(zip(axes, map(int, panel["missing_word"]), strict=True))
            require(set(map(tuple, pins)) <= set(values), "The forbidden full word does not contain its signed subword")
            require(all(not board.solve(assumptions=signed(row)) for row in (pins, flip(pins), values, flip(values))),
                    "The independent solver found a forbidden-word extension")
            if panel.get("cause") == "contained_written_knot":
                require({v for v, _ in pins} == set(base[panel["written_lower_index"]]) and len({b for _, b in pins}) == 1,
                        "The easy obstruction lost its individual written knot")


def audit_interval(row, alpha):
    n, k = row["signed"], row["original_missing"]
    if n == 0:
        require(row["missing_fraction"] is None and row["exact_95"] is None and row["simultaneous_95"] is None, "Empty distance bin gained an estimate")
        return
    require(row["missing_fraction"] == k/n, "Conditional fraction changed its denominator")
    for level, field in ((.05, "exact_95"), (alpha, "simultaneous_95")):
        lo, hi = row[field]
        require((lo == 0 if k == 0 else abs(binom.sf(k-1, n, lo)-level/2) < 1e-10)
                and (hi == 1 if k == n else abs(binom.cdf(k, n, hi)-level/2) < 1e-10), "Binomial confidence endpoint changed")


def check_state(base, model, pins, omitted):
    state = int(model, 16)
    require(all(state >> v & 1 == b for v, b in pins), "A complete original changes a signed measured or hidden value")
    for i, (v, w, x) in enumerate(base):
        equal = (state >> v & 1) == (state >> w & 1) == (state >> x & 1)
        require(equal == (i == omitted), "A signed cut state does not violate exactly the named written knot")


def audit_certificates(base, proofs, sample_by_pair):
    total = 0
    rows = [signed((v, b) for v in row) for row in base for b in (0, 1)]
    with Cadical153(bootstrap_with=rows) as checker:
        for proof in proofs:
            pair = tuple(proof["physical_variant_indices"])
            enrolled = sample_by_pair[pair]
            require(proof["shared_public"] == enrolled["public"] and proof["family"] == enrolled["family"], "A full candidate changed typed enrollment")
            fixed = tuple(map(tuple, proof["signed_original_pins"]))
            for model, pins in zip(proof["complete_originals_hex"], (fixed, flip(fixed)), strict=True):
                check_state(base, model, pins, None)
                total += 1
            cut_pins = {}
            earlier = []
            for side, parent in enumerate(proof["parents"]):
                hidden = []
                if parent["family"] == "A":
                    v = parent["replaced_original"]
                    earlier.append((v, 1-dict(parent["old_original_pins"])[v]))
                for source in parent["first_joins"]:
                    feeds = source["feeds"]
                    hidden.extend(role["hidden"] for role in feeds)
                    for i, role in enumerate(feeds):
                        cut = role["lower_index"]
                        require(cut not in cut_pins, "One lower knot was credited twice")
                        if parent["family"] == "C":
                            cut_pins[cut] = ((role["hidden"], 0), (feeds[1-i]["hidden"], 1))
                        else:
                            cut_pins[cut] = ()
                require(hidden == enrolled["hidden_roles"][side], "A full candidate lost one of the four recorded roles")
            for witness in proof["cut_originals_hex"]:
                cut = witness["lower_index"]
                pinned = (*fixed, *cut_pins.pop(cut))
                for model, pins in zip(witness["states_hex"], (pinned, flip(pinned)), strict=True):
                    check_state(base, model, pins, cut)
                    total += 1
            require(not cut_pins and len(proof["cut_originals_hex"]) == 8, "A full certificate lost one of its eight cuts")
            actual = (*fixed, *earlier)
            for orientation in (actual, flip(actual)):
                require(checker.solve(assumptions=signed(orientation)) == enrolled["A_old_context_both_signs_live"],
                        "The earlier transported original context disagrees")
    return total


def audit(record):
    base = record["base"]
    require(sha256(json.dumps(base, separators=(",", ":")).encode()).hexdigest() == record["base_sha256"], "Original roster checksum changed")
    audit_ranks(record)
    panels = record["original_projections"]
    audit_projections(base, panels)
    steps = SeparateSteps(base, record["n"])
    tally = Counter()
    physical = set()
    full = set()
    sample_by_pair = {}
    for row in record["signed_draws"]:
        pair = tuple(row["variant_indices"])
        physical.add(pair)
        left, right = row["hidden_roles"]
        require(len(left) == len(right) == 4 and row["public"][0] not in (*left, *right), "The two hidden-role lists lost their types")
        projection = panels[row["projection_index"]]["status"]
        if projection == "full":
            full.add(pair)
            sample_by_pair[pair] = row
        tally["all", projection] += 1
        for omit, stem, slot in ((None, "profile", "minimum"), (row["public"][0], "profile_avoiding_shared_name", "avoiding_shared_name")):
            expected = steps.profile(left, right, omit)
            value = min_steps(expected)
            require(expected == row[stem] and value == row["steps" if omit is None else "steps_avoiding_shared_name"], "A written-step matrix disagrees")
            tally[slot, bin_name(value), projection] += 1
    stats = record["conditional_original_fraction"]
    alpha = record["simultaneous_alpha_per_interval"]
    audit_interval(stats["all"], alpha)
    for key in ("missing", "full"):
        require(tally["all", key] == stats["all"]["original_" + key], "Overall original panel counts changed")
    for stratum in ("minimum", "avoiding_shared_name"):
        for name, row in stats[stratum].items():
            audit_interval(row, alpha)
            for key in ("missing", "full"):
                require(tally[stratum, name, key] == row["original_" + key], "Distance-stratified original panel counts changed")
    require(len(physical) == record["distinct_sampled_signed_spellings"] and full == {tuple(r["physical_variant_indices"]) for r in record["native_paid_candidates"]},
            "The paid handoff does not contain exactly the distinct original-surviving spellings")
    return {"cell": record["roster_id"], "nominal_ranks_reproduced": record["raw_nominal_draws"], "step_matrices_verified": 2*len(record["signed_draws"]),
            "old_projections_verified": len(panels), "distinct_full_candidate_receipts": len(full), "conditional": stats,
            "explicit_full_candidate_states_verified": audit_certificates(base, record["native_paid_candidates"], sample_by_pair)}


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("paths", nargs="+", type=Path)
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args()
    results = []
    for path in args.paths:
        observation, checksum = read(path)
        results.append(audit(observation) | {"source": path.name, "sha256": checksum})
    blob = (json.dumps({"status": "verified", "cases": results}, separators=(",", ":")) + "\n").encode()
    with args.output.open("xb") as file:
        file.write(blob)
    print(sha256(blob).hexdigest(), [(row["cell"], row["nominal_ranks_reproduced"], row["step_matrices_verified"]) for row in results])
