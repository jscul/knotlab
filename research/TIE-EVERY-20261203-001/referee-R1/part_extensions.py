"""Check whether each named part permits a state which the whole stage refuses.

Run the workspace interpreter with -B, OMP_NUM_THREADS=1, OPENBLAS_NUM_THREADS=1
and ulimit -v 2097152. --pilot measures representative rows. --run repeats the
pilot before counting, checks the old record afterwards and writes part_counts.json.
"""

import argparse
import json
import os
import resource
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver

from construction import build, named_parts, s2


HERE = Path(__file__).resolve().parent
SPECIAL = [(0, 9, 19), (0, 13, 22), (8, 17, 26)]
CASES = [(name, None) for name in ("sub3", "paper3", "B4", "B4alt")] + [
    ("A", s2().index(t)) for t in SPECIAL
]


def distinctions(knots):
    return {x for t in knots for x in t}


def clauses(knots):
    return [tuple(sign * (x + 1) for x in t) for t in knots for sign in (1, -1)]


def accepts(knots, ones):
    return all(0 < sum(x in ones for x in t) < len(t) for t in knots)


def witness(part, rest, model):
    """Check the complete part state directly and forbid its extension afresh."""
    held = sorted(distinctions(part))
    ones = {x for x in held if model[x] > 0}
    assert accepts(part, ones)
    word = [x + 1 if x in ones else -(x + 1) for x in held]
    with Solver(bootstrap_with=clauses(part) + clauses(rest)) as full:
        assert not full.solve(assumptions=word)
    return sorted(ones)


def extensions(part, rest, word_limit=9):
    """An exact one-way test with two ways to cover the permitted shared states.

    With few shared distinctions enumerate their words. Otherwise, fix the
    private values of a successful outside state and substitute into every
    outside clause. The residual clauses give ALL shared words this private
    state extends. A challenger must falsify at least one residual clause
    for each private state tested before. UNSAT then certifies coverage.
    A not-all-equal state and its complement have identical extension status.
    """
    source = distinctions(part)
    outside = distinctions(rest)
    shared = sorted(source & outside)
    right = clauses(rest)
    trials = 0
    with Solver(bootstrap_with=clauses(part)) as inside_solver, Solver(bootstrap_with=right) as rest_solver:
        if len(shared) <= word_limit:
            for bits in product((0, 1), repeat=max(0, len(shared) - 1)):
                word = [x + 1 if bit else -(x + 1) for x, bit in zip(shared, (0,) + bits)]
                if inside_solver.solve(assumptions=word):
                    trials += 1
                    if not rest_solver.solve(assumptions=word):
                        return True, trials, witness(part, rest, inside_solver.get_model())
            return False, trials, None

        # Complement symmetry permits fixing one shared value to zero.
        if shared:
            inside_solver.add_clause([-(shared[0] + 1)])
        private_names = {x + 1 for x in outside - source}
        initial = []
        for clause in right:
            private = tuple(lit for lit in clause if abs(lit) in private_names)
            remaining = tuple(lit for lit in clause if abs(lit) not in private_names)
            initial.append((private, remaining))

        last_name = max(source | outside, default=-1) + 1
        false_clause = {}
        while inside_solver.solve():
            model = inside_solver.get_model()
            word = [model[x] for x in shared]
            trials += 1
            if not rest_solver.solve(assumptions=word):
                return True, trials, witness(part, rest, model)
            satisfied = set(rest_solver.get_model())
            assert all(lit in satisfied for lit in word)
            residual = {shared_clause for private, shared_clause in initial if satisfied.isdisjoint(private)}
            assert () not in residual
            # A clause subsumed by another need not be tested as a separate choice.
            minimal = sorted(c for c in residual if not any(
                sub in residual for length in range(1, len(c)) for sub in combinations(c, length)
            ))
            choices = []
            for c in minimal:
                if len(c) == 1:
                    choices.append(-c[0])
                else:
                    if c not in false_clause:
                        last_name += 1
                        false_clause[c] = last_name
                        for lit in c:
                            inside_solver.add_clause([-last_name, -lit])
                    choices.append(false_clause[c])
            inside_solver.add_clause(choices)
        return False, trials, None


def group(name):
    if " of the copy " in name:
        return "Q within one laid copy"
    if "Q_" in name:
        return "beneath an upper Q"
    if "knot " in name or name.startswith("copy of S2 under "):
        return "complete laid copy"
    return "beneath a first-level copy"


class Stage:
    def __init__(self, name, special):
        self.name = name
        self.special = special
        knots, height, _ = build(name, special)
        self.knots = set(knots)
        self.group_size = 3**height
        assert len(knots) == len(self.knots)
        assert all(tuple(x // self.group_size for x in t) == (0, 1, 2) for t in knots)
        self.parts = {key: set(v) for key, v in named_parts(name, special).items()}
        self.label = name if special is None else f"A at {list(s2()[special])}"
        self.width = 3 if name in ("A", "sub3") else 9
        self.copies = defaultdict(set)
        for t in self.knots:
            self.copies[self.parent(t)].add(t)
        self.cache = {}

    def parent(self, t):
        return tuple(x // self.width for x in t)

    def read(self, key):
        part = self.parts[key]
        assert part and part < self.knots
        # The three group check above provides an allowed state for every part.
        rest = self.knots - part
        shared_count = len(distinctions(part) & distinctions(rest))
        restricted, trials, ones = extensions(sorted(part), sorted(rest))
        row = {"kind": group(key), "knots": len(part), "restricted": restricted,
               "method": "shared words" if shared_count <= 9 else "outside private states",
               "trials": trials, "shared": shared_count}
        if ones is not None:
            row["part distinctions at one"] = ones
        parent_ids = {self.parent(t) for t in part}
        if len(parent_ids) == 1:
            parent = next(iter(parent_ids))
            target = self.copies[parent]
            # Copy the selected group's lower-digit values to every other
            # block of that group. Check the map on the actual knot set.
            def image(t):
                return tuple(p * self.width + x % self.width for p, x in zip(parent, t))

            if all(image(t) in target for t in self.knots) and all(image(t) == t for t in target):
                if part == target:
                    assert not restricted
                    return row | {"second check": "same-slot copying"}
                # Any state extending to target extends to the whole by the
                # map above. Conversely every whole stage state restricts to target.
                def local(t):
                    return tuple(g * self.width + x % self.width for g, x in enumerate(t))

                small = frozenset(map(local, part))
                remainder = frozenset(map(local, target)) - small
                pair = (small, remainder)
                if pair not in self.cache:
                    self.cache[pair] = extensions(sorted(small), sorted(remainder))
                local_restricted, local_trials, _ = self.cache[pair]
                assert local_restricted == restricted
                row.update({"second check": "extension in the copy, then same-slot copying",
                            "trials within the copy": local_trials})
        return row


def multiplicities(rows):
    counts = {}
    for kind in sorted({row["kind"] for row in rows.values()}):
        flags = [r["restricted"] for r in rows.values() if r["kind"] == kind]
        counts[kind] = {"restricted": sum(flags), "unrestricted": len(flags) - sum(flags)}
    return counts


def small_controls():
    """Compare with a literal truth table for every part of a six-knot stage."""
    full = [(0, 2, 4), (0, 2, 5), (0, 3, 5), (1, 2, 5), (1, 3, 4), (1, 3, 5)]
    full_states = [set(x for x, bit in enumerate(bits) if bit) for bits in product((0, 1), repeat=6)]
    counts = Counter()
    for mask in range(1 << len(full)):
        part = [k for j, k in enumerate(full) if mask >> j & 1]
        rest = [k for k in full if k not in part]
        shared = distinctions(part) & distinctions(rest)
        left = {frozenset(s & shared) for s in full_states if accepts(part, s)}
        right = {frozenset(s & shared) for s in full_states if accepts(rest, s)}
        restricted, _, _ = extensions(part, rest)
        via_private_states, _, _ = extensions(part, rest, word_limit=-1)
        assert restricted == via_private_states == bool(left - right)
        counts["restricted" if restricted else "unrestricted"] += 1
    return dict(counts)


def greedy_state(part, rest, ones):
    """Replay only the written choice of shared values, then test all choices."""
    shared = distinctions(part) & distinctions(rest)
    assert accepts(part, ones) and accepts(rest, ones)
    need = set()
    for knot in rest:
        values = {x in ones for x in knot if x not in shared}
        for x in knot:
            if len(values) < 2 and x in shared and (x in ones) not in values:
                need.add(x)
                values.add(x in ones)
    fixed = []
    private = distinctions(rest) - shared
    for size in range(len(shared) + 1):
        for keep in combinations(sorted(shared), size):
            fixed_names = private | set(keep)
            if all(len({x in ones for x in knot if x in fixed_names}) == 2 for knot in rest):
                fixed.append(keep)
        if fixed:
            break
    return {"whole state, distinctions at one": sorted(ones), "shared values selected by study rule": sorted(need),
            "smallest sufficient shared sets": [list(c) for c in fixed]}


def greedy_examples():
    """The per-knot choice is sufficient. Two explicit states show it can keep an extra value."""
    part = [(0, 2, 5)]
    rest = [(0, 2, 4), (1, 2, 6)]
    small = greedy_state(part, rest, {0, 2})
    assert small["shared values selected by study rule"] == [0, 2]
    assert small["smallest sufficient shared sets"] == [[2]]

    stage = Stage("sub3", None)
    key = "beneath knot [0, 9, 22]"
    part = stage.parts[key]
    example = greedy_state(sorted(part), sorted(stage.knots - part), set(range(1, 28)) | {30, 33, 39, 42})
    assert example["shared values selected by study rule"] == [0, 1, 2, 27, 66, 67]
    assert example["smallest sufficient shared sets"] == [[1, 2, 27, 66, 67]]
    return {"small example": small | {"part": [(0, 2, 5)], "rest": rest},
            "substitution": example | {"part name": key}}


def check_old(stages, rows_by_stage):
    """Read the original outputs only after the independent readings."""
    records = HERE.parent / "out"
    placements = json.loads((records / "ruleA_parts.json").read_text())
    compared = 0
    mismatches = []
    early = {}
    for s in stages:
        rows = rows_by_stage[s.label]
        if s.name == "A":
            record = next(r for r in placements if r["special"] == list(s2()[s.special]))
            expected = {k: value for label, value in (("restricted", True), ("never restricted", False), ("undecided", None))
                        for k in record[label]}
            lengths = None
        else:
            record = json.loads((records / f"run_{s.name}.json").read_text())["parts"]
            expected = {k: r["rest restricts it"] for k, r in record.items()}
            lengths = {k: r["knots"] for k, r in record.items()}
        for key in sorted(set(rows) | set(expected)):
            compared += 1
            if key not in rows or key not in expected or rows[key]["restricted"] != expected[key]:
                mismatches.append([s.label, key, "extension"])
            if lengths is not None and key in rows and lengths.get(key) != rows[key]["knots"]:
                mismatches.append([s.label, key, "size"])
        if s.name == "sub3":
            first = json.loads((records / "height3.json").read_text())["rows"][0]
            assert first["special"] is None
            un = first["parts the rest never restricts"]
            undecided = first["parts undecided"]
            early = {"unrestricted": len(un), "undecided": undecided,
                     "unrestricted in recount": sum(not rows["beneath " + k]["restricted"] for k in un),
                     "originally undecided that now extend": [k for k in undecided if not rows["beneath " + k]["restricted"]]}
    return {"named part rows compared": compared, "disagreements": mismatches, "earlier substitution pass": early}


def pilot(stages):
    result = {}
    for stage in stages:
        samples = {}
        buckets = defaultdict(list)
        for key in stage.parts:
            buckets[group(key)].append(key)
        for kind, keys in buckets.items():
            start = perf_counter()
            row = stage.read(keys[0])
            elapsed = perf_counter() - start
            samples[kind] = {"key": keys[0], "seconds": round(elapsed, 6), "rows": len(keys),
                             "restricted": row["restricted"]}
        result[stage.label] = {"classes": samples, "estimated seconds": round(sum(
            v["seconds"] * v["rows"] for v in samples.values()), 3)}
        print("pilot", stage.label, result[stage.label]["estimated seconds"], flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--pilot", action="store_true")
    mode.add_argument("--run", action="store_true")
    args = parser.parse_args()
    assert os.environ["OMP_NUM_THREADS"] == os.environ["OPENBLAS_NUM_THREADS"] == "1"
    assert 0 < resource.getrlimit(resource.RLIMIT_AS)[0] <= 2 * 1024**3
    stages = [Stage(*params) for params in CASES]
    measures = pilot(stages)
    if args.pilot:
        print(json.dumps(measures, indent=1))
        return
    counts = {"resource limits": {"processes": 1, "address space bytes": resource.getrlimit(resource.RLIMIT_AS)[0],
                                  "threads": 1}, "pilot": measures,
              "small controls, every part of six knots": small_controls(),
              "greedy generalisation examples": greedy_examples(), "stages": {}}
    rows_by_stage = {}
    for stage in stages:
        start = perf_counter()
        stage.cache.clear()
        rows = {key: stage.read(key) for key in stage.parts}
        rows_by_stage[stage.label] = rows
        counts["stages"][stage.label] = {"knots": len(stage.knots), "parts": len(rows),
                                         "counts": multiplicities(rows), "rows": rows,
                                         "seconds": round(perf_counter() - start, 4)}
        print(stage.label, multiplicities(rows), flush=True)
    counts["comparison"] = check_old(stages, rows_by_stage)
    counts["peak resident KiB"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    (HERE / "part_counts.json").write_text(json.dumps(counts, indent=1) + "\n")


if __name__ == "__main__":
    main()
