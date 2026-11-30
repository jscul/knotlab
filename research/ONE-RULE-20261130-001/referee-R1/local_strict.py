"""Count fixed strict systems using only the nine read distinctions and three-place laws."""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import resource
from time import perf_counter


HERE = Path(__file__).resolve().parent
GROUPS = (tuple(range(3)), tuple(range(3, 6)), tuple(range(6, 9)))
READINGS = tuple(sum(1 << x for x in choice if x is not None)
                 for choice in product(*[(None, *group) for group in GROUPS]))
TRIPLES = tuple(product(*GROUPS))
FULL = (1 << len(READINGS)) - 1


def scan(limit):
    source = []
    for support in TRIPLES:
        raw = sum(1 << x for x in support)
        excluded = sum(1 << i for i, state in enumerate(READINGS) if (state & raw) in (0, raw))
        source.append((raw, excluded))
    counts, bound, minimal = Counter(), Counter(), Counter()
    examples = {}
    minimal_examples = {}

    def visit(start, chosen, once, twice, excluded):
        size = len(chosen)
        counts[size] += 1
        if excluded == FULL:
            bound[size] += 1
            examples.setdefault(size, [TRIPLES[k] for k in chosen])
            for drop in chosen:
                others = 0
                for k in chosen:
                    if k != drop:
                        others |= source[k][1]
                if others == FULL:
                    break
            else:
                loose_count = (once ^ twice).bit_count()
                key = f"{size} laws, {loose_count} loose read distinctions"
                minimal[key] += 1
                minimal_examples.setdefault(key, [TRIPLES[k] for k in chosen])
        if size == 6:
            return
        for j in range(start, len(source)):
            new, forbidden = source[j]
            if new & twice:
                continue
            visit(j + 1, chosen + (j,), once | new, twice | (once & new), excluded | forbidden)

    for i, (new, forbidden) in enumerate(source[:limit]):
        visit(i + 1, (i,), new, 0, forbidden)
    return {"first_law_choices_examined": limit, "families_by_size": dict(sorted(counts.items())),
            "bound_by_size": dict(sorted(bound.items())), "first_examples": examples,
            "minimal_by_size_and_loose_count": minimal, "first_minimal_examples": minimal_examples,
            "all_000_reading_states": len(READINGS)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    started = perf_counter()
    result = scan(1 if args.pilot else len(TRIPLES))
    result.update(seconds=round(perf_counter() - started, 5), maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    suffix = "local_strict_pilot.json" if args.pilot else "local_strict.json"
    (HERE / suffix).write_text(json.dumps(result, indent=2) + "\n")
    print(suffix, result)
