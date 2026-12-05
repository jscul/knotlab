"""Execute one sealed phase of the registered prospective fresh-layer study."""
from collections import Counter
import gzip
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
def local_module(name):
    spec = spec_from_file_location(f"_prospective_fresh_{name}", FAMILY / f"{name}.py")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


growth = local_module("growth")
Control = local_module("control").Control
Reader = local_module("reader").Reader

OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name
PARAMS = {}
DESIGN = "8890b45a7b4c9aea64d1dab45e7ebb22b2a29bdb"


def setup(params):
    PARAMS.update(params)


def cases():
    phase = PARAMS["phase"]
    groups = (int(PARAMS["group"]),) if phase == "later" else range(8)
    for group in groups:
        yield f"{phase}-{group}", group


def path(phase, group, suffix="json"):
    return OUT / phase / f"group-{group}.{suffix}"


def save(p, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("xb") as fout:
        encoded = growth.encode(data) + b"\n"
        fout.write(gzip.compress(encoded, compresslevel=6, mtime=0) if p.suffix == ".gz" else encoded)


def verify_code():
    growth.check_seal(PARAMS["code"], tuple(FAMILY / file for file in
                                          ("growth.py", "reader.py", "control.py", "contract.json")))
    growth.check_seal(PARAMS.get("driver_seal", PARAMS["code"]), (FAMILY / "job.py",))
    return {"design": DESIGN, "code": PARAMS["code"]}


def source_id(candidate):
    return {k: candidate[k] for k in ("source_birth", "source_knot", "quartet", "old_excluded",
                                      "starting_index", "starting_knot")}


def compact_shape(row):
    return {k: row[k] for k in ("source_birth", "quartet", "old_excluded", "starting_restorations")}


def nominated(row):
    return {k: row[k] for k in ("birth", "knot", "holder", "replaced_slot", "axes", "word", "complement",
                                "outcome", "exact_16_to_14", "offer_contains_holder",
                                "every_supporting_original_survives", "original_supports")}


def source_on(base, group, authority, donor_seal):
    ledger = path("enrollment", group)
    events, attempts = [], []
    chosen = {}
    with Reader(base) as reader:
        def observe(birth, knot, stage, *, offer):
            events.append(offer)
            rows = reader.source_candidates(birth, knot, stage, offer=offer)
            for candidate in rows:
                ctrl = Control(base, stage[len(base):], candidate, events)
                report = ctrl.prepare()
                attempt = dict(source_id(candidate), status=report["status"],
                               private_templates_tested=len(report["attempts"]))
                attempts.append(attempt)
                if report["passes"]:
                    reader.select_source(candidate)
                    chosen.update(source=candidate, funded=report, receipts=ctrl.receipts())
                    return source_id(candidate)
            return None

        real = growth.enroll(group=group, **authority, donor_path=path("donors", group),
                             donor_seal=donor_seal, path=ledger, observer=observe)
        census = {"group": group, "prefixes": reader.prefixes, "summary": reader.summary(),
                  "canonical_sources": list(map(compact_shape, reader.source_rows)), "attempts": attempts}
    source_file = path("formation-readings", group, "json.gz")
    save(source_file, census)
    control_file = path("source-control", group, "json.gz")
    save(control_file, {"enrollment": growth.reference(ledger), "stage_sha256": real["stage_sha256"],
                        "formation_readings": growth.reference(source_file), **chosen})
    return {"group": group, "donor_knots": len(base), "births": real["terminal_birth"],
            "draws": len(real["raw"]), "source": real["decision"], "attempts": len(attempts),
            "payment_outcomes": dict(Counter(a["status"] for a in attempts)),
            "census": census["summary"]["counts"]}


def read_selected(base, physical, plan, reader):
    desired = source_id(plan["source"])
    stages = list(base)
    found = None
    for b, (law, event) in enumerate(zip(physical["births"], physical["accepted_events"], strict=True), 1):
        k = tuple(law)
        stages.append(k)
        rows = reader.source_candidates(b, k, tuple(stages), offer=event)
        if b == desired["source_birth"]:
            found, = [c for c in rows if source_id(c) == desired]
            reader.select_source(found)
    growth.require(found is not None and physical["terminal_birth"] == desired["source_birth"],
                   "Enrollment did not end at the selected source")
    return found


def later_on(base, group, authority, donor_seal, enrollment_release):
    enrollment_file = path("enrollment", group)
    control_file = path("source-control", group, "json.gz")
    plan = growth.read(control_file)
    physical = growth.read(enrollment_file)
    payments = []
    with Reader(base) as reader:
        candidate = read_selected(base, physical, plan, reader)
        ctrl = Control(base, physical["births"], candidate, physical["accepted_events"])
        report = ctrl.prepare()
        growth.require(report["passes"] and growth.encode(report["selection"]) == growth.encode(plan["funded"]["selection"]),
                       "The first funded source template did not replay")

        def observe(birth, knot, stage, *, offer):
            ctrl.advance(knot, offer)
            new = reader.read_later(birth, knot, stage, offer=offer)
            for case in new["candidates"]:
                result = ctrl.check(case)
                summary = {"use": nominated(case), "paid_status": result["status"], "paid": result["passes"]}
                payments.append(summary)
                if result["passes"] and case["outcome"] == "exact_match":
                    return summary
            return None

        history = growth.continue_history(group=group, **authority, donor_path=path("donors", group),
            donor_seal=donor_seal, enrollment_path=enrollment_file, control_path=control_file,
            enrollment_release=enrollment_release, path=path("later", group), observer=observe)
        coverage = ctrl.final_prefix_coverage()
        result = {"group": group, "source": source_id(candidate), "later_births": len(history["new_accepted_events"]),
                  "terminal_birth": history["terminal_birth"], "decision": history["decision"], "uses": payments,
                  "counts": reader.summary()["counts"], "nearest": reader.summary()["nearest_losses"],
                  "paid_endpoint": {arm: {"prefixes_pass": row["prefixes_pass"],
                                          "first_unpaid_birth": row["first_unpaid_birth"],
                                          "first_gate_failure": row.get("first_gate_failure", {}).get("birth")}
                                    for arm, row in coverage["paid_arms"].items()}}
        save(path("later-readings", group, "json.gz"),
             {"prefixes": reader.prefixes, "readings": reader.later_rows, "paid_tests": payments,
              "terminal_gate_coverage": coverage, "private_receipts": ctrl.receipts(), "summary": result})
    save(path("summary", group), result)
    return {k: result[k] for k in ("group", "later_births", "terminal_birth", "decision", "counts", "paid_endpoint")}


def run(case_id, group):
    authority = verify_code()
    phase = PARAMS["phase"]
    if phase == "donors":
        d = growth.select_donor(group=group, **authority, path=path("donors", group))
        return {"group": group, "status": d["outcome"], "knots": len(d["base"] or []), "seeds": d["seed_count"]}
    donor = growth.read(path("donors", group))
    if donor["outcome"] == "exhausted":
        return {"group": group, "status": "no eligible donor in group"}
    base = tuple(map(tuple, donor["base"]))
    if phase == "enroll":
        return source_on(base, group, authority, PARAMS["donor_seal"])
    if phase == "later":
        return later_on(base, group, authority, PARAMS["donor_seal"], PARAMS["enrollment_release"])
    raise ValueError(f"Unknown run phase {phase}")
