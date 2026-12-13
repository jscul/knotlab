"""Count the matched next pairs in the two-child construction."""

import argparse
import importlib.util
from fractions import Fraction
from pathlib import Path


SOURCE = Path(__file__).resolve().parents[2] / "WHICH-CHOICE-20261212-001/combination/replay.py"
SPEC = importlib.util.spec_from_file_location("physical_history", SOURCE)
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)

OPEN = ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8),
        (39, 40), (41, 42), (45, 51))
# One representative pair, expected acting menu, allowed permutations of its roles.
BLOCK = (
    ((46, 52), 16, 25), ((47, 53), 20, 16), ((48, 49), 24, 3),
    ((75, 76), 6, 15), ((77, 78), 10, 6), ((79, 80), 14, 1),
    ((81, 82), 18, 15), ((83, 84), 22, 6), ((99, 100), 26, 15),
    ((85, 101), 30, 8), ((111, 117), 34, 36),
    ((87, 88), 38, 15), ((93, 94), 42, 15), ((105, 102), 46, 18),
    ((50, 63), 22, 6),
    ((89, 90), 10, 6), ((129, 153), 14, 36),
    ((95, 96), 10, 6), ((135, 165), 14, 36),
)


def run(pilot):
    state, _ = R.opening(OPEN)
    family = { *range(46, 51), *range(52, 63)}
    probability = Fraction(1)
    for j, (pair, expected, choices) in enumerate(BLOCK[:4] if pilot else BLOCK):
        d, missing = R.missing_diagram(state)
        local, root = R.FIRST.project(d, missing, family)
        offered = R.FIRST.READER.meeting_pairs(local, root, family)
        parts = R.FIRST.READER.components(family, offered)
        part, = (p for p in parts if pair[0] in p)
        assert pair[1] in part and len(part) == expected
        assert family <= state.live and len(family) == 16 + 4*j
        probability *= Fraction(2*choices, len(family)*(len(part) - 1))
        birth = R.step("local payment", pair, 63 + 6*j)
        state, _ = R.write(state, birth)
        family = (family - set(pair)) | set(birth.output)
    print(f"{j + 1} local payments: probability {probability}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    run(parser.parse_args().pilot)
