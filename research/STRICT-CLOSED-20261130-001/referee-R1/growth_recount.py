"""Recount strict majority opportunities on the census and built-start replays."""

import argparse
from collections import Counter, defaultdict
from dataclasses import replace
from functools import cache
from hashlib import sha256
from itertools import combinations, permutations
import json
from pathlib import Path
from random import Random
import resource
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
CENSUS = RESEARCH / "FORBID-EDITS-20261126-001/starts.json"
CLOSURES = RESEARCH / "CLOSED-BY-CUTS-20261127-001/out"
COMPARISON = HERE.parent / "out/strict_closed.json"
sys.path.insert(0, str(RESEARCH / "NAE-LAYER-20261127-001/referee-R1"))
from growth_rule import GrowthLimit, advance, holders, supports_of


LAWS = ("ordinary", "one_fewer", "arity_floor")
BUILT_START = ((0, 1, 2), (0, 1, 3), (3, 6, 7), (4, 6, 8), (5, 7, 8))
CLOSING_BIRTH = (2, 4, 5)
GROWTH_FIELDS = ("start", "closed after round", "status", "knots", "start knots", "distinctions", "places")


def next_round(stage, law):
    proposal = advance(stage, max_births=2048, search_limit=100000)
    if proposal.status != "funded" or law == "ordinary":
        return proposal
    births = []
    for birth in proposal.births:
        floor = max(0, 3 - len(birth.parents))
        kept = floor if law == "arity_floor" else max(floor, len(birth.fresh) - 1)
        births.append(replace(birth, fresh=birth.fresh[:kept]))
    return replace(proposal, supports=stage + tuple(b.inputs + b.fresh for b in births), births=tuple(births))


@cache
def columns(width):
    size = (1 << width) // 8
    parts = [bytes([value]) * size for value in (0xAA, 0xCC, 0xF0)]
    for index in range(3, width):
        run = 1 << (index - 3)
        parts.append((bytes(run) + bytes([0xFF]) * run) * (size // (2 * run)))
    return (1 << (1 << width)) - 1, tuple(int.from_bytes(part, "little") for part in parts)


def law_failures(supports, bits, full):
    failures = []
    for support in supports:
        ones = zeros = full
        for index in support:
            ones &= bits[index]
            zeros &= full ^ bits[index]
        failures.append(ones | zeros)
    return failures


def mixed_fiber(ones, zeros, shared, bits):
    if not ones or not zeros:
        return False
    if not shared:
        return True
    first, *rest = shared
    return mixed_fiber(ones & bits[first], zeros & bits[first], rest, bits) or mixed_fiber(
        ones & ~bits[first], zeros & ~bits[first], rest, bits
    )


def jointly_unread(block, majority, allowed, supports, bits, full):
    ones, zeros = majority & allowed, (full ^ majority) & allowed
    pivotal = []
    for index in block:
        stride = 1 << index
        if (full ^ bits[index]) & ((ones & (zeros >> stride)) | (zeros & (ones >> stride))):
            pivotal.append(index)
    # A strict block places at most one member at any knot. Two pivotal
    # members therefore provide a fixed-knot flip for every knot.
    if len(pivotal) >= 2:
        return True
    return all(
        any(index not in support for index in pivotal) or mixed_fiber(ones, zeros, support, bits)
        for support in supports
    )


def disjoint_successors(masks):
    return [sum(1 << j for j in range(i + 1, len(masks)) if not mask & masks[j]) for i, mask in enumerate(masks)]


def indices(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def count_triples(disjoint):
    return sum((row & disjoint[j]).bit_count() for row in disjoint for j in indices(row))


def without_each_law(failures, full):
    prefix = [0]
    for mask in failures:
        prefix.append(prefix[-1] | mask)
    suffix = 0
    exactly_one = []
    for i in reversed(range(len(failures))):
        exactly_one.append(failures[i] & (full ^ (prefix[i] | suffix)))
        suffix |= failures[i]
    return tuple(reversed(exactly_one))


@cache
def strict_readings(stage, start_knots):
    names = tuple(sorted(holders(stage)))
    result = {
        "distinctions": len(names), "strict blocks": 0, "nonconstant and single-knot-unread blocks": 0,
        "strict disjoint triples": 0, "eligible disjoint triples": 0, "without 000 or 111": 0,
        "strict bound triples": 0, "with every law needed": 0, "with a birth needed": 0, "examples": [],
    }
    for_position = {name: i for i, name in enumerate(names)}
    supports = tuple(tuple(for_position[name] for name in support) for support in stage)
    coheld = {p for support in supports for p in combinations(sorted(support), 2)}
    blocks = [block for block in combinations(range(len(names)), 3) if all(p not in coheld for p in combinations(block, 2))]
    masks = [sum(1 << index for index in block) for block in blocks]
    result["strict blocks"] = len(blocks)
    result["strict disjoint triples"] = count_triples(disjoint_successors(masks))
    full, bits = columns(len(names))
    failures = law_failures(supports, bits, full)
    missed = 0
    for failure in failures:
        missed |= failure
    allowed = full ^ missed
    result["allowed assignments"] = allowed.bit_count()
    if not allowed:
        return result

    kept_blocks, kept_masks, columns_for_blocks = [], [], []
    for block, mask in zip(blocks, masks, strict=True):
        a, b, c = (bits[i] for i in block)
        majority = (a & b) | (a & c) | (b & c)
        if jointly_unread(block, majority, allowed, supports, bits, full):
            kept_blocks.append(block)
            kept_masks.append(mask)
            columns_for_blocks.append(majority)
    result["nonconstant and single-knot-unread blocks"] = len(kept_blocks)
    disjoint = disjoint_successors(kept_masks)
    result["eligible disjoint triples"] = count_triples(disjoint)

    # These assignments only dismiss triples with a witnessed 111. Every
    # survivor is decided against the complete allowed truth table below.
    pick = Random(49).sample(range(1 << len(names)), min(1024, 1 << len(names)))
    sampled = [world for world in pick if allowed >> world & 1]
    quick = [sum(1 << i for i, world in enumerate(sampled) if (world & mask).bit_count() >= 2) for mask in kept_masks]
    majorities_on_allowed = [majority & allowed for majority in columns_for_blocks]
    deletions = without_each_law(failures, full)
    hits = []
    for i, row in enumerate(disjoint):
        for j in indices(row):
            tail = row & disjoint[j]
            if not tail:
                continue
            quick_pair = quick[i] & quick[j]
            exact_pair = majorities_on_allowed[i] & majorities_on_allowed[j]
            for k in indices(tail):
                if (quick_pair & quick[k]) or (exact_pair & majorities_on_allowed[k]):
                    continue
                vote = tuple(columns_for_blocks[p] for p in (i, j, k))
                assert not allowed & ~(vote[0] | vote[1] | vote[2])
                result["without 000 or 111"] += 1
                witnesses = {}
                for word in range(1, 7):
                    worlds = allowed
                    for pos, majority in enumerate(vote):
                        worlds &= majority if word & (1 << (2 - pos)) else full ^ majority
                    if worlds:
                        witnesses[f"{word:03b}"] = world_values(worlds, names)
                if len(witnesses) != 6:
                    continue
                both_equal = (vote[0] & vote[1] & vote[2]) | (full ^ (vote[0] | vote[1] | vote[2]))
                needed = {q: world_values(worlds & both_equal, names) for q, worlds in enumerate(deletions) if worlds & both_equal}
                hits.append({
                    "blocks": [[names[p] for p in kept_blocks[column]] for column in (i, j, k)],
                    "laws needed": list(needed), "a birth needed": any(q >= start_knots for q in needed),
                    "allowed word witnesses": witnesses, "deletion witnesses": needed,
                })
    result["strict bound triples"] = len(hits)
    result["with every law needed"] = sum(len(hit["laws needed"]) == len(stage) for hit in hits)
    result["with a birth needed"] = sum(hit["a birth needed"] for hit in hits)
    result["examples"] = hits
    return result


def world_values(worlds, names):
    word = (worlds & -worlds).bit_length() - 1
    return [name for q, name in enumerate(names) if word & (1 << q)]


def archived_comparison(raw, replayed):
    checked = 0
    for law in LAWS[1:]:
        for chunk in range(8):
            rows = raw[law, chunk]
            expected_rows = [{field: row[field] for field in GROWTH_FIELDS} for row in rows[:-1]]
            observed_rows, observed_tally = replayed[law, chunk]
            if expected_rows != observed_rows or rows[-1] != {"tally": observed_tally}:
                raise AssertionError((law, chunk, expected_rows, observed_rows, rows[-1], observed_tally))
            checked += len(expected_rows)
    return {"raw chunks": 16, "complete growth rows": checked, "terminal tallies": 16, "fields": GROWTH_FIELDS}


def closure_result(rows):
    return {
        "closed stages": len(rows), "fewer than nine distinctions": sum(row["distinctions"] < 9 for row in rows),
        "read": sum(row["distinctions"] >= 9 for row in rows),
        "with a strict bound triple": sum(row["strict bound triples"] > 0 for row in rows),
        "with a birth needed": sum(row["with a birth needed"] > 0 for row in rows),
        "stages with a structurally strict disjoint triple": sum(row["strict disjoint triples"] > 0 for row in rows),
        "stages with an eligible disjoint triple": sum(row["eligible disjoint triples"] > 0 for row in rows),
        "structurally strict disjoint triples": sum(row["strict disjoint triples"] for row in rows),
        "eligible disjoint triples": sum(row["eligible disjoint triples"] for row in rows),
        "triples excluding 000 and 111": sum(row["without 000 or 111"] for row in rows),
        "birth-deletion tests reached": sum(row["strict bound triples"] for row in rows),
    }


def live_components(stage, last_births):
    """Classify the only data the following round can use from these births."""
    live = {b.knot: b for b in last_births if b.fresh}
    owners = holders(stage)
    loose = {name for name, owner in owners.items() if len(owner) == 1}
    assert loose == {name for b in live.values() for name in b.fresh}
    assert all(owner[0] not in live or owner[1] not in live for owner in owners.values() if len(owner) == 2)
    neighbors = {
        knot: {other for other, obs in live.items() if other != knot and set(birth.parents).intersection(obs.parents)}
        for knot, birth in live.items()
    }
    unseen = set(live)
    components = []
    while unseen:
        pending = {min(unseen)}
        component = set()
        while pending:
            knot = pending.pop()
            component.add(knot)
            pending.update(neighbors[knot] - component)
        unseen.difference_update(component)
        components.append(tuple(sorted((len(live[knot].parents), len(live[knot].fresh)) for knot in component)))
    return tuple(sorted(components))


def built_census_aliases(archive):
    size = len(BUILT_START)
    ownership = holders(BUILT_START)
    shared = Counter(tuple(knots) for knots in ownership.values() if len(knots) == 2)
    loose = Counter(knots[0] for knots in ownership.values() if len(knots) == 1)
    relabelings = set()
    for perm in permutations(range(size)):
        meetings = tuple(sorted((*sorted((perm[a], perm[b])), count) for (a, b), count in shared.items()))
        reserves = tuple(loose[perm.index(knot)] for knot in range(size))
        relabelings.add((meetings, reserves))
    return [
        {"census start": index, "supports": supports_of(row)}
        for index, row in enumerate(archive) if row[0] == size and (tuple(map(tuple, row[1])), tuple(row[2])) in relabelings
    ]


def start_is_connected(supports):
    adjacent = defaultdict(set)
    for knots in holders(supports).values():
        if len(knots) == 2:
            a, b = knots
            adjacent[a].add(b)
            adjacent[b].add(a)
    reached = {0}
    pending = [0]
    while pending:
        new = adjacent[pending.pop()] - reached
        reached.update(new)
        pending.extend(new)
    return len(reached) == len(supports)


def census(archive, ids, raw, expected_s3, *, pilot):
    start_sizes = Counter()
    terminals = {law: Counter() for law in LAWS}
    at_six = {law: Counter() for law in LAWS}
    closed_after = {law: [] for law in LAWS}
    by_round = {law: defaultdict(Counter) for law in LAWS}
    replayed = {(law, chunk): ([], Counter()) for law in LAWS[1:] for chunk in range(8)}
    initial_closed = []
    exact_closures = defaultdict(dict)
    zero_fresh = {law: Counter() for law in LAWS}
    limit_hits = []
    live_after_six = {law: [] for law in LAWS}
    mixed_pairs_after_six = {law: Counter() for law in LAWS[1:]}
    unclassified_live_after_six = {law: [] for law in mixed_pairs_after_six}

    for index in ids:
        start = supports_of(archive[index])
        assert start_is_connected(start), index
        start_sizes[len(start)] += 1
        for law in LAWS:
            stage = start
            last_births = ()
            label = None
            for r in range(7):
                owners = holders(stage)
                loose_count = sum(len(knots) == 1 for knots in owners.values())
                counts = by_round[law][r]
                counts.update({"formed": 1, "open": bool(loose_count), "closed": not loose_count})
                counts["maximum imposed laws"] = max(counts["maximum imposed laws"], len(stage))
                counts["maximum distinctions"] = max(counts["maximum distinctions"], len(owners))
                if not loose_count:
                    label = f"closed at round {r}"
                    if r == 0:
                        if law == LAWS[0]:
                            initial_closed.append({"census start": index, "imposed laws": len(stage), "distinctions": len(owners)})
                        assert len(stage) <= 5
                    else:
                        row = {
                            "start": f"census {index}", "closed after round": r, "status": "closed", "knots": len(stage),
                            "start knots": len(start), "distinctions": len(owners), "places": sorted(map(len, stage)),
                        }
                        closed_after[law].append(row | strict_readings(stage, len(start)))
                        exact_closures[law][index] = stage
                        if law in LAWS[1:] and r < 6:
                            replayed[law, index % 8][0].append(row)
                    break
                try:
                    growth = next_round(stage, law)
                except GrowthLimit as limit:
                    label = f"resource limit at round {r}"
                    limit_hits.append({"law": law, "census start": index, "round": r, "reason": str(limit)})
                    break
                if r == 6:
                    at_six[law][growth.status] += 1
                    if growth.status == "funded":
                        live_after_six[law].append(index)
                        if law in mixed_pairs_after_six:
                            components = live_components(stage, last_births)
                            if components and all(component == ((1, 2), (2, 1)) for component in components):
                                mixed_pairs_after_six[law][len(components)] += 1
                            else:
                                unclassified_live_after_six[law].append({"census start": index, "components": components})
                if growth.status == "stalled":
                    label = f"stalled at round {r}"
                    break
                assert growth.status == "funded"
                if r == 6:
                    label = f"open through round {r}"
                    break
                zero_fresh[law][r + 1] += sum(not birth.fresh for birth in growth.births)
                stage = growth.supports
                last_births = growth.births
            assert label is not None
            terminals[law][label] += 1
            if law in LAWS[1:]:
                if r >= 6:
                    raw_label = "funded through round 6"
                elif label.startswith("closed"):
                    raw_label = "closed by growth" if r else "closed at round 0, no loose"
                else:
                    raw_label = label
                replayed[law, index % 8][1][raw_label] += 1

    before_six = {law: closure_result(rows) for law, rows in closed_after.items()}
    for law in LAWS[1:]:
        if not pilot:
            for key, value in expected_s3[law].items():
                if key != "examples":
                    assert before_six[law][key] == value, (law, key, before_six[law][key], value)
            assert not expected_s3[law]["examples"]
    archive_check = None if pilot else archived_comparison(raw, replayed)
    a129, a130 = (exact_closures[law] for law in LAWS[1:])
    return {
        "case source SHA256": sha256(CENSUS.read_bytes()).hexdigest(), "census starts by imposed-law count": start_sizes,
        "last planned round": 6, "terminal outcomes": terminals, "stages by round": by_round,
        "open round six availability for following round": at_six,
        "distinct starts funded at round six": {law: len(values) for law, values in live_after_six.items()},
        "funded round-six roster identical between A129 and A130": live_after_six["one_fewer"] == live_after_six["arity_floor"],
        "funded round-six starts by number of repeatable live pairs": mixed_pairs_after_six,
        "funded round-six starts without only repeatable live pairs": unclassified_live_after_six,
        "births with no fresh distinctions by round": zero_fresh, "resource limits reached": limit_hits,
        "closed at round zero": {
            "counts by imposed laws": Counter(row["imposed laws"] for row in initial_closed),
            "counts by distinctions": Counter(row["distinctions"] for row in initial_closed),
            "with at least nine distinctions": sum(row["distinctions"] >= 9 for row in initial_closed),
            "strict disjoint triples": 0,
            "reason": "Nine read distinctions would occupy eighteen places in a closed stage, with at most three read places per law. All starts have at most five laws.",
        },
        "new closures through round six": before_six,
        "new closure roster and ordered supports identical between A129 and A130": a129 == a130,
        "raw growth record comparison": archive_check, "closure rows per law": closed_after,
    }


def comparison_fields(result):
    return {key: result[key] for key in ("distinctions", "strict bound triples", "with every law needed", "with a birth needed")}


def built_check(expected):
    built = strict_readings(BUILT_START + (CLOSING_BIRTH,), len(BUILT_START))
    check = comparison_fields(built)
    check["examples"] = [
        {key: hit[key] for key in ("blocks", "laws needed", "a birth needed")} for hit in built["examples"]
    ][:2]
    assert check == expected["built, (2,4,5) as a birth"], (check, expected)
    result = {"start supports": BUILT_START, "supplied closing birth": CLOSING_BIRTH, "supplied closure": built}
    for law in LAWS:
        stage = BUILT_START
        enriched, observed = [], []
        for r in range(1, 7):
            growth = next_round(stage, law)
            if growth.status != "funded":
                row = {"stopped": growth.status, "after round": r - 1}
                observed.append(row)
                enriched.append(row | {"shortages": growth.shortages,
                                       "short knot supports": {knot: stage[knot] for knot in growth.shortages}})
                break
            stage = growth.supports
            owners = holders(stage)
            row = {
                "round": r, "knots": len(stage), "loose": sum(len(knots) == 1 for knots in owners.values()),
                "births": [list(birth.inputs) + [f"fresh {len(birth.fresh)}"] for birth in growth.births],
            }
            added = {"distinctions": len(owners), "birth parents": [b.parents for b in growth.births]}
            if len(owners) <= 22:
                checked = strict_readings(stage, len(BUILT_START))
                row.update(comparison_fields(checked))
                added["reading recount"] = checked
            observed.append(row)
            enriched.append(row | added)
        assert observed == expected[law], (law, observed, expected[law])
        result[law] = enriched
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    start_time = perf_counter()
    archive = json.loads(CENSUS.read_text())
    assert Counter(row[0] for row in archive) == {3: 61, 4: 1046, 5: 5968}
    observed = json.loads(COMPARISON.read_text())
    raw = {
        (law, chunk): [json.loads(line) for line in (CLOSURES / f"{law}_{chunk}.jsonl").read_text().splitlines()]
        for law in LAWS[1:] for chunk in range(8)
    }
    if args.pilot:
        ids = set(Random(418).sample(range(len(archive)), 24))
        for n in (6, 8, 9):
            large = sorted(
                (r["distinctions"], int(r["start"].split()[1]))
                for (law, _), rows in raw.items() if law == "one_fewer" for r in rows[:-1] if r["knots"] == n
            )
            ids.update(index for _, index in large[-3:])
        ids.update({0, 19, 24, 61, 1137, 3052})
        ids = sorted(ids)
    else:
        ids = range(len(archive))
    report = {
        "pilot": args.pilot, "census entries read": len(ids), "pilot census entries": ids if args.pilot else None,
        "built start and supplied closure": built_check(observed["S4 the ingredient"]),
        "census replay": census(archive, ids, raw, observed["S3 stages closed by the rival laws"], pilot=args.pilot),
    }
    report["built start and supplied closure"]["census representatives of the built start"] = built_census_aliases(archive)
    report["wall seconds"] = round(perf_counter() - start_time, 3)
    report["peak resident KiB"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    report["distinct input pairs to the exact reading search"] = strict_readings.cache_info().currsize
    if args.output:
        args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"census entries read": len(ids), "wall seconds": report["wall seconds"],
                      "peak resident KiB": report["peak resident KiB"],
                      "funded round-six starts by number of repeatable live pairs":
                          report["census replay"]["funded round-six starts by number of repeatable live pairs"],
                      "count of funded round-six starts lacking this certificate": {law: len(entries) for law, entries in
                          report["census replay"]["funded round-six starts without only repeatable live pairs"].items()},
                      "new closures": report["census replay"]["new closures through round six"]}))


if __name__ == "__main__":
    main()
