"""Rebuild the first-cover weightings with nine-distinction truth tables.

The only inputs from the study are the saved results, opened after replay for
comparison. The exact gate below checks the same projections as the registered
gate. All nine labels can be used, since a label with no law holding it is free.
"""

import argparse
import itertools
import json
import math
import random
import resource
import time
from collections import Counter, defaultdict
from functools import cache, lru_cache
from pathlib import Path


HERE = Path(__file__).resolve().parent
STUDY_OUTPUT = HERE.parent / "out"
PREDECESSOR_OUTPUT = HERE.parents[1] / "ONE-HELD-20261202-001" / "out"
DISTINCTIONS = tuple(range(9))
STATES = tuple(range(512))
ALL_STATES = (1 << len(STATES)) - 1
BLOCKS = ((0, 1, 2), (3, 4, 5), (6, 7, 8))
COVER_LAWS = tuple(itertools.product(*BLOCKS))
FOUNDER = COVER_LAWS[0]
COVER_INDEX = {law: i for i, law in enumerate(COVER_LAWS)}
GROWN = {
    "F5": ((0, 3, 6), (0, 4, 7), (0, 5, 8), (1, 3, 7), (2, 4, 6)),
    "P6": ((0, 3, 6), (0, 3, 7), (1, 4, 6), (1, 4, 8), (2, 5, 7), (2, 5, 8)),
    "S6": ((0, 3, 6), (0, 3, 7), (1, 4, 6), (1, 4, 7), (2, 5, 6), (2, 5, 8)),
    "C7": ((0, 3, 6), (0, 3, 7), (0, 4, 6), (1, 4, 7), (2, 4, 8), (2, 5, 7), (2, 5, 8)),
}
GROWN_NAMES = {pattern: name for name, pattern in GROWN.items()}


def read_json(path):
    with path.open() as file:
        return json.load(file)


def pattern_tuple(pattern):
    return tuple(map(tuple, pattern))


def projections(distinctions):
    """One mask for each complementary pair of words, using its first-bit-zero member."""
    suffixes = itertools.product((0, 1), repeat=len(distinctions) - 1)
    return tuple(
        sum(
            1 << state
            for state in STATES
            if tuple(state >> x & 1 for x in distinctions) == (0, *suffix)
        )
        for suffix in suffixes
    )


PAIRS = [projections(pair) for pair in itertools.combinations(DISTINCTIONS, 2)]
TRIPLES = {law: projections(law) for law in itertools.combinations(DISTINCTIONS, 3)}


def complement_states(mask):
    return sum(1 << (511 - state) for state in STATES if mask >> state & 1)


NAE = {law: ALL_STATES ^ (words[0] | complement_states(words[0])) for law, words in TRIPLES.items()}


def allowed(laws):
    states = ALL_STATES
    for law in laws:
        states &= NAE[law]
    return states


@lru_cache(maxsize=65536)
def faithful(laws):
    states = allowed(laws)
    if not states or any(not (states & mask) for pair in PAIRS for mask in pair):
        return False
    held = set(laws)
    return all(
        states & mask
        for law, words in TRIPLES.items()
        if law not in held
        for mask in words
    )


@cache
def equal_top_words(blocks):
    """Only all-zero top words are needed by global complement symmetry."""
    return sum(
        1 << state
        for state in STATES
        if all(sum(state >> x & 1 for x in block) <= 1 for block in blocks)
    )


def binds(laws):
    return not (allowed(laws) & equal_top_words(BLOCKS))


def strict(laws, blocks, states=None):
    if states is None:
        states = allowed(laws)
    equal_states = equal_top_words(blocks)
    return not (states & equal_states) and all(
        allowed(other for other in laws if other != law) & equal_states for law in laws
    )


def law_bit(index):
    # A larger mask picks the lexicographically earlier law at the first disagreement.
    return 1 << (26 - index)


@cache
def relabelings():
    permutations = tuple(itertools.permutations(range(3)))
    maps = tuple(
        tuple(
            law_bit(COVER_INDEX[tuple(3 * g + slots[g][law[groups[g]] % 3] for g in range(3))])
            for law in COVER_LAWS
        )
        for groups in permutations
        for slots in itertools.product(permutations, repeat=3)
    )
    assert len(set(maps)) == 1296
    return maps


def as_pattern(mask):
    return tuple(law for i, law in enumerate(COVER_LAWS) if mask & law_bit(i))


def orbit(laws):
    indices = tuple(COVER_INDEX[law] for law in laws)
    return {sum(mapping[i] for i in indices) for mapping in relabelings()}


@cache
def canon(laws):
    return as_pattern(max(orbit(laws)))


def proposal_passes(order, one_per_pass):
    """Choose eligible proposals externally, retaining only eligible laws the caller sends back."""
    pending = list(order)
    held = set(FOUNDER)
    while pending:
        deferred = []
        for i, law in enumerate(pending):
            if held.isdisjoint(law):
                deferred.append(law)
                continue
            if (yield law):
                held.update(law)
            if one_per_pass:
                deferred.extend(pending[i + 1:])
                break
        if len(deferred) == len(pending):
            return len(deferred)
        pending = deferred
    return 0


def offered(order, arm):
    laws = (FOUNDER,)
    refusals = []
    tested = []
    choices = proposal_passes(order, one_per_pass=arm != "all")
    answer = None
    never_eligible = 0
    while True:
        try:
            law = choices.send(answer)
        except StopIteration as finished:
            never_eligible = finished.value
            break
        tested.append(law)
        candidate = tuple(sorted((*laws, law)))
        answer = arm == "bound-nogate" or faithful(candidate)
        if answer:
            laws = candidate
            if arm in ("bound", "bound-nogate") and binds(laws):
                break
        else:
            refusals.append(law)
    return laws, tuple(tested), tuple(refusals), never_eligible


def offer_row(seed, laws, refusals):
    return {
        "seed": seed,
        "laws": len(laws),
        "bound": binds(laws),
        "strict at height 1": strict(laws, BLOCKS),
        "refused": len(refusals),
        "class": canon(laws),
    }


def offer_summary(rows):
    classes = defaultdict(list)
    for row in rows:
        classes[row["class"]].append(row)
    return {
        "seeds": len(rows),
        "bound": sum(row["bound"] for row in rows),
        "strict at height 1": sum(row["strict at height 1"] for row in rows),
        "in a strict class grown through height 3": sum(row["class"] in GROWN_NAMES for row in rows),
        "size counts": dict(Counter(str(row["laws"]) for row in rows)),
        "classes": len(classes),
        "strict classes": len({row["class"] for row in rows if row["strict at height 1"]}),
        "grown classes by seed": {
            name: [row["seed"] for row in rows if row["class"] == pattern]
            for name, pattern in GROWN.items()
        },
        "most frequent class": max(classes, key=lambda key: len(classes[key])),
        "most frequent class seeds": max(map(len, classes.values())),
        "unbound size counts": dict(Counter(str(row["laws"]) for row in rows if not row["bound"])),
    }


def audit_copy_tables(bound_rows, class_table):
    strict_rows = read_json(STUDY_OUTPUT / "classcopy_strict_r2.json")["runs"]
    control_rows = read_json(STUDY_OUTPUT / "classcopy_control_r2.json")["runs"]
    strict_indices = [i for i, row in enumerate(class_table) if row["strict at height 1"]]
    assert strict_indices == [row["class index"] for row in strict_rows]
    pool = [i for i, row in enumerate(class_table) if not row["strict at height 1"] and row["laws"] < 18]
    weighting = [class_table[i]["seeds"] for i in pool]
    picks = random.Random(20261202).choices(pool, weighting, k=60)
    assert sorted(set(picks)) == [row["class index"] for row in control_rows]
    by_class = defaultdict(list)
    for row in bound_rows:
        by_class[row["class"]].append(row)
    for row in strict_rows + control_rows:
        sampled = class_table[row["class index"]]
        assert row["seeds"] == sampled["seeds"]
        assert row["laws"] == sampled["laws"]
        assert row["a grown strict class"] == sampled["a grown strict class"]
        assert len(by_class[pattern_tuple(sampled["class"])]) == row["seeds"]
    finished = [row for row in strict_rows if row["rounds completed"] == 2]
    return {
        "strict inputs": {
            "classes": len(strict_rows),
            "seeds": sum(row["seeds"] for row in strict_rows),
            "finished round 2": len(finished),
            "finished round 2 bound": sum(row["top bound"] for row in finished),
            "strict at round 2": sum(bool(row["strict"]) for row in finished),
            "strict at round 2 seeds": sum(row["seeds"] for row in finished if row["strict"]),
            "strict class indices at round 2": [row["class index"] for row in finished if row["strict"]],
        },
        "spare-law controls": {
            "draws with replacement": len(picks),
            "distinct classes drawn": len(set(picks)),
            "distinct classes in pool": len(pool),
            "unbound classes in pool": [i for i in pool if not bound_rows[class_table[i]["first seed"]]["bound"]],
            "unbound classes drawn": [i for i in set(picks) if not bound_rows[class_table[i]["first seed"]]["bound"]],
            "finished round 2": sum(row["rounds completed"] == 2 for row in control_rows),
            "strict at round 2": sum(bool(row["strict"]) for row in control_rows),
        },
    }


def replay_offer(count):
    arms = {arm: [] for arm in ("bound", "bound-nogate", "all", "all-rescan")}
    diagnostics = Counter()
    first_difference = None
    saved = {arm: read_json(STUDY_OUTPUT / f"firstcover_{arm}_2000.json") for arm in arms if arm != "all-rescan"}
    for seed in range(count):
        order = list(COVER_LAWS[1:])
        random.Random(seed).shuffle(order)
        trials = {arm: offered(order, arm) for arm in arms}
        for arm, (laws, _, refusals, never_eligible) in trials.items():
            row = offer_row(seed, laws, refusals)
            diagnostics[f"{arm}: never eligible"] += never_eligible
            arms[arm].append(row)
            if arm in saved:
                raw = dict(saved[arm]["runs"][seed])
                raw["class"] = pattern_tuple(raw["class"])
                assert row == raw, (arm, row, raw)
        bound_laws, bound_tests, bound_refusals, _ = trials["bound"]
        pass_laws, pass_tests, _, _ = trials["all"]
        rescan_laws, rescan_tests, _, _ = trials["all-rescan"]
        assert bound_tests == rescan_tests[:len(bound_tests)]
        assert set(bound_laws) <= set(rescan_laws)
        diagnostics["pass and rescan have different eligible order"] += pass_tests != rescan_tests
        diagnostics["pass and rescan have different named endpoints"] += pass_laws != rescan_laws
        diagnostics["pass and rescan have different endpoint classes"] += arms["all"][-1]["class"] != arms["all-rescan"][-1]["class"]
        diagnostics["pass endpoint omits a law kept by the bound stop"] += not set(bound_laws) <= set(pass_laws)
        if binds(bound_laws) and not binds(pass_laws) and first_difference is None:
            first_difference = {"seed": seed, "bound stop": bound_laws, "pass endpoint": pass_laws, "rescan endpoint": rescan_laws}
        if strict(bound_laws, BLOCKS):
            diagnostics["strict under bound stop with no refusals"] += not bound_refusals

    out = {arm: offer_summary(rows) for arm, rows in arms.items()}
    for arm, published in saved.items():
        out[arm]["per-seed rows matched"] = count
        if count == published["seeds"]:
            for key in ("bound", "strict at height 1", "in a strict class grown through height 3", "size counts", "classes"):
                assert out[arm][key] == published[key], (arm, key)
            reconstructed = defaultdict(list)
            for row in arms[arm]:
                reconstructed[row["class"]].append(row)
            from_replay = sorted(reconstructed.items(), key=lambda item: -len(item[1]))
            for (pattern, rows), raw in zip(from_replay, published["class table"], strict=True):
                assert {
                    "class": pattern,
                    "laws": len(pattern),
                    "seeds": len(rows),
                    "first seed": rows[0]["seed"],
                    "strict at height 1": strict(pattern, BLOCKS),
                    "a grown strict class": pattern in GROWN_NAMES,
                } == {**raw, "class": pattern_tuple(raw["class"])}
            out[arm]["class-table rows matched"] = len(from_replay)

    paired = list(zip(arms["bound"], arms["bound-nogate"], strict=True))
    both = [gate for gate, off in paired if gate["strict at height 1"] and off["strict at height 1"]]
    gate_only = [gate for gate, off in paired if gate["strict at height 1"] and not off["strict at height 1"]]
    off_only = [off for gate, off in paired if off["strict at height 1"] and not gate["strict at height 1"]]
    assert all(row["refused"] == 0 for row in both)
    assert all(row["refused"] == 1 for row in gate_only)
    assert all(row["laws"] == 4 for row in off_only)
    out["paired gate control"] = {"both strict, no gate refusals": len(both), "gate-only strict, one refusal each": gate_only,
                                  "gate-off-only strict, four laws each": off_only}
    out["order comparison"] = dict(diagnostics)
    out["first stop-bound but passes-all unbound"] = first_difference
    if count == saved["bound"]["seeds"]:
        out["round-2 raw audit"] = audit_copy_tables(arms["bound"], saved["bound"]["class table"])
    return out


@cache
def partition_data():
    """Choose the blocks in increasing order of their least distinction."""
    raw = []
    placements = {law: 0 for law in TRIPLES}
    for tail in itertools.combinations(DISTINCTIONS[1:], 2):
        first = (0, *tail)
        rest = tuple(x for x in DISTINCTIONS if x not in first)
        for second_tail in itertools.combinations(rest[1:], 2):
            second = (rest[0], *second_tail)
            third = tuple(x for x in rest if x not in second)
            blocks = (first, second, third)
            rename = {x: 3 * g + i for g, block in enumerate(blocks) for i, x in enumerate(block)}
            for law in itertools.product(*blocks):
                placements[tuple(sorted(law))] |= 1 << len(raw)
            raw.append((blocks, rename))
    assert len(raw) == 280
    return tuple(raw), placements


def sample_one(b, additions, rng):
    laws = ((0, 1, 2),)
    used = 3
    for _ in range(additions):
        proposal = [rng.randrange(used)]
        opened = 0
        for _ in range(2):
            if rng.random() < b:
                proposal.append(rng.randrange(used))
            else:
                proposal.append(used + opened)
                opened += 1
        law = tuple(sorted(proposal))
        used += opened
        if len(set(law)) != 3 or law in laws or used > 9:
            return None, "invalid trial"
        laws = tuple(sorted((*laws, law)))
        if not faithful(laws):
            return None, "gate refusal"
    if used < 9:
        return None, "full trial with fewer than nine distinctions"
    return laws, "full nine-distinction trial"


@lru_cache(maxsize=8192)
def one_splits(laws):
    partitions, placements = partition_data()
    options = (1 << len(partitions)) - 1
    for law in laws:
        options &= placements[law]
    counts = 0
    classes = set()
    states = allowed(laws)
    while options:
        bit = options & -options
        options ^= bit
        blocks, rename = partitions[bit.bit_length() - 1]
        if strict(laws, blocks, states):
            counts += 1
            encoded = tuple(sorted(tuple(sorted(rename[x] for x in law)) for law in laws))
            classes.add(canon(encoded))
    return counts, tuple(sorted(classes))


def replay_one(count, cell):
    saved = read_json(STUDY_OUTPUT / "grownfirst.json")
    cells = [(knots, b) for knots in (5, 6, 7) for b in (0.3, 0.6)]
    out = {}
    for knots, b in cells:
        if cell is not None and cell != f"{knots}/{b}":
            continue
        seed = 20261202 + 100 * (knots - 1) + int(10 * b) + 7
        rng = random.Random(seed)
        stages = Counter()
        classes = Counter()
        strict_indices = []
        splits_found = 0
        grown = 0
        for i in range(count):
            laws, reached = sample_one(b, knots - 1, rng)
            stages[reached] += 1
            if laws is None:
                continue
            splits, sample_classes = one_splits(laws)
            if not splits:
                continue
            splits_found += splits
            strict_indices.append(i)
            classes[sample_classes] += 1
            grown += any(pattern in GROWN_NAMES for pattern in sample_classes)
        p = grown / count
        raw_key = f"one K={knots - 1} b={b}"
        out[raw_key] = {
            "seed": seed,
            "samples": count,
            **stages,
            "strict first covers": len(strict_indices),
            "strict splits counted separately": splits_found,
            "of which a grown strict class": grown,
            "chance of a strict tower start": p,
            "standard error": math.sqrt(p * (1 - p) / count),
            "classes (splits) with counts": {json.dumps(sorted(json.dumps(c) for c in key)): n for key, n in classes.items()},
            "strict sample indices (zero-based)": strict_indices,
        }
        if count == saved[raw_key]["samples"]:
            assert all(out[raw_key][field] == value for field, value in saved[raw_key].items()), raw_key
            out[raw_key]["archived class histogram and totals matched"] = True
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("offer", "one"))
    parser.add_argument("count", type=int)
    parser.add_argument("--cell", help="sample a single W_one cell, e.g. 5/0.3")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    assert args.count > 0
    start = time.monotonic()
    result = replay_offer(args.count) if args.mode == "offer" else replay_one(args.count, args.cell)
    result["resource use"] = {"seconds": round(time.monotonic() - start, 3),
                              "maximum resident memory KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    if args.output is None:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        with args.output.open("x") as file:
            json.dump(result, file, indent=2, sort_keys=True)
            file.write("\n")


if __name__ == "__main__":
    main()
