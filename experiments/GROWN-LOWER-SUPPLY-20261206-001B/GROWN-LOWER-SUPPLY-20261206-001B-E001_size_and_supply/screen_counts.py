"""Count exact role spellings after collapsing structurally identical comparisons."""

from array import array
from collections import Counter, defaultdict
from functools import lru_cache
from math import comb


def union_of(masks, keys):
    result = 0
    for key in keys:
        result |= masks[key]
    return result


def public_counts(common, aliases, counts):
    # A signature carries every datum used by the structural test in one
    # public group. The multiplicity keeps each physical alias in its counts.
    signatures = [(bit, family, names, cuts, weight)
                  for bit, rows in enumerate(aliases) for (family, names, cuts), weight in rows.items()]
    width = (len(signatures) + 7) // 8
    masks = defaultdict(lambda: bytearray(width))
    by_family = Counter()
    for index, (bit, family, names, cuts, weight) in enumerate(signatures):
        position, offset = divmod(index, 8)
        flag = 1 << offset
        for key in (("sign", bit), ("family", family), *(("name", v) for v in names if v != common),
                    *(("cut", i) for i in cuts), *(("mass", j) for j in range(weight.bit_length()) if weight >> j & 1)):
            masks[key][position] |= flag
        by_family[bit, family] += weight
    masks = defaultdict(int, {key: int.from_bytes(value, "little") for key, value in masks.items()})
    upper = masks["sign", 1]
    remaining = [masks["sign", 0], upper]
    c_members = masks["family", "C"]
    planes = tuple(masks["mass", j] for j in range(max((row[-1] for row in signatures), default=0).bit_length()))
    cache_size = max(1, min(4096, (8 << 20) // max(1, width)))

    def weighted(roster):
        if len(planes) <= 1:
            return roster.bit_count()
        return sum((roster & plane).bit_count() << j for j, plane in enumerate(planes))

    @lru_cache(maxsize=cache_size)
    def old_names(names):
        return union_of(masks, (("name", name) for name in names if name != common))

    @lru_cache(maxsize=cache_size)
    def old_cuts(cuts):
        return union_of(masks, (("cut", cut) for cut in cuts))

    for bit in (0, 1):
        a, c = (by_family[bit, family] for family in ("A", "C"))
        for family, amount in (("AA", comb(a, 2)), ("AC", a*c), ("CC", comb(c, 2)), ("", comb(a+c, 2))):
            counts[(family + "_" if family else "") + "public_group_comparisons"] += amount
    counts["opposite_relative_public_group_comparisons"] += (
        (by_family[0, "A"] + by_family[0, "C"]) * (by_family[1, "A"] + by_family[1, "C"]))

    def tally(prefix, family, weight, measured, allowed):
        m = weight * weighted(measured)
        allowed &= measured
        a = weight * weighted(allowed)
        c = weight * weighted(allowed & c_members)
        counts[prefix + "sole_shared_measured_public"] += m
        counts[prefix + "raw_eight_distinct"] += a
        counts[prefix + ("AC" if family == "A" else "CC") + "_raw_eight_distinct"] += c
        counts[prefix + ("AA" if family == "A" else "AC") + "_raw_eight_distinct"] += a-c

    for index, (bit, family, names, cuts, weight) in enumerate(signatures):
        remaining[bit] ^= 1 << index
        share_only_common = ~old_names(names)
        distinct_causes = ~old_cuts(cuts)
        tally("", family, weight, remaining[bit] & share_only_common, distinct_causes)
        if bit == 0 and upper:
            tally("opposite_relative_", family, weight, upper & share_only_common, distinct_causes)


def structural_counts(parents, variants, counts):
    public = defaultdict(lambda: array("I"))
    for index, variant in enumerate(variants):
        if variant.held_output != 0:
            raise ValueError("A normalized parent must export zero")
        parent = parents[variant.parent]
        for name, digit in variant.pins:
            if name in parent.public:
                public[name, digit].append(index)

    def signatures(indices):
        for i in indices:
            variant = variants[i]
            yield variant.family, variant.names, tuple(sorted(parents[variant.parent].cuts))

    for name in sorted({name for name, _ in public}):
        aliases = [Counter(signatures(public.pop((name, sign), ()))) for sign in (0, 1)]
        public_counts(name, aliases, counts)
    for prefix in ("", "opposite_relative_"):
        counts[prefix + "wrong_measured_overlap"] = counts[prefix + "public_group_comparisons"] - counts[prefix + "sole_shared_measured_public"]
    counts["reused_lower_cause"] = counts["sole_shared_measured_public"] - counts["raw_eight_distinct"]
    counts["opposite_relative_direct_closing_polarity_mismatch"] = counts["opposite_relative_sole_shared_measured_public"]
