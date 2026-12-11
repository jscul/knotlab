"""Compare the history formulas with finite closure on the original blocks."""

import argparse
import json
from collections import Counter, deque
from itertools import product
from math import comb


MEETINGS = (
    ("V", "D", "R"),
    ("R", "H", "V"),
    ("V", "A", "B"),
    ("V", "B", "A"),
)
PRODUCT_KINDS = {"A", "B"}


def close(last_i, growth, omitted=None, scale=1, offset=0):
    """Use only the seeds, links and forward implications on bounded counts."""
    last_j = 3 * scale * last_i + offset
    advances = {
        "H": (1, 0),
        "D": (1, growth - 1),
        "V": (0, 1),
        "R": (1, -1),
        "A": (1, scale),
        "B": (1, 3 * scale),
    }
    seeds = (("H", 0, 0), ("D", 0, int(growth == 1)), ("V", 1, 0), ("A", 1, offset))
    made = set(seeds)
    pending = deque(seeds)

    def add(block):
        _, i, j = block
        if 0 <= i <= last_i and 0 <= j <= last_j and block not in made:
            made.add(block)
            pending.append(block)

    while pending:
        kind, i, j = pending.popleft()
        di, dj = advances[kind]
        add((kind, i + di, j + dj))
        for left, right, output in MEETINGS:
            head = (output, i, j)
            if (head != omitted and kind in (left, right)
                    and (left, i, j) in made and (right, i, j) in made):
                add(head)
    return made


def product_blocks(made):
    return {block for block in made if block[0] in PRODUCT_KINDS}


def first_blocks(made):
    return {
        (kind, i, j) for kind, i, j in product_blocks(made)
        if (kind, i - 1, j - (1 if kind == "A" else 3)) not in made
    }


def formula(through, growth):
    """Compute the proposed first block from each subset of pulse indices."""
    starts = {}
    for use in product((False, True), repeat=through + 1):
        history = tuple(n for n, used in enumerate(use) if used)
        label = 0
        for n in history:
            label = growth**n - 1 - label
        i = growth**history[-1] if history else 1
        kind = "B" if len(history) % 2 else "A"
        j = 3 * i - 3 - 2 * label if kind == "B" else i - 1 + 2 * label
        starts[history] = (kind, i, j)
    return starts


def binary_history(block):
    kind, i, j = block
    label = (3 * i - 3 - j) // 2 if kind == "B" else (j - i + 1) // 2
    positive_pulses = tuple(
        n for n in range(1, label.bit_length() + 1)
        if ((label >> (n - 1)) ^ (label >> n)) & 1
    )
    if len(positive_pulses) % 2 != (kind == "B"):
        return (0,) + positive_pulses
    return positive_pulses


def tail(block, last_i):
    kind, first_i, first_j = block
    step = 1 if kind == "A" else 3
    return {(kind, i, first_j + step * (i - first_i)) for i in range(first_i, last_i + 1)}


def geometric_control(through, growth):
    last_i = growth**through + 3
    assert last_i < growth**(through + 1)
    start_by_history = formula(through, growth)
    full = close(last_i, growth)
    assert {i for kind, i, _ in full if kind == "V"} == {growth**n for n in range(through + 1)}
    assert first_blocks(full) == set(start_by_history.values())
    assert Counter(map(len, start_by_history)) == {d: comb(through + 1, d) for d in range(through + 2)}
    tails = {history: tail(block, last_i) for history, block in start_by_history.items()}
    assert product_blocks(full) == set().union(*tails.values())

    erasures = 0
    for history, block in start_by_history.items():
        if growth == 2:
            assert binary_history(block) == history
        if not history:
            continue
        expected_loss = set().union(*(rest for h, rest in tails.items() if h[:len(history)] == history))
        reduced = close(last_i, growth, omitted=block)
        assert reduced == full - expected_loss, (growth, history, block)
        kind, i, j = block
        reverse = ("B" if kind == "A" else "A", i, j)
        assert close(last_i, growth, omitted=reverse) == full, (growth, history, reverse)
        erasures += 1

    return last_i, full, start_by_history, erasures


def regular_control():
    last_i = 16
    full = close(last_i, 1)
    assert {i for kind, i, _ in full if kind == "V"} == set(range(1, last_i + 1))
    expected = {(kind, i, i - 1 if kind == "B" else 3 * i - 3)
                for kind in PRODUCT_KINDS for i in range(1, last_i + 1)}
    assert first_blocks(full) == expected
    child = ("A", 2, 3)
    recovery = ("A", 3, 4)
    reduced = close(last_i, 1, omitted=child)
    assert child in first_blocks(full) and child not in reduced
    assert ("B", 3, 4) in reduced and ("V", 3, 4) in reduced
    assert recovery in first_blocks(reduced)
    return {"last_i": last_i, "missing_first_block": child, "recovered_at": recovery}


def transport_control(through, last_i, full, start_by_history):
    higher = close(last_i, 2, scale=3, offset=5)
    assert product_blocks(higher) == {(kind, i, 3 * j + 5) for kind, i, j in product_blocks(full)}
    selected = []
    for n in range(through + 1):
        expected_i = 2**n
        expected_j = (7 if n % 2 else 5) * expected_i
        expected_kind = "A" if n % 2 else "B"
        kind, i, j = start_by_history[tuple(range(n + 1))]
        assert (kind, i, 3 * j + 5) == (expected_kind, expected_i, expected_j)
        selected.append((kind, i, 3 * j + 5))
    return selected


def main(through):
    double_i, double, starts, double_erasures = geometric_control(through, 2)
    triple_i, triple, _, triple_erasures = geometric_control(min(through, 4), 3)
    assert close(double_i, 2, omitted=("A", 3, 0)) == double
    unrelated = close(double_i, 2, omitted=("B", 2, 1))
    assert ("B", 2, 1) in double and ("B", 2, 1) not in unrelated
    assert all(starts[tuple(range(n + 1))] in unrelated for n in range(through + 1))
    return {
        "doubling": {"last_i": double_i, "last_j": 3 * double_i, "stream_first_blocks": len(starts),
                     "product_blocks_checked": len(product_blocks(double)),
                     "forward_erasures": double_erasures, "reverse_erasures": double_erasures},
        "tripling": {"last_i": triple_i, "last_j": 3 * triple_i, "stream_first_blocks": len(first_blocks(triple)),
                     "product_blocks_checked": len(product_blocks(triple)),
                     "forward_erasures": triple_erasures, "reverse_erasures": triple_erasures},
        "regular_gaps": regular_control(),
        "inactive_erasures": 1,
        "unrelated_forward_erasures_preserving_selected_history": 1,
        "transported_selected_first_blocks": transport_control(through, double_i, double, starts),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--depth", type=int, default=6, choices=range(2, 9))
    arguments = parser.parse_args()
    print(json.dumps(main(arguments.depth), indent=2))
