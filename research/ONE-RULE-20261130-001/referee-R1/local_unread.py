"""Test whether signed NAE constraints from unread trees can obstruct a strict majority triple with a loose place."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
from functools import cache
from itertools import product
import json
from pathlib import Path
import resource
from time import perf_counter

from pysat.card import CardEnc
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
GROUPS = (7, 56, 448)
ALL = 511
WORDS = tuple(a | b | c for a, b, c in product((0, 1, 2, 4), (0, 8, 16, 32), (0, 64, 128, 256)))
FULL = (1 << len(WORDS)) - 1


def subsets(mask):
    sub = mask
    while True:
        yield sub
        if not sub:
            break
        sub = (sub - 1) & mask


@cache
def strict_tree(plus, minus):
    """A necessary degree test. Inputs count read incidences by block on the two alternating parts."""
    if not sum(minus) and plus == (1, 1, 1):
        return True
    if not sum(plus) and minus == (1, 1, 1):
        return True
    total = sum(plus) + sum(minus)
    # A tree on P+Q knots has P+Q-1 unread distinctions.
    # At least three places per knot gives total >= P+Q+2.
    for p in range(max(1, max(plus)), total - 2):
        for q in range(max(1, max(minus)), total - 1 - p):
            internal = p + q - 1
            if 3 * p <= internal + sum(plus) and 3 * q <= internal + sum(minus):
                return True
    return False


@cache
def duplicate_patterns(shape):
    """Minimal possible repeat counts by sign and block for a signed relation's fixed support."""
    counts = list(shape)
    possibilities = sorted(product(*(range(n + 1) for n in counts)), key=sum)
    minima = []
    for extra in possibilities:
        if any(all(a <= b for a, b in zip(other, extra)) for other in minima):
            continue
        rows = [a + b for a, b in zip(counts, extra)]
        if strict_tree(tuple(rows[::2]), tuple(rows[1::2])):
            minima.append(extra)
    return tuple(minima)


@dataclass(frozen=True)
class Part:
    used: int
    twice: int
    positive: int
    forbidden: int


def catalogue():
    """A complementary sign exchange represents the same signed NAE."""
    parts = []
    for used in range(1, ALL + 1):
        for positive in subsets(used):
            negative = used ^ positive
            if negative > positive:
                continue
            forbidden = sum(1 << i for i, w in enumerate(WORDS) if w & used in (positive, negative))
            if not forbidden:
                continue
            groups = [sign & group for group in GROUPS for sign in (positive, negative)]
            shape = tuple(g.bit_count() for g in groups)
            valid = set(duplicate_patterns(shape))
            if not valid:
                continue
            for twice in subsets(used):
                if tuple((twice & g).bit_count() for g in groups) in valid:
                    parts.append(Part(used, twice, positive, forbidden))
    return parts


def dominated_prune(parts):
    """For this fixed critical word, a stronger allowed choice can take a weaker choice's place."""
    accepted = defaultdict(list)
    for p in sorted(parts, key=lambda p: (p.used.bit_count() + p.twice.bit_count(),
                                         -p.forbidden.bit_count(), p.used, p.twice, p.positive)):
        if any(not (q.twice & ~p.twice) and not (p.forbidden & ~q.forbidden)
               for s in subsets(p.used) for q in accepted.get(s, ())):
            continue
        accepted[p.used].append(p)
    return [p for choices in accepted.values() for p in choices]


def as_json(part):
    return {"used": part.used, "twice": part.twice, "positive": part.positive, "forbidden": hex(part.forbidden)}


def cover(parts, raw_critical):
    bit = 1 << WORDS.index(raw_critical)
    # A minimal cover containing a loose place has one part using x0.
    # Some critical word violates this part and passes all others.
    first = [p for p in parts if p.used & 1 and not p.twice & 1 and p.forbidden & bit]
    rest = [p for p in parts if not p.used & 1 and not p.forbidden & bit]
    first_min, rest_min = dominated_prune(first), dominated_prune(rest)
    pool = first_min + rest_min
    variables = list(range(1, len(pool) + 1))
    cnf = [[v for v, part in zip(variables, pool) if part.forbidden & (1 << w)] for w in range(len(WORDS))]
    nvar = len(pool)
    for x in range(9):
        names = [v for v, p in zip(variables, pool) if p.used & (1 << x)]
        names += [v for v, p in zip(variables, pool) if p.twice & (1 << x)]
        capacity = 1 if x == 0 else 2
        # The resource for a double occurrence appears twice.
        if len(names) <= capacity:
            continue
        encoded = CardEnc.atmost(lits=names, bound=capacity, top_id=nvar)
        nvar = encoded.nv
        cnf.extend(encoded.clauses)
    with Solver(name="g4", bootstrap_with=cnf) as solver:
        sat = solver.solve()
        result = {"critical_word": raw_critical, "critical_candidates_before_after": [len(first), len(first_min)],
                  "other_candidates_before_after": [len(rest), len(rest_min)], "cover_exists": sat,
                  "cnf_variables": nvar, "cnf_clauses": len(cnf), "search": solver.accum_stats()}
        if sat:
            selected = [pool[v-1] for v in solver.get_model() if 0 < v <= len(pool)]
            for x in range(9):
                total = sum(bool(p.used & 1 << x) + bool(p.twice & 1 << x) for p in selected)
                assert total <= (1 if x == 0 else 2)
            assert all(any(p.forbidden & (1 << i) for p in selected) for i in range(len(WORDS)))
            result["cover"] = [as_json(p) for p in selected]
    return result


def run(pilot):
    start = perf_counter()
    parts = catalogue()
    prep = perf_counter() - start
    # Within-block permutations fixing x0 and exchange of the other two blocks leave nine cases.
    critical = [a | b for a in (0, 1, 2) for b in (0, 8, 72)]
    rows = []
    for raw_critical in critical[:1 if pilot else None]:
        begin = perf_counter()
        row = cover(parts, raw_critical)
        row["seconds"] = round(perf_counter() - begin, 5)
        rows.append(row)
    return {"upper_000_raw_words": WORDS, "signed_components_with_minimal_repeat_counts": len(parts),
            "catalogue_seconds": round(prep, 5), "rows": rows, "seconds": round(perf_counter() - start, 5),
            "maximum_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    result = run(args.pilot)
    path = HERE / ("local_unread_pilot.json" if args.pilot else "local_unread.json")
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(path.name, result["seconds"], [(r["critical_word"], r["cover_exists"], r["seconds"]) for r in result["rows"]])
