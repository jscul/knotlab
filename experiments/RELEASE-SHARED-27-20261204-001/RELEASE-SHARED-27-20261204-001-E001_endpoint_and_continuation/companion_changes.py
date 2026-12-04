"""Find the least number of other names that must change between opposite states on 126."""

import argparse
import json
from functools import lru_cache
from pysat.card import CardEnc, EncType
from pysat.solvers import Glucose4

from original_inputs import HOLDER, OUT, clauses, full_state, original_words, pins_for, sealed, stage_projection, valid


def forced_companions(cnf, width, pins):
    fixed = []
    with Glucose4(bootstrap_with=cnf) as sat:
        for bit in (0, 1):
            assumptions = [*pins, HOLDER + 1 if bit else -HOLDER - 1]
            if not sat.solve(assumptions=assumptions):
                raise ValueError("Both signs on this original input must be possible")
            state = full_state(sat, width)
            signs = {}
            for name in range(27, width):
                if name == HOLDER:
                    continue
                value = (state >> name) & 1
                opposite = -name - 1 if value else name + 1
                if not sat.solve(assumptions=[*assumptions, opposite]):
                    signs[name] = value
            fixed.append(signs)
    return [name for name, bit in fixed[0].items() if fixed[1].get(name) == 1 - bit]


def paired_states(stage, word):
    width = 1 + max(map(max, stage))
    cnf = list(clauses(stage))
    pins = pins_for(word)
    mandatory = forced_companions(cnf, width, pins)

    def second(literal):
        return literal + width if literal > 0 else literal - width

    both = cnf + [[second(lit) for lit in clause] for clause in cnf]
    differences = []
    for name in range(27, width):
        if name == HOLDER:
            continue
        left, right = name + 1, name + 1 + width
        mark = 2 * width + len(differences) + 1
        differences.append(mark)
        # Each actual disagreement forces its mark. A cardinality bound on the marks
        # is therefore a bound on all other names that can differ between the copies.
        both.extend(([-left, right, mark], [left, -right, mark]))
    pins_both = [*pins, *map(second, pins), -HOLDER - 1, second(HOLDER + 1)]
    checks = []
    # Recheck one below the individual lower bound against all names, independently
    # of which names were found mandatory in the separate single-copy calculation.
    for limit in range(max(0, len(mandatory) - 1), len(differences) + 1):
        bound = CardEnc.atmost(lits=differences, bound=limit, top_id=2 * width + len(differences),
                               encoding=EncType.seqcounter)
        with Glucose4(bootstrap_with=both + bound.clauses) as sat:
            possible = sat.solve(assumptions=pins_both)
            checks.append([limit, possible])
            if possible:
                raw = full_state(sat, 2 * width)
                left, right = raw & ((1 << width) - 1), raw >> width
                changed = [i for i in range(width) if i != HOLDER and ((left ^ right) >> i) & 1]
                if (len(changed) != limit or not set(mandatory) <= set(changed)
                        or (left ^ right) & ((1 << 27) - 1)
                        or (left & ((1 << 27) - 1)) != word
                        or (left >> HOLDER) & 1 or not (right >> HOLDER) & 1
                        or not valid(left, stage) or not valid(right, stage)):
                    raise ValueError("The full opposing states failed the claimed bound")
                return {"minimum_other_changes": limit, "always_changed": mandatory,
                        "bound_on_other_changes_and_feasibility": checks, "changed_in_one_minimal_pair": changed,
                        "full_states_with_126_zero_then_one": [hex(left), hex(right)]}
    raise ValueError("No pair of states with opposing holder values")


def changes_in_history(h, word, at_start, at_end):
    """Locate every rise. Restricting a later pair to a prefix cannot add disagreements."""
    mark, end = h["milestone_birth"], h["terminal_birth"]
    known = {mark: at_start, end: at_end}

    @lru_cache(None)
    def minimum(birth):
        if birth in known:
            return known[birth]
        return paired_states(h["base"] + h["births"][:birth], word)["minimum_other_changes"]

    def changes(left, right):
        before, after = minimum(left), minimum(right)
        if before > after:
            raise ValueError("Later paired states cannot lose a difference required on their prefix")
        if before == after:
            return []
        if right - left == 1:
            law = h["births"][right - 1]
            earlier = {i for l in h["base"] + h["births"][:left] for i in l}
            return [{"birth": right, "knot": law, "before": before, "after": after,
                     "names_introduced_here": [i for i in law if i not in earlier]}]
        mid = (left + right) // 2
        return changes(left, mid) + changes(mid, right)

    return changes(mark, end)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("followup_revision")
    args = parser.parse_args()
    h, digest = sealed(OUT / "stream/followup.json", args.followup_revision)
    mark = h["milestone_birth"]
    stage = h["base"] + h["births"][:mark]
    rows, _ = stage_projection(stage, original_words())
    words = sorted(w for w, (mask, solo, _, _) in rows.items() if mask == 3 and not solo)
    output = {"source_sha256": digest, "status": "explanatory analysis on the sealed history",
              "population": "Every original word permitting both signs but no single-name change at the free milestone",
              "measure": "Fewest other names differing between two complete states with original word fixed and 126 opposite",
              "stages": {}}
    for birth in (mark, h["terminal_birth"]):
        laws = h["base"] + h["births"][:birth]
        output["stages"][birth] = {hex(w): paired_states(laws, w) for w in words}
    stages = output["stages"]
    output["all_increases_after_milestone"] = {
        hex(w): changes_in_history(h, w, stages[mark][hex(w)]["minimum_other_changes"],
                                   stages[h["terminal_birth"]][hex(w)]["minimum_other_changes"]) for w in words}
    target = OUT / "inputs/companion_changes.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(output, indent=2) + "\n")
    print({b: {w: r["minimum_other_changes"] for w, r in rows.items()} for b, rows in output["stages"].items()})


if __name__ == "__main__":
    main()
