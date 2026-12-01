"""Recount the deposited tables, check their logs and measure the scope of the comparisons."""
import argparse
from collections import Counter
from itertools import combinations, permutations, product
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

from target_data import CROSSING_16, target

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
NAMES = ["L16-" + format(i, "04b") for i in range(16)] + ["C24", "C27", "C36"]
FLOORS = ["FLOOR0", "FLOOR1"]
MODES = ["out", "whole"]
PROBES = [("any later round", 1), ("next round", 2), ("any later round", 2)]
QUERIES = [
    "one take per birth meeting rule second layer",
    "four crossing triples two layers 24 27 36 holders",
    "paired births newest compatible crossing triples",
]
PRIOR = ["TWO-STACK-20261130-001", "ONE-BLOCK-20261201-001",
         "EVERY-TAKE-20261201-001", "OUTSIDE-TAKE-20261201-001"]


def load(stem):
    return json.loads((STUDY / "out" / (stem + ".json")).read_text())


def hist(rows, *keys):
    return dict(sorted(Counter(" / ".join(str(row[key]) for key in keys) for row in rows).items()))


def verify_combinations(rows, keys, expected):
    observed = {tuple(row[k] for k in keys) for row in rows}
    assert len(observed) == len(rows) and observed == set(expected)


def verify_layout_symmetry():
    # A block is shared by exactly two of the four covers. Renaming the covers renames
    # these six blocks and the two private distinctions of each block uniquely.
    users = [tuple(i for i, t in enumerate(CROSSING_16) if b in t) for b in range(6)]
    orbits = {}
    for layout in [n[4:] for n in NAMES[:16]]:
        laws = target(layout)
        others = set()
        for perm in permutations(range(4)):
            rename = {}
            for b, pair in enumerate(users):
                mapped_pair = sorted(perm[i] for i in pair)
                new_block = users.index(tuple(mapped_pair))
                rename[3*b] = 3*new_block
                for position, i in enumerate(pair, 1):
                    rename[3*b+position] = 3*new_block + 1 + mapped_pair.index(perm[i])
            new = "".join(layout[perm.index(i)] for i in range(4))
            assert {tuple(sorted(rename[x] for x in law)) for law in laws} == {
                tuple(sorted(law)) for law in target(new)}
            others.add(new)
        orbits[min(others)] = sorted(others)
    # No two entries from different rows can coincide: the number of laws with three
    # four-holder distinctions equals the number of covers keeping their shared law.
    profiles = {len([law for law in target(k) if all(x % 3 == 0 for x in law)]) for k in orbits}
    assert len(profiles) == len(orbits) == 5
    return orbits


def verify_covers(name):
    laws = target(name)
    holders = Counter(x for law in laws for x in law)
    m = len(laws) // 4
    assert len(set(map(frozenset, laws))) == 4*m
    assert Counter(holders.values()) == {2: 3*m, 4: 3*m//2}
    covers = []
    for pos in range(0, len(laws), 4):
        cover = list(map(set, laws[pos:pos+4]))
        local = Counter(x for law in cover for x in law)
        assert len(local) == 6 and set(local.values()) == {2}
        priv = {x for x in local if holders[x] == 2}
        assert len(priv) == 3
        by_private = sorted(cover, key=lambda law: len(law & priv))
        pattern = [len(law & priv) for law in by_private]
        if pattern == [0, 2, 2, 2]:
            meetings = [a & b for a, b in combinations(by_private[1:], 2)]
            assert all(len(pair) == 1 for pair in meetings) and set.union(*meetings) == priv
            covers.append("shared")
        else:
            assert pattern == [1, 1, 1, 3] and by_private[-1] == priv
            covers.append("private")
    return covers


def recount():
    targets, probes, cores = (load(s) for s in ("targets", "probes", "cores"))
    verify_combinations(targets, ["stage", "mode", "floor", "census starts"],
                        product(NAMES, MODES, FLOORS, (True, False)))
    verify_combinations(probes, ["stage", "floor", "dealing", "takes per birth"],
                        ((n, f, d, t) for n, f, (d, t) in product(NAMES, FLOORS, PROBES)))
    log_checks = {}
    for rows, log in ((targets, "run"), (probes, "probes"), (cores, "cores")):
        raw = [json.loads(line) for line in (STUDY / "out" / (log + ".log")).read_text().splitlines()]
        assert [{k:v for k, v in row.items() if k not in ("roles", "outside", "rounds_of")}
                for row in rows] == raw
        log_checks[log] = len(raw)
    binding = load("binding16")
    assert len(binding) == 16 and {r["layout"] for r in binding} == {x[4:] for x in NAMES[:16]}
    for r in binding:
        assert r["middle words"] == 18 and all(x is True for k,x in r.items()
                if k not in ("layout", "laws", "middle words"))
    fixed = load("controls_true_roles")
    same = {(r["form"], r["start"], r["rounds"], r["seed"]) for r in fixed}
    verify_combinations(fixed, ["form", "start", "rounds", "seed", "mode"],
                        [(*key, mode) for key, mode in product(same, MODES)])
    samples = load("controls_subsets")
    small = load("controls_grown")
    kinds = load("controls_kinds")
    pattern = load("controls_pattern")
    probes_summary = []
    for f, (d,t) in product(FLOORS, PROBES):
        cells = [r for r in probes if (r["floor"], r["dealing"], r["takes per birth"]) == (f,d,t)]
        feasible = [r for r in cells if r["result"] == "sat"]
        probes_summary.append({"floor":f,"dealing":d,"takes":t,"outcomes":hist(cells,"result"),
            "admitted":[r["stage"] for r in feasible],
            "zero_outside_impossible":[r["stage"] for r in feasible if r["with no outside role"]=="unsat"],
            "found_outside_second":sum(any(p[1] for p in r["outside"].values()) for r in feasible),
            "found_outside_first":sum(any(p[0] for p in r["outside"].values()) for r in feasible),
            "found_both_roles_outside_same_distinction":sum(any(all(p) for p in r["outside"].values()) for r in feasible)})
    for row in cores:
        assert row["result"] == "unsat" and row["minimal core"]
    return {"logs_exactly_matched":log_checks, "target_results": hist(targets,"result"),
        "layout_orbits":verify_layout_symmetry(), "probe_rows":probes_summary,
        "hypotheses_of_cover_proof":{n: verify_covers(n.removeprefix("L16-").removeprefix("C"))
                                     for n in NAMES[:17]},
        "cores":{"by_family_set": dict(Counter(" / ".join(sorted(r["minimal core"])) for r in cores)),
                 "by_target": hist(cores, "stage")},
        "controls":{"fixed_runs":len(same), "fixed_rows":hist(fixed,"mode","form","true roles satisfy"),
            "fixed_no_takes":sum(not r["takes"] for r in fixed if r["mode"]=="whole"),
            "fixed_max_laws":max(r["laws"] for r in fixed), "fixed_max_takes":max(r["takes"] for r in fixed),
            "free_whole_stages":hist(small,"form","mode","result"),"subcollections":hist(samples,"form","subset","result"),
            "archived_by_form":hist(kinds,"form","result"),"named_among_carriers":hist(kinds, "named"),
            "paired_and_large_controls":pattern},
        "take_count":[{"target":name,"laws":len(laws),"holder_histogram":dict(Counter(counts)),
                       "excess":sum(max(0,h-2) for h in counts),"bound":len(laws)-2}
                      for name in NAMES
                      for laws in [target(name.removeprefix("L16-").removeprefix("C"))]
                      for counts in [list(Counter(x for law in laws for x in law).values())]]}


def search_prior(pilot):
    output = []
    for query, epic in [(q,None) for q in QUERIES] + [(None,e) for e in PRIOR]:
        args = [sys.executable, "-B", "scripts/track.py", "objects"]
        if query:
            args.append(query)
        if epic:
            args.extend(["--epic",epic])
        args.extend(["--until", "2026-12-01", "--exclude", STUDY.name, "--limit", "12", "--json"])
        rows = json.loads(subprocess.check_output(args, cwd=ROOT))
        output.append({"query":query,"epic":epic,"indexed":[r["id"] for r in rows["index"]],
                       "other":[r["id"] for r in rows["other_epics"]]})
        if pilot:
            break
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    flags = parser.parse_args()
    started = perf_counter()
    rows = recount()
    rows["prior_search"] = search_prior(flags.pilot)
    if not flags.pilot:
        (HERE / "recount.json").write_text(json.dumps(rows,indent=2)+"\n")
    print("Recount and index queries in", round(perf_counter()-started,3), "s")
