"""Rebuild the archived core readings from the base knots.

The archived choices of pair and bond specify the inputs. Each selected
projection is read afresh. The reverse deletion order and the avoidance
test are additional referee checks on those same bonds.
"""

import argparse
from collections import Counter, defaultdict, deque
from contextlib import ExitStack
import gzip
from itertools import combinations, product
import json
from pathlib import Path
from statistics import median
import sys
from time import perf_counter

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY.parents[1] / "tools"))
from knotlab import Relation, check_knot


PRE_READ_FREE = {(0.6, 2), (0.9, 9)}
WEAVE_NEIGHBOURS = ((1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1))


def adjacency(pairs):
    adjacent = defaultdict(set)
    for x, y in pairs:
        adjacent[x].add(y)
        adjacent[y].add(x)
    return adjacent


def steps_from(adjacent, start):
    steps = {start: 0}
    pending = deque([start])
    while pending:
        x = pending.popleft()
        for y in adjacent.get(x, ()):
            if y not in steps:
                steps[y] = steps[x] + 1
                pending.append(y)
    return steps


class Pattern:
    def __init__(self, knots):
        self.knots = tuple(tuple(sorted(knot)) for knot in knots)
        if len(set(self.knots)) != len(self.knots) or any(len(set(knot)) != 3 for knot in self.knots):
            raise ValueError("each base knot must be distinct and have three places")
        at = defaultdict(list)
        self.on_pair = defaultdict(list)
        for index, knot in enumerate(self.knots):
            for pair in combinations(knot, 2):
                self.on_pair[pair].append(index)
            for distinction in knot:
                at[distinction].append(tuple(x for x in knot if x != distinction))
        self.distinctions = tuple(sorted(at))
        self.adjacent = adjacency(self.on_pair)
        self.closed, self.selvage, self.other = {}, {}, set()
        for distinction, pairs in at.items():
            around = adjacency(pairs)
            degrees = Counter(map(len, around.values()))
            connected = len(steps_from(around, next(iter(around)))) == len(around)
            if connected and degrees[2] == len(around):
                self.closed[distinction] = len(pairs)
            elif connected and degrees[1] == 2 and degrees[1] + degrees[2] == len(around):
                self.selvage[distinction] = len(pairs)
            else:
                self.other.add(distinction)

    def cycle_uses(self, core):
        occurrences = Counter(x for knot in core for x in knot)
        return tuple(sorted((x, count) for x, count in self.closed.items() if occurrences[x] >= 2))

    def uses_long_selvage(self, core):
        occurrences = Counter(x for knot in core for x in knot)
        return any(count >= 6 and occurrences[x] >= 2 for x, count in self.selvage.items())


def weave_patch_status(knots):
    pattern = Pattern(knots)
    if not knots or any(len(indices) > 2 for indices in pattern.on_pair.values()):
        return "empty or more than two knots on a pair"
    if len(pattern.distinctions) - len(pattern.on_pair) + len(knots) != 1:
        return "Euler count other than one"
    if pattern.other:
        return "knots at a distinction are split or branching"
    if any(count != 6 for count in pattern.closed.values()):
        return "closed distinction with a count other than six"
    selvage = adjacency(pair for pair, indices in pattern.on_pair.items() if len(indices) == 1)
    if (not selvage or any(len(neighbours) != 2 for neighbours in selvage.values())
            or len(steps_from(selvage, next(iter(selvage)))) != len(selvage)):
        return "selvage does not form one cycle"

    # Develop in the literature's coordinate presentation of the endless weave.
    positions = dict(zip(pattern.knots[0], ((0, 0), (1, 0), (0, 1))))
    occupants = {position: distinction for distinction, position in positions.items()}
    reached = {0}
    pending = [0]
    while pending:
        index = pending.pop()
        knot = pattern.knots[index]
        for x, y in combinations(knot, 2):
            for next_index in pattern.on_pair[x, y]:
                if next_index == index:
                    continue
                z = next(w for w in knot if w not in (x, y))
                new = next(w for w in pattern.knots[next_index] if w not in (x, y))
                near_x = {(positions[x][0] + dx, positions[x][1] + dy) for dx, dy in WEAVE_NEIGHBOURS}
                near_y = {(positions[y][0] + dx, positions[y][1] + dy) for dx, dy in WEAVE_NEIGHBOURS}
                choices = (near_x & near_y) - {positions[z]}
                if len(choices) != 1:
                    return "inconsistent development"
                position = choices.pop()
                if positions.get(new, position) != position or occupants.get(position, new) != new:
                    return "inconsistent or noninjective development"
                positions[new] = position
                occupants[position] = new
                if next_index not in reached:
                    pending.append(next_index)
                    reached.add(next_index)
    if len(reached) != len(knots):
        return "knots are disconnected through co-knotted pairs"
    return "weave patch"


class ExactReader:
    def __init__(self, pattern, stack):
        self.pattern = pattern
        self.variables = {d: i for i, d in enumerate(pattern.distinctions, 1)}
        self.all_indices = tuple(range(len(pattern.knots)))
        self.guards = tuple(len(self.variables) + 1 + i for i in self.all_indices)
        clauses = []
        guarded = []
        for guard, knot in zip(self.guards, pattern.knots):
            positive = [self.variables[x] for x in knot]
            negative = [-literal for literal in positive]
            clauses.extend((positive, negative))
            guarded.extend(([-guard, *positive], [-guard, *negative]))
        self.base = stack.enter_context(Solver(name="glucose4", bootstrap_with=clauses))
        self.subsets = stack.enter_context(Solver(name="glucose4", bootstrap_with=guarded))

    def pins(self, bond, assignment):
        return tuple(self.variables[x] if value else -self.variables[x] for x, value in zip(bond, assignment))

    def projection(self, bond):
        names = tuple(str(x) for x in bond)
        allowed, excluded = [], []
        for assignment in product((False, True), repeat=len(bond)):
            extends = self.base.solve(assumptions=self.pins(bond, assignment))
            (allowed if extends else excluded).append(assignment)
        relation = Relation(names, frozenset(allowed))
        # The final name is a checker argument. K1–K3 here test the bond relation.
        knot = check_knot(relation, names[:-1], names[-1]).is_knot
        return knot, excluded

    def extends(self, pins, indices):
        # A guard omitted from assumptions is free to be false.
        return self.subsets.solve(assumptions=[*pins, *(self.guards[index] for index in indices)])

    def deletion(self, pins, indices, order):
        kept = list(indices)
        if self.extends(pins, kept):
            raise ValueError("deletion requires an excluded pattern")
        for index in order:
            trial = [other for other in kept if other != index]
            if not self.extends(pins, trial):
                kept = trial
        return tuple(kept)

    def minimal(self, pins, indices):
        return not self.extends(pins, indices) and all(
            self.extends(pins, (index for index in indices if index != omit)) for omit in indices
        )

    def knots(self, indices):
        return tuple(self.pattern.knots[index] for index in indices)


def nonoverlapping_choices(options, chosen=(), occupied=frozenset()):
    """Visit every subset that takes at most one knot at each marked distinction."""
    if not options:
        yield chosen, occupied
        return
    distinction = min(x for marks in options.values() for x in marks)
    at_distinction = {index: marks for index, marks in options.items() if distinction in marks}
    elsewhere = {index: marks for index, marks in options.items() if distinction not in marks}
    yield from nonoverlapping_choices(elsewhere, chosen, occupied)
    for index, marks in at_distinction.items():
        compatible = {other: other_marks for other, other_marks in elsewhere.items() if marks.isdisjoint(other_marks)}
        yield from nonoverlapping_choices(compatible, (*chosen, index), occupied | marks)


def avoidance(reader, bond, marked, pins):
    """Test whether some set excluding the pattern avoids every marked cycle.

    A marked distinction can occur in at most one knot of such a set. For
    a knot containing an unpinned marked distinction, choose its value only
    after satisfying the other knots. Each chosen distinction occurs in just
    that knot, so these postponed choices can all be made independently.
    The knots left are unrestricted or contain only pinned marked distinctions.
    Satisfiability is downward closed, so maximal choices of the latter suffice.
    """
    unrestricted = []
    options = {}
    pinned = set(bond)
    for index, knot in enumerate(reader.pattern.knots):
        marks = marked.intersection(knot)
        if not marks:
            unrestricted.append(index)
        elif marks <= pinned:
            options[index] = marks
    if reader.extends(pins, (*unrestricted, *options)):
        return None, 0
    maximal_tests = 0
    for chosen, occupied in nonoverlapping_choices(options):
        if any(marks.isdisjoint(occupied) for marks in options.values()):
            continue
        maximal_tests += 1
        subset = tuple(sorted((*unrestricted, *chosen)))
        if not reader.extends(pins, subset):
            core = reader.deletion(pins, subset, subset)
            if not reader.minimal(pins, core):
                raise ValueError("avoidance witness is not minimal")
            return reader.knots(core), maximal_tests
    return None, maximal_tests


def cycle_category(uses):
    short = any(count < 6 for _, count in uses)
    odd_above_six = any(count > 6 and count % 2 for _, count in uses)
    if short and odd_above_six:
        return "short and odd above six"
    if short:
        return "short only"
    if odd_above_six:
        return "odd above six only"
    return "neither short nor odd above six"


def check(condition, label, identity):
    if not condition:
        raise ValueError(f"{label} fails at {identity}")


def audit_row(reader, row, identity, tally, examples, expected_steps, proposed=None):
    pattern = reader.pattern
    bond = tuple(row["bond"])
    check(not pattern.other, "disc-rule grouping", identity)
    steps = steps_from(pattern.adjacent, bond[0]).get(bond[1])
    check(steps == expected_steps and len(bond) <= steps + 1, "pair steps and shortcut size", identity)
    is_bond, excluded = reader.projection(bond)
    check(is_bond and row["is a bond (short-cause reader)"], "K1–K3", identity)
    first = excluded[0]
    check(first == tuple(row["excluded"]), "first excluded pattern", identity)
    pins = reader.pins(bond, first)
    forward_indices = reader.deletion(pins, reader.all_indices, reader.all_indices)
    reverse_indices = reader.deletion(pins, reader.all_indices, reversed(reader.all_indices))
    forward, reverse = reader.knots(forward_indices), reader.knots(reverse_indices)
    check(forward == tuple(map(tuple, row["core"])), "archived deletion order", identity)
    check(row["minimal"] and reader.minimal(pins, forward_indices), "forward inclusion-minimality", identity)
    check(reader.minimal(pins, reverse_indices), "reverse inclusion-minimality", identity)
    core_distinctions = {x for knot in forward for x in knot}
    check(set(bond) <= core_distinctions, "every bond distinction occurs in the core", identity)

    forward_uses, reverse_uses = pattern.cycle_uses(forward), pattern.cycle_uses(reverse)
    forward_counts = sorted(count for _, count in forward_uses if count != 6)
    check(forward_counts == row["counts of the cycles other than six it uses"], "closed-cycle counts", identity)
    used = []
    if any(count < 6 for count in forward_counts):
        used.append("uses a cycle under six")
    if any(count > 6 for count in forward_counts):
        used.append("uses a cycle over six")
    if pattern.uses_long_selvage(forward):
        used.append("uses a selvage path of six or more")
    check(set(used) == set(row["used"]), "recorded cycle and selvage uses", identity)
    full = tuple(knot for knot in pattern.knots if set(knot) <= core_distinctions)
    own_patch = weave_patch_status(forward)
    full_patch = weave_patch_status(full)
    check(("weave patch" in (own_patch, full_patch)) == row["core or its full set is a weave patch"],
          "weave-patch gate", identity)

    tally["core occurrences"] += 1
    tally[f"excluded patterns: {len(excluded)}"] += 1
    tally[f"core knots: {len(forward)}"] += 1
    tally[f"core patch check: {own_patch}"] += 1
    tally[f"full set patch check: {full_patch}"] += 1
    tally[f"forward cycle category: {cycle_category(forward_uses)}"] += 1
    tally[f"reverse cycle category: {cycle_category(reverse_uses)}"] += 1
    tally["forward uses even above six"] += any(k > 6 and k % 2 == 0 for _, k in forward_uses)
    tally["forward uses short"] += any(k < 6 for _, k in forward_uses)
    tally["forward uses short or odd"] += cycle_category(forward_uses) != "neither short nor odd above six"
    tally["reverse uses short"] += any(k < 6 for _, k in reverse_uses)
    tally["reverse uses short or odd"] += cycle_category(reverse_uses) != "neither short nor odd above six"
    tally["reverse changes core knots"] += forward != reverse
    tally["reverse changes closed distinctions used"] += forward_uses != reverse_uses
    tally["reverse changes cycle category"] += cycle_category(forward_uses) != cycle_category(reverse_uses)
    for count, n in Counter(k for _, k in forward_uses).items():
        tally[f"forward cycle use occurrences of length {count}"] += n
    if cycle_category(forward_uses) != cycle_category(reverse_uses) and len(examples["order changes category"]) < 3:
        examples["order changes category"].append(dict(identity, bond=bond, excluded=first, forward=forward,
                                                       reverse=reverse, forward_uses=forward_uses,
                                                       reverse_uses=reverse_uses))
    if proposed is not None:
        without_proposal = tuple(i for i in reader.all_indices if pattern.knots[i] != proposed)
        prior_knots = reader.knots(without_proposal)
        prior = Pattern(prior_knots)
        prior_steps = steps_from(prior.adjacent, bond[0]).get(bond[1])
        tally[f"steps before proposal: {prior_steps if prior_steps is not None else 'unconnected'}"] += 1
        tally["ruler refusal core omits proposal"] += proposed not in forward
        tally["chosen pattern already excluded before proposal"] += not reader.extends(pins, without_proposal)
        tally["refusal core uses a preexisting short cycle"] += any(
            k < 6 and prior.closed.get(x) == k for x, k in forward_uses
        )
        tally["refusal core uses a newly closed short cycle"] += any(
            k < 6 and x not in prior.closed for x, k in forward_uses
        )
        if proposed not in forward and not examples["refusal core omits proposal"]:
            examples["refusal core omits proposal"].append(dict(identity, bond=bond, excluded=first,
                                                                 core=forward, cycle_uses=forward_uses,
                                                                 proposal=proposed, prior_steps=prior_steps))

    marked = {x for x, k in pattern.closed.items() if k < 6 or (expected_steps == 4 and k % 2)}
    cycle_knots_in_core = Counter(x for knot in forward for x in knot)
    tally["forward contains a complete qualifying cycle"] += any(
        cycle_knots_in_core[x] == pattern.closed[x] for x in marked
    )
    targets = {"": marked}
    if identity["case"] == "kept ruler":
        odd = {x for x, k in pattern.closed.items() if k > 6 and k % 2}
        targets["odd above six: "] = odd
        tally["forward contains a complete odd cycle above six"] += any(
            cycle_knots_in_core[x] == pattern.closed[x] for x in odd
        )
    avoided = set()
    for assignment in excluded:
        tally["excluded pattern occurrences"] += 1
        # Simultaneous reversal of every value preserves not-all-equal and every subset of knots.
        complement = tuple(not value for value in assignment)
        check(complement in excluded, "flip symmetry", identity)
        if assignment[0]:
            continue
        tally["excluded patterns tested up to simultaneous reversal"] += 1
        for prefix, distinctions in targets.items():
            avoiding_core, maximal_tests = avoidance(reader, bond, distinctions, reader.pins(bond, assignment))
            tally[prefix + "avoidance superset solver calls"] += 1
            tally[prefix + "avoidance maximal-choice solver calls"] += maximal_tests
            tally[prefix + "excluded pattern classes with an avoiding core"] += avoiding_core is not None
            if avoiding_core is not None:
                avoided.add(prefix)
                if len(examples[prefix + "avoiding cores"]) < 3:
                    examples[prefix + "avoiding cores"].append(dict(identity, bond=bond, excluded=assignment,
                                                                     core=avoiding_core, marked=sorted(distinctions),
                                                                     cycle_uses=pattern.cycle_uses(avoiding_core)))
    for prefix in targets:
        tally[prefix + "recorded bonds with an avoiding core"] += prefix in avoided


def controls():
    six = [(0, x, 1 if x == 6 else x + 1) for x in range(1, 7)]
    seven = [(0, x, 1 if x == 7 else x + 1) for x in range(1, 8)]
    checks = {
        "single knot": weave_patch_status([(0, 1, 2)]),
        "six-knot cycle": weave_patch_status(six),
        "seven-knot cycle": weave_patch_status(seven),
        "two knots sharing only a distinction": weave_patch_status([(0, 1, 2), (0, 3, 4)]),
    }
    assert checks == {
        "single knot": "weave patch",
        "six-knot cycle": "weave patch",
        "seven-knot cycle": "closed distinction with a count other than six",
        "two knots sharing only a distinction": "knots at a distinction are split or branching",
    }
    with ExitStack() as stack:
        single = ExactReader(Pattern([(0, 1, 2)]), stack)
        bond, assignment = (0, 1, 2), (False, False, False)
        pins = single.pins(bond, assignment)
        assert avoidance(single, bond, set(), pins)[0] == ((0, 1, 2),)
        assert avoidance(single, bond, {0, 1, 2}, pins)[0] == ((0, 1, 2),)
        assert avoidance(single, (0, 1), {2}, single.pins((0, 1), (False, False)))[0] is None
    return checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, help="check this many growth pairs without writing an output file")
    args = parser.parse_args()
    started = perf_counter()
    with gzip.open(STUDY / "results.json.gz", "rt") as source:
        results = json.load(source)
    tallies = defaultdict(Counter)
    examples = defaultdict(list)
    distinct = defaultdict(set)
    output = {
        "weighting": {
            "refusals": "one core occurrence for the archived witnessing bond on each proposed base",
            "four steps": "one core occurrence per archived unordered pair and base, for the recorded first witnessing bond",
            "avoidance": "all excluded patterns of each recorded bond occurrence, with each complementary pair tested once",
            "cycle uses": "one occurrence per closed distinction used in each core, including a count of six",
        },
        "archived deletion order": "ascending lexicographic order of knots by distinction label",
        "free growths read before the freeze": sorted(PRE_READ_FREE),
        "weave-patch controls": controls(),
        "cases outside this check": ["other short bonds through an archived pair", "pairs absent from the archived shortlist",
                                     "fresh growths", "changes in the rule, knot cap or closing biases"],
    }
    for result in results[:args.limit]:
        bias, seed = result["bias"], result["seed"]
        kept = result["kept ruler"]
        events = kept["ruler refusals"]
        rows = result["refusal cores"]
        check(len(events) == len(rows) == kept["rejected by the ruler"], "refusal roster", (bias, seed))
        for occurrence, (event, row) in enumerate(zip(events, rows), 1):
            identity = {"case": "refusal", "bias": bias, "seed": seed, "occurrence": occurrence}
            proposed = tuple(event["knot"])
            pattern = Pattern(event["candidate"])
            check(event["shortcut"] == row["bond"] and event["knot"] == row["knot"], "stored refusal and bond", identity)
            check(proposed in pattern.knots and len(pattern.knots) == event["knots"] + 1 == row["knots"] + 1,
                  "stored refusal candidate", identity)
            check(pattern.knots == tuple(sorted(pattern.knots)), "archive knot order", identity)
            with ExitStack() as stack:
                reader = ExactReader(pattern, stack)
                audit_row(reader, row, identity, tallies["refusals"], examples, expected_steps=3, proposed=proposed)
            distinct["refusals"].add((pattern.knots, tuple(sorted(row["bond"]))))
        for base_kind in ("kept ruler", "free growth"):
            rows = result[f"{base_kind} four-step cores"]
            read = result[f"{base_kind} read"]
            pairs = read["by steps"]["4"]["shortcuts"] if read else []
            check(len(rows) == len(pairs), "four-step roster", (base_kind, bias, seed))
            group = base_kind
            if base_kind == "free growth":
                group += " pre-read" if (bias, seed) in PRE_READ_FREE else " after exclusion"
            if not rows:
                continue
            pattern = Pattern(result[base_kind]["T"])
            check(pattern.knots == tuple(sorted(pattern.knots)), "archive knot order", (base_kind, bias, seed))
            with ExitStack() as stack:
                reader = ExactReader(pattern, stack)
                for row, pair in zip(rows, pairs):
                    identity = {"case": base_kind, "bias": bias, "seed": seed, "pair": [row["x"], row["y"]]}
                    check(row["bond"] == pair["bond"] and identity["pair"] == row["bond"][:2] == [pair["x"], pair["y"]],
                          "stored four-step pair and bond", identity)
                    audit_row(reader, row, identity, tallies[group], examples, expected_steps=4)
                    distinct[group].add((bias, seed, tuple(sorted(row["bond"]))))

    tallies["four-step all"] = sum((tallies[group] for group in
                                    ("kept ruler", "free growth pre-read", "free growth after exclusion")), Counter())
    tallies["four-step after free pre-read exclusion"] = tallies["kept ruler"] + tallies["free growth after exclusion"]
    for name, tally in tallies.items():
        sizes = sorted((int(key.rsplit(" ", 1)[1]), n) for key, n in tally.items() if key.startswith("core knots: "))
        if sizes:
            tally["median core knots"] = median(size for size, count in sizes for _ in range(count))
        if name in distinct:
            tally["distinct candidate and bond combinations" if name == "refusals" else "distinct bonds within bases"] = len(distinct[name])
        for key in ("recorded bonds with an avoiding core", "excluded pattern classes with an avoiding core"):
            tally.setdefault(key, 0)
    output["counts"] = {name: dict(tally) for name, tally in tallies.items()}
    output["examples"] = dict(examples)
    if args.limit is None:
        (HERE / "core_audit.json").write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(f"Read {len(results[:args.limit])} growth pairs in {perf_counter() - started:.2f} seconds")
    for name, tally in tallies.items():
        print(f"{name}: {tally['core occurrences']} core occurrences, "
              f"{tally['reverse changes core knots']} changed by reverse deletion, "
              f"{tally['recorded bonds with an avoiding core']} with an avoiding core")


if __name__ == "__main__":
    main()
