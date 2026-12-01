"""Count compatible crossing families on independently supplied strict triples."""

import argparse
from collections import Counter, defaultdict
from functools import reduce
import gzip
from itertools import combinations, product
import json
from operator import or_
from pathlib import Path
from time import perf_counter


HERE = Path(__file__).resolve().parent
RAW = HERE.parent / "out"
SLOTS = list(product(range(3), repeat=3))


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def block_mask(block):
    return sum(1 << x for x in block)


def named_masks(triples):
    """A block is the mask of its own three raw names, everywhere in the stage."""
    rosters = []
    for triple in triples:
        assert len(triple) == 3 and all(len(set(block)) == 3 for block in triple)
        roster = tuple(sorted(block_mask(block) for block in triple))
        assert reduce(or_, roster).bit_count() == 9
        rosters.append(roster)
    assert len(set(rosters)) == len(rosters)
    return sorted(rosters)


def word_values(word, places):
    return tuple((word >> place) & 1 for place in places)


def majority(word, places):
    return int(sum(word_values(word, places)) >= 2)


GROUPS = [range(3 * g, 3 * g + 3) for g in range(3)]
ZERO_WORDS = [w for w in range(512) if not any(majority(w, places) for places in GROUPS)]
assert len(ZERO_WORDS) == 64
ZERO_MASK = (1 << len(ZERO_WORDS)) - 1
PERMITS_ZERO = {
    law: sum(1 << i for i, w in enumerate(ZERO_WORDS)
             if 0 < sum(word_values(w, [slot + 3 * g for g, slot in enumerate(law)])) < 3)
    for law in SLOTS
}


def top_zero(laws):
    survivors = ZERO_MASK
    for law in laws:
        survivors &= PERMITS_ZERO[law]
    return survivors


def placements(family):
    """All legal named groups, up to renaming groups and slots within a group."""
    blocks = set().union(*family)
    if len(blocks) > 9:
        return
    conflicts = {b: set() for b in blocks}
    for triple in family:
        for b, c in combinations(triple, 2):
            conflicts[b].add(c)
            conflicts[c].add(b)
    anchor = family[0]
    assigned = {b: i for i, b in enumerate(anchor)}
    members = [[b] for b in anchor]
    order = sorted(blocks.difference(anchor), key=lambda b: (-len(conflicts[b]), b))

    def visit(i):
        if i == len(order):
            yield tuple(tuple(group) for group in members)
            return
        block = order[i]
        forbidden = {assigned[b] for b in conflicts[block] if b in assigned}
        for group in range(3):
            if group in forbidden or len(members[group]) == 3:
                continue
            members[group].append(block)
            assigned[block] = group
            yield from visit(i + 1)
            members[group].pop()
            del assigned[block]

    yield from visit(0)


def crossing_laws(family, groups):
    slot = {b: (g, s) for g, group in enumerate(groups) for s, b in enumerate(group)}
    return tuple(tuple(s for _, s in sorted(slot[b] for b in t)) for t in family)


def incidence(triples):
    all_rows = (1 << len(triples)) - 1
    by_name, by_block = defaultdict(int), defaultdict(int)
    for i, triple in enumerate(triples):
        bit = 1 << i
        for block in triple:
            by_block[block] |= bit
            for x in bits(block):
                by_name[x] |= bit
    touching = {b: reduce(or_, (by_name[x] for x in bits(b))) for b in by_block}

    disjoint, sign, two = [], [], []
    for a, b, c in triples:
        disjoint.append(all_rows & ~(touching[a] | touching[b] | touching[c]))
        one, pair = 0, 0
        for x, y, z in ((a, b, c), (b, c, a), (c, a, b)):
            one |= by_block[x] & ~(touching[y] | touching[z])
            pair |= by_block[x] & by_block[y] & ~touching[z]
        sign.append(one)
        two.append(pair)
    return disjoint, sign, two


def signfree_four(triples, disjoint, two):
    """Two disjoint pairs, each sharing precisely two blocks with its partner."""
    pairs = [(i, j) for i, mask in enumerate(two) for j in bits(mask & (-2 << i))]
    unions = [reduce(or_, (*triples[i], *triples[j])) for i, j in pairs]
    if not pairs:
        return 0, None
    by_name = defaultdict(int)
    for p, union in enumerate(unions):
        for x in bits(union):
            by_name[x] |= 1 << p
    sample = None
    total = 0
    pool = (1 << len(pairs)) - 1
    for p, union in enumerate(unions):
        later = pool & (-2 << p)
        for x in bits(union):
            later &= ~by_name[x]
        total += later.bit_count()
        if later and sample is None:
            q = next(bits(later))
            sample = pairs[p] + pairs[q]
            assert all(disjoint[i] & (1 << j) for i in pairs[p] for j in pairs[q])
    return total, sample


def signfree_three(triples, disjoint, two, row_indices=None):
    """Count three disjoint triples, one repeated pair, or a fixed pair in all three."""
    all_apart = 0
    one_pair = 0
    common_pair = 0
    upper_disjoint = [row & (-2 << i) for i, row in enumerate(disjoint)]
    for i in range(len(triples)) if row_indices is None else row_indices:
        row = disjoint[i]
        later = upper_disjoint[i]
        for j in bits(later):
            all_apart += (later & upper_disjoint[j]).bit_count()
        for j in bits(two[i] & (-2 << i)):
            one_pair += (row & disjoint[j]).bit_count()
            both = set(triples[i]).intersection(triples[j])
            for k in bits(two[i] & two[j] & (-2 << j)):
                if both.issubset(triples[k]):
                    common_pair += 1
    return all_apart + one_pair + common_pair


def make_example(family, groups):
    laws = crossing_laws(family, groups)
    zero = top_zero(laws)
    return {
        "triples": [[list(bits(b)) for b in t] for t in family],
        "groups_of_blocks": [[list(bits(b)) for b in group] for group in groups],
        "crossing_slots": laws,
        "top_zero_middle_word_in_group_order":
            list(word_values(ZERO_WORDS[next(bits(zero))], range(9))) if zero else None,
    }


def count_stage(triples, seed_indices=None, collect_bindings=False):
    disjoint, sign, two = incidence(triples)
    together = [a | b | c for a, b, c in zip(disjoint, sign, two)]
    nsign = sum(mask.bit_count() for mask in sign) // 2
    nzero = sum(mask.bit_count() for mask in disjoint) // 2
    ntwo = sum(mask.bit_count() for mask in two) // 2
    signed = Counter()
    sign_blocks = Counter()
    bound = Counter()
    nbound = Counter()
    covering = 0
    parity = 0
    example = None
    binding_examples = []

    def extend(seed, chosen, candidates):
        nonlocal covering, parity, example
        for k in bits(candidates):
            if any(sign[k] & (1 << i) and tuple(sorted((k, i))) < seed for i in chosen):
                continue
            updated = (*chosen, k)
            family = [triples[i] for i in updated]
            it = placements(family)
            first = next(it, None)
            if first is None:
                continue
            size = len(family)
            signed[size] += 1
            if size >= 4:
                groups = first
                while top_zero(crossing_laws(family, groups)):
                    groups = next(it, None)
                    if groups is None:
                        break
                if groups is not None:
                    used = sum(map(len, groups))
                    bound[size] += 1
                    nbound[used] += 1
                    covering += used == 9 and size >= 5
                    parity += used == 6 and size == 4
                    if example is None:
                        example = make_example(family, groups)
                    if collect_bindings:
                        binding_examples.append(make_example(family, groups))
            extend(seed, updated, candidates & together[k] & (-2 << k))

    seed_number = 0
    for i, row in enumerate(sign):
        for j in bits(row & (-2 << i)):
            seed_number += 1
            if seed_indices is not None and seed_number not in seed_indices:
                continue
            signed[2] += 1
            block = next(b for b in triples[i] if b in triples[j])
            sign_blocks[block] += 1
            extend((i, j), (i, j), together[i] & together[j])

    if seed_indices is not None:
        n = len(triples)
        nrows = min(n, max(1, len(seed_indices)))
        sample = tuple(i * n // nrows for i in range(nrows))
        return {"triples": len(triples), "all_sign_pairs": nsign, "examined_seeds": signed[2],
                "compatible_families_with_examined_least_sign": dict(sorted(signed.items())),
                "binding_families_with_examined_least_sign": dict(sorted(bound.items())),
                "signfree_three_index_sample": len(sample),
                "signfree_threes_counted_by_sample": signfree_three(triples, disjoint, two, sample),
                "first_binding_example": example}
    max_signed = max(signed, default=0)
    nfour, witness = signfree_four(triples, disjoint, two)
    if witness is not None:
        family = [triples[i] for i in witness]
        witness = make_example(family, next(placements(family)))
    no_sign = {1: len(triples), 2: nzero + ntwo, 3: signfree_three(triples, disjoint, two), 4: nfour}
    overlaps = Counter((b & c).bit_count() for b, c in combinations(sign_blocks, 2))
    result = {
        "triples": len(triples), "sign_pairs": nsign,
        "sign_bearing_blocks": len(sign_blocks), "raw_overlap_sizes_between_sign_bearing_blocks": dict(overlaps),
        "compatible_pairs_sharing_zero_blocks": nzero,
        "compatible_pairs_sharing_two_blocks": ntwo,
        "compatible_families_without_sign_by_size": no_sign,
        "compatible_families_with_sign_by_size": dict(sorted(signed.items())),
        "max_with_sign": max_signed,
        "max_overall": max(max((size for size, n in no_sign.items() if n), default=0), max_signed),
        "binding_families_by_size": dict(sorted(bound.items())),
        "binding_families_by_number_of_held_blocks": dict(sorted(nbound.items())),
        "covering": covering, "parity": parity,
        "first_binding_example": example, "first_signfree_four_example": witness,
    }
    if collect_bindings:
        result["binding_examples"] = binding_examples
    return result


def records(source):
    if source == "archived":
        for path in sorted((RAW / "later").glob("read_*.jsonl.gz")):
            with gzip.open(path, "rt") as reader:
                for line in reader:
                    row = json.loads(line)
                    yield row, (h["blocks"] for h in row["hits"])
    else:
        path = Path(source)
        with (gzip.open(path, "rt") if path.suffix == ".gz" else path.open()) as reader:
            for line in reader:
                row = json.loads(line)
                yield row, row["triples"]


def audit_stages(args):
    sizes = {}
    with gzip.open(RAW / "later_stages.jsonl.gz", "rt") as stream:
        for line in stream:
            raw = json.loads(line)
            sizes[raw["form"], raw["start"], raw["round"]] = len(set().union(*raw["stage"]))
    screens = {tuple(row["key"]): row for row in json.loads((RAW / "screen_seeded.json").read_text())}
    plain = {tuple(row["key"]): row for row in json.loads((RAW / "screen_later.json").read_text())}
    counts, prepared = [], {}
    seen = set()
    for row, source in records(args.input):
        key = row["form"], row["start"], row["round"]
        if args.pick and ",".join(map(str, key)) not in args.pick:
            continue
        assert key not in seen
        seen.add(key)
        if args.wide and sizes[key] <= 63:
            continue
        triples = tuple(named_masks(source))
        if triples not in prepared:
            prepared[triples] = count_stage(triples)
        result = dict(prepared[triples], key=key, distinctions=sizes[key])
        assert result["sign_pairs"] == row["sign_pairs"], key
        if sizes[key] <= 63:
            assert (key in screens) == (result["sign_pairs"] > 0), key
            if key in screens:
                seed, old = screens[key], plain[key]
                pairs = result["sign_pairs"]
                binding = sum(result["binding_families_by_size"].values())
                assert (seed["sign pairs"], seed["most compatible triples"], seed["any binding set"],
                        seed["covering"], seed["Pasch"], seed["finished"]) == (
                            pairs, result["max_with_sign"], binding, result["covering"], result["parity"], True), key
                assert (old["triples"], old["sign pairs"]) == (len(triples), pairs), key
                if old.get("finished"):
                    assert old["hits"] == old["covering"] == old["Pasch"] == 0, key
        counts.append(result)
        if args.limit is not None and len(counts) >= args.limit:
            break

    if args.expect_all:
        assert seen == set(sizes), (len(seen), len(sizes))
    checked_against_archive = 0
    if args.compare_archive:
        old_result = json.loads(args.compare_archive.read_text())
        new = {tuple(r["key"]): r for r in counts}
        for old in old_result["rows"]:
            key = tuple(old["key"])
            assert json.loads(json.dumps(new[key])) == old, key
            checked_against_archive += 1
    summary = []
    for form, round_ in sorted({(r["key"][0], r["key"][2]) for r in counts}):
        for label, size_test in (("all", lambda n: True), ("over_63", lambda n: n > 63)):
            group = [r for r in counts if (r["key"][0], r["key"][2]) == (form, round_)
                     and size_test(r["distinctions"])]
            if not group:
                continue
            summary.append({
                "form": form, "round": round_, "size_class": label, "stages": len(group),
                "sign_stages": sum(r["sign_pairs"] > 0 for r in group),
                "sign_pairs_distribution": dict(sorted(Counter(r["sign_pairs"] for r in group).items())),
                "max_with_sign_distribution": dict(sorted(Counter(r["max_with_sign"] for r in group).items())),
                "max_overall_distribution": dict(sorted(Counter(r["max_overall"] for r in group).items())),
                "binding_families": sum(sum(r["binding_families_by_size"].values()) for r in group),
                "compatible_signfree_fours": sum(r["compatible_families_without_sign_by_size"][4] for r in group),
            })
    return {"input": args.input, "checked": len(counts), "distinct_triple_inventories": len(prepared),
            "results_matching_every_archived_field_recounted": checked_against_archive,
            "summary": summary, "rows": sorted(counts, key=lambda r: tuple(r["key"]))}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", help="fresh stage JSONL, or archived for the <=63 records")
    p.add_argument("output", type=Path)
    p.add_argument("--pick", action="append", help="one form,start,round key")
    p.add_argument("--limit", type=int)
    p.add_argument("--wide", action="store_true")
    p.add_argument("--expect-all", action="store_true", help="require every form/start/round in the raw stage file")
    p.add_argument("--compare-archive", type=Path, help="require equal counters for every originally readable stage")
    args = p.parse_args()
    t0 = perf_counter()
    result = audit_stages(args)
    result["wall_seconds"] = round(perf_counter() - t0, 3)
    args.output.write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print(args.output, result["checked"], "stage appearances,", result["wall_seconds"], "s")


if __name__ == "__main__":
    main()
