"""Independent products and mixed-word test for the eight-name study.

Each row is an integer. Its bit i is the value of variable i. Variables are
single names (integers) or mixed groups (tuples of at least three names). A
group contributes its parity bit to a compressed row. No study code is used.
"""

from functools import lru_cache
from itertools import combinations, combinations_with_replacement, product
from math import prod


def _bits(mask):
    while mask:
        lowest = mask & -mask
        yield lowest
        mask ^= lowest


def _factor(rows, scope):
    if scope.bit_count() < 2:
        return (scope,) if scope else ()

    all_ones, any_ones = scope, 0
    for row in rows:
        all_ones &= row
        any_ones |= row
    varying = (any_ones ^ all_ones) & scope
    factors = list(_bits(scope ^ varying))
    if varying.bit_count() < 2:
        if varying:
            factors.append(varying)
        return tuple(factors)

    pivot = varying & -varying
    left, right = [], []
    for row in rows:
        (right if row & pivot else left).append(row)
    small, large = (left, right) if len(left) <= len(right) else (right, left)
    tail = varying ^ pivot
    remaining = varying
    for candidate in _factor(small, tail):
        # Every global prime away from the pivot survives unchanged in both
        # fibers. It is therefore a prime of the smaller fiber. Test whether
        # the larger fiber has this very same factor with independent rest.
        projected = {row & candidate for row in small}
        size = len(projected)
        if len(large) % size:
            continue
        if {row & candidate for row in large} != projected:
            continue
        others = tail ^ candidate
        if len({row & others for row in large}) * size == len(large):
            factors.append(candidate)
            remaining ^= candidate
    factors.append(remaining)
    return tuple(factors)


def factor_masks(words, n):
    """Return the unique finest Cartesian coordinate factors of a nonempty relation.

    If two coordinate cuts let rows be spliced, applying the two splices in
    succession splices their intersection. Thus all product partitions have
    a finest common refinement. Each global prime away from the pivot is a
    prime in either pivot fiber. Conversely, any identical prime of both
    fibers factors out of their union. After removing all such factors, the
    residual is the single prime containing the pivot. The recursive row
    count at least halves on each nonconstant pivot. With hash sets this
    takes O(n * len(rows)) expected integer operations on the explicit table.
    """
    if n < 0:
        raise ValueError("negative arity")
    rows = words if isinstance(words, (set, frozenset)) else set(words)
    if not rows or min(rows) < 0 or max(rows).bit_length() > n:
        raise ValueError("empty relation or row outside the declared bits")
    return tuple(sorted(_factor(rows, (1 << n) - 1)))


def _mixed_count(n, parity):
    """Number of mixed n-name words of this parity, n >= 1."""
    return (1 << (n - 1)) - int(parity == 0) - int(parity == n % 2)


def _factor_summary(sizes, projected, mask):
    # projected contains distinct integer rows in their original bit positions.
    columns = [bit.bit_length() - 1 for bit in _bits(mask)]
    width = sum(sizes[i] for i in columns)
    groups = [i for i in columns if sizes[i] > 1]
    parities = sorted({row.bit_count() % 2 for row in projected})
    if groups:
        # Each lifted word is mixed. Cardinalities therefore decide equality
        # with all mixed words of the observed parities.
        counts = [(1 << i, _mixed_count(sizes[i], 0), _mixed_count(sizes[i], 1))
                  for i in groups]
        actual = 0
        for row in projected:
            multiplicity = 1
            for bit, even, odd in counts:
                multiplicity *= odd if row & bit else even
            actual += multiplicity
        mixed = actual == sum(_mixed_count(width, parity) for parity in parities)
    else:
        actual = len(projected)
        mixed = (0 not in projected and mask not in projected
                 and actual == sum(_mixed_count(width, parity) for parity in parities))
    return {"mask": mask, "width": width, "variables": len(columns),
            "rows": len(projected), "parities": parities, "named_rows": actual,
            "mixed": mixed, "joint": width > 1 and not mixed}


@lru_cache(maxsize=512)
def _small_audit(sizes, words):
    return _audit(sizes, words)


def _audit(sizes, words):
    masks = factor_masks(words, len(sizes))
    details = [_factor_summary(sizes, {row & mask for row in words}, mask)
               for mask in masks]
    width = sum(sizes)
    represented = len(sizes) > 1
    if represented and width == len(sizes):
        available = {row.bit_count() % 2 for row in words}
        represented = (0 in words or (1 << width) - 1 in words
                       or len(words) != sum(_mixed_count(width, p) for p in available))
    return {"prime_masks": masks, "factors": details, "stored_joint": represented,
            "joint_count": sum(f["joint"] for f in details)}


def audit_block(variables, words):
    """Compare the study's representation rule with exact factors on the names.

    The factor masks index the supplied variables. The result is read-only to
    callers because equal small relations share a cached result.
    """
    sizes = tuple(1 if isinstance(v, int) else len(v) for v in variables)
    if not sizes or any(not isinstance(v, int) and len(v) < 3 for v in variables):
        raise ValueError("expected single names or mixed groups of at least three")
    words = words if isinstance(words, frozenset) else frozenset(words)
    if len(words) <= 256:
        return _small_audit(sizes, words)
    return _audit(sizes, words)


def _brute_masks(words, n):
    """Independent oracle: intersect *all* partitions surviving direct splices."""
    full = (1 << n) - 1
    partition = [full] if n else []
    for mask in range(1, full, 2):
        rest = full ^ mask
        left = {row & mask for row in words}
        right = {row & rest for row in words}
        if any(a | b not in words for a in left for b in right):
            continue
        partition = [piece for item in partition for piece in (item & mask, item & rest)
                     if piece]
    return tuple(sorted(partition))


def _lift(sizes, words):
    # Enumerate on *names*, independently of the multiplicity calculation.
    masks, offset = [], 0
    for size in sizes:
        masks.append(((1 << size) - 1) << offset)
        offset += size
    named = set()
    for row in range(1 << offset):
        if any((row & mask) in (0, mask) for size, mask in zip(sizes, masks) if size > 1):
            continue
        encoded = sum(((row & mask).bit_count() % 2) << i for i, mask in enumerate(masks))
        if encoded in words:
            named.add(row)
    return masks, named


def _literal_controls(sizes):
    n = len(sizes)
    width = sum(sizes)
    variables = []
    start = 1
    for size in sizes:
        variables.append(start if size == 1 else tuple(range(start, start + size)))
        start += size
    count = disagreements = 0
    for encoding in range(1, 1 << (1 << n)):
        rows = {row for row in range(1 << n) if encoding & (1 << row)}
        answer = audit_block(variables, rows)
        name_masks, named = _lift(sizes, rows)
        physical_factors = _brute_masks(named, width)
        lifted_factors = []
        for factor in answer["factors"]:
            scope = sum(mask for i, mask in enumerate(name_masks) if factor["mask"] & (1 << i))
            projected = {row & scope for row in named}
            parities = {row.bit_count() % 2 for row in projected}
            target = {row for row in range(1 << width) if row & ~scope == 0
                      and row not in (0, scope) and row.bit_count() % 2 in parities}
            assert len(projected) == factor["named_rows"]
            assert (projected == target) == factor["mixed"]
            lifted_factors.append(scope)
        assert tuple(sorted(lifted_factors)) == physical_factors
        count += 1
        if len(lifted_factors) == 1 and answer["stored_joint"] != bool(answer["joint_count"]):
            disagreements += 1
    return {"group_sizes": sizes, "relations_checked": count,
            "prime_relations_with_grouping_dependent_plain_label": disagreements}


def named_dependency_witness(groups, words, weight=2):
    """Certify dependence directly on individual names by exact weighted counts.

    Give every zero letter weight one and every one letter weight t. Under a
    Cartesian product of named factors these weights still factor. Therefore
    Z * Z_ij != Z_i * Z_j proves that i,j are in a common factor. A connected
    list of such pairs certifies irreducibility. Failure to connect is silent.
    """
    if weight < 1:
        raise ValueError("need positive product weights")
    n = len(groups)
    local = []
    for group in groups:
        # Enumerate every local word. Members of this one group are symmetric.
        full = (1 << len(group)) - 1
        counts = [[0, 0, 0], [0, 0, 0]]
        for word in range(full + 1):
            if len(group) > 1 and word in (0, full):
                continue
            ones = word.bit_count()
            amount = weight ** ones
            count = counts[ones % 2]
            count[0] += amount
            if word & 1:
                count[1] += amount
            if word & 3 == 3:
                count[2] += amount
        local.append(counts)
    total = 0
    first = [0] * n
    second = [[0] * n for _ in range(n)]
    for row in words:
        pieces = [choices[(row >> i) & 1] for i, choices in enumerate(local)]
        weight_row = prod(p[0] for p in pieces)
        total += weight_row
        for i, (size, one, two) in enumerate(pieces):
            one_forced = weight_row // size * one
            first[i] += one_forced
            second[i][i] += weight_row // size * two
            for j in range(i + 1, n):
                second[i][j] += one_forced // pieces[j][0] * pieces[j][1]

    parents = {name: name for group in groups for name in group}

    def root(name):
        while parents[name] != name:
            parents[name] = parents[parents[name]]
            name = parents[name]
        return name

    spans = []
    for i, j in combinations_with_replacement(range(n), 2):
        if (i == j and len(groups[i]) < 2) or total * second[i][j] == first[i] * first[j]:
            continue
        pairs = combinations(groups[i], 2) if i == j else product(groups[i], groups[j])
        joined = []
        for a, b in pairs:
            p, q = root(a), root(b)
            if p != q:
                parents[p] = q
                joined.append((a, b))
        if joined:
            spans.append({"groups": (i, j), "Z_ij": second[i][j], "name_pairs": joined})
    components = {}
    for name in parents:
        components.setdefault(root(name), []).append(name)
    return {"one_letter_weight": weight, "name_groups": groups, "Z": total, "Z_i": first,
            "certified_same_factor_sizes": sorted(map(len, components.values())),
            "witnesses": spans}


def _wide_prefix(seed, births):
    # The referee's regenerated draw supplies the input state. Its factor
    # method does not supply any of the named dependency witnesses.
    from hashlib import sha256
    from time import perf_counter
    from draw import Sample, record_step
    from law import BDD

    start = perf_counter()
    sample = Sample(seed, "name", record_step)
    for birth in range(1, births + 1):
        sample.birth(birth)
    block, part = max(((b, p) for p in sample.parts.values() for b in p.blocks
                       if len(b.groups) > 1), key=lambda pair: len(pair[0].names))
    words = sorted(block.words)
    row_bytes = (len(block.groups) + 7) // 8
    digest = sha256(b"".join(word.to_bytes(row_bytes, "little") for word in words)).hexdigest()
    witness = named_dependency_witness(block.groups, words)
    # Independently count the individual-letter conditions in a literal
    # decision diagram. This checks every actual pair used in the certificate,
    # including the claimed equalities among names within a mixed group.
    physical = block.physical_root()
    weights = dict.fromkeys(block.names, (1, witness["one_letter_weight"]))

    def physical_total(required):
        conditioned = physical
        for name in required:
            conditioned = BDD.and_(conditioned, BDD.bit(name))
        return sum(BDD.parity_counts(conditioned, weights))

    assert physical_total(()) == witness["Z"]
    counts_checked = 1
    for i, group in enumerate(block.groups):
        for name in group:
            assert physical_total((name,)) == witness["Z_i"][i]
            counts_checked += 1
    for span in witness["witnesses"]:
        i, j = span["groups"]
        for a, b in span["name_pairs"]:
            actual = physical_total((a, b))
            assert actual == span["Z_ij"]
            assert witness["Z"] * actual != witness["Z_i"][i] * witness["Z_i"][j]
            counts_checked += 1
    return {"seed": seed, "births": births, "drawing": "uniform name, uniform other name of its part",
            "parts": len(sample.parts), "part_size": len(part.names), "part_parity": part.parity,
            "block_width": len(block.names), "block_variables": len(block.groups),
            "block_rows": len(words), "ordered_little_endian_rows_sha256": digest,
            "paid_pairs_sha256": sample.paid.hexdigest(), "physical_certificate": witness,
            "matched_counts_on_literal_decision_diagram": counts_checked,
            "elapsed_seconds": round(perf_counter() - start, 3)}


def _controls():
    total = 0
    for n in range(5):
        for encoding in range(1, 1 << (1 << n)):
            rows = {row for row in range(1 << n) if encoding & (1 << row)}
            assert factor_masks(rows, n) == _brute_masks(rows, n)
            total += 1
    lifts = [_literal_controls(sizes) for sizes in
             ((3, 1), (4, 1), (5, 1), (3, 3), (3, 1, 1), (4, 1, 1), (3, 3, 1))]

    n = 12
    full = (1 << n) - 1
    left = sum(1 << j for j in range(0, n, 2))
    right = full ^ left
    rows = {row for row in range(1 << n)
            if (row & left).bit_count() % 2 == (row & right).bit_count() % 2 == 0}
    intact = factor_masks(rows, n)
    assert intact == tuple(sorted((left, right))) == _brute_masks(rows, n)
    groups = tuple((i,) for i in range(n))
    intact_components = named_dependency_witness(groups, rows)["certified_same_factor_sizes"]
    assert intact_components == [6, 6]
    rows.remove(0)
    damaged = factor_masks(rows, n)
    assert damaged == (full,) == _brute_masks(rows, n)
    damaged_components = named_dependency_witness(groups, rows)["certified_same_factor_sizes"]
    assert damaged_components == [12]
    odd_group = audit_block(((1, 2, 3), 4), (0, 3))
    literal = audit_block((1, 2, 3, 4), (3, 5, 6, 9, 10, 12))
    assert odd_group["stored_joint"] and not literal["stored_joint"]
    assert odd_group["joint_count"] == literal["joint_count"] == 0
    paid_pair = {word for word in range(64) if word.bit_count() in (2, 4)}
    odd_five = audit_block(((1, 2, 3, 4, 5), 6), (0, 3))
    literal_six = audit_block(tuple(range(1, 7)), paid_pair)
    assert _lift((5, 1), {0, 3})[1] == paid_pair
    assert odd_five["stored_joint"] and not literal_six["stored_joint"]
    assert odd_five["joint_count"] == literal_six["joint_count"] == 0
    return {"all_nonempty_tables_through_four_bits": total,
            "literal_mixed_group_controls": lifts,
            "interleaved_product_12_bits": {"factor_masks": intact,
                                             "after_one_row_removed": damaged,
                                             "weighted_witness_sizes_before": intact_components,
                                             "weighted_witness_sizes_after": damaged_components},
            "same_mixed_even_four_names": {"grouped": odd_group, "literal": literal},
            "redeemed_pair_mixed_even_six": {"grouped": odd_five, "literal": literal_six}}


if __name__ == "__main__":
    import argparse
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wide-prefix", nargs=2, metavar=("SEED", "BIRTHS"), type=int)
    args = parser.parse_args()
    result = _wide_prefix(*args.wide_prefix) if args.wide_prefix else _controls()
    print(json.dumps(result, indent=2))
