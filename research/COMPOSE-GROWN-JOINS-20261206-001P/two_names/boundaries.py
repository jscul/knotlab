"""Check the two abstract loss patterns and the two archived small examples."""

from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
import json
import os
from pathlib import Path
from subprocess import check_output
import sys

from replay import CLOSE, ROOT, W16, mates, read, require


SOURCE = Path("research/CHANGING-READINGS-20261206-001/advisor/boundaries.json")


def project(words, indices):
    return {"".join(word[i] for i in indices) for word in words}


def canonizes(present):
    return bool(present) and len(present) < 16 and all(len(project(present, keep)) == 8 for keep in combinations(range(4), 3))


def canonical_cli(missing):
    cnf = ";".join(" ".join(v if bit == "0" else "~" + v for v, bit in zip("rshk", w, strict=True))
                   for w in sorted(missing))
    result = json.loads(check_output([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf,
                                      "--loops", "r", "s", "h", "--contact", "k", "--json"], cwd=ROOT,
                                     env=os.environ | {"PYTHONPATH": str(ROOT / "tools")}))
    require(result["is_knot"], "The abstract relation did not pass the canonical predicate")
    return result


def masks():
    reps = tuple(w for w in W16 if w < mates(w))
    universe = set(W16)
    codes = [tuple(w for w in W16 if bitmask >> reps.index(min(w, mates(w))) & 1) for bitmask in range(256)]
    admitted = [w for w in codes if not w or canonizes(universe - set(w))]
    require(Counter(map(len, admitted)) == {0: 1, 2: 8, 4: 12, 6: 8, 8: 2}, "Unexpected complement-closed projection counts")
    scopes = {}
    for retained in (2, 3):
        histograms = set()
        for anchor in reps:
            for keep in combinations(range(4), retained):
                occupied = project((anchor, mates(anchor)), keep)
                relevant = [w for w in admitted if project(w, keep) <= occupied]
                histograms.add(tuple(sorted(Counter(map(len, relevant)).items())))
        require(len(histograms) == 1, "Relabeling changes a loss class")
        scopes[retained] = dict(histograms.pop())
    require(scopes == {2: {0: 1, 2: 4, 4: 2}, 3: {0: 1, 2: 2}}, "Unexpected exclusive loss counts")
    exact = {
        "equal incoming at retained 00/11": ("0000", "0011", "1100", "1111"),
        "opposite incoming at retained 00/11": ("0001", "0010", "1101", "1110"),
    }
    require(set(exact.values()) == {w for w in admitted if len(w) == 4 and project(w, (0, 1)) <= {"00", "11"}},
            "The two patterns do not exhaust the possible four losses")
    return {"signed_masks": len(codes), "all_proper_projections_open": len(admitted),
            "by_absence_count_unrestricted": dict(Counter(map(len, admitted))), "per_earlier_pair_retained_set": scopes,
            "classes": {label: {"excluded": w, "canonical": canonical_cli(w)} for label, w in exact.items()}}


def reads(states, axes):
    return {"".join(str(state[v]) for v in axes) for state in states}


def assignments(active, laws, premised):
    accepted = []
    for n in range(1 << len(active)):
        a = {v: n >> i & 1 for i, v in enumerate(active)}
        if premised and a["r"] == a["s"] and a["c"] == a["y"] and (a["z"] != 1-a["r"] or a["w"] != 1-a["r"]):
            continue
        if all(sum(a[v] for v in knot) in (1, 2) for knot in laws):
            accepted.append(a)
    return accepted


def trace(base, steps, premise=False):
    laws = list(base)
    active = set("".join(base)) | (set("rscyzw") if premise else set())
    prefixes = []
    for i in range(len(steps) + 1):
        if i:
            knot, payer = steps[i-1]
            require(any(set(payer) <= set(existing) for existing in laws) and set(payer) < set(knot) and knot not in laws,
                    "An archived finite example lacks its stated payer")
            laws.append(knot)
            active.update(knot)
        states = assignments(sorted(active), laws, premise)
        checked = tuple(combinations(sorted(active), 3))
        for names in checked:
            expected = {f"{n:03b}" for n in range(8)}
            if any(set(names) == set(k) for k in laws):
                expected -= {"000", "111"}
            require(reads(states, names) == expected, f"Arity gate failed on {names}")
        prefixes.append({"active": sorted(active), "laws": list(laws), "triples_checked": len(checked), "allowed_states": len(states)})
    return prefixes


def native(prior):
    base = ["acx"]
    steps = [("adx", "ax"), ("bcx", "cx"), ("bdx", "bx")]
    stages = trace(base, steps)
    before, after = (reads(assignments("abcdx", s["laws"], False), "abcd") for s in stages[-2:])
    missing_before = sorted(set(W16) - before)
    missing_at_close = sorted(before - after)
    require(missing_before == prior["already_absent_before_close"] and missing_at_close == prior["newly_absent_at_close"], "Native timing differs")
    require(canonizes(after) and len(before) == 14 and len(after) == 12, "Bad native 14-to-12 fixture")
    return {"stage_gates": stages, "before": sorted(before), "after": sorted(after), "already_missing": missing_before,
            "new_missing": missing_at_close, "canonical_endpoint": canonical_cli(set(W16) - after)}


def supplied(reference):
    base = ["rsm", "cuv", "zwp"]
    steps = [("zwm", "zw"), ("cuh", "cu"), ("chk", "ch"), ("hky", "hk")]
    require([list(t) for t in steps] == reference["scheduled_written_relations_and_payers"], "Wrong supplied schedule")
    stages = trace(base, steps, premise=True)
    for i, row in enumerate(stages):
        models = assignments(row["active"], row["laws"], True)
        row["Q"] = sorted(reads(models, "rszw"))
        if {"h", "k"} <= set(row["active"]):
            row["target"] = sorted(reads(models, "rshk"))
        require(row["Q"] == reference["prefixes"][i]["tables"]["source"]
                and row.get("target") == reference["prefixes"][i]["tables"].get("target"), "Supplied projection changed")
    source = set(stages[1]["Q"])
    active = stages[-1]["active"]
    laws = stages[-1]["laws"]
    missing = set(W16) - set(stages[-1]["target"])
    require(stages[-2]["target"] == list(W16) and canonizes(set(stages[-1]["target"])) and missing == {"0000", "0011", "1100", "1111"},
            "The supplied 16-to-12 alternative did not replay")
    cuts = {}
    for label, label_law in (("starting_law", "rsm"), ("mark", "zwm"), ("closing", "hky"), ("first_introduction", "cuh"), ("second_introduction", "chk")):
        remainder = [law for law in laws if law != label_law]
        released = assignments(active, remainder, True)
        protected = [a for a in released if "".join(str(a[v]) for v in "rszw") in source]
        cuts[label] = {"returned": sorted(reads(released, "rshk") & missing),
                       "after_reimposing_source": sorted(reads(protected, "rshk") & missing)}
        require(label not in reference["cuts"] or cuts[label] == reference["cuts"][label], "The supplied source cut changed")
    require(cuts["first_introduction"]["returned"] == [] and set(cuts["second_introduction"]["after_reimposing_source"]) == missing,
            "The two introduction cuts have different logical effects than expected")
    without = reads(assignments(active, laws, False), "rshk")
    require(without == set(W16), "Registered NAE writes alone already produce a target loss")
    raw_base = assignments(stages[0]["active"], base, False)
    with_premise = assignments(stages[0]["active"], base, True)
    new_excluded = sorted(reads(raw_base, "rscyzw") - reads(with_premise, "rscyzw"))
    require(len(new_excluded) == 12 and "000000" in new_excluded, "The additional premise is not a new old-state restriction")
    return {"prefixes": stages, "cuts": cuts, "new_missing": sorted(missing),
            "without_supplied_six_name_rule": sorted(without), "old_six_name_words_excluded_by_premise": new_excluded,
            "canonical_target": canonical_cli(missing), "background_has_all_six_five_projections_open":
            all(len(reads(with_premise, axes)) == 32 for axes in combinations("rscyzw", 5)),
            "native_lower_formation_and_matched_intro_supplied": False}


def main(output):
    reference, sha = read(CLOSE, SOURCE)
    results = {"archived_boundary_sha256": sha, "projection_masks": masks(),
               "native_already_restricted": native(reference["native_endpoint_with_inherited_holes"]),
               "conditional_abstract": supplied(reference["two_slot_abstract_boundary"]), "new_physical_draws": 0}
    if output:
        with output.open("x") as out:
            json.dump(results, out, indent=2)
            out.write("\n")
    print(results["projection_masks"]["by_absence_count_unrestricted"], results["native_already_restricted"]["new_missing"],
          results["conditional_abstract"]["new_missing"])


if __name__ == "__main__":
    app = ArgumentParser(description=__doc__)
    app.add_argument("--output", type=Path)
    main(app.parse_args().output)
