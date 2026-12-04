"""Check why the same two additional raw determinations appear together."""

from collections import Counter
import json
from pathlib import Path
import sys

from pysat.solvers import MinisatGH


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FAMILY = HERE.name + "-E001_conditioned_pairs"
sys.path.insert(0, str(ROOT / "experiments" / HERE.name / FAMILY))
import job


PAIRS = ((8, 53), (37, 84), (19, 37), (19, 84))
TARGET = 92


def check_ambiguous_inputs(laws, width):
    """An input is ambiguous exactly when its two opposite-output copies coexist."""
    copy_name = [v if v < TARGET else v + width for v in range(width)]
    other = tuple(tuple(copy_name[v] for v in t) for t in laws)
    flags = []
    with MinisatGH(bootstrap_with=list(job.clauses(laws + other))) as solver:
        solver.add_clause([-TARGET - 1])
        solver.add_clause([copy_name[TARGET] + 1])
        if not solver.solve():
            raise ValueError("There were no ambiguous input words to classify")
        for a, b in PAIRS:
            # Both orientations are checked, without relying on complement symmetry.
            differ = [solver.solve(assumptions=[a + 1, -b - 1]),
                      solver.solve(assumptions=[-a - 1, b + 1])]
            flags.append(not any(differ))
    return flags


def main():
    original = job.source()
    base = original["original"]
    width = original["width"]
    firsts = original["firsts"]
    before = check_ambiguous_inputs(base, width)
    counts = Counter()
    where_joined = []
    for i, first in enumerate(firsts):
        state = base + (first,)
        forced = check_ambiguous_inputs(state, width)
        result = json.loads((job.OUT / "branches" / f"{i:03d}.json").read_text())
        observed = {tuple(x["offer"]) for x in result["determinations"]}
        predicted = {tuple(sorted((a, b, TARGET))) for (a, b), equal in zip(PAIRS, forced) if equal}
        if not (all(forced[:2]) and forced[2] == forced[3] and predicted == observed):
            raise ValueError(f"Equality criterion and full two-state census differ for branch {i}")
        counts[",".join(str(int(x)) for x in forced)] += 1
        if forced[2]:
            where_joined.append(i)
    result = {"earlier_pairs_checked": PAIRS, "before_any_first": before,
              "first_branches": len(firsts), "counts_in_pair_order": counts,
              "branches_where_19_joins_37_and_84": where_joined,
              "scope": "Post hoc explanation for offers containing 92 and two older names. "
                       "The separate complete census checked all other forms too."}
    (HERE / "explanation.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
