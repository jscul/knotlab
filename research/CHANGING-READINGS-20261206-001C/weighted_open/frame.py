"""Verify the sealed first-stage weights and form the exact PPS population."""

from collections import Counter, defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path
from subprocess import check_output


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCOPE = HERE.parent.name
FAMILY = SCOPE + "-E001_join_frequency"
C_DIR = Path("experiments") / SCOPE / FAMILY
ART = Path("artifacts") / SCOPE / FAMILY
PRIMARY = Path("research") / SCOPE / "conditional_draw"
REVISION = "1df9a0115bfe6415802323038f0e5a11c4d531e6"
NATIVE = "11d170c524f9c1723b7248294961388daa81f352"
J_DONORS = "da460c2d9ee8286ef9a3f38826939674cb9eb4f8"
J_HISTORY = "a60f12fef512fb645a2182d53ef657e3d030c4ff"
J_ART = Path("artifacts/GROWN-RECURSION-20261205-001J/GROWN-RECURSION-20261205-001J-E001_unselected")
LIMITS = {"colorings_per_pair": 16384, "distinct_quartets": 400000, "conflicts_per_query": 1000000,
          "backgrounds_per_comparison": 4096, "original_private_measurement": True}
STATUSES = {"absent", "unresolved", "qualified"}


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def packed(data):
    return json.dumps(data, separators=(",", ":"), allow_nan=False).encode()


def digest(data):
    return sha256(packed(data)).hexdigest()


def exact(value):
    return [value.numerator, value.denominator]


def git_bytes(revision, path):
    return check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)


def load(revision, path, expected=None):
    blob = git_bytes(revision, path)
    checksum = sha256(blob).hexdigest()
    require(expected is None or checksum == expected, f"Unexpected sealed bytes for {path}")
    return json.loads(gzip.decompress(blob) if Path(path).suffix == ".gz" else blob), checksum


def match_source(case, reference):
    result, _ = load(NATIVE, ART / "native" / (case.removeprefix("native-") + ".json.gz"),
                     reference["original_result_sha256"])
    lower_ref, tape_ref = result["lower"], result["physical"]
    raw, _ = load(NATIVE, tape_ref["path"], tape_ref["sha256"])
    tape = raw["stage"]
    require(reference["case"] == result["case"] == case and reference["data_revision"] == NATIVE
            and reference["tape_sha256"] == tape_ref["sha256"] and reference["lower_sha256"] == lower_ref["sha256"]
            and raw["lower"] == lower_ref and tape["base_sha256"] == lower_ref["lower_sha256"], f"Unbound source {case}")
    require(tape["accepted_cap"] == 32 and tape["raw_cap"] == 512
            and tape["raw_count"] == len(tape["raw"]) and tape["accepted_count"] == len(tape["accepted_events"])
            and tape["raw_sha256"] == digest(tape["raw"]) and tape["accepted_sha256"] == digest(tape["accepted_events"])
            and (tape["accepted_count"] == 32 or tape["raw_count"] == 512), f"Nonterminal or detached archived tape {case}")
    return lower_ref, tape


def key(age, pair, third):
    return age, tuple(pair), third


def row_key(case, identity):
    age, (a, b), third = identity
    return f"{case}-a{age:02d}-p{a:02d}-{b:02d}-t{third:02d}"


def open_frame():
    primary, primary_hash = load(REVISION, PRIMARY / "aggregate.json.gz")
    refs = primary["receipts"]
    require(primary["roots"] == primary["scored_roots"] == len(refs) == 256 and not primary["incomplete"]
            and primary["new_physical_draws"] == 0 and primary["design"] == NATIVE, "The frozen primary cohort is incomplete")
    names = {f"native-{arm}-{i:03d}" for arm in ("defensive", "stratified") for i in range(128)}
    require({r["name"] for r in refs} == names, "Missing or substituted primary family")
    rows, statuses, clocks = [], Counter(), Counter()
    weights = {"verified": Fraction(), "possible": Fraction()}
    lower_digests, raws = set(), 0
    for ref in sorted(refs, key=lambda r: r["name"]):
        case = ref["name"]
        record, _ = load(REVISION, ref["relative_path"], ref["sha256"])
        source = record["actual_reference"]
        lower_ref, tape = match_source(case, source)
        lower_digests.add(lower_ref["lower_sha256"])
        clocks[tape["terminal_clock"]] += 1
        raws += tape["raw_count"]
        require(record["name"] == case and record["design"] == primary["design"]
                and record["local_release_sha256"] == primary["local_release_sha256"] and record["new_physical_draws"] == 0
                and not source["actual_verified"] and not source["actual_possible"] and record["K"] == 32
                and record["first_raw_endpoints"] == [tape["raw_count"]] * 2, f"Unpaired risk interval on {case}")
        stages = {p["age"]: p for p in record["candidate_prefixes"]}
        require(tuple(sorted(stages)) == tuple(range(32)) and sum(p["possibly_at_risk"] for p in stages.values()) == tape["raw_count"],
                f"Lost raw opportunities on {case}")
        counts_by_age = Counter(row[1] - 1 for row in tape["raw"])
        first_by_age = {row[1] - 1: row[0] for row in reversed(tape["raw"])}
        for age, stage in stages.items():
            require(stage["certainly_at_risk"] == stage["possibly_at_risk"] == counts_by_age[age]
                    and stage["first_raw"] == first_by_age[age], f"Incorrect stage exposure on {case}")
        grades = {key(r["age"], r["payer"], r["third"]): r for r in record["scored"]}
        aliases = defaultdict(list)
        family_totals = Counter()
        family_status = Counter()
        for i, observation in enumerate(record["observations"]):
            age, pair, third = identity = key(observation["prebirth_age"], observation["pair"], observation["third"])
            status = observation["status"]
            require(status in STATUSES and status == grades[identity]["status"] and observation["risk_fraction"] == [1, 1],
                    f"Unpaired grade or risk fraction on {case}")
            influence = Fraction(*observation["influence"])
            stage = stages[age]
            k = record["K"]
            if record["sampling"] == "exact_small_menu":
                expected = stage["possibly_at_risk"] * Fraction(*stage["native_raw_unit_price"])
            else:
                require(record["sampling"] == "stage_pps_with_replacement", f"Unknown first-stage weights on {case}")
                expected = Fraction(*record["upper_possible_menu_mass"]) / k
            low = influence * (status == "qualified")
            high = influence * (status != "absent")
            require(influence == expected > 0 and observation["weighted_lower"] == exact(low)
                    and observation["weighted_upper"] == exact(high), f"Detached influence on {case}")
            family_totals["verified"] += low
            family_totals["possible"] += high
            family_status[status] += 1
            if status == "unresolved":
                aliases[identity].append({"observation_index": i, "influence": exact(influence)})
        require(len(grades) == record["unique_scored"] and dict(family_status) == record["statuses_in_samples"]
                and exact(family_totals["verified"]) == record["weighted_lower"]
                and exact(family_totals["possible"]) == record["weighted_upper"], f"Detached primary subtotal on {case}")
        statuses.update(family_status)
        for label in weights:
            weights[label] += family_totals[label]
        for identity, occurrences in sorted(aliases.items()):
            age, pair, third = identity
            grade = grades[identity]
            event = grade["read"]["actual_offer"]
            require(grade["synthetic_choice"] and grade["read"]["status"] == "unresolved"
                    and grade["physical_raw"] == [stages[age]["first_raw"], age + 1, list(pair), third,
                                                 sorted((*pair, third)), "accepted", event["gate_reason"]],
                    f"Detached static offer on {case}")
            rows.append({"id": row_key(case, identity), "case": case, "age": age, "pair": list(pair), "third": third,
                         "aliases": occurrences, "mass": exact(sum(Fraction(*a["influence"]) for a in occurrences)),
                         "family": ref, "source": source, "event": event, "prefix": stages[age]})
    count = sum(len(row["aliases"]) for row in rows)
    open_mass = sum(Fraction(*row["mass"]) for row in rows)
    require(count == statuses["unresolved"] == 404 and len(rows) == 389 and dict(statuses) == primary["statuses_in_samples"]
            and exact(weights["verified"] / 256) == primary["verified_and_possible_point_means"][0]
            and exact(weights["possible"] / 256) == primary["verified_and_possible_point_means"][1]
            and open_mass == weights["possible"] - weights["verified"] and clocks == {"accepted_cap": 256}, "Primary totals changed")
    return {"primary_revision": REVISION, "primary_aggregate_sha256": primary_hash, "primary_tapes_revision": NATIVE,
            "window": [32, 512], "roots": 256, "raw_count": raws, "terminal_clocks": dict(clocks),
            "statuses_in_samples": dict(statuses), "open_cases": len(rows), "open_occurrences": count,
            "lower_digests": sorted(lower_digests), "verified_mean": exact(weights["verified"] / 256),
            "unresolved_mean": exact(open_mass / 256), "primary_possible_mean": exact(weights["possible"] / 256),
            "original_auxiliary_interval": primary["conditional_95_interval_for_the_mean_compensator_on_these_realized_tapes"],
            "original_direct_interval": primary["direct_actual_fixed_frame_probability_95_interval"], "rows": rows}


def detached_inputs(row):
    lower_ref, tape = match_source(row["case"], row["source"])
    lower, _ = load(lower_ref["seal"], lower_ref["path"], lower_ref["sha256"])
    base = lower["real_start"]
    require(digest(base) == lower_ref["lower_sha256"], "The selected lower roster changed")
    return base, tape["accepted_events"][:row["age"]], row["event"]


def pilot_inputs():
    report, report_hash = load(REVISION, PRIMARY / "pilot.json.gz")
    require(report["pilot_is_excluded_from_estimation"] and report["production_outcomes_read"] == report["new_physical_draws"] == 0,
            "Timing uses only excluded saved paths")
    controls = []
    for g in (4, 6):
        row = next(a for a in report["archived_real_timing"] if a["name"] == f"J{g}")
        lower, _ = load(J_DONORS, J_ART / "donors" / f"group-{g}.json", row["donor_sha256"])
        tape, _ = load(J_HISTORY, J_ART / "streams" / f"group-{g}" / "R.json", row["tape_sha256"])
        old_grade = "qualified" if g == 4 else "unresolved"
        for grade in sorted(row["scored"], key=lambda a: key(a["age"], a["payer"], a["third"])):
            if grade["status"] == old_grade:
                identity = key(grade["age"], grade["payer"], grade["third"])
                controls.append({"id": row_key(f"J{g}", identity), "kind": old_grade, "base": lower["base"],
                                 "prior": tape["accepted_events"][:grade["age"]], "event": grade["read"]["actual_offer"]})
    require(Counter(row["kind"] for row in controls) == {"unresolved": 6, "qualified": 1}, "Excluded pilot menu changed")
    return report_hash, controls
