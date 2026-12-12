"""Check the two tensor descriptions directly from the literal missing lists."""
import argparse
import json
from collections import Counter
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "exterior" / "results.json"


def tables():
    by_entrance = {}
    cases = json.loads(SOURCE.read_text())
    for case in cases:
        parity = case["entrance"]
        words = tuple(sorted(case["words_missing_at_setting"]))
        assert len(set(words)) == len(words) == 13 + parity
        assert all(len(word) == 6 and set(word) <= {"0", "1"} for word in words)
        assert by_entrance.setdefault(parity, words) == words
    assert len(cases) == 6 and set(by_entrance) == {0, 1}
    return by_entrance


# Images of the four basis vectors. The transformation is its own inverse.
SWAP = {"00": {"01": 1, "10": 1}, "01": {"00": 1, "10": -1},
        "10": {"10": 1}, "11": {"11": 1}}


def transform(indicator, start):
    out = Counter()
    for word, value in indicator.items():
        for new, sign in SWAP[word[start:start + 2]].items():
            out[word[:start] + new + word[start + 2:]] += value * sign
    return {key: value for key, value in out.items() if value}


def rank(words, left, right):
    # Index by assignments, including zero rows and columns. Use only exact
    # integer row operations invertible over the rationals.
    rows = [[0] * (1 << len(right)) for _ in range(1 << len(left))]
    for word in words:
        row, col = (int("".join(word[i] for i in side), 2) for side in (left, right))
        rows[row][col] = 1
    r = 0
    for c in range(len(rows[0])):
        pivot = next((j for j in range(r, len(rows)) if rows[j][c]), None)
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        for j in range(r + 1, len(rows)):
            if rows[j][c]:
                rows[j] = [rows[r][c] * a - rows[j][c] * b
                           for a, b in zip(rows[j], rows[r])]
        r += 1
    return r


def compare(pilot):
    data = tables()
    for pair in SWAP:
        assert transform(transform({pair: 1}, 0), 0) == {pair: 1}
    for entrance, words in data.items():
        for start in (0, 2, 4):
            assert transform(Counter(words), start) == Counter(data[1 - entrance])
    cuts = []
    # Always put the sixth name on the right to count each division once.
    for mask in ([21] if pilot else range(1, 32)):
        left = [i for i in range(6) if mask & (1 << i)]
        right = [i for i in range(6) if i not in left]
        ranks = [rank(data[q], left, right) for q in (0, 1)]
        split_all = all((i in left) != (i + 1 in left) for i in (0, 2, 4))
        if split_all:
            assert ranks == [5, 8]
        else:
            assert ranks[0] == ranks[1]
        cuts.append({"left": [i + 1 for i in left], "right": [i + 1 for i in right],
                     "ranks_13_then_14": ranks})
    unequal = sum(a != b for a, b in (c["ranks_13_then_14"] for c in cuts))
    assert unequal == (1 if pilot else 4)
    return {"grouped_swaps_checked_both_ways": 3, "unequal": unequal, "splits": cuts}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(compare(parser.parse_args().pilot), indent=2))
