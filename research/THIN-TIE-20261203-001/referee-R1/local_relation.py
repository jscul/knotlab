"""Check the proposed six-block explanation for the special knot (1, 10, 21).

Knot names use zero-based distinctions. A block is read by majority of its
three members. All stages and encodings below are built from the written rule.
"""

import argparse
import json
from itertools import product
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver


P6 = tuple((s, s, (s + d) % 3) for s in range(3) for d in (0, 1))
SEVEN = ((0, 0, 1), (0, 1, 2), (0, 2, 1), (0, 2, 2),
         (1, 1, 0), (1, 1, 2), (2, 2, 2))
SPECIAL = (1, 10, 21)
PARENT = (1, 10, 23)
FIRST = (4, 31, 70)
SECOND = (5, 32, 69)
BLOCKS = (1, 10, 23, 11, 0, 21)
OUT = Path(__file__).with_name("local_counts.json")


def place(parent, slots):
    return tuple(3 * block + slot for block, slot in zip(parent, slots))


def stages():
    upper = set()
    for i in range(3):
        plain = (i, 3 + i, 6 + i)
        tied = (i, 3 + i, 6 + (i + 1) % 3)
        for slots in P6:
            if slots != (0, 0, 0):
                upper.add(place(plain, slots))
        for s, t in product((1, 2), repeat=2):
            upper.add(place(((i - 1) % 3, 3 + i, 6 + i), (0, s, t)))
        upper.update(place(tied, slots) for slots in SEVEN)
    lower = {place(k, slots) for k in upper
             for slots in (SEVEN if k == SPECIAL else P6)}
    assert len(upper) == 48 and len(lower) == 289
    return upper, lower


def local_families(lower):
    parent_cover = {place(PARENT, slots) for slots in P6}
    common = {(1, 34, 71), (2, 35, 71), (1, 31, 70), (2, 32, 69)}
    first = (parent_cover - {FIRST}) | common | {(3, 32, 64), (3, 32, 65)}
    second = (parent_cover - {SECOND}) | common | {(3, 31, 65), (5, 32, 65)}
    repaired_first = (first - {(3, 32, 64)}) | {(4, 31, 65)}
    six_blocks = {k for k in lower if all(x // 3 in BLOCKS for x in k)}
    assert len(first) == len(second) == len(repaired_first) == 11
    assert first | second | repaired_first <= six_blocks
    return {
        "eleven after removing first": first,
        "eleven after removing second": second,
        "corrected eleven after removing first": repaired_first,
        "union of the two lists after removing both": (first | second) - {FIRST, SECOND},
        "union of corrected lists after removing both": (repaired_first | second) - {FIRST, SECOND},
        "all on six blocks after removing first": six_blocks - {FIRST},
        "all on six blocks after removing second": six_blocks - {SECOND},
        "all on six blocks after removing both": six_blocks - {FIRST, SECOND},
    }


def six_block_counts(families, pilot):
    # At each fixed reading, a block has a unique minority slot or is constant.
    # Bit i of a mask represents choice i in the Cartesian product of six blocks.
    choices = list(product(range(4), repeat=6))
    full = (1 << len(choices)) - 1
    minority = {
        3 * block + slot: sum(1 << i for i, row in enumerate(choices) if row[j] == slot)
        for j, block in enumerate(BLOCKS) for slot in range(3)
    }
    rows = {}
    violations = []
    all_knots = sorted(set.union(*families.values()))
    for key, knots in families.items():
        rows[key] = {"knots": sorted(knots), "reading words": {},
                     "contents with readings 0001 by readings of 0 and 21": {}}
    words = list(product((0, 1), repeat=6))
    if pilot:
        words = [words[4], words[5], words[6], words[7]]
    for word in words:
        values = {3 * block + slot: minority[3 * block + slot] ^ (full if r else 0)
                  for block, r in zip(BLOCKS, word) for slot in range(3)}
        prefix = "".join(map(str, word[:4]))
        suffix = "".join(map(str, word[4:]))
        accepted = {}
        for knot in all_knots:
            a, b, c = (values[x] for x in knot)
            accepted[knot] = (a | b | c) & (full ^ (a & b & c))
        if prefix == "0001":
            violations.append(accepted)
        for key, knots in families.items():
            allowed = full
            for knot in knots:
                allowed &= accepted[knot]
            counts = rows[key]["reading words"]
            counts[prefix] = counts.get(prefix, 0) + allowed.bit_count()
            if prefix == "0001":
                rows[key]["contents with readings 0001 by readings of 0 and 21"][suffix] = allowed.bit_count()
                if allowed and "counterexample blocks in stated order" not in rows[key]:
                    index = (allowed & -allowed).bit_length() - 1
                    contents = [
                        "".join(str(r ^ (m == s)) for s in range(3))
                        for r, m in zip(word, choices[index])]
                    literal = {3 * b + s: int(v) for b, bits in zip(BLOCKS, contents)
                               for s, v in enumerate(bits)}
                    assert all(len({literal[x] for x in k}) == 2 for k in knots)
                    assert tuple(sum(map(int, block)) >= 2 for block in contents) == word
                    rows[key]["counterexample blocks in stated order"] = contents
    # A different set of eleven could still certify the published existential
    # claim. Try the smallest edit to the first list, using only the same blocks.
    original = families["eleven after removing first"]
    available = families["all on six blocks after removing first"]
    for remove in sorted(original):
        for add in sorted(available - original):
            candidate = (original - {remove}) | {add}
            for case in violations:
                allowed = full
                for knot in candidate:
                    allowed &= case[knot]
                if allowed:
                    break
            else:
                return rows, {"remove from first list": remove, "add to first list": add}
    return rows, None


class Stage:
    """Finite existence queries, followed by direct evaluation of every witness."""

    def __init__(self, knots, size):
        self.knots = sorted(knots)
        self.layers = [list(range(1, size + 1))]
        clauses = []
        counter = size
        while len(self.layers[-1]) > 3:
            previous = self.layers[-1]
            readings = []
            for start in range(0, len(previous), 3):
                triple = previous[start:start + 3]
                counter += 1
                readings.append(counter)
                for bits in product((0, 1), repeat=3):
                    out = counter if sum(bits) >= 2 else -counter
                    clauses.append([v if not b else -v for v, b in zip(triple, bits)] + [out])
            self.layers.append(readings)
        self.mark = {}
        for knot in self.knots:
            counter += 1
            self.mark[knot] = counter
            clauses.extend([[-counter, *(x + 1 for x in knot)],
                            [-counter, *(-x - 1 for x in knot)]])
        self.solver = Solver(bootstrap_with=clauses)

    def close(self):
        self.solver.delete()

    def solve(self, removed=(), pins=()):
        assumptions = [(-mark if k in removed else mark) for k, mark in self.mark.items()]
        if not self.solver.solve(assumptions=assumptions + list(pins)):
            return None
        model = self.solver.get_model()
        leaves = [int(model[i - 1] > 0) for i in self.layers[0]]
        levels = [leaves]
        while len(levels[-1]) > 3:
            prev = levels[-1]
            levels.append([int(sum(prev[i:i + 3]) >= 2) for i in range(0, len(prev), 3)])
        assert all((model[v - 1] > 0) == bit for layer, word in zip(self.layers, levels)
                   for v, bit in zip(layer, word))
        assert all((model[abs(lit) - 1] > 0) == (lit > 0) for lit in pins)
        broken = [k for k in self.knots if len({leaves[x] for x in k}) == 1]
        assert set(broken).issubset(removed)
        return {"top": levels[-1], "broken": broken}

    def pins(self, level, positions, word):
        return [self.layers[level][p] * (1 if b else -1) for p, b in zip(positions, word)]

    def top(self, bit=0):
        return self.pins(-1, range(3), [bit] * 3)

    def words(self, removed, level, positions, extra=()):
        return ["".join(map(str, word)) for word in product((0, 1), repeat=len(positions))
                if self.solve(removed, list(extra) + self.pins(level, positions, word))]


def removed_stage(stage, upper, removed, pilot):
    rows = {}
    # Knot satisfaction and all majority readings are invariant under complement.
    rows["top bound"] = stage.solve(removed, stage.top()) is None
    starts = [(1, sorted(upper)), (2, sorted(place((0, 1, 2), s) for s in P6))]
    for level, knots in starts:
        if pilot:
            knots = knots[:2]
        rows[f"free crossings at layer {3 - level}"] = [
            k for k in knots if stage.solve(removed, stage.pins(level, k, (0, 0, 0)))]
    rows["four reading words"] = stage.words(removed, 1, BLOCKS[:4])
    zeros = stage.pins(1, PARENT, (0, 0, 0))
    parent_equal = stage.solve(removed, zeros) is not None
    rows["parent can read 000"] = parent_equal
    rows["reading forced to 0 when parent reads 000"] = (
        [p for p in (11, 13, 14) if stage.solve(removed, zeros + stage.pins(1, [p], [1])) is None]
        if parent_equal else None)
    return rows


def needed_at_top(stage, removed, pilot):
    items = [k for k in stage.knots if k not in removed]
    if pilot:
        items = items[:6] + [k for k in (FIRST, SECOND) if k not in removed]
    spare = []
    for k in items:
        witness = stage.solve(removed | {k}, stage.top())
        if witness is None:
            spare.append(k)
        else:
            assert set(witness["broken"]) - removed == {k}
    return {"knots tested": len(items), "needed at top": len(items) - len(spare), "spare": spare}


def explicit_witnesses(lower):
    # The proposed readings of the upper stage, in the order of its 27 distinctions.
    readings = "101111000" + "000000111" + "111110000"
    results = []
    for target, flips in ((FIRST, (5, 30, 71)), (SECOND, (4, 30, 71))):
        state = [int(readings[i // 3]) for i in range(81)]
        for x in flips:
            state[x] = 1
        broken = sorted(k for k in lower if len({state[x] for x in k}) == 1)
        level = state
        words = []
        while len(level) > 3:
            level = [int(sum(level[i:i + 3]) >= 2) for i in range(0, len(level), 3)]
            words.append("".join(map(str, level)))
        assert words[0] == readings and broken == [target]
        results.append({"members set to one in otherwise constant blocks": flips,
                        "broken knots": broken, "reading words up to the top": words})
    return results


def upper_stage(stage):
    removed = {PARENT}
    rows = {"four reading words": stage.words(removed, 0, BLOCKS[:4]),
            "four reading words when the top is 000": stage.words(removed, 0, BLOCKS[:4], stage.top())}
    conditional = {}
    # Complement handles an equal parent reading of 1. Test both equal top words.
    for bit in (0, 1):
        base = stage.pins(0, PARENT, (0, 0, 0)) + stage.top(bit)
        word = {}
        if stage.solve(removed, base):
            for p in (0, 1, 2, 9, 10, 11, 21, 22, 23):
                word[p] = stage.words(removed, 0, [p], base)
        conditional["000" if not bit else "111"] = word
    rows["readings with parent 000 by top word"] = conditional
    # Test whether readings 13 and 14 follow from the tied layer with the
    # added four-reading condition alone, without any of the lower stage.
    same = stage.pins(0, BLOCKS[:4], (0, 0, 0, 0))
    rows["values allowed after fixing readings 1, 10, 23, 11 to 0"] = {
        p: stage.words(removed, 0, [p], same) for p in (13, 14)}
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    upper, lower = stages()
    cost = {}
    start = perf_counter()
    local, repair = six_block_counts(local_families(lower), args.pilot)
    cost["six block counts"] = perf_counter() - start
    start = perf_counter()
    low = Stage(lower, 81)
    high = Stage(upper, 27)
    try:
        upper_rows = upper_stage(high)
        named = explicit_witnesses(lower)
        cost["construction, upper stage and explicit witnesses"] = perf_counter() - start
        rows = {}
        for label, removed in (("intact", set()), ("first removed", {FIRST}),
                               ("second removed", {SECOND}), ("both removed", {FIRST, SECOND})):
            start = perf_counter()
            rows[label] = removed_stage(low, upper, removed, args.pilot)
            cost[label + " projections"] = perf_counter() - start
            if label in ("intact", "both removed"):
                start = perf_counter()
                rows[label].update(needed_at_top(low, removed, args.pilot))
                cost[label + " top needs"] = perf_counter() - start
    finally:
        low.close()
        high.close()
    result = {"special upper knot": SPECIAL, "parent of the two spare knots": PARENT,
              "first": FIRST, "second": SECOND, "local block order": BLOCKS,
              "four reading word order": BLOCKS[:4], "pilot": args.pilot,
              "six block contents counted per family": 4**6 * (4 if args.pilot else 64),
              "six block families": local, "one exchange giving eleven for first removal": repair,
              "upper tied layer with parent removed": upper_rows,
              "full stage cases": rows, "explicit witnesses": named,
              "why the corrected lists exclude 0001": [
                  "The zero readings of blocks 1, 10 and 23 allow at most one 1 in each. For each matching slot with two parent-cover knots left, block 1 or 10 must hold a 1 there, since block 23 cannot hold two ones. A matching slot with its only knot left using slot 2 of block 23 then forces that slot to 1.",
                  "Since block 11 reads 1, its slots 1 and 2 cannot both be 0. The knots (1,34,71) and (2,35,71) make at least one of slots 1 and 2 in block 0 a 0. The knots (1,31,70) and (2,32,69) thus require a 1 at slot 1 or 2 of block 10.",
                  "For the first removal the ones in blocks 1 and 10 must therefore be at slots 0 and 2. The original last two knots require 64=65=0. The corrected pair (3,32,65), (4,31,65) requires both 65=0 and 65=1. For the second removal the slots are 0 and 1 and the pair (3,31,65), (5,32,65) gives the same contradiction.",
                  "With both removed, matching slot 0 needs a 1 in block 1 or 10. Slot 2 of block 23 must be 1, or matching slots 1 and 2 would also need ones. The four common knots then put block 10's one at 1 or 2 and block 1's at 0, so one of the two corrected pairs gives a contradiction."
              ],
              "why the four-reading implication suffices with the other upper knots": [
                  "Equal readings in the first cover would give some matching slot in the first two blocks the majority value in both. Its two knots would force two members of the third block away from its majority.",
                  "In each crossing with group slots (i,i,i) the first cover lacks 000. To have three equal readings, the minority slots in the first two blocks must be 1 and 2 in one order and that of the third block must be 1. Among slots 1 and 2, the second and third blocks then both take both values. Their four joining knots forbid both values for their common distinction.",
                  "For the seven-knot cover less 112, take the three equal readings to be 0 by complement. If slot 0 in the first block were 0, knots 021 and 022 would force slot 2 in the second block to 1, whereupon 001 and 012 would force two ones in the third block. Thus the first block is 100. If slot 1 in the second block were 1, knots 222 and 012 would force opposite values on the third block's slot 2. Knots 110 and 222 then give second block 001 and third block 100. This state breaks 112, so the intact cover binds.",
                  "Every first-cover crossing except the one with group slots (0,0,1) still binds. An equal top would require that crossing's three blocks to have the unique pattern just derived, or its complement. This requires readings 1, 10, 23 to agree and 11 to be opposite. Excluding those two four-reading words keeps the top bound."
              ],
              "seconds by part": {k: round(v, 5) for k, v in cost.items()}}
    if args.pilot:
        print(json.dumps({"seconds by part": result["seconds by part"],
                          "first list counterexample": local["eleven after removing first"].get(
                              "counterexample blocks in stated order"),
                          "one exchange": repair}))
    else:
        OUT.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({"counts written to": OUT.name, "seconds by part": result["seconds by part"]}))


if __name__ == "__main__":
    main()
