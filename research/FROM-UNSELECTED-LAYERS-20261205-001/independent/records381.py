"""Check sealed donor ancestry and physical tapes without calling the producer."""

from functools import cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from subprocess import run
import gzip
import json
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
for predecessor in ("PROSPECTIVE-LOWER-REUSE-20261205-001", "DIRECT-DEEP-REUSE-20261205-001",
                    "PAID-AND-DEEP-REUSE-20261205-001", "PAIRED-SOURCE-GROWTH-20261205-001",
                    "FREE-TWO-GENERATION-20261205-001"):
    sys.path.append(str(ROOT / "research" / predecessor / "independent"))

from chronology370 import replay
from paired_inputs import references, matching_refs, donor_attempt, path as past_path
from relations370 import digest, git_bytes, read_at, require


SCOPE = "FROM-UNSELECTED-LAYERS-20261205-001"
GROUPS = tuple(range(8))
PAIRED_DONORS = "89ea3155a063b30952846670e4765a7aa3dd2ad2"


def ancestry(*revisions):
    for a, b in zip(revisions, revisions[1:]):
        run(["git", "merge-base", "--is-ancestor", a, b], cwd=ROOT, check=True)


def checked_inputs(freeze, contract):
    policy = read_at(freeze, contract)
    require(policy["status"] == "Frozen", "Independent replay requires the frozen policy")
    for path, wanted in policy["input_sha256"].items():
        revision = freeze if path == policy["preregistration"] else policy["input_revision"]
        require(sha256(git_bytes(revision, path)).hexdigest() == wanted, f"Frozen input bytes differ: {path}")
    return policy


@cache
def old_catalogue():
    listed, sources = references()
    archive, revisions = list(listed), dict(sources)
    for group in GROUPS:
        path = past_path("donors", group)
        row = read_at(PAIRED_DONORS, path)
        require(row["outcome"] == "selected" and row["base_sha256"] == digest(row["base"]),
                "A preceding donor lacks its exact terminal roster")
        archive.append((path, tuple(map(tuple, row["base"]))))
        revisions[path] = PAIRED_DONORS
    require(len(archive) == len({k for k, _ in archive}) == 211, "A preceding lower archive has the wrong count")
    return tuple(archive), revisions


def check_donor(group, given, order, past_groups):
    archive = old_catalogue()[0]
    attempts = given["attempts"]
    require(given["group"] == group and 1 <= len(attempts) == given["seed_count"] <= len(order),
            "One donor skips an issued lower seed or exceeds its trial limit")
    merged = archive + tuple(past_groups)
    receipts = []
    for rank, trial in enumerate(attempts):
        normal = dict(trial)
        require(trial["index"] == rank, "A registered donor attempt changes its order")
        if "full_archive_comparison" in trial:
            result = trial["full_archive_comparison"]
            if "earlier_selected_rosters" in result:
                require(result["archived_rosters"] == len(archive) and result["earlier_selected_rosters"] == len(past_groups),
                        "The study compares a different historical or newly manufactured archive")
            normal["full_archive_comparison"] = result | {"archived_rosters": len(merged)}
        data, chosen = donor_attempt(normal, order[rank], merged)
        receipts.append(data)
        if data["qualified"]:
            require(rank + 1 == len(attempts) and given["outcome"] == "selected" and given["seed"] == order[rank]
                    and digest(chosen) == given["base_sha256"] and tuple(map(tuple, given["base"])) == chosen,
                    "This group replaces the first lawful inequivalent donor")
            return chosen, {"group": group, "attempts": receipts, "seed": order[rank], "knots": len(chosen),
                            "accepted_base_sha256": digest(chosen)}
    require(len(attempts) == len(order) and given["outcome"] == "exhausted" and given["base"] is None,
            "A group stops without its first eligible donor or exact exhaustion")
    return None, {"group": group, "attempts": receipts, "seed": None}


def pairwise(finals):
    return [{"groups": (a, b), "isomorphic": matching_refs(finals[a], [(b, finals[b])]).get(b, False)}
            for a, b in combinations(sorted(finals), 2)]


def compare_parent(earlier, current):
    """Check cumulative physical and raw history through an earlier selection seal."""
    until = earlier["terminal_birth"]
    raw_n = len(earlier["raw"])
    refused_n = len(earlier["refusals"])
    require(earlier["births"] == current["births"][:until]
            and earlier["accepted_events"] == current["accepted_events"][:until]
            and earlier["raw"] == current["raw"][:raw_n] and earlier["refusals"] == current["refusals"][:refused_n],
            "A resumed phase changes its authenticated random and physical prefix")
    return until


def check_tape(base, record, group, seed, cap, prior=None):
    """Use a separate RNG and exact gate on only the already reached tape."""
    before = compare_parent(prior, record) if prior else 0
    births = tuple(map(tuple, record["births"]))
    events, raws, checkpoint = record["accepted_events"], record["raw"], record["checkpoint"]
    require(record["group"] == group and record["seed"] == seed and record["requested_absolute_cap"] == before + cap
            and record["starting_accepted_position"] == before and len(births) <= before + cap
            and events[before:] == record["new_accepted_events"] and len(events) == len(births) == record["terminal_birth"],
            "A physical phase skips or adds a birth relative to its sealed origin and cap")
    evidence = replay(base, births, raws, record["refusals"], seed, 0.9)
    require(record["raw_sha256"] == digest(raws) and record["stage_sha256"] == digest(base + births) == evidence["terminal_roster_sha256"]
            and checkpoint["at_birth"] == len(births) and checkpoint["at_raw_draw"] == len(raws)
            and checkpoint["rng_state_sha256"] == digest(checkpoint["rng_state"]) == evidence["rng_state_sha256"]
            and checkpoint["gate_bank_sha256"] == digest(checkpoint["gate_bank"]), "A cumulative physical or checkpoint digest does not reproduce")
    accepted = [r for r in raws if r[5] == "accepted"]
    payers = []
    for i, (event, law, raw) in enumerate(zip(events, births, accepted, strict=True), 1):
        pair = tuple(event["held_pair"])
        before_stage = base + births[:i - 1]
        hosts = [j for j, knot in enumerate(before_stage) if set(pair) < set(knot)]
        required = [event["raw_draw"], i, list(pair), event["third"], list(law)]
        require(hosts and event["payer_roster_indices"] == hosts and raw[:5] == required
                and event["birth"] == i and event["verdict"] == "accepted" and tuple(event["knot"]) == law
                and event["stage_sha256"] == digest(before_stage + (law,)) and event["gate_reason"] == raw[6],
                "An accepted raw index, exact payer or ordered roster differs")
        payers.append(pair)
    evidence["all_issued_payer_indices_matched"] = len(payers)
    return births, tuple(payers), evidence


def save(name, report, *, compressed=False):
    data = (json.dumps(report, indent=None if compressed else 2, separators=(",", ":") if compressed else None) + "\n").encode()
    if compressed:
        data = gzip.compress(data, mtime=0)
    (HERE / name).write_bytes(data)
    return {"file": name, "sha256": sha256(data).hexdigest()}
