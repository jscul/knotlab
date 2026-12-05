"""Replay each offered branch of the frozen parent until a controlled use or the cap."""

from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path

from control import Control
from physical import Physical, fixed_original_diagnostic, require


FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name


def save(name, value):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".gz":
        raw = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
        data = gzip.compress(raw, compresslevel=6, mtime=0)
    else:
        data = (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()
    if path.exists():
        require(path.read_bytes() == data, f"A replay changed {name}")
    else:
        path.write_bytes(data)
    return {"path": name, "sha256": sha256(data).hexdigest()}


def priority(loss):
    return (loss["old_quartet_only_cuts"], loss["old_quartet_restoring_cuts"],
            loss["restoring_cuts"], loss["new_canonical_knot"])


def run():
    contract = json.loads((FAMILY / "contract.json").read_bytes())
    for path, expected in contract["input_sha256"].items():
        require(sha256((ROOT / path).read_bytes()).hexdigest() == expected, f"Frozen input changed: {path}")
    physical = Physical()
    roster = physical.offers()
    require(len(roster) == contract["physical_cap"], "Wrong fixed offer window")
    control = Control(physical.base, physical.births)
    start = save("start.json.gz", {**physical.baseline(), "base": physical.base,
                                   "births": physical.births, "menu": roster})
    counts, trials, nearest = Counter(), [], {}
    witness = None
    for row in roster:
        rank = row["rank"]
        gate = physical.gate(row)
        require(physical.verify_gate(row, gate)["passes"] == gate["passes"], "Gate replay disagrees")
        trial = {"rank": rank, "knot": row["knot"], "legal": gate["passes"], "controls": [],
                 "gate": save(f"gates/rank-{rank:03d}.json.gz", {"offer": row, "gate": gate})}
        trials.append(trial)
        if not gate["passes"]:
            counts["refused"] += 1
            continue
        counts["lawful"] += 1
        scored = physical.score(row)
        counts.update(scored["counts"])
        trial["counts"] = scored["counts"]
        trial["readings"] = save(f"readings/rank-{rank:03d}.json.gz", scored)
        for category, loss in scored["nearest"].items():
            if category not in nearest or priority(loss) > priority(nearest[category]):
                nearest[category] = {**loss, "rank": rank, "knot": row["knot"]}
        for candidate in scored["candidates"]:
            tested = control.check(row, candidate)
            name = f"controls/rank-{rank:03d}-h{candidate['holder']}-s{candidate['replaced_slot']}-{candidate['word']}.json.gz"
            ref = save(name, tested)
            counts["paid_controls"] += 1
            trial["controls"].append({**ref, "word": candidate["word"], "axes": candidate["axes"],
                                      "status": tested["status"], "passes": tested["passes"]})
            if tested["passes"]:
                witness = {**candidate, "control": ref}
                break
        if witness:
            break
    require(witness or len(trials) == len(roster), "Incomplete stopped run")
    best = witness or (max(nearest.values(), key=lambda item: (*priority(item), -item["rank"],
                        -item["holder"], -item["replaced_slot"], -int(item["word"], 2))) if nearest else None)
    diagnostic = None
    if best is not None:
        diagnostic = save("original-inputs.json.gz", fixed_original_diagnostic(physical.stage, best))
    controls = save("control-gates.json.gz", control.receipts())
    result = {"ticket": FAMILY.parent.name, "start": start, "trials": trials, "control_gates": controls,
              "offered": len(trials), "last_rank": trials[-1]["rank"], "lawful": counts["lawful"],
              "refused": counts["refused"], "eligible": physical.menu_size, "window": len(roster),
              "counts": dict(counts), "witness": witness, "nearest": nearest, "original_input_diagnostic": diagnostic,
              "examined_loss_for_diagnostic": None if best is None else {k: best[k] for k in (
                  "rank", "knot", "axes", "holder", "replaced_slot", "word", "complement")},
              "stop": "first_verified_paid_use" if witness else "exhausted_fixed_window"}
    print(json.dumps({**save("result.json", result), **{k: result[k] for k in
                     ("offered", "lawful", "refused", "stop", "counts")}}, indent=2))


if __name__ == "__main__":
    run()
