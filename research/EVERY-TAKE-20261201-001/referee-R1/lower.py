"""Strict majority triples from raw, unsigned not-all-equal laws."""
import ctypes
from collections import defaultdict
from functools import lru_cache
from itertools import combinations
from pathlib import Path

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
U = ctypes.c_uint64
UP = ctypes.POINTER(U)
WORD = (1 << 64) - 1


@lru_cache(maxsize=1)
def library():
    lib = ctypes.CDLL(str(HERE / "lower_search.so"))
    lib.lower_find.restype = ctypes.c_void_p
    lib.lower_find.argtypes = [ctypes.c_int, ctypes.c_int, UP, UP, ctypes.c_int]
    lib.lower_collect.restype = None
    lib.lower_collect.argtypes = [ctypes.c_void_p, UP]
    return lib


def indices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def exclusions(laws, n, deletion=True):
    values = [sum(1 << v for v in law) for law in laws]
    raw = (U * (2 * len(values)))(*(w for v in values for w in (v & WORD, v >> 64)))
    stats = (U * 5)()
    lib = library()
    obj = lib.lower_find(n, len(laws), raw, stats, deletion)
    if not obj:
        raise ValueError("raw stage exceeds the finite search word")
    out = (U * (8 * stats[0]))()
    lib.lower_collect(obj, out)
    return [tuple((out[i + j + 1] << 64) | out[i + j] for j in (0, 2, 4, 6))
            for i in range(0, len(out), 8)], list(stats)


def sign_counts(rosters):
    by_block = defaultdict(list)
    for roster in rosters:
        for block in roster:
            a, b = (z for z in roster if z != block)
            by_block[block].append((a | b, a, b))
    sign_pairs = share_two_twice = 0
    sign_blocks = []
    for block, others in by_block.items():
        found = 0
        # For two-block sharing, count by the two shared blocks directly.
        counts = defaultdict(int)
        for union, a, b in others:
            counts[a] += 1
            counts[b] += 1
        share_two_twice += sum(n * (n-1) // 2 for n in counts.values())
        for i, (occupied, _, _) in enumerate(others):
            found += sum(not occupied & row[0] for row in others[:i])
        if found:
            sign_blocks.append(block)
            sign_pairs += found
    return sign_pairs, sorted(sign_blocks), share_two_twice // 2


def named(n, stage, candidates, check_carriers, infer_needed=False):
    """Verify the positive words and single-law ambiguity using actual states."""
    # Variables 1..n are distinctions. Block-reading variables are defined
    # in both directions on free and constrained assignments.
    laws = [[j + 1 for j in row] for row in stage]
    block_masks = sorted({b for c in candidates for b in c[:3]})
    blocks = {mask: n + 1 + i for i, mask in enumerate(block_masks)}
    max_var = n + len(blocks)
    law_clauses = [row for law in laws for row in (law, [-v for v in law])]
    majority_clauses = []
    for block, output in blocks.items():
        places = [v + 1 for v in indices(block)]
        for a, b in combinations(places, 2):
            majority_clauses.extend(([-a, -b, output], [a, b, -output]))
    base = law_clauses + majority_clauses

    def translated(var):
        return var + max_var if var > 0 else var - max_var

    copy = [[translated(v) for v in row] for row in base]
    for j, row in enumerate(laws):
        toggle = 2 * max_var + j + 1
        for v in row:
            copy.extend(([-toggle, -v, v + max_var], [-toggle, v, -v - max_var]))
    sufficient, strict, needed = [], [], []
    strict_block = {}
    present, local, carriers = 0, 0, 0
    enabled = [max_var + 1 + i for i in range(len(laws))]
    restricted = [cl + [-enabled[i // 2]] for i, cl in enumerate(law_clauses)]
    with Solver(name="g4", bootstrap_with=base) as full, \
         Solver(name="g4", bootstrap_with=base + copy) as same, \
         Solver(name="g4", bootstrap_with=restricted + majority_clauses) as erased:
        for a, b, c, deletion in candidates:
            roster = (a, b, c)
            readings = tuple(blocks[v] for v in roster)
            # Complementing a whole state supplies the three complementary words.
            if not all(full.solve(assumptions=[t if j == i else -t for j, t in enumerate(readings)])
                       for i in range(3)):
                continue
            present += 1
            for mask in roster:
                if mask not in strict_block:
                    t = blocks[mask]
                    strict_block[mask] = all(same.solve(assumptions=[t, -t-max_var, 2*max_var+j+1])
                                             for j in range(len(laws)))
                if not strict_block[mask]:
                    break
            if not all(strict_block.get(mask, False) for mask in roster):
                local += 1
                continue
            if infer_needed:
                zeros = [-v for v in readings]
                if erased.solve(assumptions=enabled + zeros):
                    raise ValueError("equal word allowed for projected candidate")
                possible = set(erased.get_core()) & set(enabled)
                deletion = 0
                for sel in possible:
                    i = sel - max_var - 1
                    if erased.solve(assumptions=enabled[:i] + enabled[i+1:] + zeros):
                        deletion |= 1 << i
            strict.append(roster)
            needed.append(deletion)
            if check_carriers:
                holds = not erased.solve(assumptions=[*(enabled[i] for i in indices(deletion)),
                                                       *(-x for x in readings)])
                sufficient.append(holds)
                carriers += holds
    return strict, needed, sufficient, dict(six_words=present, local_rejections=local,
                                          sufficient=carriers)


def read_stage(stage, n_start, check_carriers=True):
    stage = tuple(tuple(sorted(set(law))) for law in stage)
    names = sorted({v for row in stage for v in row})
    index = {v: j for j, v in enumerate(names)}
    laws = [tuple(index[v] for v in row) for row in stage]
    candidates, stats = exclusions(laws, len(names), deletion=False)
    if candidates:
        strict, needed, sufficient, extra = named(len(names), laws, candidates, check_carriers, infer_needed=True)
    else:
        strict, needed, sufficient, extra = [], [], [], dict(six_words=0, local_rejections=0, sufficient=0)
    signs, bearing, share_two = sign_counts(strict)
    unpack = {b: tuple(names[i] for i in indices(b)) for r in strict for b in r}
    needed_sets = {v: tuple(indices(v)) for v in set(needed)}
    holdings = [sum(1 << i for i in row) for row in laws]
    named_sets = {v: 0 for v in set(needed)}
    for needed_mask in named_sets:
        for j in indices(needed_mask):
            named_sets[needed_mask] |= holdings[j]
    all_held = [not ((r[0] | r[1] | r[2]) & ~named_sets[v]) for r, v in zip(strict, needed)]
    return dict(triples=[tuple(unpack[b] for b in r) for r in strict],
                needed=[needed_sets[v] for v in needed], alone=sufficient, full=all_held,
                birth_needed=sum(bool(v >> n_start) for v in needed), sign_pairs=signs,
                sign_blocks=[unpack[b] for b in bearing], share_two=share_two,
                disjoint_sign_blocks=any(not (a & b) for a, b in combinations(bearing, 2)),
                projection=stats, **extra)
