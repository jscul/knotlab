"""Check every reading on the five named distinctions at the same free birth 77."""

from itertools import combinations, product
import json

from pysat.solvers import Minisat22

from measure import CURRENT, OLD_SEAL, PRIOR, SCIENCE, artifact, clauses, fixed


NAMES = (3, 4, 29, 25, 44)


def words(laws):
    allowed = set()
    with Minisat22(bootstrap_with=clauses(laws)) as solver:
        for row in product("01", repeat=5):
            value = "".join(row)
            if solver.solve(assumptions=fixed(NAMES, value)):
                allowed.add(value)
    return allowed


def main():
    base = artifact(PRIOR, "donors/group-2.json", OLD_SEAL)["base"]
    prefix = artifact(PRIOR, "formation/group-2.json", OLD_SEAL)["births"]
    after_fork = artifact(CURRENT, "streams/stream-6/N.json", SCIENCE)["births"]
    full = base + (prefix + after_fork)[:77]
    b = len(base)
    cuts = {"intact": (), "omit_46": (b + 45,), "omit_24": (b + 23,), "omit_24_and_46": (b + 23, b + 45),
            "omit_starting": (13,), "omit_introducing": (b + 19,)}
    tables = {name: words([law for i, law in enumerate(full) if i not in removed]) for name, removed in cuts.items()}
    before = words(full[:-1])
    assert len(before) == 26 and len(tables["intact"]) == 22
    assert tables["omit_46"] - tables["intact"] == {"01100", "10011"}
    assert tables["omit_starting"] - tables["intact"] == tables["omit_introducing"] - tables["intact"] == {"01001", "10110"}
    panels = []
    for width in range(1, 6):
        for slots in combinations(range(5), width):
            def project(allowed):
                return {"".join(w[i] for i in slots) for w in allowed}
            previous, kept = project(before), project(tables["intact"])
            lost = previous - kept
            returned = {k: sorted(lost & project(v)) for k, v in tables.items() if k != "intact"}
            common = set(returned["omit_46"]) & (set(returned["omit_starting"]) | set(returned["omit_introducing"]))
            assert not common
            panels.append({"names": [NAMES[i] for i in slots], "newly_lost": sorted(lost), "returned_by_deletion": returned})
    assert len(panels) == 31
    assert not (before - tables["intact"]) & set.union(*(v for k,v in tables.items() if k!="intact"))
    return {"birth": 77, "source_seal": SCIENCE, "new_draws": 0, "names": NAMES, "intact_before": sorted(before),
            "after": {k: sorted(v) for k,v in tables.items()}, "all_nonempty_subsets": panels}


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
