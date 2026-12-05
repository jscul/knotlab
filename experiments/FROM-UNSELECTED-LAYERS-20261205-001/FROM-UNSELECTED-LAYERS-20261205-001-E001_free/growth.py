"""Enroll lower layers first, then advance each one through one physical offer stream."""

from copy import deepcopy
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
PAIRED = "PAIRED-SOURCE-GROWTH-20261205-001"
PAIRED_FAMILY = Path(PAIRED) / f"{PAIRED}-E001_free"
PAIRED_CODE = ROOT / "experiments" / PAIRED_FAMILY / "growth.py"
PAIRED_CODE_SEAL = "8b592a07d54615ba085e8ff3536ecbdb5beb626b"
PAIRED_DONORS_SEAL = "89ea3155a063b30952846670e4765a7aa3dd2ad2"
PAIRED_ARCHIVE = ROOT / "artifacts" / PAIRED_FAMILY
GROUPS = tuple(range(8))
LOWER_SEED_START, UPPER_SEED_START = 202612051381000, 202612052381000
ENROLLMENT_CAP, REPEAT_CAP, INTERMEDIATE_CAP, USE_CAP = 64, 64, 96, 96
ARCHIVE_COUNT = 211
WINDOWS = {"enrollment": ENROLLMENT_CAP, "repeat": REPEAT_CAP,
           "intermediate": INTERMEDIATE_CAP, "continuation": USE_CAP}
PARENTS = {"enrollment": None, "repeat": "enrollment", "intermediate": "repeat", "continuation": "intermediate"}
MARKERS = {"enrollment": "M", "repeat": "K", "intermediate": "N"}


@cache
def prior():
    saved = subprocess.check_output(["git", "show", f"{PAIRED_CODE_SEAL}:{PAIRED_CODE.relative_to(ROOT)}"], cwd=ROOT)
    if PAIRED_CODE.read_bytes() != saved:
        raise ValueError("The inherited paired-source growth adapter differs from its seal")
    spec = spec_from_file_location("_unselected_layers_paired_growth", PAIRED_CODE)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def registered():
    return prior().registered()


def schedule(group):
    if type(group) is not int or group not in GROUPS:
        raise ValueError("Expected a group from zero through seven")
    return {"group": group,
            "growth": {"donor_seeds": [LOWER_SEED_START + 8 * group + j for j in GROUPS],
                       "upper_seed": UPPER_SEED_START + group, "enrollment_cap": ENROLLMENT_CAP,
                       "repeat_cap": REPEAT_CAP, "intermediate_cap": INTERMEDIATE_CAP, "use_cap": USE_CAP},
            "historical_sources": {"growth": PAIRED_CODE_SEAL, "lower_layers": PAIRED_DONORS_SEAL}}


@cache
def archive_layers():
    """Recover every inherited reference and all eight sealed paired-source donors."""
    previous = prior()
    engine = registered()
    inherited, references = previous.archive_layers()
    rows, files = list(inherited), list(references)
    for group in previous.GROUPS:
        path = PAIRED_ARCHIVE / f"donors/group-{group}.json"
        engine.check_seal(PAIRED_DONORS_SEAL, (path,))
        base = previous.checked_base(group, engine.read(path))
        engine.require({v for law in base for v in law} == set(range(27)), "A sealed B374 donor lost an original distinction")
        rows.append((str(path.relative_to(ROOT)), base))
        files.append(engine.reference(path))
    engine.require(len(inherited) == previous.ARCHIVE_COUNT and len(rows) - len(inherited) == len(previous.GROUPS)
                   and len(rows) == len({label for label, _ in rows}) == ARCHIVE_COUNT,
                   "The reference roster must contain the 203 inherited layers and all eight B374 donors")
    return tuple(rows), tuple(files)


def compare_archive(base, earlier=()):
    """Find exact incidence matches after the invariant size and degree checks."""
    engine = registered()
    archived, _ = archive_layers()
    rows = archived + tuple(earlier)
    degree = engine.degrees(base)
    checks = []
    for label, other in rows:
        if len(other) == len(base) and engine.degrees(other) == degree:
            match = prior().prior().isomorphism(base, other)
            checks.append({"label": label, "isomorphic": match is not None, "mapping": match})
    return {"archived_rosters": len(archived), "earlier_selected_rosters": len(earlier),
            "ruled_out_by_size_or_degree": len(rows) - len(checks), "incidence_checks": checks,
            "inequivalent": not any(row["isomorphic"] for row in checks)}


def _read_donor(group, record):
    engine = registered()
    authority = schedule(group)
    attempts = record["attempts"]
    planned = authority["growth"]["donor_seeds"]
    seeds = [trial["record"]["seed"] for trial in attempts]
    selected = record["outcome"] == "selected"
    earlier = record["earlier_donors"]
    engine.require(record["group"] == group and record["authority"] == authority
                   and record["outcome"] in ("selected", "exhausted")
                   and [entry["group"] for entry in earlier] == list(range(group))
                   and record["seed_count"] == len(seeds) and 0 < len(seeds) <= len(planned)
                   and seeds == planned[:len(seeds)] and [trial["index"] for trial in attempts] == list(range(len(seeds)))
                   and [trial["qualified"] for trial in attempts] == [False] * (len(seeds) - 1) + [selected],
                   "The donor record skips an earlier group or seed disposition")
    if not selected:
        engine.require(len(seeds) == len(planned) and all(record[key] is None for key in ("base", "base_sha256", "seed")),
                       "An exhausted donor must reach the end of its registered seed order")
        return None

    base = tuple(map(tuple, record["base"]))
    match = attempts[-1]["full_archive_comparison"]
    engine.require(record["seed"] == seeds[-1] and base == tuple(map(tuple, attempts[-1]["record"]["thinned list"]))
                   and record["base_sha256"] == engine.digest(base) and match["inequivalent"]
                   and match["archived_rosters"] == ARCHIVE_COUNT
                   and match["earlier_selected_rosters"] == sum(entry["outcome"] == "selected" for entry in earlier),
                   "The admitted donor differs from its ordered structural comparison")
    return base


def checked_base(group, donor):
    base = _read_donor(group, donor)
    registered().require(base is not None, "Upper growth requires an admitted lower layer")
    return base


def earlier_donors(group, directory):
    """Require every prior group disposition, including seeds that exhausted."""
    engine = registered()
    comparisons, records = [], []
    for index in range(group):
        path = directory / f"group-{index}.json"
        record = engine.read(path)
        base = _read_donor(index, record)
        reference = engine.reference(path)
        records.append({"group": index, "outcome": record["outcome"], "record": reference})
        if base is not None:
            comparisons.append((reference["path"], base))
    return tuple(comparisons), records


def select_donor(group, path):
    """Write the first eligible donor or explicit exhaustion before any upper draw."""
    engine = registered()
    authority = schedule(group)
    path = Path(path).resolve()
    engine.require(not path.exists(), "The lower donor record already exists")
    _, references = archive_layers()
    earlier, records = earlier_donors(group, path.parent)
    earlier_labels = {label for label, _ in earlier}
    sampler = engine.donor_engine()
    attempts, base = [], None
    for index, seed in enumerate(authority["growth"]["donor_seeds"]):
        trial = sampler._attempt(seed)
        trial["index"] = index
        attempts.append(trial)
        if not trial["qualified"]:
            continue
        candidate = tuple(map(tuple, trial["record"]["thinned list"]))
        trial["full_archive_comparison"] = match = compare_archive(candidate, earlier)
        if match["inequivalent"]:
            base = candidate
            break
        earlier_match = any(row["isomorphic"] and row["label"] in earlier_labels for row in match["incidence_checks"])
        trial.update(qualified=False, reason="earlier_cohort_isomorph" if earlier_match else "archived_isomorph")
    result = {"group": group, "authority": authority, "settings": sampler.SETTINGS, "reference_archives": references,
              "earlier_donors": records, "engine": engine.reference(engine.PREVIOUS_GROWTH / "origin.py"),
              "engine_sha256": sampler._sources(), "attempts": attempts, "seed_count": len(attempts),
              "outcome": "selected" if base is not None else "exhausted", "base": base,
              "base_sha256": engine.digest(base) if base is not None else None,
              "seed": attempts[-1]["record"]["seed"] if base is not None else None}
    _read_donor(group, result)
    engine.write_record(path, result)
    return result


def _stream_phase(phase, base, seed, observer, *, parent=None, previous=None):
    engine = registered()
    parent_phase = PARENTS[phase]
    if parent_phase is None:
        engine.require(parent is None, "Enrollment starts at the selected lower roster")
        start = 0
        markers = {}
    else:
        engine.require(parent is not None and parent["phase"] == parent_phase and parent["stop"] == "observer"
                       and parent["decision"], f"The {phase} window requires its own stopped {parent_phase} decision")
        start = parent["terminal_birth"]
        markers = dict(parent["markers"])
        engine.require(markers[MARKERS[parent_phase]] == start
                       and parent["phase_start_birth"] < start <= parent["requested_absolute_cap"]
                       == parent["phase_start_birth"] + WINDOWS[parent_phase], "The earlier marker lies outside its registered window")
    cap = start + WINDOWS[phase]
    parent_hash = engine.digest(parent) if parent is not None else None
    if previous is not None:
        engine.require(previous["phase"] == phase and previous["phase_parent_sha256"] == parent_hash
                       and previous["phase_start_birth"] == start and previous["requested_absolute_cap"] == cap
                       and previous["stop"] == "observer" and previous["decision"] and start < previous["terminal_birth"] < cap,
                       "The same-phase checkpoint does not extend the registered window")
        if parent is not None:
            engine.require(previous["raw"][:len(parent["raw"])] == parent["raw"], "The resumed phase changes its predecessor's offers")

    def observe(birth, knot, stage, *, offer):
        return observer(birth, knot, stage, offer=deepcopy(offer))

    result = engine._stream(base, seed, cap, observe, previous=previous if previous is not None else parent)
    if phase in MARKERS and result["decision"] is not None:
        markers[MARKERS[phase]] = result["terminal_birth"]
    result.update(phase=phase, phase_start_birth=start, phase_parent_sha256=parent_hash,
                  resumed_from_sha256=engine.digest(previous) if previous is not None else None, markers=markers)
    return result


def _run_phase(phase, group, donor, observer, path, *, parent=None, previous=None):
    engine = registered()
    authority = schedule(group)
    base = checked_base(group, donor)
    path = Path(path)
    engine.require(not path.exists(), "The physical phase ledger already exists")
    donor_hash = engine.digest(donor)
    for prefix in (parent, previous):
        if prefix is not None:
            engine.require(prefix["group"] == group and prefix["authority"] == authority
                           and prefix["donor_sha256"] == donor_hash, "The phase uses another enrolled donor or group")
    result = _stream_phase(phase, base, authority["growth"]["upper_seed"], observer, parent=parent, previous=previous)
    result.update(group=group, authority=authority, donor_sha256=donor_hash)
    engine.write_record(path, result)
    return result


def enroll(group, donor, observer, path):
    """Expose at most the first 64 accepted births to the observer for M."""
    return _run_phase("enrollment", group, donor, observer, path)


def repeat(group, donor, enrollment, observer, path):
    """Expose at most 64 further births to the observer for K."""
    return _run_phase("repeat", group, donor, observer, path, parent=enrollment)


def intermediate(group, donor, repeat, observer, path, *, previous=None):
    """Expose at most 96 further births for the first eligible N."""
    return _run_phase("intermediate", group, donor, observer, path, parent=repeat, previous=previous)


def later(group, donor, intermediate, observer, path, *, previous=None):
    """Continue at most 96 births beyond N, with no draw after a stopping decision."""
    return _run_phase("continuation", group, donor, observer, path, parent=intermediate, previous=previous)
