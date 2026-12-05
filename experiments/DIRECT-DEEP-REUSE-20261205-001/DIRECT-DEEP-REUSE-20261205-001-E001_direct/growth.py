"""The direct cohort's seed roster, archival layer check, and sealed growth adapter."""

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
OLD = "PAID-AND-DEEP-REUSE-20261205-001"
OLD_FAMILY = Path(OLD) / f"{OLD}-E001_two_arms"
OLD_GROWTH = ROOT / "experiments" / OLD_FAMILY / "growth.py"
ARCHIVE = ROOT / "artifacts" / OLD_FAMILY
CODE_SEAL = "7cc8fc2a421128f7c72f7d7c1add94971ecc365c"
DONOR_SEAL = "f96a9d6960e9e2ee0bbd2278d9a811a7cbaab7ff"
ENROLLMENT_SEAL = "3ff6930aca9081dce3c02046c24b0a9a065f8067"
DEEP_SEAL = "c2b08e02c07b3114dd287c3e85d60734d93c67c6"
GROUPS = tuple(range(8))
ENROLLMENT_CAP = 64
USE_CAP = 96


@cache
def prior():
    frozen = subprocess.check_output(["git", "show", f"{CODE_SEAL}:{OLD_GROWTH.relative_to(ROOT)}"], cwd=ROOT)
    if OLD_GROWTH.read_bytes() != frozen:
        raise ValueError("The previous growth adapter differs from its implementation seal")
    spec = spec_from_file_location("_direct_deep_previous_growth", OLD_GROWTH)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def registered():
    return prior().registered()


def schedule(group):
    if type(group) is not int or group not in GROUPS:
        raise ValueError("Expected a group from zero through seven")
    seeds = [202612051373000 + 8 * group + j for j in GROUPS]
    upper = 202612052373000 + group
    return {"group": group, "growth": {"donor_seeds": seeds, "upper_seed": upper,
                                       "enrollment_cap": ENROLLMENT_CAP, "use_cap": USE_CAP},
            "historical_sources": {"growth": CODE_SEAL, "lower_layers": DONOR_SEAL}}


@cache
def archive_layers():
    earlier = prior()
    engine = registered()
    inherited, sources = earlier._references()
    rosters, files = list(inherited), list(sources)
    for arm in earlier.ARMS:
        for group in earlier.GROUPS:
            path = ARCHIVE / f"donors/{arm}-{group}.json"
            engine.check_seal(DONOR_SEAL, (path,))
            donor = engine.read(path)
            base = earlier._checked_base(donor, earlier.schedule(arm, group))
            engine.require({v for law in base for v in law} == set(range(27)), "A prior reference lost an original distinction")
            rosters.append((str(path.relative_to(ROOT)), base))
            files.append(engine.reference(path))
    engine.require(len(inherited) == 179 and len(rosters) == len({label for label, _ in rosters}) == 195,
                   "The archived reference roster changed")
    return tuple(rosters), tuple(files)


def isomorphism(base, other):
    engine = registered()
    if len(base) != len(other) or engine.degrees(base) != engine.degrees(other):
        return None
    donor = engine.donor_engine()
    return engine.match_graphs(donor, engine.comparison_graph(donor, base), engine.comparison_graph(donor, other))


def compare_archive(base):
    engine = registered()
    rosters, _ = archive_layers()
    degree_sequence = engine.degrees(base)
    checks = []
    for label, other in rosters:
        if len(other) == len(base) and engine.degrees(other) == degree_sequence:
            match = isomorphism(base, other)
            checks.append({"label": label, "isomorphic": match is not None, "mapping": match})
    return {"archived_rosters": len(rosters), "ruled_out_by_size_or_degree": len(rosters) - len(checks),
            "incidence_checks": checks, "inequivalent": not any(row["isomorphic"] for row in checks)}


def select_donor(group, *, path):
    engine = registered()
    authority = schedule(group)
    engine.require(not path.exists(), "The donor outcome already exists")
    _, archive = archive_layers()
    sampler = engine.donor_engine()
    base = None
    attempts = []
    for index, seed in enumerate(authority["growth"]["donor_seeds"]):
        row = sampler._attempt(seed)
        row["index"] = index
        attempts.append(row)
        if not row["qualified"]:
            continue
        candidate = tuple(map(tuple, row["record"]["thinned list"]))
        row["full_archive_comparison"] = comparison = compare_archive(candidate)
        if comparison["inequivalent"]:
            base = candidate
            break
        row.update(qualified=False, reason="archived_isomorph")
    result = {"group": group, "authority": authority, "settings": sampler.SETTINGS, "reference_archives": archive,
              "engine": engine.reference(engine.PREVIOUS_GROWTH / "origin.py"), "engine_sha256": sampler._sources(),
              "attempts": attempts, "seed_count": len(attempts), "outcome": "selected" if base else "exhausted",
              "base": base, "base_sha256": engine.digest(base) if base else None,
              "seed": attempts[-1]["record"]["seed"] if base else None}
    engine.write_record(path, result)
    return result


def checked_base(group, donor):
    engine = registered()
    authority = schedule(group)
    engine.require(donor["outcome"] == "selected" and donor["group"] == group and donor["authority"] == authority,
                   "This growth stream requires the selected donor for its group")
    base = tuple(map(tuple, donor["base"]))
    attempts = donor["attempts"]
    seeds = [row["record"]["seed"] for row in attempts]
    engine.require(base and 0 < len(seeds) == donor["seed_count"] and seeds == authority["growth"]["donor_seeds"][:len(seeds)]
                   and donor["seed"] == seeds[-1] and attempts[-1]["qualified"] and not any(row["qualified"] for row in attempts[:-1])
                   and attempts[-1]["full_archive_comparison"]["archived_rosters"] == 195
                   and attempts[-1]["full_archive_comparison"]["inequivalent"]
                   and tuple(map(tuple, attempts[-1]["record"]["thinned list"])) == base
                   and donor["base_sha256"] == engine.digest(base), "The source does not use the first qualifying donor")
    return base


def enroll(group, *, donor, observer, path):
    engine = registered()
    authority = schedule(group)
    base = checked_base(group, donor)
    engine.require(not path.exists(), "The enrollment ledger already exists")
    result = engine._stream(base, authority["growth"]["upper_seed"], ENROLLMENT_CAP, observer)
    result.update(group=group, authority=authority, donor_sha256=engine.digest(donor), phase="enrollment")
    engine.write_record(path, result)
    return result


def later(group, *, donor, enrollment, observer, path):
    """Resume the same accepted clock once the driver has verified the source seal."""
    engine = registered()
    authority = schedule(group)
    base = checked_base(group, donor)
    donor_id = engine.digest(donor)
    source_age = enrollment["terminal_birth"]
    engine.require(enrollment["phase"] == "enrollment" and enrollment["authority"] == authority
                   and enrollment["donor_sha256"] == donor_id and 1 <= source_age <= ENROLLMENT_CAP
                   and enrollment["stop"] == "observer" and enrollment["decision"] and not path.exists(),
                   "The continuation requires its own stopped, sealed source")
    result = engine._stream(base, authority["growth"]["upper_seed"], source_age + USE_CAP, observer, previous=enrollment)
    result.update(group=group, authority=authority, donor_sha256=donor_id, phase="continuation",
                  enrollment_sha256=engine.digest(enrollment))
    engine.write_record(path, result)
    return result


def equivalences(donors):
    """Report all 28 cohort comparisons after donor selection, including unavailable pairs."""
    engine = registered()
    entries = list(donors)
    engine.require(len(entries) == len(GROUPS) and {d["group"] for d in entries} == set(GROUPS),
                   "Post-selection comparison needs every group disposition")
    bases = {d["group"]: checked_base(d["group"], d) for d in entries if d["outcome"] == "selected"}
    rows = []
    for i, j in combinations(GROUPS, 2):
        if i not in bases or j not in bases:
            rows.append({"groups": [i, j], "status": "unavailable_donor", "isomorphic": None})
            continue
        a, b = bases[i], bases[j]
        match = isomorphism(a, b)
        rows.append({"groups": [i, j], "status": "compared", "isomorphic": match is not None, "mapping": match,
                     "ordered_equal": a == b, "same_named_laws": set(a) == set(b)})
    return rows


def pilot():
    """Compare an archived donor and both accepted ledgers without opening new seeds."""
    engine = registered()
    start = perf_counter()
    tag = "deep-7.json"
    paths = tuple(ARCHIVE / part / tag for part in ("donors", "enrollment", "later"))
    for path, seal in zip(paths, (DONOR_SEAL, ENROLLMENT_SEAL, DEEP_SEAL), strict=True):
        engine.check_seal(seal, (path,))
    donor, source, expected = map(engine.read, paths)
    fresh = engine.donor_engine()._attempt(donor["seed"])
    base = tuple(map(tuple, fresh["record"]["thinned list"]))
    engine.require(json.loads(engine.encode(fresh["record"])) == donor["attempts"][-1]["record"],
                   "The archived donor differs at growth or thinning")
    comparison = compare_archive(base)
    engine.require(any(match["isomorphic"] and match["label"] == str(paths[0].relative_to(ROOT))
                       for match in comparison["incidence_checks"]), "The 195-roster archive misses the historical donor")

    def observer(archived):
        def seen(birth, *_args, **_details):
            return archived["decision"] if birth == archived["terminal_birth"] else None
        return seen

    upper_seed = source["seed"]
    prefix = engine._stream(base, upper_seed, ENROLLMENT_CAP, observer(source))
    ended = engine._stream(base, upper_seed, source["terminal_birth"] + USE_CAP, observer(expected),
                           previous=json.loads(engine.encode(prefix)))
    for actual, sealed in ((prefix, source), (ended, expected)):
        observed = json.loads(engine.encode(actual))
        engine.require(all(observed[key] == sealed[key] for key in
                           ("births", "raw", "accepted_events", "refusals", "checkpoint", "decision", "terminal_birth")),
                       "An archived phase differs in its exact proposal, payment or accepted history")
    return {"archived_reference": engine.reference(paths[0]), "reference_rosters": len(archive_layers()[0]),
            "source_birth": prefix["terminal_birth"], "terminal_birth": ended["terminal_birth"],
            "raw_offers": len(ended["raw"]), "same_thinning_and_full_ledger": True, "seconds": perf_counter() - start}


if __name__ == "__main__":
    if sys.argv[1:] != ["pilot"]:
        raise SystemExit("Use growth.py pilot for archived calibration. Open prospective seeds through the sealed study driver.")
    print(json.dumps(pilot(), indent=2))
