"""Replay the closed source marks and their archived paid comparisons."""

from argparse import ArgumentParser
import json
from pathlib import Path
from runpy import run_path
from time import perf_counter

from pysat.solvers import Cadical195

from replay import (FREE, ROOT, T_SEAL, W16, clauses, cuts_ledger, digest, exact_read, get_bytes, later_origins,
                    law, literals, origins, pairs, require, roster, stage_gate)


def mapped(v, shifts):
    return v + sum(delta for start, delta in shifts if v >= start)


def translated(axes, shifts):
    return tuple(mapped(v, shifts) for v in axes)


def pay_layout(origin, role, layout, cut, alternates):
    base = roster(origin["base"])
    shifts = layout["shifts"]
    stage = roster(layout["roster"])
    n_base = len(base)
    lower = tuple(law(translated(k, shifts)) for i, k in enumerate(base) if i not in cut)
    initial_count = next((i for i, k in enumerate(stage) if k not in lower), len(stage))
    initial = stage[:initial_count]
    deferred = set(lower) - set(initial)
    require(initial == tuple(k for k in lower if k not in deferred), f"Unexpected lower laws in {role}")
    designated = origin.get("configuration", {}).get("D")
    if designated is None and "root_Q" in origin:
        designated = origin["base"][origin["cuts"]["omit_D"][0]]
    require(not deferred or designated is not None and deferred == {law(translated(designated, shifts))},
            f"Undeclared late starting law in {role}")
    laws = []
    for i, event in enumerate(origin["events"], n_base):
        if i not in cut:
            laws.append((event, law(translated(event["knot"], shifts))))
    private = {v for v, _, _ in layout["private_bits"]}
    require(tuple(k for k in stage if not (set(k) & private) and k not in deferred) == initial + tuple(k for _, k in laws)
            and deferred <= set(stage),
            f"The public laws in {role} differ from the literal retained chronology")
    actual_index, private_offers, old_checks = 0, [], 0
    prior = list(initial)
    available = set().union(*initial)
    used_alternates, late_lower = [], []
    with Cadical195(bootstrap_with=clauses(initial)) as board:
        for k in stage[initial_count:]:
            before = set(pairs(prior))
            offered = sorted(p for p in before if set(p) <= set(k))
            require(offered and k not in prior and set(k) - available <= {max(available)+1}, f"Unpaid or misspelled law in {role}")
            if set(k) & private:
                private_offers.append({"knot": k, "held_pairs": offered})
            elif k in deferred:
                late_lower.append({"knot": k, "held_pairs": offered, "prior_roster_size": len(prior)})
            else:
                event, expected = laws[actual_index]
                drawn = tuple(sorted(translated(event["held_pair"], shifts)))
                require(k == expected, f"Unexpected chronology in {role}")
                if drawn not in before:
                    alternate = alternates.get(event["birth"], {}).get(role)
                    require(alternate is not None and tuple(alternate) in before, f"Unpaid archived payer in {role}")
                    used_alternates.append({"birth": event["birth"], "drawn": drawn, "registered_alternate": alternate})
                actual_index += 1
            if set(k) <= available:
                require(board.solve(assumptions=literals(k, "000")), f"An old write was already constrained in {role}")
                old_checks += 1
            available.update(k)
            prior.append(k)
            for row in clauses((k,)):
                board.add_clause(row)
    gate = stage_gate(stage)
    require(gate["passes"] and actual_index == len(laws), f"A required {role} gate failed")
    return {"stage_sha256": digest(stage), "retained_actual_payers": actual_index, "old_uniform_before_checks": old_checks,
            "private_offers_with_all_held_pairs": private_offers, "registered_alternates_used": used_alternates,
            "deferred_starting_laws_paid": late_lower,
            "all_prefixes_certified": 1 + len(stage) - initial_count, "terminal_gate": gate}


def early_controls(origin):
    config = origin["configuration"]
    alternates = {12: {"omit_M": (3, 28)}} if origin["birth"] == 68 else {}
    routes = {role: (config["Q"], config["Q_words"]) for role in ("omit_M", "omit_D", "omit_J")}
    return origin["paid_layouts"], origin["cuts"], alternates, routes


def later_80_controls(origin):
    config = origin["routes"]
    routes = {role: (row["axes"], [link[role] for link in origin["alignment"].values()])
              for role, row in config.items()}
    routes["omit_M"] = routes["omit_D"]
    alternates = {a["birth"]: a["mapped_alternates"] for a in origin["ancestry_payment_exception"]}
    return origin["layouts"], origin["cuts"], alternates, routes


def later_58_controls(origin):
    path = Path("research") / (FREE + "T") / "calibration/science_source.py"
    get_bytes(T_SEAL, path)
    archived = run_path(str(ROOT / path))["origin"]()
    receipt = origin["T_receipt"]
    require(digest(archived["layouts"]) == receipt["layouts_sha256"] and archived["stage_sha256"] == receipt["stage_sha256"],
            "Archived T layout reconstruction differs from its sealed bytes")
    routes = {role: (receipt["R"], receipt["R_words"]) for role in ("omit_D", "omit_J", "omit_54", "fresh_null_54")}
    return archived["layouts"], archived["cuts"], {}, routes


def check(label, origin):
    began = perf_counter()
    loaders = {"4:68": early_controls, "5:49": early_controls, "4:80": later_80_controls, "5:58": later_58_controls}
    layouts, cuts, alternates, routes = loaders[label](origin)
    missing = set(origin["words"])
    marked = sorted(set(W16) - missing)
    reads = {}
    for role, layout in layouts.items():
        arm = pay_layout(origin, role, layout, set(cuts[role]), alternates)
        stage = roster(layout["roster"])
        target = translated(origin["axes"], layout["shifts"])
        words = exact_read(stage, target)
        returns = sorted(missing & set(words))
        if role in ("physical", "intact", "fresh_true", "fresh_true_80", "fresh_true_54", "fresh_true_58"):
            require(words == marked, f"An intact source control changes the table: {label} {role}")
        elif role != "omit_M" or label != "4:80":
            require(returns == sorted(missing), f"A signed source control differs: {label} {role}")
        control = None
        if role in routes:
            axes, absent = routes[role]
            control = sorted(missing & set(exact_read(stage, target, forbidden=(translated(axes, layout["shifts"]), absent))))
            if role not in ("omit_M", "bare_R") or label != "4:80":
                require(not control, f"An ancestor cut bypasses the reimposed reading in {label} {role}")
        arm.update(target=list(target), allowed=words, returned=returns, returned_with_route_reimposed=control)
        reads[role] = arm
    mates = {"4:68": (("bare_R", "fresh_null"),), "5:49": (("bare_R", "fresh_null"),),
             "4:80": (("bare_R", "fresh_null"), ("bare_80", "fresh_null_80")),
             "5:58": (("omit_54", "fresh_null_54"), ("omit_58", "fresh_null_58"))}
    for bare, fresh in mates[label]:
        require(reads[bare]["allowed"] == reads[fresh]["allowed"], f"Bare and fresh-neutral tables differ on {label}")
    return {"arms": reads, "private_null_matches": mates[label], "seconds": perf_counter() - began}


if __name__ == "__main__":
    app = ArgumentParser(description=__doc__)
    app.add_argument("--label")
    app.add_argument("--output", type=Path)
    args = app.parse_args()
    known, _ = cuts_ledger()
    index = next(body for path, (body, _) in known.items() if path.endswith("/census.json"))
    early = tuple(origins(index))
    rows = {}
    for label, origin, _, _, _ in early + tuple(later_origins(early)):
        if args.label is None or label == args.label:
            rows[label] = check(label, origin)
            print(label, [(name, len(arm["allowed"])) for name, arm in rows[label]["arms"].items()],
                  round(rows[label]["seconds"], 3), flush=True)
    result = {"solver": "Cadical195", "target": "closed source-control tapes and rosters, no target continuations", "marks": rows, "new_growth_draws": 0}
    if args.output:
        with args.output.open("x") as output:
            json.dump(result, output, indent=2)
            output.write("\n")
