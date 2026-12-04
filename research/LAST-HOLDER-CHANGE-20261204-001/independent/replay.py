"""Independently read the fixed-input change across one recorded free birth."""

import argparse
from gzip import decompress
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from pysat.card import ITotalizer
from pysat.solvers import Cadical195, Glucose3


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HISTORY = (ROOT / "artifacts/FOUR-FROM-A-GROWN-LAYER-20261204-001"
           / "FOUR-FROM-A-GROWN-LAYER-20261204-001-E001_independent_start/growth/selection.json")
INPUT_ARCHIVE = (ROOT / "artifacts/LAST-HOLDER-CHANGE-20261204-001"
                 / "LAST-HOLDER-CHANGE-20261204-001-E001_determining_birth/inputs")
SOURCE_SHA = "fcefe92e597029de1f42e53bd889b72b1aeeb1e8b89f36cd59bde084cb1d35a9"
INPUTS = tuple(range(27))
HOLDER = 27
BIRTH = 364
JOIN = (55, 60, 74)
WORDS = tuple(map("".join, product("01", repeat=3)))
MIXED = frozenset(WORDS[1:-1])
VARIANTS = {"neither": (), "exclude_000": ("000",), "exclude_111": ("111",), "both": ("000", "111")}


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def load_source():
    raw = HISTORY.read_bytes()
    doc = json.loads(raw)
    base = tuple(map(tuple, doc["base"]))
    births = tuple(map(tuple, doc["births"]))
    before = base + births[:BIRTH - 1]
    after = base + births[:BIRTH]
    scope = {x for k in before for x in k}
    pairs = {p for k in before for p in combinations(k, 2)}
    if (sha256(raw).hexdigest() != SOURCE_SHA or doc["case"] != "h0009" or doc["holder"] != HOLDER
            or len(base) != 32 or digest(base) != doc["base_sha256"] or digest(births) != doc["births_sha256"]
            or after != before + (JOIN,) or JOIN in before or not set(JOIN) <= scope or HOLDER in JOIN
            or not pairs.intersection(combinations(JOIN, 2)) or scope != set(range(max(scope) + 1))):
        raise ValueError("The recorded source or exact before/after roster does not match the frozen question")
    return base, before, after


def inverted(word):
    return word.translate(str.maketrans("01", "10"))


def word_at(state, support):
    return "".join(str((state >> x) & 1) for x in support)


def valid(state, stage):
    return all(word_at(state, knot) in MIXED for knot in stage)


def forbidding(word, literals):
    return tuple(v if b == "0" else -v for b, v in zip(word, literals, strict=True))


def clauses(stage, name=lambda x: x + 1):
    for knot in stage:
        ids = tuple(name(x) for x in knot)
        yield ids
        yield tuple(-x for x in ids)


class Twin:
    def __init__(self, stage, left=(), right=()):
        self.stage = stage
        self.width = max(x for k in stage for x in k) + 1
        self.grown = tuple(range(len(INPUTS), self.width))
        self.names = tuple(range(self.width))
        core = list(clauses(stage, self.zero)) + list(clauses(stage, self.one))
        for excludes, var in ((left, self.zero), (right, self.one)):
            core.extend(forbidding(word, tuple(var(x) for x in JOIN)) for word in excludes)
        core.extend(((-self.zero(HOLDER),), (self.one(HOLDER),)))
        self.solver = Cadical195(bootstrap_with=core)

    def zero(self, x):
        return x + 1

    def one(self, x):
        return x + 1 if x in INPUTS else self.width + x + 1

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.solver.delete()

    def pins(self, left, right):
        return [v if b == "1" else -v for b, v in zip(left + right,
                tuple(self.zero(x) for x in JOIN) + tuple(self.one(x) for x in JOIN), strict=True)]

    def model(self):
        true = {lit for lit in self.solver.get_model() if lit > 0}
        first = sum(1 << x for x in self.names if self.zero(x) in true)
        second = sum(1 << x for x in self.names if self.one(x) in true)
        if (word_at(first, (HOLDER,)) != "0" or word_at(second, (HOLDER,)) != "1"
                or word_at(first, INPUTS) != word_at(second, INPUTS) or not valid(first, self.stage) or not valid(second, self.stage)):
            raise ValueError("An ostensibly opposite pair did not satisfy the exact stored laws")
        return first, second


def example(states):
    a, b = states
    if word_at(a, INPUTS) != word_at(b, INPUTS):
        raise ValueError("A reported pair changed an original input")
    left, right = word_at(a, JOIN), word_at(b, JOIN)
    return {"holder_0_word": left, "holder_1_word": right, "passing_holder_values": [i for i, w in enumerate((left, right)) if w in MIXED],
            "full_original_word": word_at(a, INPUTS), "states_hex": [hex(a), hex(b)],
            "changed_grown": [x for x in range(len(INPUTS), max(a, b).bit_length()) if (a ^ b) & (1 << x)]}


def census(before, after):
    realized = []
    absent = []
    with Twin(before) as miter:
        for a, b in product(WORDS, repeat=2):
            if miter.solver.solve(assumptions=miter.pins(a, b)):
                actual = example(miter.model())
                if (actual["holder_0_word"], actual["holder_1_word"]) != (a, b):
                    raise ValueError("A local-cell model does not realize the exact pinned words")
                realized.append(actual)
            else:
                absent.append((a, b))
    seen = {(r["holder_0_word"], r["holder_1_word"]) for r in realized}
    conjugates = {(inverted(b), inverted(a)) for a, b in seen}
    if seen != conjugates or len(realized) + len(absent) != 64:
        raise ValueError("The oriented pair table is incomplete or violates global complement symmetry")
    with Twin(after) as miter:
        if miter.solver.solve():
            raise ValueError("The literal recorded determining birth preserved an opposite pair")
    controls = []
    for (a, left), (b, right) in product(VARIANTS.items(), repeat=2):
        survivors = [(u, v) for u, v in sorted(seen) if u not in left and v not in right]
        with Twin(before, left, right) as model:
            sat = model.solver.solve()
            if sat != bool(survivors):
                raise ValueError("A clause-control SAT check disagrees with the exhaustive word-pair table")
            proof = example(model.model()) if sat else None
            if proof and (proof["holder_0_word"], proof["holder_1_word"]) not in survivors:
                raise ValueError("A conjunction-control model did not obey its sides")
        controls.append({"holder_0_restriction": a, "holder_1_restriction": b, "surviving_cells": survivors, "example": proof})
    output_models = {}
    width = max(x for k in after for x in k) + 1
    with Cadical195(bootstrap_with=list(clauses(after))) as direct:
        for outcome in (0, 1):
            if not direct.solve(assumptions=((2 * outcome - 1) * (HOLDER + 1),)):
                raise ValueError("The output is constant under the new knot")
            state = sum(1 << (lit - 1) for lit in direct.get_model() if 0 < lit <= width)
            if not valid(state, after):
                raise ValueError("A purported surviving outcome violates the actual new stage")
            output_models[outcome] = {"state_hex": hex(state), "original_word": word_at(state, INPUTS), "joined_word": word_at(state, JOIN)}
    return {"satisfiable_cells": realized, "unsatisfiable_cells": absent, "all_after_opposite_pairs": "UNSAT",
            "restrictions_on_either_copy": controls, "nonconstant_after": output_models}


def minimum(before, original=None, allowed_types=None):
    with Twin(before) as miter:
        shared = () if original is None else tuple((2 * ((original >> x) & 1) - 1) * (x + 1) for x in INPUTS)
        if allowed_types is not None:
            first = miter.solver.nof_vars() + 1
            selectors = tuple(range(first, first + len(allowed_types)))
            miter.solver.add_clause(selectors)
            for selector, (left, right) in zip(selectors, allowed_types, strict=True):
                for lit in miter.pins(left, right):
                    miter.solver.add_clause((-selector, lit))
        if not miter.solver.solve(assumptions=shared):
            raise ValueError("The unmodified stage already lacks any opposed pair")
        warm = miter.model()
        first_difference = (warm[0] ^ warm[1]).bit_count()
        offset = miter.solver.nof_vars() + 1
        changes = {x: offset + i for i, x in enumerate(miter.grown)}
        for x, different in changes.items():
            a, b = miter.zero(x), miter.one(x)
            for row in ((-a, -b, -different), (a, b, -different), (-a, b, different), (a, -b, different)):
                miter.solver.add_clause(row)
        compulsory = [x for x, bit in changes.items() if not miter.solver.solve(assumptions=(*shared, -bit))]
        invariant = [x for x, bit in changes.items() if not miter.solver.solve(assumptions=(*shared, bit))]
        with ITotalizer(lits=list(changes.values()), ubound=first_difference, top_id=max(changes.values())) as encoding:
            miter.solver.append_formula(encoding.cnf.clauses)
            low, high = max(1, len(compulsory)), first_difference
            while low < high:
                guess = (low + high) // 2
                if miter.solver.solve(assumptions=(*shared, -encoding.rhs[guess])):
                    high = guess
                else:
                    low = guess + 1
            bound = low
            if miter.solver.solve(assumptions=(*shared, -encoding.rhs[bound - 1])):
                raise ValueError("A smaller differing-name pair exists")
            caps = (*shared, -encoding.rhs[bound]) if bound < len(encoding.rhs) else shared
            if not miter.solver.solve(assumptions=caps):
                raise ValueError("The proved minimum has no attaining pair")
            optimal = example(miter.model())
            if len(optimal["changed_grown"]) != bound:
                raise ValueError("The exact-bit model does not attain the bound it claims")
            compulsory_optimal = [x for x, bit in changes.items() if not miter.solver.solve(assumptions=(*caps, -bit))]
            invariant_optimal = [x for x, bit in changes.items() if not miter.solver.solve(assumptions=(*caps, bit))]
    return {"different_grown_minimum_including_holder": bound, "fewer_changes": "UNSAT", "attaining_pair": optimal,
            "necessary_to_change_for_every_opposing_pair": compulsory,
            "necessary_to_change_for_every_minimum_pair": compulsory_optimal,
            "always_agree_for_every_opposing_pair": invariant, "always_agree_for_every_minimum_pair": invariant_optimal}


def original_halves(base):
    """Enumerate all original input words with raw name 0 set to zero."""
    masks = [sum(1 << x for x in triple) for triple in base]
    batch_size = 1 << 16
    for low in range(0, 1 << 26, batch_size):
        candidates = np.arange(low, low + batch_size, dtype=np.uint32) << 1
        for mask in masks:
            mixed = candidates & mask
            candidates = candidates[(mixed != 0) & (mixed != mask)]
        yield from map(int, candidates)


def projected_originals(stage, exclude=()):
    """Enumerate projected input, holder and join words, blocking only those literals."""
    columns = (*INPUTS, HOLDER, *JOIN)
    width = max(x for knot in stage for x in knot) + 1
    extra = [forbidding(w, tuple(x + 1 for x in JOIN)) for w in exclude]
    seen = {}
    with Glucose3(bootstrap_with=list(clauses(stage)) + extra) as solver:
        while solver.solve():
            state = sum(1 << (p - 1) for p in solver.get_model() if 0 < p <= width)
            old = state & ((1 << len(INPUTS)) - 1)
            y = (state >> HOLDER) & 1
            local = word_at(state, JOIN)
            bit = 1 << int(local, 2)
            joined = seen.setdefault(old, [0, 0])
            if joined[y] & bit or not valid(state, stage) or local in exclude:
                raise ValueError("A projection blocker exposed a duplicate or invalid model")
            joined[y] |= bit
            solver.add_clause(forbidding(word_at(state, columns), tuple(x + 1 for x in columns)))
    return {word: tuple(arms) for word, arms in sorted(seen.items())}


def output_mask(local):
    return int(bool(local[0])) | (int(bool(local[1])) << 1)


def transitions(before, after, base_words):
    if not after.keys() <= before.keys():
        raise ValueError("Adding a constraint appeared to introduce an original input")
    table = [[0] * 4 for _ in range(4)]
    table[0][0] = base_words - len(before)
    for old, pre in before.items():
        post = after.get(old, (0, 0))
        prior, later = output_mask(pre), output_mask(post)
        if later & ~prior or any(b & ~a for a, b in zip(pre, post, strict=True)):
            raise ValueError("A tightened stage gained an output or join word at a fixed original input")
        table[prior][later] += 1
    return table


def original_input_census(base, before, after):
    pre = projected_originals(before)
    post = projected_originals(after)
    isolated = {f"forbid_{word}_only": projected_originals(before, (word,)) for word in ("000", "111")}
    total_base = 2 * sum(1 for _ in original_halves(base))
    counts = transitions(pre, post, total_base)
    if any(row[3] for row in counts):
        raise ValueError("The complete projected post-birth table contains an ambiguous original input")
    controls = {k: transitions(pre, v, total_base) for k, v in isolated.items()}
    compressed_pairs = sorted({(format(u, "03b"), format(v, "03b"))
                               for a, b in pre.values() for u, v in product(range(8), repeat=2)
                               if a & (1 << u) and b & (1 << v)})
    archived_words = decompress((INPUT_ARCHIVE / "words.json.gz").read_bytes())
    archived_summary = json.loads((INPUT_ARCHIVE / "summary.json").read_bytes())
    if (sha256(archived_words).hexdigest() != archived_summary["words_uncompressed_sha256"]
            or [[word, *values] for word, values in pre.items()] != json.loads(archived_words)
            or archived_summary["starting_layer_words"] != total_base or archived_summary["before_words"] != len(pre)
            or archived_summary["after_words"] != len(post)):
        raise ValueError("The independent projection-blocking roster differs from the archived original-input table")
    for reported, computed in [(archived_summary["before_after"], counts),
                               *((archived_summary["one_clause_controls"][k], v) for k, v in controls.items())]:
        expected = [[0] * 4 for _ in range(4)]
        for row in reported:
            expected[row["old_holder_mask"]][row["new_holder_mask"]] = row["original_words"]
        if expected != computed:
            raise ValueError("A reported original-input count does not match projection-blocking replay")
    examples = {}
    surviving_ambiguous = []
    for old, local in pre.items():
        a, b = output_mask(local), output_mask(post.get(old, (0, 0)))
        examples.setdefault((a, b), old)
        if a == 3 and b in (1, 2):
            surviving_ambiguous.append({"original_integer": old, "original_word": word_at(old, INPUTS),
                                         "retained_holder_value": b.bit_length() - 1})
    details = {}
    for (a, b), sample in sorted(examples.items()):
        key = f"{a}->{b}"
        word = word_at(sample, INPUTS)
        selected = tuple((2 * int(bit) - 1) * (x + 1) for x, bit in enumerate(word))
        by_stage = []
        for stage, expected in ((before, a), (after, b)):
            good = {}
            width = max(x for k in stage for x in k) + 1
            with Cadical195(bootstrap_with=list(clauses(stage))) as solver:
                for value in (0, 1):
                    sat = solver.solve(assumptions=(*selected, (2 * value - 1) * (HOLDER + 1)))
                    if sat != bool(expected & (1 << value)):
                        raise ValueError("A projected old-input count has an invalid concrete example")
                    if sat:
                        state = sum(1 << (lit - 1) for lit in solver.get_model() if 0 < lit <= width)
                        if not valid(state, stage) or word_at(state, INPUTS) != word:
                            raise ValueError("A direct per-class original-input witness fails its raw stage")
                        good[value] = hex(state)
            by_stage.append(good)
        details[key] = {"original_word": word, "pre_states": by_stage[0], "post_states": by_stage[1]}
    return {"input_encoding": "original names 0..26 in ascending word order; in integer encoding bit i is name i",
            "output_mask_encoding": {"0": "neither", "1": "only 0", "2": "only 1", "3": "both"},
            "valid_start_inputs": total_base, "start_inputs_pre": sum(sum(row) for row in counts[1:]),
            "start_inputs_post": sum(sum(row[1:]) for row in counts), "transition_counts_pre_to_post": counts,
            "pre_ambiguous_keep_one": counts[3][1] + counts[3][2], "pre_ambiguous_disappear": counts[3][0],
            "pre_unique_disappear": counts[1][0] + counts[2][0], "representative_inputs": details,
            "surviving_ambiguous_words": surviving_ambiguous, "single_forbidden_word_control_tables": controls,
            "opposed_pairs_derived_from_single_copy_projections": compressed_pairs,
            "matched_reported_pre_words_sha256": sha256(archived_words).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local-only", action="store_true")
    args = parser.parse_args()
    started = perf_counter()
    base, pre, post = load_source()
    word_rows = census(pre, post)
    paired = [(row["holder_0_word"], row["holder_1_word"]) for row in word_rows["satisfiable_cells"]]
    one_survives = [p for p in paired if sum(w in MIXED for w in p) == 1]
    result = {"source_sha256": SOURCE_SHA, "pre_sha256": digest(pre), "post_sha256": digest(post),
              "previous_birth": BIRTH - 1, "determining_birth": BIRTH, "original_inputs": INPUTS, "holder": HOLDER, "new_knot": JOIN,
              "pre_knots": len(pre), "post_knots": len(post), "joined_words": word_rows, "minimum": minimum(pre),
              "minimum_with_exactly_one_passing_arm": minimum(pre, allowed_types=one_survives)}
    if not args.local_only:
        result["original_input_census"] = original_input_census(base, pre, post)
        if paired != result["original_input_census"]["opposed_pairs_derived_from_single_copy_projections"]:
            raise ValueError("Full raw single-copy projections do not reconstruct the two-copy oriented cells")
        retained = result["original_input_census"]["surviving_ambiguous_words"][0]
        fixed_minimum = minimum(pre, retained["original_integer"])
        result["minimum_on_a_surviving_input"] = fixed_minimum | {"retained_holder_value": retained["retained_holder_value"]}
    result["elapsed_seconds"] = round(perf_counter() - started, 6)
    destination = HERE / ("local.json" if args.local_only else "replay.json")
    temporary = destination.with_suffix(".tmp")
    temporary.write_text(json.dumps(result, indent=2) + "\n")
    temporary.replace(destination)
    print(json.dumps({"local_cells": len(result["joined_words"]["satisfiable_cells"]), "minimum": result["minimum"],
                      "input_counts": result.get("original_input_census", {}).get("transition_counts_pre_to_post"),
                      "seconds": result["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
