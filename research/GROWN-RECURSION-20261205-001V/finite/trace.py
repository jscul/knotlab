"""Certify the six declared two-write rules from U's shortened source."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import gzip
import json
import os
from pathlib import Path
import resource
from subprocess import check_output
import sys
from time import perf_counter
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREFIX = "GROWN-RECURSION-20261205-001"
DESIGN = "42f109facf660b858ab10fb7f527cfeb2ecdf64a"
PLAN = Path("proofs", PREFIX + "V", PREFIX + "V-P001_upper_alternation/plan.md")
U = "aec7d426c17903902204fac3f81470f8c8ba6cb4"
U_FAMILY = Path("proofs", PREFIX + "U", PREFIX + "U-P001_grown_pair")
O_CODE = "ff266428346e0ea60695aa052bc02deb2f7c0e46"
O_LONG = "2866783e754a9d3479d8fdef21d1304b3ed261f1"
O_FINITE = Path("research", PREFIX + "O", "finite")
OLDER = (28, 29, 32, 35)
RETAINED = (28, 32, 35)
CURRENT = (28, 44, 32, 35)
WORDS = ("0000", "1111")
A = 36
RULES = tuple(product((40, 42), RETAINED))
SHORT = 4
SOURCE_AGE = 56


def require(test, message):
    if not test:
        raise ValueError(message)


def frozen(seal, path):
    raw = check_output(["git", "show", f"{seal}:{path.as_posix()}"], cwd=ROOT)
    return raw, {"seal": seal, "path": path.as_posix(), "sha256": sha256(raw).hexdigest()}


def bound(seal, path):
    raw, reference = frozen(seal, path)
    require((ROOT / path).read_bytes() == raw, f"The bound file changed: {path}")
    return reference


def load(seal, path, name):
    ref = bound(seal, path)
    spec = spec_from_file_location(name, ROOT / path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, ref


def read(seal, path):
    data, reference = frozen(seal, path)
    return json.loads(gzip.decompress(data) if path.suffix == ".gz" else data), reference


def limit():
    resource.setrlimit(resource.RLIMIT_AS, (3 * 1024**3, 3 * 1024**3))
    aff = os.sched_getaffinity(0)
    os.sched_setaffinity(0, {min(aff)})


def interfaces():
    o, short = load(O_CODE, O_FINITE / "replay.py", "v_older_finite")
    with patch.dict(sys.modules, {"replay": o}):
        compact, long = load(O_LONG, O_FINITE / "through_twenty.py", "v_older_compact")
    require(o.SLOT == 1 and len(CURRENT) == 4, "The inherited one-slot reader changed")
    return o, compact, (short, long)


def source(o):
    """Recheck the sealed U compressed positive, with no V writes."""
    began = perf_counter()
    u, u_code = load(U, U_FAMILY / "check.py", "v_u_replay")
    receipt, u_data = read(U, U_FAMILY / "result.json")
    plan = bound(DESIGN, PLAN)
    u_source, u_reader, unedited, _ = u.inputs()
    matches = [row for row in receipt["cases"] if row["omitted_actual_ages"] == [55, 57]]
    require(len(matches) == 1 and receipt["new_raw_draws"] == 0, "The selected U source is not a unique closed case")
    known, = matches
    prior = u.run_case(u_source, u_reader, unedited, (55, 57), u_reader.sat.gate_book())
    for key in ("physical_stage_sha256", "readings", "complete_paid_layouts", "matched_newest_enrollment"):
        require(o.json_value(prior[key]) == known[key], f"The archived U source check differs at {key}")
    require(prior["wholly_grown_writes"] and all(row["fully_qualified"] for row in prior["readings"])
            and all(row["passes"] for row in prior["payment_and_gate"].values()), "The shortened source failed qualification")
    stage, names, rows, _ = u.retain(unedited, (55, 57))
    base = unedited["base"]
    require(names[45] == 44 and len(stage) == len(base) + SOURCE_AGE
            and tuple(row["knot"] for row in rows) == ((35, 36, 44), (29, 35, 44)),
            "U's canonical fresh-name order changed")
    # Keep the archival label for provenance only. Its compact physical birth is 56.
    renamed = {"omit_58": "omit_56", "fresh_true_58": "fresh_true_56", "fresh_null_58": "fresh_null_56"}
    layouts = {renamed.get(role, role): arm for role, arm in known["complete_paid_layouts"].items()}
    cuts = {role: tuple(unedited["cuts"][role]) for role in u.EARLIER_ROLES}
    cuts.update(omit_56=(len(stage) - 1,), fresh_true_56=(), fresh_null_56=(len(stage) - 1,))
    routes = {"omit_56": {"axes": CURRENT, "holder": 44, "birth": 56},
              "omit_54": {"axes": OLDER, "holder": 28, "birth": 54},
              "omit_J": {"axes": OLDER, "holder": None, "birth": 8},
              "omit_D": {"axes": OLDER, "holder": None}}
    alignment = {word: {role: (word if role == "omit_56" else older) for role in routes}
                 for word, older in zip(WORDS, u.R_WORDS, strict=True)}
    refs = {"U_checker": u_code, "U_result": u_data, "V_plan": plan}
    origin = {"birth": SOURCE_AGE, "archived_current_mark_birth": 58, "stage": stage, "base": base,
              "stage_sha256": o.sat.stamp(stage), "axes": CURRENT, "words": WORDS, "cuts": cuts, "routes": routes,
              "alignment": alignment, "layouts": layouts, "neutral_roles": {"fresh_null_54": "omit_54", "fresh_null_56": "omit_56"},
              "old_configuration": {"M": 54, "K": 56, "J": 8, "D_index": 11, "D": base[11], "Q": OLDER},
              "references": refs}
    branch = o.RuleHistory(origin)
    width = o.engine.source.width(stage)
    o.sat.verify_maps(stage, branch.cuts, branch.arms, width)
    holds = {}
    for role, arm in branch.arms.items():
        pair = arm.names((A, 44))
        donors = tuple(i for i, law in enumerate(arm.stage) if set(pair) < set(law))
        require(donors, "The closed U source lacks the first common proposed introduction payer")
        holds[role] = {"mapped_pair": pair, "donor_positions": donors, "stage_sha256": o.sat.stamp(arm.stage)}
    return origin, {"birth": SOURCE_AGE, "archived_birth": 58, "source_opening_pair": (A, 44),
                    "holds": holds, "source": origin["stage_sha256"], "assembled_sha256": o.sat.stamp(origin),
                    "calibration_seconds": perf_counter() - began, "new_writes": 0}


def schedule(o, compact, origin, rule, cap, book=None):
    """Replay one fixed schedule, including enrollment at the terminal passing rung."""
    begin = perf_counter()
    branch = o.RuleHistory(origin, gate=book)
    steps, failure = [], None
    for rung in range(1, cap + 1):
        started = perf_counter()
        u = branch.axes[o.SLOT]
        v = o.engine.source.width(branch.stage)
        partner = rule[(rung - 1) % 2]
        intro, close = tuple(sorted((A, u, v))), tuple(sorted((partner, u, v)))
        require(min(intro + close) >= 27 and A != u and partner != u, "A candidate changes the all-grown physical schedule")
        axes = RETAINED + (v,)
        expected = ("0100", "1011") if rung % 2 else WORDS
        display = ("0001", "1110") if rung % 2 else WORDS
        row = {"rung": rung, "source_age": branch.age, "retiring": u, "incoming": v, "closing_partner": partner,
               "display_axes": axes, "display_expected_loss": display, "introduction": branch.append(intro, (A, u))}
        steps.append(row)
        if not row["introduction"]["passes"]:
            failure = o.failure_at(row["introduction"], "introduction")
            break
        before = branch.stage
        row["closing"] = branch.append(close, (u, v))
        if not row["closing"]["passes"]:
            failure = o.failure_at(row["closing"], "closing")
            break
        actual_axes = o.m.replace(branch.axes, o.SLOT, v)
        result = branch.verify_after(before, actual_axes, expected)
        if not result["passes"]:
            failure = {"at": "signed_or_fixed_original" if result["exact_reading"] else "reading",
                       "birth": branch.age, "specified_payer": (u, v), "knot": close, "receipt": result}
            break
        row["reading"] = compact.signed_receipt(result)
        all_lifts = branch.paid_lifts(result["signed"])
        row["full_paid_projection"] = compact.exact_paid_projection(branch)
        row["whole_restoration_lifts"] = {role: {"sha256": compact.digest(value), "counts_by_word": {
            word: len(models) for word, models in value["paid_models"].items()}} for role, value in all_lifts.items()}
        prep = branch.prepare(actual_axes, expected, result["signed"], close, (u, v))
        row["newest_fork"] = compact.compact_preparation(prep)
        if not prep["preparation"]["passes"]:
            failure = o.preparation_failure(prep)
            break
        require(len(branch.arms) == len(origin["layouts"]) + 3 * rung, "A local comparison was skipped")
        row.update(ending_stage_sha256=o.sat.stamp(branch.stage), enrolled_roles=len(branch.arms), seconds=perf_counter() - started)
    result = {"rule": rule, "limit": cap, "completed_and_enrolled": sum("seconds" in row for row in steps),
              "first_break": failure, "ending_birth": branch.age, "steps": steps,
              "strict_mates_all_pass": all(row["reading"]["strict_all_mates_pass"] for row in steps if "seconds" in row),
              "seconds": perf_counter() - begin}
    if failure is None:
        result["endpoint"] = branch.export(origin["references"])
    return result


def short_report(item):
    failure = item["first_break"]
    return {"rule": item["rule"], "completed_and_enrolled": item["completed_and_enrolled"], "ending_birth": item["ending_birth"],
            "first_break": None if failure is None else {key: value for key, value in failure.items() if key != "receipt"},
            "terminal_roles": len(item["endpoint"]["layouts"]) if "endpoint" in item else None, "seconds": item["seconds"]}


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("calibration", "short"))
    args = cli.parse_args()
    limit()
    o, compact, inherited = interfaces()
    root, certificate = source(o)
    root["references"]["O_kernels"] = inherited
    code = sha256(Path(__file__).read_bytes()).hexdigest()
    if args.mode == "calibration":
        calibration = {"proof": certificate, "implementation_sha256": code, "references": root["references"],
                       "prior_estimate_for_selected_20_seconds": 125, "available_memory_bytes": 3 * 1024**3,
                       "new_draws": 0, "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
        with (HERE / "calibration.json").open("xb") as out:
            out.write((json.dumps(calibration, indent=2) + "\n").encode())
        print(json.dumps(calibration, separators=(",", ":")), flush=True)
        return
    checked = json.loads((HERE / "calibration.json").read_bytes())
    require(checked["implementation_sha256"] == code and checked["proof"]["assembled_sha256"] == certificate["assembled_sha256"],
            "The four-rung check needs a closed calibration of exactly this source and code")
    result_file = HERE / "screen.json.gz"
    require(not result_file.exists(), "The six-schedule study already has an immutable result")
    began = perf_counter()
    book = o.sat.gate_book()
    tested = []
    for rule in RULES:
        result = schedule(o, compact, root, rule, SHORT, book=book)
        tested.append(result)
        print(json.dumps(short_report(result), separators=(",", ":")), flush=True)
    completed = [short_report(result) for result in tested]
    result = {"source": root, "source_proof": certificate, "implementation_sha256": code, "rule_count": len(RULES),
              "short_results": tested, "passed_rules": [row["rule"] for row in completed if row["first_break"] is None],
              "summary": completed, "production_seconds": perf_counter() - began, "new_draws": 0,
              "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
              "stop_counts": dict(Counter(row["first_break"]["at"] if row["first_break"] else "four_complete" for row in completed))}
    receipt = o.persist(result_file, result, exclusive=True)
    print(json.dumps({"result": str(result_file), "sha256": receipt, "passed_rules": result["passed_rules"],
                      "seconds": result["production_seconds"]}, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
