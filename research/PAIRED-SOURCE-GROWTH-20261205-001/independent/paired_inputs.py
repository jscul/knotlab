"""Verify fresh donor identity and the three immutable physical growth phases."""

from functools import cache
from hashlib import sha256
from itertools import combinations
import gzip
import json
from subprocess import check_output

from paired_reader import HERE, ROOT
from audit_inputs import donor_attempt, descendants, LEGACY, matching_refs
from chronology370 import replay
from direct_inputs import all_historical, path as prior_path
from relations370 import digest, git_bytes, read_at, require
from science370 import accepted_payers


SCOPE = "PAIRED-SOURCE-GROWTH-20261205-001"
FAMILY = f"{SCOPE}/{SCOPE}-E001_free"
ARTIFACT = f"artifacts/{FAMILY}"
CONTRACT = f"experiments/{FAMILY}/contract.json"
PREVIOUS_DONORS = "e7901c38b6db53d7c8e4b4181c33341c5aa3dd1b"
PREVIOUS_GROWTH = "3326d9ce261d3d8dd80feb9f83a74b0788b94cd3"
GROUPS = tuple(range(8))


def scheduled(group):
    require(type(group) is int and group in GROUPS, "The group is outside its independently declared short list")
    return {"donor_seeds": [202612051374000 + 8 * group + j for j in GROUPS], "upper_seed": 202612052374000 + group,
            "enrollment_cap": 64, "repeat_cap": 64, "use_cap": 96}


def authority(group):
    return {"group": group, "growth": scheduled(group), "historical_sources": {"growth": PREVIOUS_GROWTH, "lower_layers": PREVIOUS_DONORS}}


def path(kind, group, *, zipped=False):
    return f"{ARTIFACT}/{kind}/group-{group}.json" + (".gz" if zipped else "")


def at_contract(revision):
    registered = read_at(revision, CONTRACT)
    for rel, expected in registered["input_sha256"].items():
        version = revision if rel == registered["preregistration"] else registered["input_revision"]
        require(sha256(git_bytes(version, rel)).hexdigest() == expected, f"The frozen input at {rel} changed")
    require(registered["groups"] == list(GROUPS) and registered["design"] == {
        "old_name_weight": 0.9, "donor_reference_classes": 203, "lower_base": 202612051374000, "upper_base": 202612052374000,
        "formation_cap": 64, "repeat_cap": 64, "target_cap": 96}, "The frozen cohort formula or any of its three birth caps changed")
    return registered


@cache
def references():
    rows, files = all_historical()
    expected, known = list(rows), dict(files)
    used = {seed for group in GROUPS for s in [scheduled(group)] for seed in [*s["donor_seeds"], s["upper_seed"]]}
    require(len(used) == 72, "One registered seed is reused among the fresh group roles")
    old_seeds = set()
    for i in GROUPS:
        rel = prior_path("donors", i)
        row = read_at(PREVIOUS_DONORS, rel)
        require(row["group"] == i and row["outcome"] == "selected" and row["base_sha256"] == digest(row["base"]),
                "An archived B373 donor differs from its earlier selected roster")
        known[rel] = PREVIOUS_DONORS
        expected.append((rel, tuple(map(tuple, row["base"]))))
    for rel, revision in known.items():
        doc = read_at(revision, rel)
        if "seed_order" in doc:
            old_seeds.update(doc["seed_order"])
        if "argv" in doc:
            old_seeds.add(int(doc["argv"][-1]))
        if "authority" in doc and "growth" in doc["authority"]:
            g = doc["authority"]["growth"]
            old_seeds.update([*g["donor_seeds"], g["upper_seed"]])
    require(len(expected) == len({tag for tag, _ in expected}) == 203 and not used & old_seeds,
            "The exact archive independence or seed disjointness condition changed")
    return tuple(expected), known


def donor_outcome(group, given, earlier, earlier_records, revision):
    require(given["group"] == group and given["authority"] == authority(group)
            and len(earlier_records) == group, "The released donor does not start from its exact seed schedule and prior groups")
    catalogue, files = references()
    records = given["reference_archives"]
    require({r["path"] for r in records} == set(files) and len(records) == len(files), "The recorded archive comparison set differs")
    for r in records:
        require(sha256(git_bytes(files[r["path"]], r["path"])).hexdigest() == r["sha256"], "A historical donor record fails its frozen identity")
    for rel, expected in given["engine_sha256"].items():
        old = git_bytes(LEGACY, rel)
        require((ROOT / rel).read_bytes() == old and sha256(old).hexdigest() == expected, "An inherited growth engine differs from its sealed program")
    old_issued = given["earlier_donors"]
    for i, (r, older) in enumerate(zip(old_issued, earlier_records, strict=True)):
        p = r["record"]
        require(r["group"] == i and r["outcome"] == older["outcome"] and p["path"] == path("donors", i)
                and read_at(revision, p["path"], p["sha256"]) == older, "The new selection used a missing earlier disposition or a different basis")
    trials = given["attempts"]
    require(1 <= len(trials) == given["seed_count"] <= 8, "Donor loop exceeds its allowed seed ranks")
    checked = []
    all_old = catalogue + tuple(earlier)
    for i, row in enumerate(trials):
        require(row["index"] == i, "A donor attempt changes its minted relative rank")
        normal_layout = dict(row)
        if "full_archive_comparison" in row:
            receipt = row["full_archive_comparison"]
            require(receipt["archived_rosters"] == len(catalogue) and receipt["earlier_selected_rosters"] == len(earlier),
                    "Archive and previously selected fresh donor denominators differ")
            normal_layout["full_archive_comparison"] = dict(receipt, archived_rosters=len(all_old))
        trial, chosen = donor_attempt(normal_layout, scheduled(group)["donor_seeds"][i], all_old)
        checked.append(trial)
        if trial["qualified"]:
            require(i + 1 == len(trials) and given["outcome"] == "selected" and given["seed"] == trial["seed"]
                    and tuple(map(tuple, given["base"])) == chosen and given["base_sha256"] == digest(chosen),
                    "This group did not keep its first lawful inequivalent donor")
            return chosen, {"group": group, "seed": trial["seed"], "knots": len(chosen), "attempts": checked}
    require(len(checked) == 8 and given["outcome"] == "exhausted" and given["base"] is None, "The lower seed window stops without the first eligible sample or exhaustion")
    return None, {"group": group, "seed": None, "attempts": checked}


def donors(freeze, revision):
    descendants(freeze, revision)
    at_contract(freeze)
    actual, issued, receipts, seen = {}, [], [], []
    for group in GROUPS:
        saved = read_at(revision, path("donors", group))
        roster, proof = donor_outcome(group, saved, seen, issued, revision)
        issued.append(saved)
        receipts.append(proof)
        if roster is not None:
            actual[group] = roster
            seen.append((path("donors", group), roster))
    comparisons = []
    for i, j in combinations(GROUPS, 2):
        if i in actual and j in actual:
            equivalence = matching_refs(actual[i], [(j, actual[j])]).get(j, False)
            require(not equivalence, "A new pair of selected donors fails the prospective inequivalence gate")
        else:
            equivalence = None
        comparisons.append({"groups": [i, j], "isomorphic": equivalence})
    return {"freeze": freeze, "donor_seal": revision, "archived_rosters": 203, "fresh_rosters_selected": len(actual), "new_donor_comparisons": comparisons,
            "attempts": sum(len(v["attempts"]) for v in receipts), "groups": receipts}


def raw_growth(group, donor, record, phase, parent=None):
    base = tuple(map(tuple, donor["base"]))
    births = tuple(map(tuple, record["births"]))
    plan = scheduled(group)
    seed = plan["upper_seed"]
    trace = replay(base, births, record["raw"], record["refusals"], seed, 0.9)
    cp = record["checkpoint"]
    require(record["group"] == group and record["authority"] == donor["authority"] == authority(group)
            and record["seed"] == seed and record["phase"] == phase and record["donor_sha256"] == digest(donor)
            and record["raw_sha256"] == digest(record["raw"]) and record["stage_sha256"] == trace["terminal_roster_sha256"]
            and cp["at_birth"] == len(births) == record["terminal_birth"] and cp["at_raw_draw"] == len(record["raw"])
            and cp["rng_state_sha256"] == digest(cp["rng_state"]) == trace["rng_state_sha256"]
            and cp["gate_bank_sha256"] == digest(cp["gate_bank"]), "The sealed decision, physical tape or restored random state differs")
    cap = {"enrollment": 64, "repeat": 64, "continuation": 96}
    initial = parent["terminal_birth"] if parent is not None else 0
    require(record["starting_accepted_position"] == initial and record["requested_absolute_cap"] == initial + cap[phase]
            and record["new_accepted_events"] == record["accepted_events"][initial:], "The phase reused a different accepted clock")
    if parent is not None:
        ref = "enrollment_sha256" if phase == "repeat" else "repeat_sha256"
        require(record[ref] == digest(parent) and record["births"][:initial] == parent["births"]
                and record["accepted_events"][:initial] == parent["accepted_events"]
                and record["raw"][:len(parent["raw"])] == parent["raw"]
                and record["refusals"][:len(parent["refusals"])] == parent["refusals"], "The prefix was replaced or reopened instead of continued")
    payers = accepted_payers(record["accepted_events"], births)
    accepted = [r for r in record["raw"] if r[5] == "accepted"]
    for i, (event, row, pair, law) in enumerate(zip(record["accepted_events"], accepted, payers, births, strict=True)):
        pre = base + births[:i]
        pay = [k for k, older in enumerate(pre) if set(pair) < set(older)]
        require(pay and event["payer_roster_indices"] == pay and event["stage_sha256"] == digest(pre + (law,))
                and event["verdict"] == "accepted" and event["raw_draw"] == row[0] and event["third"] == row[3] and event["gate_reason"] == row[6],
                "A recorded accepted offer or literal payer changes its raw draw identity")
    return base, births, payers, trace


def groups_with(revision, directory):
    paths = set(check_output(["git", "ls-tree", "-r", "--name-only", revision, f"{ARTIFACT}/{directory}"], cwd=ROOT, text=True).splitlines())
    return [i for i in GROUPS if path(directory, i) in paths]


def write(name, payload, *, compressed=False):
    result = (json.dumps(payload, indent=None if compressed else 2) + "\n").encode()
    if compressed:
        result = gzip.compress(result, compresslevel=9, mtime=0)
    (HERE / name).write_bytes(result)
    return {"file": name, "sha256": sha256(result).hexdigest()}
