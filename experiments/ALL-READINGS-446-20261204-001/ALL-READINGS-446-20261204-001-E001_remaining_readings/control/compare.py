"""Use the issued birth-446 private comparator on a sealed, raw-positive reading."""
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import argparse
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / "artifacts" / HERE.parent.parent.name / HERE.parent.name / "control"
PREVIOUS = next((ROOT / "experiments/LOWER-446-20261204-001").glob("*/control/compare.py"))


def inherited(rank):
    """Isolate the prior producer's output directory. Its comparator functions are unchanged."""
    spec = spec_from_file_location("starting_knots_446_private", PREVIOUS)
    previous = module_from_spec(spec)
    spec.loader.exec_module(previous)
    previous.OUT = OUT / f"rank-{rank:03d}"
    return previous


def match(control, base, births, support, roster_sha, issued, witnesses):
    roster = control.load(control.OUT / "cores/roster-397.json", roster_sha)
    assert tuple(roster["support"]) == support
    assert roster["source_age"] == 397 and roster["first_fresh"] == 201
    signed_cuts = {(i, b) for i, b, _, _ in witnesses}
    assert signed_cuts and all((i, 1 - b) in signed_cuts for i, b in signed_cuts)
    # Every original 397 source proof would remain intact after a cut outside
    # its own laws. Such a cut cannot release the substituted equal word.
    common_lower = set(range(len(base)))
    for desc in roster["orders"]:
        core = control.load(control.OUT / "cores" / desc["file"], desc["sha256"])
        common_lower.intersection_update(core["source_indices"])
    assert {i for i, _ in signed_cuts} <= common_lower
    result = control.qualify(base, births, support, roster, witnesses)
    if result["matched"]:
        selected = result["selected"]
        arm = control.load(control.OUT / selected["arm_file"], selected["arm_sha256"])
        matches = arm["same_cut_complete_states"]
        expected = {(i, b, m, r) for i, b, m, r in witnesses}
        observed = {(x["cut_index"], x["bin_index"], int(x["raw_hex"], 16), int(x["reference_hex"], 16))
                    for x in matches if x["pre_at_q_t"] and not x["post_with_q_free"]}
        assert len(matches) == len(witnesses) and observed == expected
    control.save(control.OUT / "selection.json", {**issued, "source_cores_sha256": roster_sha,
                 "actual_release_states_to_match": len(witnesses), "lower_laws_common_to_registered_source_cores": sorted(common_lower),
                 "unchanged_comparator_sha256":
                 sha256(PREVIOUS.read_bytes()).hexdigest(), **result})
    return result


def score(control, base, births, support, selection_sha):
    selection = control.load(control.OUT / "selection.json", selection_sha)
    if not selection["matched"]:
        raise ValueError("An unqualified private construction has no deletion score.")
    chosen = selection["selected"]
    arm = control.load(control.OUT / chosen["arm_file"], chosen["arm_sha256"])
    core = control.load(control.OUT / "cores" / chosen["core_file"], chosen["core_sha256"])
    raw = births[:-1] if chosen["context"] == "full raw 445" else [k for k in births[:-1] if 157 not in k]
    additions = raw + list(map(tuple, core["private_laws"])) + list(map(tuple, arm["sponsor_laws"]))
    upper = tuple(arm["upper"])
    assert arm["matched"] and core["q"] == arm["q"]
    assert control.native.digest(base + additions + [upper]) == arm["post_sha256"]
    result = control.deletion_panel(base, additions, upper, core["q"], support, base + births[:397])
    control.save(control.OUT / "deletions.json", {"selection_sha256": selection_sha, "rank": selection["rank"],
                 "support": support, "candidate_sha256": selection["candidate_sha256"],
                 "arm_sha256": chosen["arm_sha256"], **result})
    return result


def sealed(control, path, commit, digest):
    relative = path.relative_to(ROOT).as_posix()
    raw = subprocess.check_output(["git", "show", f"{commit}:{relative}"], cwd=ROOT)
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"{path.name} does not match the named Git seal")
    return control.load(path, digest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("match", "score"))
    parser.add_argument("--rank", required=True, type=int)
    parser.add_argument("--case-seal", required=True)
    parser.add_argument("--selection-sha", required=True)
    parser.add_argument("--deletions-sha", required=True)
    parser.add_argument("--cores-sha", help="SHA-256 of the rebuilt source-core roster, required to match")
    parser.add_argument("--private-selection-sha", help="SHA-256 of the already issued non-score selection, required to score")
    args = parser.parse_args()
    assert args.rank > 1
    control = inherited(args.rank)
    inputs = OUT.parent / "actual" / f"rank-{args.rank:04d}"
    selected = sealed(control, inputs / "selection.json", args.case_seal, args.selection_sha)
    panel = sealed(control, inputs / "deletions.json", args.case_seal, args.deletions_sha)
    archived = control.load(control.HISTORY, control.HISTORY_SHA)
    base = list(map(tuple, archived["base"]))
    births = list(map(tuple, archived["births"][:446]))
    support = tuple(selected["support"])
    assert args.rank == selected["rank"] == panel["rank"] and tuple(panel["support"]) == support
    assert selected["design"]["commit"] == "f86cd75e348159379de9eb95f2365d5c9baa456f"
    assert selected["base"] == panel["base"] == [list(law) for law in base]
    assert selected["births"] == [list(law) for law in births]
    assert panel["complete_stage_sha256"] == control.native.digest(base + births)
    assert panel["reference_stage_sha256"] == control.native.digest(base + births[:397])
    assert panel["anchors"] == [w for w, _ in control.TARGETS] and panel["licensed_signs"] == [s for _, s in control.TARGETS]
    assert [r["deleted_start_indices"] for r in panel["cut_rows"]] == [[i] for i in range(33)]
    positive = [r["deleted_start_indices"][0] for r in panel["cut_rows"] if r["equal_word_allowed"] == [True, True]]
    assert positive == panel["releasing_start_indices"] == selected["qualifying_raw_cut_indices"] and positive
    witnesses = [(r["deleted_start_indices"][0], r["bin_index"], int(r["actual_state_hex"], 16),
                  int(r["reference_state_hex"], 16)) for r in panel["release_witnesses"]]
    assert {(i, j) for i, j, _, _ in witnesses} == {(i, j) for i in positive for j in (0, 1)}
    if args.phase == "match":
        if not args.cores_sha:
            parser.error("--cores-sha is required to match")
        issued = {"rank": args.rank, "support": support, "actual_git_seal": args.case_seal,
                  "actual_selection_sha256": args.selection_sha, "candidate_sha256": args.deletions_sha,
                  "actual_releasing_start_indices": positive}
        result = match(control, base, births, support, args.cores_sha, issued, witnesses)
        print("matched", result["matched"], result["selected"])
    else:
        if not args.private_selection_sha:
            parser.error("--private-selection-sha is required to score")
        result = score(control, base, births, support, args.private_selection_sha)
        print("tested", len(result["rows"]), "private singleton releases", result["number_of_releasing_knots"])


if __name__ == "__main__":
    main()
