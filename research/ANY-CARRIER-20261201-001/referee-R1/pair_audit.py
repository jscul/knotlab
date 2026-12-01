"""Recount four-law covers and the relabellings of carriers passing the take count.

An omitted member specifies the other two members of a block. The parity of
a cover uses those two in increasing member order. Only the recorded class
representatives and count files are inputs. No study programs are imported.
"""

import argparse
import json
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, permutations, product
from math import comb, prod
from pathlib import Path


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
OUT = STUDY / "out"
SLOTS = tuple(range(3))
PERMS = tuple(permutations(SLOTS))
INCLUDED = tuple(tuple(i for i in SLOTS if i != omit) for omit in SLOTS)


def read(path):
    return json.loads(path.read_text())


def four_covers(pilot):
    """Use all raw words of top reading 000 and all four-subsets of laws."""
    triples = tuple(product(SLOTS, repeat=3))
    words = tuple(product((-1, *SLOTS), repeat=3))
    full = (1 << len(words)) - 1
    hits = []
    for raw in triples:
        mask = 0
        for i, word in enumerate(words):
            bits = [slot == one for slot, one in zip(raw, word)]
            if all(bits) or not any(bits):
                mask |= 1 << i
        hits.append(mask)

    def covers(indices):
        mask = 0
        for i in indices:
            mask |= hits[i]
        return mask == full

    by_arity = {}
    for k in range(4):
        by_arity[k] = sum(covers(s) for s in combinations(range(27), k))
    assert all(count == 0 for count in by_arity.values())
    parity_sets = set()
    for omitted in triples:
        pairs = [INCLUDED[q] for q in omitted]
        for phase in (0, 1):
            laws = [tuple(pair[a] for pair, a in zip(pairs, bits))
                    for bits in product((0, 1), repeat=3) if sum(bits) % 2 == phase]
            parity_sets.add(tuple(sorted(triples.index(law) for law in laws)))
    assert len(parity_sets) == 54

    n = 0
    passing = set()
    for quad in combinations(range(27), 4):
        if pilot and n == 600:
            break
        n += 1
        if covers(quad):
            passing.add(quad)
        assert (quad in passing) == (quad in parity_sets)
    if not pilot:
        assert n == comb(27, 4) and passing == parity_sets
    return {"words": len(words), "smaller_subsets_checked": sum(comb(27, k) for k in range(4)),
            "smaller_covers_by_size": by_arity, "four_subsets_checked": n,
            "four_covers_recognized": len(passing), "pair_and_parity_forms": len(parity_sets)}


def representation(class_row):
    return tuple(sorted(tuple(3 * g + v for g, v in enumerate(t))
                        for t in class_row["representative"]))


def incidences(binding):
    return tuple(tuple(t for t, triple in enumerate(binding) if b in triple) for b in range(9))


@cache
def partition_words(k):
    """Name each distinct omitted member when it is first used."""
    words = [()]
    for _ in range(k):
        words = [w + (v,) for w in words for v in range(min(2, 1 + max(w, default=-1)) + 1)]
    return tuple(words)


def count_by_distinctions(through, named):
    """Count assignments of local pairs by a product of nine degree polynomials."""
    counts = Counter({0: 1})
    for ts in through:
        k = len(ts)
        if not k:
            continue
        if named:
            same, other = 3, 3**k - 3
        else:
            same, other = 1, len(partition_words(k)) - 1
        updated = Counter()
        for d, n in counts.items():
            updated[d + 2] += n * same
            if other:
                updated[d + 3] += n * other
        counts = updated
    return counts


@cache
def block_maps():
    """All permutations of the three groups and the three blocks in each group."""
    return tuple(tuple(3 * groups[b // 3] + within[b // 3][b % 3] for b in range(9))
                 for groups in PERMS for within in product(PERMS, repeat=3))


def maps_between(old, new):
    indices = {triple: i for i, triple in enumerate(new)}
    for blocks in block_maps():
        images = [tuple(sorted(blocks[b] for b in t)) for t in old]
        if all(t in indices for t in images):
            yield blocks, tuple(indices[t] for t in images)


@cache
def renamed_members(word):
    order = tuple(dict.fromkeys((*word, *SLOTS)))
    rename = tuple(order.index(x) for x in SLOTS)
    encoded = tuple(rename[x] for x in word)
    changes = tuple(rename[INCLUDED[x][0]] > rename[INCLUDED[x][1]] for x in word)
    return encoded, changes, rename


def member_form(through, choices):
    """The remaining swaps at constant-pair blocks act together on their parities."""
    normalized = []
    phase_adjustment = 0
    residual = {0}
    for ts, word in zip(through, choices):
        new, changes, _ = renamed_members(word)
        normalized.append(new)
        for t, changed in zip(ts, changes):
            if changed:
                phase_adjustment ^= 1 << t
        if word and len(set(word)) == 1:
            incident_mask = sum(1 << i for i in ts)
            residual |= {x ^ incident_mask for x in residual}
    return tuple(normalized), phase_adjustment, tuple(sorted(residual))


def block_action(old_inc, new_inc, choice, blocks, triples):
    moved = [None] * 9
    for b, ts in enumerate(old_inc):
        destination = blocks[b]
        omitted = dict(zip((triples[t] for t in ts), choice[b]))
        moved[destination] = tuple(omitted[t] for t in new_inc[destination])
    return member_form(new_inc, tuple(moved))


@cache
def phase_table(triples):
    return tuple(sum(((p >> i) & 1) << j for i, j in enumerate(triples))
                 for p in range(1 << len(triples)))


def named_weight(choice):
    return prod(3 if len(set(word)) == 1 else 6 for word in choice if word)


def used_count(choice):
    return sum(2 if len(set(word)) == 1 else 3 for word in choice if word)


def as_laws(binding, through, choices, parity):
    omitted = [dict(zip(ts, word)) for ts, word in zip(through, choices)]
    laws = set()
    for t, triple in enumerate(binding):
        for bits in product((0, 1), repeat=3):
            if sum(bits) % 2 == ((parity >> t) & 1):
                laws.add(tuple(3 * b + INCLUDED[omitted[b][t]][bit]
                               for b, bit in zip(triple, bits)))
    return laws


def read_laws(laws):
    """Recover each cover's omitted members and parity directly from its four laws."""
    groups = defaultdict(list)
    for law in laws:
        law = sorted(law)
        groups[tuple(x // 3 for x in law)].append(tuple(x % 3 for x in law))
    binding = tuple(sorted(groups))
    choices = [[] for _ in range(9)]
    parity = 0
    for i, triple in enumerate(binding):
        if len(groups[triple]) != 4 or len(set(groups[triple])) != 4:
            raise ValueError("The number of distinct laws on a triple differs from four")
        pairs = [sorted(values) for values in map(set, zip(*groups[triple]))]
        if any(len(pair) != 2 for pair in pairs):
            raise ValueError("A block uses a different number of members")
        signs = {sum(pair.index(x) for x, pair in zip(law, pairs)) % 2 for law in groups[triple]}
        if len(signs) != 1:
            raise ValueError("A four-law set mixes the two parities")
        parity |= signs.pop() << i
        for b, pair in zip(triple, pairs):
            choices[b].append(next(x for x in SLOTS if x not in pair))
    return binding, tuple(map(tuple, choices)), parity


def check_raw_action(binding, through, choice, blocks, triples, parity):
    """Compare the affine action with relabelling an actual list of raw laws."""
    laws = as_laws(binding, through, choice, parity)
    assert read_laws(laws) == (binding, choice, parity)
    res = block_action(through, through, choice, blocks, triples)
    new_choice, flip, residual = res
    target_phase = phase_table(triples)[parity] ^ flip
    for swap_free in (False, True):
        rename = {}
        for b, ts in enumerate(through):
            b2 = blocks[b]
            omits = dict(zip((triples[t] for t in ts), choice[b]))
            word = tuple(omits[t] for t in through[b2])
            local = renamed_members(word)[2]
            for v in SLOTS:
                j = local[v]
                if swap_free and word and len(set(word)) == 1 and j != 0:
                    j = 3 - j
                rename[3 * b + v] = 3 * b2 + j
        moved = [tuple(sorted(rename[x] for x in law)) for law in laws]
        top, got_choice, got_parity = read_laws(moved)
        assert (top, got_choice) == (binding, new_choice)
        assert (got_parity ^ target_phase) in (residual if swap_free else (0,))


def full_classes(binding, through, choices, upper):
    lookup = {}
    histogram = Counter()
    by_d = Counter()
    fixed_upper = 0
    named_by_d = Counter()
    raw_checks = 0
    m = len(binding)
    for number, choice in enumerate(choices):
        d = used_count(choice)
        residual = member_form(through, choice)[2]
        fixed_upper += (1 << m) // len(residual)
        blocks, triples = upper[number % len(upper)]
        check_raw_action(binding, through, choice, blocks, triples, number % (1 << m))
        raw_checks += 1
        if (choice, 0) in lookup and all((choice, p) in lookup for p in range(1 << m)):
            continue
        images = []
        for blocks, triples in upper:
            c, flip, residual = block_action(through, through, choice, blocks, triples)
            images.append((c, phase_table(triples), flip, residual))
        for p in range(1 << m):
            key = choice, p
            if key in lookup:
                continue
            orbit = {(c, perm[p] ^ flip ^ s) for c, perm, flip, res in images for s in res}
            assert key == min(orbit) and all(x not in lookup for x in orbit)
            for x in orbit:
                lookup[x] = key
            size = len(orbit)
            named_size = size * named_weight(choice)
            assert (len(upper) * 6**9) % named_size == 0
            histogram[size] += 1
            by_d[d] += 1
            named_by_d[d] += named_size
    assert len(lookup) == len(choices) * (1 << m)
    return lookup, {"fixed_binding_blocks_member_orbits": fixed_upper,
                    "full_orbits": sum(histogram.values()),
                    "full_orbits_by_distinctions": dict(sorted(by_d.items())),
                    "normalized_rows_per_full_orbit": dict(sorted(histogram.items())),
                    "raw_law_relabellings_checked_in_two_member_orders": raw_checks}, named_by_d


def examine(class_id, class_row, recorded):
    binding = representation(class_row)
    through = incidences(binding)
    m = len(binding)
    target = 4 * m + 1
    parities = 1 << m
    normalized = count_by_distinctions(through, False)
    named = count_by_distinctions(through, True)
    assert sum(named.values()) * parities == 54**m
    passing = {d: count for d, count in normalized.items() if d >= target}
    passed = sum(passing.values()) * parities
    row = {"class_index": class_id, "triples": m, "named_middle_bindings": class_row["members"],
           "block_degrees": list(map(len, through)), "required_distinctions": target,
           "maximum_distinctions": max(normalized), "parities_per_pair_choice": parities,
           "normalized_pair_choices_by_distinctions": dict(sorted(normalized.items())),
           "normalized_rows_before_take_count": parities * sum(normalized.values()),
           "normalized_rows_after_take_count": passed,
           "named_rows_before_take_count_per_middle_binding": 54**m,
           "named_rows_after_take_count_per_middle_binding": parities * sum(n for d, n in named.items() if d >= target)}
    if m <= 6:
        assert recorded[str(class_id)]["carriers"] == passed
    if not passed:
        row["full_orbits"] = row["fixed_binding_blocks_member_orbits"] = 0
        return row, {}
    upper = list(maps_between(binding, binding))
    assert len(upper) * class_row["members"] == len(block_maps())
    choices = [c for c in product(*(partition_words(len(ts)) for ts in through)) if used_count(c) >= target]
    assert Counter(map(used_count, choices)) == passing
    lookup, counts, named_by_d = full_classes(binding, through, choices, upper)
    assert named_by_d == {d: n * parities for d, n in named.items() if d >= target}
    row.update({"binding_symmetries": len(upper), **counts})
    saved = read(OUT / f"enumerate4_hits_{class_id}.json")
    log = read(OUT / f"enumerate4_{class_id}.log")
    assert log["class"] == class_id and log["carriers read"] == passed
    assert len(saved) == log["admitted"] + log["unknown"]
    row["recorded_growth_counts"] = {"admitted": log["admitted"], "unknown": log["unknown"], "hit_file_entries": len(saved)}
    return row, lookup


def locate(laws, entries):
    binding, choices, phase = read_laws(laws)
    through = incidences(binding)
    for class_id, (representative, lookup) in entries.items():
        if len(binding) != len(representative):
            continue
        found = set()
        for blocks, triples in maps_between(binding, representative):
            c, flip, residual = block_action(through, incidences(representative), choices, blocks, triples)
            p = phase_table(triples)[phase] ^ flip
            found.update(lookup[c, p ^ s] for s in residual)
        if found:
            assert len(found) == 1
            return class_id, found.pop()
    raise ValueError("Earlier carrier has no represented class")


def earlier_targets(entries, pilot):
    previous = STUDY.parent / "LAY-TWO-20261201-001"
    read_blocks = (0, 1, 3, 4, 6, 7)
    group = defaultdict(list)
    for row in read(previous / "out/binding16.json"):
        laws = [tuple(3 * read_blocks[x // 3] + x % 3 for x in law) for law in row["laws"]]
        group[locate(laws, entries)].append(row["layout"])
    assert len(group) == 5 and sorted(map(len, group.values())) == [1, 1, 4, 4, 6]
    answer = {"earlier_four_cover_layouts_by_full_class": sorted(group.values())}
    if not pilot:
        path = STUDY.parent / "TWO-STACK-20261130-001/out/four.json"
        source = read(path)["knots"]
        idx, (omitted, phase) = locate(source, entries)
        answer["earlier_24_knot_carrier"] = {"source": "TWO-STACK-20261130-001/out/four.json",
            "middle_class_index": idx, "full_class_omitted_members": omitted,
            "full_class_parity_integer_low_bit_on_first_sorted_triple": phase,
            "normalized_rows_equivalent_to_named_carrier": list(entries[idx][1].values()).count((omitted, phase))}
    return answer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="600 four-subsets and the four-triple class")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    counts = four_covers(args.pilot)
    mini = read(OUT / "minimal.json")["classes"]
    observed = read(OUT / "bindcheck.json")
    rows = []
    entries = {}
    for i, class_row in enumerate(mini[:1] if args.pilot else mini):
        row, lookup = examine(i, class_row, observed)
        rows.append(row)
        if lookup:
            entries[i] = representation(class_row), lookup
    totals = {}
    for size in sorted({r["triples"] for r in rows}):
        part = [r for r in rows if r["triples"] == size]
        totals[size] = {"middle_classes": len(part),
                        "middle_classes_with_rows": sum(bool(r["full_orbits"]) for r in part),
                        "normalized_rows_before_take_count": sum(r["normalized_rows_before_take_count"] for r in part),
                        "normalized_rows_after_take_count": sum(r["normalized_rows_after_take_count"] for r in part),
                        "named_rows_before_take_count_all_middle_bindings": sum(r["named_rows_before_take_count_per_middle_binding"] * r["named_middle_bindings"] for r in part),
                        "named_rows_after_take_count_all_middle_bindings": sum(r["named_rows_after_take_count_per_middle_binding"] * r["named_middle_bindings"] for r in part),
                        "fixed_binding_blocks_member_orbits": sum(r["fixed_binding_blocks_member_orbits"] for r in part),
                        "full_orbits": sum(r["full_orbits"] for r in part)}
    result = {"pilot": args.pilot, "four_law_local_check": counts,
              "counting": {"normalized_rows": "One middle binding per class, one tuple per equality pattern of omitted members in each block, every parity.",
                           "named_rows": "All member labels distinct. Across named middle bindings, all group and block labels are retained as well.",
                           "fixed_binding_blocks_member_orbits": "After the take count, count all independent permutations of members in each block with the middle binding and its blocks fixed.",
                           "full_orbits": "After the take count and every permutation of groups, blocks within groups, and members within blocks."},
              "by_size": totals, "earlier_targets": earlier_targets(entries, args.pilot), "by_middle_class": rows}
    output = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(output)
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
