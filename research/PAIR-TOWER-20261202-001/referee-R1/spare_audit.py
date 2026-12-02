"""Independently replay the deletion search on the fixed 49-law substitution."""

import argparse
import json
from collections import Counter, defaultdict, deque
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
from random import Random
from time import perf_counter

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
UPPER = ((0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7), (2, 4, 7), (2, 4, 8), (2, 5, 8))
LAWS = tuple(tuple(3 * outer + inner % 3 for outer, inner in zip(a, b)) for a, b in product(UPPER, repeat=2))
FULL = tuple(range(len(LAWS)))
BLOCKS = tuple(tuple(range(3 * i, 3 * i + 3)) for i in range(9))
MIDDLE = tuple(range(27, 36))
TOP = (36, 37, 38)
SELECT = tuple(range(40, 40 + len(LAWS)))
CROSSING = tuple(tuple(MIDDLE[i] for i in triple) for triple in UPPER)
DISTINCTIONS = frozenset(range(27))
WORDS = tuple(product((0, 1), repeat=3))


def force(variables, word):
    return [x + 1 if b else -x - 1 for x, b in zip(variables, word)]


def exclude(variables, word):
    return [-lit for lit in force(variables, word)]


def ordered_without(values, removed):
    return tuple(value for value in values if value != removed)


def majority_clauses(blocks=BLOCKS):
    gates = list(zip(blocks, MIDDLE))
    gates.extend(zip((MIDDLE[i:i + 3] for i in range(0, 9, 3)), TOP))
    for inputs, output in gates:
        for word in WORDS:
            digit = int(sum(word) >= 2)
            yield exclude(inputs + (output,), word + (1 - digit,))


def nae_clauses(law):
    return [force(law, word) for word in ((0, 0, 0), (1, 1, 1))]


class Reading:
    def __init__(self, blocks=BLOCKS):
        self.solver = Minisat22(bootstrap_with=majority_clauses(blocks))
        for selector, law in zip(SELECT, LAWS):
            for clause in nae_clauses(law):
                self.solver.add_clause([-selector, *clause])

    def solve(self, keep, fixed):
        return self.solver.solve(assumptions=[*[SELECT[i] for i in keep], *fixed])

    @lru_cache(maxsize=100_000)
    def bound(self, keep, target=TOP):
        # Complementing all 27 values preserves every NAE law and flips each majority.
        return not self.solve(keep, force(target, (0, 0, 0)))

    def equal_witness(self, keep, target):
        assert self.solve(keep, force(target, (0, 0, 0)))
        word = tuple(int(x > 0) for x in self.solver.get_model()[:27])
        violated = tuple(i for i, law in enumerate(LAWS) if len({word[x] for x in law}) == 1)
        assert not set(violated).intersection(keep)
        return word, violated


def held(keep):
    return frozenset(x for i in keep for x in LAWS[i])


def pair_adjacencies():
    by_pair = defaultdict(set)
    for i, law in enumerate(LAWS):
        for pair in combinations(law, 2):
            by_pair[pair].add(i)
    return tuple(frozenset().union(*(by_pair[pair] for pair in combinations(law, 2))) - {i}
                 for i, law in enumerate(LAWS))


NEIGHBORS = pair_adjacencies()


def pair_components(keep):
    pending = set(keep)
    parts = []
    while pending:
        current = min(pending)
        pending.remove(current)
        queue = deque([current])
        part = [current]
        while queue:
            current = queue.popleft()
            found = sorted(NEIGHBORS[current] & pending)
            queue.extend(found)
            part.extend(found)
            pending.difference_update(found)
        parts.append(part)
    return parts


def raw_control(reading):
    """Full raw projections and individual deletion witnesses certify every subset."""
    size_counts = Counter()
    failures = []
    for law in combinations(range(27), 3):
        observed = {w for w in WORDS if w[0] == 0 and reading.solve(FULL, force(law, w))}
        observed |= {tuple(1 - b for b in w) for w in observed}
        expected = set(WORDS[1:7] if law in LAWS else WORDS)
        size_counts[len(observed)] += 1
        if observed != expected:
            failures.append(law)
    deletion_words = {}
    for index, law in enumerate(LAWS):
        assert not reading.solve(FULL, force(law, (0, 0, 0)))
        remaining = ordered_without(FULL, index)
        word, violated = reading.equal_witness(remaining, law)
        assert violated == (index,)
        deletion_words[index] = ''.join(map(str, word))
    assert not failures
    return {"raw projection sizes for full 49": dict(size_counts), "raw deletion witnesses": deletion_words}


def reading_control(reading):
    found_crossing = [triple for triple in combinations(MIDDLE, 3) if reading.bound(FULL, triple)]
    assert tuple(found_crossing) == CROSSING
    return {
        "bound middle triples among all 84": [[i - 27 for i in triple] for triple in found_crossing],
        "top words": [w for w in WORDS if reading.solve(FULL, force(TOP, w))],
    }


def deletion(reading, rng, required=(TOP,)):
    keep = FULL
    while True:
        for remove in rng.sample(keep, len(keep)):
            trial = ordered_without(keep, remove)
            if held(trial) == DISTINCTIONS and all(reading.bound(trial, trip) for trip in required):
                keep = trial
                break
        else:
            return keep


def assessment(reading, keep):
    middle = tuple(trip for trip in CROSSING if reading.bound(keep, trip))
    lower_discards = len(set().union(*map(set, middle)))
    extra = tuple(i for i in keep if reading.bound(ordered_without(keep, i)))
    losses = tuple(i for i in keep if held(ordered_without(keep, i)) != DISTINCTIONS)
    assert set(extra) <= set(losses)
    return {
        "laws": keep,
        "number of bound middle triples": len(middle),
        "covered middle distinctions": lower_discards,
        "pair-connected": len(pair_components(keep)) == 1,
        "top-dispensable laws": extra,
        "laws with a distinction they alone hold": losses,
    }


def replay(reading, seeds):
    stage_record = {}
    counts = Counter({"least sets": 0, "every block in a bound crossing triple": 0, "pair order covers it": 0,
                      "every prefix faithful": 0, "all three": 0})
    for seed in range(seeds):
        keep = deletion(reading, Random(seed))
        if keep not in stage_record:
            stage_record[keep] = assessment(reading, keep) | {"seeds": []}
        row = stage_record[keep]
        row["seeds"].append(seed)
        covered = row["covered middle distinctions"] == 9
        connected = row["pair-connected"]
        counts["least sets"] += 1
        counts["sizes " + str(len(keep))] += 1
        counts["every block in a bound crossing triple"] += covered
        counts["pair order covers it"] += connected
        counts["every prefix faithful"] += connected
        counts["all three"] += covered and connected
    by_middle = Counter()
    by_dispensable = Counter()
    genuinely_minimal = genuinely_minimal_connected = 0
    for row in stage_record.values():
        weight = len(row["seeds"])
        by_middle[row["covered middle distinctions"]] += weight
        by_dispensable[len(row["top-dispensable laws"])] += weight
        genuinely_minimal += bool(not row["top-dispensable laws"]) * weight
        genuinely_minimal_connected += bool(not row["top-dispensable laws"] and row["pair-connected"]) * weight
    return {
        "part B replay": counts,
        "distinct labelled subsets": len(stage_record),
        "distinct pair-connected labelled subsets": sum(row["pair-connected"] for row in stage_record.values()),
        "distinct pair-connected and genuinely top-minimal labelled subsets": sum(
            row["pair-connected"] and not row["top-dispensable laws"] for row in stage_record.values()),
        "replay row counts by middle distinctions covered": by_middle,
        "replay row counts by top-dispensable law count": by_dispensable,
        "replay rows with every law needed at the top": genuinely_minimal,
        "replay rows with every law needed at the top and pair order": genuinely_minimal_connected,
        "distinct subset rows": list(stage_record.values()),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    start = perf_counter()
    reading = Reading()
    control = raw_control(reading) | reading_control(reading)
    control_seconds = perf_counter() - start
    result = replay(reading, args.seeds)
    report = result | {"controls": control, "control seconds": control_seconds, "seconds": perf_counter() - start}
    named_output = {50: "spare_50.json", 3000: "spare.json"}.get(args.seeds)
    if named_output:
        recorded = json.loads((HERE.parent / "out" / named_output).read_text())["part B"]
        report["matches recorded counts"] = report["part B replay"] == recorded
        assert report["matches recorded counts"]
    if args.output:
        args.output.write_text(json.dumps(report, separators=(",", ":")) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k not in {"distinct subset rows", "controls"}}, indent=2))


if __name__ == "__main__":
    main()
