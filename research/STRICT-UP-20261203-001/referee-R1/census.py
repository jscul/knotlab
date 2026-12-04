"""Recount completions and classes from the saved knot lists."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations, product
import json
from pathlib import Path
from resource import RLIMIT_AS, RUSAGE_SELF, getrlimit, getrusage
from time import perf_counter

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
RESEARCH = STUDY.parent
PAIR_GROW = RESEARCH / "PAIR-GROW-20261203-001" / "out"
SUPPLIED = RESEARCH / "CHECK-ABOVE-20261203-001" / "out" / "k2_supplied.json"


def read_json(path):
    return json.loads(path.read_text())


def triples(raw, height):
    """Preserve the order of the saved list and check each distinction's group."""
    result = tuple(tuple(sorted(knot)) for knot in raw)
    width = 3**height
    assert len(set(result)) == len(result)
    assert all(tuple(x // width for x in knot) == (0, 1, 2) for knot in result)
    return result


def substitute(above, cover):
    return {tuple(3 * parent + child % 3 for parent, child in zip(crossing, knot))
            for crossing, knot in product(above, cover)}


def majority_readings(state):
    while len(state) > 3:
        state = tuple(sum(state[i:i + 3]) >= 2 for i in range(0, len(state), 3))
    return state


def is_equal(state, knot):
    a, b, c = knot
    return state[a] == state[b] == state[c]


def other_pairs(knots):
    result = defaultdict(set)
    for knot in knots:
        for distinction in knot:
            result[distinction].add(tuple(x for x in knot if x != distinction))
    return result


def completion_pairs(knots, target):
    holding = other_pairs(knot for knot in knots if knot != target)
    return set().union(*(holding[x] for x in target))


class StateQueries:
    def __init__(self, knots, height):
        self.knots = knots
        self.size = 3 ** (height + 1)
        self.levels = {height: tuple(range(1, self.size + 1))}
        clauses = []
        next_id = self.size + 1
        for level in range(height - 1, -1, -1):
            children = self.levels[level + 1]
            parents = []
            for start in range(0, len(children), 3):
                block = children[start:start + 3]
                for values in product((0, 1), repeat=3):
                    mismatch = [-x if high else x for x, high in zip(block, values)]
                    clauses.append([*mismatch, next_id if sum(values) >= 2 else -next_id])
                parents.append(next_id)
                next_id += 1
            self.levels[level] = tuple(parents)

        self.active = tuple(-var for var in range(next_id, next_id + len(knots)))
        self.complete = tuple(range(next_id + len(knots), next_id + 2 * len(knots)))
        self.top_zero = tuple(-var for var in self.levels[0])
        self.pairs = [completion_pairs(knots, target) for target in knots]
        for on, complete, knot, pairs in zip(self.active, self.complete, knots, self.pairs):
            a, b, c = (self.levels[height][x] for x in knot)
            clauses.extend(([-on, a, b, c], [-on, -a, -b, -c]))
            for left, right in ((a, b), (a, c)):
                clauses.extend(([-complete, -left, right], [-complete, left, -right]))
            for x, y in sorted(pairs):
                left, right = self.levels[height][x], self.levels[height][y]
                clauses.extend(([-complete, left, right], [-complete, -left, -right]))
        self.solver = Solver(bootstrap_with=clauses)

    def __enter__(self):
        return self

    def __exit__(self, *exception):
        self.solver.delete()

    def omit(self, index):
        return (*self.active[:index], -self.active[index], *self.active[index + 1:])

    def bound(self, level, distinctions=None):
        fixed = self.top_zero if distinctions is None else tuple(-self.levels[level][x] for x in distinctions)
        return not self.solver.solve(assumptions=[*self.active, *fixed])

    def needed_at_top(self, index):
        return self.solver.solve(assumptions=[*self.omit(index), *self.top_zero])

    def completion(self, index):
        if not self.solver.solve(assumptions=[*self.omit(index), *self.top_zero, self.complete[index]]):
            return None
        assignment = {literal for literal in self.solver.get_model() if literal > 0}
        state = tuple(x in assignment for x in range(1, self.size + 1))
        validate_witness(self.knots, self.knots[index], state)
        return "".join("1" if value else "0" for value in state)


def validate_witness(knots, target, state):
    assert not any(majority_readings(state))
    assert is_equal(state, target)
    for knot in knots:
        if knot == target:
            continue
        assert not is_equal(state, knot)
        for shared in set(knot).intersection(target):
            values = {state[x] for x in knot if x != shared}
            assert len(values) == 2


def units_and_privacy(knots):
    by_pair = defaultdict(list)
    for i, knot in enumerate(knots):
        for pair in combinations(knot, 2):
            by_pair[pair].append(i)

    pending = set(range(len(knots)))
    units = []
    while pending:
        first = min(pending)
        pending.remove(first)
        queue = [first]
        for i in queue:
            for pair in combinations(knots[i], 2):
                for other in by_pair[pair]:
                    if other in pending:
                        pending.remove(other)
                        queue.append(other)
        units.append(queue)

    owners = defaultdict(set)
    for unit, members in enumerate(units):
        for i in members:
            for distinction in knots[i][:2]:
                owners[distinction].add(unit)
    private = set(range(len(units)))
    for holds in owners.values():
        if len(holds) > 1:
            private.difference_update(holds)
    return {
        "units": len(units),
        "unit_sizes": sorted(map(len, units)),
        "private_units_groups_0_and_1": len(private),
        "knots_in_private_units_groups_0_and_1": sum(len(units[i]) for i in private),
    }


@dataclass(frozen=True)
class SavedRun:
    source: Path
    above_kind: str
    arm: str
    above: tuple
    row: dict

    @property
    def key(self):
        return f"{self.source.name}#{self.row['run']}"

    @property
    def knots(self):
        return triples(self.row["thinned list"], 3)


def load_cases():
    above = {}
    sources = {}
    finished = []
    unfinished = []
    plain = {}
    supplied = {row["run"]: triples(row["thinned list"], 2) for row in read_json(SUPPLIED)["rows"]}
    for folder in (STUDY / "out", PAIR_GROW):
        for path in sorted(folder.glob("h3_*.json")):
            data = read_json(path)
            upper = tuple(triples(data["layers"][str(height)], height) for height in (1, 2))
            if folder == STUDY / "out":
                kind, arm = data["argv"][:2]
                if kind.startswith("plain:"):
                    assert set(upper[1]) == substitute(upper[0], upper[0])
                    plain[kind.split(":")[1]] = upper
                if kind == "least27":
                    assert set(upper[1]) == set(supplied[2])
            else:
                _, donor, run, _, _, arm, *_ = data["argv"]
                donor = PAIR_GROW / Path(donor).name
                run = int(run)
                kind = f"Grown layer from {donor.name} run {run}"
                parent = read_json(donor)
                row, = (row for row in parent["rows"] if row["run"] == run)
                assert set(upper[1]) == set(triples(row["thinned list"], 2))
                assert set(upper[0]) == set(triples(parent["layers"]["1"], 1))

            canonical = tuple(tuple(sorted(layer)) for layer in upper)
            assert above.setdefault(kind, canonical) == canonical
            sources[path.name] = (kind, upper[1])
            for row in data["rows"]:
                if row["finished"]:
                    finished.append(SavedRun(path, kind, arm, upper, row))
                else:
                    assert "thinned list" not in row
                    unfinished.append(f"{path.name}#{row['run']}")

    first = plain["P6"][0]
    assert set(supplied[0]) == set(plain["P6"][1])
    assert set(above["plainplus:P6"][1]) - set(above["plain:P6"][1]) == {(0, 10, 24)}
    assert set(above["plain:P6"][1]) < set(above["plainplus:P6"][1])
    above["held48"] = (tuple(sorted(first)), tuple(sorted(supplied[1])))
    sources[f"{SUPPLIED.name}#1"] = ("held48", supplied[1])
    return above, sources, finished, unfinished, plain


def replay(run):
    knots = run.knots
    with StateQueries(knots, 3) as reader:
        top_bound = reader.bound(0)
        crossings_bound = {
            str(height): sum(reader.bound(height, crossing) for crossing in crossings)
            for height, crossings in enumerate(run.above, 1)
        }
        needed = sum(reader.needed_at_top(i) for i in range(len(knots))) if top_bound else None
    strict = (needed == len(knots)
              and all(crossings_bound[str(height)] == len(crossings)
                      for height, crossings in enumerate(run.above, 1)))
    return {"knots": len(knots), "strict": strict, "top bound": top_bound,
            "knots needed at the top": needed, "crossings bound": crossings_bound}


def census(knots, height):
    with StateQueries(knots, height) as reader:
        witnesses = [reader.completion(i) for i in range(len(knots))]
        assert reader.bound(0)
        needed = {i for i in range(len(knots)) if reader.needed_at_top(i)}
    completed = [i for i, witness in enumerate(witnesses) if witness is not None]
    assert set(completed) <= set(needed)
    return {"crossings": len(knots), "with_a_completion": len(completed),
            "completed_indices": completed, "completed_triples": [knots[i] for i in completed],
            "witnesses_in_completed_order": [witnesses[i] for i in completed],
            "spare_at_the_top": [knot for i, knot in enumerate(knots) if i not in needed],
            **units_and_privacy(knots)}


def exhaustive_first_layer(knots):
    completed = set()
    for state in product((False, True), repeat=9):
        if any(majority_readings(state)):
            continue
        broken = [knot for knot in knots if is_equal(state, knot)]
        if len(broken) == 1:
            target = broken[0]
            if all(state[x] != state[y] for x, y in completion_pairs(knots, target)):
                completed.add(target)
    return completed


def pilot(above, finished):
    timings = {"height_2_census": [], "height_3_replay_and_census": []}
    cases = [(kind, layers[1], 2, ()) for kind, layers in above.items()]
    cases += [(run.key, run.knots, 3, run.above) for run in finished]
    for key, knots, height, upper in cases:
        started = perf_counter()
        with StateQueries(knots, height) as reader:
            indices = sorted({(len(knots) - 1) * i // 7 for i in range(8)})
            for i in indices:
                reader.completion(i)
                reader.needed_at_top(i)
            reader.bound(0)
            for level, crossing in enumerate(upper, 1):
                for knot in crossing[:3]:
                    reader.bound(level, knot)
        seconds = perf_counter() - started
        proportion = (len(knots) + sum(map(len, upper))) / len(indices)
        section = "height_2_census" if height == 2 else "height_3_replay_and_census"
        timings[section].append({"layer": key, "sampled_crossings": len(indices),
                                 "seconds": round(seconds, 6),
                                 "scaled_seconds": round(seconds * proportion, 6)})
    estimate = sum(row["scaled_seconds"] for rows in timings.values() for row in rows)
    return {"full_scope_estimated_seconds": round(estimate, 3), "slices": timings}


def run_all(above, sources, finished, unfinished, plain, estimates):
    started = perf_counter()
    above_rows = {kind: census(layers[1], 2) for kind, layers in above.items()}
    for kind, row in above_rows.items():
        print(kind, row["with_a_completion"], "/", row["crossings"], flush=True)
    source_indices = {}
    for source, (kind, knots) in sources.items():
        completed = set(above_rows[kind]["completed_triples"])
        source_indices[source] = [i for i, knot in enumerate(knots) if knot in completed]

    replay_rows = {}
    strict_layers = {}
    discrepancies = []
    for run in finished:
        observed = replay(run)
        expected = run.row["thinned"]
        diffs = {k: [expected[k], observed[k]] for k in observed if expected[k] != observed[k]}
        if diffs:
            discrepancies.append({"layer": run.key, "reading": "strict replay", "fields": diffs})
        replay_rows[run.key] = observed
        if observed["strict"]:
            row = census(run.knots, 3)
            strict_layers[run.key] = {"arm": run.arm, "layer_above": run.above_kind, **row}
            print(run.key, row["with_a_completion"], "/", row["crossings"], flush=True)

    classes = defaultdict(list)
    for key, row in strict_layers.items():
        classes[(row["crossings"], row["units"])].append(key)
    assert all(len(members) == 1 for members in classes.values())
    assert all(len(substitute(layers[1], layers[0])) == 216 for name, layers in plain.items()
               if name in {"P6", "S6"})
    assert all(row["crossings"] != 216 for row in strict_layers.values())

    original = STUDY / "out"
    for source, row in read_json(original / "completion.json")["layers above"].items():
        computed = above_rows[sources[source][0]]
        compare(discrepancies, source, "above completion", row,
                {"crossings": computed["crossings"], "with a completion": computed["with_a_completion"]})
    original_h3 = read_json(original / "completion4.json")
    bound_rows = [key for key, row in strict_layers.items() if row["arm"] == "k0"]
    assert set(bound_rows) == {row["layer"] for row in original_h3}
    for row in original_h3:
        key = row["layer"]
        computed = strict_layers[key]
        compare(discrepancies, key, "strict height-3 completion", row,
                {"layer": key, "crossings": computed["crossings"],
                 "with a completion": computed["with_a_completion"]})
    original_classes = read_json(original / "nextup.json")
    compare(discrepancies, "all strict layers", "relabelling classes",
            sorted(original_classes["hash classes"]), sorted(classes.values()))
    assert set(strict_layers) == {row["layer"] for row in original_classes["layers"]}
    for row in original_classes["layers"]:
        key = row["layer"]
        computed = strict_layers[key]
        compare(discrepancies, key, "shared-pair units", row,
                {"layer": key, "knots": computed["crossings"], "units": computed["units"],
                 "unit sizes": computed["unit_sizes"],
                 "private units": computed["private_units_groups_0_and_1"]})

    controls = {}
    for name, layers in plain.items():
        first = exhaustive_first_layer(layers[0])
        assert first == set(census(layers[0], 1)["completed_triples"])
        predicted = substitute(first, first)
        actual = set(above_rows[f"plain:{name}"]["completed_triples"])
        controls[name] = {"first_layer_completions_by_exhaustion": sorted(first),
                          "product_only": sorted(predicted - actual),
                          "second_layer_only": sorted(actual - predicted)}

    def exchange(x):
        return x if x < 9 else x + 9 if x < 18 else x - 9

    p6 = plain["P6"][1]
    exchanged = tuple(tuple(sorted(map(exchange, knot))) for knot in p6)
    renamed = census(exchanged, 2)
    assert set(renamed["completed_triples"]) == {
        tuple(sorted(map(exchange, knot))) for knot in above_rows["plain:P6"]["completed_triples"]
    }

    return {
        "definition": "Keep all other knots, break the chosen crossing, put all three top readings at zero, and require the other two distinctions of each neighbouring knot to differ for each shared distinction.",
        "numbering": "Crossing triples and indices use the saved distinction labels and zero-based list positions. The layers-above census lists sorted triples. Source-specific indices refer to the saved order. Each witness starts with distinction zero.",
        "relabelling": "A bijection preserving the knot lists at each height, the blocks of readings and their parent blocks, with groups allowed to permute. Knot count and shared-pair unit count already distinguish these rows under any bijection of bottom distinctions.",
        "sources": {"study": str(STUDY.relative_to(RESEARCH)),
                    "grown": str(PAIR_GROW.parent.relative_to(RESEARCH)),
                    "supplied": str(SUPPLIED.relative_to(RESEARCH))},
        "layers_above": above_rows,
        "above_by_source_file": {source: kind for source, (kind, _) in sources.items()},
        "completed_indices_by_source_file": source_indices,
        "strict_height_3": strict_layers,
        "height_3_replay": replay_rows,
        "classes": [{"crossings": card, "units": units, "layers": keys}
                    for (card, units), keys in classes.items()],
        "bound_arm_strict_layers": bound_rows,
        "no_check_strict_layers_added_to_completion_census": sorted(set(strict_layers) - set(bound_rows)),
        "exhaustive_first_layer_controls": controls,
        "p6_groups_1_and_2_exchanged": renamed,
        "compared_saved_rows_discrepancies": discrepancies,
        "not_run": {"unfinished_rows_without_a_thinned_list": unfinished,
                    "other_work": ["Fresh growth or thinning", "A fourth-height growth run",
                                   "An unrestricted census of knot patterns"]},
        "pilot": estimates,
        "runtime": {"full_census_seconds": round(perf_counter() - started, 6),
                    "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss,
                    "address_space_limit_bytes": getrlimit(RLIMIT_AS)[0], "processes": 1},
    }


def compare(discrepancies, key, reading, saved, computed):
    if saved != computed:
        discrepancies.append({"layer": key, "reading": reading, "saved": saved, "computed": computed})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    above, sources, finished, unfinished, plain = load_cases()
    estimate = pilot(above, finished)
    print("Pilot estimate in seconds:", estimate["full_scope_estimated_seconds"], flush=True)
    if args.pilot:
        return
    report = run_all(above, sources, finished, unfinished, plain, estimate)
    (HERE / "census.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
