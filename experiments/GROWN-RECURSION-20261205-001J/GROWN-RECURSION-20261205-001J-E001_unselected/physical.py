"""Sealed lower-layer sampling and native upper offers with synchronous stops."""

from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from subprocess import check_output


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
DECLARATION = Path("research") / TICKET / "preregistration.md"
SEEDS = DECLARATION.with_name("seeds.json")
PAYMENT = DECLARATION.with_name("source_payment.md")
PAYMENT_SEAL = "2c639fae06bfb112bce1b8be1b88f5e201c5980d"
B381 = "FROM-UNSELECTED-LAYERS-20261205-001"
B381_CODE = "bdc399bfed9ad053f963e361c3e606f917f4cf90"
B381_DONORS = "c41d374838141258e507ef39c3ae124f412830d3"
B381_UPPER = "70351455420c28a06ea1e0289e7e5de5a7c7c54c"
B381_FAMILY = Path(B381) / f"{B381}-E001_free"
GROUPS = tuple(range(8))
ARCHIVE_COUNT = 219
CAPS = {"M": 64, "R": 64, "use": 47}
PARENTS = {"M": None, "R": "M", "use": "R"}


def require(test, message):
    if not test:
        raise ValueError(message)


def sealed(revision, relative):
    return check_output(["git", "show", f"{revision}:{relative.as_posix()}"], cwd=ROOT)


@cache
def prior():
    relative = Path("experiments") / B381_FAMILY / "growth.py"
    path = ROOT / relative
    require(path.read_bytes() == sealed(B381_CODE, relative), "The inherited B381 sampler differs from its code seal")
    spec = spec_from_file_location("j_b381_growth", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def registered():
    return prior().registered()


def authorize(design, code, group):
    require(group in GROUPS and type(group) is int and design and code, "Unregistered group or missing authority")
    engine = registered()
    engine.check_seal(design, tuple(ROOT / name for name in (DECLARATION, SEEDS)) + (HERE / "contract.json",))
    engine.check_seal(PAYMENT_SEAL, (ROOT / PAYMENT,))
    engine.check_seal(code, (HERE / "physical.py", HERE / "job.py"))
    check_output(["git", "merge-base", "--is-ancestor", design, code], cwd=ROOT)
    check_output(["git", "merge-base", "--is-ancestor", PAYMENT_SEAL, code], cwd=ROOT)
    settings = json.loads(sealed(design, SEEDS))
    groups = settings["groups"]
    require(settings["schema_version"] == 1 and [record["group"] for record in groups] == list(GROUPS)
            and all(len(record["lower_seeds"]) == 8 for record in groups), "The sealed seed bank is incomplete")
    numbers = [seed for record in groups for seed in (*record["lower_seeds"], record["upper_seed"])]
    require(all(type(seed) is int and seed >= 0 for seed in numbers) and len(set(numbers)) == len(numbers),
            "Every selected lower attempt and upper group must use a disjoint integer seed")
    return {"design": design, "physical_code": code, "group": group, "seeds": groups[group],
            "caps": CAPS, "inherited_lower_code": B381_CODE, "last_closed_donor_seal": B381_DONORS,
            "seed_reference": engine.reference(ROOT / SEEDS), "payment_rule_seal": PAYMENT_SEAL}


def archived_donor(group):
    require(group in GROUPS, "Unregistered historical donor group")
    path = Path("artifacts") / B381_FAMILY / "donors" / f"group-{group}.json"
    donor = json.loads(sealed(B381_DONORS, path))
    base = prior().checked_base(group, donor)
    require({v for law in base for v in law} == set(range(27)), "An archived lower donor lost a declared original distinction")
    return base, donor, {"path": path.as_posix(), "seal": B381_DONORS}


@cache
def archive_layers():
    previous, records = prior().archive_layers()
    layers, refs = list(previous), list(records)
    for group in GROUPS:
        base, _, reference = archived_donor(group)
        path = ROOT / reference["path"]
        require(path.read_bytes() == sealed(B381_DONORS, path.relative_to(ROOT)),
                "A closed B381 donor differs from its seal")
        layers.append((reference["path"], base))
        refs.append({**registered().reference(path), "seal": reference["seal"]})
    require(len(previous) == 211 and len(layers) == len({name for name, _ in layers}) == ARCHIVE_COUNT,
            "The comparison must include the 211 inherited starts and all eight new B381 donors")
    return tuple(layers), tuple(refs)


def compare_archive(base, earlier):
    engine = registered()
    archived, _ = archive_layers()
    comparisons = archived + tuple(earlier)
    degree = engine.degrees(base)
    checks = []
    for label, other in comparisons:
        if len(other) == len(base) and engine.degrees(other) == degree:
            mapping = prior().prior().prior().isomorphism(base, other)
            checks.append({"path": label, "isomorphic": mapping is not None, "mapping": mapping})
    return {"archived": len(archived), "preceding_J_donors": len(earlier),
            "ruled_out_by_size_or_degree": len(comparisons) - len(checks), "incidence_checks": checks,
            "inequivalent": not any(row["isomorphic"] for row in checks)}


def checked_donor(donor, authority):
    attempts, group = donor["attempts"], authority["group"]
    seeds = [row["record"]["seed"] for row in attempts]
    selected = donor["outcome"] == "selected"
    require(donor["authority"] == authority and donor["group"] == group and donor["outcome"] in ("selected", "exhausted")
            and 0 < len(seeds) == donor["seed_count"] <= 8 and seeds == authority["seeds"]["lower_seeds"][:len(seeds)]
            and [row["index"] for row in attempts] == list(range(len(seeds)))
            and [row["qualified"] for row in attempts] == [False] * (len(seeds) - 1) + [selected]
            and [entry["group"] for entry in donor["earlier"]] == list(range(group)),
            "A donor record switches order, authority, or outcome")
    if not selected:
        require(len(seeds) == 8 and all(donor[key] is None for key in ("base", "base_sha256", "seed")),
                "An exhausted seed group must retain all eight attempted dispositions")
        return None
    base = tuple(map(tuple, donor["base"]))
    compared = attempts[-1]["full_archive_comparison"]
    require(seed_matches(donor, seeds[-1], base) and compared["inequivalent"] and compared["archived"] == ARCHIVE_COUNT
            and compared["preceding_J_donors"] == sum(row["outcome"] == "selected" for row in donor["earlier"])
            and registered().digest(base) == donor["base_sha256"] and {v for law in base for v in law} == set(range(27)),
            "The first admitted donor is not the certified independently grown roster")
    return base


def seed_matches(donor, seed, base):
    return donor["seed"] == seed and base == tuple(map(tuple, donor["attempts"][-1]["record"]["thinned list"]))


def select_donor(group, design, code, path):
    engine, authority = registered(), authorize(design, code, group)
    require(not path.exists(), "The donor path already exists")
    _, references = archive_layers()
    earlier, dispositions = [], []
    for previous in range(group):
        existing = path.with_name(f"group-{previous}.json")
        saved = engine.read(existing)
        base = checked_donor(saved, authorize(design, code, previous))
        ref = engine.reference(existing)
        if base is not None:
            earlier.append((ref["path"], base))
        dispositions.append({"group": previous, "outcome": saved["outcome"], "record": ref})

    donor_engine = engine.donor_engine()
    attempts, selected = [], None
    for index, seed in enumerate(authority["seeds"]["lower_seeds"]):
        attempt = donor_engine._attempt(seed)
        attempts.append(attempt)
        attempt["index"] = index
        if not attempt["qualified"]:
            continue
        candidate = tuple(map(tuple, attempt["record"]["thinned list"]))
        attempt["full_archive_comparison"] = match = compare_archive(candidate, earlier)
        if match["inequivalent"]:
            selected = candidate
            break
        attempt.update(qualified=False, reason="equivalent_earlier_donor")
    donor = {"group": group, "authority": authority, "reference_archives": references, "earlier": dispositions,
             "settings": donor_engine.SETTINGS, "engine_sha256": donor_engine._sources(), "attempts": attempts, "seed_count": len(attempts),
             "outcome": "selected" if selected is not None else "exhausted",
             "base": selected, "base_sha256": engine.digest(selected) if selected else None,
             "seed": attempts[-1]["record"]["seed"] if selected else None}
    checked_donor(donor, authority)
    path.parent.mkdir(parents=True, exist_ok=True)
    engine.write_record(path, donor)
    return donor


def phase(name, donor, authority, observer, path, *, parent=None):
    """Resume only the exact checkpoint that stopped on the prior required mark."""
    engine = registered()
    base = checked_donor(donor, authority)
    require(base is not None and name in PARENTS and not path.exists(), "Unknown phase, spent layer, or existing tape")
    needed = PARENTS[name]
    seed = authority["seeds"]["upper_seed"]
    donor_hash = engine.digest(donor)
    if needed is None:
        require(parent is None, "Initial upper growth cannot use an earlier upper tape")
        start = 0
    else:
        require(parent and parent["phase"] == needed and parent["stop"] == "observer"
                and parent["decision"]["phase"] == needed and parent["decision"]["birth"] == parent["terminal_birth"]
                and parent["authority"] == authority and parent["donor_sha256"] == donor_hash and parent["seed"] == seed,
                "The next phase lacks the exact prior drawn mark and checkpoint")
        start = parent["terminal_birth"]
    cap = start + CAPS[name]
    tape = engine._stream(base, seed, cap, observer, previous=parent)
    require(tape["starting_accepted_position"] == start and start < tape["terminal_birth"] <= cap
            and (parent is None or tape["raw"][:len(parent["raw"])] == parent["raw"]),
            "The physical generator skipped an age or changed its earlier raw stream")
    tape.update(phase=name, phase_start_birth=start, authority=authority, donor_sha256=donor_hash,
                parent_sha256=None if parent is None else engine.digest(parent))
    path.parent.mkdir(parents=True, exist_ok=True)
    engine.write_record(path, tape)
    return tape
