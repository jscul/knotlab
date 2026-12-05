"""Replay a same-input equal-word loss with only the source birth withheld."""

from contextlib import ExitStack
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Cadical195, MinisatGH


ROOT = Path(__file__).resolve().parents[4]
PREDECESSOR = ROOT / (
    "experiments/SAME-INPUT-397-20261204-001/"
    "SAME-INPUT-397-20261204-001-E001_source_and_use/replay/static_omission.py"
)
PREDECESSOR_SHA256 = "2cd23c5b0bd8f57e66d9cf48c399342e3acfe5a5ccb79b98950083087660196a"
HOLDER = 157
REMOVED = (21, 30, HOLDER)
ROSTERS = ("before", "after", "omitted_after")


@cache
def predecessor():
    if sha256(PREDECESSOR.read_bytes()).hexdigest() != PREDECESSOR_SHA256:
        raise ValueError("The frozen exact-input omission helper has changed")
    spec = spec_from_file_location("first_use_157_frozen_omission", PREDECESSOR)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Comparison:
    def __init__(self, ref397, actual_pre, actual_post, post_minus397, ports):
        old = predecessor()
        reference, before, after, omitted = map(old.roster, (ref397, actual_pre, actual_post, post_minus397))
        reference_width, pre_width, width = map(old.compact_width, (reference, before, after))
        joining = old.knot((HOLDER, *ports))
        old.require(HOLDER < min(reference_width, pre_width) and width - pre_width in (0, 1)
                    and all(x < width for x in joining), "Expected a held holder and at most one next fresh port")
        old.require(reference[-1] == REMOVED and set(reference) <= set(before)
                    and joining not in before and set(after) == {*before, joining}
                    and set(omitted) == set(after) - {REMOVED},
                    "Exactly the later using law must be added and only birth 397 removed")
        self.ports = ports
        self.fresh = pre_width if pre_width < width else None
        self.pre_width = pre_width
        self.actual = tuple(range(1, width + 1))
        self.reference = tuple(range(1, reference_width + 1))
        self.copy = tuple(self.reference[x] if x in old.ORIGINAL else width + x + 1 for x in range(reference_width))
        self.reference_masks = old.masks(reference)
        self.removed_mask = sum(1 << x for x in REMOVED)
        stages = dict(zip(ROSTERS, (before, after, omitted)))
        self.stage_masks = {key: old.masks(laws) for key, laws in stages.items()}
        self.stage_digests = {"reference397": old.digest(reference), **{key: old.digest(laws) for key, laws in stages.items()}}
        self.formulae = {"reference397": list(old.clauses(reference, self.reference))}
        copy_clauses = list(old.clauses(reference, self.copy))
        for key, laws in stages.items():
            # The auxiliary unit allocates the entire actual name range.
            # In the before roster the new port receives no constraint.
            raw = [*old.clauses(laws, self.actual), [width + reference_width + 1]]
            self.formulae[key + ":raw"] = raw
            self.formulae[key + ":equal"] = raw + copy_clauses

    def assumptions(self, word, licensed, kind, sign):
        old = predecessor()
        fixed = old.originals(word)
        if kind == "reference":
            return fixed + [old.literal(self.reference[HOLDER], sign)]
        fixed += [old.literal(self.actual[HOLDER], sign)]
        if kind == "equal":
            fixed += [old.literal(self.copy[HOLDER], licensed)]
            fixed += [old.literal(self.actual[x], licensed) for x in self.ports]
        return fixed

    def witness(self, model, word, licensed, roster, kind, sign):
        old = predecessor()
        if kind == "reference":
            return {"reference_hex": hex(old.state(model, self.reference, word, HOLDER, sign, self.reference_masks))}
        laws = self.stage_masks[roster]
        if kind == "raw":
            slots = self.actual[:self.pre_width] if roster == "before" else self.actual
            return {"actual_hex": hex(old.state(model, slots, word, HOLDER, sign, laws))}
        actual = old.state(model, self.actual, word, HOLDER, sign, laws)
        reference = old.state(model, self.copy, word, HOLDER, licensed, self.reference_masks)
        old.require(all((actual >> x) & 1 == licensed for x in self.ports), "A joined witness has different port signs")
        if roster == "omitted_after":
            old.require(sign == 1 - licensed and (actual & self.removed_mask) in (0, self.removed_mask),
                        "A release must have opposite physical holder and violate birth 397")
        result = {"actual_hex": hex(actual), "reference_hex": hex(reference)}
        if roster == "before" and self.fresh is not None:
            result.update(actual_hex=hex(actual & ((1 << self.pre_width) - 1)), actual_extended_hex=hex(actual),
                          free_pre_port={"name": self.fresh, "value": (actual >> self.fresh) & 1})
        return result


def suites():
    yield "reference397", "reference", "reference397"
    for label in ROSTERS:
        for kind in ("raw", "equal"):
            yield label, kind, label + ":" + kind


def read_word(case, solvers, word, licensed):
    old = predecessor()
    queries = {}
    for label, kind, formula in suites():
        signed = {}
        for sign in (0, 1):
            def witness(model):
                return case.witness(model, word, licensed, label, kind, sign)

            signed[str(sign)] = old.query(solvers[formula], formula, case.assumptions(word, licensed, kind, sign), witness)
        queries.setdefault(label, {})[kind] = signed
    reference = queries.pop("reference397")["reference"]
    old.require([int(sign) for sign, item in reference.items() if item["sat"]] == [licensed],
                "The reference does not have exactly the named licensed sign on this original input")
    for label, row in queries.items():
        old.require(all(row["raw"][sign]["sat"] or not result["sat"] for sign, result in row["equal"].items()),
                    f"An equal-word witness outlives its exact input in {label}")
        row["physical_holder_signs"] = [int(sign) for sign, item in row["raw"].items() if item["sat"]]
        row["input_feasible"] = bool(row["physical_holder_signs"])
        row["licensed_equal_read"] = any(item["sat"] for item in row["equal"].values())
    before, after, omitted = (queries[key] for key in ROSTERS)
    old.require(before["equal"][str(licensed)]["sat"] and not after["licensed_equal_read"],
                f"Original {word:#09x} does not lose its licensed equal word at this use")
    old.require(set(after["physical_holder_signs"]) <= set(before["physical_holder_signs"])
                and set(after["physical_holder_signs"]) <= set(omitted["physical_holder_signs"]),
                "A signed result contradicts adding the use or removing the source")
    old.require(case.fresh is None or before["physical_holder_signs"] == after["physical_holder_signs"],
                "A use with a fresh operand cannot remove a pre-use sign on a fixed input")
    return {"word": word, "original_hex": f"0x{word:07x}", "licensed_sign": licensed,
            "reference397": reference, "by_roster": queries, "released": omitted["licensed_equal_read"],
            "input_erased_at_use": not after["input_feasible"],
            "physical_input_restored_after_omission": not after["input_feasible"] and omitted["input_feasible"]}


def analyze(ref397, actual_pre, actual_post, post_minus397, overlap_signs, ports):
    """Analyze only the exact original inputs already identified as licensed losses."""
    old = predecessor()
    case = Comparison(ref397, actual_pre, actual_post, post_minus397, tuple(ports))
    signed_inputs = old.inputs(overlap_signs)
    with ExitStack() as stack:
        solvers = {key: stack.enter_context(MinisatGH(bootstrap_with=value)) for key, value in case.formulae.items()}
        rows = [read_word(case, solvers, word, sign) for word, sign in signed_inputs]
    keyed = {row["word"]: row for row in rows}
    for row in rows:
        comp = keyed[row["word"] ^ old.ORIGINAL_MASK]
        for label in ROSTERS:
            for kind in ("raw", "equal"):
                old.require(all(row["by_roster"][label][kind][str(sign)]["sat"] ==
                                comp["by_roster"][label][kind][str(1 - sign)]["sat"] for sign in (0, 1)),
                            f"Literal complementary queries disagree in {label}, {kind}")
    return {"holder": HOLDER, "ports": list(case.ports), "omitted_knot": list(REMOVED), "fresh_pre_use_port": case.fresh,
            "state_name_counts": {"reference": len(case.reference), "before": case.pre_width, "after": len(case.actual)},
            "stage_sha256": case.stage_digests, "formula_sha256": {key: old.digest(value) for key, value in case.formulae.items()},
            "shared_originals": list(old.ORIGINAL), "complements_checked_literally": True,
            "counts": {"overlap_words": len(rows), "complement_pairs": len(rows) // 2,
                       "physical_inputs_by_roster": {key: sum(row["by_roster"][key]["input_feasible"] for row in rows)
                                                     for key in ROSTERS},
                       "licensed_equal_words_by_roster": {key: sum(row["by_roster"][key]["licensed_equal_read"] for row in rows)
                                                          for key in ROSTERS},
                       "physical_inputs_erased_at_use": sum(row["input_erased_at_use"] for row in rows),
                       "physical_inputs_restored_after_omission": sum(
                           row["physical_input_restored_after_omission"] for row in rows),
                       "released": sum(row["released"] for row in rows), "literal_queries": 14 * len(rows)},
            "rows": rows}


def replay_unsat(ref397, actual_pre, actual_post, post_minus397, result, ports):
    """Recheck every negative using rebuilt assumptions and a second backend."""
    old = predecessor()
    case = Comparison(ref397, actual_pre, actual_post, post_minus397, tuple(ports))
    old.require(result["formula_sha256"] == {key: old.digest(value) for key, value in case.formulae.items()},
                "The negative receipts bind different formulas")
    checked = 0
    with ExitStack() as stack:
        solvers = {key: stack.enter_context(Cadical195(bootstrap_with=value)) for key, value in case.formulae.items()}
        for row in result["rows"]:
            for label, kind, formula in suites():
                values = row["reference397"] if kind == "reference" else row["by_roster"][label][kind]
                for sign in (0, 1):
                    entry = values[str(sign)]
                    if not entry["sat"]:
                        fixed = case.assumptions(row["word"], row["licensed_sign"], kind, sign)
                        old.require(entry["unsat"] == {"formula": formula, "assumptions": fixed}
                                    and not solvers[formula].solve(assumptions=fixed),
                                    "The negative receipt has different pins or an independent completion")
                        checked += 1
    return checked


def calibrate():
    """Check old and fresh operands on unrelated held rosters."""
    old = predecessor()
    started = perf_counter()
    base = [(x, x + 1, x + 2) for x in range(0, 27, 3)]
    pre = base + [(0, 1, x) for x in range(27, HOLDER + 1)] + [(1, 4, 30), (0, 27, HOLDER)]
    reference = pre + [REMOVED]
    target = sum(1 << x for x in range(1, 27, 3))
    signed = {target: 1, target ^ old.ORIGINAL_MASK: 0}
    events = []
    for ports in ((27, 28), (27, HOLDER + 1)):
        for redundant_source in (False, True):
            before = reference + ([(0, 3, HOLDER)] if redundant_source else [])
            after = before + [old.knot((HOLDER, *ports))]
            omitted = [law for law in after if law != REMOVED]
            observed = analyze(reference, before, after, omitted, signed, ports)
            fresh = ports[-1] == HOLDER + 1
            old.require(observed["counts"]["released"] == (0 if redundant_source else 2)
                        and observed["counts"]["physical_inputs_erased_at_use"] == 0
                        and observed["fresh_pre_use_port"] == (HOLDER + 1 if fresh else None),
                        "The unrelated static calibration has a different outcome")
            if fresh:
                for row in observed["rows"]:
                    witness = row["by_roster"]["before"]["equal"][str(row["licensed_sign"])]
                    old.require(int(witness["actual_hex"], 16).bit_length() <= HOLDER + 1
                                and witness["free_pre_port"] == {"name": HOLDER + 1, "value": row["licensed_sign"]},
                                "The fresh-port fixture mixed its free value into the held state")
            events.append({"fresh": fresh, "released": observed["counts"]["released"],
                           "negatives_replayed": replay_unsat(reference, before, after, omitted, observed, ports)})
    return {"fixtures": events, "seconds": round(perf_counter() - started, 6)}


if __name__ == "__main__":
    print(json.dumps(calibrate(), indent=2))
