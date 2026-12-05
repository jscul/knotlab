"""Independent seed, donor and free-offer replay from immutable phase records."""

from functools import cache
from hashlib import sha256
from itertools import combinations
import gzip
import json
from subprocess import run

from audit_readings import HERE
from chronology370 import replay
from donor370 import (ARCHIVE, LEGACY, PAIR_GROW, REGISTRY, archives, check_irreducible_start,
                      family_graph, matching_refs, module, nx, regenerate, verify_donor_prefixes)
from relations370 import ROOT, digest, git_bytes, read_at, require
from science370 import accepted_payers


SCOPE = "PAID-AND-DEEP-REUSE-20261205-001"
FAMILY = f"{SCOPE}/{SCOPE}-E001_two_arms"
ARTIFACT = f"artifacts/{FAMILY}"
CONTRACT = f"experiments/{FAMILY}/contract.json"
ARMS = ("paid", "deep")
GROUPS = tuple(range(8))
B370_DONORS = "47b233dd26bdab60be153b6036b76995be80601a"
B370_ENGINE = "fa0020f6a1ec4b5af4463d66aa6d063dbc6aaa73"
B370_PATH = "artifacts/PROSPECTIVE-LOWER-REUSE-20261205-001/PROSPECTIVE-LOWER-REUSE-20261205-001-E001_fresh_growth"
B368_SEAL = "a54ecc190db7e4d11c69a4ea1675b208819b76ff"
B368_START = "artifacts/REUSE-LOWER-QUARTET-20261205-001/REUSE-LOWER-QUARTET-20261205-001-E001_next_use/start.json.gz"


def arm_group_schedule(arm, group):
    require(arm in ARMS and group in GROUPS, "Arm or group outside the frozen independent sample")
    k = ARMS.index(arm)
    lower = [202612051371000 + 1000 * k + 8 * group + j for j in GROUPS]
    upper = 202612052371000 + 1000 * k + group
    return {"donor_seeds": lower, "upper_seed": upper, "enrollment_cap": 64, "use_cap": 96}


def descendants(*revisions):
    for a, b in zip(revisions, revisions[1:]):
        run(["git", "merge-base", "--is-ancestor", a, b], cwd=ROOT, check=True)


def contract_at(freeze):
    contract = read_at(freeze, CONTRACT)
    registration = contract["preregistration"]
    for path, expected in contract["input_sha256"].items():
        version = freeze if path == registration else contract["input_revision"]
        require(sha256(git_bytes(version, path)).hexdigest() == expected, f"A frozen input digest changed at {path}")
    claimed = set()
    for arm in ARMS:
        phase = contract["arms"][arm]
        actual = [arm_group_schedule(arm, i) for i in GROUPS]
        require(phase["donor_seed_groups"] == [p["donor_seeds"] for p in actual]
                and phase["upper_seeds"] == [p["upper_seed"] for p in actual]
                and phase["enrollment_cap"] == 64 and phase["use_cap"] == 96,
                "The two registered cohorts differ from their explicit new seed formula")
        use = {s for p in actual for s in (p["upper_seed"], *p["donor_seeds"])}
        require(len(use) == 72 and not use & claimed, "Seed reuse between or within registered arms")
        claimed.update(use)
    return contract


@cache
def historical_donors():
    rows = list(archives())
    forbidden_seeds = set()
    for i in GROUPS:
        rel = f"{B370_PATH}/donors/group-{i}.json"
        old = read_at(B370_DONORS, rel)
        require(old["group"] == i and old["outcome"] == "selected" and digest(old["base"]) == old["base_sha256"],
                "A previous independent donor is no longer its sealed selected start")
        rows.append((rel, tuple(map(tuple, old["base"]))))
        forbidden_seeds.update(old["authority"]["growth"]["donor_seeds"])
        forbidden_seeds.add(old["authority"]["growth"]["upper_seed"])
    previous = read_at(LEGACY, REGISTRY)
    pair_files = {str(PAIR_GROW / label.rsplit("#", 1)[0]) for group in previous["classes"] for label in group}
    for rel in pair_files:
        old = read_at(LEGACY, rel)
        forbidden_seeds.add(int(old["argv"][-1]))
    forbidden_seeds.update(read_at(LEGACY, ARCHIVE)["seed_order"])
    schedules = [arm_group_schedule(arm, i) for arm in ARMS for i in GROUPS]
    used = {s for p in schedules for s in (p["upper_seed"], *p["donor_seeds"])}
    require(not used & forbidden_seeds and len(rows) == len({k for k, _ in rows}) == 179,
            "A new cohort seed is historical or a comparison roster is missing")
    keys = {path: LEGACY for path in {REGISTRY, ARCHIVE, *pair_files}}
    keys[B368_START] = B368_SEAL
    keys.update({path: B370_DONORS for path, _ in rows[171:]})
    return tuple(rows), keys


def check_incidence_map(roster, other, rows):
    actual = dict(rows)
    left, _ = family_graph(roster)
    right, _ = family_graph(other)
    require(len(rows) == len(actual) and set(actual) == set(left) and set(actual.values()) == set(right)
            and all((u < 27) == (v < 27) for u, v in actual.items())
            and {frozenset((actual[u], actual[v])) for u, v in left.edges} == {frozenset(e) for e in right.edges},
            "Issued isomorphism does not preserve typed law incidences")


def donor_attempt(issued, seed, historical):
    raw = issued["record"]
    require(raw["seed"] == seed and raw["run"] == 0, "Donor attempt skips an earlier registered seed or imports a prior run")
    grown, details, finished, thinned = regenerate(module(), seed)
    require(raw["finished"] == finished and tuple(map(tuple, raw["knots list"])) == grown and raw["units"] == details,
            "Native donor regeneration differs from the issued grow and thinning ledger")
    if not finished:
        require(not issued["qualified"] and issued["reason"] == "unfinished", "An unfinished donor qualified")
        return {"seed": seed, "qualified": False, "reason": "unfinished"}, None
    require(tuple(map(tuple, raw["thinned list"])) == thinned and tuple(k for k in grown if k in set(thinned)) == thinned,
            "The regenerated retained knots or their order changed")
    names = {v for law in thinned for v in law}
    semantic = check_irreducible_start(thinned, require_strict=False) if names == set(range(27)) else {"passes_frozen_origin_conditions": False}
    graph, _ = family_graph(thinned)
    legacy_matches = []
    for ref in issued["isomorphism"]:
        donor = read_at(LEGACY, ref["path"], ref["sha256"])["rows"][ref["row"]]
        earlier, _ = family_graph(tuple(map(tuple, donor["thinned list"])))
        match = nx.is_isomorphic(graph, earlier)
        require(match == ref["isomorphic"], "An inherited comparator has a different relabelling verdict")
        legacy_matches.append(match)
    original_eligible = semantic["passes_frozen_origin_conditions"] and not any(legacy_matches)
    require(original_eligible == ("full_archive_comparison" in issued), "The 179-roster comparison was entered at a different gate")
    matches = matching_refs(thinned, historical) if original_eligible else {}
    if original_eligible:
        comp = issued["full_archive_comparison"]
        known = dict(historical)
        actual = {c["label"]: c["isomorphic"] for c in comp["incidence_checks"]}
        require(actual == matches and comp["archived_rosters"] == len(known)
                and comp["ruled_out_by_size_or_degree"] == len(known) - len(matches)
                and comp["inequivalent"] == (not any(matches.values())), "The frozen typed-donor comparison disagrees")
        for row in comp["incidence_checks"]:
            if row["isomorphic"]:
                check_incidence_map(thinned, known[row["label"]], row["mapping"])
            else:
                require(row["mapping"] is None, "A comparison without isomorphism claims a mapping")
    qualified = original_eligible and not any(matches.values())
    require(issued["qualified"] == qualified, "The independent donor rank differs")
    chronology = verify_donor_prefixes(grown, issued["retained_prefix_check"]) if original_eligible else None
    return {"seed": seed, "qualified": qualified, "grown_count": len(grown), "retained_count": len(thinned),
            "retained_sha256": digest(thinned), "all_needed_and_legal": semantic, "growth_certified": chronology,
            "archive_matches": sorted(k for k, v in matches.items() if v), "reason": issued.get("reason")}, thinned


def audit_donor(arm, group, donor):
    plan = arm_group_schedule(arm, group)
    require(donor["arm"] == arm and donor["group"] == group and donor["authority"] == {
        "arm": arm, "group": group, "growth": plan, "historical_sources": {"growth": B370_ENGINE, "lower_layers": B370_DONORS}},
            "A donor receipt changed a frozen arm, group or seed list")
    historical, reference_versions = historical_donors()
    require(set(reference_versions) == {path["path"] for path in donor["reference_archives"]}, "The archived comparison file list is incomplete")
    for path in donor["reference_archives"]:
        require(sha256(git_bytes(reference_versions[path["path"]], path["path"])).hexdigest() == path["sha256"],
                "An issued historical comparison is not its sealed input")
    for path, expected in donor["engine_sha256"].items():
        data = git_bytes(LEGACY, path)
        require(sha256(data).hexdigest() == expected and (ROOT / path).read_bytes() == data,
                "Historical generator input differs from its exact old kernel")
    attempts = donor["attempts"]
    require(0 < len(attempts) == donor["seed_count"] <= 8, "Donor loop is outside its earliest accepted or exhausted bound")
    cells = []
    for i, (attempt, seed) in enumerate(zip(attempts, plan["donor_seeds"])):
        require(attempt["index"] == i, "An earlier donor case was skipped")
        result, lower = donor_attempt(attempt, seed, historical)
        cells.append(result)
        if result["qualified"]:
            require(i + 1 == len(attempts) and donor["outcome"] == "selected" and donor["seed"] == seed
                    and tuple(map(tuple, donor["base"])) == lower and donor["base_sha256"] == digest(lower),
                    "The frozen donor does not stop at the first eligible exact layer")
            return lower, {"arm": arm, "group": group, "selected_seed": seed, "retained_count": len(lower), "attempts": cells}
    require(len(cells) == 8 and donor["outcome"] == "exhausted" and donor["base"] is None and donor["seed"] is None,
            "An upper start was selected without the required earliest eligible layer")
    return None, {"arm": arm, "group": group, "selected_seed": None, "attempts": cells}


def donors_equivalent(layers):
    rows = []
    for (left, raw), (right, other) in combinations(layers.items(), 2):
        match = matching_refs(raw, [(right, other)]).get(right, False)
        rows.append({"left": left, "right": right, "within_arm": left[0] == right[0], "ordered_equal": raw == other,
                     "same_named_laws": set(raw) == set(other), "isomorphic": match})
    return rows


def free_trace(arm, group, donor, growth, phase, enrollment=None):
    base, births = (tuple(map(tuple, r)) for r in (donor["base"], growth["births"]))
    plan = arm_group_schedule(arm, group)
    exact = replay(base, births, growth["raw"], growth["refusals"], plan["upper_seed"], 0.9)
    checkpoint = growth["checkpoint"]
    require(growth["arm"] == arm and growth["group"] == group and growth["authority"] == donor["authority"]
            and growth["donor_sha256"] == digest(donor) and growth["seed"] == plan["upper_seed"] and growth["phase"] == phase
            and growth["raw_sha256"] == digest(growth["raw"]) and growth["stage_sha256"] == exact["terminal_roster_sha256"]
            and checkpoint["at_birth"] == growth["terminal_birth"] == len(births) and checkpoint["at_raw_draw"] == exact["raw_draws"]
            and checkpoint["rng_state_sha256"] == exact["rng_state_sha256"] == digest(checkpoint["rng_state"])
            and checkpoint["gate_bank_sha256"] == digest(checkpoint["gate_bank"]), "Free trace or exact frozen endpoint and RNG state diverge")
    if enrollment is not None:
        require(growth["enrollment_sha256"] == digest(enrollment) and growth["raw"][:len(enrollment["raw"])] == enrollment["raw"]
                and growth["births"][:len(enrollment["births"])] == enrollment["births"]
                and growth["refusals"][:len(enrollment["refusals"])] == enrollment["refusals"]
                and growth["accepted_events"][:len(enrollment["births"])] == enrollment["accepted_events"],
                "A continuation does not preserve its exact separately sealed prefix")
    payers = accepted_payers(growth["accepted_events"], births)
    accepted = [r for r in growth["raw"] if r[5] == "accepted"]
    for i, (event, row, law, pair) in enumerate(zip(growth["accepted_events"], accepted, births, payers, strict=True)):
        prior = base + births[:i]
        donors = [k for k, k_law in enumerate(prior) if set(pair) < set(k_law)]
        require(donors and event["raw_draw"] == row[0] and event["third"] == row[3] and event["payer_roster_indices"] == donors
                and event["stage_sha256"] == digest(prior + (law,)) and event["gate_reason"] == row[6] and event["verdict"] == "accepted",
                "An accepted law has a different payer or published source prefix")
    exact["verified_accepted_payer_rows"] = len(births)
    return base, births, payers, exact


def save(name, obj, *, compressed=False):
    encoded = (json.dumps(obj, indent=None if compressed else 2) + "\n").encode()
    if compressed:
        encoded = gzip.compress(encoded, compresslevel=9, mtime=0)
    (HERE / name).write_bytes(encoded)
    return {"file": name, "sha256": sha256(encoded).hexdigest()}
