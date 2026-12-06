"""Independently authenticate chosen lower rosters and their exact upper tapes."""

from argparse import ArgumentParser
from functools import cache
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
B381 = "FROM-UNSELECTED-LAYERS-20261205-001"
B381_DONORS = "c41d374838141258e507ef39c3ae124f412830d3"
B381_UPPER = "70351455420c28a06ea1e0289e7e5de5a7c7c54c"
GROUPS = tuple(range(8))
CAPS = {"M": 64, "R": 64, "use": 47}
FAMILY = f"{TICKET}/{TICKET}-E001_unselected"
ARTIFACT = f"artifacts/{FAMILY}"
SEED_RECORD = f"research/{TICKET}/seeds.json"

sys.path.append(str(ROOT / "research" / B381 / "independent"))
sys.path.append(str(ROOT / "research/FREE-FROM-BIRTH-24-20261205-001/independent"))
import donors381
import records381
from audit_inputs import donor_attempt
from donor370 import LEGACY, matching_refs
from relations370 import digest, git_bytes, require


def equal(shown, expected, wording):
    require(json.dumps(shown, sort_keys=True) == json.dumps(expected, sort_keys=True), f"Independent result differs at {wording}")


def sealed(revision, path):
    blob = git_bytes(revision, path)
    return json.loads(gzip.decompress(blob) if path.endswith(".gz") else blob), {"commit": revision, "path": path, "sha256": sha256(blob).hexdigest()}


def save(name, evidence, timing=None):
    path = HERE / name
    receipt = {"evidence": evidence, "timing": timing}
    blob = (json.dumps(receipt, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")
    data = gzip.compress(blob, mtime=0) if path.suffix == ".gz" else blob
    if path.exists():
        earlier = path.read_bytes()
        content = json.loads(gzip.decompress(earlier) if path.suffix == ".gz" else earlier)
        equal(content["evidence"], evidence, f"the existing {name} evidence")
    else:
        temporary = path.with_suffix(".tmp")
        temporary.write_bytes(data)
        temporary.replace(path)
    return {"path": str(path), "sha256": sha256(path.read_bytes()).hexdigest()}


@cache
def lower_archive():
    """Close all 211 earlier references and the eight independently drawn B381 rosters."""
    previous, locations = records381.old_catalogue()
    layers, locations = list(previous), dict(locations)
    for group in GROUPS:
        path = donors381.path("donors", group)
        doc, ref = sealed(B381_DONORS, path)
        base = tuple(map(tuple, doc["base"]))
        require(doc["outcome"] == "selected" and len(set().union(*base)) == 27 and doc["base_sha256"] == digest(base),
                "A closed B381 lower layer has a different complete roster")
        require(not any(matching_refs(base, layers).values()), "One enrolled B381 donor already had a typed equivalent")
        layers.append((path, base))
        locations[path] = ref["commit"]
    require(len(layers) == len({n for n, _ in layers}) == 219, "The complete historical lower archive differs")
    return tuple(layers), locations


def seed_bank(design):
    raw, reference = sealed(design, SEED_RECORD)
    groups = raw["groups"]
    require(raw["schema_version"] == 1 and [row["group"] for row in groups] == list(GROUPS)
            and all(len(row["lower_seeds"]) == 8 for row in groups), "The frozen J lower/upper ordering differs")
    registered = [seed for row in groups for seed in (*row["lower_seeds"], row["upper_seed"])]
    require(all(type(seed) is int for seed in registered) and len(registered) == len(set(registered)) == 72, "J's 64 lower and eight upper seeds are not distinct")
    return groups, reference


def normalize(attempt, past, enrolled):
    """Translate the J receipt's labels to the independent native donor reader."""
    trial = dict(attempt)
    comparison = trial.get("full_archive_comparison")
    if comparison is not None:
        require(comparison["archived"] == len(past) and comparison["preceding_J_donors"] == len(enrolled),
                "The lower typed comparison entered a different population")
        trial["full_archive_comparison"] = dict(comparison, archived_rosters=len(past) + len(enrolled),
                                                incidence_checks=[r | {"label": r["path"]} for r in comparison["incidence_checks"]])
    return trial


def validate_donor(group, donor, schedule, previously_issued, earlier_layers, design, code, closed):
    authority = donor["authority"]
    require(donor["group"] == authority["group"] == schedule["group"] == group and authority["design"] == design
            and authority["physical_code"] == code and authority["seeds"] == schedule and authority["caps"] == CAPS,
            "A lower disposition changes the frozen authority")
    history, locations = lower_archive()
    refs = donor["reference_archives"]
    require(set(locations) == {p["path"] for p in refs} and len(refs) == len(locations), "Some historical lower reference paths are missing or repeated")
    for row in refs:
        old = git_bytes(locations[row["path"]], row["path"])
        require(sha256(old).hexdigest() == row["sha256"], "A selected layer differs from its sealed historical comparator")
    for relative, check in donor["engine_sha256"].items():
        old = git_bytes(LEGACY, relative)
        require(sha256(old).hexdigest() == check and (ROOT / relative).read_bytes() == old, "The inherited independent lower sampler differs from its frozen bytes")
    predecessors = donor["earlier"]
    require([p["group"] for p in predecessors] == list(range(group)) and len(predecessors) == len(previously_issued),
            "A selected layer skips a previous cohort disposition")
    for earlier, prior in zip(predecessors, previously_issued, strict=True):
        saved, rec = sealed(closed, earlier["record"]["path"])
        require(saved == prior and rec["sha256"] == earlier["record"]["sha256"] and earlier["outcome"] == prior["outcome"],
                "The donor compares a different previously enrolled group")

    attempts = donor["attempts"]
    require(0 < len(attempts) == donor["seed_count"] <= 8 and [r["index"] for r in attempts] == list(range(len(attempts))), "The allowed lower attempt order differs")
    checks = []
    for index, trial in enumerate(attempts):
        step, base = donor_attempt(normalize(trial, history, earlier_layers), schedule["lower_seeds"][index], history + tuple(earlier_layers))
        checks.append(step)
        if step["qualified"]:
            require(index + 1 == len(attempts) and donor["outcome"] == "selected" and donor["seed"] == step["seed"]
                    and tuple(map(tuple, donor["base"])) == base and donor["base_sha256"] == digest(base),
                    "This group did not retain the first independently validated typed donor")
            return base, {"group": group, "roster_sha256": digest(base), "knots": len(base), "selected_seed": step["seed"], "all_attempts": checks}
    require(len(checks) == 8 and donor["outcome"] == "exhausted" and all(donor[v] is None for v in ("base", "seed", "base_sha256")),
            "A donor group stopped before its first qualifying layer or exact exhaustion")
    return None, {"group": group, "roster_sha256": None, "selected_seed": None, "all_attempts": checks}


def read_donors(design, code, closed, paths):
    """Run only on a separately issued complete lower enrollment seal."""
    records381.ancestry(design, code, closed)
    schedules, reference = seed_bank(design)
    require(len(paths) == 8, "All eight lower enrollment dispositions must be sealed before upper growth")
    already, selected, receipts, roster = [], [], [], {}
    for group, (path, row) in enumerate(zip(paths, schedules, strict=True)):
        doc, binding = sealed(closed, path)
        current, checked = validate_donor(group, doc, row, already, selected, design, code, closed)
        already.append(doc)
        receipts.append(checked | {"reference": binding})
        if current is not None:
            roster[group] = current
            selected.append((path, current))
    require(not any(row["isomorphic"] for row in records381.pairwise(roster)), "Two selected layers remain typed equivalent")
    return {"seed_bank": reference, "historical_lower_rosters": 219, "selected": sum(x["selected_seed"] is not None for x in receipts),
            "lower_attempts": sum(len(x["all_attempts"]) for x in receipts), "groups": receipts}, roster, already


def check_tape(base, record, group, phase, seed, donor, parent=None):
    require(record["phase"] == phase and record["authority"] == donor["authority"] and record["donor_sha256"] == digest(donor)
            and record["parent_sha256"] == (None if parent is None else digest(parent)), "A later tape changes its lower donor or earlier accepted branch")
    previous_age = 0 if parent is None else parent["terminal_birth"]
    if parent is not None:
        require(parent["stop"] == "observer" and parent["phase"] == {"R": "M", "use": "R"}[phase]
                and parent["decision"]["birth"] == previous_age, "The phase is opened on an unmarked parent")
    require(record["phase_start_birth"] == previous_age and record.get("group", record["authority"]["group"]) == group,
            "The next phase changes its absolute mark or group")
    normalized = record | {"group": group}
    trace = records381.check_tape(base, normalized, group, seed, CAPS[phase], parent)
    require(record["terminal_birth"] > previous_age and (record["stop"] == "observer"
            or record["stop"] == "cap" and record["terminal_birth"] == previous_age + CAPS[phase]), "A physical window ends without a mark or its full cap")
    return trace


def archived_pilot():
    began = perf_counter()
    group = 2
    lower_file = donors381.path("donors", group)
    lower, reference = sealed(B381_DONORS, lower_file)
    earlier = []
    for old in range(group):
        locator = donors381.path("donors", old)
        table, _ = sealed(B381_DONORS, locator)
        earlier.append((locator, tuple(map(tuple, table["base"]))))
    seeds, upper = donors381.scheduled(group)
    start = perf_counter()
    base, independent = records381.check_donor(group, lower, seeds, earlier)
    lower_s = perf_counter() - start
    require(base is not None and independent["seed"] == lower["seed"], "The archived lower positive control changed")
    from source381 import first_M
    accepted, archive = sealed(B381_UPPER, donors381.path("formation", group))
    birth_count = accepted["terminal_birth"]
    clock_start = perf_counter()
    before, payers, physical = records381.check_tape(base, accepted, group, upper, 64)
    upper_s = perf_counter() - clock_start
    mark_start = perf_counter()
    marked, _, selection = first_M(base, before, payers)
    require(marked is not None and marked["birth"] == birth_count == 24, "The independently checked earliest M fixture must be its recorded birth 24")
    return save("inputs_calibration.json.gz", {"archived_lower": reference, "archived_upper": archive, "initial_mark": marked, "paid_source_selection": selection,
               "lower_check": independent, "upper_check": physical, "historical_elements": len(lower_archive()[0]), "new_J_draws": 0},
                {"elapsed_s": perf_counter() - began, "lower_s": lower_s, "upper_s": upper_s, "earliest_M_s": perf_counter() - mark_start})


def lower_replay(closed):
    paths = [f"{ARTIFACT}/donors/group-{g}.json" for g in GROUPS]
    first, _ = sealed(closed, paths[0])
    authority = first["authority"]
    start = perf_counter()
    report, _, _ = read_donors(authority["design"], authority["physical_code"], closed, paths)
    return save("lower_replay.json.gz", report, {"elapsed_s": perf_counter() - start})


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    routes = p.add_mutually_exclusive_group(required=True)
    routes.add_argument("--archived-inputs", action="store_true")
    routes.add_argument("--lower-seal")
    options = p.parse_args()
    print(json.dumps(archived_pilot() if options.archived_inputs else lower_replay(options.lower_seal), separators=(",", ":")))
