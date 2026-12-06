"""Same-criterion sensitivity for every capped ordinary birth in the fixed sample."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Glucose4

from frame_audit import ROOT, digest, require
from intervals import weighted_interval
from job import ARTIFACT, HERE, bind_files, git_bytes, load_evaluate, release, write_once


INDEX = (HERE / "sensitivity.json").relative_to(ROOT).as_posix()
SELF = Path(__file__).resolve().relative_to(ROOT).as_posix()
SETTINGS = HERE / "settings.json"
OUTPUT = ARTIFACT / "sensitivity"
LIMITS = {"colorings_per_pair": 16384, "distinct_quartets": 400000, "conflicts_per_query": 1000000,
          "backgrounds_per_comparison": 4096, "original_private_measurement": True}
PLAN = None


def signed_blob(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw)), sha256(raw).hexdigest()


def load_index():
    aggregate, summary_hash = signed_blob(ARTIFACT / "population.json.gz")
    require(aggregate["clock"] == [32, 512], "This sensitivity is bound to the original C horizon")
    rows = []
    for arm, subtotal in aggregate["native"]["source_groups"].items():
        require(subtotal["completed"] == subtotal["planned"] == 128 and not subtotal["missing_families"],
                "Only the complete frozen native sample supplies the capped cells")
        for family in subtotal["families"]:
            case = family["case"]
            path = ARTIFACT / "native" / f"{case.removeprefix('native-')}.json.gz"
            original, family_hash = signed_blob(path)
            require(family_hash == family["sha256"] and original["case"] == case,
                    "An original scientific family changed since aggregation")
            for key, read in original["accepted_birth_reads"].items():
                if read["read"]["status"] != "unresolved":
                    continue
                act = read["read"]["actual_offer"]
                rows.append({"case": case, "birth": act["birth"], "raw": act["raw_draw"], "knot": act["knot"],
                             "payer": act["held_pair"], "stage_sha256": act["stage_sha256"], "read_key": key,
                             "primary_family": path.relative_to(ROOT).as_posix(), "primary_family_sha256": family_hash,
                             "physical": original["physical"], "lower": original["lower"],
                             "unresolved_reasons": read["read"]["unresolved_reasons"]})
    rows.sort(key=lambda row: (row["case"], row["birth"]))
    require(len(rows) == 11 and len({r["case"] for r in rows}) == 10
            and all(r["unresolved_reasons"] == ["quartet_budget"] for r in rows), "The original capped-birth index is not the exact eleven")
    return {"input_population_sha256": summary_hash, "clock": aggregate["clock"], "scope": "all eleven native quartet-budget births",
            "new_draws": 0, "observer": json.loads(SETTINGS.read_bytes())["observer"],
            "same_event_limits": LIMITS, "mathematical_prefilter": "shared preclose private rows for both chosen closing operands",
            "unfinished_rows_stay_unresolved": True, "rows": rows}


def support_necessary(base, prior, act):
    """Check a necessary condition of a disappearing word with unmeasured outputs."""
    roster = tuple(map(tuple, base)) + tuple(tuple(r["knot"]) for r in prior)
    before_width = max(max(k) for k in roster) + 1
    joining = tuple(v for v in act["knot"] if 27 <= v < before_width)
    require(act["third"] < before_width and len(joining) >= 2, "A sensitivity case is not an old-name closing with two grown outputs")
    clauses = [clause for k in roster for clause in ([v + 1 for v in k], [-v - 1 for v in k])]
    rows, open_pairs = [], []
    with Glucose4(bootstrap_with=clauses) as board:
        for a, b in combinations(joining, 2):
            c, = set(act["knot"]) - {a, b}
            joined = a, b
            if any(set(joined) <= set(k) for k in roster):
                rows.append({"outputs": joined, "other": c, "prior_cooccurrence": True})
                continue
            lists = [tuple((i, tuple(x for x in k if x != h)) for i, k in enumerate(roster) if h in k and c not in k)
                     for h in joined]
            passed = None
            n_checks = 0
            for (left_index, left), (right_index, right) in product(*lists):
                n_checks += 1
                units = [-(a + 1), -(b + 1), -(c + 1), *(v + 1 for v in sorted(set(left + right)))]
                if board.solve(assumptions=units):
                    model = sum(1 << (v - 1) for v in board.get_model() if 0 < v <= before_width)
                    require(all(len({model >> v & 1 for v in k}) == 2 for k in roster), "A support witness violates retained physical history")
                    passed = {"private_laws": [left_index, right_index], "state_hex": hex(model), "signed_assumptions": units}
                    open_pairs.append(joined)
                    break
            rows.append({"outputs": joined, "other": c, "prior_cooccurrence": False,
                         "private_law_indices": [[i for i, _ in side] for side in lists],
                         "tested_support_pairs": n_checks, "common_preclose_support": passed})
    return {"possible_output_pairs": open_pairs, "before_stage_sha256": digest(roster), "rows": rows}


def setup(params):
    global PLAN
    seal = release(params["seal"])
    inputs = bind_files(seal, [INDEX, SELF])
    frozen = json.loads(git_bytes(seal, INDEX))
    require(frozen == load_index(), "The native subset, limits or recorded source prefixes changed")
    observer = bind_files(frozen["observer"]["seal"], frozen["observer"]["files"])
    PLAN = {"input": frozen, "authority": {"frozen": inputs, "observer": observer},
            "evaluate": load_evaluate(frozen["observer"])}


def cases():
    require(PLAN is not None, "The exact adjudication needs its separately sealed native index")
    for row in PLAN["input"]["rows"]:
        yield f'{row["case"]}-b{row["birth"]:02d}', row


def run(case_id, case):
    require(PLAN is not None and case in PLAN["input"]["rows"] and case_id == f'{case["case"]}-b{case["birth"]:02d}',
            "An unregistered physical birth was supplied to same-criterion adjudication")
    destination = OUTPUT / f"{case_id}.json.gz"
    started = perf_counter()
    if not destination.is_file():
        original, status_hash = signed_blob(ROOT / case["primary_family"])
        stored, physical_hash = signed_blob(ROOT / case["physical"]["path"])
        require(status_hash == case["primary_family_sha256"] and physical_hash == case["physical"]["sha256"]
                and original["accepted_birth_reads"][case["read_key"]]["read"]["status"] == "unresolved"
                and stored["lower"] == case["lower"], "The exact original unresolved event or native tape changed")
        base_raw = git_bytes(case["lower"]["seal"], case["lower"]["path"])
        require(sha256(base_raw).hexdigest() == case["lower"]["sha256"], "The original lower pointer changed")
        base = json.loads(gzip.decompress(base_raw))["real_start"]
        require(digest(base) == case["lower"]["lower_sha256"], "The exact archived lower used by this ordinary path changed")
        ev = stored["stage"]["accepted_events"]
        prior, act = tuple(ev[:case["birth"] - 1]), ev[case["birth"] - 1]
        require((act["birth"], act["raw_draw"], act["stage_sha256"], act["held_pair"], act["knot"]) ==
                (case["birth"], case["raw"], case["stage_sha256"], case["payer"], case["knot"])
                and digest(prior + (act,)) == case["read_key"], "A supplementary closing is detached from its original paid path")
        support = support_necessary(base, prior, act)
        if not support["possible_output_pairs"]:
            result = {"status": "absent", "reason": "no_common_private_support_for_any_first_joint_paid_pair"}
        else:
            result = PLAN["evaluate"](base, prior, act, limits=LIMITS)
        require(result["status"] in ("absent", "qualified", "unresolved"), "A shared B classifier produced an unrecognized result")
        write_once(destination, {"case": case_id, "input": case, "authority": PLAN["authority"], "new_draws": 0,
                                "shared_private_support": support, "result": result, "seconds": perf_counter() - started})
    verified, receipt_hash = signed_blob(destination)
    require(verified["case"] == case_id and verified["input"] == case and verified["authority"] == PLAN["authority"],
            "A completed sensitivity cell was produced on another immutable assignment")
    return {"case": case_id, "file": destination.relative_to(ROOT).as_posix(), "sha256": receipt_hash,
            "status": verified["result"]["status"], "seconds": verified["seconds"]}


def report(seal):
    setup({"seal": seal})
    root_rows = defaultdict(list)
    done, absent = [], []
    for name, case in cases():
        file = OUTPUT / f"{name}.json.gz"
        if file.is_file():
            data, checksum = signed_blob(file)
            require(data["input"] == case and data["authority"] == PLAN["authority"] and data["new_draws"] == 0,
                    "A sensitivity cell changed its outcome authority")
            result = data["result"]["status"]
            done.append({"case": name, "status": result, "file": file.relative_to(ROOT).as_posix(), "sha256": checksum})
        else:
            result = "unresolved"
            absent.append(name)
        root_rows[case["case"]].append(result)
    original, _ = signed_blob(ARTIFACT / "population.json.gz")
    lower, upper = [], []
    for arm in original["native"]["source_groups"].values():
        for family in arm["families"]:
            statuses = root_rows[family["case"]]
            first = "qualified" in statuses or family["verified_mass"] == [1, 1]
            current = first or "unresolved" in statuses
            require(statuses or family["verified_mass"] == family["possible_mass"], "A capped family is absent from the sensitivity index")
            lower.append(int(first))
            upper.append(int(current))
    out = {"science_seal": release(seal), "new_draws": 0, "primary_interval": original["native"]["cohort_interval"],
           "supplementary_interval": weighted_interval(lower, upper), "native_confirmed_families": sum(lower),
           "native_possible_families": sum(upper), "tested": done, "no_result": absent,
           "dispositions": dict(Counter(x["status"] for x in done))}
    path = OUTPUT / "aggregate.json.gz"
    checksum = write_once(path, out)
    print(json.dumps({"dispositions": out["dispositions"], "no_result": absent, "file": str(path), "sha256": checksum,
                      "supplementary_interval": out["supplementary_interval"]}, indent=2))


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    modes = cli.add_mutually_exclusive_group(required=True)
    modes.add_argument("--index", action="store_true")
    modes.add_argument("--report")
    args = cli.parse_args()
    if args.index:
        target = ROOT / INDEX
        with target.open("x") as out:
            json.dump(load_index(), out, indent=2, sort_keys=True)
            out.write("\n")
    else:
        report(args.report)
