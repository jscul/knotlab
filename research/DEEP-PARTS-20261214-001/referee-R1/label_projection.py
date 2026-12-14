"""Extra test on a local missing-word predicate, with two common labels.

Forget the block's replay-only names, then test if the resulting predicate
on common names is a product across the two labels. This projects the
predicate itself. It does not project the physical allowed states.
"""

from law import BDD
from collections import defaultdict


def literal_label_counts(block, small, big):
    """Direct count for the layouts seen here, enumerating the smaller label.

    The larger label owns whole groups. At most six physical names remain,
    including every replay-only name. Enumerate all of those letters.
    """
    small = sorted(small)
    visible = set(small) | big
    minor = small + sorted(set(block.names) - visible)
    if len(minor) > 6:
        raise ValueError("literal control supports these four small remainders")
    large_bits = []
    minor_groups = []
    for i, group in enumerate(block.groups):
        if set(group) <= big:
            size = len(group)
            multiplicities = (1, 1) if size == 1 else tuple(
                sum(1 for w in range(1, (1 << size) - 1) if w.bit_count() % 2 == p)
                for p in (0, 1))
            large_bits.append((1 << i, multiplicities))
        else:
            if set(group) & big:
                raise ValueError("the larger label must own whole groups in this control")
            minor_groups.append((1 << i, tuple(minor.index(n) for n in group)))

    expansions = defaultdict(int)
    for word in range(1 << len(minor)):
        compressed = 0
        for bit, indices in minor_groups:
            ones = sum(word >> i & 1 for i in indices)
            if len(indices) > 1 and ones in (0, len(indices)):
                break
            if ones % 2:
                compressed |= bit
        else:
            visible_word = word & ((1 << len(small)) - 1)
            expansions[compressed] |= 1 << visible_word

    large_mask = sum(bit for bit, _ in large_bits)
    permitted = defaultdict(int)
    for row in block.words:
        permitted[row & large_mask] |= expansions[row & ~large_mask]
    small_union = large_n = both_n = 0
    for pattern, available in permitted.items():
        if not available:
            continue
        multiplicity = 1
        for bit, counts in large_bits:
            multiplicity *= counts[int(bool(pattern & bit))]
        small_union |= available
        large_n += multiplicity
        both_n += multiplicity * available.bit_count()
    return both_n, large_n * small_union.bit_count()


def label_projection(block, labels):
    visible = tuple(n for n in block.names if n in labels)
    hidden = set(block.names) - set(visible)
    by_label = {}
    for name in visible:
        by_label.setdefault(labels[name], set()).add(name)
    if len(by_label) != 2:
        raise ValueError("two common labels required")
    left, right = by_label.values()
    projected = BDD.forget(block.physical_root(), hidden)
    left_relation = BDD.forget(projected, right)
    right_relation = BDD.forget(projected, left)
    independent = BDD.and_(left_relation, right_relation)

    def count(root, names):
        return sum(BDD.parity_counts(root, dict.fromkeys(names, (1, 1))))

    n = count(projected, visible)
    product_n = count(left_relation, left) * count(right_relation, right)
    assert (n == product_n) == (independent == projected)
    assert (n, product_n) == literal_label_counts(block, *sorted((left, right), key=len))
    return dict(width=len(block.names), replay_only=sorted(hidden),
                common_counts=sorted(map(len, by_label.values())),
                projected_block_words=n, product_of_label_counts=product_n,
                projected_block_is_product=(independent == projected))


if __name__ == "__main__":
    import json
    from replay import CASES, load_case, replay_state

    result = {}
    for case in CASES:
        rows, watch = load_case(case)
        state = replay_state(rows, watch, None if len(rows) == 83 else 240)
        common = {n: label for n, label in state.live_labels.items() if n in state.replayed.owner}
        checks = []
        for part in state.replayed.live.values():
            for block in part.blocks:
                if len({common[n] for n in block.names if n in common}) == 2:
                    checks.append(label_projection(block, common))
        result[case] = checks
    print(json.dumps(result, indent=2))
