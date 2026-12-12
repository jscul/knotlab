"""Count physical edge-bit assignments on the matched eight-holder presentations."""

import argparse
import json
from collections import Counter, deque
from itertools import combinations
from pathlib import Path
import sys


STUDIES = Path(__file__).resolve().parents[2]
PREVIOUS = STUDIES / "COLOURED-COUNTS-20261211-001" / "controls"
sys.path.insert(0, str(PREVIOUS))
import incidence as inc


def three_insertions():
    graph = inc.seed(4)
    for other in (1, 2, 3):
        cut = {0, other}
        graph = inc.checked_insert(graph, set(range(4)) - cut, {color: 0 for color in cut})
    return graph


def joined_squares_quotient():
    # A tetrahedron uses consecutive vertices i,i+1 and j,j+1 on the two
    # squares. The half turn adds two to both indices.
    def representative(i, j):
        i %= 4
        return 4 * (i % 2) + (j - 2 * (i // 2)) % 4

    rows = []
    for color in range(4):
        neighbors = []
        for i in range(2):
            for j in range(4):
                if color < 2:
                    step = 1 if color == i % 2 else -1
                    neighbors.append(representative(i + step, j))
                else:
                    step = 1 if color - 2 == j % 2 else -1
                    neighbors.append(representative(i, j + step))
        rows.append(tuple(neighbors))
    return tuple(rows)


def odd_closed_walk(graph):
    # A shortest walk back to holder zero with odd length witnesses the
    # orientability check even if the presentation has parallel matches.
    start = (0, 0)
    pending = deque([start])
    predecessor = {start: None}
    while pending:
        here = pending.popleft()
        if here == (0, 1):
            walk = []
            while here is not None:
                walk.append(here[0])
                here = predecessor[here]
            return list(reversed(walk))
        for matching in graph:
            other = (matching[here[0]], 1 - here[1])
            if other not in predecessor:
                predecessor[other] = here
                pending.append(other)
    return None


def read(graph):
    assert inc.valid(graph) and len(inc.components(graph, range(4))) == 1
    holders = len(graph[0])
    names = inc.physical_names(graph)
    words = [0] * holders
    support = [Counter() for _ in words]
    chosen_pair = Counter()
    half_weight = Counter()
    for step in range(1 << len(names)):
        if step:
            # Consecutive assignments in binary reflected Gray order differ
            # at the index of the least significant bit of the step number.
            color, first, second = names[(step & -step).bit_length() - 1]
            words[first] ^= 1 << color
            words[second] ^= 1 << color
        if any(word.bit_count() % 2 for word in words):
            continue
        for local, word in zip(support, words):
            local[word] += 1
        chosen_pair[sum((word & 3) == 3 for word in words) % 2] += 1
        half_weight[sum(word.bit_count() // 2 for word in words) % 2] += 1

    even = {word for word in range(16) if word.bit_count() % 2 == 0}
    assert all(set(local) == even and set(local.values()) == {1 << (holders - 2)} for local in support)
    counts = inc.color_counts(graph)
    vertices = [counts[15 ^ (1 << i)] for i in range(4)]
    pairs = [counts[(1 << i) | (1 << j)] for i, j in combinations(range(4), 2)]
    betti = inc.betti(graph, 2)
    links = inc.closed_checks(graph)
    assert all(chi == 2 and orientable for _, _, chi, orientable in links)
    signed = chosen_pair[0] - chosen_pair[1]
    factor = 1 << (holders // 2 + pairs[0] + vertices[0] + vertices[1] - 1)
    assert signed == factor * (1 << betti[1])
    walk = odd_closed_walk(graph)
    assert (walk is None) == inc.bipartite(graph)
    assert half_weight[0] - half_weight[1] == (sum(chosen_pair.values()) if walk is None else 0)
    assert sum(pairs) == holders + sum(vertices)
    assert holders >= 6 * betti[1] + 2 * sum(vertices) - 6
    return {
        "color_matchings": graph,
        "component_counts_by_color_mask": counts,
        "corner_counts_by_color": vertices,
        "two_color_counts_01_02_03_12_13_23": pairs,
        "vertex_link_euler_characteristics": [chi for _, _, chi, _ in links],
        "betti_mod_two": betti,
        "odd_closed_walk_if_any": walk,
        "unsigned": sum(chosen_pair.values()),
        "pair_sign_positive_and_negative": [chosen_pair[0], chosen_pair[1]],
        "pair_signed_sum": signed,
        "residue_normalizer": factor,
        "pair_signed_quotient": signed // factor,
        "half_weight_positive_and_negative": [half_weight[0], half_weight[1]],
        "half_weight_signed_sum": half_weight[0] - half_weight[1],
        "extensions_per_even_word_at_every_holder": 1 << (holders - 2),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot:
        output = {"two_holder_pilot": read(inc.seed(4))}
    else:
        archived = json.loads((PREVIOUS / "results.json").read_text())
        comparator = archived["normalization_and_ternary"]["aligned_presentations"]["nonorientable_nonzero_betti"]
        output = {
            "three_insertions": read(three_insertions()),
            "joined_squares_quotient": read(joined_squares_quotient()),
            "nonorientable_eight_holder": read(comparator["color_mates"]),
        }
        a, b, c = output.values()
        assert a["component_counts_by_color_mask"] == b["component_counts_by_color_mask"] == c["component_counts_by_color_mask"]
        assert [r["pair_signed_sum"] for r in output.values()] == [128, 256, 256]
        assert [r["half_weight_signed_sum"] for r in output.values()] == [512, 512, 0]
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
