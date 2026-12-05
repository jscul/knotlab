"""Test the suffix of the registered menu, retaining the original rank of each offer."""
from collections import Counter
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path

import fibers


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUTPUT = ROOT / "artifacts" / HERE.parent.name / HERE.name
PREVIOUS = "REUSE-QUARTET-25-20261205-001"
FAMILY = PREVIOUS + "-E001_one_birth"
OLD_CODE = ROOT / "experiments" / PREVIOUS / FAMILY
OLD_DATA = ROOT / "artifacts" / PREVIOUS / FAMILY


def load(name, relative):
    spec = spec_from_file_location(name, OLD_CODE / relative)
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def store(filename, value):
    data = (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()
    if filename.endswith(".gz"):
        data = gzip.compress(data, compresslevel=6, mtime=0)
    path = OUTPUT / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"Different result on replay at {path}")
    else:
        with path.open("xb") as file:
            file.write(data)
    return {"file": str(path.relative_to(ROOT)), "sha256": sha256(data).hexdigest()}


def inspect_loss(menu, comparator, reader, row, panel, loss, finalist):
    """Keep the two cuts, funding, and fixed-input checks as separately observable tests."""
    slot, holder = panel["replaced_slot"], panel["holder"]
    key = f"r{row['rank']:04d}-h{holder}-s{slot}-{loss['lost_by_bin'][0]}"
    nominated = {"arm_rank": row["rank"], "knot": row["knot"], "axes": panel["axes"],
                 "holder": holder, "replaced_slot": slot, "lost_by_bin": loss["lost_by_bin"]}
    fixed = fibers.check(reader.stage, finalist or nominated)
    entry = {**nominated, "restoring_cuts": loss["restoring_cuts"],
             "old_quartet_only_cuts": loss["old_quartet_only_cuts"], "cut_outcome": loss["outcome"],
             "fixed_input": fixed["passes"], "fixed_reason": fixed["by_sign"][0]["reason"],
             "after_mask": panel["after_mask"], "paid_pass": None, "passes": False,
             "fixed_receipt": store(f"losses/{key}-fixed.json.gz", fixed),
             "actual_receipt": store(f"losses/{key}-actual.json.gz", finalist or loss)}
    if finalist is None:
        return entry
    assert len(fixed["cut_restoration_starting_inputs"]) == 4
    gate = menu.control(row)
    entry["paid_gate"] = store(f"losses/{key}-paid-gates.json.gz", gate)
    entry["paid_gates_pass"] = gate["passes"]
    entry["common_payer"] = gate["selected_paying_pair"]
    if not gate["passes"]:
        entry["paid_pass"] = False
        return entry
    paid = comparator.check(finalist)
    entry.update(paid_pass=paid["passes"], tables_match=paid["tables_match"],
                 all_restoration_switches=paid["all_restoration_switches"],
                 relevant_intact_preserved=paid["relevant_intact_preserved"],
                 paid_receipt=store(f"losses/{key}-paid.json.gz", paid))
    entry["passes"] = entry["fixed_input"] and entry["paid_pass"]
    return entry


def run():
    contract = json.loads((HERE / "contract.json").read_text())
    for name, digest in contract["input_sha256"].items():
        assert sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
    menu = load("surviving_registered_menu", "gates/menu.py").OfferMenu()
    reader = load("surviving_registered_reader", "readings/reader.py").Reader()
    comparator = load("surviving_registered_control", "paid.py").PaidComparison()
    assert tuple(reader.stage) == menu.stage == comparator.stages["actual"]
    for name, stage in menu.private_stages.items():
        assert tuple(stage) == comparator.stages[name.replace("cut13_", "lower_")]
    with gzip.open(OLD_DATA / "gates/evaluated_gates.json.gz", "rt") as handle:
        archived = json.load(handle)["rows"]
    first, last = contract["first_rank"], contract["last_rank"]
    assert first == len(archived) + 1 == 835 and last == 2508
    gates, panels, losses, winner = [], [], [], None
    counts = Counter()
    canonical = {}
    for row in menu.old_offers():
        rank = row["rank"]
        gate = menu.gate(row)
        if rank < first:
            old = archived[rank - 1]
            assert old == {"rank": rank, "knot": row["knot"], "gate": gate}
            continue
        assert rank == first + len(gates) <= last
        gates.append({"rank": rank, "knot": row["knot"], "gate": gate})
        if not gate["passes"]:
            continue
        measured = reader.score_arm(row, gate)
        counts.update(measured["counts"])
        strict = {(c["holder"], c["replaced_slot"], c["lost_by_bin"][0]): c for c in measured["candidates"]}
        readings = []
        for panel in measured["readings"]:
            readings.append({k: panel[k] for k in ("axes", "holder", "replaced_slot", "before_mask", "after_mask", "classification")})
            if "canonical" in panel:
                canonical.setdefault(f"{panel['replaced_slot']}-{panel['after_mask']}", panel["canonical"])
            for loss in panel["losses"]:
                index = (panel["holder"], panel["replaced_slot"], loss["lost_by_bin"][0])
                entry = inspect_loss(menu, comparator, reader, row, panel, loss, strict.get(index))
                losses.append(entry)
                if winner is None and entry["passes"]:
                    winner = entry
        panels.append({"rank": rank, "knot": row["knot"], "readings": readings})
        if winner:
            break
    assert (winner is not None or gates[-1]["rank"] == last)
    assert len(panels) == sum(g["gate"]["passes"] for g in gates)
    assert counts["readings"] == 12 * len(panels)
    assert counts["complementary_word_losses"] == len(losses)
    evidence = {"gates": store("actual-gates.json.gz", gates),
                "readings": store("actual-readings.json.gz", {"baseline": reader.baseline(), "canonical": canonical, "offers": panels})}
    summary = {"first_rank": first, "last_rank": gates[-1]["rank"], "offered": len(gates),
               "lawful": len(panels), "refused": len(gates)-len(panels), "unexamined": last-gates[-1]["rank"],
               "counts": dict(counts), "losses": losses, "winner": winner, "evidence": evidence,
               "fixed_input_loss_pairs": sum(x["fixed_input"] for x in losses),
               "paid_controlled_loss_pairs": sum(x["paid_pass"] is True for x in losses),
               "stop": "first fully verified candidate pending referee" if winner else "ordered suffix exhausted"}
    store("result.json", summary)
    return summary


if __name__ == "__main__":
    data = run()
    print(json.dumps({k: data[k] for k in ("offered", "lawful", "last_rank", "stop", "fixed_input_loss_pairs", "paid_controlled_loss_pairs")}))
