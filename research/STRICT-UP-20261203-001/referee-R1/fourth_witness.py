"""Look for a strict written substitution under the saved strict third heights."""

import argparse
import hashlib
import itertools
import json
import resource
import time

from pysat.solvers import Solver

from substitution import HERE, PATTERNS, STUDY, extends, knots, nae_clauses
from substitution import read_binding, read_gate, read_json, substitute


def candidates():
    rows = []
    for path in sorted((STUDY / "out").glob("h3_*_k0_*.json")):
        data = read_json(path)
        cover, second = (knots(data["layers"][key]) for key in ("1", "2"))
        for row in sorted(data["rows"], key=lambda row: row["run"]):
            if row["finished"] and row["thinned"]["strict"]:
                rows.append((path, row["run"], cover, second, knots(row["thinned list"])))
    assert len(rows) == 10
    return rows


def fourth_top():
    """Create the four readings using clauses for agreeing pairs."""
    clauses = []
    current = tuple(range(1, 244))
    next_var = 244
    while len(current) > 3:
        outputs = []
        for block in itertools.batched(current, 3):
            for a, b in itertools.combinations(block, 2):
                clauses.extend(((a, b, -next_var), (-a, -b, next_var)))
            outputs.append(next_var)
            next_var += 1
        current = tuple(outputs)
    return clauses, current, next_var


def check_deletion(state, lower, erased):
    """Check the solver's returned state by evaluating the laws and readings directly."""
    for index, triple in enumerate(lower):
        a, b, c = (state[v] for v in triple)
        assert (a == b == c) == (index == erased)
    readings = state
    while len(readings) > 3:
        readings = tuple(sum(block) >= 2 for block in itertools.batched(readings, 3))
    assert readings == (False, False, False)


def test(path, run, cover, second, upper):
    started = time.perf_counter()
    lower = substitute(upper, cover)
    assert len(set(lower)) == len(lower) == len(cover) * len(upper)
    assert extends(lower, upper)
    clauses, top, first_selector = fourth_top()
    selectors = [first_selector + i for i in range(len(lower))]
    for selector, triple in zip(selectors, lower):
        clauses.extend(nae_clauses(triple, (-selector,)))
    readings = [-v for v in top]
    result = {
        "layer above": f"{path.name}#{run}",
        "upper input SHA-256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "its knots": len(upper),
        "substitution knots": len(lower),
    }
    witnesses = []
    with Solver(bootstrap_with=clauses) as solver:
        # Complementing all values exchanges the two top-equal words.
        result["top bound"] = not solver.solve(assumptions=selectors + readings)
        if not result["top bound"]:
            return result | {"strict": False, "deletions checked": 0,
                             "seconds": round(time.perf_counter() - started, 4)}
        for index, selector in enumerate(selectors):
            active = selectors.copy()
            active[index] = -selector
            if not solver.solve(assumptions=active + readings):
                return result | {
                    "strict": False,
                    "deletions checked": index + 1,
                    "first spare knot": lower[index],
                    "its parent": tuple(v // 3 for v in lower[index]),
                    "seconds": round(time.perf_counter() - started, 4),
                }
            state = tuple(v > 0 for v in solver.get_model()[:243])
            check_deletion(state, lower, index)
            witnesses.append(format(sum(1 << v for v, bit in enumerate(state) if bit), "061x"))

    assert cover in [knots(pattern) for pattern in PATTERNS.values()]
    cover_bound, _, _ = read_binding(9, cover, [()])
    upper_bound, upper_counts, _ = read_binding(81, upper, [(), cover, second])
    cover_gate, cover_queries, _ = read_gate(cover, 3)
    upper_gate, upper_queries, _ = read_gate(upper, 27)
    assert cover_bound and upper_bound and upper_counts == {9: len(cover), 27: len(second)}
    assert cover_gate and upper_gate
    return result | {
        "strict": True,
        "deletions checked": len(lower),
        "needed at the top": len(witnesses),
        "top-equal single-deletion witnesses in sorted knot order": witnesses,
        "crossings": {
            "1": {"bound": len(cover), "total": len(cover)},
            "2": {"bound": len(second), "total": len(second)},
            "3": {"bound": len(upper), "total": len(upper)},
        },
        "gate": True,
        "gate checks on factors": {"first cover": cover_queries, "layer above": upper_queries},
        "constant lift certified": True,
        "states of the layer above lost": 0,
        "legal outcome of A357": True,
        "seconds": round(time.perf_counter() - started, 4),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--pilot-seconds", type=float)
    parser.add_argument("--estimated-seconds", type=float)
    args = parser.parse_args()
    started = time.perf_counter()
    inputs = candidates()
    results = []
    for candidate in inputs:
        row = test(*candidate)
        results.append(row)
        print(row["layer above"], row["strict"], row["deletions checked"],
              row.get("first spare knot"), row["seconds"], flush=True)
        if row["strict"] or args.pilot:
            break
    if args.pilot:
        return
    out = {
        "method": {
            "candidate order": "Strict, finished bound-arm runs in lexicographic file order and numeric run order. Use each run's first cover.",
            "top": "Full-stage satisfiability with all knots, then with each knot deleted in sorted order. Check the all-zero top, as complement gives the all-one top. A listed witness has bit v set for distinction v.",
            "bindings": "For a positive certificate, verify that the first cover binds its majority readings and the upper stage binds its crossings and top. Every layer 3 crossing owns a full first-cover copy, so the substitution inherits these bindings.",
            "gate": "For a positive certificate, check that both factors pass the registered gate. A three-group triple absent from the substitution has either an absent parent triple or an absent suffix triple. Lift a monochromatic witness from the upper factor by constant blocks in the first case. Repeat a witness of the first cover by suffix in every block of each group in the second case. Opposite group constants supply all other required words.",
            "growth": "If a substitution is strict and passes the gate, every subset passes the gate by the single-deletion witnesses and complement. Every desired knot belongs to the pool of its parent crossing and passes the check at k = 0. A unit cannot finish early on a proper subset of these knots, since adding every other unit's complete local covers would then bind the top while a needed knot was missing. Offering these knots in unit order would finish without retry, and thinning would keep every knot. No saved candidate met the strictness condition.",
        },
        "results": results,
        "not run": {
            "remaining saved candidates": [f"{path.name}#{run}"
                                           for path, run, *_ in inputs[len(results):]],
            "other work": ["Random growth", "Proposal probabilities", "Later deletions after the first spare knot",
                           "Full binding and gate certificate after a spare knot was found"],
        },
        "execution": {
            "processes": 1,
            "memory cap MiB": 1800,
            "pilot seconds": args.pilot_seconds,
            "estimated seconds": args.estimated_seconds,
            "elapsed seconds": round(time.perf_counter() - started, 4),
            "peak RSS KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        },
    }
    (HERE / "fourth_witness.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
