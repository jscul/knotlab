"""Read an ordered physical prefix and stop on its first fully controlled case."""

from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path

from control import Control
from physical import GATE_CODE, J, Physical, module, require


FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name


def check_inputs():
    contract = json.loads((FAMILY / "contract.json").read_bytes())
    for name, expected in contract["input_sha256"].items():
        require(sha256((ROOT / name).read_bytes()).hexdigest() == expected, f"Frozen input differs: {name}")
    require(contract["first_rank"] == 1 and contract["last_rank"] == 200, "Unexpected search budget")


def save(name, value):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if name.endswith(".gz"):
        data = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
        payload = gzip.compress(data, compresslevel=6, mtime=0)
    else:
        payload = (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()
    if path.exists():
        require(path.read_bytes() == payload, f"Saved result differs on replay: {name}")
    else:
        path.write_bytes(payload)
    return {"path": name, "sha256": sha256(payload).hexdigest()}


def run():
    check_inputs()
    physical = Physical()
    control = Control(physical.stage24)
    gate_type = module("indirect27_word_gate", GATE_CODE).WordGate
    naked = gate_type(physical.stage24)
    joined = gate_type(physical.stage25)
    require(naked.verify(J, physical.source_gate)["passes"], "Joining birth fails its archived gate")
    roster = physical.offers()
    start = save("start.json.gz", {**physical.baseline(), "base": physical.base,
                                    "births": physical.births, "menu": roster, "joining_gate": physical.source_gate})
    trials, witness = [], None
    counts = Counter()
    for row in roster:
        rank = row["rank"]
        law = tuple(row["knot"])
        gate = physical.gate(row)
        require(joined.verify(law, gate)["passes"] == gate["passes"], "Actual gate failed verification")
        receipt = save(f"actual/rank-{rank:03d}.json.gz", {**row, "gate": gate})
        entry = {"rank": rank, "knot": law, "gate": receipt, "legal": gate["passes"], "controls": []}
        trials.append(entry)
        if not gate["passes"]:
            counts["refusals"] += 1
            continue
        counts["lawful"] += 1
        score = physical.score(row)
        entry["physical"] = save(f"readings/rank-{rank:03d}.json.gz", score)
        entry["counts"] = score["counts"]
        entry["candidate_pairs"] = len(score["candidates"])
        counts["signed_inputs_read"] += len(score["rows"])
        counts["raw_candidate_pairs"] += entry["candidate_pairs"]
        if not score["candidates"]:
            continue
        cut = naked.check(law)
        require(naked.verify(law, cut)["passes"] == cut["passes"], "True-omission gate failed verification")
        entry["true_omission"] = save(f"cut/rank-{rank:03d}.json.gz", {"knot": law, "gate": cut,
                                                                         "funding": score["funding"]})
        if not cut["passes"] or not score["funding"]["common_pairs"]:
            counts["raw_offers_without_legal_cut"] += 1
            continue
        for candidate in score["candidates"]:
            pair = candidate["original_inputs"]
            paid = control.check(row, pair)
            key = f"paid/rank-{rank:03d}-u{pair[0]:07x}.json.gz"
            reference = save(key, paid)
            counts["paid_input_pairs_tried"] += 1
            counts["paid_orientations_tried"] += len(paid["attempts"])
            entry["controls"].append({"inputs": pair, "status": paid["status"], **reference})
            if paid["passes"]:
                selection = paid["selection"]
                witness = {"rank": rank, "knot": law, "candidate": candidate, "paid": reference,
                           "anchor_pair": selection["anchor_pair"], "orientation": selection["orientation"],
                           "payer": selection["selected_public_pair"], "source_laws": selection["source_laws"],
                           "counts": score["counts"], "counts_by_value_of_5": score["counts_by_value_of_5"]}
                break
        if witness is not None:
            break
    require(witness is not None or len(trials) == len(roster), "Incomplete search")
    history = physical.births + (tuple(witness["knot"]),) if witness else None
    result = {"ticket": FAMILY.parent.name, "source": start, "first_rank": roster[0]["rank"],
              "last_rank": trials[-1]["rank"], "offered": len(trials), "menu_size": len(roster),
              "lawful": counts["lawful"], "counts": dict(counts), "trials": trials, "witness": witness,
              "recorded_births": history, "stop": "first_controlled_case" if witness else "exhaustion"}
    result["control_gates"] = save("control-gates.json.gz", control.receipts())
    save("result.json", result)
    print(json.dumps({key: result[key] for key in ("first_rank", "last_rank", "offered", "lawful", "counts", "stop")}),
          flush=True)


if __name__ == "__main__":
    run()
