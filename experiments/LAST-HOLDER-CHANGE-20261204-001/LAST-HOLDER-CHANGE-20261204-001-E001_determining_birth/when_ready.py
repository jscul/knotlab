"""Follow the recorded distinctions backward on actual prefixes and test the same offered knot."""

import gzip
from importlib.util import module_from_spec, spec_from_file_location
import json

from pysat.solvers import Glucose4, Minisat22

from original_inputs import ADDED, HERE, HOLDER, ORIGINALS, ROOT, SOURCE, clauses_for, rosters, symmetry_half

OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "timing"


def matching_pair(laws, same_names=(), exclude_originals=(), added=False):
    width = 1 + max(v for t in laws for v in t)
    if (added and max(ADDED) >= width) or any(v >= width for v in same_names):
        raise ValueError("a conditional query used an unborn name")
    left = [v + 1 for v in range(width)]
    right = [v + 1 if v in ORIGINALS else v + width + 1 for v in range(width)]
    both = laws + ([ADDED] if added else [])
    clauses = []
    for copy in (left, right):
        for t in both:
            row = [copy[v] for v in t]
            clauses.extend((row, [-x for x in row]))
    for v in same_names:
        clauses.extend(([-left[v], right[v]], [left[v], -right[v]]))
    for word in exclude_originals:
        clauses.append([-left[v] if word & (1 << v) else left[v] for v in ORIGINALS])
    with Glucose4(bootstrap_with=clauses) as solver:
        if not solver.solve(assumptions=[-left[HOLDER], right[HOLDER]]):
            return None
        true = {v for v in solver.get_model() if v > 0}
    states = [sum(1 << v for v, lit in enumerate(copy) if lit in true) for copy in (left, right)]
    for mask in states:
        if any(len({(mask >> v) & 1 for v in triple}) == 1 for triple in both):
            raise ValueError("invalid complete state")
    delta = states[0] ^ states[1]
    if delta & ((1 << len(ORIGINALS)) - 1) or not (delta >> HOLDER) & 1 or any((delta >> v) & 1 for v in same_names):
        raise ValueError("the two states do not obey the stated comparison")
    return [hex(v) for v in states]


def boundary(base, births, first, **kwargs):
    def find(step):
        return matching_pair(base + births[:step], **kwargs)
    if find(363) is not None:
        raise ValueError("the desired property does not hold at the recorded end")
    if find(first) is None:
        return {"first_no_pair": first, "scope_start": first, "last_pair": None}
    lo, hi = first, 363
    while hi - lo > 1:
        middle = (lo + hi) // 2
        if find(middle) is None:
            hi = middle
        else:
            lo = middle
    before = find(lo)
    if before is None or find(hi) is not None:
        raise ValueError("failed to bracket the boundary")
    return {"scope_start": first, "last_pair": lo, "opposing_states": before, "first_no_pair": hi, "actual_birth": births[hi - 1]}


def projected_ambiguity(laws, half, candidate):
    """Check the boundary directly on individual original inputs in one copy of the laws."""
    actual = laws + ([ADDED] if candidate else [])
    pairs = []
    original_mask = (1 << len(ORIGINALS)) - 1
    with Minisat22(bootstrap_with=clauses_for(actual)) as solver:
        for word in half:
            fixed = [v + 1 if (word >> v) & 1 else -(v + 1) for v in ORIGINALS]
            if all(solver.solve(assumptions=fixed + [sign]) for sign in (-HOLDER - 1, HOLDER + 1)):
                pairs.extend((word, word ^ original_mask))
    return sorted(pairs)


def main():
    base, _ = rosters()
    births = json.loads(SOURCE.read_bytes())["births"]
    holder_seen = next(i for i, t in enumerate(births, 1) if HOLDER in t)
    joined_seen = max(next(i for i, t in enumerate(births, 1) if v in t) for v in ADDED)
    source = OUT.parent / "inputs/words.json.gz"
    eight = [word for word, low, high in json.loads(gzip.decompress(source.read_bytes())) if low and high]
    by_name = {}
    for v in (93, 142):
        born = next(i for i, t in enumerate(births, 1) if v in t)
        by_name[v] = boundary(base, births, max(holder_seen, born), same_names=[v])
        by_name[v]["introduced"] = born
    last_words = boundary(base, births, holder_seen, exclude_originals=eight)
    readiness = boundary(base, births, max(holder_seen, joined_seen), added=True)
    before = readiness["last_pair"]
    after = readiness["first_no_pair"]
    half = symmetry_half(base)
    direct = {}
    for step, apply in sorted({(before, True), (after, True), (after, False),
                               (last_words["last_pair"], False), (last_words["first_no_pair"], False)}):
        if step is not None:
            remaining = projected_ambiguity(base + births[:step], half, apply)
            direct[f"after_{step}_with_364_{int(apply)}"] = {"count": len(remaining), "originals": remaining}
    if not direct[f"after_{before}_with_364_1"]["count"] or direct[f"after_{after}_with_364_1"]["count"]:
        raise ValueError("single-copy enumeration disagrees with readiness")
    if direct[f"after_{last_words['first_no_pair']}_with_364_0"]["originals"] != sorted(eight):
        raise ValueError("the eight-input boundary did not replay")
    growth_dir = ROOT / "experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births"
    spec = spec_from_file_location("actual_growth_reader", growth_dir / "growth.py")
    growth = module_from_spec(spec)
    spec.loader.exec_module(growth)
    held_support = []
    for a in range(3):
        for b in range(a + 1, 3):
            pair = {ADDED[a], ADDED[b]}
            held_support.extend((i, t) for i, t in enumerate(births[:363],1) if pair.issubset(t))
    fund = min(i for i, _ in held_support)
    checks = []
    for step in range(max(after, fund), 364):
        legal = growth.faithful(base + births[:step] + [ADDED])
        checks.append([step, bool(legal)])
        if legal:
            break
    if not checks or not checks[-1][1]:
        raise ValueError("even the archived offer failed the legal gate")
    rec = {"scope":"Retrospective timing on the recorded holder, actual earlier prefixes and a hypothetical application of the very same birth. No alternative history sampled.",
           "companions_required_in_all_opposing_pairs": by_name, "only_last_eight_inputs_can_be_ambiguous_from": last_words,
           "same_knot_would_settle_the_holder": readiness, "first_held_pair_available": fund,
           "earliest_legal_offer_that_would_determine": checks[-1][0] + 1,
           "pre_offer_gate_tests": checks, "held_pair_support": held_support,
           "single_copy_checks": direct}
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps(rec,indent=2)+"\n")
    print({k:v["first_no_pair"] for k,v in by_name.items()}, "eight from", last_words["first_no_pair"], "ready after", after,
          "first legal offer index", checks[-1][0]+1, "counts", [(k, v["count"]) for k,v in direct.items()])


if __name__ == "__main__":
    main()
