"""Check every logged condition-family core, including competing subset cores.

This encodes the recorded family schema with Boolean holding tags and integer
birth rounds. A dropped family is allowed to fail. These are diagnostic
subsets of the recorded encoding, with no requirement to represent a growth.
"""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
import json
from pathlib import Path
import sys
from time import monotonic
from typing import NamedTuple

import z3

from target_data import target


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
FAMILIES = (
    "BASE", "HOLDERS", "E2E3E4-COUNTS", "E1", "LATER", "E2E3-PARENTS",
    "CENSUS", "E5A", "E5B",
)


class Holding(NamedTuple):
    first: z3.BoolRef
    second: z3.BoolRef
    take: z3.BoolRef


def count(conditions):
    return z3.Sum([z3.If(condition, 1, 0) for condition in conditions])


def exactly_one(conditions):
    return z3.PbEq([(condition, 1) for condition in conditions], 1)


class FamilyModel:
    def __init__(self, laws, mode, floor, census, *, timeout_ms):
        self.laws = [frozenset(law) for law in laws]
        if any(len(law) != 3 for law in self.laws):
            raise ValueError("This core audit expects three-place laws")
        self.knots = range(len(laws))
        self.mode = mode
        self.holders = defaultdict(list)
        for knot, law in enumerate(laws):
            for distinction in sorted(law):
                self.holders[distinction].append(knot)
        self.rounds = [z3.Int(f"birth_{knot}") for knot in self.knots]
        self.end = z3.Int("last_target_birth")
        self.holding = {
            (knot, distinction): Holding(*[
                z3.Bool(f"{tag}_{knot}_{distinction}") for tag in Holding._fields
            ])
            for distinction, knots in self.holders.items() for knot in knots
        }
        self.external = {
            distinction: tuple(z3.Bool(f"external_{role}_{distinction}") for role in (1, 2))
            for distinction in self.holders
        }
        self.loose = {distinction: z3.Bool(f"loose_{distinction}") for distinction in self.holders}
        shared_pairs = any(len(left & right) > 1 for left, right in combinations(self.laws, 2))
        self.enabled = {
            family: z3.Bool(f"include_{family}")
            for family in FAMILIES
            if (family != "CENSUS" or census) and (family not in ("E5A", "E5B") or mode == "whole")
            and (family != "E2E3-PARENTS" or shared_pairs)
        }
        self.solver = z3.Solver()
        self.solver.set(timeout=timeout_ms)
        # Even without BASE an incidence can have at most one of the three tags.
        # Having no tag represents a role outside 1..3. Where CENSUS reads
        # roles <= 2, an out-of-domain role can be taken above 3 because that
        # test only contributes to upper bounds and is the sole use of its value.
        self.solver.add(*(z3.AtMost(*holding, 1) for holding in self.holding.values()))
        self.add_base(mode)
        self.add_holders_and_rounds()
        self.add_counts_and_parents(floor)
        self.add_counting_consequences()
        if census:
            self.add_census(mode)
        if mode == "whole":
            self.add_meeting()

    def add(self, family, *constraints):
        self.solver.add(z3.Implies(self.enabled[family], z3.And(*constraints)))

    def add_base(self, mode):
        self.add("BASE", *(z3.Or(*holding) for holding in self.holding.values()))
        self.add("BASE", z3.Or(*(birth == self.end for birth in self.rounds)))
        self.add("BASE", *(z3.And(0 <= birth, birth <= self.end) for birth in self.rounds))
        if mode == "whole":
            self.add("BASE", *(z3.Not(role) for roles in self.external.values() for role in roles))

    def add_holders_and_rounds(self):
        for distinction, knots in self.holders.items():
            assigned = {knot: self.holding[knot, distinction] for knot in knots}
            outside_first, outside_second = self.external[distinction]
            loose = self.loose[distinction]
            self.add("HOLDERS", exactly_one([outside_first] + [h.first for h in assigned.values()]))
            self.add("HOLDERS", exactly_one([outside_second, loose] + [h.second for h in assigned.values()]))
            if len(knots) == 1:
                knot = knots[0]
                self.add("HOLDERS", z3.Implies(loose, z3.And(assigned[knot].first, self.rounds[knot] == self.end)))
            else:
                self.add("HOLDERS", z3.Not(loose))
            for left, right in combinations(knots, 2):
                for source, receiver in ((left, right), (right, left)):
                    rs, rr = self.rounds[source], self.rounds[receiver]
                    earlier, later = assigned[source], assigned[receiver]
                    self.add("E1", z3.Implies(
                        z3.And(earlier.first, later.second),
                        z3.Or(z3.And(rs == 0, rr == 0), z3.And(rr != 0, rr == rs + 1)),
                    ))
                    self.add("LATER", z3.Implies(z3.And(earlier.second, later.take), rs < rr))
                    self.add("LATER", z3.Implies(
                        z3.And(earlier.first, outside_second, rs != 0, later.take), rs + 1 < rr,
                    ))

    def add_counts_and_parents(self, floor):
        for knot, law in enumerate(self.laws):
            holdings = [self.holding[knot, distinction] for distinction in law]
            takes = [holding.take for holding in holdings]
            # The fresh-count equality fills every remaining place of a born
            # law, even when BASE is off. FLOOR1 requires a fresh place.
            born = [z3.Or(*(holding.second for holding in holdings)), z3.AtMost(*takes, 1)]
            born.extend(z3.Or(*holding) for holding in holdings)
            if floor == "FLOOR1":
                born.append(z3.Or(*(holding.first for holding in holdings)))
            self.add("E2E3E4-COUNTS", z3.If(
                self.rounds[knot] == 0,
                z3.Not(z3.Or(*takes)),
                z3.And(*born),
            ))
        self.parent = {}
        for child, possible_parent in product(self.knots, repeat=2):
            common = self.laws[child] & self.laws[possible_parent]
            if child == possible_parent or not common:
                continue
            receipts = [z3.And(self.holding[child, x].second, self.holding[possible_parent, x].first) for x in common]
            serves = z3.Or(*receipts)
            self.parent[child, possible_parent] = serves
            if len(common) > 1:
                self.add("E2E3-PARENTS", z3.Implies(self.rounds[child] != 0, z3.AtMost(*receipts, 1)))
                self.add("E2E3-PARENTS", z3.Implies(
                    serves, z3.Not(z3.Or(*(self.holding[child, x].take for x in common))),
                ))

    def add_counting_consequences(self):
        if any(len(knots) < 2 for knots in self.holders.values()):
            return
        knots = len(self.laws)
        excess = 3 * knots - 2 * len(self.holders)
        starts = [birth == 0 for birth in self.rounds]
        external = [role for roles in self.external.values() for role in roles]
        holders_and_counts = z3.And(self.enabled["HOLDERS"], self.enabled["E2E3E4-COUNTS"])
        typed = z3.And(holders_and_counts, self.enabled["BASE"])
        # If there are s starts and o outside roles, takes plus untyped
        # holdings total excess + o. Takes are at most knots - s. Only
        # starts can have an untyped holding, with at most 3s of them.
        self.solver.add(z3.Implies(holders_and_counts, z3.PbLe(
            [(z3.Not(start), 2) for start in starts] + [(role, 1) for role in external],
            3 * knots - excess,
        )))
        # With BASE there are no untyped holdings, so s + o <= knots - excess.
        capacity = knots - excess
        bound = z3.PbLe([(var, 1) for var in starts + external], capacity) if capacity >= 0 else z3.BoolVal(False)
        self.solver.add(z3.Implies(typed, bound))
        if excess == knots:
            # At equality every law is born and takes, and both initial roles
            # are internal. The earliest law must receive under E1 and must
            # take under LATER. Either order condition gives an earlier law.
            self.solver.add(z3.Not(z3.And(typed, z3.Or(self.enabled["E1"], self.enabled["LATER"]))))

    def add_census(self, mode):
        self.add("CENSUS", count(birth == 0 for birth in self.rounds) <= 5)
        for knot, law in enumerate(self.laws):
            closed_after_start = [z3.And(
                self.holding[knot, x].first,
                z3.Or(*(z3.And(self.holding[other, x].second, self.rounds[other] != 0)
                        for other in self.holders[x] if knot != other)),
            ) for x in law]
            self.add("CENSUS", z3.Implies(self.rounds[knot] == 0, count(closed_after_start) <= 2))
        for left, right in combinations(self.knots, 2):
            common = self.laws[left] & self.laws[right]
            if len(common) > 2:
                initial_on_both = [z3.And(*(
                    z3.Or(self.holding[knot, x].first, self.holding[knot, x].second)
                    for knot in (left, right)
                )) for x in common]
                self.add("CENSUS", z3.Implies(
                    z3.And(self.rounds[left] == 0, self.rounds[right] == 0), count(initial_on_both) <= 2,
                ))
        if mode == "whole":
            self.add("CENSUS", count(
                z3.Or(*(self.rounds[knot] == 0 for knot in knots)) for knots in self.holders.values()
            ) <= 12)

    def add_meeting(self):
        for child in self.knots:
            parents = {knot: role for (k, knot), role in self.parent.items() if k == child}
            born_without_take = z3.And(self.rounds[child] != 0, z3.Not(z3.Or(*(
                self.holding[child, distinction].take for distinction in self.laws[child]
            ))))
            witnesses = {
                knot: z3.And(
                    self.rounds[knot] < self.rounds[child],
                    *(z3.Not(role) for parent, role in parents.items() if not self.laws[parent] & self.laws[knot]),
                )
                for knot in self.knots if knot != child
            }
            for distinction, knots in self.holders.items():
                eligible_meeting = z3.Or(*(witnesses[knot] for knot in knots if knot in witnesses))
                if child in knots:
                    self.add("E5A", z3.Implies(self.holding[child, distinction].take, eligible_meeting))
                second_present = z3.Or(*(
                    z3.And(self.holding[knot, distinction].second, self.rounds[knot] < self.rounds[child])
                    for knot in knots if knot != child
                ))
                parent_holds = z3.Or(*(parents[knot] for knot in knots if knot in parents))
                self.add("E5B", z3.Implies(
                    born_without_take, z3.Not(z3.And(second_present, z3.Not(parent_holds), eligible_meeting)),
                ))

    def check(self, families):
        # Each family only gates constraints positively. Given a result for an
        # enabled set, all omitted gates can be false in a satisfying model.
        markers = [self.enabled[family] for family in families]
        witness = self.constructive_trial(families)
        if witness and self.solver.check(*markers, *witness) == z3.sat:
            return "sat"
        return str(self.solver.check(*markers))

    def constructive_trial(self, families):
        """Suggest assignments in easy weakened cases; check every suggestion."""
        if "HOLDERS" not in families:
            # All target laws read one distinction from their first group.
            first_group = {min(law) for law in self.laws}
            if all(len(law & first_group) == 1 for law in self.laws):
                return [birth == 1 for birth in self.rounds] + [
                    h.first if distinction in first_group else h.second
                    for (_, distinction), h in self.holding.items()
                ]
        if self.mode == "out" and "E2E3E4-COUNTS" not in families:
            # Both initial roles are outside, and each target holding is a take.
            return [birth == 1 for birth in self.rounds] + [h.take for h in self.holding.values()] + [
                role for roles in self.external.values() for role in roles
            ]
        if "BASE" not in families and "CENSUS" not in families:
            # All knots are starts. Extra holders may remain untyped.
            return [birth == 0 for birth in self.rounds] + [z3.Not(h.take) for h in self.holding.values()]
        return []


def key(mask):
    return len(mask), tuple(sorted(mask))


class CoreSearch:
    def __init__(self, model):
        self.model = model
        self.results = {}
        self.sat = set()
        self.unsat = set()
        self.calls = Counter()

    def check(self, families, *, direct=False):
        families = frozenset(families)
        if families in self.results:
            return self.results[families]
        if not direct:
            if any(families <= prior for prior in self.sat):
                return "sat"
            if any(families >= prior for prior in self.unsat):
                return "unsat"
        status = self.model.check(sorted(families))
        self.results[families] = status
        self.calls[status] += 1
        if status == "sat":
            self.sat = {prior for prior in self.sat if not prior < families}
            self.sat.add(families)
        if status == "unsat":
            self.unsat = {prior for prior in self.unsat if not prior > families}
            self.unsat.add(families)
        return status

    def shrink(self, families):
        for family in sorted(families):
            child = families - {family}
            if self.check(child) == "unsat":
                families = child
        return families

    def enumerate_cores(self):
        ordered = sorted(self.model.enabled)
        for size in range(len(ordered), -1, -1):
            for choice in combinations(ordered, size):
                families = frozenset(choice)
                if self.check(families) == "unsat":
                    self.shrink(families)
        minimal = sorted(self.unsat, key=key)
        unresolved = [families for families, value in self.results.items() if value == "unknown"
                      and not any(families >= prior for prior in self.unsat)
                      and not any(families <= prior for prior in self.sat)]
        return [sorted(families) for families in minimal], [sorted(families) for families in sorted(unresolved, key=key)]


def read_laws(name):
    return target(name[4:] if name.startswith("L16-") else name[1:])


def audit(row, timeout_ms):
    model = FamilyModel(read_laws(row["stage"]), row["mode"], row["floor"], row["census"], timeout_ms=timeout_ms)
    search = CoreSearch(model)
    core = frozenset(row["minimal core"])
    verdict = search.check(core, direct=True)
    deletions = {family: search.check(core - {family}, direct=True) for family in sorted(core)}
    alternatives, unresolved = search.enumerate_cores()
    sizes = [len(candidate) for candidate in alternatives]
    minimum_size = min(sizes, default=None) if not unresolved else None
    return {
        **row,
        "replayed core": verdict,
        "one-family deletions": deletions,
        "logged core is inclusion-minimal": verdict == "unsat" and all(s == "sat" for s in deletions.values()),
        "all inclusion-minimal cores": alternatives if not unresolved else None,
        "unresolved subsets": unresolved,
        "minimum cardinality": minimum_size,
        "logged core is minimum-cardinality": minimum_size == len(core) if minimum_size is not None else None,
        "solver checks": dict(search.calls),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="time representative cases without writing results")
    parser.add_argument("--timeout-ms", type=int, default=15_000, help="time limit per direct solver check")
    args = parser.parse_args()
    raw = json.loads((OUT / "cores.json").read_text())
    rows = raw
    if args.pilot:
        keys = {
            ("C24", "whole", "FLOOR0", False), ("C27", "out", "FLOOR0", False), ("C36", "out", "FLOOR1", True),
        }
        rows = [row for row in raw if tuple(row[field] for field in ("stage", "mode", "floor", "census")) in keys]
    started = monotonic()
    audits = []
    for row in rows:
        start_row = monotonic()
        checked = audit(row, args.timeout_ms)
        audits.append(checked)
        print(
            row["stage"], row["mode"], row["floor"], row["census"],
            checked["solver checks"], len(checked["unresolved subsets"]), f"{monotonic() - start_row:.2f}s",
            file=sys.stderr, flush=True,
        )
        if args.pilot:
            print(json.dumps(checked), file=sys.stderr, flush=True)
    summary = {
        "recorded rows": len(raw),
        "replayed rows": len(audits),
        "logged cores independently unsat": sum(row["replayed core"] == "unsat" for row in audits),
        "one-family deletions checked": sum(len(row["one-family deletions"]) for row in audits),
        "logged cores inclusion-minimal": sum(row["logged core is inclusion-minimal"] for row in audits),
        "logged cores minimum-cardinality": sum(row["logged core is minimum-cardinality"] is True for row in audits),
        "rows with unclassified subsets": sum(bool(row["unresolved subsets"]) for row in audits),
        "rows with multiple inclusion-minimal cores": sum(len(row["all inclusion-minimal cores"] or []) > 1 for row in audits),
    }
    print(json.dumps(summary), f"{monotonic() - started:.2f}s", file=sys.stderr)
    if not args.pilot:
        data = {"timeout_ms": args.timeout_ms, "summary": summary, "cores": audits}
        (HERE / "core_checked.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
