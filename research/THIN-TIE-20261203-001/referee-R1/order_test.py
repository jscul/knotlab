"""Can a crossing-preserving subset of rule A's height-three stage be strict?

Let U contain each knot that, when omitted alone from the full stage, frees
the top or any required crossing. Every subset binding those facts contains
U, since removing more constraints preserves the witness that freed the fact.
If U without some k still binds the top, k stays spare in every such subset.
This excludes even simultaneous removals, and hence every legal drop order.
If this first test cannot decide the case, a second SAT problem searches
the subsets containing U. Each added clause has a direct witness or a
top-binding subset, as described in search_subsets().

The left-to-right labels of knots below are the integers in the study.
The majority and not-all-equal laws commute with complementing every bit,
so a triple can be all equal exactly when it can be all zero.
"""

import argparse
import itertools
import json
import resource
import time
from pathlib import Path

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "order_counts.json"
FIRST = [(i, i, (i + d) % 3) for i in range(3) for d in (0, 1)]
SEVEN = [tuple(map(int, word)) for word in "001 012 021 022 110 112 222".split()]


def beneath(parent, slots):
    return tuple(3 * x + s for x, s in zip(parent, slots, strict=True))


def stages():
    first = {beneath((0, 1, 2), word) for word in FIRST}
    tied = set()
    for i in range(3):
        same = (i, i + 3, i + 6)
        shifted = (i, i + 3, (i + 1) % 3 + 6)
        joining = ((i - 1) % 3, i + 3, i + 6)
        tied.update(beneath(same, word) for word in FIRST if word != (0, 0, 0))
        tied.update(beneath(shifted, word) for word in SEVEN)
        tied.update(beneath(joining, (0, j, k)) for j, k in itertools.product((1, 2), repeat=2))
    assert len(first) == 6 and len(tied) == 48
    return sorted(first), sorted(tied)


def orbit(knot):
    return tuple(sorted(
        tuple(x - x % 9 + (x % 9 + 3 * offset) % 9 for x in knot)
        for offset in range(3)
    ))


def bits_of_readings(bottom):
    levels = {3: bottom}
    for layer in (2, 1, 0):
        previous = levels[layer + 1]
        levels[layer] = [sum(previous[i:i + 3]) >= 2 for i in range(0, len(previous), 3)]
    return levels


class StageCheck:
    def __init__(self, first, tied, special):
        self.knots = sorted(beneath(knot, word) for knot in tied
                            for word in (SEVEN if knot in special else FIRST))
        assert len(self.knots) == len(set(self.knots)) == 288 + len(special)
        self.facts = [(level, knot) for level, knots in ((1, first), (2, tied)) for knot in knots]
        self.solver = Solver(name="cd")
        self.nvars = 81
        self.levels = {3: list(range(1, 82))}
        for level in (2, 1, 0):
            below = self.levels[level + 1]
            self.levels[level] = []
            for i in range(0, len(below), 3):
                reading = self.new_variable()
                self.levels[level].append(reading)
                for x, y in itertools.combinations(below[i:i + 3], 2):
                    self.solver.add_clause([-x, -y, reading])
                    self.solver.add_clause([x, y, -reading])

        self.enabled = []
        for knot in self.knots:
            switch = self.new_variable()
            self.enabled.append(switch)
            for sign in (1, -1):
                self.solver.add_clause([-switch] + [sign * (x + 1) for x in knot])
        self.all_ids = tuple(range(len(self.knots)))
        self.top_zero = [-x for x in self.levels[0]]
        self.free_crossing = self.new_variable()
        choices = []
        for level, knot in self.facts:
            choice = self.new_variable()
            choices.append(choice)
            for x in knot:
                self.solver.add_clause([-choice, -self.levels[level][x]])
        self.solver.add_clause([-self.free_crossing] + choices)

    def new_variable(self):
        self.nvars += 1
        return self.nvars

    def witness(self, ids, assumptions):
        """Read back the bottom distinctions and check every enabled knot."""
        if not self.solver.solve(assumptions=[self.enabled[i] for i in ids] + assumptions):
            return None
        bits = [lit > 0 for lit in self.solver.get_model()[:81]]
        assert len(bits) == 81
        assert all(len({bits[x] for x in self.knots[i]}) == 2 for i in ids)
        return bits

    def top_witness(self, ids):
        bits = self.witness(ids, self.top_zero)
        if bits is not None:
            assert not any(bits_of_readings(bits)[0])
        return bits

    def crossing_witness(self, ids):
        bits = self.witness(ids, [self.free_crossing])
        if bits is not None:
            levels = bits_of_readings(bits)
            assert any(not any(levels[j][x] for x in knot) for j, knot in self.facts)
        return bits

    def broken_knot_witness(self, ids, knot):
        bits = self.witness(ids, [-x - 1 for x in knot])
        if bits is not None:
            assert not any(bits[x] for x in knot)
        return bits

    def freed_fact_witness(self, ids):
        bits = self.top_witness(ids)
        return bits if bits is not None else self.crossing_witness(ids)


def search_subsets(stage, required, optional, top_needed):
    """A master variable says whether its optional knot is kept.

    Positive clause: a state freeing a required fact breaks only the listed
    knots in the original stage. Any valid choice has to keep one of them.
    Negative clause: k is present and still spare at the top whenever a
    stated subset is kept. A strict choice must leave out one of its listed
    optional knots. Every new clause excludes the current choice.
    """
    choices = {i: j for j, i in enumerate(optional, start=1)}
    required = set(required)
    top_needed = set(top_needed)
    exclusions = []
    with Solver(name="cd") as master:
        for j in choices.values():
            master.add_clause([j, -j])
        while master.solve():
            proposed = set(master.get_model() or [])
            selected = {i for i, j in choices.items() if j in proposed}
            kept = required | selected
            # If even the top is free, every kept knot has a top-equal
            # witness after its own deletion. Otherwise look for a spare.
            bits = stage.top_witness(sorted(kept))
            spare = None
            if bits is None:
                for i in sorted(kept - top_needed):
                    if stage.top_witness(sorted(kept - {i})) is None:
                        spare = i
                        break
            if spare is not None:
                allowed = required - {spare}
                # Restricting the previous unsatisfiable assumptions to
                # their core reduces the optional knots to minimize.
                core = set(stage.solver.get_core())
                support = {i for i in selected - {spare} if stage.enabled[i] in core}
                for i in sorted(support):
                    if stage.top_witness(sorted(allowed | (support - {i}))) is None:
                        support.remove(i)
                assert stage.top_witness(sorted(allowed | support)) is None
                clause = sorted(-choices[i] for i in support | ({spare} & selected))
                evidence = {"spare_knot": stage.knots[spare]}
            else:
                if bits is None:
                    bits = stage.crossing_witness(sorted(kept))
                if bits is None:
                    dropped = [i for i in optional if i not in selected]
                    left = set(stage.all_ids)
                    order = []
                    while dropped:
                        for i in dropped:
                            if stage.broken_knot_witness(sorted(left - {i}), stage.knots[i]) is not None:
                                break
                        else:
                            raise ValueError("strict subset found but its complement has forced knots")
                        left.remove(i)
                        dropped.remove(i)
                        order.append(stage.knots[i])
                    assert left == kept
                    return {"strict_subset": True, "legal_drop_order": order,
                            "exclusions": exclusions}
                broken = {i for i in optional if len({bits[x] for x in stage.knots[i]}) == 1}
                assert broken and broken.isdisjoint(selected)
                for i in sorted(broken):
                    if i not in broken:
                        continue
                    alternative = stage.freed_fact_witness(sorted(set(stage.all_ids) - (broken - {i})))
                    if alternative is not None:
                        bits = alternative
                        broken = {k for k in broken if len({bits[x] for x in stage.knots[k]}) == 1}
                clause = sorted(choices[i] for i in broken)
                evidence = {"bottom_state": "".join("1" if bit else "0" for bit in bits)}
            assert not any(lit in proposed for lit in clause)
            master.add_clause(clause)
            exclusions.append({"clause": clause, **evidence})
    return {"strict_subset": False, "exclusions": exclusions}


def incompatible_part(solver, tags):
    """An inclusion-minimal set of assumptions inconsistent with the clauses."""
    assert not solver.solve(assumptions=tags)
    needed = set(solver.get_core())
    for tag in sorted(needed):
        if tag in needed and not solver.solve(assumptions=sorted(needed - {tag})):
            needed = set(solver.get_core())
    assert needed and not solver.solve(assumptions=sorted(needed))
    return needed


def add_top_witness(solver, base, tag, missing, knots, choices):
    """When the missing knot is retained, require a top-equal deletion witness.

    Each witness gets its own 81 bottom distinctions and reading variables.
    When this requirement is off, constant, unequal group readings extend
    any choice of retained knots. Only the choices are shared across copies.
    """
    layer = list(range(base + 1, base + 82))
    for k, knot in enumerate(knots):
        if k == missing:
            continue
        guard = [-choices[k]] if k in choices else []
        for sign in (1, -1):
            solver.add_clause(guard + [sign * layer[x] for x in knot])
    last = layer[-1]
    # Read majorities independently by their complete eight-row truth table.
    while len(layer) > 3:
        higher = []
        for offset in range(0, len(layer), 3):
            inputs = layer[offset:offset + 3]
            last += 1
            for word in itertools.product((0, 1), repeat=3):
                forbids = [-x if bit else x for x, bit in zip(inputs, word)]
                solver.add_clause(forbids + [last if sum(word) >= 2 else -last])
            higher.append(last)
        layer = higher
    guard = [-tag] + ([-choices[missing]] if missing in choices else [])
    for x in layer:
        solver.add_clause(guard + [-x])
    return last


def certificate(stage, required, optional, exclusions):
    """Keep small explicit signed proofs. Compress repeated negative clauses
    in large proofs by directly requiring top-deletion witnesses.
    """
    choices = {i: j for j, i in enumerate(optional, start=1)}
    positives = [r for r in exclusions if r["clause"][0] > 0]
    for item in positives:
        bits = [c == "1" for c in item["bottom_state"]]
        levels = bits_of_readings(bits)
        assert any(len({levels[j][x] for x in knot}) == 1
                   for j, knot in [(0, (0, 1, 2)), *stage.facts])
        broken = {i for i, knot in enumerate(stage.knots) if len({bits[x] for x in knot}) == 1}
        assert broken == {optional[j - 1] for j in item["clause"]}
    total = len(exclusions)
    if total <= 100:
        tags = list(range(len(optional) + 1, len(optional) + total + 1))
        with Solver(name="maplesat") as solver:
            for tag, item in zip(tags, exclusions):
                solver.add_clause([-tag] + item["clause"])
            keep = incompatible_part(solver, tags)
        short = [item for tag, item in zip(tags, exclusions) if tag in keep]
        for item in short:
            if item["clause"][0] < 0:
                k = stage.knots.index(item["spare_knot"])
                selected = set(required) | {optional[-j - 1] for j in item["clause"]}
                assert k in selected and stage.top_witness(sorted(selected - {k})) is None
        return {"strict_subset": False, "choices_tested": total,
                "certificate_kind": "signed clauses", "exclusions": short}

    missing = sorted({stage.knots.index(r["spare_knot"]) for r in exclusions if "spare_knot" in r})
    tags = list(range(len(optional) + 1, len(optional) + len(positives) + len(missing) + 1))
    pos_tags, need_tags = tags[:len(positives)], tags[len(positives):]
    with Solver(name="maplesat") as solver:
        for tag, item in zip(pos_tags, positives):
            solver.add_clause([-tag] + item["clause"])
        last = tags[-1]
        for tag, k in zip(need_tags, missing):
            last = add_top_witness(solver, last, tag, k, stage.knots, choices)
        keep = incompatible_part(solver, tags)
    return {"strict_subset": False, "choices_tested": total,
            "certificate_kind": "positive clauses and top witnesses",
            "exclusions": [item for tag, item in zip(pos_tags, positives) if tag in keep],
            "witness_requirements": [stage.knots[k] for tag, k in zip(need_tags, missing)
                                     if tag in keep]}


def examine(first, tied, special):
    start = time.monotonic()
    stage = StageCheck(first, tied, special)
    try:
        all_ids = stage.all_ids
        assert stage.top_witness(all_ids) is None and stage.crossing_witness(all_ids) is None
        top_needed, crossing_only, removable, forced = [], [], [], []
        for i, knot in enumerate(stage.knots):
            rest = all_ids[:i] + all_ids[i + 1:]
            if stage.top_witness(rest) is not None:
                top_needed.append(i)
            elif stage.crossing_witness(rest) is not None:
                crossing_only.append(i)
            elif stage.broken_knot_witness(rest, knot) is not None:
                removable.append(i)
            else:
                forced.append(i)
        classified_seconds = time.monotonic() - start
        required = sorted(top_needed + crossing_only)
        obstructions = [i for i in crossing_only
                        if stage.top_witness([k for k in required if k != i]) is None]
        predicate_seconds = time.monotonic() - start - classified_seconds
        assert len(top_needed) + len(crossing_only) + len(removable) + len(forced) == len(all_ids)
        subset_search = None
        if obstructions:
            verdict = "no strict subset"
        elif len(top_needed) == len(all_ids):
            verdict = "strict at the start"
        else:
            assert not forced
            optional = sorted(removable + forced)
            subset_search = search_subsets(stage, required, optional, top_needed)
            verdict = "strict subset reached" if subset_search["strict_subset"] else "no strict subset"
            if not subset_search["strict_subset"]:
                subset_search = certificate(stage, required, optional, subset_search["exclusions"])
        return {
            "special": special,
            "knots": len(all_ids),
            "needed_at_top": len(top_needed),
            "needed_for_crossing_only": len(crossing_only),
            "mandatory": len(required),
            "legal_first_drops": len(removable),
            "legal_first_drop_knots": [stage.knots[i] for i in removable],
            "forced_otherwise_removable": [stage.knots[i] for i in forced],
            "spares_certified_by_mandatory_set": len(obstructions),
            "spare_knots_certified_by_mandatory_set": [stage.knots[i] for i in obstructions],
            "subset_search": subset_search,
            "verdict": verdict,
            "classify_seconds": round(classified_seconds, 3),
            "mandatory_test_seconds": round(predicate_seconds, 3),
            "subset_search_seconds": round(time.monotonic() - start - classified_seconds - predicate_seconds, 3),
        }
    finally:
        stage.solver.delete()


def run(pilot):
    first, tied = stages()
    classes = sorted({orbit(k) for k in tied})
    assert len(classes) == 16 and {k for group in classes for k in group} == set(tied)
    chosen = [classes[0], classes[3]] if pilot else classes
    res = {}
    for label, cases in (
        ("plain_control", [()]),
        ("one_special", [group[:1] for group in chosen]),
        ("three_special", chosen),
    ):
        res[label] = []
        for special in cases:
            row = examine(first, tied, special)
            res[label].append(row)
            print(label, special[:1], {k: row[k] for k in ("legal_first_drops",
                  "spares_certified_by_mandatory_set", "verdict", "classify_seconds",
                  "mandatory_test_seconds", "subset_search_seconds")}, flush=True)
    return res


if __name__ == "__main__":
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument("--pilot", action="store_true", help="time the control and two rows of each mode")
    args = options.parse_args()
    resource.setrlimit(resource.RLIMIT_AS, (2_500_000_000, 2_500_000_000))
    start = time.monotonic()
    results = run(args.pilot)
    assert results["plain_control"][0]["verdict"] == "strict at the start"
    if not args.pilot:
        record = {
            "method": __doc__.strip(),
            "certificate_reading": [
                "U is all knots except the legal first drops. The initially forced list is empty in all rows.",
                "A positive clause lists, by 1-based index into legal_first_drop_knots, the knots its bottom_state breaks while freeing a required fact.",
                "A negative clause says its indexed knots cannot all be kept in a strict subset. U together with those knots, less the named spare knot, still binds the top.",
                "For certificates with witness_requirements, give each named retained knot its own top-equal state after deletion. In each state keep all other mandatory knots and the same chosen optional knots. No choice can meet all these requirements and positive clauses together.",
                "The signed clause collections and the collections with top witnesses are inclusion-minimal incompatible sets of requirements.",
            ],
            "rows": results,
            "elapsed_seconds": round(time.monotonic() - start, 3),
            "peak_resident_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        }
        OUTPUT.write_text(json.dumps(record, indent=1) + "\n")
