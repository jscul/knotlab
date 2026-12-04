"""Read the loss of a solo flip and the minimum change on saved case 007."""

from hashlib import sha256
from itertools import product
import json

from pysat.card import CardEnc, EncType
from pysat.solvers import MinisatGH

from referee import (ARTIFACTS, HORIZON, OUTPUT, PARENT_BIRTH, archived_parent, digest,
                     naes, names_of, only_output_can_flip, triples, verify_twin)


CASE = "case-007"


def solo_constraints(knots):
    # Both values of 92 satisfy each incident knot exactly when its other
    # two names differ. All remaining knots keep their original constraints.
    return naes(tuple(tuple(x for x in knot if x != OUTPUT) for knot in knots))


def solo_projection(knots, ports, fixed):
    words = []
    witness = None
    with MinisatGH(bootstrap_with=list(solo_constraints(knots))) as solver:
        for word in map("".join, product("01", repeat=len(ports))):
            pins = [x + 1 if bit == "1" else -x - 1 for x, bit in zip(ports, word)]
            if solver.solve(assumptions=pins):
                words.append(word)
                model = sum(1 << (x - 1) for x in solver.get_model() if x > 0 and x - 1 != OUTPUT)
                witness = verify_twin(knots, fixed, OUTPUT, (model, model | (1 << OUTPUT)))
    return words, witness


def loss_of_solo_flip(base, suffix, fixed):
    if not only_output_can_flip(base, OUTPUT) or only_output_can_flip(base + suffix, OUTPUT):
        raise ValueError("The recorded parent and terminal stage do not bracket the transition")
    lo, hi = 0, len(suffix)
    queries = 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if only_output_can_flip(base + suffix[:mid], OUTPUT):
            lo = mid
        else:
            hi = mid
        queries += 1
    trigger = suffix[hi - 1]
    if OUTPUT in trigger:
        raise ValueError("Expected the observed knot on three names other than 92")
    words, witness = solo_projection(base + suffix[:lo], trigger, fixed)
    if words != ["000", "111"]:
        raise ValueError("The projection did not verify the loss of both remaining words")
    return {"last_solo_flip_prefix": PARENT_BIRTH + lo, "first_blocked_prefix": PARENT_BIRTH + hi,
            "new_knot": trigger, "new_knot_words_under_solo_constraints_before_birth": words,
            "previous_solo_flip_states_hex": witness, "binary_search_queries": queries}


def minimum_endpoint_change(knots, fixed):
    # The exact solo tests rule out zero companions. Test at most one
    # companion in two copies with a common assignment on the older names.
    names = sorted(names_of(knots))
    width = names[-1] + 1
    shared = set(fixed)
    copy = {x: x if x in shared else x + width for x in names}
    cloned = tuple(tuple(copy[x] for x in knot) for knot in knots)
    clauses = list(naes(knots + cloned))
    clauses.extend(((-OUTPUT - 1,), (copy[OUTPUT] + 1,)))
    differences = []
    for x in names:
        if x in shared or x == OUTPUT:
            continue
        a, b = x + 1, copy[x] + 1
        d = 2 * width + 1 + len(differences)
        differences.append(d)
        clauses.extend(((-a, -b, -d), (a, b, -d), (a, -b, d), (-a, b, d)))
    bound = CardEnc.atmost(lits=differences, bound=1, top_id=differences[-1], encoding=EncType.seqcounter)
    with MinisatGH(bootstrap_with=clauses + bound.clauses) as solver:
        if not solver.solve():
            raise ValueError("The saved endpoint has no flip with at most one companion")
        true = {x - 1 for x in solver.get_model() if x > 0}
    left = sum(1 << x for x in names if x in true)
    right = sum(1 << x for x in names if copy[x] in true)
    states = verify_twin(knots, fixed, OUTPUT, (left, right))
    changed = [x for x in names if (left ^ right) & (1 << x)]
    if len(changed) != 2:
        raise ValueError("The cardinality witness disagrees with the exact solo bound")
    companion, = [x for x in changed if x != OUTPUT]
    return {"minimum_other_name_changes": 1, "minimum_changes_including_92": 2,
            "companion_name": companion, "changed_names": changed, "states_hex": states,
            "shared_pre200_word_hex": hex(left & sum(1 << x for x in fixed)),
            "raw_knots_in_each_state_checked": len(knots)}


def main():
    parent = archived_parent()
    raw = (ARTIFACTS / "continuations" / f"{CASE}.json").read_bytes()
    case = json.loads(raw)
    receipt = json.loads((ARTIFACTS / "independent" / f"{CASE}.json").read_text())
    suffix = triples(case["suffix"])
    source_sha = sha256(raw).hexdigest()
    if (case["case"] != CASE or case["parent_sha256"] != parent["parent_sha256"]
            or case["suffix_sha256"] != digest(suffix) or len(suffix) != HORIZON
            or receipt["source_sha256"] != source_sha or receipt["only_92_differs"]):
        raise ValueError("The branch is not the independently verified exceptional roster")

    fixed = parent["fixed_names"]
    transition = loss_of_solo_flip(parent["stage"], suffix, fixed)
    terminal = minimum_endpoint_change(parent["stage"] + suffix, fixed)
    terminal["companion_first_introduced_at"] = next(
        i for i, knot in enumerate(parent["prefix_births"] + suffix, 1) if terminal["companion_name"] in knot
    )
    summary = {"case": CASE, "source_sha256": source_sha, "suffix_sha256": case["suffix_sha256"],
               "terminal_birth": PARENT_BIRTH + HORIZON, "pre200_names_shared": len(fixed),
               "loss_of_solo_flip": transition, "endpoint_minimum": terminal}
    text = json.dumps(summary, indent=2) + "\n"
    (ARTIFACTS / "independent" / "nearest.json").write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
