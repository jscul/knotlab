"""Use the fixed physical birth-99 roster as a fresh proposal origin."""

from copy import deepcopy
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
DIRECT = "DIRECT-DEEP-REUSE-20261205-001"
DIRECT_FAMILY = Path(DIRECT) / f"{DIRECT}-E001_direct"
DIRECT_CODE = Path("experiments") / DIRECT_FAMILY / "growth.py"
DIRECT_CODE_SEAL = "3326d9ce261d3d8dd80feb9f83a74b0788b94cd3"
DONOR_SEAL = "e7901c38b6db53d7c8e4b4181c33341c5aa3dd1b"
HISTORY_SEAL = "fc18fbfec51c7dc89f395eb28b792bc6d3f6120f"
OTHER = "PAIRED-SOURCE-GROWTH-20261205-001"
OTHER_DONOR = Path("artifacts") / OTHER / f"{OTHER}-E001_free/donors/group-1.json"
OTHER_DONOR_SEAL = "89ea3155a063b30952846670e4765a7aa3dd2ad2"
PRIOR = "REQUEST-AND-FURTHER-USE-20261205-001"
PREFIX_CODE = Path("experiments") / PRIOR / f"{PRIOR}-E001_two_tests/branches.py"
PREFIX_CODE_SEAL = "26ae6d9941b86ff7fbf46e8e8e016c25e1862bd6"
SOURCE_GROUP = 6
BIRTH_OFFSET = 99
CAP = 96
GROUPS = tuple(range(8))
SEED_START = 202612052379000
RECORD = ROOT / "research" / TICKET


def _git(path, revision):
    return subprocess.check_output(["git", "show", f"{revision}:{path.as_posix()}"], cwd=ROOT)


@cache
def _load(relative, seal):
    path = ROOT / relative
    if path.read_bytes() != _git(relative, seal):
        raise ValueError(f"The inherited module {relative} differs from its seal")
    spec = spec_from_file_location(f"_free_two_generation_{path.stem}", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def registered():
    return _load(DIRECT_CODE, DIRECT_CODE_SEAL).registered()


def _reference(path, revision, data):
    return {"path": path.as_posix(), "revision": revision, "sha256": sha256(data).hexdigest()}


def _absolute(event, birth, offset):
    return {**event, "birth": offset + birth, "absolute_birth": offset + birth,
            "local_birth": birth, "birth_offset": offset}


def _archive(group, birth):
    direct = _load(DIRECT_CODE, DIRECT_CODE_SEAL)
    scan = _load(PREFIX_CODE, PREFIX_CODE_SEAL)._array_prefix
    engine = direct.registered()
    engine.require(type(birth) is int and birth > 0, "Expected a positive archival birth")
    authority = direct.schedule(group)
    seed = authority["growth"]["upper_seed"]
    folder = Path("artifacts") / DIRECT_FAMILY
    donor_path, history_path = [folder / phase / f"group-{group}.json" for phase in ("donors", "later")]
    donor_blob, history_blob = _git(donor_path, DONOR_SEAL), _git(history_path, HISTORY_SEAL)
    donor_record = json.loads(donor_blob)
    donor = direct.checked_base(group, donor_record)
    other_blob = _git(OTHER_DONOR, OTHER_DONOR_SEAL)
    other_record = json.loads(other_blob)
    other_donor = tuple(map(tuple, other_record["base"]))
    engine.require(engine.digest(other_donor) == other_record["base_sha256"]
                   and direct.isomorphism(donor, other_donor) is None, "This origin reuses the lower layer from birth 71")

    text = history_blob.decode("ascii")
    engine.require(text.startswith(f'{{"seed":{seed},'), "The archived trajectory uses another group's seed")
    births = tuple(map(tuple, scan(text, "births", birth)))
    accepted = scan(text, "accepted_events", birth)
    raw = list(scan(text, "raw", accepted[-1]["raw_draw"]))
    reject_count = sum(row[5] == "rejected" for row in raw)
    refusals = list(scan(text, "refusals", reject_count)) if reject_count else []
    accepted_raw = (row for row in raw if row[5] == "accepted")

    stage = donor
    for i, (law, event, row) in enumerate(zip(births, accepted, accepted_raw, strict=True), 1):
        pair = event["held_pair"]
        payers = [k for k, older in enumerate(stage) if set(pair) < set(older)]
        draw = event["raw_draw"]
        width = max(map(max, stage)) + 1
        engine.require(law not in stage and law[-1] <= width and payers and payers == event["payer_roster_indices"]
                       and tuple(sorted((*pair, event["third"]))) == law == tuple(event["knot"])
                       and event["birth"] == i and event["verdict"] == "accepted"
                       and row == raw[draw - 1] == [draw, i, pair, event["third"], list(law), "accepted", event["gate_reason"]],
                       f"An archived accepted knot or drawn payer differs at birth {i}")
        stage += (law,)
        engine.require(event["stage_sha256"] == engine.digest(stage), f"The archived whole stage differs at birth {i}")
    events = tuple(_absolute(event, i, 0) for i, event in enumerate(accepted, 1))
    reference = {
        "group": group, "birth": birth, "seed": seed,
        "donor": _reference(donor_path, DONOR_SEAL, donor_blob),
        "donor_seed": donor_record["seed"], "donor_laws": len(donor), "donor_sha256": engine.digest(donor),
        "birth_71_donor": _reference(OTHER_DONOR, OTHER_DONOR_SEAL, other_blob),
        "birth_71_donor_laws": len(other_donor), "birth_71_donor_sha256": engine.digest(other_donor),
        "donor_isomorphism": False,
        "history": _reference(history_path, HISTORY_SEAL, history_blob),
        "raw_offer_prefix": len(raw), "raw_prefix_sha256": engine.digest(raw),
        "events_sha256": engine.digest(events), "stage_sha256": engine.digest(stage),
    }
    source = {"donor": donor, "births": births, "events": events, "stage": stage,
              "birth_offset": 0, "terminal_birth": birth, "reference": reference}
    return source, donor_record, list(accepted), raw, refusals


def origin(group=SOURCE_GROUP, birth=BIRTH_OFFSET):
    """Return the independently grown donor and only the nominated accepted prefix."""
    return _archive(group, birth)[0]


def _generate(stage, seed, cap, offset, observer, previous=None):
    engine = registered()
    events = []

    def observe(local, knot, full_stage, *, offer):
        event = _absolute(offer, local, offset)
        events.append(event)
        return observer(event["birth"], knot, full_stage, offer=deepcopy(event))

    result = engine._stream(stage, seed, cap, observe, previous=previous)
    end = result["terminal_birth"]
    before = previous["accepted_events"] if previous is not None else []
    result.update(accepted_events=list(before) + events, new_accepted_events=events, birth_offset=offset,
                  terminal_local_birth=end, terminal_absolute_birth=offset + end,
                  requested_local_cap=cap, requested_absolute_cap=offset + cap)
    return result


def run(index, observer, output, *, design, code, source=None, previous=None):
    """Use one sealed seed and write its immutable raw and accepted ledgers.

    The observer receives ``(absolute_birth, knot, full_stage, offer=event)``.
    Raw tape and checkpoint retain the seed-local clock. ``previous`` may be
    an earlier physical ledger, already ruled out by the independent checker.
    Restore the observer's own state from its accepted events before resuming.
    """
    engine = registered()
    engine.require(type(index) is int and index in GROUPS, "Expected a group from zero through seven")
    output = Path(output)
    engine.require(not output.exists() and design != code, "Use separate seals and a fresh physical ledger path")
    contract, registration = HERE / "contract.json", RECORD / "preregistration.md"
    engine.check_seal(design, (contract, registration))
    engine.check_seal(code, (contract, registration, Path(__file__).resolve()))
    engine.require(engine.read(contract)["status"] == "Frozen", "The free continuations require the frozen contract")
    subprocess.run(["git", "merge-base", "--is-ancestor", design, code], cwd=ROOT, check=True)
    enrolled = origin()
    if source is not None:
        engine.require(engine.encode(enrolled) == engine.encode(source), "The supplied origin differs from the registered source")

    ref = enrolled["reference"]
    seed, offset = SEED_START + index, ref["birth"]
    authority = {"design": design, "code": code, "group": index, "seed": seed,
                 "old_name_third_probability": 0.9, "cap": CAP}
    if previous is not None:
        if isinstance(previous, (str, Path)):
            previous = engine.read(Path(previous))
        engine.require(previous["authority"] == authority and previous["origin"] == ref
                       and previous["stop"] == "observer" and previous["decision"]
                       and previous["birth_offset"] == offset and previous["requested_local_cap"] == CAP,
                       "The checkpoint must be a stopped segment of the same enrolled origin and registered seed")
    result = _generate(enrolled["stage"], seed, CAP, offset, observer, previous=previous)
    result.update(group=index, origin=ref, authority=authority)
    engine.write_record(output, result)
    return result


def audit_parent(group=SOURCE_GROUP, birth=BIRTH_OFFSET):
    """Replay only the old seed's fixed prefix and its exact accepted gates."""
    engine = registered()
    source, donor, events, raw, refusals = _archive(group, birth)
    rejected_draws = {row[0] for row in raw if row[5] == "rejected"}
    engine.require(rejected_draws == {row["raw_draw"] for row in refusals}, "Refusals go outside the source prefix")
    regenerated = engine.donor_engine()._attempt(donor["seed"])
    engine.require(engine.encode(regenerated["record"]) == engine.encode(donor["attempts"][-1]["record"]),
                   "The selected donor does not reproduce from its original independent lower seed")
    result = engine._stream(source["donor"], source["reference"]["seed"], birth, lambda *_, **__: None)
    engine.require(engine.encode(result["births"]) == engine.encode(source["births"])
                   and result["raw"] == raw and result["refusals"] == refusals and result["accepted_events"] == events
                   and result["stage_sha256"] == source["reference"]["stage_sha256"]
                   and result["accepted_gate_checks"]["individual_prefixes"]["prefixes_certified"] == birth,
                   "The old donor, raw offers, full stages or actual payers failed exact replay")
    return {"source": source["reference"], "last_offer": source["events"][-1], "names": 1 + max(map(max, source["stage"])),
            "donor_regenerated": True, "counts": result["counts"], "accepted_gate_checks": result["accepted_gate_checks"],
            "exact_refusal_checks": result["exact_new_refusals"], "rng_state_sha256": result["checkpoint"]["rng_state_sha256"],
            "growth_sources": result["growth_sources"]}


if __name__ == "__main__":
    import sys

    if sys.argv[1:] != ["audit-parent"]:
        raise SystemExit("Use branches.py audit-parent to replay only the sealed historical prefix.")
    result = audit_parent()
    engine = registered()
    path = RECORD / "physical/parent.json"
    if path.exists():
        engine.require(engine.read(path) == json.loads(engine.encode(result)), "The historical physical receipt differs")
    else:
        engine.write_record(path, result)
    print(json.dumps({key: result[key] for key in ("source", "last_offer", "counts")}, indent=2))
