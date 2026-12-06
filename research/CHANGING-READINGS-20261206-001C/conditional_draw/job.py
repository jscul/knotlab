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
