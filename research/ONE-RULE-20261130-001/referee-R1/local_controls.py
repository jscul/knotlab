"""Enumerate all readings on two fixed arrangements of nine distinctions."""

import argparse
from collections import Counter
from contextlib import redirect_stdout
from functools import reduce
from io import StringIO
from itertools import combinations, islice
import json
from operator import and_
from pathlib import Path
import resource
from time import perf_counter

from knotlab.cli import main as knotlab


HERE = Path(__file__).resolve().parent
WIDTH = 9
RAW = range(1 << WIDTH)
ALL = (1 << len(RAW)) - 1
BITS = tuple(sum(1 << state for state in RAW if state & (1 << x)) for x in range(WIDTH))
BLOCKS = tuple(combinations(range(WIDTH), 3))
FOUR = ((0, 1, 2), (0, 3, 4), (1, 5, 6), (2, 7, 8))
CYCLIC = ((0, 5, 6), (1, 7, 8), (2, 3, 4))
SIX = ((0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6))
STOCK = ((0, 1, 2), (3, 4, 5), (6, 7, 8))


def cells(columns):
    parts = (ALL,)
    for col in columns:
        parts = tuple(part & value for part in parts for value in (ALL ^ col, col))
    return parts


def conjoin(masks):
    return reduce(and_, masks, ALL)


def read(block, rule):
    a, b, c = (BITS[x] for x in block)
    if rule == "majority":
        return (a & b) | (b & c) | (c & a)
    return a ^ b ^ c


def partitions():
    for a in BLOCKS:
        if a[0] != 0:
            break
        rest = tuple(x for x in range(WIDTH) if x not in a)
        for other in combinations(rest[1:], 2):
            b = (rest[0],) + other
            c = tuple(x for x in rest if x not in b)
            yield a, b, c


def images(mask, outputs):
    return [(mask & cell).bit_count() for cell in outputs]


def table(supports):
    fixes = [cells(BITS[x] for x in support) for support in supports]
    clauses = [ALL ^ part[index] for part in fixes for index in (0, -1)]
    laws = [clauses[i] & clauses[i + 1] for i in range(0, len(clauses), 2)]
    return fixes, clauses, laws, conjoin(laws)


def least_families(laws, exclusions):
    """All inclusion-minimal subsets ruling out the specified raw assignments."""
    minima = []
    for size in range(len(laws) + 1):
        for subset in combinations(range(len(laws)), size):
            chosen = set(subset)
            if any(earlier <= chosen for earlier in minima):
                continue
            if conjoin(laws[i] for i in subset) & exclusions == 0:
                minima.append(chosen)
    return [sorted(chosen) for chosen in minima]


def canonical(supports, blocks):
    """Encode the raw NAE constraints and majority definitions, then quantify raw distinctions."""
    clauses = []
    for support in supports:
        names = [f"x{x}" for x in support]
        clauses.extend((" ".join(names), " ".join("~" + name for name in names)))
    for value, block in zip("ABC", blocks, strict=True):
        for x, y in combinations(block, 2):
            clauses.extend((f"~x{x} ~x{y} {value}", f"x{x} x{y} ~{value}"))
    cnf = ";".join(clauses)
    reports = {}
    for contact in "ABC":
        stream = StringIO()
        with redirect_stdout(stream):
            code = knotlab(["check", "--cnf", cnf, "--loops", *(v for v in "ABC" if v != contact),
                            "--contact", contact, "--witnesses", *(f"x{i}" for i in range(WIDTH)), "--json"])
        assert code == 0
        report = json.loads(stream.getvalue())
        assert report["is_knot"]
        reports[contact] = {key: report[key] for key in ("binding", "loss_on_erasure", "coexistence", "is_knot")}
    return {"cnf": cnf, "checks_by_contact": reports}


def designated(supports, chosen, data):
    fixes, clauses, laws, accepted = data
    values = [read(block, "majority") for block in chosen]
    outputs = cells(values)
    fixed = []
    for i, col in enumerate(values):
        for j, parts in enumerate(fixes):
            rows = []
            for word, part in enumerate(parts):
                both = [int(bool(accepted & part & v)) for v in (ALL ^ col, col)]
                if any(both):
                    rows.append([word, both])
            fixed.append({"block": i, "knot": j, "reading_values_given_each_knot_word": rows})
    single_deletions = []
    for index in range(len(laws)):
        keep = conjoin(law for k, law in enumerate(laws) if k != index)
        counts = images(keep, outputs)
        restored = []
        for cell in (outputs[0], outputs[7]):
            examples = keep & cell
            restored.append(None if not examples else (examples & -examples).bit_length() - 1)
        single_deletions.append({"removed": index, "word_counts": counts, "pole_examples_raw_lsb_x0": restored})
    return {
        "blocks": chosen, "word_counts": images(accepted, outputs),
        "deletion_of_whole_knot": single_deletions, "reading_by_single_knot": fixed,
        "minimal_laws_for_both_poles": least_families(laws, outputs[0] | outputs[7]),
        "minimal_individual_clauses_for_000": least_families(clauses, outputs[0]),
        "minimal_individual_clauses_for_111": least_families(clauses, outputs[7]),
        "clause_numbering": "For knot i, clause 2i forbids 000 and clause 2i+1 forbids 111.",
        "canonical_check": canonical(supports, chosen),
    }


def scan(supports, example, limit):
    fixes, clauses, laws, accepted = data = table(supports)
    strict = {block for block in BLOCKS if all(len(set(block).intersection(s)) <= 1 for s in supports)}
    rules = {}
    for rule in ("majority", "parity"):
        values = {block: read(block, rule) for block in BLOCKS}
        reads = {}
        strongly_open = set()
        for block, one in values.items():
            fixes_per_knot = [[part & accepted for part in words if part & accepted] for words in fixes]
            readings = [[bool(part & one) and bool(part & ~one) for part in parts] for parts in fixes_per_knot]
            reads[block] = [i for i, conditions in enumerate(readings) if not any(conditions)]
            if all(all(conditions) for conditions in readings):
                strongly_open.add(block)
        hits = []
        counts = Counter()
        for triple in islice(partitions(), limit):
            counts["partitions_examined"] += 1
            meets_strict = all(block in strict for block in triple)
            counts["partitions_strict_before_reading_test"] += int(meets_strict)
            if any(reads[block] for block in triple):
                continue
            counts["partitions_after_single_knot_test"] += 1
            counts["strict_partitions_after_single_knot_test"] += int(meets_strict)
            outputs = cells(values[block] for block in triple)
            word_counts = images(accepted, outputs)
            if [i for i, n in enumerate(word_counts) if n] == list(range(1, 7)):
                hits.append({"blocks": triple, "strict": meets_strict, "word_counts": word_counts,
                             "every_feasible_one_knot_fix_leaves_each_reading_open":
                                 all(block in strongly_open for block in triple),
                             "minimal_law_sets": least_families(laws, outputs[0] | outputs[7])})
        rules[rule] = {"block_count": len(values), "blocks_free_of_single_knot_determination":
                       sum(not v for v in reads.values()), **counts, "hits": hits,
                       "strict_hits": sum(hit["strict"] for hit in hits)}
    return {"laws": supports, "allowed_raw_states": accepted.bit_count(), "all_raw_states": len(RAW),
            "strict_blocks": len(strict), "readings": rules, "designated": designated(supports, example, data)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="use 28 of the 280 ordered partitions for each fixture")
    args = parser.parse_args()
    started = perf_counter()
    limit = 28 if args.pilot else None
    results = {"four_fixed_laws": scan(FOUR, CYCLIC, limit), "six_fixed_laws": scan(SIX, STOCK, limit)}
    results["seconds"] = round(perf_counter() - started, 5)
    results["maximum_rss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    path = HERE / ("local_controls_pilot.json" if args.pilot else "local_controls.json")
    path.write_text(json.dumps(results, indent=2) + "\n")
    print(path.name, results["seconds"], {name: [len(result["hits"]) for result in obj["readings"].values()]
                                         for name, obj in results.items() if isinstance(obj, dict)})


if __name__ == "__main__":
    main()
