"""Extract small independent whole-stage refusal proofs for the three fully signed cases."""

from itertools import product
from pathlib import Path

from pysat.solvers import Glucose3

from referee395 import FRESH, HERE, c, digest, held, require, save, source


RELEASE = "3384e9f149fd23154f33f60bbdaf0c6379e8f6f1"
RECEIPT = "artifacts/GROWN-RECURSION-20261205-001E/GROWN-RECURSION-20261205-001E-E001_twostep/repair.json.gz"


def local_refusal(old, before, law, triple, sign):
    stage = before + (law,)
    pins = held(triple, sign)
    first_selector = FRESH + 2
    active = tuple(range(first_selector, first_selector + len(stage)))
    formula = [[-s, *part] for s, k in zip(active, stage, strict=True) for part in c.clauses((k,))]
    with Glucose3(bootstrap_with=formula) as sat:
        require(sat.solve(assumptions=list(active[:-1]) + pins), "The cited word was already lost before the receiving law")
        require(not sat.solve(assumptions=list(active) + pins), "The cited missing word is present")
        necessary = set(sat.get_core()) & set(active)
        for candidate in sorted(necessary):
            if not sat.solve(assumptions=sorted(necessary - {candidate}) + pins):
                necessary.remove(candidate)
    laws = tuple(stage[s - first_selector] for s in sorted(necessary))
    require(law in laws and sum(k not in old for k in laws) in (1, 2), "The explanation does not use the receiving law in the fixed stage")

    assigned = dict(zip(triple, map(int, sign), strict=True))
    free = sorted({v for k in laws for v in k} - assigned.keys())

    def witnesses(retained):
        for bits in product((0, 1), repeat=len(free)):
            values = assigned | dict(zip(free, bits, strict=True))
            if all(len({values[v] for v in k}) > 1 for k in retained):
                return values
        return None

    require(witnesses(laws) is None and len(set(sign)) == 2, "The small set does not prove a missing required mixed word")
    removals = {str(k): witnesses(laws[:i] + laws[i + 1:]) for i, k in enumerate(laws)}
    require(all(removals.values()), "The small set has an unnecessary law")
    return {"mixed_word": {"triple": triple, "word": sign}, "ordered_subset": laws,
            "original_stage_knots": [k for k in laws if k in old], "witness_after_removing_each": removals,
            "attempted_stage_sha256": digest(stage)}


def check():
    start = source()["stage"]
    result, reference = c.read_at(RELEASE, RECEIPT)
    cases = []
    for rank, branch in enumerate(result["donors"], 1):
        first = tuple(branch["introduction"]["first_law"])
        before = start + (first,)
        for row in branch.get("closure", {}).get("exact", ()):
            law = tuple(row["knot"])
            for panel in row["panels"]:
                if not panel["raw_strongest"]:
                    continue
                for pay in row["spells"]:
                    gate = pay["arms"]["physical"]["gate"]
                    proof = local_refusal(start, before, law, tuple(gate["missing_triple"]), gate["missing_word"])
                    require(digest(before + (law,)) == gate["ordered_stage_sha256"], "The local refusal changes the issued attempted stage")
                    cases.append({"rank": rank, "first": first, "law": law, "payer": pay["payer"], "holder": panel["holder"],
                                  "signs": panel["words"], "sibling_originals_per_sign": [row["sibling_originals"] for row in panel["signed"].values()],
                                  "proof": proof})
    require(len(cases) == 3, "The issued negative does not contain exactly three fully signed refusals")
    path = save("refusal_certificates", {"source": reference, "case_proofs": cases, "new_random_draws": 0}, {})
    return Path(path).name, [(row["rank"], row["law"], row["proof"]["ordered_subset"]) for row in cases]


if __name__ == "__main__":
    print(check())
