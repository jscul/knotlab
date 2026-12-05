"""Compare exact-input partner and joint returns after omitting birth 397."""

from contextlib import ExitStack
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Cadical195, MinisatGH


ROOT = Path(__file__).resolve().parents[4]
PREDECESSOR = ROOT / (
    "experiments/FIRST-USE-157-20261204-001/"
    "FIRST-USE-157-20261204-001-E001_first_later_use/replay/omit_397.py"
)
PREDECESSOR_SHA256 = "99b7c1db327f673222c9fd75daf94b8075e3ffc0b98579a7605988975f0d38fe"
SOURCE_BIRTH = 397


@cache
def predecessor():
    if sha256(PREDECESSOR.read_bytes()).hexdigest() != PREDECESSOR_SHA256:
        raise ValueError("The frozen holder-157 omission helper has changed")
    spec = spec_from_file_location("carry_157_earlier_omission", PREDECESSOR)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def comparison(base, births, age, ports):
    prior = predecessor()
    old = prior.predecessor()
    start, grown = old.roster(base), old.roster(births)
    ports = tuple(ports)
    old.require(type(age) is int and SOURCE_BIRTH < age == len(grown)
                and len(ports) == 2 and tuple(sorted(ports)) == ports
                and {x for law in start for x in law} == set(old.ORIGINAL)
                and grown[-1] == old.knot((prior.HOLDER, *ports)),
                "Expected the original base, full chronology, and sorted ports of the given later use")
    return prior.Comparison(start + grown[:SOURCE_BIRTH], start + grown[:-1], start + grown,
                            start + grown[:SOURCE_BIRTH - 1] + grown[SOURCE_BIRTH:], ports)


def parse_reads(case, reads):
    prior = predecessor()
    old = prior.predecessor()
    rows = {}
    license_by_word = {}
    for item in reads:
        word, licensed, partner, lost = (item[key] for key in ("original", "sign_157", "partner", "lost_value"))
        if isinstance(word, str):
            word = int(word, 16 if word.lower().startswith("0x") else 10)
        old.require(type(word) is int and 0 <= word <= old.ORIGINAL_MASK and type(licensed) is int
                    and licensed in (0, 1) and type(lost) is int and lost == licensed,
                    "A lost value must equal the licensed sign on a complete original word")
        old.require(type(partner) is int and len(old.ORIGINAL) <= partner < case.pre_width
                    and partner in case.ports and case.fresh is None,
                    "A genuine partner loss requires an already-held grown partner and two held operands")
        old.require((word, partner) not in rows and license_by_word.get(word, licensed) == licensed,
                    "A marginal read repeats a key or gives conflicting reference signs")
        rows[word, partner] = (licensed, lost)
        license_by_word[word] = licensed
    signed = old.inputs(license_by_word)
    for (word, partner), (licensed, lost) in rows.items():
        old.require(rows.get((word ^ old.ORIGINAL_MASK, partner)) == (1 - licensed, 1 - lost),
                    "Each partner needs its literal complementary loss")
    return [(word, licensed, partner, lost) for (word, partner), (licensed, lost) in sorted(rows.items())], signed


def released_state(actual, licensed, mask):
    prior = predecessor()
    old = prior.predecessor()
    values = [(actual >> x) & 1 for x in prior.REMOVED]
    old.require(values == [1 - licensed] * 3 and (actual & mask) in (0, mask),
                "A returned state must violate birth 397 with 21, 30 and 157 all opposite to the license")
    return values


def marginal_pins(case, word, partner, other, value, physical_sign, other_value):
    prior = predecessor()
    old = prior.predecessor()
    fixed = old.originals(word) + [old.literal(case.actual[partner], value)]
    if physical_sign is not None:
        fixed.append(old.literal(case.actual[prior.HOLDER], physical_sign))
    if other_value is not None:
        fixed.append(old.literal(case.actual[other], other_value))
    return fixed


def read_marginal(case, solvers, word, licensed, partner, lost, joint):
    prior = predecessor()
    old = prior.predecessor()
    other, = set(case.ports) - {partner}
    tested = []
    flags = {}

    def probe(roster, value, physical_sign=None, other_value=None):
        formula = roster + ":raw"
        fixed = marginal_pins(case, word, partner, other, value, physical_sign, other_value)

        def witness(model):
            physical = int(case.actual[prior.HOLDER] in model)
            actual = old.state(model, case.actual, word, prior.HOLDER, physical, case.stage_masks[roster])
            companion = (actual >> other) & 1
            old.require((actual >> partner) & 1 == value and (physical_sign is None or physical_sign == physical)
                        and (other_value is None or other_value == companion), "Marginal witness disagrees with its pins")
            output = {"actual_hex": hex(actual), "physical_holder": physical, "other_partner_value": companion}
            if roster == "omitted_after" and value == lost:
                output["violated_source_values"] = released_state(actual, licensed, case.removed_mask)
            return output

        result = old.query(solvers[formula], formula, fixed, witness)
        tested.append({"roster": roster, "partner_value": value, "physical_holder_pin": physical_sign,
                       "other_partner_pin": other_value, **result})
        return result

    for roster in prior.ROSTERS:
        raw = {value: probe(roster, value) for value in (0, 1)}
        signed = {sign: {value: probe(roster, value, physical_sign=sign) for value in (0, 1)} for sign in (0, 1)}
        old.require(all(raw[value]["sat"] == any(signed[sign][value]["sat"] for sign in (0, 1)) for value in (0, 1)),
                    "A literal marginal differs from the union of its physical signs")
        flags[roster] = {"partner_values": [value for value in (0, 1) if raw[value]["sat"]],
                         "by_physical_holder": {str(sign): [v for v in (0, 1) if signed[sign][v]["sat"]]
                                                for sign in (0, 1)}}
        if roster == "omitted_after":
            returned = raw[lost]
    old.require(flags["before"]["partner_values"] == [0, 1] and flags["after"]["partner_values"] == [1 - lost],
                "The supplied marginal was not genuinely reduced from two values to one")
    other_values = [value for value in (0, 1) if probe("omitted_after", lost, other_value=value)["sat"]]
    old.require(bool(other_values) == returned["sat"] and (licensed in other_values) == joint["released"],
                "The marginal and exact joint route disagree about the other partner")
    return {
        "original": word, "original_hex": f"0x{word:07x}", "sign_157": licensed, "partner": partner,
        "lost_value": lost, "other_partner": other, "by_roster": flags,
        "lost_partner_value_returned": returned["sat"],
        "other_partner_values_when_lost_value_returns": other_values,
        "other_partner_can_equal_license": licensed in other_values,
        "other_partner_in_return_witness": returned.get("other_partner_value"),
        "physical_holder_signs_on_return": [s for s in (0, 1) if lost in flags["omitted_after"]["by_physical_holder"][str(s)]],
        "full_equal_tuple_returned": joint["released"], "queries": tested,
    }


def replay_result(case, record):
    prior = predecessor()
    old = prior.predecessor()
    old.require(record["formula_sha256"] == {name: old.digest(formula) for name, formula in case.formulae.items()},
                "The replay received different roster formulas")

    def state_pins(variables, value):
        bits = int(value, 16)
        old.require(bits >= 0 and bits.bit_length() <= len(variables), "The state uses undeclared names")
        return [old.literal(lit, (bits >> x) & 1) for x, lit in enumerate(variables)]

    positives = negatives = 0
    with ExitStack() as stack:
        solvers = {key: stack.enter_context(Cadical195(bootstrap_with=formula))
                   for key, formula in case.formulae.items()}

        def check(formula, assumptions, evidence, fixed_state):
            nonlocal positives, negatives
            solver = solvers[formula]
            if evidence["sat"]:
                old.require(solver.solve(assumptions=assumptions + fixed_state),
                            "Independent replay rejected a saved complete state")
                positives += 1
            else:
                old.require(evidence["unsat"] == {"formula": formula, "assumptions": assumptions}
                            and not solver.solve(assumptions=assumptions),
                            "Independent replay found a state or different pins for an exclusion")
                negatives += 1

        for row in record["joint_rows"]:
            for label, kind, formula in prior.suites():
                group = row["reference397"] if kind == "reference" else row["by_roster"][label][kind]
                for sign in (0, 1):
                    evidence = group[str(sign)]
                    explicit = []
                    if evidence["sat"] and kind == "reference":
                        explicit = state_pins(case.reference, evidence["reference_hex"])
                    elif evidence["sat"]:
                        actual_names = case.actual[:case.pre_width] if label == "before" and kind == "raw" else case.actual
                        explicit = state_pins(actual_names, evidence.get("actual_extended_hex", evidence["actual_hex"]))
                        if kind == "equal":
                            explicit += state_pins(case.copy, evidence["reference_hex"])
                    check(formula, case.assumptions(row["word"], row["licensed_sign"], kind, sign), evidence, explicit)
        for row in record["rows"]:
            for evidence in row["queries"]:
                formula = evidence["roster"] + ":raw"
                pins = marginal_pins(case, row["original"], row["partner"], row["other_partner"], evidence["partner_value"],
                                     evidence["physical_holder_pin"], evidence["other_partner_pin"])
                explicit = state_pins(case.actual, evidence["actual_hex"]) if evidence["sat"] else []
                check(formula, pins, evidence, explicit)
    return {"backend": "CaDiCaL 1.9.5", "positive_full_states_replayed": positives, "negative_assumptions_replayed": negatives}


def checked_complements(joint, rows):
    prior = predecessor()
    old = prior.predecessor()
    keyed = {row["word"]: row for row in joint}
    marginal = {(row["original"], row["partner"]): row for row in rows}
    for row in joint:
        mirror = keyed[row["word"] ^ old.ORIGINAL_MASK]
        for label in prior.ROSTERS:
            for kind in ("raw", "equal"):
                old.require(all(row["by_roster"][label][kind][str(sign)]["sat"] ==
                                mirror["by_roster"][label][kind][str(1 - sign)]["sat"] for sign in (0, 1)),
                            "Literal joint complement queries disagree")

    def key(query, flip=False):
        def bit(name):
            value = query[name]
            return (1 - value if flip else value) if value is not None else None
        return query["roster"], bit("partner_value"), bit("physical_holder_pin"), bit("other_partner_pin")

    for row in rows:
        mirror = marginal[row["original"] ^ old.ORIGINAL_MASK, row["partner"]]
        old.require({key(item, True): item["sat"] for item in row["queries"]} ==
                    {key(item): item["sat"] for item in mirror["queries"]},
                    "Literal marginal complement queries disagree")


def run(case, age, reads, signed):
    prior = predecessor()
    old = prior.predecessor()
    with ExitStack() as stack:
        solvers = {key: stack.enter_context(MinisatGH(bootstrap_with=formula))
                   for key, formula in case.formulae.items()}
        joint = {}
        for word, licensed in signed:
            old.require((word >> 21) & 1 == 1 - licensed, "Original 21 must oppose its intact reading of 157")
            row = prior.read_word(case, solvers, word, licensed)
            if row["released"]:
                for evidence in row["by_roster"]["omitted_after"]["equal"].values():
                    if evidence["sat"]:
                        evidence["violated_source_values"] = released_state(
                            int(evidence["actual_hex"], 16), licensed, case.removed_mask)
            joint[word] = row
        rows = [read_marginal(case, solvers, word, licensed, partner, lost, joint[word])
                for word, licensed, partner, lost in reads]
    joint_rows = list(joint.values())
    checked_complements(joint_rows, rows)
    result = {
        "use_birth": age, "holder": prior.HOLDER, "ports": list(case.ports), "omitted_birth": SOURCE_BIRTH,
        "omitted_knot": list(prior.REMOVED), "fresh_pre_use_port": case.fresh,
        "stage_sha256": case.stage_digests, "formula_sha256": {key: old.digest(value) for key, value in case.formulae.items()},
        "joint_rows": joint_rows, "rows": rows, "literal_complements_checked": True,
        "counts": {"marginal_reads": len(rows), "returned_marginals": sum(row["lost_partner_value_returned"] for row in rows),
                   "returned_marginals_with_full_equal": sum(row["full_equal_tuple_returned"] for row in rows),
                   "marginal_only_returns": sum(row["lost_partner_value_returned"] and not row["full_equal_tuple_returned"] for row in rows),
                   "original_inputs_with_joint_loss": len(joint_rows), "returned_joint_inputs": sum(row["released"] for row in joint_rows),
                   "physical_inputs_erased_at_use": sum(row["input_erased_at_use"] for row in joint_rows)},
    }
    result["independent_replay"] = replay_result(case, result)
    return result


def test(base, births, age, ports, reads):
    """Test supplied genuine non-original old-partner losses at this one use."""
    case = comparison(base, births, age, ports)
    rows, signed = parse_reads(case, reads)
    return run(case, age, rows, signed)


def test_joint(base, births, age, ports, overlap_signs):
    """Read only exact-input equal losses, including at a use with a fresh port."""
    case = comparison(base, births, age, ports)
    return run(case, age, (), predecessor().predecessor().inputs(overlap_signs))


def replay(base, births, age, ports, result):
    return replay_result(comparison(base, births, age, ports), result)


def calibrate():
    """Exercise full returns, marginal-only returns, and a separate fresh port."""
    prior = predecessor()
    old = prior.predecessor()
    started = perf_counter()
    base = [(x, x + 1, x + 2) for x in range(0, 27, 3)]
    root = [(0, 1, x) for x in range(27, prior.HOLDER + 2)] + [(1, 4, 30), (0, 27, prior.HOLDER)]
    anchor = sum(1 << x for x in range(1, 27, 3))
    licensed = {anchor: 1, anchor ^ old.ORIGINAL_MASK: 0}
    reads = [{"original": word, "sign_157": sign, "partner": 27, "lost_value": sign}
             for word, sign in licensed.items()]
    input_fill = [law for law in combinations(old.ORIGINAL, 3) if law not in base
                  and len({(anchor >> x) & 1 for x in law}) == 2]
    cases = []
    for force, expect_marginal, expect_equal in (
            ([(0, 3, 28)], 2, 2),
            ([(0, prior.HOLDER, 158), (1, prior.HOLDER, 158), (0, 28, 158), (1, 28, 158)], 2, 0),
            ([(0, 3, 28), (0, 3, prior.HOLDER)], 0, 0)):
        pre = root + list(map(old.knot, force))
        births = pre + input_fill[:SOURCE_BIRTH - 1 - len(pre)] + [prior.REMOVED, (27, 28, prior.HOLDER)]
        result = test(base, births, len(births), (27, 28), reads)
        old.require(result["counts"]["returned_marginals"] == expect_marginal
                    and result["counts"]["returned_joint_inputs"] == expect_equal, "The unrelated marginal fixture differs")
        cases.append({"marginal": expect_marginal, "joint": expect_equal, **result["independent_replay"]})
    births = root + input_fill[:SOURCE_BIRTH - 1 - len(root)] + [prior.REMOVED, (27, prior.HOLDER, 159)]
    fresh = test_joint(base, births, len(births), (27, 159), licensed)
    old.require(fresh["fresh_pre_use_port"] == 159 and fresh["counts"]["returned_joint_inputs"] == 2,
                "The unrelated fresh-port joint fixture differs")
    cases.append({"fresh_joint": 2, **fresh["independent_replay"]})
    return {"fixtures": cases, "seconds": round(perf_counter() - started, 6)}


if __name__ == "__main__":
    print(json.dumps(calibrate(), indent=2))
