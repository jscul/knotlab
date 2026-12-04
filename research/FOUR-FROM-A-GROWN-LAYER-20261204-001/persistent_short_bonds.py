"""Find early short bonds that remain valid until the selected binding."""

from itertools import combinations
import json
from pathlib import Path

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FAMILY = HERE.name + "-E001_independent_start"
DATA = ROOT / "artifacts" / HERE.name / FAMILY


def main():
    selection = json.loads((DATA / "growth" / "selection.json").read_text())
    base = selection["base"]
    laws = selection["pre_use_stage"]
    if base + selection["births"][:selection["use"] - 1] != laws:
        raise ValueError("wrong pre-use stage")
    holder = selection["holder"]
    occurrences = [(max(0, i - len(base) + 1), tuple(sorted(t))) for i, t in enumerate(laws)]
    written = {t for birth, t in occurrences}
    holder_laws = [(b, t) for b, t in occurrences if holder in t]
    clauses = []
    for t in laws:
        lits = [x + 1 for x in t]
        clauses.extend((lits, [-x for x in lits]))
    best = {}
    with Minisat22(bootstrap_with=clauses) as solver:
        for m in sorted({v for t in base for v in t}):
            offers = []
            for b, left in holder_laws:
                if m in left:
                    offers.append((b, left, (left,)))
                for c, right in occurrences:
                    if m not in right or holder in right or m in left:
                        continue
                    intersection = set(left).intersection(right)
                    if len(intersection) != 1:
                        continue
                    outside = tuple(sorted(set(left).symmetric_difference(right)))
                    if len(outside) == 4 and not any(u in written for u in combinations(outside,3)):
                        offers.append((max(b, c), outside, (left,right)))
            if not offers:
                continue
            b, scope, source = min(offers)
            # Certify the final allowed words, hence the full erasure projections,
            # on the actual full roster without assuming that the gate was faithful.
            allowed = []
            for i in range(1 << len(scope)):
                w = format(i, f"0{len(scope)}b")
                pins = [v + 1 if bit == "1" else -(v + 1) for v, bit in zip(scope,w)]
                if solver.solve(assumptions=pins):
                    allowed.append(w)
            assert 0 < len(allowed) < 1 << len(scope)
            for k in range(len(scope)):
                assert len({w[:k] + w[k+1:] for w in allowed}) == 1 << (len(scope) - 1)
            best[m] = {"from_birth": b, "support": scope, "sufficient_laws": source, "allowed_final": allowed}
    exclusions = []
    for i,t in enumerate(base):
        candidates = [(best[m]["from_birth"],m) for m in t if m in best]
        if candidates:
            time, member = min(candidates)
            exclusions.append({"starting_index": i, "from_birth": time, "member": member})
    result = {"holder": holder, "through_pre_use_birth": selection["use"] - 1, "short_bonds_by_member": best,
              "short_bond_excludes_four_by_starting_knot": exclusions,
              "all_knots_excluded_from": max(x["from_birth"] for x in exclusions) if len(exclusions)==len(base) else None,
              "all_members_within_three_from": max(v["from_birth"] for v in best.values()) if len(best)==27 else None,
              "reason": "The one or two earlier NAE laws already exclude a word. At the end of this interval every erasure of their external support is full. Adding constraints only removes allowed words, so this same short support is a bond at every intermediate prefix. The sufficient dates are upper bounds on when a shorter bond first appeared."}
    (HERE / "persistent_short_bonds.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:result[k] for k in ("all_knots_excluded_from","all_members_within_three_from")}))


if __name__ == "__main__":
    main()
