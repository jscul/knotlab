"""Check chronological freshness, majority words, and single-law deletions."""

import argparse
import itertools
import json
import time
from collections import Counter
from functools import lru_cache
from pathlib import Path


BLOCKS = ((0, 1, 2), (3, 4, 5), (6, 7, 8))
START = ((1, 4, 7), (2, 5, 8), (0, 4, 8), (0, 5, 7))
PAIRS = tuple(itertools.product(range(2), repeat=2))
RAW = tuple(itertools.product(range(2), repeat=9))


def nae(values):
    return len(set(values)) > 1


def support_values(state, support):
    return tuple(state[d] for d in support)


def majority_word(state):
    return "".join(str(int(sum(support_values(state, block)) >= 2)) for block in BLOCKS)


def supports(depth):
    pair = (0, 3)
    laws = list(START)
    for i in range(depth):
        following = (9 + 2 * i, 10 + 2 * i)
        laws.extend((*pair, output) for output in following)
        pair = following
    laws.append((*pair, 6))
    return tuple(laws)


@lru_cache(maxsize=None)
def extensions(depth, pair, terminal, removed, layer=0):
    """Count all completions of the added laws; also return one joint state."""
    if layer == depth:
        good = removed == 2 * depth or nae((*pair, terminal))
        return int(good), () if good else None
    count = 0
    witness = None
    for following in PAIRS:
        if not all(removed == 2 * layer + place or nae((*pair, value))
                   for place, value in enumerate(following)):
            continue
        amount, rest = extensions(depth, following, terminal, removed, layer + 1)
        count += amount
        if amount and witness is None:
            witness = following + rest
    return count, witness


def census_index():
    catalogue = json.loads((Path(__file__).resolve().parents[2]
                            / "FORBID-EDITS-20261126-001" / "starts.json").read_text())
    # In this ordering of the four start laws, their loose counts are 1,1,0,0.
    # Try every order because the catalogue fixes names up to permutation.
    for index, (size, pairs, loose) in enumerate(catalogue):
        if size != len(START):
            continue
        for perm in itertools.permutations(range(size)):
            renamed = [set(START[p]) for p in perm]
            common = [[i, j, len(renamed[i] & renamed[j])]
                      for i, j in itertools.combinations(range(size), 2)
                      if renamed[i] & renamed[j]]
            singles = [len(s - set().union(*(r for j, r in enumerate(renamed) if j != i)))
                       for i, s in enumerate(renamed)]
            if common == pairs and singles == loose:
                return index
    raise ValueError("Four-knot start missing from the census")


def evaluate(depth, prefix=None):
    laws = supports(depth)
    seen = set().union(*map(set, START))
    fresh = []
    for law in laws[len(START):]:
        now = sorted(set(law) - seen)
        assert now
        fresh.append(now)
        seen.update(now)
    strict = all(len(set(block) & set(law)) <= 1 for block in BLOCKS for law in laws)
    word_counts = Counter()
    deleted_equal = [Counter() for _ in laws]
    observed = {(i, j): {} for i in range(len(laws)) for j in range(3)}
    for raw in RAW[:prefix]:
        word = majority_word(raw)
        failed = [i for i, law in enumerate(START) if not nae(support_values(raw, law))]
        for deleted in [-1, *range(len(laws))]:
            if any(i != deleted for i in failed):
                continue
            local_deletion = deleted - len(START) if deleted >= len(START) else -1
            count, extra = extensions(depth, (raw[0], raw[3]), raw[6], local_deletion)
            if not count:
                continue
            if deleted < 0:
                state = raw + extra
                assert all(nae(support_values(state, law)) for law in laws)
                word_counts[word] += count
                for i, law in enumerate(laws):
                    values = support_values(state, law)
                    for j, reading in enumerate(word):
                        observations = observed[i, j].setdefault(values, set())
                        observations.add(reading)
            elif word in ("000", "111"):
                deleted_equal[deleted][word] += count
    ambiguous = sum(any(values == {"0", "1"} for values in table.values())
                    for table in observed.values())
    if prefix is None:
        assert strict and set(word_counts) == {"001", "010", "011", "100", "101", "110"}
        assert all(d["000"] == d["111"] > 0 for d in deleted_equal)
        assert ambiguous == 3 * len(laws)
    return {"depth": depth, "distinctions": len(seen), "laws": laws, "fresh_by_birth": fresh,
            "strict": strict, "majority_word_counts": dict(sorted(word_counts.items())),
            "equal_words_after_each_deletion": deleted_equal,
            "allowed_states": sum(word_counts.values()), "nonlocal_comparisons": ambiguous,
            "comparisons": len(observed), "raw_fixes": len(RAW[:prefix])}


def literal_check(depth, prefix=None):
    """Compare a second calculation that enumerates all bits at once."""
    laws = supports(depth)
    n = len(set().union(*map(set, laws)))
    intact = Counter()
    deleted_equal = [Counter() for _ in laws]
    iterable = itertools.islice(itertools.product(range(2), repeat=n), prefix)
    for state in iterable:
        failed = [i for i, law in enumerate(laws) if not nae(support_values(state, law))]
        word = majority_word(state)
        if not failed:
            intact[word] += 1
        elif len(failed) == 1 and word in ("000", "111"):
            deleted_equal[failed[0]][word] += 1
    return {"raw_assignments": min(prefix or 2**n, 2**n), "majority_word_counts": intact,
            "equal_words_after_each_deletion": deleted_equal}


def arity_floor():
    # These three knots each have one loose place, and each pair has the
    # remaining knot as a common witness. No knot witnesses all three.
    start = ((0, 1, 3), (0, 2, 4), (1, 2, 5))
    loose = (3, 4, 5)
    old = [s for s in itertools.product(range(2), repeat=6)
           if all(nae(support_values(s, law)) for law in start)]
    retained = [s for s in old if nae(support_values(s, loose))]
    lost = [s for s in old if s not in retained]
    return {"start": start, "zero_fresh_join": loose, "old_states": len(old),
            "old_states_after_join": len(retained), "lost_old_states": lost}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    start_time = time.monotonic()
    prefix = 16 if args.pilot else None
    family = [evaluate(depth, prefix) for depth in (0, 2, 8)]
    literal = literal_check(2, 256 if args.pilot else None)
    if not args.pilot:
        for key in ("majority_word_counts", "equal_words_after_each_deletion"):
            assert literal[key] == family[1][key]
    print(json.dumps({"pilot": args.pilot, "census_start": census_index(),
                      "family": family, "independent_literal_depth_two": literal,
                      "arity_floor": arity_floor(),
                      "elapsed_seconds": round(time.monotonic() - start_time, 6)}, indent=2))


if __name__ == "__main__":
    main()
