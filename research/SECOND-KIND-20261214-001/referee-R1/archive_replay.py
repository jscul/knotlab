"""Replay the recorded draws, test parity sufficiency, and expand small-part fibers.

From the repository root, use the restricted command in report.md. The truth table is
built over all compressed words of an eligible part, independent of the two counters
in the study. Each compressed variable must lie wholly on one side and each of its
represented values must have a physical realization.
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from random import Random
from time import monotonic

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY.parent / "GROW-INSIDE-20261214-001" / "referee-R1"))
from plain import after_payment, fresh_six, limit_argument
from law import BDD, seed_part


@lru_cache(maxsize=24)
def columns(width):
    rows = 1 << width
    full = (1 << rows) - 1
    alphabet = []
    for i in range(width):
        run = 1 << i
        alphabet.append(full // ((1 << run) + 1) << run)
    return full, alphabet


def count_small(part, inside):
    groups = [g for b in part.blocks for g in b.groups]
    for g in groups:
        assert all((x in inside) == (g[0] in inside) for x in g)
        assert len(g) == 1 or len(g) >= 3
    if len(groups) > 16:
        return None
    outside = [g[0] for g in groups if g[0] not in inside]
    ordered = outside + [g[0] for g in groups if g[0] in inside]
    full, bits = columns(len(ordered))
    symbol_column = dict(zip(ordered, bits))
    truth = full if part.parity == 0 else 0
    for column in bits:
        truth ^= column
    memo = {0: 0, 1: full}

    def evaluate(root):
        if root not in memo:
            name, zero, one = BDD.nodes[root]
            bit = symbol_column[name]
            memo[root] = (~bit & evaluate(zero)) | (bit & evaluate(one))
        return memo[root]

    for block in part.blocks:
        truth &= evaluate(block.root)
    width = 1 << len(outside)
    words = 1 << len(ordered)
    packed = truth.to_bytes((words + 7) // 8, "little")
    if width < 8:
        mask = (1 << width) - 1
        rows = {(byte >> j) & mask for byte in packed for j in range(0, 8, width)}
        return len(rows - {0})
    stride = width // 8
    rows = {packed[i:i + stride] for i in range(0, len(packed), stride)}
    return len(rows - {bytes(stride)})


def xor_parity_sets(left, right):
    # A mask holds parity 0, parity 1, or both.
    if 3 in (left, right):
        return 3
    return 1 if left == right else 2


def projected_counts(root, kept, gone):
    """Counts of kept words by parity and by the allowed parities on gone."""
    symbols = dict.fromkeys(kept, (1, 1))
    choices = [BDD.forget(BDD.and_(root, BDD.parity(gone, q)), gone) for q in (0, 1)]
    both = BDD.and_(*choices)
    permits_even, permits_odd, shared = [BDD.parity_counts(r, symbols) for r in [*choices, both]]
    result = Counter()
    for p in (0, 1):
        result[p, 1] = permits_even[p] - shared[p]
        result[p, 2] = permits_odd[p] - shared[p]
        result[p, 3] = shared[p]
    return +result


@lru_cache(maxsize=32768)
def local_counts(block, inner):
    outer = tuple(g[0] for g in block.groups if g[0] not in inner)
    if not inner or not outer:
        words = block._counts
        seen = {(p, 1): n for p, n in enumerate(words) if n}
        other = {(0, sum(1 << p for p, n in enumerate(words) if n)): 1}
        if inner:
            return {(p, 0): n for p, n in enumerate(words) if n}, seen, other
        return {(0, p): n for p, n in enumerate(words) if n}, other, seen
    joint = Counter()
    symbols = dict.fromkeys((*inner, *outer), (1, 1))
    for q in (0, 1):
        root = BDD.and_(block.root, BDD.parity(outer, q))
        for total, n in enumerate(BDD.parity_counts(root, symbols)):
            joint[total ^ q, q] = n
    return +joint, projected_counts(block.root, inner, outer), projected_counts(block.root, outer, inner)


def combine(left, right, projections):
    result = Counter()
    for (p, q), n in left.items():
        for (r, t), k in right.items():
            other = xor_parity_sets(q, t) if projections else q ^ t
            result[p ^ r, other] += n * k
    return result


def parity_classes(part, inside):
    """Test that each nonempty parity reading is a product of its two projections."""
    joint = {(0, 0): 1}
    inner_counts = outer_counts = {(0, 1): 1}
    for block in part.blocks:
        inner = tuple(g[0] for g in block.groups if g[0] in inside)
        pair, left, right = local_counts(block, inner)
        joint = combine(joint, pair, False)
        inner_counts = combine(inner_counts, left, True)
        outer_counts = combine(outer_counts, right, True)
    classes = 0
    for p in (0, 1):
        q = part.parity ^ p
        n = joint.get((p, q), 0)
        lsize = sum(k for (r, mask), k in inner_counts.items() if p == r and mask & (1 << q))
        rsize = sum(k for (r, mask), k in outer_counts.items() if q == r and mask & (1 << p))
        if n != lsize * rsize:
            return None
        classes += int(n > 0)
    return classes


def survey(parts, inside, counts, had_birth):
    for part in parts:
        if not any(x in inside for x in part.names) or all(x in inside for x in part.names):
            continue
        counts["all_observations"] += 1
        if not had_birth:
            counts["before_first_inside_birth"] += 1
        classes = count_small(part, inside)
        parity_result = parity_classes(part, inside)
        counts[f"parity_readings_{parity_result}"] += 1
        if classes is not None:
            counts["expanded"] += 1
            counts[f"expanded_with_{classes}_classes"] += 1
            assert parity_result is None or parity_result == classes
            if not had_birth:
                counts["expanded_before_first_inside_birth"] += 1


def targeted(seed, samples, steps):
    q = {531: 0.5, 532: 0.8}[seed]
    rng = Random(seed)
    first, = first_birth()
    start = after_payment((first,), first, 3, 9, 2)
    counts = Counter()
    for _ in range(samples):
        parts = start
        inside = set(fresh_six(2))
        had_birth = False
        k = 2
        for _ in range(steps):
            choose_inside = rng.random() < q
            choices = []
            for p in parts:
                group = [n for n in p.names if (n in inside) == choose_inside]
                if len(group) >= 2:
                    choices.append((p, group))
            if not choices:
                counts["skipped_draws"] += 1
                continue
            part, group = rng.choice(choices)
            x, y = rng.sample(group, 2)
            if limit_argument(part, x, y) > 22:
                counts["censored"] += 1
                break
            k += 1
            parts = after_payment(parts, part, x, y, k)
            if choose_inside:
                inside.difference_update((x, y))
                inside.update(fresh_six(k))
                had_birth = True
            survey(parts, inside, counts, had_birth)
    return dict(counts)


def first_birth():
    seed = seed_part()
    return after_payment((seed,), seed, 1, 2, 1)


def plain_or_same(seed, steps):
    rng = Random(seed)
    counts = Counter()
    parts = (seed_part(),)
    origins = {n: () for n in parts[0].names}
    crossed, active = set(), set()
    for k in range(1, steps + 1):
        same = seed >= 511 and rng.random() < 0.5
        grouped = []
        if same:
            for part in parts:
                by = defaultdict(list)
                for n in part.names:
                    by[(n-9)//6 + 1 if n >= 9 else 0].append(n)
                grouped.extend((part, group) for group in by.values() if len(group) >= 2)
        if grouped:
            part, group = rng.choice(grouped)
            x, y = rng.sample(group, 2)
        else:
            offset = rng.randrange(8 + 4*(k-1))
            for part in parts:
                if offset < len(part.names):
                    break
                offset -= len(part.names)
            x = part.names[offset]
            y = x
            while y == x:
                y = rng.choice(part.names)
        if limit_argument(part, x, y) > 22:
            counts["stopped_at_attempt"] = k
            break
        parts = after_payment(parts, part, x, y, k)
        left, right = set(origins.pop(x)), set(origins.pop(y))
        crossed.update(left ^ right)
        common = left & right
        active.update(common)
        origins.update(dict.fromkeys(fresh_six(k), tuple(common | {k})))
        if k % 50 == 0:
            sets = defaultdict(set)
            for n, roots in origins.items():
                for root in roots:
                    if root in active and root not in crossed:
                        sets[root].add(n)
            # Only visit parts containing an inside name.
            where = {n: p for p in parts for n in p.names}
            for inside in sets.values():
                survey({where[n] for n in inside}, inside, counts, True)
    return dict(counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", type=int)
    parser.add_argument("--samples", type=int, default=300)
    parser.add_argument("--steps", type=int)
    args = parser.parse_args()
    started = monotonic()
    if args.seed in (531, 532):
        result = targeted(args.seed, args.samples, args.steps or 40)
        archived = next((STUDY / "results").glob(f"crossroot_{args.seed}_*.json"))
    else:
        result = plain_or_same(args.seed, args.steps or 2000)
        archived = next((STUDY / "results").glob(f"second_*_{args.seed}_*.json"))
    record = json.loads(archived.read_text())
    print(json.dumps(dict(seed=args.seed, samples=args.samples if args.seed >= 531 else 1,
                          steps=args.steps or (40 if args.seed >= 531 else 2000),
                          replay=result, archive=record, seconds=round(monotonic()-started, 3))))
