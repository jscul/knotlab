"""Independent cohort seeds and the unchanged registered growth machinery."""

from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
B370 = "PROSPECTIVE-LOWER-REUSE-20261205-001"
B370_FAMILY = Path(B370) / f"{B370}-E001_fresh_growth"
B370_GROWTH = ROOT / "experiments" / B370_FAMILY / "growth.py"
B370_ARTIFACTS = ROOT / "artifacts" / B370_FAMILY
B370_CODE_SEAL = "fa0020f6a1ec4b5af4463d66aa6d063dbc6aaa73"
B370_DONOR_SEAL = "47b233dd26bdab60be153b6036b76995be80601a"
B370_ENROLLMENT_SEAL = "2bfb6fb1a614626637b3d75e3b395944482047d1"
B370_SCIENTIFIC_SEAL = "205ebdbc6c475c4e595f9eeefed7f463042c886f"
ARMS = ("paid", "deep")
GROUPS = tuple(range(8))
ENROLLMENT_CAP = 64
USE_CAP = 96


@cache
def registered():
    """Reuse the B370 donor law, archive checker, exact gate and RNG ledger."""
    frozen = subprocess.check_output(["git", "show", f"{B370_CODE_SEAL}:{B370_GROWTH.relative_to(ROOT)}"], cwd=ROOT)
    if B370_GROWTH.read_bytes() != frozen:
        raise ValueError("The inherited growth module differs from its run seal")
    spec = spec_from_file_location("_b371_sealed_b370_growth", B370_GROWTH)
    growth = module_from_spec(spec)
    spec.loader.exec_module(growth)
    return growth


def schedule(arm, group):
    if arm not in ARMS or type(group) is not int or group not in GROUPS:
        raise ValueError("Expected arm paid or deep and a group from 0 through 7")
    k = ARMS.index(arm)
    lower = [202612051371000 + 1000 * k + 8 * group + j for j in GROUPS]
    upper = 202612052371000 + 1000 * k + group
    return {"arm": arm, "group": group, "growth": {"donor_seeds": lower, "upper_seed": upper,
                                                  "enrollment_cap": ENROLLMENT_CAP, "use_cap": USE_CAP},
            "historical_sources": {"growth": B370_CODE_SEAL, "lower_layers": B370_DONOR_SEAL}}


@cache
def _references():
    old = registered()
    rows, files, seeds = old.archived_layers()
    result = list(rows)
    all_files = list(files)
    prior_seeds = set(seeds)
    for group in GROUPS:
        path = B370_ARTIFACTS / f"donors/group-{group}.json"
        old.check_seal(B370_DONOR_SEAL, (path,))
        donor = old.read(path)
        base = tuple(map(tuple, donor["base"]))
        old.require(donor["group"] == group and donor["outcome"] == "selected" and donor["base_sha256"] == old.digest(base)
                    and donor["base"] == donor["attempts"][-1]["record"]["thinned list"]
                    and donor["attempts"][-1]["qualified"], "A B370 reference is not its sealed selected donor")
        label = str(path.relative_to(ROOT))
        result.append((label, base))
        all_files.append(old.reference(path))
        prior_seeds.update(donor["authority"]["growth"]["donor_seeds"])
        prior_seeds.add(donor["authority"]["growth"]["upper_seed"])
    schedules = [schedule(arm, group)["growth"] for arm in ARMS for group in GROUPS]
    expected = [seed for plan in schedules for seed in (*plan["donor_seeds"], plan["upper_seed"])]
    old.require(len(rows) == 171 and len(result) == 179 and len({name for name, _ in result}) == 179
                and len(expected) == len(set(expected)) and not prior_seeds.intersection(expected),
                "The sealed reference set or disjoint cohort seed schedules changed")
    return tuple(result), tuple(all_files)


def _compare_archive(base):
    old = registered()
    engine = old.donor_engine()
    source = old.comparison_graph(engine, base)
    degree_sequence = old.degrees(base)
    rosters, _ = _references()
    checks = []
    for label, other in rosters:
        if len(other) != len(base) or old.degrees(other) != degree_sequence:
            continue
        mapping = old.match_graphs(engine, source, old.comparison_graph(engine, other))
        checks.append({"label": label, "isomorphic": mapping is not None, "mapping": mapping})
    return {"archived_rosters": len(rosters), "ruled_out_by_size_or_degree": len(rosters) - len(checks),
            "incidence_checks": checks, "inequivalent": not any(row["isomorphic"] for row in checks)}


def select_donor(arm, group, *, path):
    """Choose the first eligible layer in this group's eight frozen attempts."""
    old = registered()
    authority = schedule(arm, group)
    old.require(not path.exists(), "The donor record already exists")
    _, files = _references()
    engine = old.donor_engine()
    attempts = []
    base = None
    for index, seed in enumerate(authority["growth"]["donor_seeds"]):
        attempt = engine._attempt(seed)
        attempt["index"] = index
        attempts.append(attempt)
        if not attempt["qualified"]:
            continue
        candidate = tuple(map(tuple, attempt["record"]["thinned list"]))
        comparison = _compare_archive(candidate)
        attempt["full_archive_comparison"] = comparison
        if comparison["inequivalent"]:
            base = candidate
            break
        attempt.update(qualified=False, reason="archived_isomorph")
    record = {"authority": authority, "arm": arm, "group": group, "settings": engine.SETTINGS,
              "engine_sha256": engine._sources(), "engine": old.reference(old.PREVIOUS_GROWTH / "origin.py"),
              "reference_archives": files, "attempts": attempts, "seed_count": len(attempts),
              "outcome": "selected" if base else "exhausted", "seed": attempts[-1]["record"]["seed"] if base else None,
              "base": base, "base_sha256": old.digest(base) if base else None}
    old.write_record(path, record)
    return record


def _checked_base(donor, authority):
    old = registered()
    old.require(donor["outcome"] == "selected" and donor["authority"] == authority
                and donor["arm"] == authority["arm"] and donor["group"] == authority["group"],
                "The selected donor belongs to a different arm or group")
    base = tuple(map(tuple, donor["base"]))
    attempts = donor["attempts"]
    seeds = [row["record"]["seed"] for row in attempts]
    old.require(0 < len(seeds) == donor["seed_count"] and seeds == authority["growth"]["donor_seeds"][:len(seeds)]
                and donor["seed"] == seeds[-1] and attempts[-1]["qualified"]
                and not any(row["qualified"] for row in attempts[:-1])
                and attempts[-1]["full_archive_comparison"]["inequivalent"]
                and attempts[-1]["full_archive_comparison"]["archived_rosters"] == 179
                and base == tuple(map(tuple, attempts[-1]["record"]["thinned list"]))
                and donor["base_sha256"] == old.digest(base), "The donor record skips its first eligible layer")
    return base


def run_enrollment(arm, group, *, donor, observer, path, cap=ENROLLMENT_CAP, previous=None):
    """Read accepted births synchronously through a frozen enrollment decision."""
    old = registered()
    authority = schedule(arm, group)
    base = _checked_base(donor, authority)
    donor_id = old.digest(donor)
    old.require(type(cap) is int and 1 <= cap <= ENROLLMENT_CAP and not path.exists(), "Invalid enrollment limit or existing checkpoint")
    if previous is not None:
        old.require(previous["phase"] == "enrollment" and previous["authority"] == authority
                    and previous["donor_sha256"] == donor_id and previous["decision"] is None,
                    "Cannot resume a different donor or advance a stopped enrollment")
    record = old._stream(base, authority["growth"]["upper_seed"], cap, observer, previous=previous)
    record.update(phase="enrollment", arm=arm, group=group, authority=authority, donor_sha256=donor_id)
    old.write_record(path, record)
    return record


def run_later(arm, group, *, donor, enrollment, observer, path, cap=None, previous=None):
    """Resume the same upper RNG clock after the driver releases the source seal."""
    old = registered()
    authority = schedule(arm, group)
    base = _checked_base(donor, authority)
    donor_id = old.digest(donor)
    old.require(enrollment["decision"] and enrollment["stop"] == "observer" and enrollment["phase"] == "enrollment"
                and enrollment["authority"] == authority and enrollment["donor_sha256"] == donor_id
                and 1 <= enrollment["terminal_birth"] <= ENROLLMENT_CAP and not path.exists(),
                "Continuing requires a stopped source decision from the same sealed enrollment")
    limit = enrollment["terminal_birth"] + USE_CAP
    if cap is None:
        cap = limit
    old.require(type(cap) is int and enrollment["terminal_birth"] < cap <= limit, "Invalid continuation cap")
    enrollment_id = old.digest(enrollment)
    if previous is not None:
        old.require(previous["phase"] == "continuation" and previous["authority"] == authority
                    and previous["enrollment_sha256"] == enrollment_id and previous["decision"] is None
                    and previous["raw"][:len(enrollment["raw"])] == enrollment["raw"],
                    "Cannot resume a separate enrollment or an already terminal result")
    record = old._stream(base, authority["growth"]["upper_seed"], cap, observer, previous=previous or enrollment)
    record.update(phase="continuation", arm=arm, group=group, authority=authority, donor_sha256=donor_id,
                  enrollment_sha256=enrollment_id)
    old.write_record(path, record)
    return record


def repeated_donor_equivalences(donors):
    """Compare fresh layers only after all independent selections."""
    old = registered()
    engine = old.donor_engine()
    entries = list(donors)
    ids = [(d["arm"], d["group"]) for d in entries]
    old.require(len(ids) == len(set(ids)), "The donor comparison contains a duplicate arm and group")
    selected = {key: _checked_base(donor, schedule(*key)) for key, donor in zip(ids, entries, strict=True)
                if donor["outcome"] == "selected"}
    rows = []
    for left, right in combinations(sorted(selected, key=lambda k: (ARMS.index(k[0]), k[1])), 2):
        base, other = selected[left], selected[right]
        mapping = None
        if len(base) == len(other) and old.degrees(base) == old.degrees(other):
            mapping = old.match_graphs(engine, old.comparison_graph(engine, base), old.comparison_graph(engine, other))
        rows.append({"left": left, "right": right, "within_arm": left[0] == right[0], "ordered_equal": base == other,
                     "same_named_laws": set(base) == set(other), "isomorphic": mapping is not None, "mapping": mapping})
    return rows


def pilot():
    """Calibrate on the already completed B370 group 0 and archived phases."""
    old = registered()
    start = perf_counter()
    donor_path = B370_ARTIFACTS / "donors/group-0.json"
    enrollment_path = B370_ARTIFACTS / "enrollment/group-0.json"
    later_path = B370_ARTIFACTS / "later/group-0.json"
    for path, seal in ((donor_path, B370_DONOR_SEAL), (enrollment_path, B370_ENROLLMENT_SEAL), (later_path, B370_SCIENTIFIC_SEAL)):
        old.check_seal(seal, (path,))
    donor, enrolled, later = map(old.read, (donor_path, enrollment_path, later_path))
    lower = old.donor_engine()._attempt(donor["seed"])
    base = tuple(map(tuple, lower["record"]["thinned list"]))
    old.require(old.digest(base) == donor["base_sha256"] and json.loads(old.encode(lower["record"])) == donor["attempts"][-1]["record"],
                "The archived lower draw or thinning order differs")
    comparison = _compare_archive(base)
    old.require(not comparison["inequivalent"] and any(row["isomorphic"] and row["label"] == str(donor_path.relative_to(ROOT))
                                                      for row in comparison["incidence_checks"]),
                "The 179-reference comparison misses its known archived match")
    lower_seconds = perf_counter() - start

    def stop_at(known):
        def observe(birth, *_args, **_details):
            return known["decision"] if birth == known["terminal_birth"] else None
        return observe

    prefix = old._stream(base, enrolled["seed"], ENROLLMENT_CAP, stop_at(enrolled))
    saved_prefix = json.loads(old.encode(prefix))
    continuation = old._stream(base, enrolled["seed"], enrolled["terminal_birth"] + USE_CAP, stop_at(later), previous=saved_prefix)
    for actual, sealed in ((prefix, enrolled), (continuation, later)):
        observed = json.loads(old.encode(actual))
        keys = ("raw", "births", "accepted_events", "checkpoint", "refusals", "decision", "terminal_birth")
        old.require(all(observed[k] == sealed[k] for k in keys), "The archived phase chronology or RNG clock differs")
    return {"source": old.reference(donor_path), "reference_rosters": 179, "confirmed_archived_isomorph": True,
            "archived_enrollment_birth": prefix["terminal_birth"], "archived_terminal_birth": continuation["terminal_birth"],
            "raw_offers": len(continuation["raw"]), "lower_seconds": lower_seconds,
            "upper_seconds": perf_counter() - start - lower_seconds, "same_accepted_and_raw_ledgers": True}


if __name__ == "__main__":
    if sys.argv[1:] != ["pilot"]:
        raise SystemExit("Use growth.py pilot for archived calibration. Use the sealed experiment driver to open cohort seeds.")
    print(json.dumps(pilot(), indent=2))
