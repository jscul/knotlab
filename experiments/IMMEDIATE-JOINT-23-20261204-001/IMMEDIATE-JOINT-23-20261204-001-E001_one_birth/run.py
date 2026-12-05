"""Independent alternatives from one stage, visited in the registered order."""
import gzip
import hashlib
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name


def load(label, source):
    spec = importlib.util.spec_from_file_location(label, FAMILY / source)
    module = importlib.util.module_from_spec(spec)
    sys.modules[label] = module
    spec.loader.exec_module(module)
    return module


def store(relative, value):
    path = OUT / relative
    data = (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()
    if path.suffix == ".gz":
        data = gzip.compress(data, compresslevel=7, mtime=0)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if data != path.read_bytes():
            raise RuntimeError(f"issued data would change: {path}")
    else:
        temporary = path.with_suffix(path.suffix + ".new")
        temporary.write_bytes(data)
        temporary.replace(path)
    return {"file": str(path.relative_to(ROOT)), "sha256": hashlib.sha256(data).hexdigest()}


def masks(panels, phase):
    # Bit w is present exactly when unsigned binary word w is possible.
    return ["".join(format(sum(1 << int(word, 2) for word in p[phase][i]), "x")
                    for p in panels) for i in (0, 1)]


def run():
    menu = load("immediate_menu", "offers/menu.py").OfferMenu()
    readings = load("immediate_readings", "readings/reader.py")
    control = load("immediate_control", "control/compare.py")
    counts, outcomes = Counter(), Counter()
    arms, losses, comparisons = [], [], []
    closest = {}
    winner = original = None
    for rank, row in enumerate(menu.old_offers(), start=1):
        assert row["rank"] == rank
        gate = menu.gate(row)
        counts["tested_funded_triples"] += 1
        counts["tested_funding_aliases"] += len(row["aliases"])
        if not gate["passes"]:
            counts["gate_refusals"] += 1
            continue
        counts["gate_legal_triples"] += 1
        counts["gate_legal_funding_aliases"] += len(row["aliases"])
        arm = readings.score_arm(row, gate)
        panels = arm["panels"]
        assert len(panels) == 90
        baseline = {"axes": [p["axes"] for p in panels], "pre_masks": masks(panels, "before"),
                    "encoding": "First list on 010, second on 101. One hexadecimal digit per axis. Bit w records whether binary word w is allowed."}
        if original is None:
            original = baseline
        else:
            assert original == baseline
        arms.append({"rank": rank, "knot": row["knot"], "post_masks": masks(panels, "after"),
                     "intact_bins_live": arm["intact_bins_live"], "old_pair_reachable_by_cut": arm["old_pair_reachable_by_cut"],
                     "signed_losses": len(arm["rows"]), "strict_nominations": len(arm["candidates"])})
        counts["unary_readings"] += 3
        counts["binary_readings"] += 87
        counts["signed_losses"] += len(arm["rows"])
        counts["legal_arms_with_signed_loss"] += bool(arm["rows"])
        counts["legal_arms_with_empty_bin"] += not all(arm["intact_bins_live"])
        for loss in arm["rows"]:
            loss["arm_rank"] = rank
            losses.append(loss)
            outcomes[loss["outcome"]] += 1
            counts["losses_" + loss["tier"]] += 1
            counts["losses_in_previous_incidence_screen"] += bool(loss["in_b353_reading_scope"])
            for tag, cut in loss["cuts"].items():
                counts["losses_restored_on_both_signs_" + tag] += all(b["restores"] for b in cut)
            key = (loss["old_joint_only_cuts"], loss["old_joint_restoring_cuts"])
            current = closest.get(loss["outcome"])
            if current is None or key > current[0]:
                closest[loss["outcome"]] = (key, {"rank": rank, "knot": row["knot"], "tier": loss["tier"],
                                                  "target": loss["target"], "partner": loss["partner"], "lost": loss["lost_by_bin"]})
        counts["strict_losses_in_scored_arms"] += len(arm["candidates"])
        for candidate in arm["candidates"]:
            folder = f"comparisons/{len(comparisons)+1:04d}-rank-{rank:04d}"
            raw_ref = store(f"{folder}/actual.json", candidate)
            paid = control.compare(candidate, payer_aliases=row["aliases"])
            paid_ref = store(f"{folder}/comparison.json.gz", paid)
            item = {"rank": rank, "knot": row["knot"], "target": candidate["target"], "partner": candidate["partner"],
                    "lost_by_bin": candidate["lost_by_bin"], "raw": raw_ref, "comparison": paid_ref,
                    "qualified": paid["qualified"], "placement": paid["qualified_placement"], "payer": paid["selected_paying_pair"]}
            comparisons.append(item)
            if paid["qualified"]:
                winner = item
                break
        if winner is not None:
            break
    gates = menu.issue()
    assert counts["tested_funded_triples"] == gates["tested"]
    assert counts["gate_legal_triples"] == gates["accepted"] and counts["gate_refusals"] == gates["rejected"]
    assert winner or counts["tested_funded_triples"] == 2472
    assert sum(outcomes.values()) == len(losses)
    receipts = {"baseline_and_readings": store("scored/readings.json.gz", {"common": original, "arms": arms}),
                "signed_losses": store("scored/losses.json.gz", losses), "physical_gate": gates}
    result = {"source_birth": 23, "candidate_birth": 24, "source_laws": 55, "starting_laws": 32, "old_names": 31,
              "funded_triples": 2472, "funding_aliases": 3083, "fresh_supported_offers": 112,
              "counts": dict(counts), "loss_outcomes": dict(outcomes), "untested_triples": 2472-gates["tested"],
              "stop": "stop for independent witness replay" if winner else "completed one-step census",
              "winner": winner, "comparisons": comparisons, "closest_by_outcome": {k:v[1] for k,v in closest.items()},
              "receipts": receipts}
    store("result.json", result)
    return result

if __name__ == "__main__":
    result = run()
    print(json.dumps({k: result[k] for k in ("stop", "counts", "loss_outcomes", "winner", "untested_triples")}, indent=2))
