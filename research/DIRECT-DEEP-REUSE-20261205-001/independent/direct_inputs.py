"""Independent archived donor comparison and physical RNG replay for B373."""

from functools import cache
from hashlib import sha256
from itertools import combinations
import gzip
import json
from subprocess import check_output

from actual_comparison import HERE, ROOT
from audit_inputs import (ARMS, ARTIFACT as OLD_ARTIFACT, donor_attempt, descendants, historical_donors,
                          check_incidence_map, matching_refs, LEGACY)
from audit_phases import artifact_name as old_path
from chronology370 import replay
from relations370 import digest, git_bytes, read_at, require
from science370 import accepted_payers


SCOPE = "DIRECT-DEEP-REUSE-20261205-001"
FAMILY = f"{SCOPE}/{SCOPE}-E001_direct"
ARTIFACT = f"artifacts/{FAMILY}"
CONTRACT = f"experiments/{FAMILY}/contract.json"
OLD_DONORS = "f96a9d6960e9e2ee0bbd2278d9a811a7cbaab7ff"
OLD_ENGINE = "7cc8fc2a421128f7c72f7d7c1add94971ecc365c"
GROUPS = tuple(range(8))


def schedule(group):
    require(type(group) is int and group in GROUPS, "Group outside the frozen seed menu")
    return {"donor_seeds": [202612051373000 + 8 * group + j for j in GROUPS], "upper_seed": 202612052373000 + group,
            "enrollment_cap": 64, "use_cap": 96}


def authority(group):
    return {"group": group, "growth": schedule(group), "historical_sources": {"growth": OLD_ENGINE, "lower_layers": OLD_DONORS}}


def path(branch, group, *, zipped=False):
    return f"{ARTIFACT}/{branch}/group-{group}.json" + (".gz" if zipped else "")


def contract_at(freeze):
    contract = read_at(freeze, CONTRACT)
    for rel, expected in contract["input_sha256"].items():
        anchor = freeze if rel == contract["preregistration"] else contract["input_revision"]
        require(sha256(git_bytes(anchor, rel)).hexdigest() == expected, f"Input {rel} differs from the immutable contract")
    registered = contract["schedule"]
    expected = [schedule(group) for group in GROUPS]
    require(registered["lower"] == [i["donor_seeds"] for i in expected] and registered["upper"] == [i["upper_seed"] for i in expected]
            and registered["source_cap"] == 64 and registered["reuse_cap"] == 96 and registered["donor_reference_classes"] == 195,
            "The active contract differs from the separately registered seed formula or accepted-birth bounds")
    return contract


@cache
def all_historical():
    prior, known_files = historical_donors()
    rosters, keys = list(prior), dict(known_files)
    uses = {v for i in GROUPS for plan in [schedule(i)] for v in [*plan["donor_seeds"], plan["upper_seed"]]}
    require(len(uses) == 72, "A donor seed or actual physical seed is reused inside the new sample")
    prior_seeds = set()
    for previous, ref in known_files.items():
        old = read_at(ref, previous)
        prior_seeds.update(old.get("seed_order", []))
        if "argv" in old:
            prior_seeds.add(int(old["argv"][-1]))
        if "authority" in old and "growth" in old["authority"]:
            plan = old["authority"]["growth"]
            prior_seeds.update([*plan["donor_seeds"], plan["upper_seed"]])
    for arm in ARMS:
        for group in GROUPS:
            rel = old_path("donors", arm, group)
            issued = read_at(OLD_DONORS, rel)
            plan = issued["authority"]["growth"]
            prior_seeds.update([*plan["donor_seeds"], plan["upper_seed"]])
            require(digest(issued["base"]) == issued["base_sha256"] and issued["outcome"] == "selected",
                    "A prior reference is not its own immutable selected donor")
            keys[rel] = OLD_DONORS
            rosters.append((rel, tuple(map(tuple, issued["base"]))))
    require(len(rosters) == len({k for k, _ in rosters}) == 195 and not prior_seeds & uses,
            "A reference layer is missing or a fresh seed was used in a prior cohort")
    return tuple(rosters), keys


def donor_group(issued, group, rosters, keys):
    require(issued["group"] == group and issued["authority"] == authority(group), "One donor's sealed group or lower seed order differs")
    refs = issued["reference_archives"]
    require({r["path"] for r in refs} == set(keys) and len(refs) == len(keys), "The lower comparison catalogue has a missing or repeated archived file")
    for ref in refs:
        require(sha256(git_bytes(keys[ref["path"]], ref["path"])).hexdigest() == ref["sha256"], "A donor comparison input does not match its archive")
    for rel, expected in issued["engine_sha256"].items():
        before = git_bytes(LEGACY, rel)
        require((ROOT / rel).read_bytes() == before and sha256(before).hexdigest() == expected,
                "An inherited engine input differs from the exact donor generator")
    attempts = issued["attempts"]
    require(1 <= len(attempts) == issued["seed_count"] <= 8, "A donor selection skips or oversteps the attempted seed count")
    cells = []
    for i, row in enumerate(attempts):
        seed = schedule(group)["donor_seeds"][i]
        require(row["index"] == i, "An earlier attempted donor rank is missing")
        a, roster = donor_attempt(row, seed, rosters)
        cells.append(a)
        if a["qualified"]:
            require(i + 1 == len(attempts) and issued["outcome"] == "selected" and issued["seed"] == seed
                    and tuple(map(tuple, issued["base"])) == roster and issued["base_sha256"] == digest(roster),
                    "The fresh roster is not the first exact qualifying seed in its group")
            return roster, {"group": group, "selected_seed": seed, "laws": len(roster), "attempts": cells}
    require(len(cells) == 8 and issued["outcome"] == "exhausted" and issued["base"] is None and issued["seed"] is None,
            "The donor window stopped before its complete unsuccessful seed list")
    return None, {"group": group, "selected_seed": None, "attempts": cells}


def donor_sample(freeze, donor_seal):
    descendants(freeze, donor_seal)
    contract_at(freeze)
    rosters, keys = all_historical()
    index = read_at(donor_seal, f"{ARTIFACT}/donor-summary.json")
    data, rows = {}, []
    for i, row in enumerate(index["groups"]):
        issued = read_at(donor_seal, path("donors", i))
        selected, checked = donor_group(issued, i, rosters, keys)
        require(row["group"] == i and all(row[k] == issued[k] for k in ("outcome", "seed", "seed_count", "base_sha256")),
                "Donor index differs from the first eligible regenerated seed")
        data[i] = selected
        rows.append(checked)
    require(set(data) == set(GROUPS), "Some registered groups have no donor disposition")
    pairs = []
    for (i, j), pair in zip(combinations(GROUPS, 2), index["comparisons"], strict=True):
        a, b = data[i], data[j]
        existence = a is not None and b is not None
        isomorphic = matching_refs(a, [(j, b)]).get(j, False) if existence else None
        require(pair["groups"] == [i, j] and pair["status"] == ("compared" if existence else "unavailable_donor")
                and pair["isomorphic"] == isomorphic and (not existence or pair["ordered_equal"] == (a == b) and pair["same_named_laws"] == (set(a) == set(b))),
                "A post-selection donor equivalence differs from the exact typed test")
        if isomorphic:
            check_incidence_map(a, b, pair["mapping"])
        pairs.append({"groups": [i, j], "isomorphic": isomorphic})
    return {"design": freeze, "donor_seal": donor_seal, "archived_rosters": 195, "new_group_dispositions": rows,
            "donor_attempts": sum(len(r["attempts"]) for r in rows), "selected_donors": sum(x is not None for x in data.values()), "equivalences": pairs}


def physical_history(group, donor, growth, phase, selected=None):
    base = tuple(map(tuple, donor["base"]))
    births = tuple(map(tuple, growth["births"]))
    seed = schedule(group)["upper_seed"]
    check = replay(base, births, growth["raw"], growth["refusals"], seed, 0.9)
    cp = growth["checkpoint"]
    require(growth["group"] == group and growth["authority"] == donor["authority"] == authority(group)
            and growth["seed"] == seed and growth["phase"] == phase and growth["donor_sha256"] == digest(donor)
            and growth["raw_sha256"] == digest(growth["raw"]) and growth["stage_sha256"] == check["terminal_roster_sha256"]
            and cp["at_birth"] == growth["terminal_birth"] == len(births) and cp["at_raw_draw"] == len(growth["raw"])
            and cp["rng_state_sha256"] == digest(cp["rng_state"]) == check["rng_state_sha256"]
            and cp["gate_bank_sha256"] == digest(cp["gate_bank"]), "The exact native RNG prefix, authority or terminal checkpoint changes")
    if selected is not None:
        n = selected["terminal_birth"]
        require(growth["enrollment_sha256"] == digest(selected) and growth["raw"][:len(selected["raw"])] == selected["raw"]
                and growth["births"][:n] == selected["births"] and growth["accepted_events"][:n] == selected["accepted_events"]
                and growth["new_accepted_events"] == growth["accepted_events"][n:]
                and growth["refusals"][:len(selected["refusals"])] == selected["refusals"], "The continuation does not continue exactly the sealed selection")
    payers = accepted_payers(growth["accepted_events"], births)
    accepted = [row for row in growth["raw"] if row[5] == "accepted"]
    for i, (event, raw, law, payer) in enumerate(zip(growth["accepted_events"], accepted, births, payers, strict=True)):
        prior = base + births[:i]
        donors = [k for k, old in enumerate(prior) if set(payer) < set(old)]
        require(donors and event["payer_roster_indices"] == donors and event["raw_draw"] == raw[0] and event["third"] == raw[3]
                and event["stage_sha256"] == digest(prior + (law,)) and event["gate_reason"] == raw[6]
                and event["verdict"] == "accepted", "A native payer, drawn third or settled stage differs from the raw tape")
    check["verified_accepted_payer_rows"] = len(payers)
    return base, births, payers, check


def write(name, data, *, compressed=False):
    payload = (json.dumps(data, indent=None if compressed else 2) + "\n").encode()
    if compressed:
        payload = gzip.compress(payload, compresslevel=9, mtime=0)
    (HERE / name).write_bytes(payload)
    return {"filename": name, "sha256": sha256(payload).hexdigest()}


def groups_with(revision, directory):
    rows = set(check_output(["git", "ls-tree", "-r", "--name-only", revision, f"{ARTIFACT}/{directory}"], cwd=ROOT, text=True).splitlines())
    return [i for i in GROUPS if path(directory, i) in rows]
