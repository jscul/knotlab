"""Replay the independent per-branch physical clocks from the sealed parent."""

from hashlib import sha256
import gzip
import json
from subprocess import run

from further_reading import (AGE, ANCESTOR, ANCESTOR_DONORS, ANCESTOR_PATH, HERE, ROOT, digest,
                             known_parent, read_at, replay, require)
from relations370 import git_bytes


SCOPE = "REQUEST-AND-FURTHER-USE-20261205-001"
FAMILY = f"{SCOPE}/{SCOPE}-E001_two_tests"
ARTIFACT = f"artifacts/{FAMILY}"
CONTRACT = f"experiments/{FAMILY}/contract.json"
GROUPS = tuple(range(8))


def seed_for(group):
    require(type(group) is int and group in GROUPS, "The independent suffix seed lies outside the registered groups")
    return 202612052376000 + group


def chain(*revision):
    for a, b in zip(revision, revision[1:]):
        run(["git", "merge-base", "--is-ancestor", a, b], cwd=ROOT, check=True)


def check_contract(freeze):
    frozen = read_at(freeze, CONTRACT)
    prereg = frozen["preregistration"]
    for loc, expected in frozen["input_sha256"].items():
        revision = freeze if loc == prereg else frozen["input_revision"]
        require(sha256(git_bytes(revision, loc)).hexdigest() == expected, f"The input {loc} changes before independent replay")
    return frozen


def origin_reference(parent):
    donor, hist = f"{ANCESTOR_PATH}/donors/group-1.json", f"{ANCESTOR_PATH}/later/group-1.json"
    def reference(rel, revision):
        return {"path": rel, "revision": revision, "sha256": sha256(git_bytes(revision, rel)).hexdigest()}
    return {"donor": reference(donor, ANCESTOR_DONORS), "history": reference(hist, ANCESTOR),
            "birth": AGE, "stage_sha256": parent["full_stage_sha256"]}


def compare_suffix_ledger(group, body, parent=None):
    """Independently reconstruct proposals, refusals and actual physical payers."""
    parent = known_parent() if parent is None else parent
    formed = parent["base"] + parent["prefix"]
    suffix = tuple(map(tuple, body["births"]))
    seed = seed_for(group)
    require(parent["original_physical_seed"] != seed and body["group"] == group and body["seed"] == seed,
            "This suffix reuses another group's seed or the historical stream rather than the frozen stage")
    require(body["origin"] == origin_reference(parent) and body["whole_source_stage"] == digest(formed) == parent["full_stage_sha256"],
            "The suffix operates on an imported comparator or a different actual parent")
    trace = replay(formed, suffix, body["raw"], body["refusals"], seed, 0.9)
    checkpoint = body["checkpoint"]
    n = len(suffix)
    require(body["starting_accepted_position"] == 0 and n == body["terminal_local_birth"] == body["terminal_birth"]
            and body["terminal_absolute_birth"] == AGE + n and body["birth_offset"] == AGE
            and body["requested_local_cap"] == 96 and body["requested_absolute_cap"] == AGE + 96
            and body["raw_sha256"] == digest(body["raw"]) and body["stage_sha256"] == digest(formed + suffix) == trace["terminal_roster_sha256"]
            and checkpoint["at_birth"] == n and checkpoint["at_raw_draw"] == len(body["raw"])
            and checkpoint["rng_state_sha256"] == digest(checkpoint["rng_state"]) == trace["rng_state_sha256"]
            and checkpoint["gate_bank_sha256"] == digest(checkpoint["gate_bank"]), "The actual draw sequence or local/absolute bound changes")
    drawn = []
    accepted_raw = [x for x in body["raw"] if x[5] == "accepted"]
    require(body["new_accepted_events"] == body["accepted_events"] and len(accepted_raw) == n, "The new suffix imports already accepted historical events")
    for i, (event, r, law) in enumerate(zip(body["accepted_events"], accepted_raw, suffix, strict=True), 1):
        pair = tuple(event["held_pair"])
        previous = formed + suffix[:i - 1]
        pay = [i for i, old in enumerate(previous) if set(pair) < set(old)]
        require(pay and event["payer_roster_indices"] == pay and event["raw_draw"] == r[0] and event["third"] == r[3]
                and list(pair) == r[2] and event["birth"] == event["local_birth"] == i and event["absolute_birth"] == AGE + i
                and event["verdict"] == "accepted" and tuple(event["knot"]) == law and event["gate_reason"] == r[6]
                and event["stage_sha256"] == digest(previous + (law,)), "The accepted ledger uses a different suffix age, whole roster or actual payer")
        drawn.append(pair)
    trace["payer_and_absolute_clock_checks"] = len(drawn)
    return parent, suffix, tuple(drawn), trace


def save(name, report, *, compressed=False):
    raw = (json.dumps(report, indent=None if compressed else 2) + "\n").encode()
    if compressed:
        raw = gzip.compress(raw, compresslevel=9, mtime=0)
    (HERE / name).write_bytes(raw)
    return {"file": name, "sha256": sha256(raw).hexdigest()}
