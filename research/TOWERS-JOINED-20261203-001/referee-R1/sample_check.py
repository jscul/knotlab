"""Recount the saved 40-birth samples and independently replay their seeds."""

import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
import json
from math import isfinite
from pathlib import Path
import random
from resource import getrusage, RUSAGE_SELF
from time import monotonic

import numpy as np
from pysat.solvers import MinisatGH


SOURCE = Path(__file__).resolve().parents[1] / "out"
WEIGHTINGS = tuple(product(("one", "pair"), (0.3, 0.6)))
SEED_START = 20261204000
ROWS_PER_WEIGHTING = 1000
BIRTHS = 40
MAX_ATTEMPTS = 60 * BIRTHS
ORIGINAL_DISTINCTIONS = 27
HELD = "held readings (distinction, reading 0-8 layer 1 / 9-11 tops, sign)"
RECIPE_COUNT = "most recipe knots held for one output"


def tower():
    laws = set()
    for row in range(9):
        first, last = divmod(row, 3)
        for high_shift, low_shift in product(range(2), repeat=2):
            high = (first + high_shift) % 3
            low = (last + low_shift) % 3
            laws.add((row, row + 9, 18 + 3 * high + low))
    return laws


def holding_pairs():
    """The nine original pairs and the two lists of five pairs on the output."""
    pairs = [(row, row + 9) for row in range(9)]
    for start, rows in enumerate(((0, 1, 4, 5, 6), (0, 2, 3, 7, 8))):
        for step, (left, right) in enumerate(zip(rows, rows[1:] + rows[:1])):
            offset = 9 * ((step + start) % 2)
            pairs.append(tuple(sorted((left + offset, right + offset))))
    assert len(set(pairs)) == 19
    return pairs


def clauses(laws):
    for knot in sorted(laws):
        for sign in (-1, 1):
            yield [sign * (distinction + 1) for distinction in knot]


@lru_cache(maxsize=None)
def triples(size):
    return np.array(list(combinations(range(size), 3)), dtype=np.int16).T


def projection_gate(laws, size):
    """Check every demanded ternary word, using satisfying states as witnesses."""
    first, second, third = triples(size)
    with MinisatGH(bootstrap_with=clauses(laws)) as solver:
        if not solver.solve():
            return False
        # A witness covers both itself and its complement. The phases only
        # supply candidate witnesses. Exact queries decide every uncovered word.
        witness_rng = random.Random(71)
        words = np.empty((size, 128), dtype=np.bool_)
        for index in range(words.shape[1]):
            phase = witness_rng.getrandbits(size)
            solver.set_phases([v + 1 if phase & (1 << v) else -v - 1 for v in range(size)])
            assert solver.solve()
            words[:, index] = [value > 0 for value in solver.get_model()]
        columns = np.packbits(words, axis=1).view(np.uint64)
        second_difference = columns[first] ^ columns[second]
        third_difference = columns[first] ^ columns[third]
        for b, c in ((False, True), (True, False), (True, True), (False, False)):
            second_match = second_difference if b else ~second_difference
            third_match = third_difference if c else ~third_difference
            unseen = np.flatnonzero(~np.any(second_match & third_match, axis=1))
            for index in unseen:
                i, j, k = int(first[index]), int(second[index]), int(third[index])
                if not b and not c and (i, j, k) in laws:
                    continue
                assumptions = [-i - 1, (j + 1) if b else -j - 1, (k + 1) if c else -k - 1]
                if not solver.solve(assumptions=assumptions):
                    return False
    return True


def fresh_gate(birth, fresh, opposite_pairs):
    if fresh == 2:
        # With two fresh distinctions any projected word extends by choosing an
        # unprojected fresh value, or by choosing the free old value if both
        # fresh values were fixed equal. The proposed knot itself has six words.
        return True
    a, b, _ = birth
    # With one fresh distinction, old projections are all preserved. A word
    # on the fresh distinction and an old pair can fail exactly if the pair
    # forces both old members of the birth to the fresh value. A pair sharing
    # one of those members allows a mixed word with the other one. A disjoint
    # pair forces a member precisely when that explicit old knot has equal pair
    # values and forces the opposite value. Both old members must be forced.
    return not (opposite_pairs[a] & opposite_pairs[b])


def add_pairs(knot, opposite_pairs, held_pairs):
    a, b, c = knot
    for member, pair in ((a, (b, c)), (b, (a, c)), (c, (a, b))):
        opposite_pairs.setdefault(member, set()).add(pair)
        held_pairs.add(pair)


def replay(weighting, bias, seed):
    rng = random.Random(seed)
    laws = tower()
    held_pairs = set()
    opposite_pairs = {}
    for knot in laws:
        add_pairs(knot, opposite_pairs, held_pairs)
    size = ORIGINAL_DISTINCTIONS
    births = []
    rejected = repeats = attempts = 0
    while len(births) < BIRTHS and attempts < MAX_ATTEMPTS:
        attempts += 1
        presences = [rng.randrange(size)] if weighting == "one" else list(rng.choice(sorted(held_pairs)))
        fresh = 0
        while len(presences) < 3:
            if rng.random() < bias:
                presences.append(rng.randrange(size))
            else:
                presences.append(size + fresh)
                fresh += 1
        birth = tuple(sorted(presences))
        if len(set(birth)) != 3 or birth in laws:
            repeats += 1
            continue
        accepted = fresh_gate(birth, fresh, opposite_pairs) if fresh else projection_gate(laws | {birth}, size)
        if not accepted:
            rejected += 1
            continue
        laws.add(birth)
        add_pairs(birth, opposite_pairs, held_pairs)
        births.append(birth)
        size += fresh
    actual = {"weighting": weighting, "b": bias, "seed": seed, "kept": len(births), "refused": rejected}
    actual[HELD] = held_readings(clauses(laws), size)
    recipe_pairs = holding_pairs()
    actual[RECIPE_COUNT] = max((sum((a, b, output) in laws for a, b in recipe_pairs)
                                for output in range(ORIGINAL_DISTINCTIONS, size)), default=0)
    return actual, tuple(births), size, attempts, repeats


def majority_clauses(children, result):
    for word in product((False, True), repeat=3):
        block_word = [-v if bit else v for v, bit in zip(children, word)]
        yield block_word + [result if sum(word) >= 2 else -result]


def held_readings(law_clauses, size):
    layer_one = list(range(size + 1, size + 10))
    tops = list(range(size + 10, size + 13))
    constraints = list(law_clauses)
    for index, variable in enumerate(layer_one):
        constraints.extend(majority_clauses(range(3 * index + 1, 3 * index + 4), variable))
    for index, variable in enumerate(tops):
        constraints.extend(majority_clauses(layer_one[3 * index:3 * index + 3], variable))
    held = []
    with MinisatGH(bootstrap_with=constraints) as solver:
        assert solver.solve()
        for distinction in range(ORIGINAL_DISTINCTIONS, size):
            source = distinction + 1
            for reading, result in enumerate(layer_one + tops):
                same = solver.solve(assumptions=[source, result])
                different = solver.solve(assumptions=[source, -result])
                assert same or different
                # All laws and majority outputs commute with complementation.
                if same != different:
                    held.append([distinction, reading, "equal" if same else "opposite"])
    return held


def brute_gate(laws, size):
    states = [word for word in product(range(2), repeat=size)
              if all(len({word[v] for v in knot}) == 2 for knot in laws)]
    return all(len({tuple(word[v] for v in t) for word in states}) == (6 if t in laws else 8)
               for t in combinations(range(size), 3))


def controls():
    base = tower()
    assert projection_gate(base, ORIGINAL_DISTINCTIONS)
    recipe = [(a, b, 27) for a, b in holding_pairs()]
    prefix = set(base)
    padding = [(0, 9, distinction) for distinction in range(28, 28 + BIRTHS - len(recipe))]
    for knot in recipe + padding:
        pairs = {pair for existing in prefix for pair in combinations(existing, 2)}
        assert knot not in prefix and any(pair in pairs for pair in combinations(knot, 2))
        prefix.add(knot)
        assert projection_gate(prefix, max(knot) + 1)
    padded = held_readings(clauses(prefix), padding[-1][-1] + 1)
    prefix = base | set(recipe)
    positive = held_readings(clauses(prefix), 28)
    reversed_output = [[-v if abs(v) == 28 else v for v in clause] for clause in clauses(prefix)]
    negative = held_readings(reversed_output, 28)
    deletion = held_readings(clauses(prefix - {recipe[-1]}), 28)
    assert [27, 11, "equal"] in positive
    assert padded == positive
    assert [27, 11, "opposite"] in negative
    assert not any(v == 27 and r == 11 for v, r, _ in deletion)

    # Test the fresh-distinction rules against the complete small truth tables.
    # Also test all-old candidates one at a time in each smaller stage.
    counts = Counter()
    for size in range(3, 6):
        triples_ = list(combinations(range(size), 3))
        for choices in product((False, True), repeat=len(triples_)):
            laws = {knot for knot, included in zip(triples_, choices) if included}
            if {v for knot in laws for v in knot} != set(range(size)) or not brute_gate(laws, size):
                continue
            opposite_pairs = {}
            pairs = set()
            for knot in laws:
                add_pairs(knot, opposite_pairs, pairs)
            for pair in combinations(range(size), 2):
                birth = (*pair, size)
                expected = brute_gate(laws | {birth}, size + 1)
                assert fresh_gate(birth, 1, opposite_pairs) == expected
                counts["one fresh accepted" if expected else "one fresh refused"] += 1
            birth = (0, size, size + 1)
            assert fresh_gate(birth, 2, opposite_pairs) == brute_gate(laws | {birth}, size + 2)
            counts["two fresh checked"] += 1
            for knot in set(triples_) - laws:
                expected = brute_gate(laws | {knot}, size)
                assert projection_gate(laws | {knot}, size) == expected
                counts["all old accepted" if expected else "all old refused"] += 1
    return {"gate truth table checks": dict(counts), "19 recipe prefixes passed": True,
            "40 birth positive control legal under either weighting": padded,
            "positive reading on the recipe": positive, "reading with output sign reversed": negative,
            "reading after deletion of the last recipe knot": deletion}


def bounds(values):
    return [min(values), max(values)] if values else []


def recount():
    rows = {}
    counts = {}
    totals = Counter()
    for weighting, bias in WEIGHTINGS:
        name = f"{weighting}({bias})"
        path = SOURCE / f"budget_{weighting}_{bias}.jsonl"
        body = path.read_bytes()
        cell = [json.loads(line) for line in body.splitlines()]
        assert len(cell) == ROWS_PER_WEIGHTING
        assert [row["seed"] for row in cell] == list(range(SEED_START, SEED_START + ROWS_PER_WEIGHTING))
        for row in cell:
            assert set(row) == {"weighting", "b", "seed", "kept", "refused", HELD, RECIPE_COUNT, "seconds"}
            assert (row["weighting"], row["b"]) == (weighting, bias)
            assert 0 <= row["kept"] <= BIRTHS and 0 <= row["refused"] <= MAX_ATTEMPTS - row["kept"]
            assert isfinite(row["seconds"]) and row["seconds"] >= 0
            assert 0 <= row[RECIPE_COUNT] <= 19
            for distinction, reading, sign in row[HELD]:
                assert distinction >= ORIGINAL_DISTINCTIONS and 0 <= reading < 12 and sign in {"equal", "opposite"}
        distribution = Counter(row[RECIPE_COUNT] for row in cell)
        totals.update(distribution)
        max_overlap = max(distribution)
        counts[name] = {"source sha256": sha256(body).hexdigest(), "rows": len(cell),
                        "seeds": bounds([row["seed"] for row in cell]),
                        "kept counts": dict(sorted(Counter(row["kept"] for row in cell).items())),
                        "refused range": bounds([row["refused"] for row in cell]),
                        "refused sum": sum(row["refused"] for row in cell),
                        "timing range in seconds": bounds([row["seconds"] for row in cell]),
                        "stages with a held reading": sum(bool(row[HELD]) for row in cell),
                        "held readings by sign": dict(Counter(sign for row in cell for _, _, sign in row[HELD])),
                        "recipe overlap counts": dict(sorted(distribution.items())),
                        "seeds at overlap three or more": [row["seed"] for row in cell if row[RECIPE_COUNT] >= 3],
                        "largest recipe overlap": max_overlap}
        rows[name] = cell
    return rows, {"rows": sum(map(len, rows.values())), "per weighting": counts,
                  "stages with a held reading": sum(c["stages with a held reading"] for c in counts.values()),
                  "recipe overlap counts": dict(sorted(totals.items()))}


def replay_prefix(rows, limit):
    output = {}
    traces = {}
    for weighting, bias in WEIGHTINGS:
        name = f"{weighting}({bias})"
        started = monotonic()
        n = 0
        differences = []
        histories = []
        sizes, attempts, repeats = [], [], []
        for row in rows[name][:limit]:
            actual, births, size, tries, repeated = replay(weighting, bias, row["seed"])
            n += 1
            histories.append(births)
            sizes.append(size)
            attempts.append(tries)
            repeats.append(repeated)
            diff = {key: {"saved": row[key], "replayed": val} for key, val in actual.items() if val != row[key]}
            if diff:
                differences.append({"seed": row["seed"], "differing fields": diff})
            if n % 100 == 0:
                print(f"{name} {n}/{limit} checked in {monotonic() - started:.1f} seconds", flush=True)
        elapsed = monotonic() - started
        print(f"{name} {n} checked in {elapsed:.3f} seconds, {len(differences)} mismatches", flush=True)
        traces[name] = histories
        output[name] = {"rows checked": n, "rows not run": len(rows[name]) - n,
                        "first and last replayed seeds": bounds([row["seed"] for row in rows[name][:n]]),
                        "distinct histories": len(set(histories)),
                        "distinction count range": bounds(sizes), "attempt count range": bounds(attempts),
                        "repeat count range": bounds(repeats), "seconds": round(elapsed, 3),
                        "rows with a mismatch": differences}
    pairing = {}
    for first, second in combinations(traces, 2):
        paired = list(zip(traces[first], traces[second]))
        pairing[f"{first} with {second}"] = {"row pairs": len(paired),
                                             "same first kept birth": sum(a[:1] == b[:1] for a, b in paired),
                                             "same full history": sum(a == b for a, b in paired)}
    return {"per weighting": output, "cross-weighting comparisons at identical seeds": pairing,
            "fields excluded from replay comparison": ["seconds"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prefix", type=int, default=0, choices=range(0, ROWS_PER_WEIGHTING + 1), metavar="0..1000")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    started = monotonic()
    rows, raw = recount()
    print(f"Raw recount read {raw['rows']} rows in {monotonic() - started:.3f} seconds", flush=True)
    checked = controls()
    print(f"Controls passed in {monotonic() - started:.3f} seconds including raw recount", flush=True)
    replayed = replay_prefix(rows, args.prefix)
    report = {"raw recount": raw, "controls": checked, "replay": replayed,
              "runtime": {"elapsed seconds": round(monotonic() - started, 3),
                          "peak resident KiB": getrusage(RUSAGE_SELF).ru_maxrss},
              "interpretation": {
                  "seed reuse": "All four weightings reuse the same 1,000 integer seeds. Treat weighting cells separately.",
                  "zero count": "Conditional on independent draws within one weighting, zero in 1,000 gives a one-sided 95 percent upper rate of 1 minus 0.05 raised to 1/1000, about 0.00299.",
                  "control scope": "The 40-birth budget allows the 19-birth recipe. Replay of that recipe is a positive reading check. No sampled hit gives no usable estimate at the recipe scale, and scanning 12 readings addresses only the declared target family."}}
    rendered = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered)
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
