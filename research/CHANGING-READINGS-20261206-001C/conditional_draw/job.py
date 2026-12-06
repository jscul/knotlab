"""Estimate the first-hit compensator by scoring static paid offers on saved tapes."""

from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter
from fractions import Fraction
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import accumulate
import json
from math import lcm
from pathlib import Path
from random import Random
import sys
from time import perf_counter

from menu import menu


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = HERE.parent.name
FAMILY = CURRENT + "-E001_join_frequency"
C_DIR = ROOT / "experiments" / CURRENT / FAMILY
ARTIFACT = ROOT / "artifacts" / CURRENT / FAMILY
C_CODE = "246f30be2908a760d36e256953f0ae8e10778470"
NATIVE_RELEASE = "11d170c524f9c1723b7248294961388daa81f352"
J_SOURCE = "da460c2d9ee8286ef9a3f38826939674cb9eb4f8"
J_SCIENCE = "a60f12fef512fb645a2182d53ef657e3d030c4ff"
J = "GROWN-RECURSION-20261205-001J"
J_DIR = f"artifacts/{J}/{J}-E001_unselected"
B = "CHANGING-READINGS-20261206-001B"
B_FIXTURE = ROOT / f"artifacts/{B}/{B}-E001_separate_parts/reference_template.json.gz"
PILOT_NAMESPACE = "Excluded pilot of conditional joint-birth offers, 2026-12-06"
if str(C_DIR) not in sys.path:
    sys.path.insert(0, str(C_DIR))

from frame_audit import digest, require
from physical import NativeStage, inherited_gate

SPEC = spec_from_file_location("conditional_registered_c_loader", C_DIR / "job.py")
cjob = module_from_spec(SPEC)
SPEC.loader.exec_module(cjob)


def exact(value):
    return [value.numerator, value.denominator]


def protected(path, checksum=None):
    raw = path.read_bytes()
    h = sha256(raw).hexdigest()
    require(checksum is None or h == checksum, f"The recorded bytes changed: {path}")
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw), h


def old(path, revision):
    raw = cjob.git_bytes(revision, path)
    return json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw), sha256(raw).hexdigest()


def bounded_prefix(lower, raw, births, risk_low, risk_high):
    """Count exposures per immutable accepted prefix before either terminal clock."""
    require(0 <= risk_low <= risk_high <= len(raw), "The two risk endpoints are invalid")
    started = perf_counter()
    indexed = {e["raw_draw"]: e for e in births}
    previous, groups = [], []
    for i, offer in enumerate(raw[:risk_high], 1):
        if not groups or groups[-1]["age"] != len(previous):
            groups.append({"age": len(previous), "prefix": tuple(previous), "first_raw": i,
                           "possibly_at_risk": 0, "certainly_at_risk": 0})
        group = groups[-1]
        require(offer[0] == i and offer[1] == len(previous) + 1, "A saved tape skipped a clock")
        group["possibly_at_risk"] += 1
        if i <= risk_low:
            group["certainly_at_risk"] += 1
        if offer[5] == "accepted":
            nxt = indexed[i]
            require(offer[:5] == [nxt["raw_draw"], nxt["birth"], nxt["held_pair"], nxt["third"], nxt["knot"]],
                    "The accepted event disagrees with its saved raw offer")
            previous.append(nxt)
    scopes = []
    for group in groups:
        screened = menu(lower, group["prefix"])
        unit = Fraction(9, 10 * screened["width"] * screened["held_pair_count"])
        scopes.append({**group, **screened, "raw_unit_price": unit,
                       "upper_menu_mass": group["possibly_at_risk"] * len(screened["spellings"]) * unit,
                       "lower_menu_mass": group["certainly_at_risk"] * len(screened["spellings"]) * unit})
    require(sum(s["possibly_at_risk"] for s in scopes) == risk_high and
            sum(s["certainly_at_risk"] for s in scopes) == risk_low, "A compressed tape lost raw exposure")
    return scopes, perf_counter() - started


def one_offer(lower, group, spelling, evaluator, limits, gate_book):
    """Run one detached, synthetic comparison using exactly the sealed raw offer API."""
    held, _, write, native_sha = inherited_gate()
    law = NativeStage.__new__(NativeStage)
    law.base = tuple(map(tuple, lower))
    law._physical = held(law.base + tuple(tuple(e["knot"]) for e in group["prefix"]))
    law._gate_book, law._test = gate_book, write
    law.adapter_sha256 = native_sha
    law.accepted = list(group["prefix"])
    law.raw = [None] * (group["first_raw"] - 1)
    offer = law.offer(*spelling)
    if offer[5] != "accepted":
        return {"status": "absent", "physical_raw": offer, "physical_refusal": offer[6], "synthetic_choice": True}
    event = law.accepted[-1]
    result = evaluator(lower, group["prefix"], event, limits=limits)
    require(result["status"] in ("qualified", "absent", "unresolved"), "The oracle did not classify a sampled spelling")
    return {"status": result["status"], "physical_raw": offer, "synthetic_choice": True, "read": result}


def picks(scopes, count, seed):
    nonempty = tuple(s for s in scopes if s["spellings"])
    n = sum(len(s["spellings"]) for s in nonempty)
    if n <= count:
        return "exact_small_menu", [(s, spell) for s in nonempty for spell in s["spellings"]]
    portions = tuple(s["upper_menu_mass"] for s in nonempty)
    scale = lcm(*(a.denominator for a in portions))
    weights = [v.numerator * (scale // v.denominator) for v in portions]
    bounds = tuple(accumulate(weights))
    rng = Random(seed)
    choice = []
    for _ in range(count):
        group = nonempty[bisect_right(bounds, rng.randrange(bounds[-1]))]
        choice.append((group, group["spellings"][rng.randrange(len(group["spellings"]))]))
    return "stage_pps_with_replacement", choice


def estimate(lower, raw, births, risk_low, risk_high, evaluate, limits, namespace, name, *, count=32):
    scopes, menu_seconds = bounded_prefix(lower, raw, births, risk_low, risk_high)
    started = perf_counter()
    mass = sum((s["upper_menu_mass"] for s in scopes), Fraction())
    seed = int.from_bytes(sha256(json.dumps([namespace, name], separators=(",", ":")).encode()).digest(), "big")
    scheme, selection = picks(scopes, count, seed)
    registry, samples = {}, []
    estimator_lower, estimator_upper = Fraction(), Fraction()
    gate_book = inherited_gate()[1]()
    for s, offer in selection:
        identity = s["age"], offer
        if identity not in registry:
            registry[identity] = one_offer(lower, s, offer, evaluate, limits, gate_book)
        result = registry[identity]
        factor = Fraction(s["certainly_at_risk"], s["possibly_at_risk"])
        influence = (s["possibly_at_risk"] * s["raw_unit_price"]
                     if scheme == "exact_small_menu" else mass / count)
        low = influence * factor * (result["status"] == "qualified")
        high = influence * (result["status"] != "absent")
        estimator_lower += low
        estimator_upper += high
        samples.append({"prebirth_age": s["age"], "pair": offer[0], "third": offer[1], "status": result["status"],
                        "risk_fraction": exact(factor), "influence": exact(influence),
                        "weighted_lower": exact(low), "weighted_upper": exact(high)})
    stage_rows = []
    for s in scopes:
        stage_rows.append({k: s[k] for k in ("age", "first_raw", "possibly_at_risk", "certainly_at_risk", "width",
                                            "held_pair_count", "knots_with_support", "sat_checks")} |
                          {"native_spelling_count": len(s["spellings"]), "spellings_sha256": digest(s["spellings"]),
                           "native_raw_unit_price": exact(s["raw_unit_price"]), "upper_menu_mass": exact(s["upper_menu_mass"]),
                           "lower_menu_mass": exact(s["lower_menu_mass"])})
    return {"name": name, "seed": seed, "first_raw_endpoints": [risk_low, risk_high], "K": count,
            "sampling": scheme, "upper_possible_menu_mass": exact(mass), "candidate_prefixes": stage_rows,
            "weighted_lower": exact(estimator_lower), "weighted_upper": exact(estimator_upper),
            "statuses_in_samples": dict(Counter(s["status"] for s in samples)), "observations": samples,
            "unique_scored": len(registry), "scored": [{"age": a, "payer": q[0], "third": q[1], **r} for (a,q),r in registry.items()],
            "menu_seconds": menu_seconds, "scoring_seconds": perf_counter() - started}


def calibration():
    settings, _ = old(f"experiments/{CURRENT}/{FAMILY}/settings.json", C_CODE)
    cjob.bind_files(settings["observer"]["seal"], settings["observer"]["files"])
    evaluator = cjob.load_evaluate(settings["observer"])
    limits = settings["observer_limits"]
    rows = []
    for g in (4, 5, 6):
        donor, donor_sha = old(f"{J_DIR}/donors/group-{g}.json", J_SOURCE)
        actual, tape_sha = old(f"{J_DIR}/streams/group-{g}/R.json", J_SCIENCE)
        lower = donor["base"]
        require(digest(lower) == donor["base_sha256"], "The excluded archived lower changed")
        accept = actual["accepted_events"][:32]
        require(len(accept) == 32, "The excluded pilot archive needs a full 32-birth prefix")
        cap = accept[-1]["raw_draw"]
        report = estimate(lower, actual["raw"][:cap], accept, cap, cap, evaluator, limits, PILOT_NAMESPACE, f"J{g}")
        rows.append({**report, "donor_sha256": donor_sha, "tape_sha256": tape_sha})
    data, reference_sha = protected(B_FIXTURE)
    lower = data["evidence"]["base"]
    fixture = NativeStage(lower)
    # These are the four already certified B reference writes.
    for pair, third in (((1, 21), 27), ((2, 20), 27), ((5, 22), 28), ((1, 27), 28)):
        require(fixture.offer(pair, third)[5] == "accepted", "An archived certification write was refused")
    axes = menu(lower, fixture.accepted[:-1])
    desired = ((1, 27), 28)
    require(desired in axes["spellings"], "The necessary screen rejected the excluded known positive")
    result = one_offer(lower, {"prefix": tuple(fixture.accepted[:-1]), "first_raw": 4}, desired, evaluator, limits, inherited_gate()[1]())
    require(result["status"] == "qualified", "The detached static scorer missed the excluded known positive")
    return {"pilot_is_excluded_from_estimation": True, "production_outcomes_read": 0, "new_physical_draws": 0,
            "archived_real_timing": rows, "reference_fixture_sha256": reference_sha, "known": result}


PLAN = None


def setup(params):
    """Bind code and qualification inputs before opening a production outcome."""
    global PLAN
    design = cjob.release(params["design"])
    require(design == NATIVE_RELEASE, "The fixed complete ordinary releases are required")
    cjob.bind_files(design, [(HERE / "registration.md").relative_to(ROOT).as_posix()])
    local, local_sha = protected(HERE / "release.json", params["release"])
    require(set(local["files"]) == {"plan.json", "job.py", "menu.py", "pilot.json.gz"} and local["registration"] == design
            and all(sha256((HERE / name).read_bytes()).hexdigest() == expected for name, expected in local["files"].items()),
            "The post-registration executable, plan or pilot changed after the local seal")
    plan = json.loads((HERE / "plan.json").read_bytes())
    require(plan["schema_version"] == 1 and plan["K"] == 32 and plan["tape_revision"] == NATIVE_RELEASE
            and plan["horizon"] == [32, 512] and plan["families_per_arm"] == 128,
            "The fixed conditional comparison frame or budget changed")
    require(plan["namespace"] != PILOT_NAMESPACE, "Production and pilot sample labels overlap")
    settings, _ = old(f"experiments/{CURRENT}/{FAMILY}/settings.json", C_CODE)
    qualification = cjob.bind_files(settings["observer"]["seal"], settings["observer"]["files"])
    sensitivity = {}
    if plan.get("actual_overlay_revision"):
        seal = cjob.release(plan["actual_overlay_revision"])
        stem = f"experiments/{CURRENT}/{FAMILY}/sensitivity.json"
        index, r = old(stem, seal)
        require(index["clock"] == [32, 512] and len(index["rows"]) == 11,
                "The older actual-only adjudication roster no longer matches the original budget cases")
        prefix = f"artifacts/{CURRENT}/{FAMILY}/sensitivity"
        for row in index["rows"]:
            filename = f'{prefix}/{row["case"]}-b{row["birth"]:02d}.json.gz'
            result, h = old(filename, seal)
            require(result["input"] == row and result["new_draws"] == 0,
                    "A refined actual status has a different physical birth")
            sensitivity.setdefault(row["case"], {})[row["raw"]] = {
                "status": result["result"]["status"], "birth": row["birth"], "knot": row["knot"], "payer": row["payer"],
                "native_receipt_sha256": row["primary_family_sha256"], "revision": seal, "path": filename, "sha256": h}
    directory = Path(params.get("output", HERE / "families")).resolve()
    require(directory == HERE / "families" or HERE in directory.parents, "Results belong in the conditional draw lane")
    PLAN = {"plan": plan, "design": design, "release_sha256": local_sha, "evaluator": cjob.load_evaluate(settings["observer"]),
            "limits": settings["observer_limits"], "qualification": qualification, "actual_overlay": sensitivity, "output": directory}


def cases():
    require(PLAN is not None, "The conditional draw comparison must bind a frozen plan")
    for arm in ("defensive", "stratified"):
        for n in range(128):
            case = f"native-{arm}-{n:03d}"
            yield case, {"case": case, "arm": arm, "family": n}


def inputs(case, payload):
    arm, n = payload["arm"], payload["family"]
    require(PLAN is not None and case == payload["case"] == f"native-{arm}-{n:03d}"
            and arm in ("defensive", "stratified") and n in range(128), "A case is outside the sealed frame")
    label = case.removeprefix("native-")
    current_path = f"artifacts/{CURRENT}/{FAMILY}/native/{label}.json.gz"
    scored, h = old(current_path, PLAN["plan"]["tape_revision"])
    ref = scored["physical"]
    stored, tape_sha = old(ref["path"], PLAN["plan"]["tape_revision"])
    lower_ref = scored["lower"]
    lower_body, lower_sha = old(lower_ref["path"], lower_ref["seal"])
    lower, tape = lower_body["real_start"], stored["stage"]
    require(scored["case"] == case and tape_sha == ref["sha256"] and lower_sha == lower_ref["sha256"]
            and stored["lower"] == lower_ref and digest(lower) == lower_ref["lower_sha256"] == tape["base_sha256"]
            and tape["accepted_cap"] == 32 and tape["raw_cap"] == 512
            and tape["raw_sha256"] == digest(tape["raw"]) and tape["accepted_sha256"] == digest(tape["accepted_events"])
            and (tape["accepted_count"] == 32 or tape["raw_count"] == 512)
            and tape["accepted_count"] == len(tape["accepted_events"]) and tape["raw_count"] == len(tape["raw"]),
            "The base, ordinary tape or joint classification detached from its sealed identity")
    first_known, first_possible = [], []
    reads, evaluations = scored["accepted_birth_reads"], {}
    actual = {e["raw_draw"]: e for e in tape["accepted_events"]}
    overlay = PLAN["actual_overlay"].get(case, {})
    for cell in reads.values():
        receipt = cell["read"]
        event = receipt["actual_offer"]
        n = event["raw_draw"]
        require(actual[n] == event, "An ordinary actual event has a different raw identity")
        status = receipt["status"]
        if n in overlay:
            refined = overlay[n]
            require(status == "unresolved" and n in actual and actual[n]["birth"] == refined["birth"]
                    and actual[n]["held_pair"] == refined["payer"] and actual[n]["knot"] == refined["knot"]
                    and refined["native_receipt_sha256"] == h, "An actual overlay changed the sampled tape")
            status = refined["status"]
        evaluations[n] = status
        if status == "qualified":
            first_known.append(n)
        if status != "absent":
            first_possible.append(n)
    require(overlay.keys() <= evaluations.keys() and all(s in ("qualified", "absent", "unresolved") for s in evaluations.values()),
            "A registered actual-read status is unrecognized")
    n = tape["raw_count"]
    risk = (min(first_possible, default=n), min(first_known, default=n))
    reference = {"case": case, "data_revision": PLAN["plan"]["tape_revision"], "original_result_sha256": h,
                 "tape_sha256": tape_sha, "lower_sha256": lower_sha,
                 "actual_verified": bool(first_known), "actual_possible": bool(first_possible),
                 "actual_read_counts": dict(Counter(evaluations.values())), "actual_overlay": overlay}
    return lower, tape, risk, reference


def run(case, payload):
    lower, tape, risk, evidence = inputs(case, payload)
    path = PLAN["output"] / (case + ".json.gz")
    started = perf_counter()
    if not path.exists():
        result = estimate(lower, tape["raw"], tape["accepted_events"], *risk, PLAN["evaluator"], PLAN["limits"],
                          PLAN["plan"]["namespace"], case, count=PLAN["plan"]["K"])
        cjob.write_once(path, {**result, "design": PLAN["design"], "local_release_sha256": PLAN["release_sha256"],
                               "actual_reference": evidence,
                               "qualification": PLAN["qualification"], "new_physical_draws": 0})
    verified, checksum = protected(path)
    require((verified["design"], verified["name"], verified["new_physical_draws"]) == (PLAN["design"], case, 0)
            and verified["local_release_sha256"] == PLAN["release_sha256"]
            and verified["actual_reference"] == json.loads(json.dumps(evidence)),
            "A completed receipt contains a different case or actual data")
    return {"case": case, "path": path.relative_to(ROOT).as_posix(), "sha256": checksum,
            "weighted_lower": verified["weighted_lower"], "weighted_upper": verified["weighted_upper"],
            "samples": verified["statuses_in_samples"], "seconds": perf_counter()-started}


def aggregate():
    from math import log, sqrt
    from statistics import stdev
    from intervals import weighted_interval
    low, high, actual_low, actual_high = [], [], [], []
    confidence_scales, statuses, refs, incomplete = [], Counter(), [], []
    for case, payload in cases():
        path = PLAN["output"] / (case + ".json.gz")
        if not path.exists():
            base, tape, risk, actual = inputs(case, payload)
            frame, _ = bounded_prefix(base, tape["raw"], tape["accepted_events"], *risk)
            possible_bound = sum((group["upper_menu_mass"] for group in frame), Fraction())
            low.append(Fraction())
            high.append(possible_bound)
            actual_low.append(int(actual["actual_verified"]))
            actual_high.append(int(actual["actual_possible"]))
            incomplete.append({"case": case, "possible_menu_mass": exact(possible_bound)})
            continue
        row, h = protected(path)
        require(row["name"] == case and row["design"] == PLAN["design"] and row["new_physical_draws"] == 0
                and row["local_release_sha256"] == PLAN["release_sha256"],
                "A selected family does not bind the production schedule")
        low.append(Fraction(*row["weighted_lower"]))
        high.append(Fraction(*row["weighted_upper"]))
        actual_low.append(int(row["actual_reference"]["actual_verified"]))
        actual_high.append(int(row["actual_reference"]["actual_possible"]))
        confidence_scales.append((Fraction(*row["upper_possible_menu_mass"]) ** 2 / row["K"])
                                 if row["sampling"] == "stage_pps_with_replacement" else Fraction())
        statuses.update(row["statuses_in_samples"])
        refs.append({"name": case, "sha256": h, "relative_path": path.relative_to(ROOT).as_posix()})
    count = len(low)
    paired_means = [sum(data, Fraction()) / count for data in (low, high)]
    root_se = None if incomplete else [stdev(map(float, data)) / sqrt(count) for data in (low, high)]
    radius = sqrt(float(sum(confidence_scales) / count**2) * log(40) / 2)
    return {"design": PLAN["design"], "local_release_sha256": PLAN["release_sha256"], "roots": count,
            "scored_roots": count - len(incomplete), "incomplete": incomplete,
            "verified_and_possible_point_means": list(map(exact, paired_means)),
            "verified_and_possible_point_means_decimal": list(map(float, paired_means)),
            "approximate_root_level_standard_errors": root_se,
            "conditional_95_interval_for_the_mean_compensator_on_these_realized_tapes":
                [max(0.0, float(paired_means[0]) - radius), float(paired_means[1]) + radius],
            "conditional_interval_is_for_auxiliary_menu_sampling_only": True,
            "direct_actual_fixed_frame_probability_95_interval": weighted_interval(actual_low, actual_high),
            "weighted_families_nonzero": [sum(v > 0 for v in data) for data in (low, high)],
            "statuses_in_samples": dict(statuses), "receipts": refs, "new_physical_draws": 0}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("pilot", "family", "aggregate"))
    parser.add_argument("--design")
    parser.add_argument("--release")
    parser.add_argument("--case")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.action == "pilot":
        require(not args.design, "Production cannot invoke the excluded work")
        result = calibration()
        if args.output:
            cjob.write_once(args.output, result)
        print(json.dumps({k: result[k] for k in ("new_physical_draws", "reference_fixture_sha256")}), flush=True)
    else:
        setup({"design": args.design, "release": args.release})
        if args.action == "family":
            assignments = dict(cases())
            result = run(args.case, assignments[args.case])
            print(json.dumps(result), flush=True)
        else:
            result = aggregate()
            destination = args.output or HERE / "aggregate.json.gz"
            cjob.write_once(destination, result)
            print(json.dumps({k: v for k, v in result.items() if k != "receipts"}), flush=True)
