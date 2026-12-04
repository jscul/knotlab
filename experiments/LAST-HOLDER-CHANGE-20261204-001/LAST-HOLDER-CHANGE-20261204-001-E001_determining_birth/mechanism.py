"""Explain the determining birth by a local elimination and exact old-stage implications."""

from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
from time import perf_counter

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLDER = "FOUR-FROM-A-GROWN-LAYER-20261204-001"
SOURCE = ROOT / "artifacts" / OLDER / (OLDER + "-E001_independent_start") / "growth/selection.json"
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "mechanism"
EXPECTED_SOURCE = "fcefe92e597029de1f42e53bd889b72b1aeeb1e8b89f36cd59bde084cb1d35a9"
ORIGINALS = tuple(range(27))
HOLDER, SIGN = 27, 1
PORTS = (55, 60, 74)
SPONSORS = ((87, 8, 29, 55), (161, 15, 56, 60), (170, 40, 54, 74))


def row_names(ids):
    return {"starting_indices_zero_based": [i for i in sorted(ids) if i < 32],
            "accepted_births_one_based": [i - 31 for i in sorted(ids) if i >= 32]}


def valid(mask, t):
    return len({(mask >> v) & 1 for v in t}) == 2


def word(mask, t):
    return "".join(str((mask >> v) & 1) for v in t)


class Pair:
    def __init__(self, knots):
        self.knots = knots
        n = max(map(max, knots)) + 1
        self.left = tuple(range(1, n + 1))
        self.right = tuple(i if v in ORIGINALS else n + i for v, i in enumerate(self.left))
        self.guards = tuple(2 * n + 1 + i for i in range(len(knots)))
        self.guarded_row = {g: i for i, g in enumerate(self.guards)}
        self.next = self.guards[-1] + 1
        clauses = [[-g, *(sign * side[v] for v in t)] for side in (self.left, self.right)
                   for g, t in zip(self.guards, knots) for sign in (1, -1)]
        self.s = Solver(name="g4", bootstrap_with=clauses)

    def group(self, clauses):
        switch = self.next
        self.next += 1
        for clause in clauses:
            self.s.add_clause([-switch, *clause])
        return switch

    def solve(self, ids, pins):
        return self.s.solve(assumptions=[*(self.guards[j] for j in sorted(ids)), *pins])

    def witness(self, ids):
        high = {lit for lit in self.s.get_model() if lit > 0}
        states = [sum(1 << i for i, lit in enumerate(copy) if lit in high) for copy in (self.left, self.right)]
        assert all(valid(s, self.knots[i]) for s in states for i in ids)
        assert states[0] & ((1 << 27) - 1) == states[1] & ((1 << 27) - 1)
        return {"full_states_hex": list(map(hex, states)), "starting_word_hex": hex(states[0] & ((1 << 27) - 1)),
                "holder_values": [(v >> HOLDER) & 1 for v in states], "triple_words": [word(v, PORTS) for v in states]}

    def irredundant(self, ids, pins):
        assert not self.solve(ids, pins)
        initial = {self.guarded_row[g] for g in self.s.get_core() if g in self.guarded_row}
        best = None
        alternatives = []
        for seed in (None, -1, 42, 171):
            current = set(initial)
            order = sorted(current, reverse=seed == -1)
            if seed is not None and seed >= 0:
                Random(seed).shuffle(order)
            for i in order:
                without = current - {i}
                if not self.solve(without, pins):
                    current = without
            alternatives.append(len(current))
            if best is None or (len(current), sorted(current)) < (len(best), sorted(best)):
                best = current
        assert best is not None and not self.solve(best, pins)
        drops = []
        for i in sorted(best):
            assert self.solve(best - {i}, pins)
            drops.append({"omitted_global_index": i, **self.witness(best - {i})})
        return {"size": len(best), "laws": row_names(best), "global_indices": sorted(best),
                "alternative_deletion_order_sizes": alternatives, "each_omission_allows_a_counterexample": drops,
                "claim": "sufficient subset, with each member necessary within this subset"}


def local_projection(stage):
    earlier = [tuple(sorted((a, b, c))) for _, a, b, c in SPONSORS]
    for (birth, *_), t in zip(SPONSORS, earlier):
        assert stage[31 + birth] == t
    local = [*earlier, PORTS]
    external = tuple(v for _, a, b, _ in SPONSORS for v in (a, b))
    answer = []
    for omit in (None, 0, 1, 2, 3):
        laws = [t for i, t in enumerate(local) if i != omit]
        allowed = set()
        for values in product((0, 1), repeat=9):
            assignment = dict(zip((*external, *PORTS), values))
            if all(len({assignment[v] for v in t}) == 2 for t in laws):
                allowed.add("".join(str(assignment[v]) for v in external))
        all_words = {"".join(w) for w in product("01", repeat=len(external))}
        missing = sorted(all_words - allowed)
        assert missing == (["000000", "111111"] if omit is None else [])
        answer.append({"omitted_birth": [87, 161, 170, 364][omit] if omit is not None else None,
                       "allowed_parent_words": len(allowed), "excluded_parent_words": missing})
    return {"parent_order": external, "private_ports_in_this_calculation_only": PORTS,
            "births": [87, 161, 170, 364], "local_laws": local, "deletions": answer}


def ordinary_counterexample(stage):
    # Seek both failures in a single ordinary state after the last law when possible.
    with Solver(name="m22", bootstrap_with=[[sgn * (v + 1) for v in t] for t in stage for sgn in (1, -1)]) as solver:
        out = {}
        for label, pins in {"holder_differs_from_original_1": [-SIGN - 1, HOLDER + 1],
                            "55_differs_from_60": [-56, 61]}.items():
            assert solver.solve(assumptions=pins)
            mask = sum(1 << (v - 1) for v in solver.get_model() if v > 0)
            assert all(valid(mask, t) for t in stage)
            out[label] = {"state_hex": hex(mask), "original_1": (mask >> SIGN) & 1,
                          "holder": (mask >> HOLDER) & 1, "triple_word": word(mask, PORTS)}
        return out


def run():
    begun = perf_counter()
    raw = SOURCE.read_bytes()
    assert sha256(raw).hexdigest() == EXPECTED_SOURCE
    data = json.loads(raw)
    stage = [tuple(sorted(k)) for k in data["base"] + data["births"][:364]]
    assert len(data["base"]) == 32 and len(stage) == 396 and stage[-1] == PORTS
    pre = set(range(len(stage) - 1))
    post = pre | {len(stage) - 1}
    pair = Pair(stage)
    left, right = pair.left, pair.right
    opposite = [-left[HOLDER], right[HOLDER]]
    normalized = [*opposite, -left[SIGN]]
    assert pair.solve(pre, normalized)
    try:
        # An ambiguous input with original 1 equal to one is obtained by global complementation
        # and exchanging the two ordered copies. Thus one sign checks both input orientations.
        values = {}
        selected_names = sorted(set(ORIGINALS) | {v for _, a, b, c in SPONSORS for v in (a, b, c)})
        for label, lookup in (("matching_holder", left), ("opposite_holder", right)):
            values[label] = {v: [b for b in (0, 1) if pair.solve(pre, normalized + [lookup[v] if b else -lookup[v]])]
                             for v in selected_names}
        for lookup in values.values():
            for v in (8, 29, 15, 56):
                assert lookup[v] == [1]
            for v in (55, 60):
                assert lookup[v] == [0]
        for v in (40, 54):
            assert values["opposite_holder"][v] == [1]
        assert values["opposite_holder"][74] == [0] and values["matching_holder"][74] == [0, 1]
        determined_originals = {v: values["matching_holder"][v][0] for v in ORIGINALS if len(values["matching_holder"][v]) == 1}
        assert len(determined_originals) == 24
        # A core for the consequence A1 & ... & Ak excludes the disjunction of their negations.
        core_conditions = {"all_24_original_values_at_normalized_ambiguity":
                             [left[v] if b else -left[v] for v, b in determined_originals.items()],
                           "six_parent_values_on_losing_side": [right[i] for i in (8, 29, 15, 56, 40, 54)],
                           "four_parent_values_on_matching_side": [left[i] for i in (8, 29, 15, 56)]}
        cores = {}
        for name, required in core_conditions.items():
            violation = pair.group([[-lit for lit in required]])
            cores[name] = pair.irredundant(pre, normalized + [violation])
        # Distinguish a law needed in the exact local elimination from one needed in
        # the entire original stage: omitted laws leave all later named constraints intact.
        assert not pair.solve(post, opposite)
        global_core = pair.irredundant(post, opposite)
        necessary = []
        for i in sorted(post):
            if pair.solve(post - {i}, opposite):
                necessary.append(i)
        assert set(necessary) <= set(global_core["global_indices"])
        copied = {"both_uniform_on_one_pair": [*normalized, -left[74]],
                  "matching_side_mixed_on_one_pair": [*normalized, left[74]]}
        examples = {}
        for label, pins in copied.items():
            assert pair.solve(pre, pins)
            examples[label] = pair.witness(pre)
        # Independently test each half of the unsigned birth and application to one copy.
        weak = {}
        for label, sides, signs in (("omit_birth", (), ()), ("forbid_000_only", (left, right), (1,)),
                                    ("forbid_111_only", (left, right), (-1,)),
                                    ("left_only", (left,), (1, -1)), ("right_only", (right,), (1, -1)),
                                    ("both_complete", (left, right), (1, -1))):
            extra = pair.group([[sgn * side[v] for v in PORTS] for side in sides for sgn in signs])
            ok = pair.solve(pre, opposite + [extra])
            assert ok == (label != "both_complete")
            weak[label] = {"opposing_states_possible": ok, "example": pair.witness(pre) if ok else None}
    finally:
        pair.s.delete()
    record = {"source_file": str(SOURCE.relative_to(ROOT)), "source_sha256": EXPECTED_SOURCE,
              "pre_knots": len(pre), "post_knots": len(post), "holder": HOLDER, "sign_original": SIGN,
              "normalization": "original name 1 = 0, left holder = 0, right holder = 1, both worlds agree on all 27 originals; complement and exchange handles the other original sign",
              "allowed_values_in_normalized_ambiguous_pairs": values,
              "old_original_coordinates_fixed_by_normalized_ambiguity": determined_originals,
              "old_original_coordinates_varying": [i for i in ORIGINALS if i not in determined_originals],
              "local_elimination": local_projection(stage), "pre_stage_implication_cores": cores,
              "whole_stage_determination": {"sufficient_core": global_core, "all_single_omissions_checked": len(post),
                   "individually_necessary_count": len(necessary), "individually_necessary_laws": row_names(necessary),
                   "individual_necessity_of_local_births": {b: 31 + b in necessary for b in (87, 161, 170, 364)}},
              "boundary_examples": examples, "one_sided_controls": weak,
              "ordinary_poststage_without_requiring_old_ambiguity": ordinary_counterexample(stage),
              "seconds": round(perf_counter() - begun, 5)}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "mechanism.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps({"core_sizes": {k: v["size"] for k, v in cores.items()},
                      "whole_sufficient": global_core["size"], "whole_individually_necessary": len(necessary),
                      "local_births_necessary": record["whole_stage_determination"]["individual_necessity_of_local_births"],
                      "seconds": record["seconds"]}))


if __name__ == "__main__":
    run()
