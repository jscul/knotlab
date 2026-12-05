"""Exact support enumeration from only the two archived determination stages."""

from collections import Counter
from functools import cache
import json

from pysat.solvers import Glucose4

from conditional import (ANCHOR,FOLLOWUP_SEAL,FOLLOWUP_SHA,HERE,HOLDER,INPUTS,OLD_ARTIFACT,TARGETS,
                         exact,git_bytes,greedy,require)
from replay_core import projected_holder


def differences(stage):
    relation = projected_holder(stage,HOLDER)
    matrices = [{target ^ word for word,allowed in relation.items() if allowed & (1 << (1-b))}
                for b,target in enumerate(TARGETS)]
    require(matrices[0] == matrices[1] and 0 not in matrices[0],
            "The two unwanted signed full inputs do not produce the same complementary difference roster")
    raw = sorted(matrices[0],key=lambda d:(d.bit_count(),d))
    reduced = []
    for delta in raw:
        if not any(delta & prior == prior for prior in reduced):
            reduced.append(delta)
    return raw,reduced


def minimum_supports(deltas):
    """Find all inclusion-minimal models by shrinking model-derived hitting sets."""
    obligations = [tuple(x+1 for x in INPUTS if d >> x & 1) for d in deltas]
    minima = []
    with Glucose4(bootstrap_with=obligations) as sat:
        while sat.solve():
            support = set(x-1 for x in sat.get_model() if x > 0)
            require(support <= set(INPUTS), "The hitting-set formula returned an unexpected name")
            for x in sorted(support):
                candidate = support - {x}
                fixed_false = tuple(-y-1 for y in INPUTS if y not in candidate)
                if sat.solve(assumptions=fixed_false):
                    support = candidate
            minima.append(tuple(sorted(support)))
            sat.add_clause(tuple(-x-1 for x in support))
    return sorted(minima,key=lambda s:(len(s),s))


def prove_coverage(deltas, claimed):
    """A model avoiding every claimed minimum would certify an uncovered admissible support."""
    require(len(claimed) == len(set(claimed)), "The reported minima include duplicate supports")
    clauses = [tuple(x+1 for x in INPUTS if d >> x & 1) for d in deltas]
    for support in claimed:
        mask = sum(1 << x for x in support)
        require(bool(mask) and all(mask & d for d in deltas) and all(any(mask & d == 1 << x for d in deltas) for x in support),
                "A reported minimum does not hit every difference or includes a redundant name")
        clauses.append(tuple(-x-1 for x in support))
    with Glucose4(bootstrap_with=clauses) as sat:
        require(not sat.solve(), "Some admissible support avoids every reported minimum")
    return {"positive_difference_clauses":len(deltas),"negative_minimum_blockers":len(claimed),"counterexample_result":"UNSAT"}


def all_qualifying_count(deltas):
    """Count by disjoint variable branches on a positive hitting-set formula."""
    @cache
    def count(rest, universe):
        if not rest:
            return 1 << universe.bit_count()
        if rest[0] == 0:
            return 0
        pivot = rest[0] & -rest[0]
        active = universe ^ pivot
        kept = tuple(d for d in rest if not d & pivot)
        stripped = tuple(sorted({d & ~pivot for d in rest}))
        return count(kept,active) + count(stripped,active)

    return count(tuple(sorted(deltas)),(1 << len(INPUTS))-1)


def closed_selection():
    source = json.loads(git_bytes(OLD_ARTIFACT / "replication/followup.json",FOLLOWUP_SEAL,FOLLOWUP_SHA))
    base,births = exact.raw_knots(source["base"]),exact.raw_knots(source["births"])
    require(len(base)==33 and len(births)==ANCHOR and exact.stamp(base+births)==source["stage_sha256"],
            "The process of selecting admissible bins cannot consume an upper-use prefix")
    raw,reduced = differences(base+births)
    minima = minimum_supports(reduced)
    check = prove_coverage(raw,minima)
    choice = greedy(base,births)
    order = list(dict.fromkeys([r["support"] for r in choice]+minima))
    require(set(order)==set(minima), "A greedy selected support is not among exact inclusion minima")
    report = {"archive_sha256":FOLLOWUP_SHA,"raw_unwanted_differences":len(raw),"inclusion_minimal_differences":len(reduced),
              "depth_by_size":dict(sorted(Counter(map(len,minima)).items())),"sorted_minima":minima,"ranked_supports":order,
              "raw_difference_sha256":exact.stamp(raw),"minimum_coverage":check,"count_of_all_qualifying_supports":all_qualifying_count(reduced)}
    return order,report
