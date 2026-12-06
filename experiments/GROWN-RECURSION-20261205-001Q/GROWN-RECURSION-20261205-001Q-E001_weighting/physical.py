"""Two registered proposal laws on each freshly enrolled lower roster."""

from contextlib import contextmanager, redirect_stdout
from fractions import Fraction
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
import random
from subprocess import check_output
import sys
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
DECLARATION = Path("research") / TICKET / "preregistration.md"
SEEDS = DECLARATION.with_name("seeds.json")
J = "GROWN-RECURSION-20261205-001J"
J_FAMILY = Path(J) / f"{J}-E001_unselected"
J_CODE = "75ad2235357e8b9abe8fe18001ce6758b01d8e4f"
J_DONORS = "da460c2d9ee8286ef9a3f38826939674cb9eb4f8"
GROUPS = tuple(range(8))
ARMS = ("uniform", "newest_pair")
ARCHIVE_COUNT = 227
ORIGINAL = frozenset(range(27))
CAPS = {"M": 64, "R": 64, "use": 47}
PARENTS = {"M": None, "R": "M", "use": "R"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sealed(revision, relative):
    return check_output(["git", "show", f"{revision}:{relative.as_posix()}"], cwd=ROOT)


@cache
def archived():
    path = Path("experiments") / J_FAMILY / "physical.py"
    require((ROOT / path).read_bytes() == sealed(J_CODE, path), "Archived J physical code differs from its seal")
    spec = spec_from_file_location("q_archived_j_physical", ROOT / path)
    result = module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def registered():
    return archived().registered()


def authorize(design, code, group, arm=None):
    require(type(group) is int and group in GROUPS and (arm is None or arm in ARMS), "Unregistered Q group or arm")
    engine = registered()
    engine.check_seal(design, (ROOT / DECLARATION, ROOT / SEEDS, HERE / "contract.json"))
    paths = (HERE / "physical.py",) if arm is None else (HERE / "physical.py", HERE / "job.py")
    engine.check_seal(code, paths)
    check_output(["git", "merge-base", "--is-ancestor", design, code], cwd=ROOT)
    # A later upper integration seal need not change the earlier donor authority.
    donor_code = check_output(["git", "log", "-1", "--format=%H", code, "--", paths[0].relative_to(ROOT)], cwd=ROOT).decode().strip()
    engine.check_seal(donor_code, paths[:1])
    schedule = json.loads(sealed(design, SEEDS))
    groups = schedule["groups"]
    require(schedule["schema_version"] == 1 and [g["group"] for g in groups] == list(GROUPS)
            and all(len(g["lower_seeds"]) == 8 and set(g["upper_seeds"]) == set(ARMS) for g in groups),
            "The sealed Q seed register is incomplete")
    numbers = [seed for g in groups for seed in (*g["lower_seeds"], *g["upper_seeds"].values())]
    require(all(type(seed) is int and seed >= 0 for seed in numbers) and len(set(numbers)) == len(numbers) == 80,
            "Each Q lower attempt and upper arm needs its own integer seed")
    result = {"design": design, "physical_code": donor_code, "group": group, "seeds": groups[group], "caps": CAPS,
              "inherited_physical_code": J_CODE, "last_closed_donor_seal": J_DONORS,
              "seed_reference": engine.reference(ROOT / SEEDS)}
    return result if arm is None else {**result, "arm": arm, "upper_code": code, "upper_seed": groups[group]["upper_seeds"][arm]}


@cache
def j_layers():
    j = archived()
    rows, refs = [], []
    for group in GROUPS:
        relative = Path("artifacts") / J_FAMILY / "donors" / f"group-{group}.json"
        path, original = ROOT / relative, sealed(J_DONORS, relative)
        require(path.read_bytes() == original, "An archived J donor differs from its seal")
        donor = json.loads(original)
        authority = j.authorize(donor["authority"]["design"], J_CODE, group)
        base = j.checked_donor(donor, authority)
        require(base and {name for law in base for name in law} == ORIGINAL, "The sealed J roster is incomplete")
        rows.append((relative.as_posix(), base))
        refs.append({**registered().reference(path), "seal": J_DONORS})
    return tuple(rows), tuple(refs)


@cache
def archive_layers():
    earlier, references = archived().archive_layers()
    additions, new_refs = j_layers()
    rows = earlier + additions
    require(len(earlier) == 219 and len(rows) == len({label for label, _ in rows}) == ARCHIVE_COUNT,
            "The Q reference set needs all 219 older rosters and the eight J donors")
    return rows, references + new_refs


def compare_archive(base, earlier=()):
    rows, _ = archive_layers()
    j_only, _ = j_layers()
    comparison = archived().compare_archive(base, j_only + tuple(earlier))
    return {"archived": len(rows), "preceding_Q_donors": len(earlier),
            "ruled_out_by_size_or_degree": comparison["ruled_out_by_size_or_degree"],
            "incidence_checks": comparison["incidence_checks"], "inequivalent": comparison["inequivalent"]}


def checked_donor(donor, authority):
    canonical = {key: value for key, value in authority.items() if key not in ("arm", "upper_code", "upper_seed")}
    group, attempts = canonical["group"], donor["attempts"]
    seeds = [row["record"]["seed"] for row in attempts]
    selected = donor["outcome"] == "selected"
    require(donor["authority"] == canonical and donor["group"] == group and donor["outcome"] in ("selected", "exhausted")
            and 0 < len(seeds) == donor["seed_count"] <= 8 and seeds == canonical["seeds"]["lower_seeds"][:len(seeds)]
            and [row["index"] for row in attempts] == list(range(len(seeds)))
            and [row["qualified"] for row in attempts] == [False] * (len(seeds) - 1) + [selected]
            and [entry["group"] for entry in donor["earlier"]] == list(range(group)),
            "The Q donor skips a seed, group or disposition")
    if not selected:
        require(len(seeds) == 8 and all(donor[key] is None for key in ("base", "base_sha256", "seed")),
                "A spent Q group needs eight attempted losses and no donor")
        return None
    base = tuple(map(tuple, donor["base"]))
    match = attempts[-1]["full_archive_comparison"]
    require(archived().seed_matches(donor, seeds[-1], base) and match["inequivalent"] and match["archived"] == ARCHIVE_COUNT
            and match["preceding_Q_donors"] == sum(row["outcome"] == "selected" for row in donor["earlier"])
            and registered().digest(base) == donor["base_sha256"] and {v for law in base for v in law} == ORIGINAL,
            "The admitted Q donor differs from its complete typed comparison")
    return base


def select_donor(group, design, code, path):
    """Enroll the first qualified lower seed or retain the spent group."""
    engine, authority = registered(), authorize(design, code, group)
    require(not path.exists() and path.name == f"group-{group}.json", "Use a new donor path in the registered group order")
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
        with redirect_stdout(sys.stderr):
            attempt = donor_engine._attempt(seed)
        attempts.append(attempt)
        attempt["index"] = index
        if not attempt["qualified"]:
            continue
        candidate = tuple(map(tuple, attempt["record"]["thinned list"]))
        comparison = compare_archive(candidate, earlier)
        attempt["full_archive_comparison"] = comparison
        if comparison["inequivalent"]:
            selected = candidate
            break
        attempt.update(qualified=False, reason="equivalent_earlier_donor")
    donor = {"group": group, "authority": authority, "reference_archives": references, "earlier": dispositions,
             "settings": donor_engine.SETTINGS, "engine_sha256": donor_engine._sources(), "attempts": attempts,
             "seed_count": len(attempts), "outcome": "selected" if selected else "exhausted", "base": selected,
             "base_sha256": engine.digest(selected) if selected else None,
             "seed": attempts[-1]["record"]["seed"] if selected else None}
    checked_donor(donor, authority)
    engine.write_record(path, donor)
    return donor


def incident_pairs(held):
    newest = max(pair[1] for pair in held)
    if newest in ORIGINAL:
        return None, ()
    return newest, tuple(pair for pair in held if newest in pair)


def pair_context(stage):
    held = tuple(sorted({pair for knot in stage for pair in combinations(knot, 2)}))
    newest, incident = incident_pairs(held)
    return held, newest, incident


def pair_probability(arm, pair, stage):
    """Exact marginal pair mass on a physical stage, including both paths of the mixture."""
    held, _, incident = pair_context(stage)
    require(arm in ARMS and pair in held, "Unregistered pair or arm")
    if arm == "uniform" or not incident:
        return Fraction(1, len(held))
    return Fraction(1, 2 * len(held)) + (Fraction(1, 2 * len(incident)) if pair in incident else 0)


class NewestPairRandom(random.Random):
    """Change only choice(pool) on the native held pair pool."""

    def choice(self, held):
        _, incident = incident_pairs(held)
        if incident and self.random() < 0.5:
            return super().choice(incident)
        return super().choice(held)


@contextmanager
def newest_pair_generator(upper):
    # The registered native generator and its shadow ledger each own their RNG.
    # Rebind only their local constructor. The gate continues to use NumPy's RNG.
    registry = upper.registered
    loader, old_random = registry.old.load_growth, registry.random
    facade = SimpleNamespace(Random=NewestPairRandom)

    def patched_loader():
        physical_module = loader()
        require(physical_module.random is old_random, "The native proposal RNG changed")
        physical_module.random = facade
        return physical_module

    registry.old.load_growth = patched_loader
    registry.random = facade
    try:
        yield
    finally:
        registry.random = old_random
        registry.old.load_growth = loader


def stream(arm, base, seed, cap, observer, *, previous=None):
    """Run the native gate and checkpoint with the specified prospective pair law."""
    engine = registered()
    require(arm in ARMS and {v for law in base for v in law} == ORIGINAL, "A Q stream must start with all 27 originals")
    if arm == "uniform":
        return engine._stream(base, seed, cap, observer, previous=previous)
    with newest_pair_generator(engine.upper_engine()):
        result = engine._stream(base, seed, cap, observer, previous=previous)
    result["proposal_rng"] = "NewestPairRandom(upper_seed) over sorted held pairs"
    return result


def phase(name, donor, authority, observer, path, *, parent=None):
    """Stop synchronously at the declared decision or accepted-birth cap."""
    engine = registered()
    base = checked_donor(donor, authority)
    arm, seed = authority["arm"], authority["upper_seed"]
    require(base is not None and name in PARENTS and arm in ARMS and seed == authority["seeds"]["upper_seeds"][arm]
            and not path.exists(), "Unknown Q phase, spent layer, wrong arm/seed or existing tape")
    needed = PARENTS[name]
    donor_hash = engine.digest(donor)
    if needed is None:
        require(parent is None, "Initial Q upper growth has no parent tape")
        start = 0
    else:
        require(parent and parent["phase"] == needed and parent["stop"] == "observer"
                and parent["decision"]["phase"] == needed and parent["decision"]["birth"] == parent["terminal_birth"]
                and parent["authority"] == authority and parent["donor_sha256"] == donor_hash and parent["seed"] == seed,
                "A later Q phase requires this arm's exact preceding mark and checkpoint")
        checkpoint = parent["checkpoint"]
        require(engine.digest(checkpoint["rng_state"]) == checkpoint["rng_state_sha256"]
                and engine.digest(checkpoint["gate_bank"]) == checkpoint["gate_bank_sha256"],
                "The saved Q proposal or gate-bank cursor differs from its receipt")
        start = parent["terminal_birth"]
    cap = start + CAPS[name]
    tape = stream(arm, base, seed, cap, observer, previous=parent)
    require(tape["starting_accepted_position"] == start and start < tape["terminal_birth"] <= cap
            and (parent is None or tape["raw"][:len(parent["raw"])] == parent["raw"]),
            "The Q generator changed its earlier raw stream or accepted clock")
    tape.update(phase=name, phase_start_birth=start, arm=arm, authority=authority, donor_sha256=donor_hash,
                parent_sha256=None if parent is None else engine.digest(parent))
    engine.write_record(path, tape)
    return tape
