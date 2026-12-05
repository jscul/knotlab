"""Joint projections of an actual holder and its independently read value."""

from functools import cache
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter

from pysat.solvers import MinisatGH


ROOT = Path(__file__).resolve().parents[4]
ORIGINAL = tuple(range(27))
ORIGINAL_MASK = (1 << len(ORIGINAL)) - 1
THREE_WORDS = tuple("".join(word) for word in product("01", repeat=3))
MIXED = THREE_WORDS[1:-1]
EQUAL = {"000", "111"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def knot(row):
    values = tuple(row)
    require(len(values) == 3 and all(type(x) is int and x >= 0 for x in values) and len(set(values)) == 3,
            f"Invalid three-name law {values!r}")
    return tuple(sorted(values))


def roster(stage):
    laws = tuple(map(knot, stage))
    names = {x for law in laws for x in law}
    require(len(laws) == len(set(laws)) and names == set(range(len(names))) and set(ORIGINAL) <= names,
            "Expected distinct laws on contiguous names including the 27 originals")
    return laws, len(names)


def law_digest(laws):
    return sha256(json.dumps(laws, separators=(",", ":")).encode("ascii")).hexdigest()


def clauses(laws, names):
    for law in laws:
        row = [names[x] for x in law]
        yield row
        yield [-x for x in row]


def law_masks(laws):
    return [sum(1 << x for x in law) for law in laws]


def pins(variables, word):
    return [lit if bit == "1" else -lit for lit, bit in zip(variables, word)]


def word_at(state, names):
    return "".join(str((state >> name) & 1) for name in names)


def decode(model, names, assigned):
    require(all(x in assigned for x in names), "The model does not assign every declared distinction")
    return sum(1 << name for name, literal in enumerate(names) if literal in model)


def respects(state, masks):
    return all((state & law) not in (0, law) for law in masks)


def projection(words):
    ordered = sorted(set(words))
    return {"words": ordered, "mask": sum(1 << int(word, 2) for word in ordered)}


def exact_table(solver, fixed, variables, witness, detail):
    possible, missing, states = [], [], {}
    for word in map("".join, product("01", repeat=len(variables))):
        if solver.solve(assumptions=fixed + pins(variables, word)):
            possible.append(word)
            model = solver.get_model()
            checked = witness({x for x in model if x > 0}, {abs(x) for x in model}, word)
            if detail:
                states[word] = checked
        else:
            missing.append(word)
    output = {**projection(possible), "unsat_words": missing,
              "sat_queries": len(possible), "unsat_queries": len(missing)}
    if detail:
        output["states_by_word"] = states
    return output


def projected_roles(joint):
    return {"joint": joint, "raw": projection(word[0] + word[2:] for word in joint["words"]),
            "substituted": projection(word[1:] for word in joint["words"])}


def joint_witness(actual, copied, actual_masks, reference_masks, holder, ports, support, target, held_width):
    joined = (holder, *ports)

    def check(positive, assigned, word):
        real = decode(positive, actual, assigned)
        reference = decode(positive, copied, assigned)
        require(word_at(real, support) == word_at(reference, support) == word_at(target, support)
                and word_at(real, joined) == word[0] + word[2:]
                and word_at(reference, (holder,)) == word[1]
                and respects(real, actual_masks) and respects(reference, reference_masks),
                "A joint state violates its raw laws, shared assignment, or claimed four-place word")
        result = {"actual_hex": hex(real & ((1 << held_width) - 1)), "reference_hex": hex(reference)}
        if held_width < len(actual):
            result.update(actual_extended_hex=hex(real), free_actual_port={"name": held_width, "value": real >> held_width})
        return result

    return check


def raw_witness(actual, masks, names, held_width):
    def check(positive, assigned, word):
        state = decode(positive, actual, assigned)
        require(word_at(state, names) == word and respects(state, masks), "An unconditional raw witness is invalid")
        result = {"actual_hex": hex(state & ((1 << held_width) - 1))}
        if held_width < len(actual):
            result.update(actual_extended_hex=hex(state), free_actual_port={"name": held_width, "value": state >> held_width})
        return result

    return check


@cache
def canonical_result(allowed):
    names = ("A", "B", "c")
    cnf = "; ".join(" ".join(name if bit == "0" else "-" + name for bit, name in zip(word, names))
                    for word in THREE_WORDS if word not in allowed)
    result = subprocess.run(
        [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf,
         "--loops", "A", "B", "--contact", "c", "--erasure", "forgetting", "--json"],
        cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "tools")},
        text=True, capture_output=True, check=True,
    )
    report = json.loads(result.stdout)
    require(tuple(report["allowed"]) == allowed and report["is_knot"],
            "The canonical test disagrees with the projected binding")
    return cnf, result.stdout


def analyze(reference_stage, actual_pre_stage, actual_post_stage, support, targets, holder=30,
            ports=(44, 74), *, detail=True):
    """Read each target's restriction to the same shared original support."""
    reference, reference_width = roster(reference_stage)
    pre, pre_width = roster(actual_pre_stage)
    post, width = roster(actual_post_stage)
    ports = tuple(ports)
    require(len(ports) == 2 and type(holder) is int and len(ORIGINAL) <= holder < min(reference_width, pre_width),
            "Expected a grown holder in both pre-stage rosters and two actual ports")
    joined = (holder, *ports)
    added = knot(joined)
    require(added not in set(pre) and len(post) == len(pre) + 1 and set(post) == {*pre, added}
            and width - pre_width in (0, 1), "The actual post stage must add exactly the joining law")
    selected = tuple(support)
    require(all(type(x) is int and x in ORIGINAL for x in selected) and len(set(selected)) == len(selected),
            "The shared support must contain distinct original names")
    selected = tuple(sorted(selected))
    inputs = tuple(int(x, 16) if isinstance(x, str) else x for x in targets)
    require(len(inputs) == 2 and all(type(x) is int and 0 <= x <= ORIGINAL_MASK for x in inputs)
            and inputs[0] ^ inputs[1] == ORIGINAL_MASK, "Expected two complementary complete original input words")

    actual = tuple(range(1, width + 1))
    share = set(selected)
    copied = tuple(actual[x] if x in share else width + x + 1 for x in range(reference_width))
    joint_variables = (actual[holder], copied[holder], *(actual[x] for x in ports))
    actual_variables = tuple(actual[x] for x in joined)
    reference_clauses = list(clauses(reference, copied))
    reference_masks = law_masks(reference)
    # Allocate all actual positions even if one port first exists at the join.
    pre_clauses = [*clauses(pre, actual), [width + reference_width + 1]]
    post_clauses = pre_clauses + list(clauses((added,), actual))
    before_masks, after_masks = law_masks(pre), law_masks(post)
    bins = []
    with (MinisatGH(bootstrap_with=pre_clauses + reference_clauses) as before,
          MinisatGH(bootstrap_with=post_clauses + reference_clauses) as after):
        for target in inputs:
            support_word = word_at(target, selected)
            fixed = pins([actual[x] for x in selected], support_word)
            row = {"target_hex": f"0x{target:07x}", "support_word": support_word}
            for label, solver, masks, held_width in (("before", before, before_masks, pre_width),
                                                     ("after", after, after_masks, width)):
                witness = joint_witness(actual, copied, masks, reference_masks, holder, ports,
                                        selected, target, held_width)
                row[label] = projected_roles(exact_table(solver, fixed, joint_variables, witness, detail))
            expected = [word for word in row["before"]["joint"]["words"] if word[0] + word[2:] not in EQUAL]
            require(row["after"]["joint"]["words"] == expected,
                    "The post projection differs from imposing not-all-equal on precisely the actual triple")
            bins.append(row)

    flip = str.maketrans("01", "10")
    for phase in ("before", "after"):
        left, right = (row[phase]["joint"]["words"] for row in bins)
        require({word.translate(flip) for word in left} == set(right),
                "The two fixed-support bins disagree under global complementation")
    pooled = {phase: projected_roles(projection(word for row in bins for word in row[phase]["joint"]["words"]))
              for phase in ("before", "after")}
    binding = (tuple(pooled["before"]["substituted"]["words"]) == THREE_WORDS
               and tuple(pooled["after"]["substituted"]["words"]) == MIXED)
    raw_8_to_6 = (tuple(pooled["before"]["raw"]["words"]) == THREE_WORDS
                  and tuple(pooled["after"]["raw"]["words"]) == MIXED)
    canon = None
    if binding:
        cnf, report = canonical_result(tuple(pooled["after"]["substituted"]["words"]))
        canon = {"cnf_for_projected_words": cnf, **json.loads(report)}

    unconditioned = {}
    for label, formula, masks, held_width in (("before", pre_clauses, before_masks, pre_width),
                                               ("after", post_clauses, after_masks, width)):
        with MinisatGH(bootstrap_with=formula) as solver:
            unconditioned[label] = exact_table(solver, [], actual_variables,
                                               raw_witness(actual, masks, joined, held_width), detail)
    require(unconditioned["after"]["words"] == [word for word in unconditioned["before"]["words"] if word not in EQUAL],
            "The unconditional projection disagrees with the newly imposed actual law")
    return {
        "holder": holder, "ports": list(ports), "support": list(selected), "joining": list(joined),
        "joint_word_order": ["actual_holder", "copied_holder", "actual_port0", "actual_port1"],
        "stage_sha256": {"reference": law_digest(reference), "before": law_digest(pre), "after": law_digest(post)},
        "state_name_counts": {"reference": reference_width, "actual_before": pre_width, "actual_after": width},
        "pre_actual_free_port": pre_width if pre_width < width else None,
        "bins": bins, "pooled": pooled, "raw_8_to_6": raw_8_to_6, "binding": binding,
        "canonical_knot": canon, "unconditioned_raw": unconditioned,
        "checks": {"complement_symmetry": True, "only_equal_actual_words_removed": True,
                   "all_satisfying_state_certificates_verified": True},
    }


def calibrate():
    """Exercise the exact projections on two unrelated synthetic relations."""
    started = perf_counter()
    originals = [(x, x + 1, x + 2) for x in range(0, 27, 3)]
    ref = originals + [(0, 1, 27), (0, 2, 27), (1, 2, 27)]
    targets = (6, ORIGINAL_MASK ^ 6)
    join = (27, 28, 29)
    matching = ref + [(3, 4, 28), (3, 4, 29)]
    found = analyze(ref, matching, matching + [join], (0, 1, 2), targets, holder=27, ports=(28, 29))
    require(found["binding"] and found["canonical_knot"]["is_knot"]
            and found["pooled"]["before"]["joint"]["words"] == ["0000", "0001", "0010", "0011", "1100", "1101", "1110", "1111"],
            "The matched synthetic holder did not reproduce the expected joint words")

    independent = originals + [(3, 4, 27), (3, 4, 28)]
    different = analyze(ref, independent, independent + [join], (0, 1, 2), targets, holder=27, ports=(28, 29))
    require(different["raw_8_to_6"] and not different["binding"] and different["pre_actual_free_port"] == 29
            and len(different["pooled"]["before"]["joint"]["words"]) == 16
            and tuple(different["pooled"]["after"]["substituted"]["words"]) == THREE_WORDS,
            "The independent-holder synthetic case was narrowed or turned into a binding")
    return {"calibrated": ["matched_holder", "independent_holder_with_a_fresh_port"],
            "seconds": round(perf_counter() - started, 6)}


if __name__ == "__main__":
    print(json.dumps(calibrate(), indent=2))
