"""Replay saved orders with an independent exact projection test for the registered gate."""

import argparse
from collections import Counter
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
import sys
from time import perf_counter

from pysat.solvers import Minisat22


STUDY = Path(__file__).resolve().parent.parent
ROOT = STUDY.parents[1]
OUT = STUDY / "out"
PAIR = STUDY.parent / "PAIR-TOWER-20261202-001"
REGISTERED = ROOT / (
    "experiments/KNOTS-ALONE-20261111-001A/"
    "KNOTS-ALONE-20261111-001A-E001_knots_alone_census/knots_alone.py"
)
REGISTERED_HASH = "aee9a2eda0907064b89eae4fe4badddb22b80fecb62bd91d5a5fa448397010de"
HEADLINE = "min_lean_layered_40_3_keep_0"

# Read the original seven-law order and the three declared blocks in the
# recorded substitution numbering. The order indices count equal-length words
# on the lexicographically sorted laws after this relabelling.
FOUNDER_ORDER = (
    (0, 1, 2), (0, 2, 3), (1, 2, 4), (1, 4, 5), (4, 5, 6), (0, 1, 7), (2, 3, 8),
)
RELABEL = (2, 8, 4, 7, 0, 3, 6, 5, 1)
BASE = tuple(sorted(tuple(sorted(RELABEL[x] for x in t)) for t in FOUNDER_ORDER))
RAW = tuple(
    tuple(27 * g + 9 * (a[g] % 3) + 3 * (b[g] % 3) + c[g] % 3 for g in range(3))
    for a, b, c in product(BASE, repeat=3)
)
RAW_PAIRS = tuple(frozenset(combinations(t, 2)) for t in RAW)


def load(path):
    return json.loads(path.read_text())


def bit(state, x):
    return (state >> x) & 1


def nae(state, t):
    return sum(bit(state, x) for x in t) in (1, 2)


def template_certificate():
    """Supply an allowed state with word 000 on every unlisted raw crossing.

    Constant groups give the six unequal words on every crossing. Each
    noncrossing triple occupies at most two groups. If it occupies one group,
    set the other two uniformly opposite. If it occupies two, set the group
    with a single prescribed distinction to its prescribed bit and set the
    unoccupied group opposite. Every prescribed word then extends. The same
    construction supplies every singleton and pair word.

    When an unlisted raw crossing has a digit triple missing from BASE, pull
    back a nine-distinction state with 000 there using that digit in each
    group. Every template law remains satisfied. Global complementation gives
    111. The registered gate on a prefix therefore reduces exactly to testing
    000 on each omitted template law whose three distinctions are held.
    """
    base_states = [s for s in range(1 << 9) if all(nae(s, t) for t in BASE)]
    base_absent_crossings = set(product(range(3), range(3, 6), range(6, 9))) - set(BASE)
    witnesses = {
        t: next(s for s in base_states if all(bit(s, x) == 0 for x in t))
        for t in base_absent_crossings
    }
    digits = (9, 3, 1)

    def source(x, digit):
        return 3 * (x // 27) + (x // digit) % 3

    pulled_back = {
        (d, t): sum(bit(s, source(x, d)) << x for x in range(81))
        for d, (t, s) in product(digits, witnesses.items())
    }
    assert all(nae(s, t) for s, t in product(pulled_back.values(), RAW))
    all_crossings = set(product(range(27), range(27, 54), range(54, 81)))
    assert len(set(RAW)) == 343 and set(RAW) <= all_crossings
    absent_raw_crossings = all_crossings - set(RAW)
    for t in absent_raw_crossings:
        match = next((d, local) for d in digits if (local := tuple(source(x, d) for x in t)) in witnesses)
        assert all(bit(pulled_back[match], x) == 0 for x in t)
    return {
        "nine-distinction allowed states": len(base_states),
        "unlisted nine-distinction crossings with a 000 witness": len(witnesses),
        "raw crossings": len(all_crossings),
        "raw crossings imposed by the template": len(RAW),
        "unlisted raw crossings with all eight words": len(absent_raw_crossings),
        "raw noncrossing triples with all eight words": comb(81, 3) - len(all_crossings),
        "raw pairs with all four words": comb(81, 2),
    }


def standard_pair_order():
    order = [0]
    remaining = set(range(len(RAW))) - {0}
    for previous in order:
        following = sorted(i for i in remaining if RAW_PAIRS[previous] & RAW_PAIRS[i])
        order.extend(following)
        remaining.difference_update(following)
    assert not remaining
    return order


def cases(suite):
    names = {p.stem.removeprefix("verify3_"): p for p in OUT.glob("verify3_*.json")}
    assert len(names) == 7 and HEADLINE in names
    if suite in ("headline", "verified"):
        wanted = [HEADLINE] if suite == "headline" else sorted(set(names) - {HEADLINE})
        for stem in wanted:
            archive = load(names[stem])
            path = STUDY / archive["file"]
            assert path == OUT / f"{stem}.json"
            yield stem, path, load(path), archive
    elif suite == "sample":
        for stem in ("min_third3_joint_1_4", "min_lean_layered_40_3_keep_2"):
            path = OUT / f"{stem}.json"
            yield stem, path, load(path), None
        path = OUT / "lean_layered_40.json"
        row = next(row for row in load(path)["runs"] if row["seed"] == 3)
        yield "40-law upper pool, crossing-preserving removal seed 3", path, row, None
        path = OUT / "lean_35.json"
        upper = next(row for row in load(path) if row["pool"] == "upper")
        row = next(row for row in upper["removal runs"] if row["mode"] == "joint" and row.get("order"))
        assert row["seed"] == 0
        yield "35-law upper pool, joint-search seed 0", path, row, None
    elif suite == "controls":
        path = PAIR / "out/tower_h3.json"
        yield "343-law substitution in its recorded pair-sharing order", path, {"order": standard_pair_order()}, load(path)
        for path in sorted((OUT / "invalid").glob("third2_*.json")):
            yield path.stem, path, load(path), None
        disjoint = next(i for i, t in enumerate(RAW) if set(t).isdisjoint(RAW[0]))
        yield "unshared pair at the second law", None, {"order": [0, disjoint]}, None
    elif suite == "forward":
        for path in sorted(OUT.glob("forward_*.json")):
            yield path.stem, path, load(path), None


def registered_reader():
    assert sha256(REGISTERED.read_bytes()).hexdigest() == REGISTERED_HASH
    spec = spec_from_file_location("registered_knots_alone", REGISTERED)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.read_law_sat, module.LAWS["NAE"]


def replay(label, path, record, archive, args):
    pilot = args.pilot
    order = record["order"]
    assert order and all(type(i) is int and 0 <= i < len(RAW) for i in order)
    kept = record.get("kept")
    if isinstance(kept, list):
        assert sorted(kept) == sorted(order)
    for key in ("laws after", "laws kept", "laws grown", "kept"):
        if type(record.get(key)) is int:
            assert record[key] == len(order)
    total = len(order)
    wanted = ({1, min(48, total), max(1, total // 2), max(1, total - 1), total}
              if pilot else set(range(1, total + 1)))
    labels, used, pairs, failures, growth_issues = {}, set(), set(), {}, {}
    normalized = []
    new_per_birth = Counter()
    queries = 0
    start = perf_counter()
    with Minisat22() as solver:
        for k, index in enumerate(order, 1):
            t = RAW[index]
            new = [x for x in t if x not in labels]
            if k > 1:
                new_per_birth[len(new)] += 1
                issues = []
                if index in used:
                    issues.append("law already held")
                if not (pairs & RAW_PAIRS[index]):
                    issues.append("no previously co-knotted pair")
                if len(new) > 1:
                    issues.append("more than one fresh distinction")
                if issues:
                    growth_issues[k] = issues
            for x in new:
                labels[x] = len(labels)
            normalized.append(tuple(sorted(labels[x] for x in t)))
            used.add(index)
            pairs.update(RAW_PAIRS[index])
            solver.add_clause([x + 1 for x in t])
            solver.add_clause([-x - 1 for x in t])
            if k not in wanted:
                continue
            missing = []
            for i, (a, b, c) in enumerate(RAW):
                if i not in used and a in labels and b in labels and c in labels:
                    queries += 1
                    if not solver.solve(assumptions=[-a - 1, -b - 1, -c - 1]):
                        missing.append(i)
            if missing:
                failures[k] = missing
    exact_seconds = perf_counter() - start
    assert normalized[0] == (0, 1, 2)
    if type(record.get("distinctions held")) is int:
        assert len(labels) == record["distinctions held"]

    result = {
        "case": label,
        "source": str(path.relative_to(ROOT)) if path else None,
        "founder template index": order[0],
        "founder after renaming": normalized[0],
        "laws": total,
        "distinct laws": len(used),
        "births after the founder": total - 1,
        "births by number of fresh distinctions": dict(new_per_birth),
        "illegal births by prefix and reason": growth_issues,
        "distinctions held": len(labels),
        "prefixes checked": sorted(wanted) if pilot else total,
        "prefixes passing the exact gate": len(wanted) - len(failures),
        "failing prefixes": list(failures),
        "first failing prefix witnesses": next(iter(failures.values()), []),
        "extra bonds at the endpoint, by omitted template index": failures.get(total, []),
        "exact SAT queries": queries,
        "exact replay seconds": round(exact_seconds, 4),
    }
    if not pilot and archive:
        if "birth order (relabelled)" in archive:
            assert [list(t) for t in normalized] == archive["birth order (relabelled)"]
            assert len(wanted) - len(failures) == archive["prefixes faithful (registered gate)"]
            assert next(iter(failures)) == archive["first unfaithful prefix"]["knots"]
        else:
            assert list(failures) == archive["prefixes failing the registered gate"]
            assert len(growth_issues) == archive["illegal steps"]
        assert total == archive["laws"]
        result["exact order counts agree with archive"] = True
    if not pilot and path and path.parent.name == "invalid":
        sampled = set(range(1, total + 1, 20)) | {total}
        reported = record["registered gate on sampled prefixes"]
        assert f"{len(sampled - failures.keys())} of {len(sampled)}" == reported
        result["accepted at the historical registered sample positions"] = reported
        result["failures hidden by restricting to the final kept set"] = sum(
            set(extra).isdisjoint(used) for extra in failures.values()
        )

    if args.registered or args.literal_all or args.literal_span:
        start = perf_counter()
        read_law_sat, law = registered_reader()
        if args.literal_span:
            first, last = args.literal_span
            assert 1 <= first <= last <= total and not pilot
            comparisons = set(range(first, last + 1))
        elif args.literal_all:
            comparisons = wanted
        elif pilot:
            comparisons = {1, total}
        else:
            comparisons = {1, total}
            if failures:
                first = next(iter(failures))
                comparisons.update((max(1, first - 1), first))
            elif label == HEADLINE:
                comparisons.update((48, total // 2, total - 1))
        direct = {}
        direct_seconds = {}
        for k in sorted(comparisons):
            comparison_start = perf_counter()
            T = sorted(set(normalized[:k]))
            r = read_law_sat(1 + max(max(t) for t in T), T, law)
            assert r["faithful"] == (k not in failures), (label, k, r, failures.get(k))
            assert r["extra_bonds3"] == len(failures.get(k, [])), (label, k, r, failures.get(k))
            direct[k] = r
            direct_seconds[k] = round(perf_counter() - comparison_start, 4)
            if (args.literal_all or args.literal_span) and not pilot and k % 20 == 0:
                print(f"{label}: {k}/{total} literal prefixes, {perf_counter() - start:.1f}s", file=sys.stderr, flush=True)
        result["direct registered comparisons"] = direct
        result["direct registered comparison seconds per prefix"] = direct_seconds
        result["direct registered comparison seconds"] = round(perf_counter() - start, 4)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", choices=("headline", "verified", "sample", "controls", "forward"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--registered", action="store_true")
    parser.add_argument("--literal-all", action="store_true")
    parser.add_argument("--literal-span", nargs=2, type=int, metavar=("FIRST", "LAST"))
    args = parser.parse_args()
    start = perf_counter()
    certificate = template_certificate()
    compare_registered = args.registered or args.literal_all or args.literal_span
    rows = [replay(*case, args) for case in cases(args.suite)]
    print(json.dumps({
        "suite": args.suite,
        "pilot": args.pilot,
        "template projection certificate": certificate,
        "registered reader sha256": REGISTERED_HASH if compare_registered else None,
        "cases": rows,
        "run seconds": round(perf_counter() - start, 4),
        "peak rss KiB": getrusage(RUSAGE_SELF).ru_maxrss,
    }, indent=2))


if __name__ == "__main__":
    main()
