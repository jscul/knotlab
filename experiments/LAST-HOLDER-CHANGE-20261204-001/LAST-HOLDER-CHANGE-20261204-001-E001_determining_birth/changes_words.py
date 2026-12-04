"""Exact word-pair and minimum-change replay for the sealed determining birth."""

import argparse
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from time import perf_counter

from pysat.card import CardEnc, EncType, ITotalizer
from pysat.solvers import Cadical195, Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / (
    "artifacts/FOUR-FROM-A-GROWN-LAYER-20261204-001/"
    "FOUR-FROM-A-GROWN-LAYER-20261204-001-E001_independent_start/growth/selection.json"
)
SOURCE_SHA = "fcefe92e597029de1f42e53bd889b72b1aeeb1e8b89f36cd59bde084cb1d35a9"
OUTPUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "changes/words.json"
WORDS = tuple("".join(word) for word in product("01", repeat=3))
EQUAL = {"000", "111"}
CONTROLS = {"forbid_000_only": (True, False), "forbid_111_only": (False, True), "full_new_law": (True, True)}
SIGNATURE_LIMIT = 512


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return sha256(raw).hexdigest()


def compact(value):
    return json.dumps(value, separators=(",", ":")).encode("ascii")


@dataclass(frozen=True)
class Case:
    laws: tuple
    originals: int
    holder: int
    joining: tuple

    @property
    def width(self):
        names = {x for law in self.laws for x in law}
        require(names == set(range(len(names))) and self.holder in names
                and set(self.joining) <= names, "The pre-birth names or ports disagree")
        return len(names)


def sealed_case():
    raw = SOURCE.read_bytes()
    require(digest(raw) == SOURCE_SHA, "The selection digest differs from the frozen source")
    selected = json.loads(raw)
    base = tuple(map(tuple, selected["base"]))
    births = tuple(map(tuple, selected["births"]))
    require(selected["case"] == "h0009" and selected["holder"] == 27 and selected["use"] == 379
            and len(base) == 32 and len(births) == 600 and births[363] == (55, 60, 74)
            and digest(compact(base)) == selected["base_sha256"]
            and digest(compact(births)) == selected["births_sha256"],
            "The sealed roster or determining birth differs")
    pre = base + births[:363]
    require(len(set(pre)) == len(pre) and births[363] not in pre
            and {x for law in base for x in law} == set(range(27)), "Unexpected archived laws through birth 363")
    return Case(pre, 27, 27, births[363])


def law_clauses(laws, names):
    for law in laws:
        positive = [names[x] for x in law]
        yield positive
        yield [-x for x in positive]


class Twins:
    def __init__(self, case, *, shared_variables):
        self.case = case
        width = case.width
        self.left = tuple(range(1, width + 1))
        self.right = tuple(self.left[x] if shared_variables and x < case.originals else width + x + 1
                           for x in range(width))
        self.changed = {x: 2 * width + x - case.originals + 1 for x in range(case.originals, width)}
        self.last = max(self.changed.values())
        self.cnf = [*law_clauses(case.laws, self.left), *law_clauses(case.laws, self.right),
                    [-self.left[case.holder]], [self.right[case.holder]]]
        if not shared_variables:
            for x in range(case.originals):
                a, b = self.left[x], self.right[x]
                self.cnf.extend(([-a, b], [a, -b]))
        for x, different in self.changed.items():
            a, b = self.left[x], self.right[x]
            self.cnf.extend(([-a, -b, -different], [a, b, -different], [a, -b, different], [-a, b, different]))

    def pins(self, pair):
        return [names[x] if bit == "1" else -names[x]
                for names, word in zip((self.left, self.right), pair) for x, bit in zip(self.case.joining, word)]

    def join_clauses(self, blocked):
        for names in self.left, self.right:
            if blocked[0]:
                yield [names[x] for x in self.case.joining]
            if blocked[1]:
                yield [-names[x] for x in self.case.joining]

    def mask_pins(self, mask):
        return [lit if mask & (1 << x) else -lit for x, lit in self.changed.items()]

    def witness(self, model, words):
        positive = {lit for lit in model if lit > 0}
        left, right = (sum(1 << x for x, lit in enumerate(names) if lit in positive)
                       for names in (self.left, self.right))
        mask = left ^ right
        require(mask == sum(1 << x for x, lit in self.changed.items() if lit in positive),
                "Mismatch indicators disagree with the two states")
        return check_witness(self.case, words, left, right)


def word_at(state, names):
    return "".join(str((state >> name) & 1) for name in names)


def allowed(state, laws):
    return all(word_at(state, law) not in EQUAL for law in laws)


def check_witness(case, words, left, right):
    same = (1 << case.originals) - 1
    mask = left ^ right
    require(left >= 0 and right >= 0 and max(left, right).bit_length() <= case.width
            and not (mask & same) and word_at(left, [case.holder]) == "0" and word_at(right, [case.holder]) == "1"
            and (word_at(left, case.joining), word_at(right, case.joining)) == tuple(words)
            and allowed(left, case.laws) and allowed(right, case.laws), "Invalid raw word-pair witness")
    return {
        "left_hex": hex(left), "right_hex": hex(right), "common_original_hex": hex(left & same),
        "change_mask_hex": hex(mask), "changed_grown_names": [x for x in range(case.originals, case.width) if mask & (1 << x)],
    }


def minimum_for_pair(twins, solver, totalizer, words):
    assumptions = twins.pins(words)
    if not solver.solve(assumptions=assumptions):
        return None
    witness = twins.witness(solver.get_model(), words)
    low = 1
    high = len(witness["changed_grown_names"])
    while low < high:
        bound = (low + high) // 2
        if solver.solve(assumptions=assumptions + [-totalizer.rhs[bound]]):
            witness = twins.witness(solver.get_model(), words)
            high = len(witness["changed_grown_names"])
        else:
            low = bound + 1
    require(not solver.solve(assumptions=assumptions + [-totalizer.rhs[low - 1]]),
            f"The reported minimum on {words} has a smaller witness")
    return low, witness


def optimal_signatures(twins, solver, totalizer, options, limit):
    optimum = min(row["minimum_changed_grown_names"] for row in options)
    pairs = [(row["left_word"], row["right_word"]) for row in options if row["minimum_changed_grown_names"] == optimum]
    bound = [-totalizer.rhs[optimum]] if optimum < len(twins.changed) else []
    rows = []
    cnf = twins.cnf + totalizer.cnf.clauses
    with Minisat22(bootstrap_with=cnf) as enumerate_solver:
        while enumerate_solver.solve(assumptions=bound):
            if len(rows) == limit:
                return {"minimum": optimum, "exhaustive": False, "distinct_mask_count_lower_bound": limit + 1,
                        "recorded_masks": sorted(rows, key=lambda row: int(row["mask_hex"], 16)),
                        "signature_limit": limit}
            model = {lit for lit in enumerate_solver.get_model() if lit > 0}
            changed_names = [x for x, lit in twins.changed.items() if lit in model]
            require(len(changed_names) == optimum, "An optimal signature has the wrong size")
            mask = sum(1 << x for x in changed_names)
            pins = twins.mask_pins(mask)
            word_pairs = [words for words in pairs if solver.solve(assumptions=twins.pins(words) + pins)]
            require(word_pairs, "An optimal signature has no realizing word pair")
            rows.append({"mask_hex": hex(mask), "changed_grown_names": changed_names, "word_pairs": word_pairs})
            enumerate_solver.add_clause([-twins.changed[x] for x in changed_names])
    return {"minimum": optimum, "exhaustive": True, "distinct_mask_count": len(rows),
            "recorded_masks": sorted(rows, key=lambda row: int(row["mask_hex"], 16)), "signature_limit": limit}


def controls(twins, backend):
    results = {}
    for label, blocked in CONTROLS.items():
        with backend(bootstrap_with=twins.cnf + list(twins.join_clauses(blocked))) as solver:
            results[label] = [list(words) for words in product(WORDS, repeat=2)
                              if solver.solve(assumptions=twins.pins(words))]
    return results


def analyze(case):
    twins = Twins(case, shared_variables=True)
    rows = []
    with ITotalizer(lits=list(twins.changed.values()), ubound=len(twins.changed), top_id=twins.last) as totalizer:
        with Minisat22(bootstrap_with=twins.cnf + totalizer.cnf.clauses) as solver:
            for words in product(WORDS, repeat=2):
                result = minimum_for_pair(twins, solver, totalizer, words)
                row = {"left_word": words[0], "right_word": words[1], "before_satisfiable": result is not None}
                if result is not None:
                    row["minimum_changed_grown_names"], row["witness"] = result
                rows.append(row)
            feasible = [row for row in rows if row["before_satisfiable"]]
            signatures = optimal_signatures(twins, solver, totalizer, feasible, SIGNATURE_LIMIT) if feasible else None
    post = controls(twins, Minisat22)
    categories = Counter(f"{'equal' if row['left_word'] in EQUAL else 'mixed'}_"
                         f"{'equal' if row['right_word'] in EQUAL else 'mixed'}" for row in feasible)
    return {"ordered_word_types": rows, "satisfiable_before": len(feasible), "unsatisfiable_before": len(rows) - len(feasible),
            "feasible_by_equal_status": {f"{a}_{b}": categories[f"{a}_{b}"]
                                        for a, b in product(("equal", "mixed"), repeat=2)},
            "surviving_word_pairs": post,
            "global_minimum_signatures": signatures}


def replay(case, record):
    """Use explicit agreements, a different solver and a different count encoding."""
    twins = Twins(case, shared_variables=False)
    rows = record["ordered_word_types"]
    require([(row["left_word"], row["right_word"]) for row in rows] == list(product(WORDS, repeat=2)),
            "Expected every ordered word pair exactly once")
    lower_checks = {}
    options = []
    with Cadical195(bootstrap_with=twins.cnf) as checker:
        for row in rows:
            words = (row["left_word"], row["right_word"])
            possible = checker.solve(assumptions=twins.pins(words))
            require(possible == row["before_satisfiable"], f"Independent word-pair query differs on {words}")
            if possible:
                witness = row["witness"]
                a, b = (int(witness[name], 16) for name in ("left_hex", "right_hex"))
                require(check_witness(case, words, a, b) == witness, f"Stored witness differs on {words}")
                minimum = row["minimum_changed_grown_names"]
                require(minimum == len(witness["changed_grown_names"]), f"Wrong witness count for {words}")
                lower_checks.setdefault(minimum - 1, []).append(words)
                options.append((words, minimum))
    for bound, word_pairs in lower_checks.items():
        blocking = CardEnc.atmost(list(twins.changed.values()), bound=bound, top_id=twins.last, encoding=EncType.seqcounter)
        with Cadical195(bootstrap_with=twins.cnf + blocking.clauses) as checker:
            for words in word_pairs:
                require(not checker.solve(assumptions=twins.pins(words)), f"Independent minimum proof differs on {words}")
    require(controls(twins, Cadical195) == record["surviving_word_pairs"], "Independent post-birth word controls differ")
    signatures = record["global_minimum_signatures"]
    if signatures is not None:
        minimum = min(value for _, value in options)
        require(signatures["minimum"] == minimum, "Global optimum differs from the checked word minima")
        bound = CardEnc.atmost(list(twins.changed.values()), bound=minimum, top_id=twins.last, encoding=EncType.seqcounter)
        optimum_types = [words for words, value in options if value == minimum]
        masks = set()
        with Cadical195(bootstrap_with=twins.cnf + bound.clauses) as checker:
            for entry in signatures["recorded_masks"]:
                mask = int(entry["mask_hex"], 16)
                names = entry["changed_grown_names"]
                require(mask not in masks and all(x in twins.changed for x in names)
                        and mask == sum(1 << x for x in names) and len(names) == minimum,
                        "Duplicated or invalid optimal difference mask")
                masks.add(mask)
                types = [list(words) for words in optimum_types
                         if checker.solve(assumptions=twins.mask_pins(mask) + twins.pins(words))]
                require(types == list(map(list, entry["word_pairs"])), "Masked word-pair options differ")
                checker.add_clause([-twins.changed[x] for x in names])
            require(checker.solve() != signatures["exhaustive"], "Optimal mask exhaustion status differs")
        if signatures["exhaustive"]:
            require(len(masks) == signatures["distinct_mask_count"], "Wrong count of optimal masks")
        else:
            require(len(masks) + 1 == signatures["distinct_mask_count_lower_bound"], "Wrong lower bound on optimal masks")
    return {"backend": "CaDiCaL 1.9.5", "word_queries": len(rows), "explicit_witnesses": len(options),
            "strictly_smaller_queries": len(options), "post_control_queries": len(CONTROLS) * len(rows),
            "signature_masks_checked": 0 if signatures is None else len(signatures["recorded_masks"])}


def calibrate():
    case = Case(((0, 1, 2), (0, 2, 3), (1, 3, 4)), 1, 1, (2, 3, 4))
    record = analyze(case)
    expected = {}
    for a, b in product(range(1 << case.width), repeat=2):
        if a & 1 != b & 1 or a & 2 or not b & 2 or not allowed(a, case.laws) or not allowed(b, case.laws):
            continue
        words = word_at(a, case.joining), word_at(b, case.joining)
        changes = (a ^ b).bit_count()
        expected[words] = min(expected.get(words, changes), changes)
    actual = {(row["left_word"], row["right_word"]): row["minimum_changed_grown_names"]
              for row in record["ordered_word_types"] if row["before_satisfiable"]}
    require(actual == expected, "Tiny raw enumeration disagrees with the SAT word minimums")
    return replay(case, record)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("run", "replay", "calibrate"), nargs="?", default="run")
    args = parser.parse_args()
    started = perf_counter()
    if args.mode == "calibrate":
        print(json.dumps({**calibrate(), "seconds": round(perf_counter() - started, 6)}, indent=2))
        return
    case = sealed_case()
    if args.mode == "replay":
        record = json.loads(OUTPUT.read_bytes())
        require(record["selection_sha256"] == SOURCE_SHA and record["stage_sha256"] == digest(compact(case.laws)),
                "The output record has different source digests")
        print(json.dumps({**replay(case, record), "seconds": round(perf_counter() - started, 6)}, indent=2))
        return
    record = {
        "selection_path": str(SOURCE.relative_to(ROOT)), "selection_sha256": SOURCE_SHA,
        "producer_sha256": digest(Path(__file__).read_bytes()), "stage_sha256": digest(compact(case.laws)),
        "case": "h0009", "last_birth_in_before_stage": 363, "starting_knots": 32, "stage_knots": len(case.laws),
        "stage_names": case.width, "shared_original_names": list(range(case.originals)),
        "holder": case.holder, "holder_left": 0, "holder_right": 1, "determining_birth": 364,
        "joined_names": case.joining, "backend": "MiniSat 2.2 with an incremental totalizer",
        **analyze(case),
    }
    analysis_seconds = perf_counter() - started
    record["independent_replay"] = replay(case, record)
    record["seconds"] = {"analysis_and_input": round(analysis_seconds, 6),
                         "independent_replay": round(perf_counter() - started - analysis_seconds, 6)}
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("x") as destination:
        json.dump(record, destination, indent=2)
        destination.write("\n")
    print(json.dumps({
        "before_SAT_types": record["satisfiable_before"], "before_UNSAT_types": record["unsatisfiable_before"],
        "counts_by_equal_status": record["feasible_by_equal_status"],
        "after_counts": {label: len(pairs) for label, pairs in record["surviving_word_pairs"].items()},
        "global_minimum_signatures": record["global_minimum_signatures"], "seconds": record["seconds"],
    }, indent=2))


if __name__ == "__main__":
    main()
