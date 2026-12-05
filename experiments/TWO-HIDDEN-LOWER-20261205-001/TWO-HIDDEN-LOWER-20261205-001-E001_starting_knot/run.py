"""Serially test payable birth offers and stop at the first fully controlled loss."""

from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path

from control import Control
from physical import Physical, require


FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name


def check_inputs():
    contract = json.loads((FAMILY / "contract.json").read_bytes())
    amendment = json.loads((FAMILY / "amendment.json").read_bytes())
    for path, expected in {**contract["input_sha256"], amendment["document"]: amendment["sha256"]}.items():
        require(sha256((ROOT / path).read_bytes()).hexdigest() == expected, f"Frozen input differs: {path}")
    require(amendment["fresh"] == {"r": 31, "p": 32, "q": 33}, "Wrong paid comparison version")
    return contract


def save(name, value):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if name.endswith(".gz"):
        raw = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
        data = gzip.compress(raw, compresslevel=6, mtime=0)
    else:
        data = (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()
    if path.exists():
        require(data == path.read_bytes(), f"Scientific replay changed {name}")
    else:
        path.write_bytes(data)
    return {"path": name, "sha256": sha256(data).hexdigest()}


def record_nearest(best, rank, trial, loss):
    category = loss["outcome"]
    priority = (len(loss["earlier_births_restoring"]), len(loss["starting_indices_restoring"]))
    prev = best.get(category)
    if prev and tuple(prev["priority"]) >= priority:
        return
    best[category] = {"priority": priority, "rank": rank, "knot": trial["knot"], "visible": trial["visible"],
                      "word": loss["word"], "complement": loss["complement"],
                      "earlier_births": loss["earlier_births_restoring"],
                      "starting_indices": loss["starting_indices_restoring"]}


def run():
    contract = check_inputs()
    physical = Physical()
    control = Control(physical.base, physical.births)
    roster = physical.offers()
    require(len(roster) == min(contract["eligible"], contract["physical_cap"]), "Unexpected roster")
    start = save("start.json.gz", {**physical.baseline(), "menu": roster, "base": physical.base,
                                   "births": physical.births})
    counts, trials, nearest = Counter(), [], {}
    witness = None
    for row in roster:
        rank = row["rank"]
        gate = physical.gate(row)
        require(physical.verify_gate(row, gate)["passes"] == gate["passes"], "Whole-stage gate failed replay")
        trial = {"rank": rank, "knot": row["knot"], "visible": row["visible"], "legal": gate["passes"],
                 "gate": save(f"gates/rank-{rank:03d}.json.gz", {"offer": row, "gate": gate}), "controls": []}
        trials.append(trial)
        if not gate["passes"]:
            counts["refused"] += 1
            continue
        counts["lawful"] += 1
        scored = physical.score(row)
        trial["readings"] = save(f"readings/rank-{rank:03d}.json.gz", scored)
        trial["counts"] = scored["counts"]
        counts.update(scored["counts"])
        counts["raw_finalist_tuples"] += len(scored["finalists"])
        for loss in scored["losses"]:
            record_nearest(nearest, rank, trial, loss)
        for finalist in scored["finalists"]:
            tested = control.check(row, finalist)
            name = (f"controls/rank-{rank:03d}-{finalist['word']}-b{finalist['earlier_birth']}"
                    f"-s{finalist['starting_index']:02d}.json.gz")
            ref = save(name, tested)
            counts["paid_tuples_tried"] += 1
            counts["paid_templates_tried"] += len(tested["attempts"])
            trial["controls"].append({**ref, "word": finalist["word"], "earlier_birth": finalist["earlier_birth"],
                                      "starting_index": finalist["starting_index"], "status": tested["status"]})
            if tested["passes"]:
                witness = {**finalist, "control": ref, "effect": next(item for item in scored["losses"]
                           if item["word"] == finalist["word"]),
                           "actual_before_allowed": scored["before"]["allowed"],
                           "actual_after_allowed": scored["after"]["allowed"]}
                break
        if witness is not None:
            break
    require(witness is not None or len(trials) == len(roster), "Ordered search is incomplete")
    gate_archive = save("control-gates.json.gz", control.receipts())
    result = {"ticket": FAMILY.parent.name, "start": start, "control_gates": gate_archive,
              "menu_size": len(roster), "offer_cap": contract["physical_cap"], "offered": len(trials),
              "lawful": counts["lawful"], "refused": counts["refused"], "last_rank": trials[-1]["rank"],
              "stop": "first_controlled_case" if witness else "eligible_menu_exhausted",
              "counts": dict(counts), "nearest": nearest, "witness": witness, "trials": trials,
              "actual_births_at_stop": (*physical.births, tuple(witness["knot"])) if witness else None}
    save("result.json", result)
    print(json.dumps({k: result[k] for k in ("offered", "lawful", "refused", "counts", "stop")}), flush=True)


if __name__ == "__main__":
    run()
