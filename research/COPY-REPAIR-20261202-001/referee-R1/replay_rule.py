"""Replay copying with repair from the told covers and the two offer rules."""

from collections import defaultdict
from functools import cache
from itertools import combinations, count, permutations, product
import json
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Solver


ROOT = Path(__file__).resolve().parents[3]
FOUNDER = (0, 1, 2)
SLOTS = (0, 1, 2)
TRIPLES = tuple(product(SLOTS, repeat=3))
P6 = ((0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6))
PATTERNS = {
    "founder": ((0, 3, 6),),
    "P6": P6,
    "F5": ((0, 3, 6), (0, 4, 7), (0, 5, 8), (1, 3, 7), (2, 4, 6)),
    "S6": ((0, 3, 6), (0, 3, 7), (1, 4, 6), (1, 4, 7), (2, 5, 6), (2, 5, 8)),
    "C7": ((0, 3, 6), (0, 3, 7), (0, 4, 6), (1, 4, 7), (2, 4, 8), (2, 5, 7), (2, 5, 8)),
    "T7": ((0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7), (2, 4, 7), (2, 4, 8), (2, 5, 8)),
    "N7": ((0, 3, 6), (0, 3, 7), (0, 3, 8), (0, 4, 6), (0, 5, 6), (1, 3, 6), (2, 3, 6)),
    "P6-3": tuple(law for law in P6 if law != (0, 3, 7)),
    "P6+": (*P6, (0, 4, 6)),
    "K27": tuple(product(range(3), range(3, 6), range(6, 9))),
    "Q4": ((0, 3, 6), (1, 3, 7), (1, 4, 6), (0, 4, 7), (2, 5, 8)),
}


@cache
def class_table():
    source = ROOT / "research/COPY-COVER-20261202-001/out/firstcover_bound_2000.json"
    return json.loads(source.read_text())["class table"]


def slot_pattern(start):
    if not isinstance(start, str):
        given = start
    elif start.startswith("cls:"):
        given = class_table()[int(start[4:])]["class"]
    else:
        given = PATTERNS[start]
    pattern = tuple((a, b - 3, c - 6) for a, b, c in given)
    if (0, 0, 0) not in pattern or not set(pattern) <= set(TRIPLES):
        raise ValueError("the told cover must contain the founder and use three slots per group")
    return pattern


def indexed(pattern):
    return tuple((a, b + 3, c + 6) for a, b, c in pattern)


class BlockRecord:
    def __init__(self):
        self.round = 0
        self.groups = list(SLOTS)
        self.slots = [0, 0, 0]
        self.owners = list(FOUNDER)
        self.members = {}

    def begin(self):
        self.round += 1
        self.owners = list(range(len(self.slots)))

    def member(self, owner, slot):
        if self.slots[owner] == slot:
            return owner
        key = (self.round, owner, slot)
        if key not in self.members:
            self.members[key] = len(self.slots)
            self.slots.append(slot)
            self.owners.append(owner)
            self.groups.append(self.groups[owner])
        return self.members[key]

    def lay_on(self, parent, slots):
        return tuple(sorted(self.member(x, slots[self.groups[x]]) for x in parent))

    def group_order(self, law):
        return tuple(sorted(law, key=self.groups.__getitem__))

    def covers(self, laws):
        covers = defaultdict(list)
        for law in laws:
            ordered = self.group_order(law)
            owners = tuple(sorted(self.owners[x] for x in ordered))
            covers[owners].append(tuple(self.slots[x] for x in ordered))
        return covers

    def read_origin(self, parent):
        return tuple(sorted(self.owners[x] for x in parent))


def nae_clauses(laws):
    for law in laws:
        yield [x + 1 for x in law]
        yield [-x - 1 for x in law]


def extra_constraint(laws, record):
    """Return an extra constrained triple, or None for a faithful stage.

    Every law uses one distinction from each of three fixed groups. Giving
    two groups opposite constants satisfies all laws. This extends every
    pair pin, every pin on a triple using at most two groups, and every
    nonconstant pin on a triple using all three. The two constant pins are
    equivalent by complement. For three zero pins with an absent shared
    pair, fill the third group with zeros and the other two with ones except
    at that pair. All laws hold. The remaining tests use only absent triples
    with all three pairs present.
    """
    grouped = {record.group_order(law) for law in laws}
    first_second = defaultdict(set)
    first_third = defaultdict(set)
    second_third = defaultdict(set)
    for a, b, c in grouped:
        if (record.groups[a], record.groups[b], record.groups[c]) != SLOTS:
            raise ValueError("the gate requires one distinction per group in every law")
        first_second[a].add(b)
        first_third[a].add(c)
        second_third[b].add(c)
    candidates = [
        (a, b, c)
        for a, others in first_second.items()
        for b in others
        for c in first_third[a] & second_third[b]
        if (a, b, c) not in grouped
    ]
    if candidates:
        with Solver(bootstrap_with=nae_clauses(laws)) as solver:
            for trial in sorted(candidates):
                if not solver.solve(assumptions=[-x - 1 for x in trial]):
                    return trial
    return None


@cache
def registered_gate():
    directory = (ROOT / "experiments/KNOTS-ALONE-20261111-001A"
                 / "KNOTS-ALONE-20261111-001A-E001_knots_alone_census")
    sys.path.insert(0, str(directory))
    try:
        from knots_alone import read_law_sat
    finally:
        sys.path.pop(0)
    return read_law_sat


def check_registered(laws, limit, faithful):
    names = sorted({x for law in laws for x in law})
    if len(names) > limit:
        return False
    rename = {name: i for i, name in enumerate(names)}
    numbered = [tuple(rename[x] for x in law) for law in laws]
    registered = registered_gate()(len(names), numbered, frozenset((1, 2)))["faithful"]
    if faithful != registered:
        raise AssertionError((numbered, faithful, registered))
    return True


def majority_clauses(inputs, output):
    for a, b in combinations(inputs, 2):
        yield [-a, -b, output]
        yield [a, b, -output]


def crossing_bound(record, laws, parent):
    blocks = [[record.member(x, slot) + 1 for slot in SLOTS] for x in parent]
    outputs = list(range(len(record.slots) + 1, len(record.slots) + 4))
    clauses = list(nae_clauses(laws))
    for block, output in zip(blocks, outputs):
        clauses.extend(majority_clauses(block, output))
    with Solver(bootstrap_with=clauses) as solver:
        return not solver.solve(assumptions=[-x for x in outputs])


def last_readings(record, stages):
    final = len(stages) - 1
    numbers = count(1 + len(record.slots))
    clauses = []

    @cache
    def read(x, at):
        if at > final:
            return x + 1
        variables = []
        for slot in SLOTS:
            child = x if slot == record.slots[x] else record.members.get((at, x, slot))
            variables.append(next(numbers) if child is None else read(child, at + 1))
        result = next(numbers)
        clauses.extend(majority_clauses(variables, result))
        return result

    top = tuple(read(x, 1) for x in FOUNDER)
    crossings = [
        [tuple(read(x, final - layer + 1) for x in law) for law in stages[final - layer]]
        for layer in range(1, final)
    ]
    selectors = [next(numbers) for _ in stages[-1]]
    for selector, law in zip(selectors, stages[-1]):
        clauses.extend([-selector, *clause] for clause in nae_clauses((law,)))

    with Solver(bootstrap_with=clauses) as solver:
        def bound(readings, active):
            return not solver.solve(assumptions=[*active, *(-x for x in readings)])

        top_bound = bound(top, selectors)
        needed = None
        if top_bound:
            needed = sum(not bound(top, [*selectors[:i], -selector, *selectors[i + 1:]])
                         for i, selector in enumerate(selectors))
        summaries = [
            {"layer": layer, "crossings": len(laws), "bound": sum(bound(law, selectors) for law in laws)}
            for layer, laws in enumerate(crossings, 1)
        ]
    strict = top_bound and needed == len(selectors) and all(r["bound"] == r["crossings"] for r in summaries)
    return {"top bound": top_bound, "laws needed at the top": needed, "crossings": summaries, "strict": strict}


# Every block can have majority zero in four ways. Complement accounts for
# majority one. Each bit identifies one assignment with three zero majorities.
EQUAL_ZERO = tuple(product((0, 1, 2, 4), repeat=3))
FULL = (1 << len(EQUAL_ZERO)) - 1
RULED_OUT = {
    law: sum(1 << i for i, state in enumerate(EQUAL_ZERO)
             if len({(bits >> slot) & 1 for bits, slot in zip(state, law)}) == 1)
    for law in TRIPLES
}


@cache
def binding(pattern):
    masks = [RULED_OUT[law] for law in pattern]
    union = 0
    for mask in masks:
        union |= mask
    if union != FULL:
        return False, False
    for i, mask in enumerate(masks):
        others = 0
        for rest in masks[:i] + masks[i + 1:]:
            others |= rest
        if not mask & ~others:
            return True, False
    return True, True


@cache
def cover_class(pattern):
    return indexed(min(
        tuple(sorted(tuple(maps[i][law[group]] for i, group in enumerate(order)) for law in pattern))
        for order in permutations(SLOTS)
        for maps in product(tuple(permutations(SLOTS)), repeat=3)
    ))


@cache
def grown_classes():
    source = ROOT / "research/ONE-HELD-20261202-001/out"
    grown = {
        tuple(map(tuple, row["class"]))
        for name in ("strict_h3.json", "strict_h3_patterns_5.json")
        for row in json.loads((source / name).read_text())["classes"]
        if row.get("strict at height 3") and row["one held distinction"]["grown to the whole stage"]
    }
    if len(grown) != 4 or any(binding(slot_pattern(cover)) != (True, True) for cover in grown):
        raise ValueError("expected four grown classes, each least binding alone")
    return grown


def run(start, arm, rounds, seed, *, trace=False, registered_max=0):
    """Return the full round counters and final readings for a told cover.

    For optional trace detail, parent and read origin use stable distinction
    names. Cover patterns use the archive's founder-group slot names.
    """
    if arm not in ("A", "B") or not 1 <= rounds <= 3:
        raise ValueError("expected arm A or B and one to three rounds")
    first = slot_pattern(start)
    first_set = set(first)
    record = BlockRecord()
    rng = Random(seed)
    stage = [FOUNDER]
    present = {FOUNDER}
    held = set(FOUNDER)
    history = [tuple(stage)]
    counters = []
    traces = []
    check_count = 0

    for number in range(1, rounds + 1):
        parents = tuple(stage)
        origins = {parent: record.read_origin(parent) for parent in parents}
        covers_before = record.covers(parents) if number > 1 else {FOUNDER: first}
        read = {parent: covers_before[origins[parent]] for parent in parents}
        record.begin()
        by_parent = {parent: [record.lay_on(parent, slots) for slots in read[parent]] for parent in parents}
        row = dict.fromkeys(("births", "births that waited", "births never legal", "prefixes read",
                            "prefixes faithful", "refused and skipped", "repairs", "laws offered in repair",
                            "laws kept in repair", "offers that met nothing held"), 0)
        row.update({"round": number, "first refusal": None})
        trace_by_parent = []
        refused_copies = set()

        def try_law(law):
            nonlocal check_count
            prefix = [*stage, law]
            obstacle = extra_constraint(prefix, record)
            if registered_max:
                check_count += check_registered(prefix, registered_max, obstacle is None)
            row["births"] += 1
            row["prefixes read"] += 1
            if obstacle is None:
                stage.append(law)
                present.add(law)
                held.update(law)
                row["prefixes faithful"] += 1
            else:
                if row["first refusal"] is None:
                    row["first refusal"] = row["births"]
                row["refused and skipped"] += 1
            return obstacle

        pending = dict.fromkeys(law for laws in by_parent.values() for law in laws if law not in present)
        first_pass = True
        while pending:
            waiting = {}
            for law in pending:
                if held.isdisjoint(law):
                    waiting[law] = None
                elif try_law(law) is not None:
                    refused_copies.add(law)
            if first_pass:
                row["births that waited"] = len(waiting)
                first_pass = False
            if len(waiting) == len(pending):
                row["births never legal"] = len(waiting)
                break
            pending = waiting

        for parent in parents:
            proposed = by_parent[parent]
            missed = [law for law in proposed if law not in present]
            trigger = bool(missed) if arm == "A" else not crossing_bound(record, stage, parent)
            stop = "not triggered"
            offers = []
            kept_slots = []
            if trigger:
                row["repairs"] += 1
                physical_groups = [record.groups[x] for x in parent]
                missing_slots = set(TRIPLES).difference(read[parent])
                choices = sorted(missing_slots, key=lambda p: tuple(p[g] for g in physical_groups))
                rng.shuffle(choices)
                stop = "offers exhausted"
                for slots in choices:
                    law = record.lay_on(parent, slots)
                    if law in present:
                        outcome = "already held"
                    elif held.isdisjoint(law):
                        row["offers that met nothing held"] += 1
                        outcome = "met nothing held"
                    else:
                        row["laws offered in repair"] += 1
                        outcome = "refused" if try_law(law) is not None else "kept"
                    if trace:
                        offers.append({"slots": slots, "outcome": outcome})
                    if outcome == "kept":
                        kept_slots.append(slots)
                        row["laws kept in repair"] += 1
                        if arm == "A" or crossing_bound(record, stage, parent):
                            stop = "first law kept" if arm == "A" else "crossing bound"
                            break
            if trace:
                trace_by_parent.append({
                    "parent": parent,
                    "read origin": origins[parent],
                    "copy refused": [law for law in missed if law in refused_copies],
                    "copy never legal": [law for law in missed if law not in refused_copies],
                    "repair stop": stop,
                    "repair offers": offers,
                    "repair kept": indexed(kept_slots),
                })

        covers_after = record.covers(stage)
        census = dict.fromkeys(("covers", "a part of the first cover", "new laws", "least binding (alone)",
                                "new and least binding", "a grown strict class", "not bound (alone)",
                                "copied unchanged", "new least binding, copied unchanged", "read new least binding"), 0)
        new_classes = defaultdict(int)
        for i, parent in enumerate(parents):
            laid = tuple(sorted(covers_after[parent]))
            before = tuple(sorted(read[parent]))
            bound, least = binding(laid)
            new = not first_set.issuperset(laid)
            unchanged = laid == before
            read_new_least = not first_set.issuperset(before) and binding(before)[1]
            canonical = cover_class(laid) if least else None
            census["covers"] += 1
            census["a part of the first cover"] += not new
            census["new laws"] += new
            census["least binding (alone)"] += least
            census["new and least binding"] += new and least
            census["a grown strict class"] += canonical in grown_classes()
            census["not bound (alone)"] += not bound
            census["copied unchanged"] += unchanged
            census["new least binding, copied unchanged"] += read_new_least and unchanged
            census["read new least binding"] += read_new_least
            if new and least:
                new_classes[json.dumps(canonical)] += 1
            if trace:
                trace_by_parent[i].update({
                    "read": indexed(before), "laid": indexed(laid), "new": new, "bound alone": bound,
                    "least binding alone": least, "copied unchanged": unchanged, "read new least binding": read_new_least,
                    "class if least binding": canonical,
                })
        census["new least binding classes"] = dict(new_classes)
        row.update({"knots": len(stage), "covers laid": census})
        if number == 1:
            first_laid = tuple(sorted(covers_after[FOUNDER]))
        counters.append(row)
        history.append(tuple(stage))
        if trace:
            traces.append(trace_by_parent)

    result = {"start": start, "arm": arm, "seed": seed, "rounds": counters, "first cover laid (slots)": first_laid}
    result.update(last_readings(record, history))
    if trace:
        result["per-parent"] = traces
    if registered_max:
        result["registered verdicts cross-checked"] = check_count
    return result
