"""Check the two reported partial crossing readings on the saved rate stages."""

import argparse
from collections import Counter
from ctypes import CDLL, POINTER, c_int, c_uint64, c_void_p
import hashlib
from itertools import combinations, permutations, product
import json
from pathlib import Path
import resource
from time import perf_counter

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE.parent / "out"
LIBRARY = ROOT / "research/ONE-BLOCK-20261201-001/wide_search.so"
UNEQUAL = {"001", "010", "011", "100", "101", "110"}


def indices(bits):
    while bits:
        next_bit = bits & -bits
        yield next_bit.bit_length() - 1
        bits ^= next_bit


def earlier_candidates(n, laws):
    """Reuse only the earlier binary for the candidate roster inventory."""
    lib = CDLL(str(LIBRARY))
    integers = POINTER(c_uint64)
    lib.read_rosters.argtypes = (c_int, integers, c_int, integers)
    lib.read_rosters.restype = c_void_p
    lib.take_rosters.argtypes = (c_void_p, integers)
    lib.take_rosters.restype = None
    masks = (c_uint64 * (2 * len(laws)))(*(v for k in laws for v in (sum(1 << x for x in k), 0)))
    summary = (c_uint64 * 4)()
    handle = lib.read_rosters(n, masks, len(laws), summary)
    data = (c_uint64 * (6 * summary[1]))()
    lib.take_rosters(handle, data)
    assert not any(data[1::2])
    return sorted({tuple(sorted(data[i:i + 6:2])) for i in range(0, len(data), 6)})


def complete_raw_states(n, laws):
    """One Boolean bit per possible raw word, with its highest bit set to zero."""
    size = 1 << (n - 1)
    n_bytes = size // 8
    values = []
    for shift in range(n - 1):
        if shift < 3:
            period = bytes(([0xAA, 0xCC, 0xF0][shift],))
        else:
            half_bytes = 1 << (shift - 3)
            period = bytes(half_bytes) + b"\xff" * half_bytes
        values.append(int.from_bytes(period * (n_bytes // len(period)), "little"))
    values.append(0)
    allowed = (1 << size) - 1
    for a, b, c in laws:
        x, y, z = values[a], values[b], values[c]
        allowed &= (x | y | z) & ~(x & y & z)
    dense = np.unpackbits(np.frombuffer(allowed.to_bytes(n_bytes, "little"), dtype=np.uint8), bitorder="little")
    half = np.flatnonzero(dense).astype(np.uint32)
    return np.concatenate((half, ((1 << n) - 1) ^ half))


class RawReadings:
    def __init__(self, n, laws):
        self.laws = laws
        self.states = complete_raw_states(n, laws)
        self.mask = (1 << len(self.states)) - 1
        self.values = [
            int.from_bytes(np.packbits((self.states >> x) & 1, bitorder="little").tobytes(), "little")
            for x in range(n)
        ]
        self.law_patterns = [
            [self.values[v] & ~(self.values[a] | self.values[b]) for v, a, b in permutations(triple) if a < b]
            for triple in laws
        ]
        self.co_knotted_pairs = {pair for law in laws for pair in combinations(law, 2)}
        self.majorities = {}
        self.locality = {}

    def majority(self, block):
        if block not in self.majorities:
            a, b, c = [self.values[i] for i in indices(block)]
            self.majorities[block] = (a & b) | ((a | b) & c)
        return self.majorities[block]

    def permits(self, masks, word):
        matches = self.mask
        for mask, bit in zip(masks, word, strict=True):
            matches &= mask if bit == "1" else ~mask
        return matches

    def determining_laws(self, block):
        if block not in self.locality:
            majority = self.majority(block)
            self.locality[block] = [
                i for i, words in enumerate(self.law_patterns)
                if not any((word & majority) and (word & ~majority) for word in words)
            ]
        return self.locality[block]

    def roster_reason(self, roster):
        a, b, c = roster
        if any(block.bit_count() != 3 for block in roster) or (a | b | c).bit_count() != 9:
            return "blocks fail size or disjointness"
        if any(pair in self.co_knotted_pairs for b in roster for pair in combinations(indices(b), 2)):
            return "raw law shares two distinctions of a block"
        masks = [self.majority(b) for b in roster]
        if self.permits(masks, "000"):
            return "equal word allowed"
        if not all(self.permits(masks, word) for word in ("001", "010", "100")):
            return "unequal word absent"
        if any(self.determining_laws(b) for b in roster):
            return "single raw law fixes a block reading"
        return "strict"


def index_rosters(rosters, n):
    blocks = sorted({b for r in rosters for b in r})
    ids = {b: i for i, b in enumerate(blocks)}
    laws = [tuple(ids[b] for b in r) for r in rosters]
    by_block = [0] * len(blocks)
    by_distinction = [0] * n
    for i, roster in enumerate(laws):
        present = 1 << i
        for block in roster:
            by_block[block] |= present
            for x in indices(blocks[block]):
                by_distinction[x] |= present
    incompatible = []
    for block in blocks:
        different_block = 0
        for x in indices(block):
            different_block |= by_distinction[x]
        incompatible.append(different_block & ~by_block[ids[block]])
    universe = (1 << len(laws)) - 1
    compatible = [
        universe & ~((1 << i) | incompatible[a] | incompatible[b] | incompatible[c])
        for i, (a, b, c) in enumerate(laws)
    ]
    signs = [
        compatible[i] & (by_block[a] ^ by_block[b] ^ by_block[c])
        for i, (a, b, c) in enumerate(laws)
    ]
    return blocks, laws, compatible, signs


ZERO_TOP = [
    tuple(int(i == a) for i in range(3)) + tuple(int(i == b) for i in range(3)) + tuple(int(i == c) for i in range(3))
    for a, b, c in product(range(4), repeat=3)
]
ZERO_WORDS = {
    (a, b, c): sum(1 << i for i, w in enumerate(ZERO_TOP) if 0 < w[a] + w[b] + w[c] < 3)
    for a, b, c in product(range(3), range(3, 6), range(6, 9))
}


def placements(positions, roster, occupied):
    waiting = [b for b in roster if b not in positions]
    used_groups = {positions[b] // 3 for b in roster if b in positions}
    if len(used_groups) + len(waiting) != 3:
        return
    for groups in permutations(set(range(3)) - used_groups):
        fitted = positions.copy()
        slots = list(occupied)
        for block, group in zip(waiting, groups, strict=True):
            if slots[group] == 3:
                break
            fitted[block] = 3 * group + slots[group]
            slots[group] += 1
        else:
            yield fitted, tuple(slots), tuple(sorted(fitted[b] for b in roster))


def crossing_screen(rosters, n, seed_limit):
    blocks, laws, compatible, signs = index_rosters(rosters, n)
    seed_pairs = [(i, j) for i, bits in enumerate(signs) for j in indices(bits & (-(1 << (i + 1))))]
    total_seeds = len(seed_pairs)
    if seed_limit and total_seeds > seed_limit:
        seed_pairs = [seed_pairs[i * total_seeds // seed_limit] for i in range(seed_limit)]
    found = {}
    nodes = 0
    max_triples = 0

    def grow(family, positions, occupied, available, possible):
        nonlocal nodes, max_triples
        nodes += 1
        max_triples = max(max_triples, len(family))
        if not possible:
            key = tuple(sorted(family))
            if key not in found:
                found[key] = positions
        for j in indices(available):
            available ^= 1 << j
            if any((signs[j] & (1 << i)) and tuple(sorted((i, j))) < seed for i in family):
                continue
            for fitted, slots, law in placements(positions, laws[j], occupied):
                grow((*family, j), fitted, slots, available & compatible[j], possible & ZERO_WORDS[law])

    for seed in seed_pairs:
        a, b = seed
        positions = dict(zip(laws[a], (0, 3, 6), strict=True))
        possible = ZERO_WORDS[(0, 3, 6)]
        for fitted, slots, law in placements(positions, laws[b], (1, 1, 1)):
            grow(seed, fitted, slots, compatible[a] & compatible[b], possible & ZERO_WORDS[law])

    def witness():
        if not found:
            return None
        first = min(found, key=lambda key: (len(key), key))
        positions = found[first]
        return {
            "placed_blocks": {slot: blocks[b] for b, slot in positions.items()},
            "crossing_slots": [tuple(sorted(positions[b] for b in laws[j])) for j in first],
        }

    return {
        "sign_pairs": total_seeds,
        "sign_pairs_checked": len(seed_pairs),
        "placement_nodes": nodes,
        "most_crossing_triples_in_a_compatible_grouping": max_triples,
        "binding_sets": len(found),
        "binding_sets_by_triple_count": dict(sorted(Counter(map(len, found)).items())),
        "one_witness": witness(),
    }


def verify_witness(placed, crossing, raw):
    def top(word):
        return "".join(str(int(sum(map(int, word[i:i + 3])) >= 2)) for i in range(0, 9, 3))

    def follows_laws(word):
        return all(len({word[i] for i in law}) > 1 for law in crossing)

    abstract = Counter()
    actual = Counter()
    raw_example_by_top = {}
    placed_slots = sorted(placed)
    masks = [raw.majority(placed[i]) for i in placed_slots]
    represented_words = 0
    missing = [i for i in range(9) if i not in placed]
    for bits in product("01", repeat=9):
        word = "".join(bits)
        upper = top(word)
        if follows_laws(word):
            abstract[upper] += 1
        states = raw.permits(masks, "".join(word[i] for i in placed_slots))
        if states:
            assert follows_laws(word)
            represented_words += int(all(word[slot] == "0" for slot in missing))
            actual[upper] += 1
            if upper not in raw_example_by_top:
                j = (states & -states).bit_length() - 1
                raw_example_by_top[upper] = {"middle_word_with_free_slots": word, "raw_state": int(raw.states[j])}
    return {
        "groups": [[list(indices(placed[j])) if j in placed else None for j in range(start, start + 3)] for start in range(0, 9, 3)],
        "crossing_slots": crossing,
        "used_distinctions": sorted({i for block in placed.values() for i in indices(block)}),
        "unfilled_slots": missing,
        "strict_triples_checked_directly": [raw.roster_reason(tuple(placed[i] for i in law)) == "strict" for law in crossing],
        "abstract_middle_words_by_top": dict(sorted(abstract.items())),
        "abstract_middle_word_count": sum(abstract.values()),
        "actual_represented_middle_word_count": represented_words,
        "actual_middle_words_by_top_with_unfilled_slots_free": dict(sorted(actual.items())),
        "actual_middle_word_count_with_unfilled_slots_free": sum(actual.values()),
        "abstract_and_actual_top_are_exactly_not_all_equal": set(abstract) == set(actual) == UNEQUAL,
        "raw_examples_by_top": raw_example_by_top,
    }


def load_stage(bias, run):
    path = OUT / f"rates_b{bias}_{run // 100 * 100}.json"
    return next(row for row in json.loads(path.read_text()) if row["run"] == run)


def prepare(stage):
    laws = [tuple(k) for k in stage]
    n = len({x for law in laws for x in law})
    assert sorted({x for law in laws for x in law}) == list(range(n))
    assert 9 <= n <= 25
    candidates = earlier_candidates(n, laws)
    raw = RawReadings(n, laws)
    reasons = Counter()
    strict = []
    for roster in candidates:
        reason = raw.roster_reason(roster)
        reasons[reason] += 1
        if reason == "strict":
            strict.append(roster)
    return n, raw, reasons, strict


def positive(run, seed_limit):
    row = load_stage("0.9", run)
    start = perf_counter()
    n, raw, reasons, strict = prepare(row["final stage"])
    reading_seconds = perf_counter() - start
    start = perf_counter()
    screen = crossing_screen(strict, n, seed_limit)
    if screen["one_witness"] is not None:
        placed = screen["one_witness"]["placed_blocks"]
        crossing = screen["one_witness"]["crossing_slots"]
        screen["one_witness"] = verify_witness(placed, crossing, raw)
    return {
        "knots": row["knots"],
        "distinctions": n,
        "raw_allowed_states": len(raw.states),
        "earlier_library_candidates_by_independent_reason": dict(reasons),
        "strict_rosters": len(strict),
        "recorded": row["rows"][-1],
        "screen": screen,
        "reading_seconds": reading_seconds,
        "screen_seconds": perf_counter() - start,
    }


def nonmonotonic_control():
    row = load_stage("0.6", 245)
    _, _, before, strict_before = prepare(row["final stage"][:28])
    _, later, after, _ = prepare(row["final stage"][:35])
    removed = []
    for roster in strict_before:
        blocks = [list(indices(b)) for b in roster]
        new_conflicts = [
            {"birth_stage_size": size, "law": law, "block": block}
            for size, law in enumerate(later.laws[28:], 29)
            for block in blocks
            if len(set(law).intersection(block)) >= 2
        ]
        removed.append({"blocks": blocks, "why_lost_by_35": later.roster_reason(roster), "new_conflicts": new_conflicts})
    return {
        "checkpoints": {28: dict(before), 35: dict(after)},
        "earlier_strict_rosters": removed,
    }


def main(seed_limit):
    start = perf_counter()
    data = {
        "reused_candidate_binary": str(LIBRARY.relative_to(ROOT)),
        "candidate_binary_sha256": hashlib.sha256(LIBRARY.read_bytes()).hexdigest(),
        "raw_state_encoding": "Bit i is the value of raw distinction i.",
        "nonmonotonic_control_bias_0.6_run_245": nonmonotonic_control(),
        "positive_checkpoints_bias_0.9": {},
    }
    for run in (68, 249):
        detail = positive(run, seed_limit)
        data["positive_checkpoints_bias_0.9"][run] = detail
        print(json.dumps({"run": run, "reading_seconds": detail["reading_seconds"],
                          "screen_seconds": detail["screen_seconds"], "strict_rosters": detail["strict_rosters"],
                          **{k: v for k, v in detail["screen"].items() if k != "one_witness"}}), flush=True)
    data["seconds"] = perf_counter() - start
    data["peak_rss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    name = "witness_rates_pilot.json" if seed_limit else "witness_rates.json"
    (HERE / name).write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot-seeds", type=int, default=0)
    main(parser.parse_args().pilot_seeds)
