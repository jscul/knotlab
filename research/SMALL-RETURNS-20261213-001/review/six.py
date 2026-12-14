"""Literal two-completion and surviving-meeting checks on all seven six-name forms."""

from collections import Counter
from itertools import combinations
from pathlib import Path
import sys

reduced = Path(__file__).resolve().parents[2] / "TWO-COUNTS-20261212-001" / "reduced"
sys.path.insert(0, str(reduced))
from test import all_shapes, missing


def can_meet(words, first, second):
    change = (1 << first) | (1 << second)
    return any(word ^ change in words for word in words)


def classify(words, first, second):
    survivors = [name for name in range(6) if name not in (first, second)]
    after = set()
    for tail in range(16):
        base = sum(((tail >> i) & 1) << name for i, name in enumerate(survivors))
        for receipt in range(1, 63):
            old_sum = 1 ^ (receipt.bit_count() % 2)
            one = base | (old_sum << first)
            other = base | ((1 ^ old_sum) << first) | (1 << second)
            if one in words and other in words:
                after.add(tail | (receipt << 4))
    assert after
    lost = any(not can_meet(after, i, j) for i, j in combinations(range(4), 2))
    outside = [survivors[i] for i in range(4) if not can_meet(after, i, 4)]
    admits_equal = False
    if len(outside) == 2:
        mask = sum(1 << name for name in outside)
        admits_equal = any(word & mask == 0 and word ^ mask in words for word in words)
    return lost, len(outside), admits_equal


for shape in all_shapes(6):
    mask = missing(shape, range(6))
    words = {word for word in range(64) if mask >> word & 1}
    pairs = list(combinations(range(6), 2))
    assert all(can_meet(words, i, j) for i, j in pairs)
    counts = Counter(classify(words, i, j) for i, j in pairs)
    print(shape, sorted(counts.items()))
