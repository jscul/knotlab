"""Second enumeration of reduced strict systems, with direct cover search and no Boolean solver."""

import argparse
from collections import namedtuple
from functools import lru_cache
from itertools import combinations, product
import json
from pathlib import Path
import resource
from time import perf_counter


HERE = Path(__file__).resolve().parent
PART = namedtuple("PART", "names repeat marked blocked")
MASK = 511
FIXES = tuple(sum(1 << x for x in triple if x != 9) for triple in
              product((9, 0, 1, 2), (9, 3, 4, 5), (9, 6, 7, 8)))


@lru_cache(None)
def can_occur(counts):
    one, two = counts[:3], counts[3:]
    if (one, two) in (((1, 1, 1), (0, 0, 0)), ((0, 0, 0), (1, 1, 1))):
        return True
    left, right = sum(one), sum(two)
    for n in range(max(1, max(one)), left + right - 2):
        # On the opposite side choose its smallest population consistent with
        # its largest block and the first side's sum of arities.
        m = max(1, max(two), 2 * n + 1 - left)
        if 2 * m <= n - 1 + right and n + m <= left + right - 2:
            return True
    return False


def bits_raw(names):
    return sum(1 << x for x in names)


def proposals():
    answer = []
    for roles in product((0, 1, 2), repeat=9):
        names = [i for i, role in enumerate(roles) if role]
        if not names or roles[names[0]] != 1:
            continue
        marked = bits_raw(i for i in names if roles[i] == 1)
        mask = bits_raw(names)
        blocked = bits_raw(i for i, state in enumerate(FIXES)
                           if (state & mask) ^ marked in (0, mask))
        if not blocked:
            continue
        base = [0] * 6
        slots = [(role - 1) * 3 + i // 3 if role else -1 for i, role in enumerate(roles)]
        for name in names:
            base[slots[name]] += 1
        minima = []
        for count in range(len(names) + 1):
            for repeat in combinations(names, count):
                extra = bits_raw(repeat)
                if any(old & extra == old for old in minima):
                    continue
                counts = base.copy()
                for x in repeat:
                    counts[slots[x]] += 1
                if can_occur(tuple(counts)):
                    minima.append(extra)
                    answer.append(PART(mask, extra, marked, blocked))
    return answer


def setbits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def masks(parts):
    at = [0] * 9
    double = [0] * 9
    hits = [0] * 64
    for i, part in enumerate(parts):
        self = 1 << i
        for x in setbits(part.names):
            at[x] |= self
        for x in setbits(part.repeat):
            double[x] |= self
        for w in setbits(part.blocked):
            hits[w] |= self
    return at, double, hits


def discard_weaker(parts):
    parts.sort(key=lambda part: (part.names.bit_count() + part.repeat.bit_count(), -part.blocked.bit_count()))
    single, second, hits = masks(parts)
    kept = 0
    for i, item in enumerate(parts):
        rivals = kept
        for x in setbits(MASK ^ item.names):
            rivals &= ~single[x]
        for x in setbits(item.names ^ item.repeat):
            rivals &= ~second[x]
        for w in setbits(item.blocked):
            rivals &= hits[w]
            if not rivals:
                break
        if not rivals:
            kept |= 1 << i
    return [parts[i] for i in setbits(kept)]


def subset_unions(masks):
    union = [0] * 512
    for i in range(1, 512):
        least = i & -i
        union[i] = union[i ^ least] | masks[least.bit_length() - 1]
    return union


def test(pool, critical):
    mandatory, others = [], []
    for p in pool:
        uses = bool(p.names & 1)
        violates = bool(p.blocked & (1 << FIXES.index(critical)))
        if p.repeat & 1 or uses != violates:
            continue
        (mandatory if uses else others).append(p)
    choices = discard_weaker(mandatory) + discard_weaker(others)
    single, second, hits = masks(choices)
    one, two = subset_unions(single), subset_unions(second)
    all_choices = (1 << len(choices)) - 1
    stats = {"visits": 0, "no_remaining_constraint_covers_some_word": 0}

    def search(used, spent, needed):
        stats["visits"] += 1
        if not needed:
            return []
        eligible = all_choices & ~(one[spent] | two[used])
        best = None
        for w in setbits(needed):
            options = eligible & hits[w]
            if not options:
                stats["no_remaining_constraint_covers_some_word"] += 1
                return None
            count = options.bit_count()
            if best is None or count < best[0]:
                best = count, options
        for k in setbits(best[1]):
            p = choices[k]
            found = search(used | p.names, spent | (used & p.names) | p.repeat, needed & ~p.blocked)
            if found is not None:
                return [p] + found
        return None

    # One unit of x0's two-unit capacity is unavailable because it must stay loose.
    found = search(1, 0, (1 << len(FIXES)) - 1)
    return {"critical_word": critical, "choices_before_pruning": [len(mandatory), len(others)],
            "choices_after_pruning": len(choices), "cover": found, **stats}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    all_parts = proposals()
    prep = perf_counter() - start
    rows = []
    for raw in ([2] if args.pilot else [a | b for a in (0, 1, 2) for b in (0, 8, 72)]):
        then = perf_counter()
        row = test(all_parts, raw)
        row["seconds"] = round(perf_counter() - then, 6)
        rows.append(row)
    result = {"component_count": len(all_parts), "catalogue_seconds": round(prep, 6), "rows": rows,
              "seconds": round(perf_counter() - start, 6),
              "maximum_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    path = HERE / ("local_unread_verify_pilot.json" if args.pilot else "local_unread_verify.json")
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(path.name, result["seconds"], [(r["critical_word"], r["visits"], r["cover"]) for r in rows])


if __name__ == "__main__":
    main()
