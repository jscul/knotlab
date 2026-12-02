"""Independent replay of the stage-template experiment from its recorded inputs.

Run from the repository root with OMP_NUM_THREADS=1 .venv/bin/python -B.
The gate below reads projections of tripartite not-all-equal laws. It does
not import the study's implementations or read its output to make offers.
"""

import argparse
from collections import Counter
from dataclasses import dataclass
from functools import cache
from itertools import combinations, permutations, product
import json
from pathlib import Path
from random import Random
from resource import getrlimit, getrusage, RLIMIT_AS, RUSAGE_SELF
from time import perf_counter

from pysat.solvers import Solver


STUDY = Path(__file__).resolve().parents[1]
REPOSITORY = STUDY.parents[1]

# The order of the source laws matters because the seed selects a cover index.
# Entries are triples of slots, with each of the three blocks numbered 0 to 2.
P6 = ((0, 0, 0), (1, 1, 1), (2, 2, 2), (0, 0, 1), (1, 1, 2), (2, 2, 0))
PATTERNS = {
    "P6": P6,
    "P6-3": P6[:3] + P6[4:],
    "P6+": P6 + ((0, 1, 0),),
    "S6": ((0, 0, 0), (0, 0, 1), (1, 1, 0), (1, 1, 1), (2, 2, 0), (2, 2, 2)),
    "F5": ((0, 0, 0), (0, 1, 1), (0, 2, 2), (1, 0, 1), (2, 1, 0)),
    "C7": ((0, 0, 0), (0, 0, 1), (0, 1, 0), (1, 1, 1), (2, 1, 2), (2, 2, 1), (2, 2, 2)),
    "N7": ((0, 0, 0), (0, 0, 1), (0, 0, 2), (0, 1, 0), (0, 2, 0), (1, 0, 0), (2, 0, 0)),
    "T7": ((0, 0, 0), (0, 0, 2), (0, 1, 2), (1, 1, 1), (2, 1, 1), (2, 1, 2), (2, 2, 2)),
}
SLOT_TRIPLES = tuple(product(range(3), repeat=3))
SLOT_INDEX = {triple: i for i, triple in enumerate(SLOT_TRIPLES)}
OUTCOMES = (
    "the removed cover by name", "holds the removed cover", "in R's class",
    "binds alone", "least binding alone", "a grown strict class",
    "crossing bound in the stage", "top bound", "every crossing bound", "strict",
)
EXACT_SOLVER = "lingeling"


@cache
def distinction_names(depth):
    labels = product(range(3), product(range(3), repeat=depth))
    return {label: number for number, label in enumerate(labels, 1)}


def name_law(word, names):
    return tuple(names[group, tuple(law[group] for law in word)] for group in range(3))


@dataclass(frozen=True)
class Hole:
    blocks: tuple
    base: frozenset
    removed: frozenset
    pool: tuple


@cache
def build_hole(pattern, height, index, keep, empty):
    names = distinction_names(height)
    words = tuple(product(pattern, repeat=height - 1))
    word = words[index]
    blocks = tuple(
        tuple(names[group, tuple(law[group] for law in word) + (slot,)] for slot in range(3))
        for group in range(3)
    )
    removed = frozenset(name_law(word + (law,), names) for law in pattern)
    base = set()
    if not empty:
        base = {name_law(full_word, names) for full_word in product(pattern, repeat=height)} - removed
    if keep != "none":
        kept_word = word + (word[-1] if keep == "own" else (0, 0, 0),)
        kept = name_law(kept_word, names)
        assert kept in removed
        base.add(kept)
    pool = tuple(law for law in product(*blocks) if law not in base)
    return Hole(blocks, frozenset(base), removed, pool)


def nae_clauses(triple):
    return list(triple), [-var for var in triple]


def faithful(stage):
    """Check the registered gate on stages with one member per group.

    Making two entire groups opposite witnesses every prescribed word on
    at most two distinctions, or on any triple spanning at most two groups.
    It also witnesses every nonconstant word on three groups. For an unwritten
    triple, only the all-equal words can therefore fail. If one of its pairs
    occurs in no law, put the triple and the pair's missing group at 0 and
    the other members of the pair's two groups at 1. This is a witness.
    Test all remaining unwritten triples for an all-zero witness.
    """
    first_two = {(x, y) for x, y, _ in stage}
    first_third = {}
    second_third = {}
    for x, y, z in stage:
        first_third.setdefault(x, set()).add(z)
        second_third.setdefault(y, set()).add(z)
    to_check = [
        (x, y, z)
        for x, y in sorted(first_two)
        for z in sorted(first_third[x] & second_third[y])
        if (x, y, z) not in stage
    ]
    if not to_check:
        return True
    clauses = [clause for law in sorted(stage) for clause in nae_clauses(law)]
    with Solver(name=EXACT_SOLVER, bootstrap_with=clauses) as solver:
        return all(solver.solve([-x, -y, -z]) for x, y, z in to_check)


def check_against_brute_force():
    laws = tuple(product((1, 2), (3, 4), (5, 6)))
    assignments = tuple(product(range(2), repeat=6))
    states = [{row for row in assignments if 0 < sum(row[var - 1] for var in law) < 3} for law in laws]
    for has_law in product((False, True), repeat=len(laws)):
        stage = {law for law, use in zip(laws, has_law) if use}
        held = sorted({var for law in stage for var in law})
        allowed = set(assignments).intersection(*(models for models, use in zip(states, has_law) if use))
        expected = bool(allowed) and all(
            len({tuple(row[var - 1] for var in distinctions) for row in allowed})
            == ((1 << size) - 2 * (distinctions in stage))
            for size in (1, 2, 3)
            for distinctions in combinations(held, size)
        )
        assert faithful(stage) == expected, stage
    return 2 ** len(laws)


def add_majority(solver, block, output):
    for value in product((0, 1), repeat=3):
        clause = [-var if bit else var for var, bit in zip(block, value)]
        clause.append(output if sum(value) >= 2 else -output)
        solver.add_clause(clause)


def crossing_binds(stage, blocks):
    last = max(var for block in blocks for var in block)
    last = max(last, max((max(law) for law in stage), default=0))
    outputs = [last + k for k in (1, 2, 3)]
    clauses = [clause for law in sorted(stage) for clause in nae_clauses(law)]
    with Solver(name=EXACT_SOLVER, bootstrap_with=clauses) as solver:
        for block, output in zip(blocks, outputs):
            add_majority(solver, block, output)
        # Complementing all distinctions exchanges all-zero and all-one.
        return not solver.solve([-output for output in outputs])


def read_stage(stage, pattern, height):
    count = 3 ** (height + 1)
    laws = sorted(stage)
    selectors = list(range(count + 1, count + 1 + len(laws)))
    with Solver(name=EXACT_SOLVER) as solver:
        for law, use in zip(laws, selectors):
            for clause in nae_clauses(law):
                solver.add_clause([-use] + clause)
        layer = list(range(1, count + 1))
        next_name = count + 1 + len(laws)
        every_crossing_bound = True
        for depth in range(height - 1, -1, -1):
            outputs = list(range(next_name, next_name + len(layer) // 3))
            for offset, output in enumerate(outputs):
                add_majority(solver, layer[3 * offset:3 * (offset + 1)], output)
            next_name += len(outputs)
            layer = outputs
            if depth:
                names = distinction_names(depth)
                for word in product(pattern, repeat=depth):
                    crossing = [layer[name - 1] for name in name_law(word, names)]
                    if solver.solve(selectors + [-reading for reading in crossing]):
                        every_crossing_bound = False
        top_zero = [-reading for reading in layer]
        top_bound = not solver.solve(selectors + top_zero)
        needed = None
        if top_bound:
            needed = sum(
                solver.solve(selectors[:i] + [-use] + selectors[i + 1:] + top_zero)
                for i, use in enumerate(selectors)
            )
    return {
        "top bound": top_bound,
        "laws needed at the top": needed,
        "laws": len(laws),
        "every crossing bound": every_crossing_bound,
        "strict": top_bound and needed == len(laws) and every_crossing_bound,
    }


@cache
def slot_relabelings():
    orders = tuple(permutations(range(3)))
    return tuple(
        tuple(
            SLOT_INDEX[tuple(slot_orders[group][triple[group_order[group]]] for group in range(3))]
            for triple in SLOT_TRIPLES
        )
        for group_order in orders
        for slot_orders in product(orders, repeat=3)
    )


@cache
def cover_class(slots):
    indexes = tuple(SLOT_INDEX[triple] for triple in slots)
    canonical = min(tuple(sorted(relabel[i] for i in indexes)) for relabel in slot_relabelings())
    return tuple(
        tuple(slot + 3 * group for group, slot in enumerate(SLOT_TRIPLES[i]))
        for i in canonical
    )


@cache
def grown_classes():
    source = REPOSITORY / "research/ONE-HELD-20261202-001/out"
    files = ("strict_h3.json", "strict_h3_patterns_5.json")
    return {
        tuple(map(tuple, row["class"]))
        for name in files
        for row in json.loads((source / name).read_text())["classes"]
        if row.get("strict at height 3") and row["one held distinction"]["grown to the whole stage"]
    }


def read_cover(slots):
    laws = tuple(tuple(1 + slot + 3 * group for group, slot in enumerate(t)) for t in slots)
    blocks = ((1, 2, 3), (4, 5, 6), (7, 8, 9))
    bound = crossing_binds(laws, blocks)
    least = bound and all(not crossing_binds(laws[:i] + laws[i + 1:], blocks) for i in range(len(laws)))
    return bound, least


def replay(pattern_name, height, arm, keep, empty, seed, *, retry_refusals=True):
    pattern = PATTERNS[pattern_name]
    index = seed % (len(pattern) ** (height - 1))
    hole = build_hole(pattern, height, index, keep, empty)
    to_slots = tuple({var: slot for slot, var in enumerate(block)} for block in hole.blocks)

    def slots(law):
        return tuple(to_slots[group][var] for group, var in enumerate(law))

    stage = set(hole.base)
    held = {var for law in stage for var in law}
    assert faithful(stage), (pattern_name, height, arm, keep, empty, seed)
    order = list(hole.pool)
    Random(seed).shuffle(order)
    offered = Counter()
    kept_after_refusal = 0

    def offer(law):
        nonlocal kept_after_refusal
        offered[law] += 1
        if not faithful(stage | {law}):
            return False
        kept_after_refusal += offered[law] > 1
        held.update(law)
        stage.add(law)
        return True

    if arm == "G":
        while True:
            kept_on_pass = 0
            for law in order:
                if law not in stage and (retry_refusals or law not in offered) and held.intersection(law):
                    kept_on_pass += offer(law)
            if kept_on_pass == 0:
                break
        stop = "pass kept nothing"
    else:
        pending = order.copy()
        while pending:
            if crossing_binds(stage, hole.blocks):
                stop = "bound with offers remaining"
                break
            eligible = next((law for law in pending if held.intersection(law)), None)
            if eligible is None:
                stop = "pool has no eligible triple"
                break
            pending.remove(eligible)
            offer(eligible)
        else:
            stop = "pool exhausted"

    local = stage.intersection(product(*hole.blocks))
    slot_triples = tuple(sorted(map(slots, local)))
    canonical = cover_class(slot_triples)
    binds_alone, least_binding = read_cover(slot_triples)
    row = {
        "pattern": pattern_name,
        "h": height,
        "arm": arm,
        "keep": keep,
        "empty": empty,
        "seed": seed,
        "cover index": index,
        "offered": sum(offered.values()),
        "kept": len(stage) - len(hole.base),
        "laws on the blocks": len(local),
        "the removed cover by name": local == hole.removed,
        "holds the removed cover": hole.removed <= local,
        "in R's class": canonical == cover_class(tuple(sorted(pattern))),
        "class": list(map(list, canonical)),
        "binds alone": binds_alone,
        "least binding alone": least_binding,
        "a grown strict class": canonical in grown_classes(),
        "crossing bound in the stage": crossing_binds(stage, hole.blocks),
    }
    if not empty:
        row.update(read_stage(stage, pattern, height))
    trace = {
        "named slot triples": slot_triples,
        "stop": stop,
        "distinct triples offered": len(offered),
        "repeat offers": sum(offered.values()) - len(offered),
        "triple kept after refusal": kept_after_refusal,
        "triples in the pool": len(order),
    }
    if pattern_name == "F5" and height == 2 and arm == "B" and keep == "own":
        trace["offer sequence"] = [(slots(law), law in stage) for law in offered]
    return row, trace


def recount(source, scope):
    pattern = source["pattern"]
    arm = source["arm"]
    height = source["h"]
    keep = source["keep"]
    empty = source["empty"]
    key = (pattern, height, arm, keep)
    standard = height == 2 and keep == "own"
    if scope == "all":
        seeds = range(1, source["seeds"] + 1)
    elif scope == "smoke":
        seeds = {
            ("P6", "G"): (1, 75, 100), ("N7", "G"): (1, 7, 100), ("F5", "G"): (1, 3, 136),
            ("P6", "B"): (1, 18), ("N7", "B"): (1, 7), ("F5", "B"): (1, 136, 500),
        }.get((pattern, arm), (1,)) if standard else (1, 2, source["seeds"])
    elif scope == "focused" and standard and pattern in {"P6", "N7"}:
        seeds = range(1, 101)
    elif scope == "focused" and key == ("F5", 2, "B", "own"):
        seeds = range(1, 501)
    else:
        return None
    t0 = perf_counter()
    totals = Counter({field: 0 for field in OUTCOMES})
    schedule = Counter({
        "runs that retried a refused triple": 0,
        "runs that kept a triple previously refused": 0,
        "runs that did not offer the whole pool": 0,
        "repeat offers": 0,
    })
    stops = Counter()
    once_changes = Counter()
    once_shifts = Counter()
    once_named_sets = {}
    differences = Counter()
    examples = {}
    rows = []
    for seed in seeds:
        actual, trace = replay(pattern, height, arm, keep, empty, seed)
        stored = source["rows"][seed - 1]
        assert stored["seed"] == seed and set(stored) == set(actual)
        disagree = [field for field, value in stored.items() if actual[field] != value]
        if disagree:
            differences.update(disagree)
            if len(examples) < 5:
                examples[seed] = {
                    field: {"replayed": actual[field], "stored": stored[field]} for field in disagree
                }
        totals.update(field for field in OUTCOMES if actual.get(field))
        stops[trace["stop"]] += 1
        schedule["runs that retried a refused triple"] += trace["repeat offers"] > 0
        schedule["runs that kept a triple previously refused"] += trace["triple kept after refusal"] > 0
        schedule["runs that did not offer the whole pool"] += trace["distinct triples offered"] < trace["triples in the pool"]
        schedule["repeat offers"] += trace["repeat offers"]
        if trace["triple kept after refusal"]:
            once, single_offer_trace = replay(pattern, height, arm, keep, empty, seed, retry_refusals=False)
            assert trace["named slot triples"] != single_offer_trace["named slot triples"]
            once_named_sets[seed] = slot_mask(single_offer_trace["named slot triples"])
            for field in OUTCOMES:
                if field in actual and once[field] != actual[field]:
                    once_changes[field] += 1
                    once_shifts[field] += int(once[field]) - int(actual[field])
        retained = ("seed", "cover index", "offered", *OUTCOMES)
        rows.append({
            **{field: actual[field] for field in retained if field in actual},
            **trace,
            "disagreeing fields": disagree,
        })
    return {
        "pattern": pattern,
        "height": height,
        "arm": arm,
        "kept law": keep,
        "no template": empty,
        "original seeds": source["seeds"],
        "replayed seeds": len(rows),
        "rows matching every stored field": sum(not row["disagreeing fields"] for row in rows),
        "counts": {field: count for field, count in totals.items() if field in actual},
        "schedule": schedule,
        "runs by stop condition": stops,
        "literal once comparison": {
            "named sets changed": len(once_named_sets),
            "changed runs by outcome": once_changes,
            "outcome count shifts (once minus original)": once_shifts,
            "replacement named set masks by changed seed": once_named_sets,
        },
        "disagreement counts by field": differences,
        "first five discrepancies": examples,
        "seconds": round(perf_counter() - t0, 3),
        "rows": rows,
    }


def f5_arm_b_pair(panels):
    both = [panel for panel in panels.values() if panel["pattern"] == "F5" and panel["arm"] == "B"
            and panel["height"] == 2 and panel["kept law"] == "own"]
    template, baseline = sorted(both, key=lambda panel: panel["no template"])
    rows = list(zip(template["rows"], baseline["rows"], strict=True))
    assert all(t["seed"] == b["seed"] for t, b in rows)

    def offers(row):
        return [triple for triple, _ in row["offer sequence"]]

    examples = {
        t["seed"]: {
            "template offers": t["offer sequence"],
            "no-template offers": b["offer sequence"],
            "template final named set": t["named slot triples"],
            "no-template final named set": b["named slot triples"],
        }
        for t, b in rows if t["seed"] in {1, 136, 500}
    }
    return {
        "pattern": "Five-law strict pattern",
        "pairs": len(rows),
        "different first eligible offer": sum(offers(t)[:1] != offers(b)[:1] for t, b in rows),
        "different complete offer sequence": sum(offers(t) != offers(b) for t, b in rows),
        "same final named slot triples": sum(t["named slot triples"] == b["named slot triples"] for t, b in rows),
        "template class return seeds": [t["seed"] for t, _ in rows if t["in R's class"]],
        "no-template class return seeds": [b["seed"] for _, b in rows if b["in R's class"]],
        "example sequences (slot triple, kept)": examples,
    }


def first_hundred(panels):
    counts = {}
    fields = ("the removed cover by name", "in R's class", "holds the removed cover")
    for name, panel in panels.items():
        if panel["pattern"] in {"P6", "N7"} and panel["arm"] == "G" and panel["height"] == 2 and panel["kept law"] == "own":
            first = [row for row in panel["rows"] if row["seed"] <= 100]
            if len(first) == 100:
                counts[name] = {field: sum(row[field] for row in first) for field in fields}
    return counts


def slot_mask(triples):
    return sum(1 << SLOT_INDEX[triple] for triple in triples)


def compact_panel(panel):
    rows = panel["rows"]
    seeds = [row["seed"] for row in rows]
    seed_order = f"1 through {len(rows)}" if seeds == list(range(1, len(rows) + 1)) else seeds
    return {
        **{key: value for key, value in panel.items() if key != "rows"},
        "seeds that kept an earlier refusal": [row["seed"] for row in rows if row["triple kept after refusal"]],
        "seeds with stored-field discrepancies": {
            row["seed"]: row["disagreeing fields"] for row in rows if row["disagreeing fields"]
        },
        "seed order for arrays": seed_order,
        "offers by seed": [row["offered"] for row in rows],
        "named set masks by seed": [slot_mask(row["named slot triples"]) for row in rows],
    }


def arm_summaries(panels):
    summaries = {}
    for arm in ("G", "B"):
        panel_list = [panel for panel in panels.values() if panel["arm"] == arm]
        schedule = Counter()
        stops = Counter()
        once_changes = Counter()
        once_shifts = Counter()
        for panel in panel_list:
            schedule.update(panel["schedule"])
            stops.update(panel["runs by stop condition"])
            once_changes.update(panel["literal once comparison"]["changed runs by outcome"])
            once_shifts.update(panel["literal once comparison"]["outcome count shifts (once minus original)"])
        summaries[arm] = {
            "panels": len(panel_list),
            "rows": sum(panel["replayed seeds"] for panel in panel_list),
            "schedule": schedule,
            "runs by stop condition": stops,
        }
        if arm == "G":
            summaries[arm]["literal once comparison"] = {
                "named sets changed": schedule["runs that kept a triple previously refused"],
                "changed runs by outcome": once_changes,
                "outcome count shifts (once minus original)": once_shifts,
            }
    return summaries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope", choices=("smoke", "focused", "all"), default="focused")
    parser.add_argument("--output", type=Path, help="write the replay rows here")
    args = parser.parse_args()
    start = perf_counter()
    checked_stages = check_against_brute_force()
    panels = {}
    for path in sorted((STUDY / "out").glob("template_*.json")):
        panel = recount(json.loads(path.read_text()), args.scope)
        if panel is not None:
            panels[path.name] = panel
            print(path.name, panel["rows matching every stored field"], "/", panel["replayed seeds"],
                  panel["disagreement counts by field"], f'{panel["seconds"]:.3f}s', flush=True)
    seconds = round(perf_counter() - start, 3)
    peak = getrusage(RUSAGE_SELF).ru_maxrss
    print(f"{seconds:.3f}s wall, {peak} KiB peak RSS", flush=True)
    if args.output:
        command_path = Path(__file__).resolve().relative_to(REPOSITORY)
        address_space_bytes, _ = getrlimit(RLIMIT_AS)
        cap = f"ulimit -v {address_space_bytes // 1024} && " if address_space_bytes >= 0 else ""
        report = {
            "command from repository root": f"{cap}OMP_NUM_THREADS=1 .venv/bin/python -B {command_path}"
                                            f" --scope {args.scope} --output {args.output}",
            "scope": args.scope,
            "gate": "Independent exact tripartite NAE projections. The source gate was not imported.",
            "gate validation": {"all possible stages on three groups of two slots compared to direct projection": checked_stages},
            "workers": 1,
            "address space cap bytes": address_space_bytes,
            "wall seconds before output": seconds,
            "peak RSS before output KiB (Linux)": peak,
            "replay coverage": {
                "panels": len(panels),
                "rows replayed": sum(panel["replayed seeds"] for panel in panels.values()),
                "rows matching every stored field": sum(panel["rows matching every stored field"] for panel in panels.values()),
            },
            "P6 and N7 arm G seeds 1 through 100": first_hundred(panels),
            "paired five-law strict pattern, arm B": f5_arm_b_pair(panels),
            "arms": arm_summaries(panels),
            "arm G literal once comparison": (
                "A refused triple was not retried, but a triple that was ineligible could still be offered later. "
                "Only trajectories that kept an earlier refusal were rerun. Until such an acceptance, removing "
                "failed retries changes no held distinction or kept law."
            ),
            "named set masks": "Integer bit 9a + 3b + c records the law on zero-based slots (a, b, c).",
            "panels": {key: compact_panel(panel) for key, panel in panels.items()},
        }
        with args.output.open("w") as output:
            json.dump(report, output, indent=2)
            output.write("\n")


if __name__ == "__main__":
    main()
