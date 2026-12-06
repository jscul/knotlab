"""Regenerate the sealed lower enrollments for the paired comparison."""

from argparse import ArgumentParser
from functools import cache
import gzip
from hashlib import sha256
import json
from pathlib import Path
from subprocess import check_output
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCOPE = HERE.parent.name
J = "GROWN-RECURSION-20261205-001J"
J_DESIGN = "57720351e40be05597163be286d5e03680fd0f00"
J_CODE = "75ad2235357e8b9abe8fe18001ce6758b01d8e4f"
J_DONOR_SEAL = "da460c2d9ee8286ef9a3f38826939674cb9eb4f8"
J_REVIEW_SEAL = "b0f8db3bd9335d0accb015188586d5582f54a8f1"
J_ARTIFACT = f"artifacts/{J}/{J}-E001_unselected"
ARTIFACT = f"artifacts/{SCOPE}"
GROUPS = tuple(range(8))
ARMS = ("uniform", "newest_pair")
CAPS = {"M": 64, "R": 64, "use": 47}
SEED_PREFIX = "Prespatial Labs/GROWN-RECURSION-20261205-001Q/63407a286b7e5d6e3438260b1c1d4e49f8b5986d/"

sys.path.append(str(ROOT / "research" / J / "independent"))
from inputs400 import donor_attempt, equal, git_bytes, lower_archive, matching_refs, records381, sealed, require, digest


def remember(name, evidence, timing=None):
    path = HERE / name
    content = {"evidence": evidence, "timing": timing}
    raw = (json.dumps(content, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")
    if path.exists():
        record = json.loads(gzip.decompress(path.read_bytes()))
        equal(record["evidence"], evidence, f"the existing {name} result")
    else:
        tmp = path.with_suffix(".tmp")
        tmp.write_bytes(gzip.compress(raw, mtime=0))
        tmp.replace(path)
    return {"path": str(path), "sha256": sha256(path.read_bytes()).hexdigest()}


def j_paths():
    return [f"{J_ARTIFACT}/donors/group-{g}.json" for g in GROUPS]


@cache
def previous_rosters():
    known, files = lower_archive()
    collection, revisions = list(known), dict(files)
    verification, _ = sealed(J_REVIEW_SEAL, f"research/{J}/independent/lower_replay.json.gz")
    checked = verification["evidence"]["groups"]
    require(verification["evidence"]["selected"] == len(checked) == 8, "The previous complete donor cohort is missing")
    for i, path in enumerate(j_paths()):
        record, source = sealed(J_DONOR_SEAL, path)
        roster = tuple(map(tuple, record["base"]))
        require(checked[i]["group"] == record["group"] == i and record["outcome"] == "selected"
                and digest(roster) == record["base_sha256"] == checked[i]["roster_sha256"]
                and checked[i]["reference"]["sha256"] == source["sha256"]
                and not any(matching_refs(roster, collection).values()),
                "A J donor admitted into the exclusion catalogue differs from its independent roster")
        collection.append((path, roster))
        revisions[path] = J_DONOR_SEAL
    require(len(collection) == len({key for key, _ in collection}) == 227 and len(revisions) == len(files) + 8,
            "Some logical donor exclusions or digest-bearing paths are missing")
    return tuple(collection), revisions


def seed_schedule(design):
    data, ref = sealed(design, f"research/{SCOPE}/seeds.json")
    plan = data["groups"]
    require(data["schema_version"] == 1 and [row["group"] for row in plan] == list(GROUPS),
            "The paired seed register is missing an ordered lower group")
    def derived(suffix):
        return int(sha256((SEED_PREFIX + suffix).encode("ascii")).hexdigest()[:15], 16)

    numbers = []
    for row in plan:
        require(len(row["lower_seeds"]) == 8 and set(row["upper_seeds"]) == set(ARMS),
                "A group lacks its donor alternatives or one of the two upper arms")
        numbers.extend((*row["lower_seeds"], *[row["upper_seeds"][v] for v in ARMS]))
        g = row["group"]
        equal(row["lower_seeds"], [derived(f"lower/{g}/{i}") for i in GROUPS], "the frozen lower seed derivation")
        equal(row["upper_seeds"], {arm: derived(f"upper/{g}/{arm}") for arm in ARMS}, "the frozen arm-specific seed derivation")
    older, _ = sealed(J_DESIGN, f"research/{J}/seeds.json")
    old = {s for row in older["groups"] for s in (*row["lower_seeds"], row["upper_seed"])}
    require(len(numbers) == len(set(numbers)) == 80 and not old.intersection(numbers)
            and all(type(n) is int and n >= 0 for n in numbers), "A paired or lower seed is reused")
    return plan, ref


def donor_paths(revision):
    files = check_output(["git", "ls-tree", "-r", "--name-only", revision, "--", ARTIFACT], cwd=ROOT).decode().splitlines()
    dirs = {entry.rsplit("/", 1)[0] for entry in files if "/donors/group-0.json" in entry}
    require(len(dirs) == 1, "The eligible donor seal does not contain one declared family")
    parent, = dirs
    paths = [f"{parent}/group-{group}.json" for group in GROUPS]
    require(set(paths) | {f"{parent}/selection.json"} == set(files), "All eight lower dispositions and their index must predate the upper workload")
    return paths


def normalize_attempt(trial, archived, earlier):
    compare = trial.get("full_archive_comparison")
    if compare is None:
        return trial
    require(compare["archived"] == len(archived) and compare["preceding_Q_donors"] == len(earlier),
            "The comparison counts a different earlier or same-cohort exclusion class")
    return trial | {"full_archive_comparison": compare | {
        "archived_rosters": len(archived) + len(earlier),
        "incidence_checks": [row | {"label": row["path"]} for row in compare["incidence_checks"]]}}


def archive_bindings(doc, references):
    files = doc["reference_archives"]
    require(len(files) == len(references) and {r["path"] for r in files} == set(references),
            "A lower certificate omits an authoritative historical comparison file")
    for reference in files:
        old = git_bytes(references[reference["path"]], reference["path"])
        require(sha256(old).hexdigest() == reference["sha256"], "One historical donor comparator has changed")
    typical, _ = sealed(J_DONOR_SEAL, j_paths()[0])
    equal(doc["engine_sha256"], typical["engine_sha256"], "the unchanged donor generator inputs")
    equal(doc["settings"], typical["settings"], "the unchanged 27-name typed lower generator settings")


def prove_donor(doc, group, row, closed, paths, enrolled, prior):
    history, references = previous_rosters()
    archive_bindings(doc, references)
    authority = doc["authority"]
    require(doc["group"] == authority["group"] == row["group"] == group
            and authority["seeds"] == row and authority["caps"] == CAPS, "The enrolled lower group changes its paired schedule or caps")
    require(authority["inherited_physical_code"] == J_CODE and authority["last_closed_donor_seal"] == J_DONOR_SEAL,
            "The lower enrollment cites different inherited J bindings")
    require([old["group"] for old in doc["earlier"]] == list(range(group)),
            "The lower archive comparison skips an earlier Q disposition")
    for i, entry in enumerate(doc["earlier"]):
        binding = entry["record"]
        require(binding["path"] == paths[i] and entry["outcome"] == prior[i]["outcome"]
                and binding["sha256"] == sha256(git_bytes(closed, paths[i])).hexdigest(),
                "A comparison refers to a different prior Q lower roster")
    attempts = doc["attempts"]
    require(1 <= len(attempts) == doc["seed_count"] <= len(row["lower_seeds"]), "The lower draw cap differs")
    audited = []
    for i, item in enumerate(attempts):
        require(item["index"] == i, "A lower proposal skipped its registered seed rank")
        step, roster = donor_attempt(normalize_attempt(item, history, enrolled), row["lower_seeds"][i], history + tuple(enrolled))
        audited.append(step)
        if step["qualified"]:
            require(i + 1 == len(attempts) and doc["outcome"] == "selected" and doc["seed"] == step["seed"]
                    and doc["base_sha256"] == digest(roster) and tuple(map(tuple, doc["base"])) == roster,
                    "The accepted layer differs from the first eligible independently regenerated donor")
            return roster, {"group": group, "selected_seed": step["seed"], "roster": roster,
                            "roster_sha256": digest(roster), "single_deletions_verified": len(roster), "attempts": audited}
    require(len(audited) == len(row["lower_seeds"]) == 8 and doc["outcome"] == "exhausted"
            and all(doc[name] is None for name in ("base", "base_sha256", "seed")),
            "An exhausted lower group skipped an independent seed or still supplies a base")
    return None, {"group": group, "selected_seed": None, "roster": None, "roster_sha256": None,
                  "single_deletions_verified": 0, "attempts": audited}


def audit_donors(closed):
    paths = donor_paths(closed)
    first, first_ref = sealed(closed, paths[0])
    design = first["authority"]["design"]
    code = first["authority"]["physical_code"]
    records381.ancestry(J_DONOR_SEAL, design, code, closed)
    plan, ref = seed_schedule(design)
    index, index_ref = sealed(closed, f"{paths[0].rsplit('/', 1)[0]}/selection.json")
    require(index["design"] == design and index["physical_code"] == code and index["upper_draws"] == 0
            and [r["group"] for r in index["donors"]] == list(GROUPS), "The lower selection index changes its authority or opens an upper arm")
    earlier, enrolled, results = [], [], []
    for group, path in enumerate(paths):
        doc, location = sealed(closed, path)
        require(doc["authority"]["design"] == design and doc["authority"]["physical_code"] == code
                and doc["authority"]["seed_reference"]["sha256"] == ref["sha256"], "A Q lower group uses a different frozen source register")
        roster, check = prove_donor(doc, group, plan[group], closed, paths, enrolled, earlier)
        item = index["donors"][group]
        equal((item["outcome"], item["seed"], item["seed_count"], item["base_sha256"], item["knots"], item["receipt"]["path"], item["receipt"]["sha256"]),
              (doc["outcome"], doc["seed"], doc["seed_count"], check["roster_sha256"], len(roster or ()), path, location["sha256"]),
              "each index entry and its complete independently verified donor")
        results.append(check | {"reference": location})
        earlier.append(doc)
        if roster is not None:
            enrolled.append((path, roster))
    return {"archive_logical_rosters": len(previous_rosters()[0]), "archive_files": len(previous_rosters()[1]),
            "frozen_seed_bank": ref, "lower_seal": first_ref["commit"], "lower_index": index_ref, "design": design, "code": code,
            "selected": len(enrolled), "groups": results, "all_attempts": sum(len(q["attempts"]) for q in results),
            "single_deletions_checked": sum(q["single_deletions_verified"] for q in results)}


def closed_calibration():
    begin = perf_counter()
    from inputs400 import read_donors

    checked, _, _ = read_donors(J_DESIGN, J_CODE, J_DONOR_SEAL, j_paths())
    catalogue, bindings = previous_rosters()
    require(checked["selected"] == 8 and sum(row["knots"] for row in checked["groups"]) == 255,
            "The closed independently grown donor fixture changed")
    return remember("donors_calibration.json.gz", {"prior_logical_lower_rosters": len(catalogue), "bound_reference_files": len(bindings),
                   "closed_J_donor_seal": J_DONOR_SEAL, "historical_donors": checked, "new_Q_draws": 0},
                   {"elapsed_s": perf_counter() - begin})


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--archived", action="store_true")
    mode.add_argument("--donor-seal")
    flags = parser.parse_args()
    if flags.archived:
        print(json.dumps(closed_calibration(), separators=(",", ":")), flush=True)
    else:
        began = perf_counter()
        result = audit_donors(flags.donor_seal)
        receipt = remember("donors_result.json.gz", result, {"elapsed_s": perf_counter() - began})
        print(json.dumps({"receipt": receipt, **{k: result[k] for k in ("selected", "all_attempts", "single_deletions_checked")}},
                         separators=(",", ":")), flush=True)
