"""Exhaust a necessary parent sign check over the unchanged physical role menu."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import product
import gzip
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Glucose4, Minisat22

from zero_step_job import PLAN, ROOT, clauses, enforce, input_certificate, load_case, write_output
from role_menu import laws, parent_menu


def signed_pin(variable, value):
    return variable+1 if value else -(variable+1)


def whole_sign_menu(n, base, source, accepted=None):
    counts = Counter()
    old_body = None
    board = None
    root = clauses(base)
    focus = tuple(signed_pin(v, b) for v, b in source.pins)
    oppose = source.held_sign
    checked = set()
    seen = {}
    seal = sha256()
    started = perf_counter()
    try:
        for candidate in parent_menu(base, source, n):
            if candidate in checked:
                counts["duplicate_raw_spellings"] += 1
                continue
            checked.add(candidate)
            counts["distinct_raw_spellings"] += 1
            raw = laws(candidate.moves)
            seal.update((json.dumps(candidate.moves, separators=(",", ":")) + "\n").encode())
            expected_focus = tuple(signed_pin(v, int(b)) for v, b in zip(candidate.axes[:-1], candidate.losses[0][:-1], strict=True))
            g = candidate.output
            enforce(focus == expected_focus and int(candidate.losses[0][-1]) != oppose
                    and all(g not in k for k in raw[:-2]) and all(g in k for k in raw[-2:]), "The two final branch moves changed the suite of signed tests")
            body = raw[:-2]
            if body != old_body:
                if board:
                    board.delete()
                board = Minisat22(bootstrap_with=root + clauses(body))
                old_body = body
                memo = {}
                counts["prior_subproblems"] += 1

            def compatible(variables):
                key = tuple(sorted(set(variables)))
                if key not in memo:
                    memo[key] = board.solve(assumptions=[*focus, *(signed_pin(v, oppose) for v in key)])
                return memo[key]

            intro, close = (tuple(v for v in k if v != g) for k in raw[-2:])
            pre = any(compatible((v,)) for v in intro)
            post = any(compatible((v, w)) for v, w in product(intro, close)) if pre else False
            verdict = "isolated_signed_word_passes" if pre and not post else "prematurely_lost" if not pre else "survives_the_parent_close"
            counts[verdict] += 1
            if verdict == "isolated_signed_word_passes" and accepted is not None:
                accepted.append(candidate)
            if verdict not in seen:
                # Direct literal boards cross-check the two-clause reduction and
                # the complement on one complete tape of every observed verdict.
                wanted = signed_pin(g, 1-oppose)
                for kept, predicted in ((raw[:-1], pre), (raw, post)):
                    with Glucose4(bootstrap_with=root + clauses(kept)) as other:
                        enforce(all(other.solve(assumptions=[s*p for p in (*focus, wanted)]) == predicted for s in (1, -1)),
                                "The direct literal solver disagrees with the reduced sign condition")
                seen[verdict] = {"moves": candidate.moves, "measured": candidate.axes, "signed_losses": candidate.losses,
                                 "both_before_and_after_sign_queries_verified_independently": True}
    finally:
        if board is not None:
            board.delete()
    enforce(sum(counts[k] for k in ("isolated_signed_word_passes", "prematurely_lost", "survives_the_parent_close"))
            == counts["distinct_raw_spellings"], "The complete menu did not partition")
    return {"counts": counts, "parent_type": source.family, "source_parent_id": source.parent_id, "role_menu_sha256": seal.hexdigest(),
            "sign_examples": seen, "complete": True, "logical_family_refusal": not counts["isolated_signed_word_passes"],
            "seconds": perf_counter()-started}


def check_unsettled(path):
    locked = json.loads(PLAN.read_bytes())
    raw = path.read_bytes()
    old = json.loads(gzip.decompress(raw))
    row = locked["cases"][old["ordinal"]-1]
    result, = old["baseline"]["replay"]["results"]
    enforce(not old["all_registered_spellings_settled"] and old["baseline"]["outcome"] != "paid_top", "This case already has a disposition")
    signed, binding = input_certificate(ROOT / row["path"], row["sha256"])
    base = tuple(map(tuple, signed["base"]))
    (left, right), _, _ = load_case(signed["passing_candidates"][0], signed["n"], base)
    roles = left, right
    analyses = []
    for side, observed in enumerate(result.get("parent_sides", ())):
        if observed["counts"].get("fully_controlled_parent"):
            continue
        grades = whole_sign_menu(signed["n"], base, roles[side])
        analyses.append({"parent_side": side, **grades})
        if grades["logical_family_refusal"]:
            break
    return {"ordinal": row["ordinal"], "case_id": row["case_id"], "source": binding,
            "bounded_paid_receipt_sha256": sha256(raw).hexdigest(), "parent_sign_sweeps": analyses,
            "logical_family_refusal": any(a["logical_family_refusal"] for a in analyses), "new_native_draws": 0}


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("receipt", type=Path)
    cli.add_argument("--output", required=True, type=Path)
    opts = cli.parse_args()
    evidence = check_unsettled(opts.receipt)
    print(json.dumps({"ordinal": evidence["ordinal"], "sha256": write_output(opts.output, evidence),
                      "logical_family_refusal": evidence["logical_family_refusal"],
                      "menus": [{"side": a["parent_side"], "counts": a["counts"], "seconds": a["seconds"]}
                                for a in evidence["parent_sign_sweeps"]]}))
