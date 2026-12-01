"""Recount finite strict bound triples and sign pairs from raw stages."""

import argparse
from collections import defaultdict
import ctypes
from functools import cache
import gzip
from itertools import combinations, product
import json
from pathlib import Path
import random
import resource
from time import perf_counter

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
FEED = HERE.parent / "out/later_stages.jsonl.gz"
WORD = ctypes.c_uint64
MASK = 2**64 - 1


@cache
def library():
    lib = ctypes.CDLL(str(HERE / "recount_decisions.so"))
    lib.recount_candidates.argtypes = (
        ctypes.c_int,
        ctypes.POINTER(WORD),
        ctypes.c_int,
        ctypes.POINTER(WORD),
    )
    lib.recount_candidates.restype = ctypes.c_void_p
    lib.recount_take.argtypes = (ctypes.c_void_p, ctypes.POINTER(WORD))
    lib.recount_take.restype = None
    return lib


def raw_names(stage):
    return sorted({x for law in stage for x in law})


def indexed(stage, names):
    lookup = {x: i for i, x in enumerate(names, start=1)}
    return [tuple(lookup[x] for x in sorted(knot)) for knot in stage]


def candidates(stage, n):
    if n > 128 or any(len(set(law)) != len(law) or not law for law in stage):
        raise ValueError("requires at most 128 distinctions and nonempty laws with distinct members")
    laws = [sum(1 << (x - 1) for x in law) for law in stage]
    bits = (WORD * (2 * len(laws)))(*(part for law in laws for part in (law & MASK, law >> 64)))
    stats = (WORD * 6)()
    lib = library()
    ptr = lib.recount_candidates(n, bits, len(laws), stats)
    raw = (WORD * (6 * stats[4]))()
    lib.recount_take(ptr, raw)

    def block(l, h):
        bits = l | (h << 64)
        members = []
        while bits:
            lowest = bits & -bits
            members.append(lowest.bit_length())
            bits ^= lowest
        return tuple(members)

    rosters = sorted(tuple(sorted(block(*raw[i + j : i + j + 2]) for j in (0, 2, 4)))
                     for i in range(0, len(raw), 6))
    if len(set(rosters)) != len(rosters):
        raise AssertionError("duplicate roster")
    return rosters, dict(zip(("raw_nodes", "prescription_nodes", "minimal_zero_supports",
                              "partial_rosters", "excludes_equal", "has_raw_state"), stats))


def sample_raw(solver, n):
    """Shared positive witnesses; failed checks always fall back to exact queries."""
    rng = random.Random(87201)
    model_set = set()
    names = list(range(1, n + 1))
    for _ in range(96):
        fixed = rng.sample(names, max(1, min(12, n // 3)))
        solver.set_phases([x if rng.getrandbits(1) else -x for x in names])
        for count in (len(fixed), len(fixed) // 2, 0):
            if solver.solve(assumptions=[x if rng.getrandbits(1) else -x for x in fixed[:count]]):
                state = sum(1 << x for x in solver.get_model() if 0 < x <= n)
                model_set.add(state)
                model_set.add(((1 << (n + 1)) - 2) ^ state)
                break
    truth = [0] * (n + 1)
    for offset, state in enumerate(sorted(model_set)):
        while state:
            lowest = state & -state
            truth[lowest.bit_length() - 1] |= 1 << offset
            state ^= lowest
    return truth, (1 << len(model_set)) - 1


def certify_rosters(stage, n, rosters):
    if not rosters:
        return [], {"missing_unequal": 0, "determined_by_one_law": 0}
    clauses = [tuple(s * x for x in law) for law in stage for s in (1, -1)]
    all_blocks = sorted({block for roster in rosters for block in roster})
    output = {block: n + j for j, block in enumerate(all_blocks, start=1)}
    with Solver(bootstrap_with=clauses) as solver:
        truth, full = sample_raw(solver, n)
        observed = {}
        for block in all_blocks:
            a, b, c = (truth[x] for x in block)
            observed[block] = a & b | a & c | b & c
            m = output[block]
            for x, y in combinations(block, 2):
                solver.add_clause((-m, x, y))
                solver.add_clause((m, -x, -y))

        for_law = []
        for law in stage:
            patterns = []
            # Global complement produces an equivalent comparison with the
            # first distinction set to one.
            for tail in product((False, True), repeat=len(law) - 1):
                if not any(tail):
                    continue
                sample = full ^ truth[law[0]]
                setting = (-law[0],)
                for x, value in zip(law[1:], tail):
                    sample &= truth[x] if value else full ^ truth[x]
                    setting += (x if value else -x,)
                patterns.append((sample, setting))
            for_law.append(patterns)

        @cache
        def nonlocal_block(block):
            yes = observed[block]
            no = full ^ yes
            m = output[block]
            for patterns in for_law:
                if any(sample & yes and sample & no for sample, _ in patterns):
                    continue
                if not any(solver.solve(assumptions=(*setting, m))
                           and solver.solve(assumptions=(*setting, -m))
                           for _, setting in patterns):
                    return False
            return True

        hits = []
        rejections = {"missing_unequal": 0, "determined_by_one_law": 0}
        for roster in rosters:
            m = tuple(output[b] for b in roster)
            if solver.solve(assumptions=[-x for x in m]):
                raise AssertionError(f"zero-prescription calculation admits 000 for {roster}")
            yes = [observed[b] for b in roster]
            no = [full ^ y for y in yes]
            if any(not (yes[j] & no[(j + 1) % 3] & no[(j + 2) % 3])
                   and not solver.solve(assumptions=[x if i == j else -x for i, x in enumerate(m)])
                   for j in range(3)):
                rejections["missing_unequal"] += 1
            elif not all(nonlocal_block(b) for b in roster):
                rejections["determined_by_one_law"] += 1
            else:
                hits.append(roster)
    return hits, rejections


def sign_count(triples):
    by_block = defaultdict(list)
    block_pairs = defaultdict(int)
    for triple in triples:
        for i in range(3):
            rest = (*triple[(i + 1) % 3], *triple[(i + 2) % 3])
            by_block[triple[i]].append(rest)
        for pair in combinations(triple, 2):
            block_pairs[pair] += 1
    same_two = sum(n * (n - 1) // 2 for n in block_pairs.values())
    same_one = sum(len(group) * (len(group) - 1) // 2 for group in by_block.values()) - 2 * same_two
    sign_blocks = []
    sign_pairs = 0
    for block, group in by_block.items():
        if len(group) < 2:
            continue
        holders = defaultdict(int)
        for i, rest in enumerate(group):
            for x in rest:
                holders[x] |= 1 << i
        full = (1 << len(group)) - 1
        ordered_pairs = 0
        for rest in group:
            excluded = 0
            for x in rest:
                excluded |= holders[x]
            ordered_pairs += (full ^ excluded).bit_count()
        if ordered_pairs:
            if ordered_pairs % 2:
                raise AssertionError("sign relation is symmetric")
            sign_blocks.append(block)
            sign_pairs += ordered_pairs // 2
    return {"sign_pairs": sign_pairs, "sign_blocks": sorted(sign_blocks),
            "pairs_sharing_one_block": same_one, "pairs_sharing_two_blocks": same_two}


def read_stage(stage):
    start = perf_counter()
    names = raw_names(stage)
    laws = indexed(stage, names)
    rosters, stats = candidates(laws, len(names))
    search = perf_counter()
    hits, rejections = certify_rosters(laws, len(names), rosters)
    triples = [tuple(tuple(names[x - 1] for x in block) for block in roster) for roster in hits]
    counts = sign_count(triples)
    return {"n_distinctions": len(names), "n_laws": len(laws), "triples": triples,
            **counts, **stats, "rejected": rejections,
            "search_seconds": round(search - start, 5),
            "seconds": round(perf_counter() - start, 5),
            "peak_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}


def controls():
    crossing = [(0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6)]
    six_per_rule = []
    four_per_rule = []
    used = set()
    for a, b, c in crossing:
        six_per_rule.extend((3 * a + j, 3 * b + j, 3 * c + (j + shift) % 3)
                            for shift, j in product(range(2), range(3)))
        picks = [[3 * x + int(x in used) + j for j in range(2)] for x in (a, b, c)]
        used.update((a, b, c))
        for i, j in product((0, 1), repeat=2):
            four_per_rule.append((picks[0][i], picks[1][j], picks[2][i ^ j]))
    g5 = [(0, 3, 6), (0, 4, 8), (0, 5, 7), (1, 4, 7), (2, 5, 8)]
    second = [tuple(x if x < 3 else x + 9 for x in law) for law in g5]
    return {"six": six_per_rule, "G5": g5, "two G5 sharing a block": g5 + second,
            "four": four_per_rule}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--feed", type=Path, default=FEED)
    parser.add_argument("--width", choices=("all", "narrow", "wide"), default="all")
    parser.add_argument("--pick", action="append", metavar="FORM:START:ROUND")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--controls", action="store_true")
    parser.add_argument("--with-four", action="store_true")
    options = parser.parse_args()
    if options.controls:
        rows = {}
        for name, stage in controls().items():
            if name == "four" and not options.with_four:
                continue
            rows[name] = {"stage": stage, **read_stage(stage)}
            print(name, len(rows[name]["triples"]), rows[name]["sign_pairs"], rows[name]["seconds"], flush=True)
        options.output.write_text(json.dumps(rows, separators=(",", ":")) + "\n")
        return

    picks = set(options.pick or ())
    seen = set()
    count = 0
    t0 = perf_counter()
    with gzip.open(options.feed, "rt") as source, gzip.open(options.output, "wt", compresslevel=3) as target:
        for line in source:
            row = json.loads(line)
            stage = row.pop("stage")
            key = f'{row["form"]}:{row["start"]}:{row["round"]}'
            is_wide = len(raw_names(stage)) > 63
            if (picks and key not in picks) or (options.width != "all" and is_wide != (options.width == "wide")):
                continue
            if key in seen:
                raise AssertionError(f"repeated feed key: {key}")
            seen.add(key)
            result = read_stage(stage)
            count += 1
            target.write(json.dumps(row | result, separators=(",", ":")) + "\n")
            target.flush()
            if options.pick or count % 25 == 0 or result["sign_pairs"] or result["seconds"] > 10:
                print(key, result["n_distinctions"], len(result["triples"]), result["sign_pairs"],
                      result["raw_nodes"], result["prescription_nodes"], result["minimal_zero_supports"],
                      result["partial_rosters"], result["search_seconds"], result["seconds"],
                      result["peak_kib"], flush=True)
            if options.limit is not None and count >= options.limit:
                break
    if picks and seen != picks and options.limit is None:
        raise AssertionError(f"missing stages: {picks - seen}")
    print("stage rows", count, "wall seconds", round(perf_counter() - t0, 3), flush=True)


if __name__ == "__main__":
    main()
