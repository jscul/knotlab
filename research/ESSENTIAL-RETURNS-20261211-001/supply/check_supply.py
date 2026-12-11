"""Check main-block closure on finite restrictions of the supplied media."""

from argparse import ArgumentParser
from collections import defaultdict, deque
from itertools import takewhile
import json


DIRECTIONS = {
    "H": (1, 0), "V": (0, 1), "A": (1, 3), "B": (1, 9),
    "G0": (3, 15), "G1": (3, 21), "P0": (0, 1), "P1": (0, 1),
    "Q0": (0, 1), "Q1": (0, 1), "R0": (1, -5), "R1": (1, -7),
}
SEEDS = (
    ("H", 0, 0), ("V", 1, 0), ("A", 1, 5), ("G0", 1, 5), ("G1", 2, 14),
)
PRODUCTS = {"A", "B"}
MEETINGS = [
    ("V", "A", "B"), ("V", "B", "A"),
    ("G0", "V", "P0"), ("B", "P0", "Q0"), ("Q0", "G0", "R0"), ("R0", "H", "V"),
    ("G1", "V", "P1"), ("A", "P1", "Q1"), ("Q1", "G1", "R1"), ("R1", "H", "V"),
]


def close(width, *, advances=DIRECTIONS, seeds=SEEDS, keep_product=None):
    """Compute the least closure without using the predicted pulse indices."""
    height = 9 * width + 3
    made = set()
    pending = deque()
    on_input = defaultdict(list)
    for left, right, output in MEETINGS:
        on_input[left].append((right, output))
        on_input[right].append((left, output))

    def add(block):
        _, i, j = block
        if 0 <= i < width and 0 <= j < height and block not in made:
            made.add(block)
            pending.append(block)

    for seed in seeds:
        add(seed)
    while pending:
        kind, i, j = pending.popleft()
        di, dj = advances[kind]
        add((kind, i + di, j + dj))
        for other, output in on_input[kind]:
            if (other, i, j) not in made:
                continue
            block = output, i, j
            if output in PRODUCTS and keep_product is not None and not keep_product(block):
                continue
            add(block)
    return made


def first_blocks(made, advances=DIRECTIONS):
    result = set()
    for kind, i, j in made:
        di, dj = advances[kind]
        if (kind, i - di, j - dj) not in made:
            result.add((kind, i, j))
    return result


def pulse_indices(first):
    return sorted(i for kind, i, j in first if kind == "V" and j == 0)


def expected_births(pulses):
    """Predict each product's first block and canonical parent from the label ranges."""
    first_a = {0: ("A", 1, 5)}
    first_b = {}
    parents = {first_a[0]: None}
    for i in pulses:
        for u in range(i):
            j = 3 * i + 2 + 6 * u
            if i == 1 or u < i // 2:
                born = ("B", i, j)
                parents[born] = first_a[u]
                first_b[i - u] = born
            else:
                born = ("A", i, j)
                parents[born] = first_b[i - u]
                first_a[u] = born
    return parents


def check(width):
    pulses = [1 << n for n in range(width.bit_length()) if 1 << n < width]
    selected = [
        ("B", i, 5 * i) if n % 2 == 0 else ("A", i, 7 * i)
        for n, i in enumerate(pulses)
    ]
    parents = expected_births(pulses)
    expected = set(parents) | set(SEEDS)
    for n, i in enumerate(pulses):
        e = n % 2
        expected.add(("V", i, 0))
        expected.update((f"{kind}{e}", i, (5 + 2 * e) * i) for kind in "PQR")

    full = close(width)
    full_first = first_blocks(full)
    assert full_first == expected
    assert [parents[block] for block in selected] == [("A", 1, 5), *selected[:-1]]

    checked_cuts = []
    for n, cut in enumerate(selected):
        kind, i, j = cut
        if 4 * i >= width:
            break
        keep = lambda birth: birth != cut
        reduced = close(width, keep_product=keep)
        first = first_blocks(reduced)
        assert pulse_indices(first) == pulses[:n + 1]
        assert sum(t in PRODUCTS and x == i for t, x, _ in first - set(SEEDS)) == i - 1
        assert all(x <= i for _, x, _ in first - set(SEEDS))
        assert cut not in reduced and (kind, width - 1, j + (width - 1 - i) * DIRECTIONS[kind][1]) not in reduced
        assert all(seed in reduced for seed in SEEDS)
        assert {block for block in first if block[0] == f"Q{n % 2}" and block[1] == i} == (
            {(f"Q{n % 2}", i, j + 6)} if n >= 2 else set()
        )

        reverse = ("A" if kind == "B" else "B", i, j)
        assert close(width, keep_product=lambda block: block != reverse) == full
        assert close(width, seeds=(*SEEDS, cut), keep_product=keep) == full
        rescue_sets = [pulses[n + 1:n + 2], pulses[n + 1:n + 4], pulses[n + 1:n + 4:2]]
        for supplied in rescue_sets:
            extra_seeds = tuple(("V", x, 0) for x in supplied)
            repaired = close(width, seeds=(*SEEDS, *extra_seeds), keep_product=keep)
            assert pulse_indices(first_blocks(repaired)) == pulses[:n + 1] + supplied
            assert all(block not in repaired for block in selected[n:])
        checked_cuts.append(i)

    off_branch = ("B", 2, 8)
    descendants = {off_branch}
    for child, parent in parents.items():
        if parent in descendants:
            descendants.add(child)
    reduced_first = first_blocks(close(width, keep_product=lambda block: block != off_branch))
    assert pulse_indices(reduced_first) == pulses
    assert full_first - reduced_first == descendants
    assert not reduced_first - full_first

    selected_set = set(selected)
    only_selected = first_blocks(close(width, keep_product=selected_set.__contains__))
    assert pulse_indices(only_selected) == pulses
    assert {block for block in only_selected if block[0] in PRODUCTS} == {
        ("A", 1, 5), *selected
    }

    for kind in sorted(PRODUCTS):
        terminal = next(x for t, x, _ in selected if t == kind and x >= 5)
        kept = close(width, keep_product=lambda block: block[0] != kind or block[1] < 5)
        assert pulse_indices(first_blocks(kept)) == list(takewhile(lambda x: x <= terminal, pulses))

    dense = DIRECTIONS | {"G0": (1, 5), "G1": (1, 7)}
    dense_full = close(width, advances=dense)
    assert {block for block in dense_full if block[0] in {"A", "B", "V"}} == {
        block for block in full if block[0] in {"A", "B", "V"}
    }

    equal = DIRECTIONS | {
        "H": (1, 6), "G0": (2, 12), "G1": (2, 12), "R0": (1, 2), "R1": (1, -1),
    }
    equal_seeds = (("H", 1, 1), *SEEDS[1:])
    equal_full = close(width, advances=equal, seeds=equal_seeds)
    equal_first = first_blocks(equal_full, equal)
    assert {block for block in equal_first if block[0] == "V"} == {
        ("V", 1, 0), *(("V", i, 6 * i - 5) for i in range(2, width))
    }
    assert ("B", 2, 8) in equal_first and ("B", 3, 17) in equal_full
    assert ("B", 3, 17) not in equal_first
    equal_cut = close(
        width, advances=equal, seeds=equal_seeds,
        keep_product=lambda block: block != ("B", 3, 17),
    )
    assert equal_cut == equal_full

    return {
        "restriction": {"i_below": width, "j_below": 9 * width + 3},
        "pulses": pulses,
        "full_first_blocks": len(full_first),
        "selected_cut_indices_with_reverse_and_repair_controls": checked_cuts,
        "off_branch_first_blocks_lost": len(descendants),
        "only_selected_product_instances_keep_all_pulses": True,
        "both_late_kind_cut_controls_pass": True,
        "primitive_guide_variant_agrees_on_A_B_V": True,
        "equal_gap_v_first_blocks": width - 1,
        "equal_gap_selected_cut_preserves_all_made_blocks": True,
    }


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("width", type=int, nargs="+", help="exclusive upper bound on i (at least 33)")
    args = parser.parse_args()
    if min(args.width) < 33:
        parser.error("width must be at least 33 for the late-cut controls")
    print(json.dumps([check(width) for width in args.width], indent=2))
