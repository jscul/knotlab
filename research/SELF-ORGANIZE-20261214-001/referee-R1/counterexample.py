"""Check the targeted counterexamples using the physical primitive and two-flip queries."""
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "SECOND-KIND-20261214-001/referee-R1"))
from literal_fibers import Decisions, seed, birth


def witness(diagram, root, live, pair):
    if not diagram.shares_word_after_flip(root, pair):
        return None
    def visit(left, right, i, ones):
        if left == 0 or right == 0:
            return None
        if i == len(live):
            assert left == right == 1
            return ones
        name = live[i]
        lo = diagram.branches_at(left, name)
        hi = diagram.branches_at(right, name)
        for bit in (0, 1):
            suffix = visit(lo[bit], hi[bit ^ (name in pair)], i + 1, ones + ([name] if bit else []))
            if suffix is not None:
                return suffix
    return visit(root, root, 0, [])


def inspect(diagram, stage, probe):
    root = diagram.negate(stage.allowed)
    receipts = {n: {n} for n in stage.live}
    for x, y in itertools.combinations(stage.live, 2):
        if diagram.shares_word_after_flip(root, (x, y)):
            receipts[x].add(y)
            receipts[y].add(x)
    groups = sorted({tuple(sorted(r)) for r in receipts.values()})
    assert all(rows == receipts[n] for rows in receipts.values() for n in rows)
    return dict(live=list(stage.live), parts=groups, sizes=sorted(map(len, groups)),
                missing_words=diagram.word_count(root, stage.live),
                probe=probe, probe_witness_ones=witness(diagram, root, stage.live, probe))


def replay(tape, probe, checks, *, report=True):
    diagram = Decisions()
    stage = seed(diagram)
    out = {}
    for i, pair in enumerate(tape, 1):
        pair = tuple(sorted(pair))
        assert diagram.shares_word_after_flip(diagram.negate(stage.allowed), pair), (i, pair)
        stage = birth(diagram, stage, pair)
        if i in checks:
            out[i] = inspect(diagram, stage, probe) if report else diagram.shares_word_after_flip(
                diagram.negate(stage.allowed), probe)
    return out


def main():
    common = [(1, 2), (3, 4), (5, 6), (7, 8), (15, 21), (9, 10), (11, 12),
              (13, 14), (39, 45)]
    probe = (16, 27)
    out = {"origin": "eight-name seed 1..8; successive fresh sixes in increasing order",
           "common": common, "probe": probe, "S_root": list(range(9, 15)),
           "shared": replay(common, probe, {9}), "alternatives": []}
    for pair, expected in [((40, 51), False), ((40, 41), True)]:
        last = replay(common + [pair], probe, {10})[10]
        assert (last["probe_witness_ones"] is not None) == expected
        out["alternatives"].append({"payment": pair, "state": last})
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
