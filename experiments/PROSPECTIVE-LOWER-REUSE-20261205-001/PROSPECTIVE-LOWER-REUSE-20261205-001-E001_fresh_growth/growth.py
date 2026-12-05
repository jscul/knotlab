"""Registered lower-donor selection and stage-by-stage unsteered upper growth.

Use select_donor, enroll and continue_history through the experiment driver.
The only standalone command is an archived calibration. A synchronous observer
can halt at an accepted birth before the registered generator draws again.
"""

from collections import Counter
from functools import cache
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import NamedTemporaryFile
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
CONTRACT = HERE / "contract.json"
DECLARATION = ROOT / "research" / TICKET / "preregistration.md"
PAIR_GROW = ROOT / "research/PAIR-GROW-20261203-001"
ISO = PAIR_GROW / "out/iso_h2.json"
PREVIOUS_ID = "REPEAT-FREE-USE-20261204-001"
PREVIOUS_FAMILY = Path(PREVIOUS_ID) / f"{PREVIOUS_ID}-E001_independent_history"
PREVIOUS_GROWTH = ROOT / "experiments" / PREVIOUS_FAMILY / "growth"
PREVIOUS_DONOR = ROOT / "artifacts" / PREVIOUS_FAMILY / "growth/origin.json"
LEGACY_SEAL = "d638ecfaf119e9dbc84173e0681dc61e01ac4481"
B368 = "REUSE-LOWER-QUARTET-20261205-001"
B368_START = ROOT / "artifacts" / B368 / f"{B368}-E001_next_use/start.json.gz"
B368_SEAL = "a54ecc190db7e4d11c69a4ea1675b208819b76ff"
PILOT_ID = "FOUR-FROM-A-GROWN-LAYER-20261204-001"
PILOT_PATH = ROOT / "artifacts" / PILOT_ID / f"{PILOT_ID}-E001_independent_start/growth/selection.json"
PILOT_SHA = "fcefe92e597029de1f42e53bd889b72b1aeeb1e8b89f36cd59bde084cb1d35a9"
RAW_FIELDS = ("raw_draw", "accepted_position", "held_pair", "third", "knot", "verdict", "gate_reason")
DONOR_GROUPS = [[202612051370000 + 8 * i + j for j in range(8)] for i in range(8)]
UPPER_SEEDS = list(range(202612052370000, 202612052370008))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encode(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":")).encode("ascii")


def digest(value):
    return sha256(encode(value)).hexdigest()


def reference(path):
    return {"path": str(path.relative_to(ROOT)), "sha256": sha256(path.read_bytes()).hexdigest()}


def git_bytes(revision, path):
    require(re.fullmatch(r"[0-9a-f]{40}", revision or ""), "A full Git revision is required")
    return subprocess.check_output(["git", "show", f"{revision}:{path.relative_to(ROOT)}"], cwd=ROOT)


def check_seal(revision, paths):
    for path in paths:
        require(path.read_bytes() == git_bytes(revision, path), f"Changed sealed source {path.relative_to(ROOT)}")


def read(path):
    data = path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix == ".gz" else data)


def write_record(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.", delete=False) as output:
        temporary = Path(output.name)
        try:
            output.write(encode(value) + b"\n")
            output.flush()
            os.fsync(output.fileno())
            os.link(temporary, path)
        finally:
            temporary.unlink()


def load(name, path):
    spec = spec_from_file_location(name, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def with_archived_grow(loader):
    """Keep two unrelated historical modules named grow from sharing a cache entry."""
    existing = sys.modules.pop("grow", None)
    try:
        return loader()
    finally:
        sys.modules.pop("grow", None)
        if existing is not None:
            sys.modules["grow"] = existing


@cache
def donor_engine():
    path = PREVIOUS_GROWTH / "origin.py"
    check_seal(LEGACY_SEAL, (path,))
    engine = load("_prospective_lower_reference_donor", path)
    program = with_archived_grow(engine._program)
    require(Path(program.G.__file__).resolve() == ROOT / "research/CHECK-ABOVE-20261203-001/grow.py",
            "PAIR-GROW resolved an unrelated module named grow")
    check_seal(LEGACY_SEAL, tuple(ROOT / path for path in engine._sources()))
    require(engine.SETTINGS == ("2", "P6", "0", "pair", "s", "k0", "20"), "The registered donor law changed")
    return engine


@cache
def upper_engine():
    path = PREVIOUS_GROWTH / "history_growth.py"
    check_seal(LEGACY_SEAL, (path,))
    engine = with_archived_grow(lambda: load("_prospective_lower_reference_growth", path))
    check_seal(LEGACY_SEAL, tuple(ROOT / item["file"] for item in engine.kernels()))
    return engine


@cache
def archived_layers():
    """Read the fixed prior catalogue and the later independently grown donor."""
    check_seal(LEGACY_SEAL, (ISO, PREVIOUS_DONOR))
    catalogue = read(ISO)
    archives = {}
    rows = []
    for group in catalogue["classes"]:
        for label in group:
            filename, index = label.rsplit("#", 1)
            path = PAIR_GROW / filename
            if path not in archives:
                check_seal(LEGACY_SEAL, (path,))
                archives[path] = read(path)
            entry = archives[path]["rows"][int(index)]
            require(entry["thinned"]["strict"] and entry["thinned"]["gate"], "The catalogue includes an unqualified reference")
            rows.append((label, tuple(map(tuple, entry["thinned list"]))))
    require(len(rows) == catalogue["layers"] == 170 and len({label for label, _ in rows}) == len(rows),
            "The 170 frozen PAIR-GROW references differ")
    later = read(PREVIOUS_DONOR)
    require(later["passed"] and later["base_sha256"] == digest(later["base"]), "The previous independent donor changed")
    check_seal(B368_SEAL, (B368_START,))
    require(read(B368_START)["base"] == later["base"], "The registered B368 source names a different earlier donor")
    rows.append((str(PREVIOUS_DONOR.relative_to(ROOT)), tuple(map(tuple, later["base"]))))
    seeds = {int(archive["argv"][-1]) for archive in archives.values()} | set(later["seed_order"])
    return tuple(rows), tuple(reference(p) for p in (ISO, *archives, PREVIOUS_DONOR, B368_START)), seeds


def degrees(knots):
    return tuple(sorted(Counter(v for knot in knots for v in knot).values()))


def comparison_graph(source, knots):
    graph = source._incidence(knots)
    for v in graph:
        graph.nodes[v]["distinction"] = v < source.WIDTH
    return graph


def match_graphs(source, a, b):
    def same_role(x, y):
        return x["distinction"] == y["distinction"]

    matcher = source.nx.algorithms.isomorphism.GraphMatcher(a, b, node_match=same_role)
    return sorted(matcher.mapping.items()) if matcher.is_isomorphic() else None


def compare_archive(knots):
    source = donor_engine()
    rows, _, _ = archived_layers()
    graph = comparison_graph(source, knots)
    degree_sequence = degrees(knots)
    contenders = []
    for label, old in rows:
        if len(old) != len(knots) or degrees(old) != degree_sequence:
            continue
        mapping = match_graphs(source, graph, comparison_graph(source, old))
        contenders.append({"label": label, "isomorphic": mapping is not None, "mapping": mapping})
    return {"archived_rosters": len(rows), "ruled_out_by_size_or_degree": len(rows) - len(contenders),
            "incidence_checks": contenders, "inequivalent": not any(row["isomorphic"] for row in contenders)}


def repeated_donor_equivalences(donors):
    """Measure recurrence only after selection, with no effect on any group."""
    source = donor_engine()
    selected = [(item["group"], tuple(map(tuple, item["base"]))) for item in donors if item["outcome"] == "selected"]
    result = []
    for (i, left), (j, right) in combinations(sorted(selected), 2):
        same_degrees = len(left) == len(right) and degrees(left) == degrees(right)
        mapping = (match_graphs(source, comparison_graph(source, left), comparison_graph(source, right))
                   if same_degrees else None)
        result.append({"groups": [i, j], "ordered_equal": left == right, "same_named_laws": set(left) == set(right),
                       "isomorphic": mapping is not None, "mapping": mapping})
    return result


def authorize(design, code, group):
    """Check the sealed design and executable before opening a new seed."""
    require(design != code, "Use the separate design and implementation seals")
    check_seal(design, (CONTRACT, DECLARATION))
    check_seal(code, (CONTRACT, DECLARATION, Path(__file__).resolve()))
    plan = read(CONTRACT)
    require(plan["status"] == "Frozen", "The prospective growth contract is not frozen")
    settings = plan["growth"]
    require(settings["donor_seed_groups"] == DONOR_GROUPS and settings["upper_seeds"] == UPPER_SEEDS
            and settings["enrollment_cap"] == 64 and settings["use_cap"] == 96,
            "The sealed group seeds or phase caps differ from the registered schedule")
    _, _, archived_seeds = archived_layers()
    all_seeds = [seed for row in DONOR_GROUPS for seed in row] + UPPER_SEEDS
    require(type(group) is int and 0 <= group < len(DONOR_GROUPS) and len(set(all_seeds)) == len(all_seeds)
            and not set(all_seeds) & archived_seeds, "The requested group or disjoint seed schedule is invalid")
    chosen = {"donor_seeds": settings["donor_seed_groups"][group], "upper_seed": settings["upper_seeds"][group],
              "enrollment_cap": settings["enrollment_cap"], "use_cap": settings["use_cap"]}
    return {"design": design, "code": code, "contract": reference(CONTRACT), "declaration": reference(DECLARATION),
            "group": group, "growth": chosen, "historical_sources": LEGACY_SEAL}


def select_donor(*, group, design, code, path):
    authority = authorize(design, code, group)
    require(not path.exists(), "The donor record already exists")
    source = donor_engine()
    _, archives, _ = archived_layers()
    attempts = []
    selected = None
    for index, seed in enumerate(authority["growth"]["donor_seeds"]):
        attempt = source._attempt(seed)
        attempt["index"] = index
        attempts.append(attempt)
        if not attempt["qualified"]:
            continue
        candidate = tuple(map(tuple, attempt["record"]["thinned list"]))
        comparison = compare_archive(candidate)
        attempt["full_archive_comparison"] = comparison
        if comparison["inequivalent"]:
            selected = candidate
            break
        attempt.update(qualified=False, reason="archived_isomorph")
    donor = {"authority": authority, "group": group, "settings": source.SETTINGS, "engine_sha256": source._sources(),
             "engine": reference(PREVIOUS_GROWTH / "origin.py"), "reference_archives": archives,
             "attempts": attempts, "seed_count": len(attempts), "outcome": "selected" if selected else "exhausted",
             "seed": attempts[-1]["record"]["seed"] if selected else None, "base": selected,
             "base_sha256": digest(selected) if selected else None}
    write_record(path, donor)
    return donor


def sealed_donor(path, revision, authority):
    check_seal(revision, (path,))
    donor = read(path)
    require(donor["authority"] == authority and donor["group"] == authority["group"] and donor["outcome"] == "selected",
            "The donor was exhausted or selected under a different frozen design")
    seeds = [row["record"]["seed"] for row in donor["attempts"]]
    ordered = authority["growth"]["donor_seeds"]
    require(0 < len(seeds) == donor["seed_count"] <= len(ordered) and seeds == ordered[:len(seeds)]
            and all(not row["qualified"] for row in donor["attempts"][:-1]), "The donor skipped a registered attempt")
    last = donor["attempts"][-1]
    base = tuple(map(tuple, donor["base"]))
    require(last["qualified"] and last["full_archive_comparison"]["inequivalent"]
            and last["record"]["thinned list"] == donor["base"] and digest(base) == donor["base_sha256"],
            "The selected base is not the first verified eligible donor")
    return base


def trace_fields(row):
    return dict(zip(RAW_FIELDS, row, strict=True))


def _stream(base, seed, absolute_cap, observer, *, previous=None):
    """Run or restore the identical registered stream through an absolute cap.

    Use the same callback protocol as the archived upper generator. `offer`
    records the true drawn pair before the observer reads the accepted stage.
    A nonempty decision mapping halts the generator synchronously. A false
    result advances it. Persisting reader state belongs to the caller.
    """
    engine = upper_engine()
    prefix = ()
    raw = []
    refusals = []
    earlier_events = []
    if previous is not None:
        prefix = tuple(map(tuple, previous["births"]))
        raw = previous["raw"]
        refusals = previous["refusals"]
        earlier_events = previous["accepted_events"]
        require(previous["seed"] == seed and previous["stage_sha256"] == digest(base + prefix)
                and previous["raw_sha256"] == digest(raw) and len(prefix) == previous["terminal_birth"] == len(earlier_events)
                and previous["checkpoint"]["at_birth"] == len(prefix) and previous["checkpoint"]["at_raw_draw"] == len(raw),
                "A checkpoint belongs to a different seed, parent or accepted clock")
    require(0 <= len(prefix) < absolute_cap <= engine.CAP, "A stream needs a bounded, nonempty extension")
    started = perf_counter()
    called = []

    def on_birth(birth, knot, stage, *, offer):
        require(birth == len(prefix) + len(called) + 1 and stage[-1] == knot and offer["birth"] == birth,
                "The observer was handed a different birth clock")
        payer = offer["held_pair"]
        sources = [i for i, law in enumerate(stage[:-1]) if all(v in law for v in payer)]
        require(sources and tuple(sorted((*payer, offer["third"]))) == knot,
                "The recorded paying pair is unsupported on its own preceding stage")
        event = {**offer, "payer_roster_indices": sources, "stage_sha256": digest(stage)}
        called.append(event)
        return observer(birth, knot, stage, offer=event)

    births, proposals, new_refusals, decision = engine.walk(base, seed, absolute_cap, prefix, raw, on_birth)
    stop = len(births)
    require(proposals[:len(raw)] == raw and proposals[-1][5] == "accepted" and proposals[-1][1] == stop
            and len(called) == stop - len(prefix) and (decision is not None or stop == absolute_cap),
            "The accepted ledger did not close at the observer decision or cap")
    generation = perf_counter() - started
    checkpoint = engine.checkpoint_state(base, seed, births, proposals, refusals + new_refusals)
    setup = engine.prior.previous.lawful(base, births)
    exact = engine.prior.stream_refusals.verify_words(base + prefix, proposals[len(raw):], new_refusals)
    new_accepted = [trace_fields(row) for row in proposals[len(raw):] if row[5] == "accepted"]
    require(all(row["raw_draw"] == event["raw_draw"] and row["held_pair"] == event["held_pair"]
                for row, event in zip(new_accepted, called, strict=True)), "An archived draw and live payer differ")
    return {"seed": seed, "births": births, "starting_accepted_position": len(prefix), "terminal_birth": stop,
            "whole_source_stage": digest(base), "stage_sha256": digest(base + births), "raw_columns": RAW_FIELDS,
            "raw": proposals, "raw_sha256": digest(proposals), "counts": engine.registered.counts(proposals),
            "refusals": refusals + new_refusals, "accepted_events": earlier_events + called, "new_accepted_events": called,
            "checkpoint": checkpoint,
            "exact_new_refusals": exact, "accepted_gate_checks": setup, "growth_sources": engine.kernels(),
            "proposal_rng": "random.Random(upper_seed)", "gate_bank_seed": 8431, "initial_gate_witness_seed": 87,
            "requested_absolute_cap": absolute_cap, "stop": "observer" if decision is not None else "cap",
            "decision": decision, "timings": {"generation_s": generation, "validation_s": perf_counter() - started - generation}}


def enroll(*, group, design, code, donor_path, donor_seal, path, observer, cap=None, previous=None):
    authority = authorize(design, code, group)
    require(not path.exists(), "The enrollment segment already exists")
    base = sealed_donor(donor_path, donor_seal, authority)
    settings = authority["growth"]
    limit = settings["enrollment_cap"] if cap is None else cap
    require(type(limit) is int and 0 < limit <= settings["enrollment_cap"], "Enrollment exceeds its registered cap")
    if previous is not None:
        require(previous["phase"] == "enrollment" and previous["decision"] is None
                and previous["authority"] == authority and previous["donor"] == reference(donor_path),
                "Enrollment cannot advance a sealed decision or a different donor")
    evidence = _stream(base, settings["upper_seed"], limit, observer, previous=previous)
    evidence.update(phase="enrollment", authority=authority, donor=reference(donor_path), donor_seal=donor_seal)
    write_record(path, evidence)
    return evidence


def continue_history(*, group, design, code, donor_path, donor_seal, enrollment_path, control_path, enrollment_release,
                     path, observer, cap=None, previous=None):
    authority = authorize(design, code, group)
    require(not path.exists(), "The continuation segment already exists")
    base = sealed_donor(donor_path, donor_seal, authority)
    check_seal(enrollment_release, (enrollment_path, control_path))
    enrolled = read(enrollment_path)
    plan = read(control_path)
    require(enrolled["phase"] == "enrollment" and enrolled["decision"] and enrolled["authority"] == authority
            and enrolled["donor"] == reference(donor_path) and enrolled["donor_seal"] == donor_seal
            and plan["enrollment"] == reference(enrollment_path) and plan["stage_sha256"] == enrolled["stage_sha256"],
            "Continuation requires a sealed enrollment decision and its matched control plan")
    settings = authority["growth"]
    registered_end = enrolled["terminal_birth"] + settings["use_cap"]
    limit = registered_end if cap is None else cap
    require(type(limit) is int and enrolled["terminal_birth"] < limit <= registered_end,
            "Continuation exceeds its registered cap")
    if previous is not None:
        require(previous["phase"] == "continuation" and previous["decision"] is None
                and previous["authority"] == authority and previous["enrollment_release"] == enrollment_release
                and previous["raw"][:len(enrolled["raw"])] == enrolled["raw"],
                "Continuation cannot resume a different enrollment or a terminal result")
    evidence = _stream(base, settings["upper_seed"], limit, observer, previous=previous or enrolled)
    evidence.update(phase="continuation", authority=authority, donor=reference(donor_path), donor_seal=donor_seal,
                    enrollment=reference(enrollment_path), control=reference(control_path), enrollment_release=enrollment_release)
    write_record(path, evidence)
    return evidence


def pilot():
    """Exercise the real donor and growth operations on immutable old seeds."""
    source = donor_engine()
    start = perf_counter()
    prior = source._attempt(1)
    archived, ref = source._archive(1, 0)
    ordered = prior["record"]
    require(all(encode(value) == encode(archived[key]) for key, value in ordered.items() if key != "seed"),
            "The old donor procedure no longer reproduces its full output and thinning order")
    comparison = compare_archive(tuple(map(tuple, ordered["thinned list"])))
    require(not comparison["inequivalent"], "The prior comparison no longer recognizes its own known donor")
    lower_time = perf_counter() - start
    require(reference(PILOT_PATH)["sha256"] == PILOT_SHA, "The archived upper calibration changed")
    fixture = read(PILOT_PATH)
    base, expected = (tuple(map(tuple, fixture[key])) for key in ("base", "births"))
    seed = fixture["seed"]
    chunks = []
    stopped = _stream(base, seed, 150, lambda birth, *_args, **_keys: {"stop_at": birth} if birth == 25 else False)
    require(stopped["terminal_birth"] == 25 and stopped["decision"] == {"stop_at": 25}
            and stopped["births"] == expected[:25] and stopped["raw"][-1][1] == 25,
            "The live callback does not stop exactly at enrollment")
    previous = stopped
    for cap in (64, 160, 300):
        current = _stream(base, seed, cap, lambda *_args, **_keys: False, previous=json.loads(encode(previous)))
        require(current["births"] == expected[:cap] and current["terminal_birth"] == cap, "An archived replay differs")
        chunks.append({"end": cap, "start": current["starting_accepted_position"], "raw_draws": len(current["raw"]),
                       "validated_new_refusals": current["exact_new_refusals"], **current["timings"]})
        previous = current
    uninterrupted = _stream(base, seed, 300, lambda *_args, **_keys: False)
    require(all(uninterrupted[k] == previous[k] for k in ("raw", "refusals", "accepted_events", "checkpoint")),
            "The three resumed segments do not match the uninterrupted proposal and gate clocks")
    return {"archived_donor": ref, "archived_donor_retained": len(ordered["thinned list"]), "lower_wall_s": lower_time,
            "donor_archive_compared": comparison["archived_rosters"], "known_isomorph_recognized": True,
            "archived_upper": reference(PILOT_PATH), "uninterrupted_raw_and_rng_replay_equal": True,
            "observer_stop": {"birth": stopped["terminal_birth"], "raw_draws": len(stopped["raw"]), **stopped["timings"]},
            "checkpoints": chunks}


if __name__ == "__main__":
    if sys.argv[1:] != ["pilot"]:
        raise SystemExit("Use growth.py pilot for archived calibration. Use the sealed experiment driver for growth.")
    print(json.dumps(pilot(), indent=2))
