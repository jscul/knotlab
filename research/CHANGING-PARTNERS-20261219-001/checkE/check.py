"""Exact checks of the two-size weights and the twelve-class condition."""

import argparse
import hashlib
import json
import resource
import time
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb
from pathlib import Path


SIZES = range(2, 7)
CELLS = tuple(product(range(2), range(2), ("0", "i", "j")))
REQUIREMENTS = (
    ("large U=0", 2, lambda u,v,j: u == 0),
    ("large U=1", 2, lambda u,v,j: u == 1),
    ("large V=0", 2, lambda u,v,j: v == 0),
    ("large V=1", 2, lambda u,v,j: v == 1),
    ("large J=0", 2, lambda u,v,j: j == "0"),
    ("large J=i", 2, lambda u,v,j: j == "i"),
    ("large J=j", 2, lambda u,v,j: j == "j"),
    ("medium-or-larger UV=00", 1, lambda u,v,j: (u,v) == (0,0)),
    ("medium-or-larger UV=10", 1, lambda u,v,j: (u,v) == (1,0)),
    ("medium-or-larger UV=01", 1, lambda u,v,j: (u,v) == (0,1)),
    ("medium-or-larger U=1,J=i", 1, lambda u,v,j: (u,j) == (1,"i")),
    ("medium-or-larger V=1,J=j", 1, lambda u,v,j: (v,j) == (1,"j")),
)


def race_weights(rate):
    result = {}
    for s, t in product(SIZES, repeat=2):
        if min(s,t) == 2:
            result[s,t] = Fraction(0)
            continue
        a, b = 2*(s-1), 2*(t-1)
        result[s,t] = (rate + a*result[s-1,t] + b*result[s,t-1])/(rate+a+b)
    return result


def integrated_weights(rate):
    def expand(s):
        coefficients = Counter()
        for retained in range(2,s):
            removed = s-1-retained
            for degree in range(removed+1):
                coefficients[retained+degree] += comb(s-1,retained)*comb(removed,degree)*(-1)**degree
        return coefficients

    tails = {s: expand(s) for s in SIZES}
    return {(s,t): sum(a*b*Fraction(rate,rate+2*(i+j)) for i,a in tails[s].items() for j,b in tails[t].items())
            for s,t in product(SIZES,repeat=2)}


def weight_check():
    w = race_weights(5)
    assert w == integrated_weights(5)
    assert all(w[s,t] == w[t,s] for s,t in w)
    assert all(0 < v < 1 if min(s,t)>2 else v == 0 for (s,t),v in w.items())
    first = {(s,t): w[s,t]-w[s-1,t] for s in range(3,7) for t in SIZES}
    assert all(v >= 0 for v in first.values())
    assert all((v == 0) == (t == 2) for (s,t),v in first.items())

    differences = {}
    for (a,b),(c,d) in product(combinations(SIZES,2), repeat=2):
        height = w[b,d]-w[a,d]-w[b,c]+w[a,c]
        differences[a,b,c,d] = height
    assert min(differences.values()) > 0
    consecutive = {(s,t): differences[s-1,s,t-1,t] for s,t in product(range(3,7),repeat=2)}
    simultaneous = [(s,t,w[s,t]-w[s-1,t-1], (w[s,t]-w[s-1,t])+(w[s,t]-w[s,t-1]))
                    for s,t in consecutive]
    assert all(separate-both == consecutive[s,t] for s,t,both,separate in simultaneous)
    margin = 6*w[6,6]-5
    assert margin > 0
    controls = {"one size five":6*w[5,6]-5, "both sizes five":6*w[5,5]-5,
                "rate four with the same margin expression": 6*race_weights(4)[6,6]-5}
    assert all(v < 0 for v in controls.values())
    return {
        "weights_including_size_two": {f"{s},{t}": str(v) for (s,t),v in w.items()},
        "first_differences_in_s": {f"{s},{t}":str(v) for (s,t),v in first.items()},
        "consecutive_mixed_differences": {f"{s},{t}":str(v) for (s,t),v in consecutive.items()},
        "mixed_rectangle_differences": {",".join(map(str,k)):str(v) for k,v in differences.items()},
        "simultaneous": [{"s":s,"t":t,"simultaneous_drop":str(both),"separate_sum":str(separate)}
                         for s,t,both,separate in simultaneous],
        "margin": str(margin), "margin_decimal": float(margin),
        "controls": {k:str(v) for k,v in controls.items()},
    }


def subset_union(per_cell):
    unions = [0]*(1<<len(CELLS))
    for subset in range(1,len(unions)):
        lowest = subset & -subset
        unions[subset] = unions[subset^lowest] | per_cell[lowest.bit_length()-1]
    return unions


def subsets(mask):
    subset = mask
    while True:
        yield subset
        if not subset:
            break
        subset = (subset-1)&mask


def found_requirements(level):
    return subset_union([sum(1<<k for k,(_,wanted,includes) in enumerate(REQUIREMENTS)
                             if wanted == level and includes(*cell)) for cell in CELLS])


def opposite_cells():
    return [sum(1<<q for q,other in enumerate(CELLS) if all(a!=b for a,b in zip(cell,other,strict=True)))
            for cell in CELLS]


def literal_case(large, medium):
    return tuple(2 if large>>i&1 else 1 if medium>>i&1 else 0 for i in range(len(CELLS)))


def case_score(levels):
    """Read a saved witness directly, independent of the enumerator's masks."""
    missing = [name for name,at_least,accept in REQUIREMENTS
               if not any(level>=at_least and accept(*cell) for level,cell in zip(levels,CELLS,strict=True))]
    pairs = [(i,j) for i,j in combinations(range(len(CELLS)),2)
             if min(levels[i],levels[j]) >= 1 and max(levels[i],levels[j]) == 2
             and all(a!=b for a,b in zip(CELLS[i],CELLS[j],strict=True))]
    return missing,pairs


def record_case(levels):
    missing,pairs = case_score(levels)
    label = lambda cell: f"{cell[0]}{cell[1]}{cell[2]}"
    return {"large": [label(cell) for cell,x in zip(CELLS,levels,strict=True) if x == 2],
            "medium_only": [label(cell) for cell,x in zip(CELLS,levels,strict=True) if x == 1],
            "missing": missing, "opposite_pairs": [[label(CELLS[i]),label(CELLS[j])] for i,j in pairs]}


def obstruction_by_large_set(free, fixed_medium, omitted, target, coverage_l, coverage_m, opponents):
    """Fix the large set and try every class that is safe to add as medium."""
    all_cells = (1<<len(CELLS))-1
    for large in range(1<<free):
        maximum_medium = all_cells ^ opponents[large]
        if (large|fixed_medium) & ~maximum_medium:
            continue
        if (coverage_l[large] | coverage_m[maximum_medium] | omitted) == target:
            return True
    return False


def check_classes(pilot=False):
    count = len(CELLS)
    free = 8 if pilot else count
    fixed_medium = ((1<<count)-1)^((1<<free)-1)
    target = (1<<len(REQUIREMENTS))-1
    coverage_l = found_requirements(2)
    coverage_m = found_requirements(1)
    complements = opposite_cells()
    opposition_m = subset_union(complements)
    counts, failures = Counter(), Counter()
    bad_example = {}
    fewest, few_case = count**2, None
    for varying_medium in range(1<<free):
        medium = varying_medium|fixed_medium
        m_score = coverage_m[medium]
        for large in subsets(varying_medium):
            missing = target^(m_score|coverage_l[large])
            counts[missing] += 1
            if not (large & opposition_m[medium]):
                failures[missing] += 1
                candidate = (medium.bit_count(),-large.bit_count(),large,medium)
                if candidate < bad_example.get(missing,(count+1,0,0,0)):
                    bad_example[missing] = candidate
            elif not missing:
                pairs = sum((complements[i]&medium).bit_count() for i in range(count) if large>>i&1)
                pairs -= sum((complements[i]&large).bit_count() for i in range(count) if large>>i&1)//2
                if pairs < fewest:
                    fewest,few_case = pairs,literal_case(large,medium)
    assert sum(counts.values()) == 3**free and counts[0] > 0
    assert failures[0] == 0 and few_case is not None
    assert not obstruction_by_large_set(free,fixed_medium,0,target,coverage_l,coverage_m,opposition_m)
    few_witness = record_case(few_case)
    assert not few_witness["missing"] and len(few_witness["opposite_pairs"]) == fewest

    dropped = {}
    controls = [(name,1<<i) for i,(name,_,_) in enumerate(REQUIREMENTS)]
    controls += [("both large zero marginals", (1<<0)|(1<<2)),
                 ("all medium UV corners", sum(1<<i for i in (7,8,9))),
                 ("both link projections", (1<<10)|(1<<11)),
                 ("all large J values", sum(1<<i for i in (4,5,6)))]
    for name,skip in controls:
        permitted = [m for m in counts if not (m & ~skip)]
        failed = [m for m in permitted if failures[m]]
        assert bool(failed) == obstruction_by_large_set(free,fixed_medium,skip,target,coverage_l,coverage_m,opposition_m)
        best = min((bad_example[m] for m in failed),default=None)
        witness = None
        if best is not None:
            _,_,large,medium = best
            witness = record_case(literal_case(large,medium))
            assert witness["missing"] and not witness["opposite_pairs"]
            assert set(witness["missing"]) <= {label for i,(label,_,_) in enumerate(REQUIREMENTS) if skip>>i&1}
        dropped[name] = {"eligible":sum(counts[m] for m in permitted),
                         "without_opposite_pair":sum(failures[m] for m in failed),"witness":witness}
    return {"pilot":pilot,"variable_cells":free,"cases":sum(counts.values()),"all_conditions":counts[0],
            "no_pair_under_all_conditions":failures[0],"minimum_pairs":fewest,"minimum_example":few_witness,
            "projection_removals":dropped}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    start = time.monotonic()
    checks = {"weights":weight_check(),"classes":check_classes(args.pilot)}
    checks["elapsed_seconds"] = round(time.monotonic()-start,6)
    checks["peak_rss_kib_linux"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    registration = Path(__file__).resolve().parents[1]/"answers.md"
    checks["frozen_registration_sha256"] = hashlib.sha256(registration.read_bytes()).hexdigest()
    print(json.dumps(checks,indent=2))


if __name__ == "__main__":
    main()
