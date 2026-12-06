"""Read sealed A prefixes. The pilot authorizes only the two nominated later stages."""

from argparse import ArgumentParser
from collections import Counter
from functools import cache
import gzip
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter

import census


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
PARENT = "GROWN-RECURSION-20261205-001A"
FAMILY = Path(PARENT) / f"{PARENT}-E001_free"
SCIENCE = "47e9b9bc00743268ea4eabe4e521611ef6acf05d"
STATIC = "2c22ba9733989e67a9dcc9f9e28c8c138f71a558"
DESIGN = "5e574466449503db4b5decf645cfe4d7d7086d0c"
PLAN = Path("research") / TICKET / "preregistration.md"
CALIBRATION = ROOT / "research" / TICKET / "calibration"
PILOT = {6: (112,), 7: (104,)}
END = 146


def load_static():
    relative = Path("research") / PARENT / "one_birth_payment/check.py"
    raw = check_output(["git", "show", f"{STATIC}:{relative.as_posix()}"], cwd=ROOT)
    path = ROOT / relative
    census.need(path.read_bytes() == raw, "The ancestor's paid chronology implementation differs from its seal")
    spec = spec_from_file_location("b391_allholder_prior_payment", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@cache
def inputs():
    ancestor = load_static()
    stops, stop_refs = ancestor.negative_stops(SCIENCE)
    code = stops[0]["code_seal"]
    physical = ancestor.module("allholder_physical", code, Path("experiments") / FAMILY / "physical.py")
    reader = ancestor.module("allholder_reading", code, Path("experiments") / FAMILY / "reading.py")
    _, older = ancestor.prior_checks()
    fixed, engine = physical.fixed(), physical.registered()
    order, thirteen, roots, initial = ancestor.source_roles(reader, fixed, engine)
    root = reader.fork_certificate()
    census.need(root["stage"] == fixed["stage"] and len(root["cuts"]) == 17, "The paid source and physical fork differ")
    return {"ancestor": ancestor, "reader": reader, "older": older, "fixed": fixed, "engine": engine, "stops": stops,
            "stop_refs": stop_refs, "roots": roots, "initial": initial, "order": order, "thirteen": thirteen, "cuts": root["cuts"]}


def history(scope, stream, ages):
    ancestor, engine, reader, older = (scope[name] for name in ("ancestor", "engine", "reader", "older"))
    tape, paid, refs = ancestor.saved_history(SCIENCE, stream, scope["stops"][stream], scope["fixed"],
                                               scope["order"], scope["thirteen"], scope["initial"], engine)
    old = reader.engine.source.old_gates
    found = older.prebirths(reader, old, engine, scope["fixed"], scope["roots"], tape, paid, set(ages))
    return found, tape, refs


def reconstructed_arms(scope, context):
    arm_type = scope["reader"].engine.Arm
    arms = {}
    for name, arm in scope["roots"].items():
        recovered = arm_type(name, context["rosters"][name], arm.shifts, arm.private_bits)
        recovered.first_failure = context["prior_stops"].get(name)
        arms[name] = recovered
    return arms


def inspect(prefix, arms, scope, book):
    born = census.holder_clock(prefix)
    return census.scan(prefix, born, scope["cuts"], arms, order=scope["order"], thirteen=scope["thirteen"],
                       book=book)


def annotate(row, stream, tape):
    """Join only after the complete calculation on this reached predecessor."""
    age = row["before_birth"]
    event = tape["accepted_events"][age - census.MARK - 1]
    raw = [offer for offer in tape["raw"] if census.MARK + offer[1] == age]
    matches = []
    for wanted in row["qualified"]:
        actual = [r for r in raw if tuple(r[2]) == wanted["payer"] and tuple(r[4]) == wanted["knot"]]
        census.need(not actual, "A C primary was actually drawn. Reconcile the A tape before making a claim")
        matches.extend(actual)
    return {"stream": stream, "next_actual_offer": event, "qualified_raw_matches": matches, **row}


def obstructions(source_stage):
    out = []
    for partners, common in (((3, 4), (12, 23)), ((4, 25), (13, 29))):
        witnesses = [tuple(sorted((partner, *common))) for partner in partners]
        census.need(all(law in source_stage for law in witnesses), "A registered obstruction has lost one of its two source laws")
        out.append({"partners": partners, "common_pair": common, "source_knots": witnesses,
                    "refusal": "Common pair 00 forces both partners to one, so the new knot forbids 001 on the common pair and h.",
                    "used_to_prune": False})
    return out


def verify_pilot(scope, rows):
    parent = scope["ancestor"]
    literal, raw_ref = parent.record(STATIC, Path("research") / PARENT / "one_birth/literal.json")
    funding, legal_ref = parent.record(STATIC, Path("research") / PARENT / "one_birth_payment/receipts.json.gz")
    checks = []
    for stream, birth, h in ((6, 112, 63), (7, 104, 60)):
        law, payer = (3, 4, h), (4, h)
        stage = next(r for r in rows if r["stream"] == stream and r["before_birth"] == birth)
        read = next(option for option in stage["exact_comparisons"] if option["knot"] == law)
        panel = next(p for p in read["panels"] if p["holder"] == h)
        expected = next(p for p in literal["cases"] if (p["stream"], p["birth"], tuple(p["knot"])) == (stream, birth, law))
        payment = next(p for p in read["spellings"] if p["payer"] == payer)
        paid_past = next(p for p in funding if (p["stream"], p["birth"], tuple(p["knot"]), tuple(p["payer"])) == (stream, birth, law, payer))
        census.need(panel["raw_strongest"] and expected["strongest"] and panel["words"] == tuple(expected["words"])
                    and all(row["sibling_originals"] == row["pre_originals"] == expected["signed"][word]["pre_originals"]
                            for word, row in panel["signed"].items()), "A known signed A alternative did not reproduce")
        census.need(not payment["physical"] and not payment["all_seventeen"] and len(payment["arms"]) == 17
                    and all(scope["engine"].encode(row["gate"]) == scope["engine"].encode(paid_past["arms"][name]["gate"])
                            for name, row in payment["arms"].items()), "A known A whole-stage refusal differs on a paid arm")
        hole = payment["arms"]["physical"]["gate"]
        checks.append({"stream": stream, "birth": birth, "holder": h, "candidate": law, "payer": payer,
                       "retained_originals_per_sign": next(iter(panel["signed"].values()))["pre_originals"],
                       "physical_missing_triple": hole["missing_triple"], "physical_missing_word": hole["missing_word"],
                       "reproduced_arms": len(payment["arms"])})
    return {"literal": raw_ref, "paid": legal_ref, "signed_refusals": checks}


def pilot():
    began = perf_counter()
    scope = inputs()
    init_seconds = perf_counter() - began
    book = scope["reader"].engine.source.old_gates.GateBook()
    source = scope["fixed"]["stage"]
    started = perf_counter()
    first = inspect(source, scope["roots"], scope, book)
    census.need(first["before_birth"] == 100 and not first["post99_holders"] and not first["qualified"],
                "Fixed 99 should have no post-99 holder")
    rows = [{"stream": None, "scan_seconds": round(perf_counter() - started, 5), **first}]
    for stream, ages in PILOT.items():
        started = perf_counter()
        contexts, tape, refs = history(scope, stream, ages)
        index_seconds = perf_counter() - started
        for age in ages:
            context = contexts[age]
            arms = reconstructed_arms(scope, context)
            started = perf_counter()
            record = inspect(context["physical"], arms, scope, book)
            assert record["before_birth"] == age
            elapsed = perf_counter() - started
            rows.append({**annotate(record, stream, tape), "scan_seconds": round(elapsed, 5),
                         "prefix_reconstruction_seconds": round(index_seconds, 5), "input_receipts": refs})
    replay = verify_pilot(scope, rows)
    estimate = init_seconds + 376 * max(row["scan_seconds"] for row in rows) + 8 * max(
        row.get("prefix_reconstruction_seconds", 0) for row in rows) * 4
    return {"scope": "the sealed source and only the two registered pilot prefixes", "design_seal": DESIGN,
            "a_science_seal": SCIENCE, "a_static_seal": STATIC, "new_draws": 0, "new_histories": 0,
            "conditional_obstructions": obstructions(source), "verified_a_refusals": replay, "rows": rows,
            "timing": {"initialization_seconds": round(init_seconds, 4), "elapsed_seconds": round(perf_counter() - began, 4),
                       "pilot_scaled_one_cpu_seconds": round(estimate, 1)}}


def authorize(code_seal):
    census.need(len(code_seal) == 40 and set(code_seal) <= set("0123456789abcdef"), "Use the full C code seal")
    path = Path("experiments") / TICKET / HERE.name
    check = [PLAN, path / "contract.json", path / "census.py", path / "job.py"]
    for relative in check:
        raw = check_output(["git", "show", f"{code_seal}:{relative.as_posix()}"], cwd=ROOT)
        census.need((ROOT / relative).read_bytes() == raw, f"The authorized file changed: {relative}")
        if relative == PLAN or relative.name == "contract.json":
            design = check_output(["git", "show", f"{DESIGN}:{relative.as_posix()}"], cwd=ROOT)
            census.need(design == raw, "The execution changes the frozen registration")


def run_full(code_seal):
    authorize(code_seal)
    began = perf_counter()
    scope = inputs()
    book = scope["reader"].engine.source.old_gates.GateBook()
    aggregate, sites, positive = Counter(), [], None
    provenance = {}
    for stream in range(8):
        contexts, tape, refs = history(scope, stream, range(census.MARK + 1, END + 1))
        provenance[stream] = refs
        for age in range(census.MARK + 1, END + 1):
            context = contexts[age]
            row = inspect(context["physical"], reconstructed_arms(scope, context), scope, book)
            census.need(row["before_birth"] == age, "A prebirth stage has a different absolute age")
            aggregate.update(row["counts"])
            sites.append(annotate(row, stream, tape))
            if row["first"] is not None:
                positive = {"stream": stream, "before_birth": age, **row["first"]}
                break
        if positive is not None:
            break
    need = len(sites) == (376 if positive is None else (positive["stream"] * 47 + positive["before_birth"] - census.MARK))
    census.need(need, "The census stopped outside the frozen order")
    return {"scope": "all post-99 holders on each reached prebirth stage until the first legal primary or exhaustion",
            "design_seal": DESIGN, "code_seal": code_seal, "a_science_seal": SCIENCE, "a_static_seal": STATIC,
            "new_draws": 0, "new_histories": 0, "elapsed_seconds": round(perf_counter() - began, 3),
            "aggregate": dict(aggregate), "stages_read": len(sites), "terminal": "exact_exhaustion" if positive is None else "first_legal_stage",
            "first_legal": positive, "conditional_obstructions": obstructions(scope["fixed"]["stage"]),
            "input_references": provenance, "rows": sites, "whole_stage_certificates": book.proofs}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--code-seal")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.full:
        if not args.code_seal or not args.output:
            parser.error("--full needs the authorized --code-seal and a new --output")
        census.need(not args.output.exists(), "The output already exists")
        result = run_full(args.code_seal)
        raw = json.dumps(result, separators=(",", ":")).encode()
        args.output.write_bytes(gzip.compress(raw, mtime=0) if args.output.suffix == ".gz" else raw)
        print(json.dumps({name: result[name] for name in ("terminal", "stages_read", "first_legal", "elapsed_seconds")}))
    else:
        result = pilot()
        path = CALIBRATION / "pilot.json"
        path.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({ "timing": result["timing"], "rows": [{k: row[k] for k in
            ("stream", "before_birth", "counts", "scan_seconds")} for row in result["rows"]]}, indent=2))


if __name__ == "__main__":
    main()
