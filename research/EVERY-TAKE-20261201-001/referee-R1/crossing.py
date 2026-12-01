"""Exact compatible crossing families on one supplied inventory of strict triples."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations, product


GROUP_ORDERS = tuple(permutations(range(3)))
# A majority-zero group has either no one, or one one in one of its three slots.
ZERO_WORDS = tuple(product((-1, 0, 1, 2), repeat=3))
ALL_ZERO_WORDS = (1 << len(ZERO_WORDS)) - 1


def zero_survivors(slots):
    survivors = 0
    for i, unique_ones in enumerate(ZERO_WORDS):
        values = [one == slot for one, slot in zip(unique_ones, slots)]
        if any(values) and not all(values):
            survivors |= 1 << i
    return survivors


LAW_ALLOWS = {slots: zero_survivors(slots) for slots in product(range(3), repeat=3)}


@lru_cache(maxsize=1)
def smallest_binding_size():
    """Certify that no family of at most three crossings excludes upper 000."""
    masks = tuple(LAW_ALLOWS.values())
    for size in range(1, 5):
        for chosen in combinations(masks, size):
            surviving = ALL_ZERO_WORDS
            for mask in chosen:
                surviving &= mask
            if surviving == 0:
                return size
    raise AssertionError("The four-crossing control should bind.")


def bit_indices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask -= bit


def extend_placement(groups, triple):
    """Add the triple in each order consistent with its already placed blocks."""
    for order in GROUP_ORDERS:
        trial = []
        for index, block in enumerate(triple):
            group_index = order[index]
            group = groups[group_index]
            if block in group:
                trial.append((group_index, group))
            elif len(group) < 3 and all(block not in other for other in groups):
                trial.append((group_index, group + (block,)))
            else:
                break
        if len(trial) == 3:
            yield tuple(group for _, group in sorted(trial))


def placement_binds(groups, chosen):
    positions = {b: (g, s) for g, group in enumerate(groups) for s, b in enumerate(group)}
    surviving = ALL_ZERO_WORDS
    for triple in chosen:
        slots = tuple(s for _, s in sorted(positions[b] for b in triple))
        surviving &= LAW_ALLOWS[slots]
    return not surviving


def sign_pair_opportunities(seeds, inventory, blocks):
    """Count ways to combine two signs with raw-disjoint focal blocks."""
    blocks_in_seed = []
    using_block, using_raw, with_focus = defaultdict(int), defaultdict(int), defaultdict(int)
    for s, (i, j, shared) in enumerate(seeds):
        used = set(inventory[i]) | set(inventory[j])
        blocks_in_seed.append(used)
        flag = 1 << s
        with_focus[shared] |= flag
        for b in used:
            using_block[b] |= flag
            for x in blocks[b]:
                using_raw[x] |= flag
    admissible_focus = {
        focal: sum(flags for b, flags in with_focus.items() if set(blocks[b]).isdisjoint(blocks[focal]))
        for focal in with_focus
    }
    bad_for = {}
    for block, members in using_block.items():
        x, y, z = blocks[block]
        bad_for[block] = (using_raw[x] | using_raw[y] | using_raw[z]) & ~members
    distinct, identity_consistent, at_most_nine = 0, 0, 0
    for s, (_, _, shared) in enumerate(seeds):
        available = admissible_focus[shared] & ~((1 << (s + 1)) - 1)
        distinct += available.bit_count()
        if not available:
            continue
        shared_block = 0
        for b in blocks_in_seed[s]:
            available &= ~bad_for[b]
            shared_block |= using_block[b]
        identity_consistent += available.bit_count()
        # Each sign uses five blocks. The two together use at most nine
        # precisely when they share a whole block.
        at_most_nine += (available & shared_block).bit_count()
    return dict(disjoint_focal_blocks=distinct, consistent_raw_identities=identity_consistent,
                at_most_nine_blocks=at_most_nine)


def stage_crossings(triples, on_joint_signs=None, joint_example=None):
    """Each input triple is three disjoint raw triples; return counts per stage.

    Families of concrete strict triples are counted once if any placement fits.
    Unfilled slots use free readings, as required by the crossing test.
    """
    triples = sorted(tuple(sorted(tuple(sorted(b)) for b in t)) for t in triples)
    assert len(set(triples)) == len(triples)
    assert all(len(t) == 3 and len({x for b in t for x in b}) == 9 and all(len(b) == 3 for b in t)
               for t in triples)
    blocks = sorted({b for t in triples for b in t})
    block_index = {b: i for i, b in enumerate(blocks)}
    inventory = [tuple(block_index[b] for b in t) for t in triples]
    whole = [0] * len(blocks)
    touches_raw = defaultdict(int)
    for t, triple in enumerate(triples):
        member = 1 << t
        for b in triple:
            whole[block_index[b]] |= member
            for x in b:
                touches_raw[x] |= member
    # A distinction cannot be used by two different blocks in a grouping.
    bad_partner = [(touches_raw[x] | touches_raw[y] | touches_raw[z]) & ~whole[i]
                   for i, (x, y, z) in enumerate(blocks)]
    all_triples = (1 << len(triples)) - 1
    compatible, signs = [], []
    two_shared_raw = []
    sign_count_by_block = Counter()
    for t, (a, b, c) in enumerate(inventory):
        good = all_triples & ~(bad_partner[a] | bad_partner[b] | bad_partner[c] | (1 << t))
        compatible.append(good)
        twice = (whole[a] & whole[b]) | (whole[b] & whole[c]) | (whole[c] & whole[a])
        sign = good & (whole[a] | whole[b] | whole[c]) & ~twice
        signs.append(sign)
        later = ~((1 << (t + 1)) - 1)
        for shared in (a, b, c):
            count = (later & sign & whole[shared]).bit_count()
            if count:
                sign_count_by_block[shared] += count
        for j in bit_indices(good & twice & later):
            four = set(inventory[t]) | set(inventory[j])
            two_shared_raw.append(sum(1 << x for k in four for x in blocks[k]))

    # Four sign-free triples must be two disjoint two-agreement pairs.
    # Different pairs may cover the same twelve raw names, so retain multiplicity.
    pair_rosters = Counter(two_shared_raw)
    roster_items = list(pair_rosters.items())
    sign_free_four = sum(n * m for i, (p, n) in enumerate(roster_items)
                         for q, m in roster_items[:i] if not p & q)

    sign_block_pairs = Counter()
    for i, j in combinations(sign_count_by_block, 2):
        sign_block_pairs[len(set(blocks[i]) & set(blocks[j]))] += 1
    seeds = []
    for i, triple in enumerate(inventory):
        for offset in bit_indices(signs[i] >> (i+1)):
            j = i+1+offset
            shared, = set(triple) & set(inventory[j])
            seeds.append((i,j,shared))
    if sign_block_pairs[0]:
        joint_candidates = sign_pair_opportunities(seeds, inventory, blocks)
    else:
        joint_candidates = dict(disjoint_focal_blocks=0, consistent_raw_identities=0, at_most_nine_blocks=0)
    family_sizes, binding_sizes, joint_sign_counts = Counter(), Counter(), Counter()
    jointly_placed = 0
    extendible_signs = set()
    binding_example = None
    min_binding = smallest_binding_size()

    def visit(seed, chosen, placements, candidates, focal_blocks):
        nonlocal binding_example, jointly_placed
        size = len(chosen)
        family_sizes[size] += 1
        if len(focal_blocks) > 1:
            joint_sign_counts[size] += 1
            if size <= 4:
                sign_pairs = [(i,j,(set(inventory[i]) & set(inventory[j])).pop())
                              for i,j in combinations(chosen, 2) if signs[i] & (1 << j)]
                realized = sum(h != k and len({a,b,c,d}) == size
                               for (a,b,h),(c,d,k) in combinations(sign_pairs, 2))
                jointly_placed += realized
                if realized and on_joint_signs is not None:
                    used = tuple(sorted({blocks[b] for i in chosen for b in inventory[i]}))
                    on_joint_signs(used, realized)
                if realized and joint_example is not None and not joint_example:
                    group = placements[0]
                    joint_example.update(triples=[triples[k] for k in chosen],
                                         groups=[[blocks[b] for b in col] for col in group],
                                         signs=[dict(triple_indices=[chosen.index(i),chosen.index(j)],
                                                     shared_block=blocks[hub]) for i,j,hub in sign_pairs])
        if size >= 3:
            extendible_signs.add(seed)
            for i, j in combinations(chosen, 2):
                if signs[i] & (1 << j):
                    extendible_signs.add(tuple(sorted((i, j))))
        if size >= min_binding:
            laws = [inventory[k] for k in chosen]
            for grouping in placements:
                if placement_binds(grouping, laws):
                    binding_sizes[size] += 1
                    if binding_example is None:
                        binding_example = dict(triples=[triples[k] for k in chosen],
                                               groups=[[blocks[k] for k in g] for g in grouping])
                    break
        while candidates:
            bit = candidates & -candidates
            candidates -= bit
            k = bit.bit_length() - 1
            new_signs = [(min(old, k), max(old, k)) for old in chosen if signs[old] & bit]
            if any(pair < seed for pair in new_signs):
                continue
            next_placements = [result for g in placements for result in extend_placement(g, inventory[k])]
            if not next_placements:
                continue
            new_focal = set(focal_blocks)
            for i, j in new_signs:
                shared, = set(inventory[i]) & set(inventory[j])
                new_focal.add(shared)
            visit(seed, chosen + (k,), next_placements, candidates & compatible[k], new_focal)

    for i, j, shared in seeds:
        anchor = tuple((b,) for b in inventory[i])
        placements = list(extend_placement(anchor, inventory[j]))
        assert len(placements) == 2
        visit((i, j), (i, j), placements, compatible[i] & compatible[j], {shared})

    assert sum(sign_count_by_block.values()) == family_sizes[2]
    assert jointly_placed <= joint_candidates['at_most_nine_blocks']
    joint_candidates['jointly_placeable'] = jointly_placed
    return dict(triples=len(triples), sign_pairs=family_sizes[2], sign_blocks=len(sign_count_by_block),
                disjoint_sign_block_pairs=sign_block_pairs[0],
                raw_overlap_between_sign_blocks=dict(sorted(sign_block_pairs.items())),
                sign_pairs_extending_to_three=len(extendible_signs),
                compatible_pairs_sharing_two=len(two_shared_raw),
                four_without_sign=sign_free_four, by_size=dict(sorted(family_sizes.items())),
                pairs_of_signs_with_distinct_focal_blocks=joint_candidates,
                by_size_with_two_realized_sign_blocks=dict(sorted(joint_sign_counts.items())),
                max_through_sign=max(family_sizes, default=0), binding_sets=sum(binding_sizes.values()),
                binding_by_size=dict(sorted(binding_sizes.items())), binding_example=binding_example)
