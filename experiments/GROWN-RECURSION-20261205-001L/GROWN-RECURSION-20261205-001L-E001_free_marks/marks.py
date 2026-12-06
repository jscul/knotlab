"""Rebuild exactly the two sealed prospective J marks from pre-use files."""

from copy import deepcopy
from functools import cache
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from subprocess import check_output
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
J = "GROWN-RECURSION-20261205-001J"
J_CODE = "75ad2235357e8b9abe8fe18001ce6758b01d8e4f"
J_DONORS = "da460c2d9ee8286ef9a3f38826939674cb9eb4f8"
J_HISTORY = "a60f12fef512fb645a2182d53ef657e3d030c4ff"
J_FAMILY = Path(J) / f"{J}-E001_unselected"
J_ARTIFACT = Path("artifacts") / J_FAMILY
GROUPS = (4, 5)
AGES = {4: 68, 5: 49}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def file_record(seal, path):
    raw = check_output(["git", "show", f"{seal}:{path.as_posix()}"], cwd=ROOT)
    return raw, {"seal": seal, "path": path.as_posix(), "sha256": sha256(raw).hexdigest()}


def sealed_json(seal, path):
    raw, ref = file_record(seal, path)
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw), ref


for filename in ("physical.py", "job.py", "source.py", "receiving.py"):
    relative = Path("experiments") / J_FAMILY / filename
    require((ROOT / relative).read_bytes() == file_record(J_CODE, relative)[0], f"J code differs from its freeze: {filename}")
sys.path.insert(0, str(ROOT / "experiments" / J_FAMILY))
import job as j_job
import physical as j_physical
import receiving as j_receiving
import source as j_source


def digest(value):
    return j_physical.registered().digest(value)


def laws(rows):
    return tuple(map(tuple, rows))


def normalized(value):
    return json.loads(json.dumps(value))


def ordered_real_positions(layout, origin, role):
    """Identify retained real events in their actual ordered paid presentation."""
    physical = origin["stage"]
    arm = j_receiving.engine.Arm(role, layout["roster"], layout["shifts"], layout["private_bits"])
    private = {a for a, _, _ in arm.private_bits}
    retained = tuple(i for i in range(len(physical)) if i not in origin["cuts"][role])
    real = [(i, law) for i, law in enumerate(arm.stage) if private.isdisjoint(law)]
    paid_positions = {law: idx for idx, law in real}
    expected = {i: arm.names(physical[i]) for i in retained}
    require(len(real) == len(paid_positions) == len(expected) and set(paid_positions) == set(expected.values()),
            "A selected source comparison changes its retained real laws")
    positions = {real_idx: paid_positions[mapped] for real_idx, mapped in expected.items()}
    ordered_upper = [positions[i] for i in retained if i >= len(origin["base"])]
    # Earlier J controls can put back a lower law at their fixed M.
    require(ordered_upper == sorted(ordered_upper), "A selected source comparison reorders actual upper writes")
    return arm, positions


def strict_through_mark(origin):
    """Check exact drawn pairs in the same selected paid histories without changing selection."""
    results = {}
    base_count = len(origin["base"])
    for role, layout in origin["paid"].items():
        arm, positions = ordered_real_positions(layout, origin, role)
        failures, count = [], 0
        for real_index, event in enumerate(origin["events"], base_count):
            if real_index not in positions:
                continue
            paid_idx = positions[real_index]
            payer = tuple(event["held_pair"])
            mapped = arm.names(payer)
            history = arm.stage[:paid_idx]
            physical_law = tuple(event["knot"])
            aliases = [(a, b) for a, b in combinations(physical_law, 2)
                       if any(set(arm.names((a, b))) < set(law) for law in history)]
            count += 1
            if payer not in aliases:
                failures.append({"birth": event["birth"], "knot": physical_law, "actual_payer": payer,
                                 "mapped_actual_payer": mapped, "held_aliases": aliases,
                                 "paid_prefix_sha256": digest(history)})
        results[role] = {"retained_actual_writes": count, "all_exact": not failures,
                         "first_missing_actual_payer": failures[0] if failures else None,
                         "all_missing_actual_payers": failures}
    return {"all_exact": all(r["all_exact"] for r in results.values()), "selected_roles": results}


@cache
def archived(group):
    """Read no later-use artifact, even to choose or authenticate the source."""
    require(type(group) is int and group in GROUPS, "Only the two actual J receiving marks are enrolled")
    started = perf_counter()
    prefix = J_ARTIFACT / "streams" / f"group-{group}"
    donor, donor_ref = sealed_json(J_DONORS, J_ARTIFACT / "donors" / f"group-{group}.json")
    m, m_ref = sealed_json(J_HISTORY, prefix / "M.json")
    r, r_ref = sealed_json(J_HISTORY, prefix / "R.json")
    saved, source_ref = sealed_json(J_HISTORY, prefix / "receiving-source.json.gz")
    base = j_physical.checked_donor(donor, donor["authority"])
    require(base is not None and m["phase"] == "M" and r["phase"] == "R" and m["authority"] == r["authority"] == donor["authority"]
            and r["donor_sha256"] == m["donor_sha256"] == digest(donor) and r["parent_sha256"] == digest(m)
            and r["stop"] == m["stop"] == "observer" and r["terminal_birth"] == AGES[group] == r["decision"]["birth"]
            and r["raw"][:len(m["raw"])] == m["raw"] and r["accepted_events"][:len(m["accepted_events"])] == m["accepted_events"]
            and r["raw_sha256"] == digest(r["raw"]), "The two phase seals do not establish the same physical source")
    chronology = j_source.Source(base, historical_actual_only=True)
    stage = base
    accepted = [row for row in r["raw"] if row[5] == "accepted"]
    require(len(accepted) == len(r["births"]) == len(r["accepted_events"]) == AGES[group],
            "An actual source event is missing from the physical ledger")
    for age, (law, event, raw) in enumerate(zip(laws(r["births"]), r["accepted_events"], accepted, strict=True), 1):
        require(age == event["birth"] and raw == [event["raw_draw"], age, event["held_pair"], event["third"],
                                                 event["knot"], "accepted", event["gate_reason"]],
                "An accepted source birth does not match its raw offer")
        stage += (law,)
        marker = chronology.observe(age, law, stage, offer=event)
        expected = m["decision"] if age == m["terminal_birth"] else r["decision"] if age == AGES[group] else None
        require(normalized(marker) == expected, "The selected marked source is not the first from its accepted prefix")
    origin = chronology.origin()
    require(normalized(origin) == saved and stage == origin["stage"] and digest(stage) == r["stage_sha256"],
            "Reconstructed real and private comparison histories differ from the sealed mark")
    strict = strict_through_mark(origin)
    old = chronology.receipts()
    actual_alternates = old["ancestral"]["ancestral_chronology"]["reference_alternates"]
    return {"group": group, "birth": AGES[group], "origin": origin, "source_receipts": old, "raw_through_R": r["raw"],
            "strict_history_at_R": strict, "historical_reference_alternates": actual_alternates,
            "reference": {"donor": donor_ref, "first_M": m_ref, "through_R": r_ref, "receiving_source": source_ref,
                          "seed": r["seed"], "raw_offers_through_R": len(r["raw"]), "stage_sha256": digest(stage)},
            "source_seconds": perf_counter() - started}


def enroll(group):
    """Each downstream reader is fresh, including its paid gate bank and holder clock."""
    item = archived(group)
    return j_receiving.Receiver(deepcopy(item["origin"]))


def event_at(offer, start, local):
    """Make a distinct absolute clock without changing the actual local drawn payer."""
    require(offer["birth"] == local and "absolute_birth" not in offer and local > 0,
            "The native generator did not report a seed-local accepted clock")
    return {**offer, "birth": start + local, "absolute_birth": start + local, "local_birth": local, "birth_offset": start}
