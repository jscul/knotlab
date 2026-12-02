"""Rebuild the ordered copy and written rules from slot triples.

Only the optional registered gate calls the registered reader. The exact
tripartite gate below reduces the same finite projection tests.
"""

import argparse
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, product
import json
from pathlib import Path
import sys
from time import monotonic

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FOUNDER = (0, 1, 2)
ZERO_SLOTS = (0, 0, 0)
P6 = [(0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6)]
PATTERNS = {
    "P6": P6,
    "S6": [(0, 3, 6), (0, 3, 7), (1, 4, 6), (1, 4, 7), (2, 5, 6), (2, 5, 8)],
    "F5": [(0, 3, 6), (0, 4, 7), (0, 5, 8), (1, 3, 7), (2, 4, 6)],
    "C7": [(0, 3, 6), (0, 3, 7), (0, 4, 6), (1, 4, 7), (2, 4, 8), (2, 5, 7), (2, 5, 8)],
    "P6-3": [law for law in P6 if law != (0, 3, 7)],
    "P6+": [*P6, (0, 4, 6)],
    "T7": [(0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7), (2, 4, 7), (2, 4, 8), (2, 5, 8)],
    "N7": [(0, 3, 6), (0, 3, 7), (0, 3, 8), (0, 4, 6), (0, 5, 6), (1, 3, 6), (2, 3, 6)],
    "K27": list(product(range(3), range(3, 6), range(6, 9))),
    "Q4": [(0, 3, 6), (1, 3, 7), (1, 4, 6), (0, 4, 7), (2, 5, 8)],
}


def to_slots(pattern):
    return tuple(tuple(value - 3 * group for group, value in enumerate(law)) for law in pattern)


def nae_clauses(laws):
    for law in laws:
        literals = [var + 1 for var in law]
        yield literals
        yield [-lit for lit in literals]


def extra_nae(laws, groups):
    """Find a 3-distinction constraint on a law absent from a tripartite stage.

    Setting two entire groups to opposite values satisfies every law. Hence
    every pair and every triple pin extends this way, except a monochromatic
    pin on one distinction in each group. Those pins come in complementary
    pairs. For an all-zero cross-group pin with an absent held pair, set its
    third group to zero and the other two groups to one except at the pins.
    Only a law containing that absent pair could fail. The remaining triples
    have all three pairs held; test their all-zero pins exactly by SAT.
    """
    group_laws = {tuple(sorted(law, key=groups.__getitem__)) for law in laws}
    if any(tuple(groups[var] for var in law) != (0, 1, 2) for law in group_laws):
        raise ValueError("the projection test requires one distinction from each group")
    ab, ac, bc = defaultdict(set), defaultdict(set), defaultdict(set)
    for a, b, c in group_laws:
        ab[a].add(b)
        ac[a].add(c)
        bc[b].add(c)
    candidates = sorted((a, b, c) for a, bs in ab.items() for b in bs
                        for c in ac[a] & bc[b] if (a, b, c) not in group_laws)
    if candidates:
        with Solver(bootstrap_with=nae_clauses(laws)) as solver:
            for law in candidates:
                if not solver.solve(assumptions=[-var - 1 for var in law]):
                    return law
    return None


@lru_cache(maxsize=1)
def registered_reader():
    path = (ROOT / "experiments" / "KNOTS-ALONE-20261111-001A"
            / "KNOTS-ALONE-20261111-001A-E001_knots_alone_census")
    sys.path.insert(0, str(path))
    try:
        from knots_alone import LAWS, read_law_sat
    finally:
        sys.path.pop(0)
    return read_law_sat, LAWS["NAE"]


def registered_verdict(laws):
    reader, law = registered_reader()
    # First-appearance numbering keeps the registered reader's universe dense.
    renumber = {}
    for knot in laws:
        for var in knot:
            if var not in renumber:
                renumber[var] = len(renumber)
    stage = sorted(tuple(sorted(renumber[var] for var in knot)) for knot in laws)
    return bool(reader(len(renumber), stage, law).get("faithful"))


class BlockRecord:
    def __init__(self):
        self.groups = [0, 1, 2]
        self.address = [(), (), ()]
        self.owner = list(FOUNDER)
        self.members = {}
        self.round = 0
        self.kept_slots = []

    def grouped(self, law):
        return tuple(sorted(law, key=self.groups.__getitem__))

    def name(self, law):
        def distinction_name(var):
            number = self.groups[var]
            for slot in self.address[var]:
                number = 3 * number + slot
            return number

        return tuple(distinction_name(var) for var in self.grouped(law))

    def pattern(self, laws):
        by_blocks = defaultdict(list)
        for law in laws:
            ordered = self.grouped(law)
            key = tuple(self.owner[var] for var in ordered)
            by_blocks[key].append(tuple(self.address[var][-1] for var in ordered))
        return [tuple(by_blocks[tuple(self.owner[var] for var in self.grouped(law))]) for law in laws]

    def begin_round(self, reset_slots=False):
        self.round += 1
        self.kept_slots = [0 if reset_slots or not word else word[-1] for word in self.address]
        for var, slot in enumerate(self.kept_slots):
            self.owner[var] = var
            self.address[var] += (slot,)

    def member(self, parent, slot):
        if self.kept_slots[parent] == slot:
            return parent
        key = (self.round, parent, slot)
        if key not in self.members:
            result = len(self.groups)
            self.members[key] = result
            self.groups.append(self.groups[parent])
            self.owner.append(parent)
            self.address.append((*self.address[parent][:-1], slot))
        return self.members[key]

    def put(self, parent, slots, *, physical_order):
        targets = dict(zip(self.grouped(parent), slots))
        members = [self.member(var, targets[var]) for var in (parent if physical_order else targets)]
        return tuple(sorted(members))


@dataclass(frozen=True)
class Attempt:
    law: tuple
    named_law: tuple
    admitted: bool
    obstruction: tuple | None


@dataclass(frozen=True)
class Round:
    number: int
    parents: tuple
    named_start: tuple
    accepted: tuple
    named_stage: tuple
    attempts: tuple
    never_legal: tuple
    waited: int
    read_patterns: tuple
    laid_patterns: tuple
    stopped: str | None

    @property
    def first_refusal(self):
        return next((i for i, attempt in enumerate(self.attempts, 1) if not attempt.admitted), None)

    @property
    def recorded(self):
        # The stopped-run output includes the refused prefix; it is not a kept law.
        if self.stopped == "refusal":
            return (*self.accepted, self.attempts[-1].law)
        return self.accepted


@dataclass(frozen=True)
class Run:
    rounds: tuple
    record: BlockRecord
    first: tuple


def order_written(pattern):
    """The written-slot-0 rule's first shared candidate, restarting the scan each time."""
    waiting = [law for law in pattern if law != ZERO_SLOTS]
    reached = {(group, 0) for group in range(3)}
    ordered = []
    while waiting:
        index = next((i for i, law in enumerate(waiting)
                      if reached.intersection(enumerate(law))), None)
        if index is None:
            return (*ordered, *waiting)
        law = waiting.pop(index)
        reached.update(enumerate(law))
        ordered.append(law)
    return tuple(ordered)


def run(pattern, rounds, *, arm="copy", skip=False, birth_limit=None, gate="exact"):
    """Replay a told first cover, preserving each arm's within-round proposal order."""
    if arm not in ("copy", "fixed", "fixed-last", "self-cover") or gate not in ("exact", "registered"):
        raise ValueError((arm, gate))
    first = to_slots(pattern)
    if ZERO_SLOTS not in first or any(any(slot not in range(3) for slot in law) for law in first):
        raise ValueError("the told cover must include the founder and use three slots per group")
    written_slot_zero = arm == "self-cover"
    self_cover_first = order_written(first) if written_slot_zero else ()
    record = BlockRecord()
    kept = [FOUNDER]
    result = []
    for number in range(1, rounds + 1):
        parents = tuple(kept)
        if written_slot_zero:
            patterns = [self_cover_first] * len(parents)
        elif number == 1 or arm == "fixed":
            patterns = [first] * len(parents)
        else:
            patterns = record.pattern(parents)

        record.begin_round(reset_slots=written_slot_zero)
        named_start = tuple(record.name(law) for law in parents)
        if arm == "fixed-last" and number > 1:
            extras = [tuple(law for law in first if law not in current) for current in patterns]
            batches = [*zip(parents, patterns), *zip(parents, extras)]
        else:
            batches = list(zip(parents, patterns))

        known = set(kept)
        held = {var for law in kept for var in law}
        offered = []
        for parent, pattern_slots in batches:
            offered.extend(record.put(parent, law, physical_order=number > 1 and not written_slot_zero)
                           for law in pattern_slots)
        pending = [law for law in dict.fromkeys(offered) if law not in known]
        attempts = []
        stopped = None
        waited = 0
        first_pass = True
        while pending and not stopped:
            later = []
            attempted_before = len(attempts)
            for law in pending:
                if held.isdisjoint(law):
                    later.append(law)
                    waited += first_pass
                    continue
                if number == rounds and birth_limit is not None and len(attempts) == birth_limit:
                    stopped = "limit"
                    break
                proposal = [*kept, law]
                if gate == "registered":
                    obstruction = None
                    admitted = registered_verdict(proposal)
                else:
                    obstruction = extra_nae(proposal, record.groups)
                    admitted = obstruction is None
                attempts.append(Attempt(law, record.name(law), admitted,
                                        None if admitted or obstruction is None else record.name(obstruction)))
                if admitted:
                    kept.append(law)
                    held.update(law)
                elif not skip:
                    stopped = "refusal"
                    break
            first_pass = False
            pending = later
            if len(attempts) == attempted_before:
                break

        laid = record.pattern([*parents, *kept[len(parents):]])[:len(parents)]
        result.append(Round(number, parents, named_start, tuple(kept),
                            tuple(record.name(law) for law in kept), tuple(attempts),
                            tuple(pending) if stopped is None else (), waited, tuple(patterns),
                            tuple(laid), stopped))
        if number == 1:
            # Fixed controls use the stage's first cover, in lexicographic slot order.
            first = tuple(sorted(laid[0]))
        if stopped:
            break
    return Run(tuple(result), record, first)


def power(pattern, depth):
    """Direct product by named distinctions, computed without the rule or block record."""
    laws = set()
    for word in product(to_slots(pattern), repeat=depth):
        labels = []
        for group, slots in enumerate(zip(*word)):
            number = group
            for slot in slots:
                number = 3 * number + slot
            labels.append(number)
        laws.add(tuple(labels))
    return laws


def readings(run):
    """Read the founder and earlier knots by nested block majorities."""
    rows = run.rounds
    record = run.record
    depth = len(rows)
    stage = rows[-1].accepted
    next_var = len(record.groups) + 1
    clauses = []
    children = defaultdict(list)
    for (round_number, owner, _), distinction in record.members.items():
        children[(round_number, owner)].append(distinction)

    def fresh():
        nonlocal next_var
        var = next_var
        next_var += 1
        return var

    @lru_cache(maxsize=None)
    def lift(var, round_number):
        if round_number > depth:
            return var + 1
        inputs = [lift(child, round_number + 1)
                  for child in (var, *children[(round_number, var)])]
        for _ in range(3 - len(inputs)):
            inputs.append(fresh())
        output = fresh()
        for first, second in combinations(inputs, 2):
            clauses.extend(([-first, -second, output], [first, second, -output]))
        return output

    top = [lift(var, 1) for var in FOUNDER]
    crosses = [[tuple(lift(var, depth - layer + 1) for var in law)
                for law in rows[depth - layer - 1].accepted] for layer in range(1, depth)]
    selectors = [fresh() for _ in stage]
    for selector, law in zip(selectors, stage):
        clauses.extend([-selector, *clause] for clause in nae_clauses([law]))

    with Solver(bootstrap_with=clauses) as solver:
        # The formula is invariant under complementing every distinction and reading.
        def bound(values, active):
            return not solver.solve(assumptions=[*active, *(-value for value in values)])

        top_bound = bound(top, selectors)
        needed = None
        if top_bound:
            needed = sum(not bound(top, [*selectors[:i], -leave_out, *selectors[i + 1:]])
                         for i, leave_out in enumerate(selectors))
        by_layer = [{"layer": layer, "crossings": len(crossings),
                     "bound": sum(bound(cross, selectors) for cross in crossings)}
                    for layer, crossings in enumerate(crosses, 1)]
    return {"top bound": top_bound, "laws needed at the top": needed, "crossings": by_layer,
            "strict": top_bound and needed == len(stage)
            and all(row["bound"] == row["crossings"] for row in by_layer)}


def prefix_sets(row):
    accepted = set(row.named_start)
    for attempt in row.attempts:
        yield accepted | {attempt.named_law}
        if attempt.admitted:
            accepted.add(attempt.named_law)


def named_checks(row, pattern):
    target = power(pattern, row.number)
    return {
        "round": row.number,
        "starting laws": len(row.parents),
        "attempted prefixes": len(row.attempts),
        "faithful prefixes": sum(attempt.admitted for attempt in row.attempts),
        "first refusal": row.first_refusal,
        "refused proposed law": row.attempts[row.first_refusal - 1].named_law if row.first_refusal else None,
        "forced absent law": row.attempts[row.first_refusal - 1].obstruction if row.first_refusal else None,
        "births that waited": row.waited,
        "births never legal": len(row.never_legal),
        "accepted laws": len(row.accepted),
        "recorded laws": len(row.recorded),
        "all prefixes in named power": all(prefix <= target for prefix in prefix_sets(row)),
        "equals named power": set(row.named_stage) == target,
        "expected laws": len(target),
        "distinct cover patterns read": len({tuple(sorted(p)) for p in row.read_patterns}),
        "stopped": row.stopped,
    }


def compare_prefixes(copy, written):
    comparisons = []
    for left, right in zip(copy.rounds, written.rounds):
        start1, start2 = set(left.named_start), set(right.named_start)
        differences = 0
        first = None
        for index, (p1, p2) in enumerate(zip(prefix_sets(left), prefix_sets(right)), 1):
            if p1 != p2:
                differences += 1
                if first is None:
                    first = {"attempt": index,
                             "copy proposal": left.attempts[index - 1].named_law,
                             "written proposal": right.attempts[index - 1].named_law,
                             "copy-only sample": sorted(p1 - p2)[:3],
                             "written-only sample": sorted(p2 - p1)[:3]}
        comparisons.append({
            "round": left.number,
            "copy-only starting laws": len(start1 - start2),
            "written-only starting laws": len(start2 - start1),
            "attempted prefix pairs compared": min(len(left.attempts), len(right.attempts)),
            "different attempted prefix pairs": differences,
            "first different attempted prefix": first,
            "same last accepted stage": set(left.named_stage) == set(right.named_stage),
        })
    return comparisons


def matches_raw_copy(name, run, observed_readings):
    with (HERE.parent / "out" / f"copy_{name}_r3.json").open() as file:
        raw = json.load(file)
    fields = {
        "births": lambda row: len(row.attempts),
        "births that waited": lambda row: row.waited,
        "births never legal": lambda row: len(row.never_legal),
        "prefixes read": lambda row: len(row.attempts),
        "prefixes faithful": lambda row: sum(attempt.admitted for attempt in row.attempts),
        "first refusal": lambda row: row.first_refusal,
        "knots": lambda row: len(row.recorded),
    }
    return {
        "rounds": len(run.rounds) == len(raw["rounds"]),
        "round counts": [{name: value(row) == original[name] for name, value in fields.items()}
                         for row, original in zip(run.rounds, raw["rounds"])],
        "ordered final physical laws (including a terminal refusal)":
        [list(law) for law in run.rounds[-1].recorded] == raw["knots"],
        "final readings": observed_readings == raw["readings"],
    }


def matches_raw_self_cover(name, run):
    path = ROOT / "research" / "SELF-COVER-20261202-001" / "out" / f"selfcover_{name}_base_0_r3.json"
    if not path.exists():
        return None
    with path.open() as file:
        raw = json.load(file)
    return {
        "round births and refusals": [(len(row.attempts), row.first_refusal) for row in run.rounds]
        == [(row["births"], row["first refusal"]) for row in raw["rounds"]],
        "ordered final physical laws (including a terminal refusal)":
        [list(law) for law in run.rounds[-1].recorded] == raw["knots"],
    }


def audit_terminal_refusal(run):
    last = run.rounds[-1]
    if last.stopped != "refusal":
        return None
    return {"lawful prefix faithful": registered_verdict(last.accepted),
            "refused prefix faithful": registered_verdict(last.recorded)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", nargs="+", choices=PATTERNS, default=list(PATTERNS))
    parser.add_argument("--gate", choices=("exact", "registered"), default="exact")
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--birth-limit", type=int, help="only time this many attempts in the final round")
    parser.add_argument("--no-controls", action="store_true")
    parser.add_argument("--audit-refusals", action="store_true", help="cross-check terminal refusals with the registered callable")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    results = {"copy gate": args.gate, "rounds requested": args.rounds,
               "birth limit in last round": args.birth_limit, "covers": {}}
    for name in args.only:
        start = monotonic()
        pattern = PATTERNS[name]
        replay = run(pattern, args.rounds, gate=args.gate, birth_limit=args.birth_limit)
        observed_readings = readings(replay) if replay.rounds[-1].stopped is None else None
        row = {"told laws": pattern,
               "rounds": [named_checks(r, pattern) for r in replay.rounds],
               "last readings": observed_readings}
        if args.rounds == 3 and args.birth_limit is None:
            row["matches raw copy output"] = matches_raw_copy(name, replay, observed_readings)
        if args.audit_refusals and replay.rounds[-1].stopped == "refusal":
            row["registered refusal check"] = audit_terminal_refusal(replay)
        if not args.no_controls and args.birth_limit is None:
            old_written = run(pattern, args.rounds, arm="self-cover")
            fixed = run(pattern, args.rounds, arm="fixed")
            row["written slot-0 rule"] = {
                "rounds": [named_checks(r, pattern) for r in old_written.rounds],
                "compared prefix by prefix": compare_prefixes(replay, old_written),
            }
            if args.rounds == 3:
                row["written slot-0 rule"]["matches raw written output"] = matches_raw_self_cover(name, old_written)
            if args.audit_refusals and old_written.rounds[-1].stopped == "refusal":
                row["written slot-0 rule"]["registered refusal check"] = audit_terminal_refusal(old_written)
            row["fixed pattern, slots retained"] = {
                "rounds": [named_checks(r, pattern) for r in fixed.rounds],
                "compared prefix by prefix": compare_prefixes(replay, fixed),
            }
        row["elapsed seconds"] = round(monotonic() - start, 3)
        results["covers"][name] = row
        print(name, [(r["attempted prefixes"], r["first refusal"]) for r in row["rounds"]],
              f"{row['elapsed seconds']:.3f} s", flush=True)
    if not args.no_controls and args.birth_limit is None:
        disconnected = [(0, 3, 6), (1, 4, 7)]
        replay = run(disconnected, args.rounds)
        results["disconnected first cover"] = {
            "told laws": disconnected,
            "rounds": [named_checks(r, disconnected) for r in replay.rounds],
        }
    if args.output:
        args.output.write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
