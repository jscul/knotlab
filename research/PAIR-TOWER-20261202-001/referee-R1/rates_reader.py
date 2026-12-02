"""Read strict triples from literal allowed states and check crossing bindings on free readings."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
import json
from pathlib import Path
import random
import resource
from time import perf_counter

import numpy as np
from pysat.solvers import Minisat22

from rates_audit import HERE, archived_rates, nae_clauses


def variables(size):
    """One integer column for each variable over all raw assignments."""
    total = 1 << size
    columns = [
        int.from_bytes(bytes((pattern,)) * (total // 8), "little")
        for pattern in (0xAA, 0xCC, 0xF0)
    ]
    for i in range(3, size):
        half = 1 << (i - 3)
        columns.append(int.from_bytes((bytes(half) + b"\xff" * half) * (total // (16 * half)), "little"))
    return columns


def bit_indices(bits):
    while bits:
        one = bits & -bits
        yield one.bit_length() - 1
        bits ^= one


def literal_triples(knots):
    size = max(knot[-1] for knot in knots) + 1
    if size < 9:
        return []
    cols = variables(size)
    allowed = (1 << (1 << size)) - 1
    conflicts = set()
    for knot in knots:
        x, y, z = (cols[i] for i in knot)
        allowed &= (x | y | z) & ~(x & y & z)
        conflicts.update(combinations(knot, 2))
    # Discard forbidden states before comparing any blocks.
    raw = np.frombuffer(allowed.to_bytes(1 << (size - 3), "little"), dtype=np.uint8)
    states = np.flatnonzero(np.unpackbits(raw, bitorder="little"))
    allowed = (1 << len(states)) - 1
    cols = [int.from_bytes(np.packbits((states >> i) & 1, bitorder="little").tobytes(), "little")
            for i in range(size)]
    observed_words = []
    for knot in knots:
        x, y, z = (cols[i] for i in knot)
        observed_words.append([allowed & ~x & y & ~z, allowed & ~x & y & z, allowed & ~x & ~y & z])

    blocks = []
    zeroes = []
    for block in combinations(range(size), 3):
        if conflicts.intersection(combinations(block, 2)):
            continue
        x, y, z = (cols[i] for i in block)
        one = allowed & ((x & y) | (x & z) | (y & z))
        zero = allowed ^ one
        if all(any(word & zero and word & one for word in local) for local in observed_words):
            blocks.append(sum(1 << i for i in block))
            zeroes.append(zero)

    apart = [0] * len(blocks)
    for i, first in enumerate(blocks):
        for j in range(i + 1, len(blocks)):
            if not first & blocks[j]:
                apart[i] |= 1 << j
    reads = []
    for i, first in enumerate(zeroes):
        for j in bit_indices(apart[i]):
            second = zeroes[j]
            both_zero = first & second
            if not both_zero:
                continue
            just_first = first & ~second
            just_second = second & ~first
            for k in bit_indices(apart[i] & apart[j]):
                third = zeroes[k]
                # Check 000 absent, and 001, 010, 100 present. Complement passes the other words.
                if not both_zero & third and just_first & third and just_second & third:
                    reads.append(tuple(sorted((blocks[i], blocks[j], blocks[k]))))
    return sorted(reads)


def as_mask(values):
    return int.from_bytes(np.packbits(values, bitorder="little").tobytes(), "little")


def valid_blocks(knots, size):
    conflicts = {pair for knot in knots for pair in combinations(knot, 2)}
    return [block for block in combinations(range(size), 3) if not conflicts.intersection(combinations(block, 2))]


def disjoint_block_tails(blocks, size):
    containing = [0] * size
    for i, block in enumerate(blocks):
        for x in block:
            containing[x] |= 1 << i
    later = (1 << len(blocks)) - 1
    tails = []
    for i, (a, b, c) in enumerate(blocks):
        later ^= 1 << i
        tails.append(later & ~(containing[a] | containing[b] | containing[c]))
    return tails


def phase_witnesses(sat, size, how_many):
    rng = random.Random(20261202)
    assignments = {}
    for _ in range(how_many):
        phases = rng.getrandbits(size)
        sat.set_phases([x + 1 if (phases >> x) & 1 else -(x + 1) for x in range(size)])
        assert sat.solve()
        model = tuple(int(x > 0) for x in sat.get_model()[:size])
        assignments[model] = None
        assignments[tuple(1 - bit for bit in model)] = None
    return np.array(list(assignments), dtype=bool)


def witness_filtered_triples(knots, samples):
    """Exact reading using only raw model witnesses to remove candidate block triples."""
    size = max(knot[-1] for knot in knots) + 1
    blocks = valid_blocks(knots, size)
    if not blocks:
        return [], {}
    ids = np.array(blocks).T
    disjoint = disjoint_block_tails(blocks, size)
    raw_masks = [sum(1 << x for x in block) for block in blocks]
    reads = []
    counts = Counter()
    with Minisat22(bootstrap_with=nae_clauses(knots)) as sat:
        models = phase_witnesses(sat, size, samples)
        counts["allowed raw witnesses"] = len(models)
        a, b, c = (models[:, ix] for ix in ids)
        one = (a & b) | (a & c) | (b & c)
        positive_blocks = [as_mask(row) for row in one]
        negative_rows = [as_mask(column) for column in (~one).T]
        counts["structurally strict blocks"] = len(blocks)
        literal = {}
        nonlocal_cache = {}

        def majority(i):
            if i not in literal:
                v = size + i + 1
                pairs = combinations((x + 1 for x in blocks[i]), 2)
                for x, y in pairs:
                    sat.add_clause([-v, x, y])
                    sat.add_clause([v, -x, -y])
                literal[i] = v
            return literal[i]

        def is_nonlocal(i):
            if i not in nonlocal_cache:
                v = majority(i)
                success = True
                for a, b, c in knots:
                    words = ([-a - 1, -b - 1, c + 1], [-a - 1, b + 1, -c - 1], [-a - 1, b + 1, c + 1])
                    if not any(sat.solve(assumptions=[-v, *word]) and sat.solve(assumptions=[v, *word])
                               for word in words):
                        success = False
                        break
                nonlocal_cache[i] = success
            return nonlocal_cache[i]

        for i, apart in enumerate(disjoint):
            for j in bit_indices(apart):
                remaining = apart & disjoint[j]
                if not remaining:
                    continue
                for row in bit_indices(negative_rows[i] & negative_rows[j]):
                    remaining &= positive_blocks[row]
                    if not remaining:
                        break
                if not remaining:
                    continue
                v, w = majority(i), majority(j)
                if not sat.solve(assumptions=[-v, -w]):
                    # No such pair of majority values means no strict triple.
                    continue
                counts["rosters after raw-witness screening"] += remaining.bit_count()
                for k in bit_indices(remaining):
                    u = majority(k)
                    if sat.solve(assumptions=[-v, -w, -u]):
                        continue
                    counts["000-excluding rosters"] += 1
                    if not (sat.solve(assumptions=[v, -w, -u]) and sat.solve(assumptions=[-v, w, -u])):
                        continue
                    if all(is_nonlocal(index) for index in (i, j, k)):
                        reads.append(tuple(sorted(raw_masks[index] for index in (i, j, k))))
    return sorted(reads), dict(counts)


UPPER_LAWS = tuple(product(range(3), repeat=3))
TOP_ZERO = tuple(product(range(4), repeat=3))


def zero_words(law):
    """Zero-majority assignments each give zero everywhere or a single one per upper group."""
    choices = [index + 1 for index in law]
    return sum(1 << i for i, word in enumerate(TOP_ZERO)
               if 0 < sum(value == choice for value, choice in zip(word, choices)) < 3)


UPPER_ZERO = {law: zero_words(law) for law in UPPER_LAWS}
ALL_ZERO = (1 << len(TOP_ZERO)) - 1


def sign_requirement():
    """Independently exhaust all sign-free crossing families and all families of at most four triples."""
    sign_free_seen = Counter()
    sign_free_binding = Counter()

    def extend(chosen, candidates, zero):
        sign_free_seen[len(chosen)] += 1
        if not zero:
            sign_free_binding[len(chosen)] += 1
        for i, law in enumerate(candidates):
            eligible = [other for other in candidates[i + 1:]
                        if sum(x == y for x, y in zip(law, other)) != 1]
            extend(chosen + [law], eligible, zero & UPPER_ZERO[law])

    extend([], UPPER_LAWS, ALL_ZERO)
    bindings_by_size = Counter()
    all_nine_bindings = Counter()
    for k in range(1, 6):
        for laws in combinations(UPPER_LAWS, k):
            zero = ALL_ZERO
            for law in laws:
                zero &= UPPER_ZERO[law]
            if not zero:
                bindings_by_size[k] += 1
                if all(len(set(group)) == 3 for group in zip(*laws)):
                    all_nine_bindings[k] += 1
    assert not sign_free_binding
    return {"sign-free crossing family counts by size": dict(sign_free_seen),
            "binding family counts through five triples": dict(bindings_by_size),
            "binding family counts using all nine blocks through five triples": dict(all_nine_bindings)}


def sign_pairs(reads):
    holders = defaultdict(list)
    for index, read in enumerate(reads):
        for block in read:
            rest = tuple(x for x in read if x != block)
            holders[block].append((index, rest, rest[0] | rest[1]))
    for common, entries in holders.items():
        for (i, a, u), (j, b, v) in combinations(entries, 2):
            if not u & v:
                yield common, (i, a), (j, b)


def crossing_compatibility(reads):
    """For each block, flag triples with a distinct overlapping block."""
    by_block = defaultdict(int)
    by_distinction = defaultdict(int)
    for i, read in enumerate(reads):
        bit = 1 << i
        for block in read:
            by_block[block] |= bit
            for x in bit_indices(block):
                by_distinction[x] |= bit
    forbidden = {}
    for block, holding in by_block.items():
        overlap = 0
        for x in bit_indices(block):
            overlap |= by_distinction[x]
        forbidden[block] = overlap ^ holding
    return forbidden


def screen(reads, complete_groupings=None):
    """Try the two groupings at each sign and every compatible extension."""
    signatures = 0
    forbidden = crossing_compatibility(reads)
    all_indices = (1 << len(reads)) - 1
    most = 0
    bindings = set()

    def extend(chosen, placed, filled, remaining, zero):
        nonlocal most
        most = max(most, len(chosen))
        if not zero:
            bindings.add(frozenset(chosen))
        if complete_groupings is not None and len(placed) == 9:
            complete_groupings.add(tuple(sorted(tuple(sorted(block for block, (g, _) in placed.items() if g == group))
                                                for group in range(3))))
        while remaining:
            low = remaining & -remaining
            remaining ^= low
            index = low.bit_length() - 1
            read = reads[index]
            known = [placed[block][0] for block in read if block in placed]
            unknown = [block for block in read if block not in placed]
            if len(known) != len(set(known)):
                continue
            open_groups = [g for g in range(3) if g not in known and filled[g] < 3]
            next_remaining = remaining
            for block in unknown:
                next_remaining &= ~forbidden[block]
            for groups in permutations(open_groups, len(unknown)):
                next_placed = placed.copy()
                next_filled = filled.copy()
                for block, g in zip(unknown, groups):
                    next_placed[block] = (g, filled[g])
                    next_filled[g] += 1
                law = tuple(slot for _, slot in sorted(next_placed[block] for block in read))
                extend(chosen + [index], next_placed, next_filled, next_remaining, zero & UPPER_ZERO[law])

    for common, (i, (x, y)), (j, rest) in sign_pairs(reads):
        signatures += 1
        eligible = all_indices ^ (1 << i) ^ (1 << j)
        for block in (common, x, y, *rest):
            eligible &= ~forbidden[block]
        for z, w in permutations(rest):
            placed = {common: (0, 0), x: (1, 0), y: (2, 0), z: (1, 1), w: (2, 1)}
            extend([i, j], placed, [1, 2, 2], eligible, UPPER_ZERO[(0, 0, 0)] & UPPER_ZERO[(0, 1, 1)])
    result = {"strict bound triples": len(reads), "sign pairs": signatures}
    if signatures:
        result.update({"most compatible": most, "binding sets": len(bindings), "screen finished": True})
    return result


def compare(runs, ceiling, per_size=None):
    archive = archived_rates()
    coverage = {}
    mismatches = []
    for bias, records in archive.items():
        starts = set()
        checked = Counter()
        checked_by_knots = Counter()
        candidates = Counter()
        seconds = Counter()
        signs = Counter()
        for record in records[:runs]:
            for checkpoint in record["rows"]:
                n = checkpoint["distinctions"]
                k = checkpoint["knots"]
                if n > ceiling or per_size is not None and checked[n] >= per_size:
                    continue
                started = perf_counter()
                observed = screen(literal_triples(record["final stage"][:k]))
                seconds[n] += perf_counter() - started
                checked[n] += 1
                checked_by_knots[k] += 1
                starts.add(record["run"])
                candidates[n] += observed["strict bound triples"]
                signs[n] += observed["sign pairs"]
                archived = {field: value for field, value in checkpoint.items()
                            if field not in ("knots", "distinctions")}
                if observed != archived:
                    mismatches.append({"bias": bias, "run": record["run"], "knots": k,
                                       "observed": observed, "archived": archived})
        coverage[bias] = {"runs with a read checkpoint replayed": len(starts),
                          "checkpoints replayed by distinctions": dict(checked),
                          "checkpoints replayed by knots": dict(checked_by_knots),
                          "seconds by distinctions": dict(seconds),
                          "strict bound triples by distinctions": dict(candidates),
                          "sign pairs by distinctions": dict(signs)}
    return {"bias coverage": coverage, "mismatches": mismatches}


def actual_state_readings(knots, groupings):
    """Check the top on actual raw states for complete groupings found through signs."""
    size = max(knot[-1] for knot in knots) + 1
    lower = {}
    upper = {}
    top_binding = []
    with Minisat22(bootstrap_with=nae_clauses(knots)) as sat:
        def add_majority(xs, variable):
            for a, b in combinations(xs, 2):
                sat.add_clause([a, b, -variable])
                sat.add_clause([-a, -b, variable])
            return variable

        for groups in sorted(groupings):
            readings = []
            for group in groups:
                if group not in upper:
                    for block in group:
                        if block not in lower:
                            lower[block] = add_majority([i + 1 for i in bit_indices(block)],
                                                        size + len(lower) + len(upper) + 1)
                    upper[group] = add_majority([lower[block] for block in group],
                                               size + len(lower) + len(upper) + 1)
                readings.append(upper[group])
            if sat.solve(assumptions=[-v for v in readings]):
                continue
            if not all(sat.solve(assumptions=[v if i == j else -v for i, v in enumerate(readings)])
                       for j in range(3)):
                continue
            nonlocal_top = [
                all(any(sat.solve(assumptions=[-v, *word]) and sat.solve(assumptions=[v, *word])
                        for word in ([-a - 1, -b - 1, c + 1], [-a - 1, b + 1, -c - 1],
                                     [-a - 1, b + 1, c + 1])) for a, b, c in knots)
                for v in readings
            ]
            free_groups = [
                all(sat.solve(assumptions=[-lower[group[0]], s * lower[group[1]], t * lower[group[2]]])
                    for s, t in product((1, -1), repeat=2))
                for group in groups
            ]
            top_binding.append({"blocks": [[list(bit_indices(block)) for block in group] for group in groups],
                                "top ambiguous at each raw law": nonlocal_top, "within-group triples free": free_groups})
    return {"complete groupings represented in crossing subsets with a sign": len(groupings),
            "groupings with exactly the six unequal actual top words": top_binding}


def compare_selected(points, samples, read_crossings, actual):
    archive = archived_rates()
    result = []
    for point in points:
        bias_str, run_str, knots_str = point.split(":")
        bias, run, knots = float(bias_str), int(run_str), int(knots_str)
        record = archive[bias][run]
        row = next(row for row in record["rows"] if row["knots"] == knots)
        start = perf_counter()
        stage = record["final stage"][:knots]
        reads, stats = witness_filtered_triples(stage, samples)
        elapsed = perf_counter() - start
        complete_groupings = set() if actual else None
        if read_crossings:
            crossed = screen(reads, complete_groupings)
        else:
            crossed = {"strict bound triples": len(reads), "sign pairs": sum(1 for _ in sign_pairs(reads))}
        rec = {"bias": bias, "run": run, "knots": knots, "distinctions": row["distinctions"],
               "reader counts": stats, "lower reader seconds": elapsed,
               "crossing seconds": perf_counter() - start - elapsed,
               "compared counts": crossed,
               "all compared counts match": all(row[k] == v for k, v in crossed.items())}
        if actual:
            rec["actual state check"] = actual_state_readings(stage, complete_groupings)
        result.append(rec)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=300)
    parser.add_argument("--max-distinctions", type=int, default=19)
    parser.add_argument("--first-per-size", type=int)
    parser.add_argument("--point", action="append", help="read a specified bias:run:knots via SAT")
    parser.add_argument("--phase-witnesses", type=int, default=256)
    parser.add_argument("--only-lower", action="store_true")
    parser.add_argument("--actual", action="store_true", help="check actual states for complete groupings through signs")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert args.output.parent.resolve() == HERE
    started = perf_counter()
    if args.point:
        assert not (args.actual and args.only_lower)
        result = {"specified checkpoints": args.point, "phase witnesses tried": args.phase_witnesses,
                  "archive comparison": compare_selected(args.point, args.phase_witnesses, not args.only_lower, args.actual)}
    else:
        result = {"input": {"runs at each bias": args.runs, "largest distinction count": args.max_distinctions,
                            "first checkpoints per distinction count at each bias": args.first_per_size},
                  "sign necessity and minimum family sizes": sign_requirement(),
                  "archive comparison": compare(args.runs, args.max_distinctions, args.first_per_size)}
    result.update({"wall seconds": perf_counter() - started,
                   "peak resident kibibytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(args.output, round(perf_counter() - started, 3), flush=True)


if __name__ == "__main__":
    main()
