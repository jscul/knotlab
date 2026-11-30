"""Independent checks of strict block majorities when each distinction has at most two holders."""

import argparse
from collections import Counter
from functools import cache, lru_cache
from itertools import combinations, islice, product
import json
from pathlib import Path
import resource
from time import perf_counter


HERE = Path(__file__).resolve().parent
GROUPS = (7, 7 << 3, 7 << 6)
LOW = [s for s in range(512) if all((s & g).bit_count() < 2 for g in GROUPS)]
ALL_LOW = (1 << len(LOW)) - 1
GAP_STAGE = ((0, 1, 2), (0, 3, 4), (1, 3, 5), (2, 4, 5), (6, 7, 8))
FOUR_CARRIER = ((0, 3, 6), (0, 4, 7), (1, 3, 7), (1, 4, 6))


def mask(names):
    return sum(1 << x for x in names)


def members(bits):
    while bits:
        bit = bits & -bits
        yield bit.bit_length() - 1
        bits ^= bit


def flags(s, groups):
    return sum(((s & g).bit_count() >= 2) << i for i, g in enumerate(groups))


def raw_table(knots, n):
    """Keep all allowed states and the states failing exactly one law, separated by law."""
    laws = [mask(k) for k in knots]
    allowed = []
    only = [[] for _ in knots]
    for s in range(1 << n):
        bad = [i for i, k in enumerate(laws) if s & k in (0, k)]
        if not bad:
            allowed.append(s)
        elif len(bad) == 1:
            only[bad[0]].append(s)
    return allowed, only


def gap_check(pilot):
    allowed, only = raw_table(GAP_STAGE, 9)
    laws = list(map(mask, GAP_STAGE))
    blocks = [mask(b) for b in combinations(range(9), 3)]
    strict = [b for b in blocks if all((b & k).bit_count() <= 1 for k in laws)]
    eligible = []
    for b in strict:
        determined = False
        for k in laws:
            at_value = {}
            for s in allowed:
                at_value.setdefault(s & k, set()).add(flags(s, [b]))
            determined |= all(len(values) == 1 for values in at_value.values())
        if not determined:
            eligible.append(b)
    triples = [t for t in combinations(eligible, 3) if (t[0] | t[1] | t[2]) == 511]
    tested = triples[:1] if pilot else triples
    hits = []
    for t in tested:
        counts = Counter(flags(s, t) for s in allowed)
        if counts.keys() != set(range(1, 7)):
            continue
        deletion = []
        for extra in only:
            frequencies = counts + Counter(flags(s, t) for s in extra)
            deletion.append([frequencies[0], frequencies[7]])
        needed = [i for i, c in enumerate(deletion) if any(c)]
        hits.append(dict(blocks=sorted(sorted(members(b)) for b in t),
                         majority_counts=[counts[i] for i in range(8)],
                         equal_after_deleting_each_law=deletion, laws_needed=needed,
                         a_birth_needed=any(i >= len(GAP_STAGE) for i in needed)))
    archived = json.loads((HERE.parent / "out/gap_a.json").read_text())
    assert all(set(r) == {"blocks", "laws needed", "a birth needed"} for r in archived["triples"])
    assert set(archived) == {"stage", "strict bound triples", "triples"}
    archived_rows = sorted((r["blocks"], r["laws needed"], r["a birth needed"]) for r in archived["triples"])
    computed_rows = sorted((r["blocks"], r["laws_needed"], r["a_birth_needed"]) for r in hits)
    assert archived["stage"] == [list(k) for k in GAP_STAGE]
    if not pilot:
        assert (len(hits), computed_rows) == (archived["strict bound triples"], archived_rows)
    shared_blocks = Counter()
    for a, b in combinations(hits, 2):
        left, right = (set(map(tuple, item["blocks"])) for item in (a, b))
        shared_blocks[len(left & right)] += 1
    return dict(stage=GAP_STAGE, raw_states=512, allowed=len(allowed), blocks=len(blocks),
                strict_blocks=len(strict), individually_nonlocal=len(eligible),
                eligible_partitions=len(triples), tested=len(tested), hits=hits,
                agrees_with_archived_rows=(computed_rows == archived_rows) if not pilot else None,
                agrees_with_archived_stage=True, all_five_laws_in_start=True,
                pairs_of_hits_by_number_of_identical_blocks=dict(sorted(shared_blocks.items())))


def direct_check(pilot):
    laws = [mask(t) for t in product(*(members(g) for g in GROUPS))]
    excludes = [mask(i for i, s in enumerate(LOW) if s & k in (0, k)) for k in laws]
    seen = Counter()
    bound = Counter()
    types = Counter()

    def visit(chosen, start, spent, full, excluded, unique):
        n = len(chosen)
        seen[n] += 1
        if excluded == ALL_LOW:
            bound[n] += 1
            if all(unique):
                doubled = sum((a & b).bit_count() == 2 for a, b in combinations(chosen, 2))
                types[(n, spent.bit_count(), (spent ^ full).bit_count(), doubled)] += 1
        for i in range(start, len(laws)):
            law = laws[i]
            if law & full:
                continue
            ban = excludes[i]
            visit(chosen + [law], i + 1, spent | law, full | (spent & law), excluded | ban,
                  [u & ~ban for u in unique] + [ban & ~excluded])

    for i in range(1 if pilot else len(laws)):
        visit([laws[i]], i + 1, laws[i], 0, excludes[i], [excludes[i]])
    return dict(nonempty_sets_by_size=dict(sorted(seen.items())),
                sets_excluding_000_by_size=dict(sorted(bound.items())),
                minimal=[dict(laws=n, used=v, used_once=o, doubled_pairs=d, count=t)
                         for (n, v, o, d), t in sorted(types.items())])


@cache
def side_counts_possible(left, right):
    # With p and q knots of the two signs a tree has p+q-1 shared unread distinctions.
    for p in range(max(1, *left), 16):
        q = max(1, *right, 2 * p + 1 - sum(left))
        if p + q <= 16 and 2 * q + 1 - p <= sum(right):
            return True
    return False


def catalogue():
    direct = []
    indirect = []
    for support in range(1, 512):
        # At a raw word a violated signed relation fixes every relative sign on its support.
        word_sets = {}
        for i, s in enumerate(LOW):
            pattern = s & support
            signs = min(pattern, support ^ pattern)
            word_sets[signs] = word_sets.get(signs, 0) | (1 << i)
        for signs, words in word_sets.items():
            if signs == 0 and all((support & g).bit_count() == 1 for g in GROUPS):
                direct.append((support, 0, words))
            least = []
            for size in range(support.bit_count() + 1):
                for names in combinations(members(support), size):
                    extra = mask(names)
                    if any((extra & r) == r for r in least):
                        continue
                    left, right = (tuple((part & g).bit_count() + (part & g & extra).bit_count()
                                         for g in GROUPS) for part in (signs, support ^ signs))
                    if side_counts_possible(left, right):
                        least.append(extra)
                        indirect.append((support, extra, words))
    return direct, indirect


def private_cases(direct, indirect, pilot):
    rows = []
    for k in range(4):
        private = mask(3 * j for j in range(k))
        critical = 1 << LOW.index(private)
        first = [r for r in indirect if r[2] & critical]
        others = [r for r in direct + indirect if not r[2] & critical]
        # Precompute available rows by the partitions of the holder budget.
        contains = [mask(i for i, r in enumerate(others) if r[0] >> j & 1) for j in range(9)]
        repeats = [mask(i for i, r in enumerate(others) if r[1] >> j & 1) for j in range(9)]
        def union_table(single):
            table = [0] * 512
            for n in range(1, 512):
                table[n] = table[n & (n - 1)] | single[(n & -n).bit_length() - 1]
            return table
        contains_any, repeats_any = union_table(contains), union_table(repeats)
        at_word = [mask(i for i, r in enumerate(others) if r[2] >> w & 1) for w in range(64)]
        all_options = (1 << len(others)) - 1

        @lru_cache(maxsize=30000)
        def can_complete(unsatisfied, touched, full):
            if not unsatisfied:
                return True
            available = all_options & ~(contains_any[full] | repeats_any[touched])
            smallest = None
            for w in members(unsatisfied):
                options = at_word[w] & available
                if not options:
                    return False
                if smallest is None or options.bit_count() < smallest.bit_count():
                    smallest = options
            for i in members(smallest):
                used, repeated, hits = others[i]
                if can_complete(unsatisfied & ~hits, touched | used, full | repeated | (touched & used)):
                    return True
            return False

        def successes(options):
            return sum(can_complete(ALL_LOW & ~reject, names, twice) for names, twice, reject in options)

        tested = first[:20] if pilot else first
        n_tree = successes(tested)
        direct_first = [r for r in direct if r[2] & critical]
        # Positive controls use the same catalogue, distinguishing a direct law in place of a tree.
        n_direct = successes(direct_first[:2] if pilot else direct_first)
        rows.append(dict(private_ones=k, tree_candidates=len(first), tree_checked=len(tested),
                         tree_completions=n_tree, direct_candidates=len(direct_first),
                         direct_completions=n_direct, searches=can_complete.cache_info().misses))
        can_complete.cache_clear()
    return dict(zero_words=len(LOW), direct_records=len(direct), tree_records=len(indirect), cases=rows)


def pairs_on(points):
    if not points:
        yield ()
        return
    a, *rest = points
    for i, b in enumerate(rest):
        for matching in pairs_on(rest[:i] + rest[i + 1:]):
            yield ((a, b),) + matching


def nine_with_residual(four_laws, four_counts, pilot):
    # Two other components: a bound triple on blocks 0,1,2, and a system on their
    # spare members plus blocks 7,8. The four-law carrier spends two members per block.
    # Use consecutive names here for the 15 distinctions of these two components.
    spare = (2, 5, 8)
    side_laws = FOUR_CARRIER + tuple((spare[i], 9 + i, 12 + (i + step) % 3)
                                     for i in range(3) for step in (0, 1))
    side_groups = [7 << (3 * i) for i in range(5)]
    side_law_bits = list(map(mask, side_laws))
    side = Counter()
    side_limit = 512 if pilot else 1 << 15
    for state in range(side_limit):
        if all((state & k) not in (0, k) for k in side_law_bits):
            side[flags(state, side_groups)] += 1
    joint = Counter()
    for m, count in side.items():
        for f, fcount in four_counts.items():
            word = (m & 7) | (f << 3) | ((m >> 3) << 7)
            joint[word] += count * fcount
    triples = Counter(len({w & mask(t) for w in joint}) for t in combinations(range(9), 3))
    lifts = tuple(tuple(x if x < 9 else x + 12 for x in k) for k in side_laws)
    knots = lifts + tuple(tuple(x + 9 for x in k) for k in four_laws)
    full_strict = all(len(set(k) & set(range(3*u, 3*u+3))) <= 1 for u in range(9) for k in knots)
    return dict(knots=knots, holder_counts=[sum(x in k for k in knots) for x in range(27)],
                strict=full_strict, side_states_checked=side_limit, allowed_raw_states=sum(joint.values()),
                joint_words=len(joint), triple_image_sizes=dict(triples),
                projected_words_in_bound_triple=sorted({w & 7 for w in joint}))


def conditional_deletions(pilot):
    _, deleted = raw_table(FOUR_CARRIER, 9)
    result = []
    for extra in deleted[:1] if pilot else deleted:
        by_spares = Counter()
        for s in extra:
            if flags(s, GROUPS) == 0:
                spares = sum(((s >> x) & 1) << j for j, x in enumerate((2, 5, 8)))
                by_spares[spares] += 1
        result.append([by_spares[i] for i in range(8)])
    return dict(spare_names=[2, 5, 8], zero_majority_under_each_spare_word=result)


def four_readings(pilot):
    # On eight laws, group i holds a pair of laws three times, omitting laws 2i and 2i+1.
    # 0000 requires one 1 per group: those four pairs must cover all eight laws exactly once.
    by_group = [list(pairs_on([j for j in range(8) if j // 2 != i])) for i in range(4)]
    options = product(*by_group)
    checked = 0
    for groups in islice(options, 24 if pilot else None):
        checked += 1
        pair_masks = [[mask(pair) for pair in group] for group in groups]
        if any(a | b | c | d == 255 for a, b, c, d in product(*pair_masks)):
            continue
        laws = [[] for _ in range(8)]
        for g, pairs in enumerate(groups):
            for j, holders in enumerate(pairs):
                for h in holders:
                    laws[h].append(3 * g + j)
        if len({tuple(law) for law in laws}) != len(laws):
            continue
        allowed, _ = raw_table(laws, 12)
        counts = Counter(flags(s, [7 << (3 * i) for i in range(4)]) for s in allowed)
        if counts.keys() != set(range(1, 15)):
            continue
        return dict(cases_checked=checked, knots=laws, blocks=[[3*i+j for j in range(3)] for i in range(4)],
                    allowed_states=len(allowed), projected_counts=[counts[i] for i in range(16)],
                    all_triples_free=all(len({w & (15 ^ 1 << i) for w in counts}) == 8 for i in range(4)),
                    closed_nine_block_stage=nine_with_residual(laws, counts, pilot))
    return dict(cases_checked=checked, knots=None)


def nine_blocks(pilot):
    """For each partition into three bound lower triples, hold the top grouping fixed."""
    universe = set(range(9))
    partitions = []
    for pair in combinations(range(1, 9), 2):
        one = {0, *pair}
        rest = sorted(universe - one)
        for pair2 in combinations(rest[1:], 2):
            two = {rest[0], *pair2}
            partitions.append(tuple(mask(s) for s in (one, two, universe - one - two)))
    top_images = Counter()
    equal_witnesses = Counter()
    checked = partitions[:4] if pilot else partitions
    for parts in checked:
        rows = [s for s in range(512) if all(s & part not in (0, part) for part in parts)]
        top = Counter(flags(s, GROUPS) for s in rows)
        top_images[len(top)] += 1
        equal_witnesses[top[0]] += 1
        assert len(rows) == 6**3 and top[0] == top[7]
    return dict(partitions=len(partitions), checked=len(checked), top_image_sizes=dict(top_images),
                counts_of_000_words_per_partition=dict(sorted(equal_witnesses.items())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    result = {}
    for name, calculate in (("gap", lambda: gap_check(args.pilot)),
                            ("direct", lambda: direct_check(args.pilot)),
                            ("tree", lambda: private_cases(*catalogue(), args.pilot)),
                            ("four_block_control", lambda: four_readings(args.pilot)),
                            ("four_carrier_deletions", lambda: conditional_deletions(args.pilot)),
                            ("nine_covered", lambda: nine_blocks(args.pilot))):
        t = perf_counter()
        result[name] = calculate()
        result[name]["seconds"] = round(perf_counter() - t, 4)
        print(name, result[name]["seconds"], flush=True)
    result["seconds"] = round(perf_counter() - start, 4)
    result["peak_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if args.pilot:
        print(json.dumps(result, sort_keys=True))
    else:
        (HERE / "holders.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
