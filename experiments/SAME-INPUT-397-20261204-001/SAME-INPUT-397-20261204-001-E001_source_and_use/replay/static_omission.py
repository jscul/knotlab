"""Exact original-word release after omitting one source law."""

from contextlib import ExitStack
from hashlib import sha256
import json
from time import perf_counter

from pysat.solvers import Cadical195, MinisatGH


ORIGINAL = tuple(range(27))
ORIGINAL_MASK = (1 << len(ORIGINAL)) - 1
ROSTERS = ("actual396", "actual397", "omitted_actual397")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def knot(row):
    values = tuple(row)
    require(len(values) == 3 and all(type(x) is int and x >= 0 for x in values) and len(set(values)) == 3,
            f"Invalid law {values!r}")
    return tuple(sorted(values))


def roster(laws):
    laws = tuple(map(knot, laws))
    require(laws and len(laws) == len(set(laws)), "A roster is empty or repeats a law")
    return laws


def compact_width(laws):
    names = {x for law in laws for x in law}
    require(names == set(range(len(names))) and set(ORIGINAL) <= names, "Expected contiguous held names and all originals")
    return len(names)


def clauses(laws, literals):
    for law in laws:
        row = [literals[x] for x in law]
        yield row
        yield [-x for x in row]


def masks(laws):
    return [sum(1 << x for x in law) for law in laws]


def literal(var, value):
    return var if value else -var


def originals(word):
    return [literal(x + 1, (word >> x) & 1) for x in ORIGINAL]


def inputs(overlap_signs):
    result = {}
    for word, sign in overlap_signs.items():
        if isinstance(word, str):
            word = int(word, 16 if word.lower().startswith("0x") else 10)
        require(type(word) is int and 0 <= word <= ORIGINAL_MASK and type(sign) is int and sign in (0, 1)
                and word not in result, "Expected distinct complete original words and licensed Boolean signs")
        result[word] = sign
    require(all(result.get(word ^ ORIGINAL_MASK) == 1 - sign for word, sign in result.items()),
            "The supplied overlap must include both complementary losing-word cases")
    return sorted(result.items())


class Comparison:
    """Keep one literal variable for each original and independent grown variables."""

    def __init__(self, reference, pre, post, omitted_stage, holder, ports):
        reference = roster(reference)
        before, after, omitted = map(roster, (pre, post, omitted_stage))
        held_width = compact_width(before)
        reference_width = compact_width(reference)
        joining = knot((holder, *ports))
        source_law = reference[-1]
        require(type(holder) is int and len(ORIGINAL) <= holder < min(held_width, reference_width)
                and max(joining) < held_width, "Expected the holder and the joining ports already held")
        require(set(reference) <= set(before) and joining not in before and set(after) == {*before, joining}
                and set(omitted) == set(after) - {source_law},
                "The supplied later stages must add only the join, then omit only the last reference law")
        self.holder, self.ports = holder, ports
        self.removed = source_law
        self.omitted_mask = sum(1 << x for x in source_law)
        self.stage = dict(zip(ROSTERS, (before, after, omitted)))
        self.stage_masks = {key: masks(value) for key, value in self.stage.items()}
        self.reference_masks = masks(reference)
        self.actual = tuple(range(1, held_width + 1))
        self.reference = tuple(range(1, reference_width + 1))
        self.copy = tuple(self.reference[x] if x in ORIGINAL else held_width + x + 1 for x in range(reference_width))
        copied_clauses = list(clauses(reference, self.copy))
        self.formulae = {"reference198": list(clauses(reference, self.reference))}
        for label, laws in self.stage.items():
            # Keep the terminal name slots explicit when omitting a law.
            actual_clauses = [*clauses(laws, self.actual), [held_width + reference_width + 1]]
            self.formulae[label + ":raw"] = actual_clauses
            self.formulae[label + ":equal"] = actual_clauses + copied_clauses
        self.stage_digests = {"reference198": digest(reference), **{key: digest(laws) for key, laws in self.stage.items()}}


def state(model, variables, word, holder, sign, law_masks):
    present = {abs(lit) for lit in model}
    positives = {lit for lit in model if lit > 0}
    require(all(v in present for v in variables), "An alleged complete state omits a named slot")
    value = sum(1 << x for x, v in enumerate(variables) if v in positives)
    require(value & ORIGINAL_MASK == word and (value >> holder) & 1 == sign
            and all((value & law) not in (0, law) for law in law_masks),
            "A certificate violates the exact original word, holder sign, or raw laws")
    return value


def query(solver, formula, pins, witness):
    if solver.solve(assumptions=pins):
        return {"sat": True, **witness(solver.get_model())}
    return {"sat": False, "unsat": {"formula": formula, "assumptions": pins}}


def row_for(instance, solvers, word, licensed):
    fixed = originals(word)
    reference_signs = {}
    for sign in (0, 1):
        def ref_witness(model):
            return {"reference_hex": hex(state(model, instance.reference, word, instance.holder, sign,
                                               instance.reference_masks))}

        reference_signs[str(sign)] = query(solvers["reference198"], "reference198",
                                          fixed + [literal(instance.reference[instance.holder], sign)], ref_witness)
    require([int(sign) for sign, entry in reference_signs.items() if entry["sat"]] == [licensed],
            "An overlap word does not have precisely its licensed sign in the reference")
    by_roster = {}
    for label in ROSTERS:
        raw_name, equal_name = label + ":raw", label + ":equal"
        laws = instance.stage_masks[label]
        raw, equal = {}, {}
        for sign in (0, 1):
            pins = fixed + [literal(instance.actual[instance.holder], sign)]

            def raw_witness(model):
                return {"actual_hex": hex(state(model, instance.actual, word, instance.holder, sign, laws))}

            def equal_witness(model):
                actual = state(model, instance.actual, word, instance.holder, sign, laws)
                reference = state(model, instance.copy, word, instance.holder, licensed, instance.reference_masks)
                require(all((actual >> x) & 1 == licensed for x in instance.ports),
                        "A joined witness does not have both licensed port bits")
                if label == "omitted_actual397":
                    require(sign == 1 - licensed and (actual & instance.omitted_mask) in (0, instance.omitted_mask),
                            "A release must have opposite physical holder and violate exactly the omitted source law")
                return {"actual_hex": hex(actual), "reference_hex": hex(reference)}

            equal_pins = pins + [literal(instance.copy[instance.holder], licensed)]
            equal_pins += [literal(instance.actual[x], licensed) for x in instance.ports]
            raw[str(sign)] = query(solvers[raw_name], raw_name, pins, raw_witness)
            equal[str(sign)] = query(solvers[equal_name], equal_name, equal_pins, equal_witness)
            require(raw[str(sign)]["sat"] or not equal[str(sign)]["sat"], "A joint witness cannot outlive its raw input")
        signed = [int(sign) for sign, result in raw.items() if result["sat"]]
        by_roster[label] = {"raw_holder_signs": signed, "input_feasible": bool(signed), "raw": raw, "equal": equal,
                            "licensed_equal_read": any(result["sat"] for result in equal.values())}

    before, after, omitted = (by_roster[label] for label in ROSTERS)
    require(before["equal"][str(licensed)]["sat"] and not after["licensed_equal_read"]
            and set(after["raw_holder_signs"]) <= set(before["raw_holder_signs"])
            and set(after["raw_holder_signs"]) <= set(omitted["raw_holder_signs"]),
            f"Word {word:#09x} is not in the specified licensed-equal overlap")
    return {"word": word, "original_hex": f"0x{word:07x}", "licensed_sign": licensed,
            "reference198": reference_signs, "by_roster": by_roster, "released": omitted["licensed_equal_read"],
            "input_erased_at_397": not after["input_feasible"],
            "physical_input_restored_after_omission": not after["input_feasible"] and omitted["input_feasible"]}


def require_complements(rows):
    by_word = {row["word"]: row for row in rows}
    for row in rows:
        other = by_word[row["word"] ^ ORIGINAL_MASK]
        for label in ROSTERS:
            for query_kind in ("raw", "equal"):
                for sign in (0, 1):
                    left = row["by_roster"][label][query_kind][str(sign)]["sat"]
                    right = other["by_roster"][label][query_kind][str(1 - sign)]["sat"]
                    require(left == right, f"Complementary input queries disagree in {label}, {query_kind}")


def analyze(reference198, actual396, actual397, omitted_actual397, overlap_signs, holder=30, ports=(21, 157)):
    """Read a sealed overlap on the three prescribed actual rosters only."""
    ports = tuple(ports)
    case = Comparison(reference198, actual396, actual397, omitted_actual397, holder, ports)
    original_words = inputs(overlap_signs)
    with ExitStack() as stack:
        solvers = {key: stack.enter_context(MinisatGH(bootstrap_with=formula))
                   for key, formula in case.formulae.items()}
        rows = [row_for(case, solvers, word, sign) for word, sign in original_words]
    require_complements(rows)
    return {"holder": holder, "ports": list(ports), "omitted_knot": list(case.removed),
            "stage_sha256": case.stage_digests,
            "formula_sha256": {key: digest(value) for key, value in case.formulae.items()},
            "shared_originals": list(ORIGINAL), "rows": rows,
            "counts": {"overlap_words": len(rows), "complement_pairs": len(rows) // 2,
                       "physical_inputs_by_roster": {
                           key: sum(row["by_roster"][key]["input_feasible"] for row in rows) for key in ROSTERS},
                       "licensed_equal_words_by_roster": {
                           key: sum(row["by_roster"][key]["licensed_equal_read"] for row in rows) for key in ROSTERS},
                       "released": sum(row["released"] for row in rows),
                       "physical_inputs_erased_at_397": sum(row["input_erased_at_397"] for row in rows),
                       "physical_inputs_restored_after_omission": sum(
                           row["physical_input_restored_after_omission"] for row in rows),
                       "literal_queries": 14 * len(rows)},
            "complement_checked_literally": True}


def replay_unsat(reference198, actual396, actual397, omitted_actual397, result, holder=30, ports=(21, 157)):
    """Replay serialized negative assumptions in fresh CaDiCaL instances."""
    case = Comparison(reference198, actual396, actual397, omitted_actual397, holder, ports)
    require(result["formula_sha256"] == {key: digest(value) for key, value in case.formulae.items()},
            "The assumption receipt binds different formulas")
    count = 0
    with ExitStack() as stack:
        solvers = {key: stack.enter_context(Cadical195(bootstrap_with=formula))
                   for key, formula in case.formulae.items()}
        for row in result["rows"]:
            groups = [row["reference198"]]
            for label in ROSTERS:
                groups.extend(row["by_roster"][label][kind] for kind in ("raw", "equal"))
            for group in groups:
                for entry in group.values():
                    if not entry["sat"]:
                        proof = entry["unsat"]
                        require(not solvers[proof["formula"]].solve(assumptions=proof["assumptions"]),
                                "The independent solver found a completion for a negative receipt")
                        count += 1
    return count


def calibrate():
    """Exercise release, survival and erasure on unrelated toy rosters."""
    started = perf_counter()
    root = [(x, x + 1, x + 2) for x in range(0, 27, 3)]
    source_law = (1, 4, 27)
    reference = root + [(0, 1, 27), source_law]
    target = sum(1 << x for x in range(1, 27, 3))
    overlap = {target: 0, target ^ ORIGINAL_MASK: 1}
    joining = (21, 27, 28)
    replays = {}
    for label, additions, releases, erased in (
            ("physical_input_survives", [(0, 1, 28)], 2, 0),
            ("physical_input_erased", [(1, 4, 28)], 2, 2),
            ("no_release_after_omission", [(0, 1, 28), (1, 7, 27)], 0, 0)):
        before = reference + additions
        after = before + [joining]
        omitted = [law for law in after if law != source_law]
        observed = analyze(reference, before, after, omitted, overlap, holder=27, ports=(21, 28))
        require(observed["counts"]["released"] == releases and observed["counts"]["physical_inputs_erased_at_397"] == erased,
                f"Unexpected toy outcome for {label}")
        replays[label] = replay_unsat(reference, before, after, omitted, observed, holder=27, ports=(21, 28))
    return {"calibrated": list(replays), "negative_assumptions_replayed": replays,
            "seconds": round(perf_counter() - started, 6)}


if __name__ == "__main__":
    print(json.dumps(calibrate(), indent=2))
