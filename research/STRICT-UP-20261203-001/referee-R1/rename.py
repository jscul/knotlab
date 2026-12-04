"""Exchange groups 1 and 2 in P6². Rebuild the pools, births, retries and thinning.

Run --pilot for the first unit with all three orders. The full check writes rename.json.
Only the saved upper layers, seed values and result lists are inputs to comparisons.
"""

import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import combinations, permutations, product
import json
from pathlib import Path
import random
import resource
from time import perf_counter

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
RESEARCH = HERE.parent.parent
SWAP = (0, 2, 1)
ALL = (1 << 64) - 1


def load(path):
    return json.loads(path.read_text())


def knots(rows):
    return [tuple(row) for row in rows]


def change(t, width, order=SWAP):
    """New slot g carries the old slot order[g], with its within-group name."""
    return tuple(g * width + t[old] % width for g, old in enumerate(order))


def parts(upper):
    remaining = set(upper)
    by_pair = defaultdict(set)
    for t in upper:
        for p in combinations(t, 2):
            by_pair[p].add(t)
    units = []
    while remaining:
        seed = min(remaining)
        remaining.remove(seed)
        seen = {seed}
        stack = [seed]
        while stack:
            for p in combinations(stack.pop(), 2):
                fresh = by_pair[p] & remaining
                stack.extend(fresh)
                seen.update(fresh)
                remaining.difference_update(fresh)
        units.append(sorted(seen))
    return units


def privacy(upper):
    units = parts(upper)
    holding = defaultdict(set)
    for i, unit in enumerate(units):
        for t in unit:
            for d in t[:2]:
                holding[d].add(i)
    private = [u for i, u in enumerate(units)
               if all(holding[d] == {i} for t in u for d in t[:2])]
    return {"units": len(units), "private units": len(private),
            "knots in private units": sum(map(len, private)), "knots": len(upper)}


def privacy_record():
    sources = []
    for name in ("P6", "S6", "F5", "C7"):
        file = sorted(OUT.glob(f"h3_plain_{name}_k0_*.json"))[0]
        sources.append((f"plain:{name}", file, load(file)["layers"]["2"]))
    supplied = RESEARCH / "CHECK-ABOVE-20261203-001/out/k2_supplied.json"
    for label, row in (("least27", 2), ("held48", 1)):
        sources.append((label, supplied, load(supplied)["rows"][row]["thinned list"]))
    seen = set()
    for file in sorted((RESEARCH / "PAIR-GROW-20261203-001/out").glob("h3_*.json")):
        upper = load(file)["layers"]["2"]
        key = frozenset(knots(upper))
        if key not in seen:
            sources.append(("grown (PAIR-GROW) " + file.name[:45], file, upper))
            seen.add(key)
    file = sorted(OUT.glob("h3_plainplus_P6_k0_*.json"))[0]
    sources.append(("plainplus:P6", file, load(file)["layers"]["2"]))
    saved = {row["layer above"]: row for row in load(OUT / "private.json")}
    rows = []
    for label, file, raw in sources:
        upper = knots(raw)
        base = privacy(upper)
        if label in saved:
            assert dict(base, **{"layer above": label}) == saved[label]
        counts = {}
        for order in permutations(range(3)):
            result = privacy([change(t, 9, order) for t in upper])
            assert (result["units"], result["knots"]) == (base["units"], base["knots"])
            counts["".join(map(str, order))] = [result["private units"], result["knots in private units"]]
        rows.append({"layer above": label, "source": str(file.relative_to(RESEARCH)),
                     **base, "matches saved privacy row": True if label in saved else None,
                     "private units and knots by new group order": counts})
    assert set(saved) == {s[0] for s in sources[:-1]}
    return rows


def clauses(stage):
    for t in stage:
        yield [x + 1 for x in t]
        yield [-x - 1 for x in t]


def pools(upper):
    """In the bound arm, admit blocks that cannot read 000 (complement gives 111)."""
    raw = []
    bound = []
    with Solver(bootstrap_with=list(clauses(upper))) as solver:
        forced = {t for t in product(range(9), range(9, 18), range(18, 27))
                  if not solver.solve(assumptions=[-x - 1 for x in t])}
    for unit in parts(upper):
        blocks = {(x, y, q) for x, y, _ in unit for q in range(18, 27)}
        def expand(parents):
            return {tuple(3 * d + n for d, n in zip(t, members))
                    for t in parents for members in product(range(3), repeat=3)}
        raw.append(expand(blocks))
        bound.append(expand(blocks & forced))
    return raw, bound, forced


# Masks over all 2^6 assignments of the three members under each of the two
# distinctions held only by this unit. Every other unit can set its two such
# groups to opposite constants, extending arbitrary values on their common group.
PAIR0 = tuple(sum(1 << s for s in range(64) if not (s & (1 << a) or s & (8 << b)))
              for a in range(3) for b in range(3))
PAIR1 = tuple(sum(1 << s for s in range(64) if s & (1 << a) and s & (8 << b))
              for a in range(3) for b in range(3))
MAJ00 = sum(1 << s for s in range(64)
            if (s & 7).bit_count() < 2 and (s >> 3).bit_count() < 2)


class BoundUnit:
    def __init__(self, crossings, offer_order):
        fixed = [i for i in range(3) if len({u[i] for u in crossings}) == 1]
        a, b = fixed
        c, = set(range(3)) - set(fixed)
        self.fixed = fixed
        self.other = sorted({u[c] % 9 for u in crossings})
        self.offer_order = offer_order
        self.address = {t: (3 * (t[a] % 3) + t[b] % 3, t[c] % 27) for t in offer_order}

    def read(self, stage):
        """Return the gate and whether every crossing binds on its block majorities.

        A pair of zeroes forces its third member to 1. A pair of ones forces it
        to 0. Under a fixed assignment of the first six members all remaining
        members are independent. A pair of opposite constant groups witnesses
        all unary and pair words and all words using at most two groups. Group
        constants witness every nonconstant word on three groups. Thus an extra
        forced all-equal exclusion on an unwritten triple is the only gate failure.
        For triples spanning different units' two exclusive groups, opposite
        constants chosen independently in those units also witness 000.
        """
        force_one = [0] * 27
        force_zero = [0] * 27
        written = [0] * 27
        for t in stage:
            p, d = self.address[t]
            force_one[d] |= PAIR0[p]
            force_zero[d] |= PAIR1[p]
            written[d] |= 1 << p
        valid = ALL
        for z, o in zip(force_zero, force_one):
            valid &= ~(z & o)
        for d, mask in enumerate(written):
            if mask and mask != 511:
                can_be_zero = valid & ~force_one[d]
                for p, pair in enumerate(PAIR0):
                    if not (mask >> p & 1) and not (can_be_zero & pair):
                        return False, False
        majority_pair = valid & MAJ00
        for block in self.other:
            x, y, z = force_one[3 * block:3 * block + 3]
            # With two zero majorities, the third block can read zero unless
            # two of its members are forced to one.
            if majority_pair & ~((x & y) | (x & z) | (y & z)):
                return True, False
        return True, True


def configuration(upper, order):
    units = parts(upper)
    model = [BoundUnit(unit, offers) for unit, offers in zip(units, order)]
    # These are the structural premises of the 64-assignment unit check.
    pairs = {tuple(u[0][i] for i in m.fixed) for m, u in zip(model, units)}
    assert len({tuple(m.fixed) for m in model}) == 1
    assert len({p[0] for p in pairs}) == len({p[1] for p in pairs}) == len(units)
    assert all({tuple(d // 3 for d in t) for t in m.offer_order} == set(u)
               for m, u in zip(model, units))
    return model


def run_layer(model, rng, limit=9, do_thin=True):
    adopted = []
    logs = []
    rejected_example = None
    for unit in model[:limit]:
        refusals = 0
        for attempt in range(1, 21):
            kept = []
            excluded = set()
            while True:
                options = [t for t in unit.offer_order if t not in excluded]
                if not options:
                    break
                t = rng.choice(options)
                gate, bound = unit.read(kept + [t])
                if gate:
                    kept.append(t)
                    excluded = set(kept)
                    if bound:
                        break
                else:
                    if rejected_example is None:
                        rejected_example = kept + [t]
                    refusals += 1
                    excluded.add(t)
            if unit.read(kept)[1]:
                break
        if not unit.read(kept)[1]:
            logs.append((attempt, len(kept), refusals, False))
            return {"units": logs, "grown": adopted, "finished": False}
        logs.append((attempt, len(kept), refusals, True))
        adopted.extend(kept)
    result = {"units": logs, "grown": adopted, "finished": True,
              "first rejected stage": rejected_example}
    if do_thin:
        owner = {t: i for i, unit in enumerate(model) for t in unit.offer_order}
        retained = [set() for _ in model]
        for t in adopted:
            retained[owner[t]].add(t)
        stage = adopted.copy()
        passes = []
        while True:
            sequence = stage.copy()
            rng.shuffle(sequence)
            dropped = set()
            for t in sequence:
                index = owner[t]
                here = retained[index]
                if all(model[index].read(here - {t})):
                    here.remove(t)
                    dropped.add(t)
            passes.append(len(dropped))
            if not dropped:
                break
            stage = [t for t in stage if t not in dropped]
        result.update({"thinned": stage, "deletions per pass": passes})
    return result


def fingerprint(stage):
    return sha256(json.dumps(stage, separators=(",", ":")).encode()).hexdigest()


def bottom_reading(stage, upper, first_layer=(), deletion_limit=None):
    """Whole-stage SAT check of the gate, crossings and individual top deletions."""
    stage = list(stage)
    groups = [sorted({t[i] for t in stage}) for i in range(3)]
    written = set(stage)
    pairs = {p for t in stage for p in combinations(t, 2)}
    extra = 0
    decisions = 0
    with Solver(bootstrap_with=list(clauses(stage))) as solver:
        for t in product(*groups):
            # For a missing pair, set the whole opposite group to zero and
            # the two named members to zero, all remaining members to one.
            if t in written or any(p not in pairs for p in combinations(t, 2)):
                continue
            decisions += 1
            if not solver.solve(assumptions=[-d - 1 for d in t]):
                extra += 1
    formula = []
    level = list(range(1, 82))
    last = 81
    levels = [level]
    while len(level) > 3:
        above = []
        for index in range(0, len(level), 3):
            last += 1
            for a, b in combinations(level[index:index + 3], 2):
                formula.extend(([-a, -b, last], [a, b, -last]))
            above.append(last)
        levels.append(above)
        level = above
    selectors = []
    for t in stage:
        last += 1
        selectors.append(last)
        formula.extend([[-last, *c] for c in clauses([t])])
    with Solver(bootstrap_with=formula) as solver:
        def binds(readings, selected):
            return not solver.solve(assumptions=[*selected, *(-v for v in readings)])
        bound = sum(binds([levels[1][x] for x in t], selectors) for t in upper)
        first_bound = sum(binds([levels[2][x] for x in t], selectors) for t in first_layer)
        top = binds(level, selectors)
        tested = len(stage) if deletion_limit is None else min(len(stage), deletion_limit)
        needed = sum(not binds(level, selectors[:i] + selectors[i + 1:]) for i in range(tested)) if top else None
    return {"gate": not extra, "additional forced triples": extra, "gate SAT queries": decisions,
            "first-layer crossings bound": first_bound, "crossings bound": bound, "top bound": top,
            "top deletions checked": tested if top else 0, "knots needed at the top": needed}


def main(pilot):
    start = perf_counter()
    example = load(OUT / "h3_plain_P6_k0_2.json")
    original = knots(example["layers"]["2"])
    first_layer = knots(example["layers"]["1"])
    renamed_first = [change(t, 3) for t in first_layer]
    renamed = [change(t, 9) for t in original]
    units = parts(original)
    swapped_units = parts(renamed)
    assert [[change(t, 9) for t in u] for u in units] == swapped_units
    raw, eligible, forced = pools(original)
    raw_new, eligible_new, forced_new = pools(renamed)
    transported = [[change(t, 27) for t in sorted(p)] for p in eligible]
    assert forced == set(original) and forced_new == set(renamed)
    assert list(map(set, transported)) == eligible_new
    bindings = (configuration(original, list(map(sorted, eligible))),
                configuration(renamed, transported),
                configuration(renamed, list(map(sorted, eligible_new))))
    first_transport = {change(t, 27) for t in raw[0]}
    raw_overlap = first_transport & raw_new[0]
    pool_read = {
        "units in the same transported order": len(units),
        "raw candidates per original unit": list(map(len, raw)),
        "raw candidates per renamed unit": list(map(len, raw_new)),
        "raw candidates common after transport per unit":
            [len({change(t, 27) for t in p} & q) for p, q in zip(raw, raw_new)],
        "bound candidates per unit, both names": list(map(len, eligible)),
        "implied block triples among all 729, original and renamed": [len(forced), len(forced_new)],
        "bound candidates in precisely the transported order under native sorting":
            [sorted(q) == p for p, q in zip(transported, eligible_new)],
        "single-knot legal in the transported no-check pool only": min(first_transport - raw_overlap),
        "single-knot legal in the renamed no-check pool only": min(raw_new[0] - raw_overlap),
    }
    if pilot:
        results = [run_layer(m, random.Random(2), limit=1, do_thin=False) for m in bindings]
        assert [change(t, 27) for t in results[0]["grown"]] == results[1]["grown"]
        rejected = results[0]["first rejected stage"]
        rejected_read = bottom_reading(rejected, units[0])
        assert not rejected_read["gate"]
        for record, unit in zip(results, [units[0], swapped_units[0], swapped_units[0]]):
            reading = bottom_reading(record["grown"], unit)
            assert reading["gate"] and reading["crossings bound"] == len(unit)
        local_time = perf_counter() - start
        sample = bottom_reading(knots(example["rows"][0]["thinned list"]), original, first_layer, deletion_limit=4)
        assert sample["knots needed at the top"] == 4
        print(json.dumps({"pool": pool_read, "unit attempts, kept, refused and bound":
                          [r["units"] for r in results], "unit checks seconds": local_time,
                          "whole-stage and four deletions": sample, "seconds": perf_counter() - start,
                          "peak KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}))
        return

    rows = []
    for seed in (1, 2):
        stored = load(OUT / f"h3_plain_P6_k0_{seed}.json")["rows"]
        streams = [random.Random(seed) for _ in bindings]
        for reference in stored:
            own, carried, native = [run_layer(m, stream) for m, stream in zip(bindings, streams)]
            assert own["finished"] and carried["finished"]
            assert (own["grown"], own["thinned"]) == (knots(reference["knots list"]), knots(reference["thinned list"]))
            logged = [(r["attempts"], r["knots"], r["refused"].get("gate", 0), r["done"])
                      for r in reference["units"]]
            assert logged == own["units"] == carried["units"]
            assert own["deletions per pass"] == carried["deletions per pass"]
            for key in ("grown", "thinned"):
                assert [change(t, 27) for t in own[key]] == carried[key]
            row = {
                "seed": seed, "run": reference["run"], "original grown": len(own["grown"]),
                "original thinned": len(own["thinned"]), "matches saved lists and all unit logs": True,
                "attempts": [r[0] for r in logged], "gate refusals": sum(r[2] for r in logged),
                "deletions per pass, original and transported": own["deletions per pass"],
                "matches transported grown and thinned lists": True,
                "original thinned list SHA256": fingerprint(own["thinned"]),
                "transported thinned list SHA256": fingerprint(carried["thinned"]),
                "first accepted knot transported": carried["grown"][0],
                "first accepted knot after native sorting": next(iter(native["grown"]), None),
                "native sorting with same seed finished": native["finished"],
                "native sorting same grown list as transport": native["grown"] == carried["grown"],
                "native sorting same thinned set as transport":
                    set(native.get("thinned", [])) == set(carried["thinned"]),
                "native sorting stage sizes": [len(native["grown"]), len(native.get("thinned", []))],
            }
            for label, r, upper, first in (("original", own, original, first_layer),
                                            ("transported", carried, renamed, renamed_first),
                                            ("native sorting", native, renamed, renamed_first)):
                if r["finished"]:
                    row[label + " whole-stage thinned reading"] = bottom_reading(r["thinned"], upper, first)
            check = row["original whole-stage thinned reading"]
            assert check == row["transported whole-stage thinned reading"]
            assert check["gate"] and check["top bound"]
            assert check["first-layer crossings bound"] == 6 and check["crossings bound"] == 36
            assert check["knots needed at the top"] == reference["thinned"]["knots needed at the top"]
            if native["finished"]:
                row["native sorting thinned list SHA256"] = fingerprint(native["thinned"])
            rows.append(row)
    control = []
    renamed_no_check_pool = set.union(*raw_new)
    for file in sorted(OUT.glob("h3_plain_P6_none_*.json")):
        record = load(file)
        for row in record["rows"]:
            for key in ("knots list", "thinned list"):
                carried = [change(t, 27) for t in knots(row[key])]
                forbidden = [t for t in carried if t not in renamed_no_check_pool]
                control.append({"source": file.name, "run": row["run"], "list": key, "knots": len(carried),
                                "outside every recomputed no-check pool": len(forbidden),
                                "first in saved order": next(iter(forbidden), None)})
    result = {
        "exchange": "Exchange group names 1 and 2 at every height, keeping each within-group index.",
        "privacy": privacy_record(), "pool": pool_read, "bound growth and thinning": rows,
        "stored no-check lists after exchange": control,
        "equivariance": {
            "bound": "Uniform birth choice has the same law after transport. The equal candidate sets, corresponding unit order, invariant gate and binding tests, identical retry cap and uniform thinning order give a coupling at every step.",
            "native sorting": "Sorting the transported candidate lists again changes the map from random indices to knots. The same seed need not produce transported histories.",
            "no check": "The raw pool frees the named third group. Even the first step has different support when that pool is rebuilt after exchange.",
            "privacy": "A one-unit upper layer passes privacy vacuously. All permutations are reported in new-slot order with counts of private units and their knots.",
        },
        "coverage": "All eight saved P6² bound-arm rows re-grown with original, transported and native sorted pools. No fresh full no-check trajectory or full-check arm run.",
        "run": {
            "pilot": "One unit in each order and the whole saved 175-knot layer with four top deletions. The pilot took 0.023 s.",
            "forecast": "Under 30 s, allowing for nine units, eight rows, retries, thinning and whole-stage deletion checks.",
            "invocation from repository": "ulimit -v 2048000 && OMP_NUM_THREADS=1 .venv/bin/python -B research/STRICT-UP-20261203-001/referee-R1/rename.py",
        },
        "seconds": round(perf_counter() - start, 4), "peak KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    }
    (HERE / "rename.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"seconds": result["seconds"], "peak KiB": result["peak KiB"], "rows": len(rows)}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    main(parser.parse_args().pilot)
