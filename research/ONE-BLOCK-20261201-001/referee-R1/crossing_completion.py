"""Complete a maximum sign-containing crossing family on every positive stage."""

import argparse
from collections import Counter
import gzip
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver

from crossing_sets import HERE, RAW, bits, block_mask, crossing_laws, incidence, named_masks, placements


def maximum_families(triples, size):
    assert size in (2, 3)
    separated, sign, doubled = incidence(triples)
    adjacent = [a | b | c for a, b, c in zip(separated, sign, doubled)]
    for i, signed in enumerate(sign):
        for j in bits(signed & (-2 << i)):
            if size == 2:
                yield [triples[i], triples[j]]
                continue
            for k in bits(adjacent[i] & adjacent[j]):
                if any(sign[k] & (1 << m) and tuple(sorted((m, k))) < (i, j) for m in (i, j)):
                    continue
                yield [triples[m] for m in (i, j, k)]


def fill_blocks(available, needed, conflicts, previous=0):
    if needed == 0:
        yield ()
        return
    if available.bit_count() < 3 * needed:
        return
    for a, b, c in combinations(bits(available), 3):
        block = (1 << a) | (1 << b) | (1 << c)
        if block <= previous or conflicts[a] & ((1 << b) | (1 << c)) or conflicts[b] & (1 << c):
            continue
        for more in fill_blocks(available ^ block, needed - 1, conflicts, block):
            yield (block, *more)


def read_bits(raw, groups):
    lower = [int((raw & block).bit_count() >= 2) for group in groups for block in group]
    return lower + [int(sum(lower[3*i:3*i+3]) >= 2) for i in range(3)]


def verify_word(raw, laws):
    return all(0 < (law & raw).bit_count() < law.bit_count() for law in laws)


def local_readings(stage, groups):
    """Test 9 lower and 3 upper readings using actual stage states and paired witnesses."""
    raw_names = sorted(set().union(*stage))
    ids = {name: i + 1 for i, name in enumerate(raw_names)}
    laws = [block_mask(law) for law in stage]
    clauses = []
    for law in stage:
        literals = [ids[name] for name in law]
        clauses.extend((literals, [-i for i in literals]))

    readings = list(range(len(ids) + 1, len(ids) + 13))
    inputs = [[ids[x] for x in bits(block)] for group in groups for block in group]
    inputs.extend(readings[i:i+3] for i in (0, 3, 6))
    for variable, members in zip(readings, inputs):
        for a, b in combinations(members, 2):
            clauses.extend(([-a, -b, variable], [a, b, -variable]))
    offset = readings[-1]
    second = [[lit + offset if lit > 0 else lit - offset for lit in clause] for clause in clauses]
    selectors = [2 * offset + j + 1 for j in range(len(stage))]
    for select, law in zip(selectors, stage):
        for name in law:
            v = ids[name]
            second.extend(([-select, -v, v+offset], [-select, v, -(v+offset)]))

    def raw_word(model, shift):
        return sum(1 << name for name, var in ids.items() if model[var+shift-1] > 0)

    pairs = []
    failures = []
    covered = [set() for _ in readings]
    images = {}
    with Solver(bootstrap_with=clauses + second) as query:
        for word in product((0, 1), repeat=3):
            wanted = [v if bit else -v for v, bit in zip(readings[9:], word)]
            if query.solve(assumptions=wanted):
                raw = raw_word(query.get_model(), 0)
                assert verify_word(raw, laws) and read_bits(raw, groups)[9:] == list(word)
                images["".join(map(str, word))] = hex(raw)
        for r, variable in enumerate(readings):
            for j, sel in enumerate(selectors):
                if j in covered[r]:
                    continue
                if not query.solve(assumptions=[sel, -variable, variable + offset]):
                    failures.append((r, j))
                    continue
                model = query.get_model()
                a, b = raw_word(model, 0), raw_word(model, offset)
                assert verify_word(a, laws) and verify_word(b, laws)
                values_a, values_b = read_bits(a, groups), read_bits(b, groups)
                shared = {i for i, law in enumerate(laws) if not (law & (a ^ b))}
                assert j in shared and values_a[r] != values_b[r]
                for m in range(len(readings)):
                    if values_a[m] != values_b[m]:
                        covered[m].update(shared)
                pairs.append([hex(a), hex(b)])
    assert len(failures) + sum(map(len, covered)) == 12 * len(stage)
    return {"local_ambiguity_checks": len(stage) * 12,
            "local_failures_as_reading_and_law_index": failures,
            "verifying_raw_pairs_hex": pairs, "raw_witnesses_by_top_word_hex": images}


def complete(stage, triples, size):
    raw = sorted(set().union(*stage))
    all_names = block_mask(raw)
    conflicts = {v: 0 for v in raw}
    for law in stage:
        mask = block_mask(law)
        for v in law:
            conflicts[v] |= mask
    examined = 0
    completed = 0
    first_structural = None
    for family in maximum_families(triples, size):
        grouping = next(placements(family), None)
        if grouping is None:
            continue
        examined += 1
        used = set().union(*family)
        left = all_names
        for b in used:
            left &= ~b
        # Structural fillers fit any legal placement of this family. No crossing
        # requirement is imposed on an unused slot.
        for extras in fill_blocks(left, 9 - len(used), conflicts):
            extra_iter = iter(extras)
            filled = [g + tuple(next(extra_iter) for _ in range(3-len(g))) for g in grouping]
            flat = [b for g in filled for b in g]
            assert len(flat) == 9 and sum(map(int.bit_count, flat)) == 27
            assert all(not (b & c) for b, c in combinations(flat, 2))
            assert all((block_mask(law) & block).bit_count() <= 1 for block in flat for law in stage)
            placed = crossing_laws(family, filled)
            assert {tuple(sorted(filled[i][s] for i, s in enumerate(law))) for law in placed} == set(family)
            local = local_readings(stage, filled)
            completed += 1
            record = {"structural_completion": True, "max_family": len(family),
                      "max_families_examined": examined, "full_groupings_checked": completed,
                      "strict_triples": [[list(bits(b)) for b in t] for t in family],
                      "groups": [[list(bits(b)) for b in g] for g in filled],
                      "crossing_slot_indices": placed, "extra_blocks": [list(bits(b)) for b in extras],
                      **local}
            if not local["local_failures_as_reading_and_law_index"]:
                return record
            if first_structural is None:
                first_structural = record
            # One structural completion already certifies the maximum. Try the
            # next maximum family if this particular filling has local readings.
            break
    if first_structural is not None:
        first_structural.update(max_families_examined=examined, full_groupings_checked=completed)
        return first_structural
    return {"structural_completion": False, "max_family": size, "max_families_examined": examined,
            "full_groupings_checked": completed}


def key(row):
    return row["form"], row["start"], row["round"]


def verify_saved(row, stage, strict, maximum):
    """Read the saved certificate without querying the solver or searching for a grouping."""
    assert row["structural_completion"] and row["max_family"] == maximum
    groups = [[set(b) for b in group] for group in row["groups"]]
    flat = [b for group in groups for b in group]
    assert len(groups) == 3 and all(len(g) == 3 for g in groups)
    assert len(set.union(*flat)) == 27 and all(len(b) == 3 for b in flat)
    assert all(len(b.intersection(law)) <= 1 for law in stage for b in flat)
    strict = {tuple(sorted(map(tuple, t))) for t in strict}
    declared = [tuple(sorted(map(tuple, t))) for t in row["strict_triples"]]
    assert len(set(declared)) == maximum and all(t in strict for t in declared)
    assert any(len(set(a).intersection(b)) == 1 for a, b in combinations(declared, 2))
    realized = [tuple(sorted(tuple(sorted(groups[g][s])) for g, s in enumerate(places)))
                for places in row["crossing_slot_indices"]]
    assert declared == realized
    names = set().union(*stage)
    assert set.union(*flat).issubset(names)

    def decode(word):
        ones = set(bits(int(word, 16)))
        assert ones.issubset(names)
        assert all(0 < len(ones.intersection(law)) < len(law) for law in stage)
        lower = [int(len(ones & b) >= 2) for b in flat]
        upper = [int(sum(lower[i:i+3]) >= 2) for i in (0, 3, 6)]
        return ones, lower + upper

    checks = [set() for _ in range(12)]
    for word_a, word_b in row["verifying_raw_pairs_hex"]:
        a, values_a = decode(word_a)
        b, values_b = decode(word_b)
        agree = {j for j, law in enumerate(stage) if a.intersection(law) == b.intersection(law)}
        for i, (u, v) in enumerate(zip(values_a, values_b)):
            if u != v:
                checks[i].update(agree)
    assert all(len(checked) == len(stage) for checked in checks)
    assert row["local_ambiguity_checks"] == 12 * len(stage)
    images = row["raw_witnesses_by_top_word_hex"]
    assert len(images) == 8
    for word, raw in images.items():
        assert "".join(map(str, decode(raw)[1][9:])) == word
    return 12 * len(stage)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--inventory", type=Path, default=HERE / "recount_triples.jsonl.gz")
    parser.add_argument("--pick", action="append")
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    counts = json.loads((HERE / "crossing_counts.json").read_text())["rows"]
    wanted = {tuple(r["key"]): r["max_with_sign"] for r in counts if r["max_with_sign"] > 0}
    if args.pick:
        wanted = {k: s for k, s in wanted.items() if ",".join(map(str, k)) in args.pick}
    with gzip.open(RAW / "later_stages.jsonl.gz", "rt") as stream:
        raw = {key(r): r["stage"] for r in map(json.loads, stream) if key(r) in wanted}
    if args.verify_only:
        saved = {tuple(r["key"]): r for r in json.loads(args.output.read_text())["rows"]}
        assert saved.keys() == wanted.keys()
        verified = {}
        with gzip.open(args.inventory, "rt") as stream:
            for item in map(json.loads, stream):
                k = key(item)
                if k in wanted:
                    verified[k] = verify_saved(saved[k], raw[k], item["triples"], wanted[k])
        assert verified.keys() == wanted.keys()
        print(len(verified), "rosters and", sum(verified.values()), "single-law checks verified from saved raw states")
        return
    rows = []
    with gzip.open(args.inventory, "rt") as stream:
        for row in map(json.loads, stream):
            k = key(row)
            if k in wanted:
                result = complete(raw[k], named_masks(row["triples"]), wanted[k])
                rows.append(dict(key=k, **result))
    assert {r["key"] for r in rows} == set(wanted)
    success = [r for r in rows if r["structural_completion"]]
    out = {"positive_stages": len(wanted), "structural_completions": len(success),
           "complete_and_all_twelve_readings_nonlocal": sum(not r["local_failures_as_reading_and_law_index"] for r in success),
           "actual_top_images_by_size": dict(Counter(len(r["raw_witnesses_by_top_word_hex"]) for r in success)),
           "maxima_realized": dict(Counter(r["max_family"] for r in success)),
           "wall_seconds": round(perf_counter() - start, 3), "rows": rows}
    args.output.write_text(json.dumps(out, separators=(",", ":")) + "\n")
    print({k:v for k,v in out.items() if k != "rows"}, flush=True)


if __name__ == "__main__":
    main()
