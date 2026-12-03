"""Read the saved height-two growth and shrinking rows from their knot lists."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
import json
from pathlib import Path
import random

from pysat.solvers import Solver


OUT = Path(__file__).resolve().parent.parent / "out"
FOUNDER = (0, 9, 18)
CROSSINGS = tuple((i, 3 + i, 6 + (i + shift) % 3) for i in range(3) for shift in range(2))
TOP = (37, 38, 39)
ALL_KNOTS = tuple(product(range(9), range(9, 18), range(18, 27)))


def block_triple(knot):
    return tuple(distinction // 3 for distinction in knot)


def joining(knot):
    first, second, _ = block_triple(knot)
    return first != second - 3


COVER = {knot for knot in ALL_KNOTS if block_triple(knot) in CROSSINGS}
JOINING = {knot for knot in ALL_KNOTS if joining(knot)}
FULL_POOL = COVER | JOINING
PLAIN = {
    tuple(3 * block + member % 3 for block, member in zip(outer, inner))
    for outer, inner in product(CROSSINGS, repeat=2)
}


def pair_index(knots):
    by_pair = defaultdict(set)
    for knot in knots:
        for pair in combinations(knot, 2):
            by_pair[pair].add(knot)
    return by_pair


def reachable(start, by_pair, allowed):
    seen = {start}
    frontier = [start]
    while frontier:
        knot = frontier.pop()
        for pair in combinations(knot, 2):
            new = (by_pair[pair] & allowed) - seen
            frontier.extend(new)
            seen.update(new)
    return seen


def components(knots):
    remaining = set(knots)
    by_pair = pair_index(remaining)
    sizes = []
    while remaining:
        part = reachable(next(iter(remaining)), by_pair, remaining)
        sizes.append(len(part))
        remaining -= part
    return sorted(sizes, reverse=True)


def unequal(knot):
    return [[distinction + 1 for distinction in knot], [-distinction - 1 for distinction in knot]]


def majority_clause_set(inputs, output):
    """Use the eight rows of the truth table for one majority."""
    for word in product((0, 1), repeat=3):
        clause = [-literal if bit else literal for literal, bit in zip(inputs, word)]
        yield clause + [output if sum(word) >= 2 else -output]


def stop_facts(stop):
    if stop == "top":
        return (TOP,)
    return [tuple(28 + block for block in crossing) for crossing in CROSSINGS]


class HeightTwo:
    """Query first and second majorities with any subset of the supplied knots."""

    def __init__(self, knots):
        self.knots = list(knots)
        self.active = list(range(40, 40 + len(knots)))
        clauses = []
        for block in range(9):
            clauses.extend(majority_clause_set(range(3 * block + 1, 3 * block + 4), 28 + block))
        for group in range(3):
            clauses.extend(majority_clause_set(range(28 + 3 * group, 31 + 3 * group), TOP[group]))
        for select, knot in zip(self.active, self.knots):
            clauses.extend([[-select] + clause for clause in unequal(knot)])
        self.solver = Solver(bootstrap_with=clauses)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.solver.delete()

    def bound(self, fact, active):
        # Complementing all distinctions preserves all knots and complements each majority.
        return not self.solver.solve(assumptions=active + [-literal for literal in fact])

    def meets(self, facts, active):
        return all(self.bound(fact, active) for fact in facts)

    def first_binding(self, facts):
        if not self.meets(facts, self.active):
            return None
        lower, upper = 1, len(self.active)
        while lower < upper:
            middle = (lower + upper) // 2
            if self.meets(facts, self.active[:middle]):
                upper = middle
            else:
                lower = middle + 1
        return lower

    def metrics(self, length=None):
        active = self.active[:length]
        top = self.bound(TOP, active)
        needed = None
        if top:
            needed = [i for i in range(len(active)) if not self.bound(TOP, active[:i] + active[i + 1 :])]
        crossings = sum(self.bound(fact, active) for fact in stop_facts("cross"))
        return {
            "top bound": top,
            "knots needed": None if needed is None else len(needed),
            "crossings bound": crossings,
            "strict": top and len(needed) == len(active) and crossings == len(CROSSINGS),
        }, needed


def extra_gate_bond(knots):
    """Return an omitted triple that the gate rejects, or None if faithful.

    Every knot uses one distinction per group. Two opposite constant groups
    allow any word on the third. Prescribing an unequal word across all three
    groups allows group constants. This witnesses every singleton and pair
    word and every triple word except equal words across the three groups.
    The two equal words are equivalent by complement. If a proposed triple
    has an unheld pair, set its pair to zero, the rest of their groups to one,
    and the third group to zero. All knots still take both values. Thus only
    omitted triples with three held pairs need a solver check.
    """
    held = set(knots)
    pairs = pair_index(held)
    with Solver(bootstrap_with=[clause for knot in held for clause in unequal(knot)]) as solver:
        for knot in ALL_KNOTS:
            if knot in held or any(pair not in pairs for pair in combinations(knot, 2)):
                continue
            if not solver.solve(assumptions=[-distinction - 1 for distinction in knot]):
                return knot
    return None


def arm_from(path, pilot):
    data = json.loads(path.read_text())
    mode, pool, *args = data["argv"]
    if mode == "grow":
        cadence, q, runs, seed, *stop = args
        parameters = dict(cadence=int(cadence), q=q, stop=stop[0] if stop else "cross")
    else:
        runs, seed = args
        parameters = {}
    assert mode == data["mode"] and len(data["rows"]) == int(runs), path
    rows = data["rows"][:1] if pilot else data["rows"]
    return mode, pool, int(seed), parameters, rows


def next_options(by_pair, knots):
    return set().union(*(by_pair[pair] for knot in knots for pair in combinations(knot, 2))) - set(knots)


def fraction_range(fractions):
    return [str(min(fractions)), str(max(fractions))]


def summarize_growth(records, options):
    names = set().union(*(entry.keys() for entry in records))
    summary = {field: sum(entry.get(field, False) for entry in records) for field in sorted(names)}
    if options:
        summary["eligible joining fraction across checked prefixes"] = fraction_range(options)
    return summary


def growth_row(row, knots, candidate_pairs, cadence, q, stop, checker, terminal):
    seen = set()
    eligible = set()
    eligible_before_batch = set()
    needed_first = 0
    options = []
    for index, knot in enumerate(knots):
        if index == 0:
            assert knot == FOUNDER
        else:
            assert knot in eligible, (index, knot)
            if q == "u":
                options.append(Fraction(sum(joining(t) for t in eligible), len(eligible)))
            if cadence == 2:
                if index % 2:
                    eligible_before_batch = eligible.copy()
                else:
                    needed_first += knot not in eligible_before_batch
        seen.add(knot)
        eligible.discard(knot)
        for pair in combinations(knot, 2):
            eligible.update(candidate_pairs[pair] - seen)

    assert row["births"] == len(knots) - 1
    assert row["births"] % cadence == 0 or not eligible
    first_top = checker.first_binding((TOP,))
    first_cross = checker.first_binding(stop_facts("cross"))
    stop_prefix = first_top if stop == "top" else first_cross
    stopped = row["stop"]
    assert stopped in {"top bound", "every crossing bound", "stalled", "no candidate"}
    if stopped in {"top bound", "every crossing bound"}:
        assert stopped == ("top bound" if stop == "top" else "every crossing bound")
        assert stop_prefix is not None and 0 <= len(knots) - stop_prefix < cadence
    else:
        assert stop_prefix is None
        if stopped == "stalled":
            assert eligible and row["refused readings"] >= 100
        else:
            assert not eligible

    first_metrics, first_needed = checker.metrics(first_top) if first_top is not None else (None, None)
    if first_top is not None:
        assert first_metrics["top bound"] and (first_top - 1) in first_needed
        assert first_cross is None or first_top <= first_cross
    inside_pair = cadence == 2 and first_top is not None and first_top % 2 == 0
    if inside_pair:
        midpoint_bond = extra_gate_bond(knots[:first_top])
    else:
        midpoint_bond = None
    if first_top is None:
        assert not terminal["top bound"]
    diagnostics = {
        "first top-bound size": first_top,
        "first top-bound metrics": first_metrics,
        "first all-crossings-bound size": first_cross,
        "first top-binding intermediate extra bond": midpoint_bond,
        "first top binding was inside a pair": inside_pair,
        "second births requiring the first birth's pair": needed_first,
        "eligible knots at end": len(eligible),
    }
    counts = {
        "first top binding with fewer than six crossings": (
            first_top is not None and first_metrics["crossings bound"] < len(CROSSINGS)
        ),
        "strict individual prefixes": first_top is not None and first_metrics["strict"],
        "first top binding before the final stage": first_top is not None and first_top < len(knots),
        "first top binding inside a pair": inside_pair,
        "first top binding inside a pair and gate fails": inside_pair and midpoint_bond is not None,
        "first top binding inside stopping pair": stopped == "top bound" and inside_pair,
        "first top binding at end of stopping pair": stopped == "top bound" and cadence == 2 and not inside_pair,
        "all crossings first bound inside stopping pair": (
            stopped == "every crossing bound" and first_cross != len(knots)
        ),
        "second births requiring the first birth's pair": needed_first,
    }
    return diagnostics, counts, options


def shrink_deletions(knots, checker, needed):
    held = set(knots)
    by_pair = pair_index(held)
    deletion_types = Counter()
    sample = {}
    for i, knot in enumerate(knots):
        active = checker.active[:i] + checker.active[i + 1 :]
        if not checker.meets(stop_facts("cross"), active):
            deletion_types["unbinds a crossing"] += 1
            continue
        assert i not in needed
        left = held - {knot}
        reason = "leaves connected" if len(reachable(next(iter(left)), by_pair, left)) == len(left) else "disconnects"
        deletion_types[reason] += 1
        sample.setdefault(reason, knot)
    return dict(deletion_types), sample


def replay_first_growth_row(pool, seed, cadence, q, stop):
    """Regenerate a saved first row to verify the refusal streak and proposal rule."""
    rng = random.Random(seed)
    candidates = sorted(pool)
    candidate_pairs = pair_index(candidates)
    knots = [FOUNDER]
    streak = refusals = 0
    with HeightTwo(candidates) as checker:
        selects = dict(zip(candidates, checker.active))
        while True:
            if checker.meets(stop_facts(stop), [selects[knot] for knot in knots]):
                stopped = "top bound" if stop == "top" else "every crossing bound"
                break
            batch = []
            for _ in range(cadence):
                options = sorted(next_options(candidate_pairs, knots + batch))
                if not options:
                    break
                if q != "u":
                    ties = [knot for knot in options if joining(knot)]
                    others = [knot for knot in options if not joining(knot)]
                    if ties and others:
                        options = ties if rng.random() < float(q) else others
                batch.append(rng.choice(options))
            if not batch:
                stopped = "no candidate"
                break
            if extra_gate_bond(knots + batch) is None:
                knots.extend(batch)
                streak = 0
            else:
                refusals += 1
                streak += 1
                if streak == 100:
                    stopped = "stalled"
                    break
    return knots, stopped, refusals, streak


def replay_first_shrink_row(mode, seed):
    """Regenerate both saved first rows, retaining the actual offered order."""
    rng = random.Random(seed)
    candidates = sorted(FULL_POOL)
    by_pair = pair_index(candidates)
    if mode == "near":
        extra = [knot for knot in candidates if knot not in PLAIN]
        first = sorted(PLAIN)
        rng.shuffle(extra)
        added = []
        held = set(first)
        while len(reachable(first[0], by_pair, held)) != len(held):
            added.append(extra.pop())
            held.add(added[-1])
        rng.shuffle(first)
        order = first + added
    else:
        order = candidates[:]
        rng.shuffle(order)
        held = set(order)
    offered = len(order)
    kept_for_connection = []
    with HeightTwo(candidates) as checker:
        selects = dict(zip(candidates, checker.active))
        for knot in order:
            left = held - {knot}
            if checker.meets(stop_facts("cross"), [selects[k] for k in sorted(left)]):
                if left and len(reachable(next(iter(left)), by_pair, left)) == len(left):
                    held = left
                else:
                    kept_for_connection.append(knot)
    with HeightTwo(sorted(held)) as checker:
        _, needed = checker.metrics()
        final_needed = [checker.knots[index] for index in needed if checker.knots[index] in kept_for_connection]
    return sorted(held), offered, kept_for_connection, final_needed


def ranges(values):
    return [min(values), max(values)] if values else None


def terminal_summary(rows, audits):
    return {
        "rows": len(rows),
        "strict": sum(row["strict"] for row in rows),
        "gate": sum(row["gate"] for row in rows),
        "top bound": sum(row["top bound"] for row in rows),
        "crossings bound frequencies": dict(sorted(Counter(row["crossings bound"] for row in rows).items())),
        "stops": dict(Counter(row["stop"] for row in rows if "stop" in row)),
        "knot range": ranges([row["knots"] for row in rows]),
        "needed at top range when bound": ranges([row["knots needed"] for row in rows if row["top bound"]]),
        "joining knot range": ranges([row["joining knots"] for row in rows]),
        "refusals range": ranges([row["refused readings"] for row in rows if "refused readings" in row]),
        "eligible knots at end range": ranges([
            audit["eligible knots at end"] for audit in audits if "eligible knots at end" in audit
        ]),
        "shared-pair component counts": dict(Counter(len(row["shared-pair components"]) for row in rows)),
        "terminal extra bond witnesses": sum(audit["terminal extra bond"] is not None for audit in audits),
    }


def summarize_stopped(rows, audits):
    summary = {}
    for stop in ["top bound", "every crossing bound", "stalled"]:
        selected = [(row, audit) for row, audit in zip(rows, audits) if row["stop"] == stop]
        if not selected:
            continue
        subset, subset_audits = zip(*selected)
        summary[stop] = terminal_summary(subset, subset_audits)
        summary[stop]["first individual top-binding size range"] = ranges([
            audit["first top-bound size"] for audit in subset_audits if audit["first top-bound size"] is not None
        ])
        summary[stop]["first individual top-binding needed range"] = ranges([
            audit["first top-bound metrics"]["knots needed"] for audit in subset_audits
            if audit["first top-bound metrics"] is not None
        ])
        summary[stop]["first individual top-binding crossings range"] = ranges([
            audit["first top-bound metrics"]["crossings bound"] for audit in subset_audits
            if audit["first top-bound metrics"] is not None
        ])
    return summary


def row_results(rows, mode, pool, parameters):
    candidate_pairs = pair_index(pool)
    audits = []
    counts = []
    options = []
    for number, row in enumerate(rows, 1):
        knots = [tuple(knot) for knot in row["knots list"]]
        assert len(knots) == len(set(knots)) and set(knots) <= pool
        with HeightTwo(knots) as checker:
            metrics, needed = checker.metrics()
            extra = extra_gate_bond(knots)
            metrics.update({
                "gate": extra is None,
                "knots": len(knots),
                "joining knots": sum(joining(knot) for knot in knots),
                "shared-pair components": components(knots),
            })
            assert all(row[key] == value for key, value in metrics.items()), (number, row, metrics)
            audit = {"row": number, "terminal extra bond": extra}
            if needed is not None:
                needed_joining = sum(joining(knots[i]) for i in needed)
                audit["spare joining knots"] = metrics["joining knots"] - needed_joining
                audit["spare cover knots"] = len(knots) - len(needed) - audit["spare joining knots"]
            if mode == "grow":
                result, record, fractions = growth_row(row, knots, candidate_pairs, checker=checker, terminal=metrics,
                                                       **parameters)
                audit.update(result)
                counts.append(record)
                options.extend(fractions)
            else:
                deletions, witnesses = shrink_deletions(knots, checker, needed)
                audit["deletion types"] = deletions
                audit["deletion witnesses"] = witnesses
            audits.append(audit)
    return audits, counts, options


def first_replay(path, mode, pool, seed, params, row):
    expected = [tuple(knot) for knot in row["knots list"]]
    if mode == "grow":
        knots, stop, refusals, streak = replay_first_growth_row(pool, seed, **params)
        assert knots == expected and stop == row["stop"] and refusals == row["refused readings"], path
        return {"row": 1, "stop": stop, "total refusals": refusals, "terminal refusal streak": streak}
    knots, offered, kept_for_connection, final_needed = replay_first_shrink_row(mode, seed)
    assert knots == expected, path
    return {
        "row": 1,
        "knots offered to shrinking": offered,
        "retained for connectivity when offered": kept_for_connection,
        "retained for connectivity when offered and needed at the final top": final_needed,
    }


def capped_row_probe(rows, pool, cadence):
    """Seek one admitted continuation at the first refusal-capped stage of an arm."""
    capped = next(((i, row) for i, row in enumerate(rows, 1) if row["stop"] == "stalled"), None)
    if capped is None:
        return None
    number, row = capped
    knots = [tuple(knot) for knot in row["knots list"]]
    by_pair = pair_index(pool)
    options = next_options(by_pair, knots)
    if cadence == 1:
        batches = [(knot,) for knot in sorted(options)]
    else:
        rng = random.Random(0)
        firsts = sorted(options)
        rng.shuffle(firsts)
        batches = []
        for first in firsts[:256]:
            seconds = sorted(next_options(by_pair, knots + [first]))
            batches.append((first, rng.choice(seconds)) if seconds else (first,))
    for checked, batch in enumerate(batches, 1):
        if extra_gate_bond(knots + list(batch)) is None:
            return {"row": number, "batches checked": checked, "admitted next batch": batch}
    return {"row": number, "batches checked": len(batches), "admitted next batch": None}


def summarize_shrinking(audits):
    return {
        "rows with spare crossing-preserving deletions that disconnect": sum(
            "disconnects" in audit["deletion types"] for audit in audits
        ),
        "rows with a crossing-preserving deletion that leaves connected": sum(
            "leaves connected" in audit["deletion types"] for audit in audits
        ),
    }


def read_p6():
    """Determine what the six specified crossings alone imply at the top."""
    top_equal_words = []
    for word in product((0, 1), repeat=9):
        reads = [sum(word[i : i + 3]) >= 2 for i in range(0, 9, 3)]
        if len(set(reads)) == 1:
            top_equal_words.append(word)
    return {
        "equal-top words satisfying all crossings": sum(
            all(len({word[i] for i in crossing}) == 2 for crossing in CROSSINGS) for word in top_equal_words
        ),
        "equal-top words after omitting each crossing": [
            sum(all(len({word[i] for i in crossing}) == 2 for crossing in CROSSINGS if crossing != omitted)
                for word in top_equal_words)
            for omitted in CROSSINGS
        ],
    }


def run(pilot):
    by_mode = defaultdict(list)
    ordered = set()
    lists_by_set = defaultdict(list)
    founder_options = next_options(pair_index(FULL_POOL), [FOUNDER])
    result = {
        "method": "Truth-table majority clauses and assumptions over the saved knots. Exact three-group gate via omitted bonds. No study imports.",
        "pool": {
            "crossing-block knots": len(COVER),
            "joining knots": len(JOINING),
            "both types": len(COVER & JOINING),
            "omitted from combined pool": len(set(ALL_KNOTS) - FULL_POOL),
            "plain stage components": components(PLAIN),
            "combined pool components": components(FULL_POOL),
            "cover-only pool components": components(COVER),
            "founder eligible joining": sum(joining(knot) for knot in founder_options),
            "founder eligible cover": sum(not joining(knot) for knot in founder_options),
        },
        "named crossing sufficiency": read_p6(),
        "arms": {},
    }
    for path in sorted(OUT.glob("*.json")):
        if not path.name.startswith(("grow_", "conn_", "near_")):
            continue
        mode, pool_name, seed, params, rows = arm_from(path, pilot)
        pool = COVER if pool_name == "cover" else FULL_POOL
        audits, counts, options = row_results(rows, mode, pool, params)
        arm = terminal_summary(rows, audits)
        if mode == "grow":
            by_mode[(pool_name, params["stop"])].extend(zip(rows, audits, counts))
            arm["prefix checks"] = summarize_growth(counts, options)
            arm["by stop"] = summarize_stopped(rows, audits)
            arm["refusal cap probe"] = capped_row_probe(rows, pool, params["cadence"])
        else:
            by_mode[(mode, "shrink")].extend(zip(rows, audits))
            arm.update(summarize_shrinking(audits))
        arm["independent seeded replay"] = first_replay(path, mode, pool, seed, params, rows[0])
        for i, row in enumerate(rows, 1):
            knots = tuple(tuple(knot) for knot in row["knots list"])
            ordered.add(knots)
            lists_by_set[frozenset(knots)].append([path.name, i])
        arm["rows checked"] = audits
        result["arms"][path.name] = arm
    result["aggregate"] = {}
    for (pool_name, stop), entries in sorted(by_mode.items()):
        rows, audits, *counts = zip(*entries)
        group = terminal_summary(rows, audits)
        if counts:
            group["prefix checks"] = summarize_growth(counts[0], [])
            group["by stop"] = summarize_stopped(rows, audits)
        else:
            group.update(summarize_shrinking(audits))
        if stop == "cross" and pool_name == "cover+join":
            complete = [audit for row, audit in zip(rows, audits) if row["stop"] == "every crossing bound"]
            group["crossing-stop spare knots"] = {
                "cover range": ranges([audit["spare cover knots"] for audit in complete]),
                "joining range": ranges([audit["spare joining knots"] for audit in complete]),
                "rows with more spare cover than joining": sum(
                    audit["spare cover knots"] > audit["spare joining knots"] for audit in complete
                ),
            }
        result["aggregate"][f"{pool_name} {stop}"] = group
    proper_inclusions = []
    for (left, left_rows), (right, right_rows) in combinations(lists_by_set.items(), 2):
        if left < right:
            proper_inclusions.append([left_rows[0], right_rows[0]])
        elif right < left:
            proper_inclusions.append([right_rows[0], left_rows[0]])
    result["sample identities"] = {
        "ordered lists": len(ordered),
        "distinct labelled sets": len(lists_by_set),
        "identical labelled sets": [locations for locations in lists_by_set.values() if len(locations) > 1],
        "proper inclusions of labelled sets": proper_inclusions,
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="Only check the first saved row of each arm.")
    parser.add_argument("--output", type=Path)
    arguments = parser.parse_args()
    result = run(arguments.pilot)
    if arguments.output:
        arguments.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"aggregate": result["aggregate"], "sample identities": result["sample identities"]}, indent=2))


if __name__ == "__main__":
    main()
