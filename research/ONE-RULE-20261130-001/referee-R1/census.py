"""Independently count both block readings on the union of archived stages."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from ctypes import CDLL, POINTER, c_size_t, c_uint, c_uint8, c_uint32, c_uint64
from functools import lru_cache
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
from random import Random
import resource
import sys
from time import perf_counter

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GROWTH = ROOT / "research/NAE-LAYER-20261127-001/referee-R1"
sys.path.insert(0, str(GROWTH))
from growth_rule import advance, supports_of


READINGS = {"majority": "maj", "parity": "par"}
NAE_WORDS = [1, 2, 3, 4, 5, 6]
MAX_WIDTH = 22
WITNESS_COUNT = 256
WITNESS_SEED = 4463
STOCK = ((0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6))


def mask(names):
    return sum(1 << name for name in names)


def variable_table(width, name):
    """An integer with bit s set exactly when state s gives this name value 1."""
    byte_count = 1 << (width - 3)
    if name < 3:
        pattern = bytes(((0xAA, 0xCC, 0xF0)[name],))
    else:
        stride = 1 << (name - 3)
        pattern = b"\0" * stride + b"\xff" * stride
    return int.from_bytes(pattern * (byte_count // len(pattern)), "little")


def read_block(rule, a, b, c):
    if rule == "majority":
        return (a & b) | (c & (a | b))
    return a ^ b ^ c


class Stage:
    def __init__(self, supports, witness_seed):
        self.supports = supports
        names = {name for support in supports for name in support}
        self.width = len(names)
        if names != set(range(self.width)) or not 3 <= self.width <= MAX_WIDTH:
            raise ValueError(f"unsupported distinction roster of size {self.width}: {names}")
        self.full = (1 << (1 << self.width)) - 1
        self.ones = tuple(variable_table(self.width, name) for name in range(self.width))
        self.zeros = tuple(self.full ^ values for values in self.ones)
        self.support_masks = tuple(mask(support) for support in self.supports)
        self.laws = tuple(self.law_table(support) for support in self.supports)

        prefix = [self.full]
        for law in self.laws:
            prefix.append(prefix[-1] & law)
        self.allowed = prefix[-1]
        self.allowed_count = self.allowed.bit_count()
        if not self.allowed_count:
            raise ValueError("no allowed states")
        suffix = self.full
        broken = []
        for index in reversed(range(len(self.laws))):
            broken.append(prefix[index] & suffix & (self.full ^ self.laws[index]))
            suffix &= self.laws[index]
        self.violate_only = tuple(reversed(broken))

        self.blocks = np.array(list(combinations(range(self.width), 3)), dtype=np.int16)
        self.block_masks = np.array([mask(block.tolist()) for block in self.blocks], dtype=np.uint32)
        self.strict = np.array([
            all((int(block_mask) & support).bit_count() <= 1 for support in self.support_masks)
            for block_mask in self.block_masks
        ], dtype=np.uint8)

        allowed_bytes = self.allowed.to_bytes(1 << (self.width - 3), "little")
        flags = np.unpackbits(np.frombuffer(allowed_bytes, dtype=np.uint8), bitorder="little")
        assignments = np.flatnonzero(flags)
        if len(assignments) != self.allowed_count:
            raise AssertionError("witness conversion changed the allowed count")
        if len(assignments) > WITNESS_COUNT:
            indexes = Random(witness_seed).sample(range(len(assignments)), WITNESS_COUNT)
            assignments = assignments[indexes]
        names = np.arange(self.width)[:, None]
        self.witness_bits = (assignments[None, :] >> names) & 1
        self.witness_flip = flags[assignments[None, :] ^ (1 << names)]
        self.flip_sources = tuple(
            self.allowed & (self.allowed >> (1 << name)) & self.zeros[name]
            for name in range(self.width)
        )

    def law_table(self, support):
        all_one = all_zero = self.full
        for name in support:
            all_one &= self.ones[name]
            all_zero &= self.zeros[name]
        return self.full ^ (all_one | all_zero)

    def project(self, states, keep):
        """Existentially forget each distinction outside keep."""
        for name in range(self.width):
            if name not in keep:
                states = (states | (states >> (1 << name))) & self.zeros[name]
        return states

    def eligible(self, rule, block_table):
        # A changing single-distinction flip proves nonlocality for all
        # supports omitting that distinction. Remaining comparisons use
        # exact projections of the two output preimages.
        a, b, c = self.blocks.T
        x, y, z = (self.witness_bits[index] for index in (a, b, c))
        flips = tuple(self.witness_flip[index] for index in (a, b, c))
        if rule == "majority":
            changes = (flips[0] & (y ^ z), flips[1] & (x ^ z), flips[2] & (x ^ y))
        else:
            changes = flips
        observed_flip = np.array([change.any(axis=1) for change in changes]).T

        eligible = []
        projected_comparisons = 0
        for index, block in enumerate(self.blocks.tolist()):
            block_mask = int(self.block_masks[index])
            if any(block_mask & support == block_mask for support in self.support_masks):
                continue
            essential = 0
            for offset, name in enumerate(block):
                if observed_flip[index, offset]:
                    essential |= 1 << name
                elif rule == "parity":
                    if self.flip_sources[name]:
                        essential |= 1 << name
                else:
                    other, last = block[(offset + 1) % 3], block[(offset + 2) % 3]
                    if self.flip_sources[name] & (self.ones[other] ^ self.ones[last]):
                        essential |= 1 << name

            for support, support_mask in zip(self.supports, self.support_masks, strict=True):
                if essential & ~support_mask:
                    continue
                selected = block_table(index)
                yes = self.project(self.allowed & selected, support)
                no = self.project(self.allowed & ~selected, support)
                projected_comparisons += 1
                if not (yes & no):
                    break
            else:
                eligible.append(index)
        return np.array(eligible, dtype=np.intp), projected_comparisons

    def census(self, rule, start_knots, before_round_knots):
        blocks = list(map(tuple, self.blocks.tolist()))

        @lru_cache(maxsize=64)
        def block_table(index):
            return read_block(rule, *(self.ones[name] for name in blocks[index]))

        # Both readings reverse under global complementation. Since the
        # relation is nonempty and complement closed, every block is open.
        eligible, projected_comparisons = self.eligible(rule, block_table)
        a, b, c = self.blocks[eligible].T
        values = read_block(rule, *(self.witness_bits[names] for names in (a, b, c)))
        remaining, disjoint_count, strict_count = scan_triples(
            self.block_masks[eligible], self.strict[eligible], values,
        )
        without_equal_words = 0
        strict_without_equal_words = 0
        positive = []
        for encoded in remaining:
            ab, c = divmod(int(encoded), len(eligible))
            a, b = divmod(ab, len(eligible))
            indexes = [int(eligible[position]) for position in (a, b, c)]
            x, y, z = [block_table(index) for index in indexes]
            unanimous_one = x & y & z
            if self.allowed & unanimous_one:
                continue
            unanimous_zero = self.full ^ (x | y | z)
            if self.allowed & unanimous_zero:
                raise AssertionError("global complementation failed")

            strict = bool(self.strict[indexes].all())
            without_equal_words += 1
            strict_without_equal_words += strict
            words = []
            for code in range(1, 7):
                allowed = self.allowed
                for bit, table in zip((4, 2, 1), (x, y, z), strict=True):
                    allowed &= table if bit & code else ~table
                if allowed:
                    words.append(code)
            if words != NAE_WORDS:
                continue

            unanimous = unanimous_one | unanimous_zero
            needed_laws = [index for index, broken in enumerate(self.violate_only) if broken & unanimous]
            positive.append({
                "blocks": [list(blocks[index]) for index in indexes],
                "laws_needed": needed_laws,
                "strict": strict,
                "words": words,
                "a_birth_needed": any(index >= start_knots for index in needed_laws),
                "a_current_round_birth_needed": any(index >= before_round_knots for index in needed_laws),
            })

        # Keep the cache stage-local without waiting for cyclic collection.
        block_table.cache_clear()
        return {
            "eligible_blocks": len(eligible),
            "single_knot_blocks": len(blocks) - len(eligible),
            "strict_eligible_blocks": int(self.strict[eligible].sum()),
            "exact_locality_projections": projected_comparisons,
            "eligible_disjoint_triples": disjoint_count,
            "strict_eligible_disjoint_triples": strict_count,
            "without_witnessed_111": len(remaining),
            "without_equal_words": without_equal_words,
            "strict_without_equal_words": strict_without_equal_words,
            "bound_triples": positive,
        }


@lru_cache(maxsize=1)
def scanner():
    scan = CDLL(str(HERE / "census_scan.so")).census_scan
    scan.argtypes = [
        c_uint, POINTER(c_uint32), POINTER(c_uint8), c_uint, POINTER(c_uint64),
        POINTER(c_uint32), c_size_t, POINTER(c_uint64),
    ]
    scan.restype = c_size_t
    return scan


def scan_triples(distinctions, strict, values):
    count, witness_count = values.shape
    if not 0 < witness_count <= WITNESS_COUNT or not count <= comb(MAX_WIDTH, 3):
        raise ValueError("unsupported block or witness count")
    padding = (-witness_count) % 64
    words = np.packbits(np.pad(values, ((0, 0), (0, padding))), axis=1, bitorder="little")
    words = words.view("<u8").astype(np.uint64, copy=False)
    out = np.empty(2048, dtype=np.uint32)
    counts = (c_uint64 * 2)()

    def run(output):
        return scanner()(
            count, distinctions.ctypes.data_as(POINTER(c_uint32)), strict.ctypes.data_as(POINTER(c_uint8)),
            witness_count, words.ctypes.data_as(POINTER(c_uint64)),
            output.ctypes.data_as(POINTER(c_uint32)), len(output), counts,
        )

    found = run(out)
    if found > len(out):
        out = np.empty(found, dtype=np.uint32)
        if found != run(out):
            raise AssertionError("witness screen changed on replay")
    return out[:found], *counts


def archive_inputs():
    start_archive = ROOT / "research/FORBID-EDITS-20261126-001/starts.json"
    starts = json.loads(start_archive.read_text())
    by_stage = {}
    reads_by_stage = {}
    for rule, prefix in READINGS.items():
        for path in sorted((HERE.parent / "out").glob(f"{prefix}_*.jsonl")):
            for line in path.read_text().splitlines():
                record = json.loads(line)
                for row in record["rounds"]:
                    key = record["start"], row["round"]
                    by_reading = by_stage.setdefault(key, {})
                    if rule in by_reading:
                        raise ValueError(f"duplicate {rule} archived stage {key}")
                    by_reading[rule] = row
                    if row.get("read"):
                        reads_by_stage.setdefault(key, {})[rule] = row

    regenerated = {}
    for start in sorted({start for start, _ in by_stage}):
        supports = supports_of(starts[start])
        rows = [(supports, len(supports))]
        for _ in range(3):
            growth = advance(supports)
            if growth.status != "funded":
                break
            rows.append((growth.supports, len(supports)))
            supports = growth.supports
        expected_rounds = set(range(len(rows)))
        for rule in READINGS:
            rounds = {turn for (idx, turn), rows_by_rule in by_stage.items() if start == idx and rule in rows_by_rule}
            if rounds and rounds != expected_rounds:
                raise ValueError(f"different round rosters for {rule}, census index {start}: {rounds}, {expected_rounds}")

        for turn, (supports, previous_knots) in enumerate(rows):
            key = start, turn
            width = len({name for support in supports for name in support})
            for archived in by_stage[key].values():
                if (len(supports), width) != (archived["knots"], archived["distinctions"]):
                    raise ValueError(f"different growth sizes at {key}")
                if bool(archived.get("read")) != (1 <= turn and width <= MAX_WIDTH):
                    raise ValueError(f"different read flag at {key}")
            if key in reads_by_stage:
                regenerated[key] = {
                    "start": start, "round": turn, "supports": supports,
                    "start_knots": len(rows[0][0]), "before_round_knots": previous_knots,
                    "distinctions": width, "archived_readings": reads_by_stage[key],
                }
            if start == 0 and turn in (1, 2):
                first = json.loads((HERE.parent / "post/first_hit.json").read_text())
                if tuple(map(tuple, first[f"round {turn}"]["knots"])) != supports:
                    raise ValueError(f"different first-hit supports for round {turn}")
    if regenerated.keys() != reads_by_stage.keys():
        raise AssertionError("a read stage was omitted")
    growth_summary = {
        "distinct_archived_growth_stages_checked": len(by_stage),
        "archived_growth_rows_checked": sum(map(len, by_stage.values())),
        "archived_starts_checked": len({start for start, _ in by_stage}),
        "first_hit_support_transcripts_checked": [1, 2],
        "read_stages_in_union": len(regenerated),
    }
    return list(regenerated.values()), growth_summary


def archive_check(found, stored):
    positive = found["bound_triples"]
    with_birth = [triple for triple in positive if triple["a_birth_needed"]]
    examples = [{
        "blocks": triple["blocks"], "laws needed": triple["laws_needed"], "a birth needed": True,
    } for triple in with_birth[:2]]
    return {
        "bound_triples_match": len(positive) == stored["bound triples"],
        "with_a_birth_needed_match": len(with_birth) == stored["with a birth needed"],
        "examples_match": examples == stored["examples"],
        "examples_checked": len(stored["examples"]),
    }


def case(row, witness_seed):
    began = perf_counter()
    archived_readings = row["archived_readings"]
    stage = Stage(row["supports"], witness_seed)
    readings = {
        rule: stage.census(rule, row["start_knots"], row["before_round_knots"])
        for rule in READINGS
    }
    return {
        **row,
        "archived_readings": list(archived_readings),
        "allowed_states": stage.allowed_count,
        "raw_blocks": len(stage.blocks),
        "strict_raw_blocks": int(stage.strict.sum()),
        "raw_disjoint_block_triples": 280 * comb(stage.width, 9),
        "readings": readings,
        "archive_check": {rule: archive_check(readings[rule], stored) for rule, stored in archived_readings.items()},
        "seconds": round(perf_counter() - began, 4),
        "process_peak_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }


def scalar_control(supports, rule):
    """Direct state and block enumeration on the hand-built nine-distinction control."""
    names = sorted({name for support in supports for name in support})
    states = list(product((0, 1), repeat=len(names)))
    allowed = [state for state in states if all(0 < sum(state[x] for x in support) < len(support) for support in supports)]
    allowed_after_drops = [
        [state for state in states if all(
            0 < sum(state[x] for x in support) < len(support)
            for position, support in enumerate(supports) if position != dropped
        )]
        for dropped in range(len(supports))
    ]

    def output(state, block):
        ones = sum(state[x] for x in block)
        return int(ones >= 2) if rule == "majority" else ones % 2

    def local(block):
        for support in supports:
            relation = {(tuple(state[x] for x in support), output(state, block)) for state in allowed}
            if len(relation) == len({pattern for pattern, _ in relation}):
                return True
        return False

    def strict(block):
        return all(len(set(block) & set(support)) <= 1 for support in supports)

    blocks = [block for block in combinations(names, 3) if not local(block)]
    totals = Counter()
    positives = []
    for triple in combinations(blocks, 3):
        if len(set().union(*map(set, triple))) != 9:
            continue
        strict_triple = all(map(strict, triple))
        totals["eligible_disjoint_triples"] += 1
        totals["strict_eligible_disjoint_triples"] += strict_triple
        image = {tuple(output(state, block) for block in triple) for state in allowed}
        if len(image) != 6 or (0, 0, 0) in image or (1, 1, 1) in image:
            continue
        needed = [index for index, dropped in enumerate(allowed_after_drops) if any(
            len({output(state, block) for block in triple}) == 1 for state in dropped
        )]
        positives.append({"blocks": list(map(list, triple)), "laws_needed": needed, "strict": strict_triple})
    return {"allowed_states": len(allowed), "eligible_blocks": len(blocks),
            "strict_eligible_blocks": sum(map(strict, blocks)), **totals, "bound_triples": positives}


def check_stock(witness_seed):
    stage = Stage(STOCK, witness_seed)
    results = {}
    for rule in READINGS:
        scalar = scalar_control(STOCK, rule)
        fast = stage.census(rule, len(STOCK), len(STOCK))
        for name in ("eligible_blocks", "strict_eligible_blocks", "eligible_disjoint_triples", "strict_eligible_disjoint_triples"):
            if fast[name] != scalar.get(name, 0):
                raise AssertionError(f"stock control difference: {rule}, {name}")
        keys = "blocks", "laws_needed", "strict"
        positives = [{key: triple[key] for key in keys} for triple in fast["bound_triples"]]
        if stage.allowed_count != scalar["allowed_states"] or positives != scalar["bound_triples"]:
            raise AssertionError(f"stock control difference: {rule}, allowed states or bound triples")
        results[rule] = fast
    return {"supports": STOCK, "allowed_states": stage.allowed_count,
            "matches_scalar_enumeration": True, "readings": results}


def count_summary(rows, rule):
    results = [row["readings"][rule] for row in rows]
    positives = [triple for result in results for triple in result["bound_triples"]]
    return {
        "stages": len(rows),
        "starts": len({row["start"] for row in rows}),
        "raw_disjoint_block_triples": sum(row["raw_disjoint_block_triples"] for row in rows),
        "eligible_blocks": sum(r["eligible_blocks"] for r in results),
        "strict_eligible_blocks": sum(r["strict_eligible_blocks"] for r in results),
        "eligible_disjoint_triples": sum(r["eligible_disjoint_triples"] for r in results),
        "strict_eligible_disjoint_triples": sum(r["strict_eligible_disjoint_triples"] for r in results),
        "stages_with_eligible_triples": sum(r["eligible_disjoint_triples"] > 0 for r in results),
        "stages_with_strict_eligible_triples": sum(r["strict_eligible_disjoint_triples"] > 0 for r in results),
        "without_witnessed_111": sum(r["without_witnessed_111"] for r in results),
        "without_equal_words": sum(r["without_equal_words"] for r in results),
        "strict_without_equal_words": sum(r["strict_without_equal_words"] for r in results),
        "bound_triples": len(positives),
        "strict_bound_triples": sum(x["strict"] for x in positives),
        "bound_triples_with_a_birth_needed": sum(x["a_birth_needed"] for x in positives),
        "bound_triples_with_a_current_round_birth_needed": sum(x["a_current_round_birth_needed"] for x in positives),
        "start_laws_only_triples": sum(not x["a_birth_needed"] for x in positives),
        "stages_with_a_bound_triple": sum(bool(r["bound_triples"]) for r in results),
        "stages_with_a_strict_bound_triple": sum(any(x["strict"] for x in r["bound_triples"]) for r in results),
        "stages_with_a_bound_triple_by_round": dict(sorted(Counter(
            row["round"] for row in rows if row["readings"][rule]["bound_triples"]
        ).items())),
        "starts_with_a_bound_triple": len({row["start"] for row in rows if row["readings"][rule]["bound_triples"]}),
    }


def memory_cap():
    limit = 1550 * 1024 * 1024
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, choices=(1, 2, 3), default=1)
    parser.add_argument("--pilot", action="store_true", help="time the first stages at widths 9, 15 and 22")
    parser.add_argument("--witness-seed", type=int, default=WITNESS_SEED)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output = args.output.resolve()
    if args.output.parent != HERE:
        parser.error("write the result beside this script")

    began = perf_counter()
    rows, growth_summary = archive_inputs()
    if args.pilot:
        rows = [next(row for row in rows if row["distinctions"] == width) for width in (9, 15, 22)]
    with ProcessPoolExecutor(max_workers=args.workers, initializer=memory_cap) as pool:
        results = list(pool.map(case, rows, [args.witness_seed] * len(rows)))
    stock = check_stock(args.witness_seed)

    summaries = {
        rule: {
            "union": count_summary(results, rule),
            "archived": count_summary([row for row in results if rule in row["archived_readings"]], rule),
            "common": count_summary([row for row in results if len(row["archived_readings"]) == 2], rule),
        } for rule in READINGS
    }
    archive_mismatches = [
        {"start": row["start"], "round": row["round"], "rule": rule, "comparison": key}
        for row in results for rule, check in row["archive_check"].items()
        for key, same in check.items() if key.endswith("_match") and not same
    ]
    output = {
        "run": {"pilot": args.pilot, "workers": args.workers,
                "witness_pool_size": WITNESS_COUNT, "witness_seed": args.witness_seed,
                "seconds": round(perf_counter() - began, 3),
                "max_worker_peak_kib": max(row["process_peak_kib"] for row in results)},
        "growth": growth_summary,
        "archive_mismatches": archive_mismatches,
        "stock_control": stock,
        "summary": summaries,
        "stages": results,
    }
    args.output.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({"run": output["run"], "growth": growth_summary,
                      "archive_mismatches": archive_mismatches, "stages_run": len(results)}))
    for row in results if args.pilot else []:
        print(row["start"], row["round"], row["distinctions"], row["seconds"], row["process_peak_kib"])


if __name__ == "__main__":
    main()
