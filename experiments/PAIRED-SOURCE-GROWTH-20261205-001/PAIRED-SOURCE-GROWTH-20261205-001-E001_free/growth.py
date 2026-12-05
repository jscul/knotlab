"""The paired-source cohort's fixed donor order and three physical phases."""

from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = "DIRECT-DEEP-REUSE-20261205-001"
PRIOR_FAMILY = Path(PRIOR) / f"{PRIOR}-E001_direct"
PRIOR_GROWTH = ROOT / "experiments" / PRIOR_FAMILY / "growth.py"
ARCHIVE = ROOT / "artifacts" / PRIOR_FAMILY
CODE_SEAL = "3326d9ce261d3d8dd80feb9f83a74b0788b94cd3"
DONOR_SEAL = "e7901c38b6db53d7c8e4b4181c33341c5aa3dd1b"
ARCHIVED_M = "ffce4f21f5d5a473a8d9edc598561c3afd1c6fc2"
ARCHIVED_LATER = "fc18fbfec51c7dc89f395eb28b792bc6d3f6120f"
ARCHIVED_K = "32312ed84cfb738a9b17678e741aab1692418fa5"
GROUPS = tuple(range(8))
ENROLLMENT_CAP, REPEAT_CAP, USE_CAP = 64, 64, 96
ARCHIVE_COUNT = 203


@cache
def prior():
    saved = subprocess.check_output(["git", "show", f"{CODE_SEAL}:{PRIOR_GROWTH.relative_to(ROOT)}"], cwd=ROOT)
    if PRIOR_GROWTH.read_bytes() != saved:
        raise ValueError("The inherited direct growth adapter differs from its seal")
    spec = spec_from_file_location("_paired_source_prior_growth", PRIOR_GROWTH)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def registered():
    return prior().registered()


def schedule(group):
    if type(group) is not int or group not in GROUPS:
        raise ValueError("Expected a group from zero through seven")
    return {"group": group, "growth": {"donor_seeds": [202612051374000 + 8 * group + j for j in GROUPS],
                                       "upper_seed": 202612052374000 + group, "enrollment_cap": ENROLLMENT_CAP,
                                       "repeat_cap": REPEAT_CAP, "use_cap": USE_CAP},
            "historical_sources": {"growth": CODE_SEAL, "lower_layers": DONOR_SEAL}}


@cache
def archive_layers():
    engine = registered()
    previous = prior()
    inherited, references = previous.archive_layers()
    rows, sources = list(inherited), list(references)
    for group in GROUPS:
        path = ARCHIVE / f"donors/group-{group}.json"
        engine.check_seal(DONOR_SEAL, (path,))
        base = previous.checked_base(group, engine.read(path))
        engine.require({v for law in base for v in law} == set(range(27)), "A direct cohort reference lost an original name")
        rows.append((str(path.relative_to(ROOT)), base))
        sources.append(engine.reference(path))
    engine.require(len(inherited) == 195 and len(rows) == len({label for label, _ in rows}) == ARCHIVE_COUNT,
                   "The registered archive must contain all 203 reference layers")
    return tuple(rows), tuple(sources)


def compare_archive(base, earlier=()):
    engine = registered()
    archived, _ = archive_layers()
    rows = archived + tuple(earlier)
    degree = engine.degrees(base)
    checks = []
    for label, other in rows:
        if len(other) == len(base) and engine.degrees(other) == degree:
            match = prior().isomorphism(base, other)
            checks.append({"label": label, "isomorphic": match is not None, "mapping": match})
    return {"archived_rosters": len(archived), "earlier_selected_rosters": len(earlier),
            "ruled_out_by_size_or_degree": len(rows) - len(checks), "incidence_checks": checks,
            "inequivalent": not any(row["isomorphic"] for row in checks)}


def earlier_donors(group, parent):
    """Every earlier group must have a donor disposition, including exhaustion."""
    engine = registered()
    comparison, records = [], []
    for index in range(group):
        path = parent / f"group-{index}.json"
        donor = engine.read(path)
        engine.require(donor["authority"] == schedule(index) and donor["group"] == index
                       and donor["outcome"] in ("selected", "exhausted"), "Missing or incorrect earlier donor disposition")
        ref = engine.reference(path)
        records.append({"group": index, "outcome": donor["outcome"], "record": ref})
        if donor["outcome"] == "selected":
            comparison.append((ref["path"], checked_base(index, donor)))
    return tuple(comparison), records


def select_donor(group, path):
    engine = registered()
    authority = schedule(group)
    path = Path(path).resolve()
    engine.require(not path.exists(), "The donor ledger already exists")
    _, references = archive_layers()
    earlier, records = earlier_donors(group, path.parent)
    sampler = engine.donor_engine()
    attempts, base = [], None
    for index, seed in enumerate(authority["growth"]["donor_seeds"]):
        row = sampler._attempt(seed)
        row["index"] = index
        attempts.append(row)
        if not row["qualified"]:
            continue
        candidate = tuple(map(tuple, row["record"]["thinned list"]))
        row["full_archive_comparison"] = match = compare_archive(candidate, earlier)
        if match["inequivalent"]:
            base = candidate
            break
        prior_labels = {label for label, _ in earlier}
        row.update(qualified=False, reason="earlier_cohort_isomorph" if any(result["isomorphic"] and result["label"] in prior_labels
                                                                         for result in match["incidence_checks"]) else "archived_isomorph")
    result = {"group": group, "authority": authority, "settings": sampler.SETTINGS, "reference_archives": references,
              "earlier_donors": records, "engine": engine.reference(engine.PREVIOUS_GROWTH / "origin.py"),
              "engine_sha256": sampler._sources(), "attempts": attempts, "seed_count": len(attempts),
              "outcome": "selected" if base else "exhausted", "base": base,
              "base_sha256": engine.digest(base) if base else None, "seed": attempts[-1]["record"]["seed"] if base else None}
    engine.write_record(path, result)
    return result


def checked_base(group, donor):
    engine = registered()
    authority = schedule(group)
    engine.require(donor["outcome"] == "selected" and donor["group"] == group and donor["authority"] == authority,
                   "A growth phase requires its own selected donor")
    base = tuple(map(tuple, donor["base"]))
    attempts = donor["attempts"]
    earlier = donor["earlier_donors"]
    seeds = [row["record"]["seed"] for row in attempts]
    engine.require([r["group"] for r in earlier] == list(range(group)) and 0 < len(seeds) <= len(GROUPS)
                   and len(seeds) == donor["seed_count"] and seeds == authority["growth"]["donor_seeds"][:len(seeds)]
                   and donor["seed"] == seeds[-1] and attempts[-1]["qualified"] and not any(row["qualified"] for row in attempts[:-1]),
                   "The selected donor skips its group order or an earlier eligible attempt")
    comparison = attempts[-1]["full_archive_comparison"]
    engine.require(comparison["archived_rosters"] == ARCHIVE_COUNT and comparison["inequivalent"]
                   and comparison["earlier_selected_rosters"] == sum(r["outcome"] == "selected" for r in earlier)
                   and tuple(map(tuple, attempts[-1]["record"]["thinned list"])) == base
                   and donor["base_sha256"] == engine.digest(base), "The selected donor differs from its admitted comparison record")
    return base


def _advance(base, seed, cap, observer, previous=None):
    return registered()._stream(base, seed, cap, observer, previous=previous)


def enroll(group, donor, observer, path):
    engine = registered()
    authority = schedule(group)
    base, path = checked_base(group, donor), Path(path)
    engine.require(not path.exists(), "The enrollment ledger already exists")
    result = _advance(base, authority["growth"]["upper_seed"], ENROLLMENT_CAP, observer)
    result.update(group=group, authority=authority, donor_sha256=engine.digest(donor), phase="enrollment")
    engine.write_record(path, result)
    return result


def _check_predecessor(group, donor, record, phase, path):
    engine = registered()
    authority = schedule(group)
    base = checked_base(group, donor)
    engine.require(record["phase"] == phase and record["group"] == group and record["authority"] == authority
                   and record["donor_sha256"] == engine.digest(donor) and record["stop"] == "observer"
                   and record["decision"] and not path.exists(), f"The next phase requires its own sealed {phase} decision")
    return base, authority


def repeat(group, donor, enrollment, observer, path):
    """Read up to 64 accepted births after the M lock, stopping synchronously at K."""
    engine = registered()
    path = Path(path)
    base, authority = _check_predecessor(group, donor, enrollment, "enrollment", path)
    age = enrollment["terminal_birth"]
    engine.require(1 <= age <= ENROLLMENT_CAP, "The enrolled M birth lies outside its cap")
    result = _advance(base, authority["growth"]["upper_seed"], age + REPEAT_CAP, observer, enrollment)
    result.update(group=group, authority=authority, donor_sha256=engine.digest(donor), phase="repeat",
                  enrollment_sha256=engine.digest(enrollment), enrollment_birth=age, enrollment_decision=enrollment["decision"])
    engine.write_record(path, result)
    return result


def later(group, donor, repeat, observer, path):
    """Read up to 96 accepted births after the K lock using the identical stream."""
    engine = registered()
    path = Path(path)
    base, authority = _check_predecessor(group, donor, repeat, "repeat", path)
    age, m = repeat["terminal_birth"], repeat["enrollment_birth"]
    engine.require(1 <= m <= ENROLLMENT_CAP and m == repeat["starting_accepted_position"] and m < age <= m + REPEAT_CAP,
                   "The locked K birth lies outside its cap or has a different M prefix")
    result = _advance(base, authority["growth"]["upper_seed"], age + USE_CAP, observer, repeat)
    result.update(group=group, authority=authority, donor_sha256=engine.digest(donor), phase="continuation",
                  enrollment_sha256=repeat["enrollment_sha256"], enrollment_birth=m, enrollment_decision=repeat["enrollment_decision"],
                  repeat_sha256=engine.digest(repeat), repeat_birth=age, repeat_decision=repeat["decision"])
    engine.write_record(path, result)
    return result


def pilot():
    """Replay the archived donor and old history at all three stops; open no fresh seeds."""
    engine = registered()
    started = perf_counter()
    paths = [ARCHIVE / f"{part}/group-6.json" for part in ("donors", "enrollment", "later")]
    k_path = ROOT / "research" / PRIOR / "near_99/selection.json"
    for path, revision in zip((*paths, k_path), (DONOR_SEAL, ARCHIVED_M, ARCHIVED_LATER, ARCHIVED_K), strict=True):
        engine.check_seal(revision, (path,))
    donor, prefix, finished = map(engine.read, paths)
    k = engine.read(k_path)["choice"]
    regenerated = engine.donor_engine()._attempt(donor["seed"])
    base = prior().checked_base(6, donor)
    engine.require(engine.encode(regenerated["record"]) == engine.encode(donor["attempts"][-1]["record"]), "The archived donor changed")
    check = compare_archive(base, (("archived donor as an earlier hypothetical cohort member", base),))
    engine.require(not check["inequivalent"] and check["archived_rosters"] == ARCHIVE_COUNT
                   and {row["label"] for row in check["incidence_checks"] if row["isomorphic"]} >=
                   {str(paths[0].relative_to(ROOT)), "archived donor as an earlier hypothetical cohort member"},
                   "The archive or earlier-donor comparison misses the calibration roster")

    def stop_at(age, decision):
        def observe(birth, _knot, _stage, *, offer):
            engine.require(offer["birth"] == birth <= age, "The generator inspected a future birth after a frozen decision")
            return decision if birth == age else None
        return observe

    seed = prefix["seed"]
    m_age, k_age, n_age = prefix["terminal_birth"], k["birth"], 99
    m = _advance(base, seed, ENROLLMENT_CAP, stop_at(m_age, prefix["decision"]))
    k_stage = _advance(base, seed, m_age + REPEAT_CAP, stop_at(k_age, k), json.loads(engine.encode(m)))
    n = _advance(base, seed, k_age + USE_CAP, stop_at(n_age, {"birth": n_age}), json.loads(engine.encode(k_stage)))
    observed = json.loads(engine.encode(m))
    engine.require(all(observed[key] == prefix[key] for key in ("births", "raw", "accepted_events", "refusals", "checkpoint", "decision")),
                   "The B373 enrolled prefix changed")
    for actual, age in ((k_stage, k_age), (n, n_age)):
        event = finished["accepted_events"][age - 1]
        observed = json.loads(engine.encode(actual))
        engine.require(observed["raw"] == finished["raw"][:event["raw_draw"]] and observed["births"] == finished["births"][:age]
                       and observed["accepted_events"] == finished["accepted_events"][:age] and observed["terminal_birth"] == age
                       and observed["stage_sha256"] == event["stage_sha256"], "A split phase changed the raw or accepted clock")
    return {"reference_rosters": len(archive_layers()[0]), "archive_and_earlier_match_found": True,
            "checkpoint_births": [m_age, k_age, n_age], "exact_raw_and_accepted_ledgers": True,
            "raw_offers_at_stops": [len(stage["raw"]) for stage in (m, k_stage, n)], "seconds": perf_counter() - started}


if __name__ == "__main__":
    if sys.argv[1:] != ["pilot"]:
        raise SystemExit("Use growth.py pilot for sealed archived calibration.")
    print(json.dumps(pilot(), indent=2))
