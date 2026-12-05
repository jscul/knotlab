"""Replay the frozen birth-397 core builder for a sealed positive rank."""

import argparse
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
from subprocess import check_output


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
FAMILY = Path("artifacts") / HERE.parent.parent.name / HERE.parent.name
DESIGN = "f86cd75e348159379de9eb95f2365d5c9baa456f"
BUILDER_SEAL = "573f28344d936e953aa0e5f204d7110954b7aad1"
BUILDER = (Path("experiments/LOWER-446-20261204-001")
           / "LOWER-446-20261204-001-E001_starting_knots/control/cores.py")


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def sealed_file(commit, path):
    return check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)


def load_builder():
    raw = sealed_file(BUILDER_SEAL, BUILDER)
    require((ROOT / BUILDER).read_bytes() == raw, "the original core builder has changed")
    spec = importlib.util.spec_from_file_location("birth_397_cores", ROOT / BUILDER)
    builder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(builder)
    return builder, sha256(raw).hexdigest()


def build_rank(rank, actual_seal, selection_sha, deletions_sha):
    builder, builder_sha = load_builder()
    actual_dir = FAMILY / "actual" / f"rank-{rank:04d}"
    selection_file = actual_dir / "selection.json"
    deletions_file = actual_dir / "deletions.json"
    selection_raw = sealed_file(actual_seal, selection_file)
    deletions_raw = sealed_file(actual_seal, deletions_file)
    require(sha256(selection_raw).hexdigest() == selection_sha, "the sealed selection hash differs")
    require(sha256(deletions_raw).hexdigest() == deletions_sha, "the sealed actual panel hash differs")
    selection, deletions = json.loads(selection_raw), json.loads(deletions_raw)
    support = selection["support"]
    require(selection["rank"] == deletions["rank"] == rank and deletions["support"] == support
            and selection["selected_baseline"]["support"] == support and selection["selected_baseline"]["pre_use_eligible"]
            and selection["design"]["commit"] == DESIGN and deletions["release_witnesses"],
            "expected one sealed actual-positive rank with an eligible intact baseline")
    require(selection["source_birth"] == 397 and selection["use"] == 446
            and deletions["reference_birth"] == 397 and deletions["use_birth"] == 446,
            "the source or use birth differs")
    anchors = tuple(zip(selection["anchors"], selection["licensed_signs"], strict=True))
    require(anchors == builder.ANCHORS, "the source anchors or licensed signs differ")
    history = (ROOT / builder.HISTORY).read_bytes()
    require(sha256(history).hexdigest() == builder.HISTORY_SHA, "the immutable history hash differs")
    raw = json.loads(history)
    require(selection["base"] == raw["base"] and selection["births"] == raw["births"][:446],
            "the sealed rank uses a different base or birth sequence")
    bundle = builder.build_all(raw["base"], raw["births"][:445], support, anchors)
    require(bundle["source_digest"] == selection["source_stage_sha256"] == deletions["reference_stage_sha256"],
            "the core builder and actual panels disagree on the birth-397 source")
    bundle["rank"] = rank
    bundle["actual_authority"] = {
        "design": DESIGN, "commit": actual_seal,
        "selection": {"file": str(selection_file), "sha256": selection_sha},
        "deletions": {"file": str(deletions_file), "sha256": deletions_sha},
    }
    bundle["builder"] = {"file": str(BUILDER), "commit": BUILDER_SEAL, "sha256": builder_sha}
    out = ROOT / FAMILY / "control" / f"rank-{rank:03d}" / "cores"
    return builder.write_reports(bundle, out, source_receipt={"file": str(builder.HISTORY), "sha256": builder.HISTORY_SHA})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rank", required=True, type=int)
    parser.add_argument("--actual-seal", required=True)
    parser.add_argument("--selection-sha256", required=True)
    parser.add_argument("--deletions-sha256", required=True)
    args = parser.parse_args()
    print(json.dumps(build_rank(args.rank, args.actual_seal, args.selection_sha256, args.deletions_sha256)))
